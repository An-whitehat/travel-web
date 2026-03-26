"""
apps/places/neo4j_service.py
─────────────────────────────
Queries dùng đúng schema thực tế:

  Nodes    : Địa_Điểm, Hoạt_Động, Cảm_Xúc, Nhu_Cầu, Đặc_Tính, Người_Dùng
  Key rels :
    (Địa_Điểm|Hoạt_Động)-[:PHÙ_HỢP_VỚI_CẢM_XÚC]->(Cảm_Xúc)
    (Địa_Điểm|Hoạt_Động)-[:THỎA_MÃN_NHU_CẦU]->(Nhu_Cầu)
    (Địa_Điểm|Hoạt_Động)-[:CÓ_ĐẶC_TÍNH]->(Đặc_Tính)
    (Hoạt_Động)-[:DIỄN_RA_TẠI]->(Địa_Điểm)
    (Người_Dùng)-[:GỢI_Ý_CHO {lý_do}]->(Người_Dùng)
    (Người_Dùng)-[:GỢI_Ý_HOẠT_ĐỘNG]->(Hoạt_Động)

  Properties Địa_Điểm : tên, Loại_hình, mô_tả, đặc_tính, đặc_điểm
  Properties Hoạt_Động: tên, lợi_ích, mô_tả, thời_gian

Logic chính:
  Một "kết quả" trả về Frontend là Địa_Điểm HOẶC Hoạt_Động phù hợp với cảm xúc.
  Nếu Hoạt_Động có liên kết DIỄN_RA_TẠI → kèm thông tin Địa_Điểm đó.
"""
import logging
from utils.neo4j_driver import (
    Neo4jDriver,
    LABEL_CAM_XUC, LABEL_DIA_DIEM, LABEL_HOAT_DONG, LABEL_NGUOI_DUNG,
    REL_PHU_HOP_CAM_XUC, REL_PHU_HOP_CAM_XUC2, REL_TAO_CAM_XUC,
    REL_THOA_MAN_NHU_CAU, REL_CO_DAC_TINH, REL_DIEN_RA_TAI, REL_GOI_Y_CHO,
)

logger = logging.getLogger(__name__)


def _normalize_result(record: dict, result_type: str) -> dict:
    """
    Chuẩn hóa output: thêm alias tiếng Anh để Frontend dùng được.
    result_type: 'dia_diem' | 'hoat_dong'
    """
    r = dict(record)
    r["result_type"] = result_type
    # Alias tên → name (Frontend expects 'name')
    r.setdefault("name",        r.get("tên", ""))
    r.setdefault("description", r.get("mô_tả", r.get("lợi_ích", "")))
    r.setdefault("category",    r.get("Loại_hình", r.get("loại", "")))
    return r


class PlaceNeo4jService:

    # ── Q1: Địa điểm + Hoạt động theo Cảm_Xúc ──────────────────────────────
    @staticmethod
    def get_by_emotion(
        cam_xuc: str,
        limit:   int = 10,
        offset:  int = 0,
        loai:    str | None = None,     # filter Loại_hình của Địa_Điểm
        dac_tinh:str | None = None,     # filter Đặc_Tính (vd: "Trong nhà")
    ) -> dict:
        """
        Trả về cả Địa_Điểm VÀ Hoạt_Động phù hợp với Cảm_Xúc.
        Nếu Hoạt_Động có địa điểm (DIỄN_RA_TẠI) → kèm trong response.

        Args:
            cam_xuc  : tên cảm xúc (vd: 'Căng thẳng', 'Bình yên')
            limit    : số kết quả tối đa
            offset   : phân trang
            loai     : lọc Loại_hình Địa_Điểm (vd: 'Quán Ăn', 'Spa / Wellness')
            dac_tinh : lọc theo Đặc_Tính (vd: 'Trong nhà', 'Yên tĩnh')

        Returns:
            {
              "results":       [...],   # mixed: Địa_Điểm + Hoạt_Động
              "dia_diem":      [...],   # chỉ Địa_Điểm
              "hoat_dong":     [...],   # chỉ Hoạt_Động
              "total":         int,
              "emotion_found": bool,
            }
        """
        # ── Địa_Điểm query ───────────────────────────────────────────────────
        loai_filter    = "AND d.Loại_hình = $loai"     if loai     else ""
        dac_tinh_filter= "AND dt.tên = $dac_tinh"      if dac_tinh else ""

        dia_diem_query = f"""
            MATCH (d:`{LABEL_DIA_DIEM}`)-[:`{REL_PHU_HOP_CAM_XUC}`|`{REL_TAO_CAM_XUC}`]->(e:`{LABEL_CAM_XUC}`)
            WHERE e.loai = $cam_xuc
            {loai_filter}
            OPTIONAL MATCH (d)-[:`{REL_CO_DAC_TINH}`]->(dt:Đặc_Tính)
            OPTIONAL MATCH (d)-[:`{REL_THOA_MAN_NHU_CAU}`]->(n:Nhu_Cầu)
            OPTIONAL MATCH (nd:`{LABEL_NGUOI_DUNG}`)-[goi:`{REL_GOI_Y_CHO}`]->(:Người_Dùng)
            OPTIONAL MATCH (nd)-[:GỢI_Ý_HOẠT_ĐỘNG]->(link_a:`{LABEL_HOAT_DONG}`)-[:`{REL_DIEN_RA_TAI}`]->(d)
            WITH d,
                 collect(DISTINCT dt.tên)   AS dac_tinh_list,
                 collect(DISTINCT n.tên)    AS nhu_cau_list,
                 collect(DISTINCT {{
                     nguoi: nd.tên,
                     ly_do: goi.lý_do
                 }})                        AS goi_y_list
            RETURN d {{
                .*,
                dac_tinh:   dac_tinh_list,
                nhu_cau:    nhu_cau_list,
                goi_y_boi:  goi_y_list
            }} AS item, 'dia_diem' AS loai_ket_qua
            SKIP $offset LIMIT $limit
        """

        hoat_dong_query = f"""
            MATCH (a:`{LABEL_HOAT_DONG}`)-[:`{REL_PHU_HOP_CAM_XUC}`|`{REL_PHU_HOP_CAM_XUC2}`]->(e:`{LABEL_CAM_XUC}`)
            WHERE e.loai = $cam_xuc
            OPTIONAL MATCH (a)-[:`{REL_CO_DAC_TINH}`]->(dt:Đặc_Tính)
            OPTIONAL MATCH (a)-[:`{REL_DIEN_RA_TAI}`]->(d:`{LABEL_DIA_DIEM}`)
            OPTIONAL MATCH (a)-[:`{REL_THOA_MAN_NHU_CAU}`]->(n:Nhu_Cầu)
            OPTIONAL MATCH (nd:`{LABEL_NGUOI_DUNG}`)-[goi:`{REL_GOI_Y_CHO}`]->(:Người_Dùng)
            OPTIONAL MATCH (nd)-[:GỢI_Ý_HOẠT_ĐỘNG]->(a)
            WITH a, d,
                 collect(DISTINCT dt.tên)   AS dac_tinh_list,
                 collect(DISTINCT n.tên)    AS nhu_cau_list,
                 collect(DISTINCT {{
                     nguoi: nd.tên,
                     ly_do: goi.lý_do
                 }})                        AS goi_y_list
            RETURN a {{
                .*,
                dia_diem:   d {{.*}},
                dac_tinh:   dac_tinh_list,
                nhu_cau:    nhu_cau_list,
                goi_y_boi:  goi_y_list
            }} AS item, 'hoat_dong' AS loai_ket_qua
            SKIP $offset LIMIT $limit
        """

        params = {
            "cam_xuc": cam_xuc,
            "offset":  offset,
            "limit":   limit,
        }
        if loai:     params["loai"]     = loai
        if dac_tinh: params["dac_tinh"] = dac_tinh

        dia_diem_list  = []
        hoat_dong_list = []

        with Neo4jDriver.session() as s:
            # Chạy 2 queries song song (sequential trong cùng session)
            for row in s.run(dia_diem_query,  **params):
                item = _normalize_result(dict(row["item"]), "dia_diem")
                dia_diem_list.append(item)

            for row in s.run(hoat_dong_query, **params):
                item = _normalize_result(dict(row["item"]), "hoat_dong")
                # Normalize nested dia_diem
                if item.get("dia_diem"):
                    item["dia_diem"] = _normalize_result(dict(item["dia_diem"]), "dia_diem")
                hoat_dong_list.append(item)

        # Gộp kết quả: Địa_Điểm trước, Hoạt_Động sau
        all_results = dia_diem_list + hoat_dong_list

        return {
            "results":       all_results,
            "dia_diem":      dia_diem_list,
            "hoat_dong":     hoat_dong_list,
            "total":         len(all_results),
            "emotion_found": len(all_results) > 0,
        }

    # ── Q2: Chi tiết Địa_Điểm ────────────────────────────────────────────────
    @staticmethod
    def get_dia_diem_by_ten(ten: str) -> dict | None:
        """
        Trả về Địa_Điểm + Hoạt_Động diễn ra tại đó + Cảm_Xúc phù hợp.
        Tra cứu theo tên (vd: 'Hiệu sách cũ').
        """
        with Neo4jDriver.session() as s:
            result = s.run(f"""
                MATCH (d:`{LABEL_DIA_DIEM}`)
                WHERE toLower(d.tên) = toLower($ten)
                OPTIONAL MATCH (a:`{LABEL_HOAT_DONG}`)-[:`{REL_DIEN_RA_TAI}`]->(d)
                OPTIONAL MATCH (d)-[:`{REL_PHU_HOP_CAM_XUC}`|`{REL_TAO_CAM_XUC}`]->(e:`{LABEL_CAM_XUC}`)
                OPTIONAL MATCH (d)-[:`{REL_CO_DAC_TINH}`]->(dt:Đặc_Tính)
                OPTIONAL MATCH (d)-[:`{REL_THOA_MAN_NHU_CAU}`]->(n:Nhu_Cầu)
                OPTIONAL MATCH (nd:`{LABEL_NGUOI_DUNG}`)-[:`{REL_GOI_Y_CHO}`]->(:Người_Dùng)
                OPTIONAL MATCH (nd)-[:GỢI_Ý_HOẠT_ĐỘNG]->(a)
                RETURN d,
                       collect(DISTINCT a {{.*}})       AS hoat_dong_tai_day,
                       collect(DISTINCT e.loai)          AS cam_xuc_phu_hop,
                       collect(DISTINCT dt.tên)         AS dac_tinh,
                       collect(DISTINCT n.tên)          AS nhu_cau,
                       collect(DISTINCT nd.tên)         AS goi_y_boi_nguoi
                LIMIT 1
            """, ten=ten)

            record = result.single()
            if not record:
                return None

            place = _normalize_result(dict(record["d"]), "dia_diem")
            place["hoat_dong_tai_day"] = [
                _normalize_result(dict(a), "hoat_dong")
                for a in record["hoat_dong_tai_day"] if a
            ]
            place["cam_xuc_phu_hop"]  = record["cam_xuc_phu_hop"]
            place["dac_tinh"]          = record["dac_tinh"]
            place["nhu_cau"]           = record["nhu_cau"]
            place["goi_y_boi_nguoi"]   = record["goi_y_boi_nguoi"]
            return place

    # ── Q3: Chi tiết Hoạt_Động ────────────────────────────────────────────────
    @staticmethod
    def get_hoat_dong_by_ten(ten: str) -> dict | None:
        """
        Chi tiết Hoạt_Động + địa điểm diễn ra + cảm xúc phù hợp.
        """
        with Neo4jDriver.session() as s:
            result = s.run(f"""
                MATCH (a:`{LABEL_HOAT_DONG}`)
                WHERE toLower(a.tên) = toLower($ten)
                OPTIONAL MATCH (a)-[:`{REL_DIEN_RA_TAI}`]->(d:`{LABEL_DIA_DIEM}`)
                OPTIONAL MATCH (a)-[:`{REL_PHU_HOP_CAM_XUC}`|`{REL_PHU_HOP_CAM_XUC2}`]->(e:`{LABEL_CAM_XUC}`)
                OPTIONAL MATCH (a)-[:`{REL_CO_DAC_TINH}`]->(dt:Đặc_Tính)
                OPTIONAL MATCH (a)-[:`{REL_THOA_MAN_NHU_CAU}`]->(n:Nhu_Cầu)
                OPTIONAL MATCH (nd:`{LABEL_NGUOI_DUNG}`)-[:GỢI_Ý_HOẠT_ĐỘNG]->(a)
                OPTIONAL MATCH (nd)-[goi:`{REL_GOI_Y_CHO}`]->(:Người_Dùng)
                RETURN a, d,
                       collect(DISTINCT e.loai)          AS cam_xuc_phu_hop,
                       collect(DISTINCT dt.tên)         AS dac_tinh,
                       collect(DISTINCT n.tên)          AS nhu_cau,
                       collect(DISTINCT {{
                           nguoi: nd.tên,
                           ly_do: goi.lý_do
                       }})                             AS goi_y_boi
                LIMIT 1
            """, ten=ten)

            record = result.single()
            if not record:
                return None

            activity = _normalize_result(dict(record["a"]), "hoat_dong")
            activity["dia_diem"]         = _normalize_result(dict(record["d"]), "dia_diem") if record["d"] else None
            activity["cam_xuc_phu_hop"] = record["cam_xuc_phu_hop"]
            activity["dac_tinh"]         = record["dac_tinh"]
            activity["nhu_cau"]          = record["nhu_cau"]
            activity["goi_y_boi"]        = record["goi_y_boi"]
            return activity

    # ── Q4: Gợi ý từ mạng xã hội (ai gợi ý + lý do) ─────────────────────────
    @staticmethod
    def get_recommendations_with_reason(nguoi_duoc_goi_y: str = "Phúc") -> list[dict]:
        """
        Trả về danh sách gợi ý từ mạng xã hội:
        (Người_A)-[:GỢI_Ý_CHO {lý_do}]->(Phúc)
        kèm hoạt động / địa điểm họ gợi ý.

        Đây là điểm độc đáo nhất của graph này — giải thích TẠI SAO gợi ý.
        """
        with Neo4jDriver.session() as s:
            result = s.run(f"""
                MATCH (nguoi:`{LABEL_NGUOI_DUNG}`)-[goi:`{REL_GOI_Y_CHO}`]->
                      (target:`{LABEL_NGUOI_DUNG}`)
                WHERE toLower(target.tên) = toLower($ten)
                OPTIONAL MATCH (nguoi)-[:GỢI_Ý_HOẠT_ĐỘNG]->(a:`{LABEL_HOAT_DONG}`)
                OPTIONAL MATCH (a)-[:`{REL_DIEN_RA_TAI}`]->(d:`{LABEL_DIA_DIEM}`)
                OPTIONAL MATCH (nguoi)-[:LÀM_CHỦ]->(d2:`{LABEL_DIA_DIEM}`)
                RETURN nguoi.tên                    AS nguoi_goi_y,
                       nguoi.đặc_điểm              AS dac_diem_nguoi,
                       nguoi.Trải_nghiệm           AS trai_nghiem,
                       goi.lý_do                   AS ly_do,
                       a.tên                       AS hoat_dong,
                       a.lợi_ích                   AS loi_ich,
                       a.mô_tả                     AS mo_ta_hoat_dong,
                       COALESCE(d.tên, d2.tên)     AS dia_diem,
                       COALESCE(d.mô_tả, d2.mô_tả) AS mo_ta_dia_diem,
                       COALESCE(d.Loại_hình, d2.Loại_hình) AS loai_dia_diem
                ORDER BY nguoi.tên
            """, ten=nguoi_duoc_goi_y)
            return [dict(r) for r in result]

    # ── Q5: Tìm kiếm full-text ────────────────────────────────────────────────
    @staticmethod
    def search(query_text: str, limit: int = 10) -> list[dict]:
        """
        Tìm Địa_Điểm VÀ Hoạt_Động theo tên/mô_tả (case-insensitive).
        """
        with Neo4jDriver.session() as s:
            # Địa điểm
            d_result = s.run(f"""
                MATCH (d:`{LABEL_DIA_DIEM}`)
                WHERE toLower(d.tên)      CONTAINS toLower($q)
                   OR toLower(d.mô_tả)   CONTAINS toLower($q)
                   OR toLower(d.đặc_tính) CONTAINS toLower($q)
                RETURN d, 'dia_diem' AS loai
                LIMIT $limit
            """, q=query_text, limit=limit)
            dia_diem = [_normalize_result(dict(r["d"]), "dia_diem") for r in d_result]

            # Hoạt động
            a_result = s.run(f"""
                MATCH (a:`{LABEL_HOAT_DONG}`)
                WHERE toLower(a.tên)      CONTAINS toLower($q)
                   OR toLower(a.mô_tả)   CONTAINS toLower($q)
                   OR toLower(a.lợi_ích) CONTAINS toLower($q)
                RETURN a, 'hoat_dong' AS loai
                LIMIT $limit
            """, q=query_text, limit=limit)
            hoat_dong = [_normalize_result(dict(r["a"]), "hoat_dong") for r in a_result]

            return (dia_diem + hoat_dong)[:limit]

    # ── Q6: Lọc theo Đặc_Tính (vd: khi trời mưa → "Trong nhà") ──────────────
    @staticmethod
    def get_by_dac_tinh(dac_tinh: str, cam_xuc: str | None = None) -> list[dict]:
        """
        Lọc kết quả theo Đặc_Tính, có thể kết hợp với Cảm_Xúc.
        Ví dụ: get_by_dac_tinh("Trong nhà", "Căng thẳng") → địa điểm trong nhà phù hợp khi căng thẳng
        """
        cam_xuc_filter = (
            f"MATCH (item)-[:`{REL_PHU_HOP_CAM_XUC}`]->(e:`{LABEL_CAM_XUC}`)"
            f" WHERE toLower(e.loai) = toLower($cam_xuc)"
        ) if cam_xuc else ""

        results = []
        with Neo4jDriver.session() as s:
            for label, alias in [(LABEL_DIA_DIEM, "dia_diem"), (LABEL_HOAT_DONG, "hoat_dong")]:
                r = s.run(f"""
                    MATCH (item:`{label}`)-[:`{REL_CO_DAC_TINH}`]->(dt:Đặc_Tính)
                    WHERE toLower(dt.tên) = toLower($dac_tinh)
                    {cam_xuc_filter}
                    RETURN item
                    LIMIT 20
                """, dac_tinh=dac_tinh, cam_xuc=cam_xuc or "")
                results.extend([_normalize_result(dict(row["item"]), alias) for row in r])

        return results

    # ── Q7: Lấy tất cả Đặc_Tính (cho filter UI) ──────────────────────────────
    @staticmethod
    def get_all_dac_tinh() -> list[str]:
        with Neo4jDriver.session() as s:
            result = s.run("MATCH (dt:Đặc_Tính) RETURN dt.tên AS ten ORDER BY ten")
            return [r["ten"] for r in result if r["ten"]]

    # ── Q8: Lấy Loại_hình Địa_Điểm (cho filter UI) ───────────────────────────
    @staticmethod
    def get_all_loai_hinh() -> list[str]:
        with Neo4jDriver.session() as s:
            result = s.run(f"""
                MATCH (d:`{LABEL_DIA_DIEM}`)
                WHERE d.Loại_hình IS NOT NULL
                RETURN DISTINCT d.Loại_hình AS loai ORDER BY loai
            """)
            return [r["loai"] for r in result if r["loai"]]
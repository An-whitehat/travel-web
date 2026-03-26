"""
utils/neo4j_driver.py
─────────────────────
Singleton driver cho Neo4j.
Dùng đúng labels/relationships từ schema thực tế:

  Nodes    : Cảm_Xúc, Địa_Điểm, Hoạt_Động, Người_Dùng,
             Nhu_Cầu, Đặc_Tính, Quy_Tắc, Nghề_Nghiệp, Dự_Án
  Rels chính:
    (Cảm_Xúc)<-[:PHÙ_HỢP_VỚI_CẢM_XÚC]-(Địa_Điểm)
    (Cảm_Xúc)<-[:PHÙ_HỢP_VỚI_CẢM_XÚC]-(Hoạt_Động)
    (Địa_Điểm|Hoạt_Động)-[:THỎA_MÃN_NHU_CẦU]->(Nhu_Cầu)
    (Địa_Điểm|Hoạt_Động)-[:CÓ_ĐẶC_TÍNH]->(Đặc_Tính)
    (Hoạt_Động)-[:DIỄN_RA_TẠI]->(Địa_Điểm)
    (Người_Dùng)-[:GỢI_Ý_CHO {lý_do}]->(Người_Dùng)
    (Người_Dùng)-[:ĐANG_CẢM_THẤY {cường_độ}]->(Cảm_Xúc)
"""
import logging
from typing import Optional
from neo4j import GraphDatabase, Driver
from django.conf import settings

logger = logging.getLogger(__name__)

# ── Label & Relationship constants (khớp 100% với Cypher schema) ─────────────
LABEL_CAM_XUC    = "Cảm_Xúc"
LABEL_DIA_DIEM   = "Địa_Điểm"
LABEL_HOAT_DONG  = "Hoạt_Động"
LABEL_NGUOI_DUNG = "Người_Dùng"
LABEL_NHU_CAU    = "Nhu_Cầu"
LABEL_DAC_TINH   = "Đặc_Tính"
LABEL_QUY_TAC    = "Quy_Tắc"

REL_PHU_HOP_CAM_XUC  = "Giải_Tỏa_Cảm_Xúc"        # Địa_Điểm/Hoạt_Động → Cảm_Xúc (primary)
REL_PHU_HOP_CAM_XUC2 = "Cũng_Phù_Hợp_Với"         # Hoạt_Động → Cảm_Xúc (secondary)
REL_TAO_CAM_XUC      = "Tạo_Cảm_Xúc"              # Địa_Điểm → Cảm_Xúc (secondary)
REL_THOA_MAN_NHU_CAU = "Thỏa_Mãn_Nhu_Cầu"         # → Nhu_Cầu
REL_CO_DAC_TINH      = "Thuộc_Tính"                # → Đặc_Tính
REL_DIEN_RA_TAI      = "DIỄN_RA_TẠI"              # Hoạt_Động → Địa_Điểm
REL_GOI_Y_CHO        = "GỢI_Ý_CHO"                # Người_Dùng → Người_Dùng
REL_DANG_CAM_THAY    = "Có_Cảm_Xúc"               # Người_Dùng → Cảm_Xúc
REL_DIEU_CHINH_BOI   = "Điều_Chỉnh_Bởi"           # Hoạt_Động → Quy_Tắc


class Neo4jDriver:
    """Thread-safe singleton Neo4j driver."""

    _driver: Optional[Driver] = None
    _schema_cache: Optional[dict] = None

    # ── Kết nối ─────────────────────────────────────────────────────────────
    @classmethod
    def get_driver(cls) -> Driver:
        if cls._driver is None:
            cls._driver = GraphDatabase.driver(
                settings.NEO4J_URI,
                auth=(settings.NEO4J_USER, settings.NEO4J_PASSWORD),
            )
            logger.info("Neo4j driver initialized: %s", settings.NEO4J_URI)
        return cls._driver

    @classmethod
    def close(cls):
        if cls._driver:
            cls._driver.close()
            cls._driver = None
            logger.info("Neo4j driver closed.")

    # ── Session helper ───────────────────────────────────────────────────────
    @classmethod
    def session(cls):
        return cls.get_driver().session(database=settings.NEO4J_DATABASE)

    # ── Health check ─────────────────────────────────────────────────────────
    @classmethod
    def ping(cls) -> bool:
        try:
            with cls.session() as s:
                s.run("RETURN 1")
            return True
        except Exception as e:
            logger.error("Neo4j ping failed: %s", e)
            return False

    # ── Schema Inspector ─────────────────────────────────────────────────────
    @classmethod
    def inspect_schema(cls, force: bool = False) -> dict:
        """
        Đọc schema thực tế từ Neo4j và kiểm tra các nodes/rels bắt buộc.
        Kết quả được cache.
        """
        if cls._schema_cache and not force:
            return cls._schema_cache

        schema = {
            "node_labels":        [],
            "relationship_types": [],
            "cam_xuc_props":      [],   # properties của Cảm_Xúc
            "dia_diem_props":     [],   # properties của Địa_Điểm
            "hoat_dong_props":    [],   # properties của Hoạt_Động
            # Kiểm tra nodes bắt buộc có tồn tại không
            "has_cam_xuc":    False,
            "has_dia_diem":   False,
            "has_hoat_dong":  False,
            "has_nguoi_dung": False,
            # Kiểm tra relationship chính có tồn tại không
            "has_phu_hop_rel":   False,   # PHÙ_HỢP_VỚI_CẢM_XÚC
            "has_goi_y_rel":     False,   # GỢI_Ý_CHO
            "has_dien_ra_rel":   False,   # DIỄN_RA_TẠI
            # Đếm nodes
            "cam_xuc_count":  0,
            "dia_diem_count": 0,
            "hoat_dong_count":0,
        }

        try:
            with cls.session() as s:
                # Node labels
                labels_result = s.run("CALL db.labels()")
                schema["node_labels"] = [r["label"] for r in labels_result]

                # Relationship types
                rels_result = s.run("CALL db.relationshipTypes()")
                schema["relationship_types"] = [r["relationshipType"] for r in rels_result]

                # Kiểm tra nodes bắt buộc
                schema["has_cam_xuc"]    = LABEL_CAM_XUC    in schema["node_labels"]
                schema["has_dia_diem"]   = LABEL_DIA_DIEM   in schema["node_labels"]
                schema["has_hoat_dong"]  = LABEL_HOAT_DONG  in schema["node_labels"]
                schema["has_nguoi_dung"] = LABEL_NGUOI_DUNG in schema["node_labels"]

                # Kiểm tra relationships chính
                schema["has_phu_hop_rel"] = REL_PHU_HOP_CAM_XUC  in schema["relationship_types"]
                schema["has_goi_y_rel"]   = REL_GOI_Y_CHO         in schema["relationship_types"]
                schema["has_dien_ra_rel"] = REL_DIEN_RA_TAI        in schema["relationship_types"]

                # Properties của Cảm_Xúc
                if schema["has_cam_xuc"]:
                    r = s.run(f"MATCH (e:`{LABEL_CAM_XUC}`) RETURN e LIMIT 1").single()
                    if r:
                        schema["cam_xuc_props"] = list(r["e"].keys())
                    count = s.run(f"MATCH (e:`{LABEL_CAM_XUC}`) RETURN count(e) AS c").single()
                    schema["cam_xuc_count"] = count["c"] if count else 0

                # Properties của Địa_Điểm
                if schema["has_dia_diem"]:
                    r = s.run(f"MATCH (d:`{LABEL_DIA_DIEM}`) RETURN d LIMIT 1").single()
                    if r:
                        schema["dia_diem_props"] = list(r["d"].keys())
                    count = s.run(f"MATCH (d:`{LABEL_DIA_DIEM}`) RETURN count(d) AS c").single()
                    schema["dia_diem_count"] = count["c"] if count else 0

                # Properties của Hoạt_Động
                if schema["has_hoat_dong"]:
                    r = s.run(f"MATCH (a:`{LABEL_HOAT_DONG}`) RETURN a LIMIT 1").single()
                    if r:
                        schema["hoat_dong_props"] = list(r["a"].keys())
                    count = s.run(f"MATCH (a:`{LABEL_HOAT_DONG}`) RETURN count(a) AS c").single()
                    schema["hoat_dong_count"] = count["c"] if count else 0

        except Exception as e:
            logger.error("Schema inspection failed: %s", e)

        cls._schema_cache = schema

        # Log warnings nếu thiếu nodes/rels quan trọng
        if not schema["has_cam_xuc"]:
            logger.warning("⚠️  Node '%s' chưa có trong DB!", LABEL_CAM_XUC)
        if not schema["has_phu_hop_rel"]:
            logger.warning("⚠️  Relationship '%s' chưa có trong DB!", REL_PHU_HOP_CAM_XUC)

        logger.info(
            "Neo4j schema: labels=%s | Cảm_Xúc=%d | Địa_Điểm=%d | Hoạt_Động=%d",
            schema["node_labels"],
            schema["cam_xuc_count"],
            schema["dia_diem_count"],
            schema["hoat_dong_count"],
        )
        return schema

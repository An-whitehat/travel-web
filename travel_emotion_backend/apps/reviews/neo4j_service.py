"""
apps/reviews/neo4j_service.py
Xử lý review và cập nhật Neo4j ngay lập tức
"""
import logging
from datetime import datetime
from utils.neo4j_driver import Neo4jDriver

logger = logging.getLogger(__name__)


class ReviewNeo4jService:

    @staticmethod
    def submit_review(
        ten_nguoi_dung: str,
        ten_dia_diem: str,       # tên Địa_Điểm hoặc Hoạt_Động
        loai_doi_tuong: str,     # 'dia_diem' hoặc 'hoat_dong'
        cam_xuc_khi_den: str,    # loai của Cảm_Xúc
        so_sao: int,             # 1-5
        comment: str = "",
    ) -> dict:
        """
        1. Tạo node Người_Dùng nếu chưa có
        2. Tạo relationship ĐÃ_TRẢI_NGHIỆM
        3. Củng cố relationship Giải_Tỏa_Cảm_Xúc nếu sao >= 4
        """
        label = "Địa_Điểm" if loai_doi_tuong == "dia_diem" else "Hoạt_Động"
        ngay = datetime.now().strftime("%Y-%m-%d %H:%M")

        with Neo4jDriver.session() as s:
            # 1. Tạo Người_Dùng nếu chưa có + tạo ĐÃ_TRẢI_NGHIỆM
            s.run(f"""
                MERGE (u:Người_Dùng {{tên: $ten}})
                WITH u
                MERGE (d:`{label}` {{tên: $ten_dd}})
                MERGE (u)-[r:ĐÃ_TRẢI_NGHIỆM {{đối_tượng: $ten_dd}}]->(d)
                SET r.so_sao   = $so_sao,
                    r.comment  = $comment,
                    r.cam_xuc  = $cam_xuc,
                    r.ngay     = $ngay
            """, ten=ten_nguoi_dung, ten_dd=ten_dia_diem,
                 so_sao=so_sao, comment=comment,
                 cam_xuc=cam_xuc_khi_den, ngay=ngay)

            # 2. Nếu sao >= 4 → củng cố relationship cảm xúc
            if so_sao >= 4:
                s.run(f"""
                    MERGE (d:`{label}` {{tên: $ten_dd}})
                    MERGE (e:Cảm_Xúc {{loai: $cam_xuc}})
                    MERGE (d)-[r:Giải_Tỏa_Cảm_Xúc]->(e)
                    ON CREATE SET r.so_review = 1, r.tong_sao = $so_sao
                    ON MATCH  SET r.so_review = coalesce(r.so_review, 0) + 1,
                                  r.tong_sao  = coalesce(r.tong_sao, 0) + $so_sao
                """, ten_dd=ten_dia_diem, cam_xuc=cam_xuc_khi_den, so_sao=so_sao)

        return {"success": True, "message": "Review đã được lưu!"}

    @staticmethod
    def get_reviews(ten_dia_diem: str) -> list[dict]:
        """Lấy tất cả reviews của 1 địa điểm/hoạt động"""
        with Neo4jDriver.session() as s:
            result = s.run("""
                MATCH (u:Người_Dùng)-[r:ĐÃ_TRẢI_NGHIỆM]->(d)
                WHERE d.tên = $ten
                RETURN u.tên AS nguoi_dung,
                       r.so_sao  AS so_sao,
                       r.comment AS comment,
                       r.cam_xuc AS cam_xuc,
                       r.ngay    AS ngay
                ORDER BY r.ngay DESC
            """, ten=ten_dia_diem)
            return [dict(r) for r in result]

    @staticmethod
    def get_stats(ten_dia_diem: str) -> dict:
        """Thống kê sao trung bình của 1 địa điểm"""
        with Neo4jDriver.session() as s:
            result = s.run("""
                MATCH (u:Người_Dùng)-[r:ĐÃ_TRẢI_NGHIỆM]->(d)
                WHERE d.tên = $ten
                RETURN count(r)       AS tong_review,
                       avg(r.so_sao)  AS sao_trung_binh
            """, ten=ten_dia_diem)
            record = result.single()
            return {
                "tong_review":     record["tong_review"] if record else 0,
                "sao_trung_binh": round(record["sao_trung_binh"] or 0, 1)
            }
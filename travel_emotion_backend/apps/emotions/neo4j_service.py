"""
apps/emotions/neo4j_service.py
"""
import logging
from utils.neo4j_driver import (
    Neo4jDriver,
    LABEL_CAM_XUC, LABEL_DIA_DIEM, LABEL_HOAT_DONG,
    REL_PHU_HOP_CAM_XUC, REL_PHU_HOP_CAM_XUC2, REL_TAO_CAM_XUC,
)

logger = logging.getLogger(__name__)


class EmotionNeo4jService:

    @staticmethod
    def get_all() -> list[dict]:
        with Neo4jDriver.session() as s:
            result = s.run(f"""
                MATCH (e:`{LABEL_CAM_XUC}`)
                OPTIONAL MATCH (d:`{LABEL_DIA_DIEM}`)-[:`{REL_PHU_HOP_CAM_XUC}`|`{REL_TAO_CAM_XUC}`]->(e)
                OPTIONAL MATCH (a:`{LABEL_HOAT_DONG}`)-[:`{REL_PHU_HOP_CAM_XUC}`|`{REL_PHU_HOP_CAM_XUC2}`]->(e)
                WITH e, count(DISTINCT d) AS so_dia_diem, count(DISTINCT a) AS so_hoat_dong
                RETURN e, so_dia_diem, so_hoat_dong
                ORDER BY e.loai
            """)
            emotions = []
            for r in result:
                e = dict(r["e"])
                e["so_dia_diem"]  = r["so_dia_diem"]
                e["so_hoat_dong"] = r["so_hoat_dong"]
                e.setdefault("name",       e.get("loai", ""))
                e.setdefault("label",      e.get("loai", ""))
                e.setdefault("ten",        e.get("loai", ""))
                e.setdefault("color",      e.get("mau", "#6EE7B7"))
                e["place_count"] = e["so_dia_diem"] + e["so_hoat_dong"]
                emotions.append(e)
            return emotions

    @staticmethod
    def get_by_ten(ten: str) -> dict | None:
        with Neo4jDriver.session() as s:
            result = s.run(f"""
                MATCH (e:`{LABEL_CAM_XUC}`)
                WHERE e.loai = $ten
                RETURN e LIMIT 1
            """, ten=ten)
            record = result.single()
            if not record:
                return None
            data = dict(record["e"])
            data.setdefault("name",  data.get("loai", ""))
            data.setdefault("color", data.get("mau", "#6EE7B7"))
            return data

    @staticmethod
    def get_nhu_cau_of_emotion(ten: str) -> list[dict]:
        with Neo4jDriver.session() as s:
            result = s.run(f"""
                MATCH (e:`{LABEL_CAM_XUC}`)
                WHERE e.loai = $ten
                MATCH (d:`{LABEL_DIA_DIEM}`)-[:`{REL_PHU_HOP_CAM_XUC}`|`{REL_TAO_CAM_XUC}`]->(e)
                MATCH (d)-[:Thoa_Man_Nhu_Cau]->(n:Nhu_Cau)
                RETURN DISTINCT n.ten AS ten, n.loai AS loai
            """, ten=ten)
            return [dict(r) for r in result]
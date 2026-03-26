"""
utils/health_urls.py
────────────────────
GET /api/v1/health/
Kiểm tra kết nối Neo4j và xác nhận schema thực tế có đủ nodes/rels cần thiết.
"""
from django.urls import path
from rest_framework.decorators import api_view
from rest_framework.response import Response
from utils.neo4j_driver import (
    Neo4jDriver,
    LABEL_CAM_XUC, LABEL_DIA_DIEM, LABEL_HOAT_DONG, LABEL_NGUOI_DUNG,
    REL_PHU_HOP_CAM_XUC, REL_GOI_Y_CHO, REL_DIEN_RA_TAI,
)


@api_view(["GET"])
def health_check(request):
    neo4j_ok = Neo4jDriver.ping()
    schema   = Neo4jDriver.inspect_schema(force=True) if neo4j_ok else {}

    # Kiểm tra từng node/rel bắt buộc
    required_nodes = [LABEL_CAM_XUC, LABEL_DIA_DIEM, LABEL_HOAT_DONG, LABEL_NGUOI_DUNG]
    required_rels  = [REL_PHU_HOP_CAM_XUC, REL_GOI_Y_CHO, REL_DIEN_RA_TAI]

    node_status = {
        label: label in schema.get("node_labels", [])
        for label in required_nodes
    }
    rel_status = {
        rel: rel in schema.get("relationship_types", [])
        for rel in required_rels
    }

    schema_ok = all(node_status.values()) and schema.get("has_phu_hop_rel", False)
    overall   = "ok" if (neo4j_ok and schema_ok) else ("degraded" if neo4j_ok else "down")

    return Response({
        "status": overall,
        "services": {
            "django": True,
            "neo4j":  neo4j_ok,
        },
        "schema_check": {
            "nodes":         node_status,
            "relationships": rel_status,
            "schema_ok":     schema_ok,
            "warnings":      [
                f"Node '{k}' chưa có trong DB"
                for k, v in node_status.items() if not v
            ] + [
                f"Relationship '{k}' chưa có trong DB"
                for k, v in rel_status.items() if not v
            ],
        },
        "counts": {
            "Cảm_Xúc":   schema.get("cam_xuc_count", 0),
            "Địa_Điểm":  schema.get("dia_diem_count", 0),
            "Hoạt_Động": schema.get("hoat_dong_count", 0),
        },
        "all_labels":         schema.get("node_labels", []),
        "all_relationships":  schema.get("relationship_types", []),
        "sample_properties": {
            "Cảm_Xúc":   schema.get("cam_xuc_props", []),
            "Địa_Điểm":  schema.get("dia_diem_props", []),
            "Hoạt_Động": schema.get("hoat_dong_props", []),
        },
    })


urlpatterns = [
    path("", health_check),
]

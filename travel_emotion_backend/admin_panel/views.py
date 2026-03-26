"""
admin_panel/views.py
API quản trị dữ liệu Neo4j
"""
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from utils.neo4j_driver import Neo4jDriver

ADMIN_PASSWORD = "admin2025"

def check_auth(request):
    return request.headers.get("X-Admin-Password") == ADMIN_PASSWORD

# ── Thêm Địa Điểm ─────────────────────────────────────────────────────────
@api_view(["POST"])
def add_dia_diem(request):
    if not check_auth(request):
        return Response({"error": "Unauthorized"}, status=401)
    data = request.data
    ten = data.get("ten")
    mo_ta = data.get("mo_ta", "")
    cam_xuc_list = data.get("cam_xuc", [])  # list các cảm xúc liên quan
    if not ten:
        return Response({"error": "Thiếu tên địa điểm"}, status=400)
    with Neo4jDriver.session() as s:
        s.run("""
            MERGE (d:Địa_Điểm {tên: $ten})
            SET d.mô_tả = $mo_ta
        """, ten=ten, mo_ta=mo_ta)
        for cam_xuc in cam_xuc_list:
            s.run("""
                MATCH (d:Địa_Điểm {tên: $ten})
                MERGE (e:Cảm_Xúc {loai: $cam_xuc})
                MERGE (d)-[:Giải_Tỏa_Cảm_Xúc]->(e)
            """, ten=ten, cam_xuc=cam_xuc)
    return Response({"success": True, "message": f"Đã thêm địa điểm: {ten}"})

# ── Thêm Hoạt Động ─────────────────────────────────────────────────────────
@api_view(["POST"])
def add_hoat_dong(request):
    if not check_auth(request):
        return Response({"error": "Unauthorized"}, status=401)
    data = request.data
    ten = data.get("ten")
    mo_ta = data.get("mo_ta", "")
    dia_diem = data.get("dia_diem", "")   # địa điểm diễn ra
    cam_xuc_list = data.get("cam_xuc", [])
    if not ten:
        return Response({"error": "Thiếu tên hoạt động"}, status=400)
    with Neo4jDriver.session() as s:
        s.run("""
            MERGE (h:Hoạt_Động {tên: $ten})
            SET h.mô_tả = $mo_ta
        """, ten=ten, mo_ta=mo_ta)
        if dia_diem:
            s.run("""
                MATCH (h:Hoạt_Động {tên: $ten})
                MERGE (d:Địa_Điểm {tên: $dia_diem})
                MERGE (h)-[:DIỄN_RA_TẠI]->(d)
            """, ten=ten, dia_diem=dia_diem)
        for cam_xuc in cam_xuc_list:
            s.run("""
                MATCH (h:Hoạt_Động {tên: $ten})
                MERGE (e:Cảm_Xúc {loai: $cam_xuc})
                MERGE (h)-[:Giải_Tỏa_Cảm_Xúc]->(e)
            """, ten=ten, cam_xuc=cam_xuc)
    return Response({"success": True, "message": f"Đã thêm hoạt động: {ten}"})

# ── Thêm Cảm Xúc ───────────────────────────────────────────────────────────
@api_view(["POST"])
def add_cam_xuc(request):
    if not check_auth(request):
        return Response({"error": "Unauthorized"}, status=401)
    data = request.data
    loai = data.get("loai")
    if not loai:
        return Response({"error": "Thiếu loại cảm xúc"}, status=400)
    with Neo4jDriver.session() as s:
        s.run("MERGE (e:Cảm_Xúc {loai: $loai})", loai=loai)
    return Response({"success": True, "message": f"Đã thêm cảm xúc: {loai}"})

# ── Kết nối Relationship ───────────────────────────────────────────────────
@api_view(["POST"])
def add_relationship(request):
    if not check_auth(request):
        return Response({"error": "Unauthorized"}, status=401)
    data = request.data
    tu_node = data.get("tu_node")
    loai_tu = data.get("loai_tu")
    den_node = data.get("den_node")
    loai_den = data.get("loai_den")
    relationship = data.get("relationship")
    import logging
    logger = logging.getLogger(__name__)
    logger.warning(f"REL REQUEST: tu={tu_node} rel={relationship} den={den_node}")
    LABEL_MAP = {
        "dia_diem": "Địa_Điểm",
        "hoat_dong": "Hoạt_Động",
        "cam_xuc": "Cảm_Xúc",
        "nguoi_dung": "Người_Dùng",
        "nhu_cau": "Nhu_Cầu",
    }

    # Map relationship name sang đúng tên có dấu
    REL_MAP = {
        "Giải_Tỏa_Cảm_Xúc": "Giải_Tỏa_Cảm_Xúc",
        "Giai_Toa_Cam_Xuc": "Giải_Tỏa_Cảm_Xúc",
        "Phù_Hợp_Với": "Phù_Hợp_Với",
        "Phu_Hop_Voi": "Phù_Hợp_Với",
        "Cũng_Phù_Hợp_Với": "Cũng_Phù_Hợp_Với",
        "Cung_Phu_Hop_Voi": "Cũng_Phù_Hợp_Với",
        "Tạo_Cảm_Xúc": "Tạo_Cảm_Xúc",
        "Tao_Cam_Xuc": "Tạo_Cảm_Xúc",
        "DIỄN_RA_TẠI": "DIỄN_RA_TẠI",
        "DIEN_RA_TAI": "DIỄN_RA_TẠI",
        "Thỏa_Mãn_Nhu_Cầu": "Thỏa_Mãn_Nhu_Cầu",
        "Thoa_Man_Nhu_Cau": "Thỏa_Mãn_Nhu_Cầu",
        "GỢI_Ý_CHO": "GỢI_Ý_CHO",
        "GOI_Y_CHO": "GỢI_Ý_CHO",
        "GỢI_Ý_HOẠT_ĐỘNG": "GỢI_Ý_HOẠT_ĐỘNG",
        "GOI_Y_HOAT_DONG": "GỢI_Ý_HOẠT_ĐỘNG",
        "ĐÃ_TRẢI_NGHIỆM": "ĐÃ_TRẢI_NGHIỆM",
        "DA_TRAI_NGHIEM": "ĐÃ_TRẢI_NGHIỆM",
    }

    l_tu = LABEL_MAP.get(loai_tu)
    l_den = LABEL_MAP.get(loai_den)
    rel_name = REL_MAP.get(relationship, relationship)

    if not all([tu_node, l_tu, den_node, l_den, rel_name]):
        return Response({"error": "Thiếu thông tin"}, status=400)

    with Neo4jDriver.session() as s:
        if loai_den == "cam_xuc":
            s.run(f"""
                MERGE (a:`{l_tu}` {{tên: $tu_node}})
                MERGE (b:`{l_den}` {{loai: $den_node}})
                MERGE (a)-[:`{rel_name}`]->(b)
            """, tu_node=tu_node, den_node=den_node)
        else:
            s.run(f"""
                MERGE (a:`{l_tu}` {{tên: $tu_node}})
                MERGE (b:`{l_den}` {{tên: $den_node}})
                MERGE (a)-[:`{rel_name}`]->(b)
            """, tu_node=tu_node, den_node=den_node)

    return Response({"success": True, "message": f"Đã tạo: {tu_node} -[{rel_name}]-> {den_node}"})
# ── Xem toàn bộ graph ──────────────────────────────────────────────────────
@api_view(["GET"])
def get_graph_summary(request):
    if not check_auth(request):
        return Response({"error": "Unauthorized"}, status=401)
    with Neo4jDriver.session() as s:
        nodes = s.run("""
            MATCH (n) RETURN labels(n)[0] AS label, count(n) AS total
        """)
        rels = s.run("""
            MATCH ()-[r]->() RETURN type(r) AS rel, count(r) AS total
        """)
        return Response({
            "nodes": [dict(r) for r in nodes],
            "relationships": [dict(r) for r in rels],
        })
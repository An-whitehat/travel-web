#!/usr/bin/env python
"""
scripts/check_neo4j.py
──────────────────────
Chạy TRƯỚC khi start Django để kiểm tra schema thực tế.
Xác nhận đúng labels/relationships từ schema Cypher đã fix.

Usage:
    cd travel_emotion_backend
    python scripts/check_neo4j.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from dotenv import load_dotenv
load_dotenv()

from neo4j import GraphDatabase

URI      = os.getenv("NEO4J_URI",      "bolt://localhost:7687")
USER     = os.getenv("NEO4J_USER",     "neo4j")
PASSWORD = os.getenv("NEO4J_PASSWORD", "")
DATABASE = os.getenv("NEO4J_DATABASE", "neo4j")

# Labels và Relationships bắt buộc từ schema
REQUIRED_LABELS = ["Cảm_Xúc", "Địa_Điểm", "Hoạt_Động", "Người_Dùng", "Nhu_Cầu", "Đặc_Tính"]
REQUIRED_RELS   = ["PHÙ_HỢP_VỚI_CẢM_XÚC", "THỎA_MÃN_NHU_CẦU", "GỢI_Ý_CHO",
                   "DIỄN_RA_TẠI", "CÓ_ĐẶC_TÍNH", "ĐANG_CẢM_THẤY"]

print(f"\n{'='*60}")
print("  Travel Emotion — Neo4j Schema Checker")
print(f"{'='*60}")
print(f"  URI:  {URI}  |  DB: {DATABASE}\n")

try:
    driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD))
    with driver.session(database=DATABASE) as s:
        s.run("RETURN 1")
    print("✅ Kết nối Neo4j: OK\n")
except Exception as e:
    print(f"❌ Kết nối THẤT BẠI: {e}")
    sys.exit(1)

with driver.session(database=DATABASE) as s:

    labels = [r["label"]            for r in s.run("CALL db.labels()")]
    rels   = [r["relationshipType"] for r in s.run("CALL db.relationshipTypes()")]

    print(f"📦 Node Labels ({len(labels)}): {labels}\n")
    print(f"🔗 Relationships ({len(rels)}): {rels}\n")

    # Kiểm tra bắt buộc
    print("── Kiểm tra schema bắt buộc ──")
    all_ok = True
    for label in REQUIRED_LABELS:
        ok = label in labels
        icon = "✅" if ok else "❌"
        count = s.run(f"MATCH (n:`{label}`) RETURN count(n) AS c").single()["c"] if ok else 0
        print(f"  {icon} Node  :{label:<30} ({count} nodes)")
        if not ok: all_ok = False

    print()
    for rel in REQUIRED_RELS:
        ok = rel in rels
        icon = "✅" if ok else "❌"
        count = s.run(f"MATCH ()-[r:`{rel}`]->() RETURN count(r) AS c").single()["c"] if ok else 0
        print(f"  {icon} Rel   :{rel:<30} ({count} relationships)")
        if not ok: all_ok = False

    # Sample data
    print("\n── Sample Cảm_Xúc nodes ──")
    for r in s.run("MATCH (e:`Cảm_Xúc`) RETURN e LIMIT 6"):
        e = dict(r["e"])
        print(f"  {e.get('emoji','?')} {e.get('tên','?')!s:<15} | màu={e.get('màu','?')} | nhóm={e.get('nhóm','?')}")

    print("\n── Sample Địa_Điểm nodes ──")
    for r in s.run("MATCH (d:`Địa_Điểm`) RETURN d LIMIT 5"):
        d = dict(r["d"])
        print(f"  📍 {d.get('tên','?')!s:<25} | Loại={d.get('Loại_hình','?')}")

    print("\n── Sample PHÙ_HỢP_VỚI_CẢM_XÚC ──")
    rows = s.run("""
        MATCH (item)-[:`PHÙ_HỢP_VỚI_CẢM_XÚC`]->(e:`Cảm_Xúc`)
        RETURN labels(item)[0] AS loai, item.tên AS ten, e.tên AS cam_xuc
        LIMIT 6
    """).data()
    for row in rows:
        print(f"  ({row['loai']}) {row['ten']!s:<25} → {row['cam_xuc']}")

    print("\n── Sample GỢI_Ý_CHO ──")
    rows = s.run("""
        MATCH (a:`Người_Dùng`)-[r:`GỢI_Ý_CHO`]->(b:`Người_Dùng`)
        RETURN a.tên AS tu, b.tên AS den, r.lý_do AS ly_do
        LIMIT 4
    """).data()
    for row in rows:
        print(f"  {row['tu']} → {row['den']}: \"{row.get('ly_do','')[:60]}...\"")

    print(f"\n{'='*60}")
    if all_ok:
        print("  ✅ Schema OK — Django backend sẵn sàng kết nối!")
    else:
        print("  ⚠️  Một số nodes/rels còn thiếu.")
        print("  → Chạy file travel_emotion_schema_fixed.cypher trong Neo4j Browser.")
    print(f"{'='*60}\n")

driver.close()

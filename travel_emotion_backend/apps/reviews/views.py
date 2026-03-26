"""
apps/reviews/views.py
"""
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .neo4j_service import ReviewNeo4jService


@api_view(["POST"])
def submit_review(request):
    """
    POST /api/v1/reviews/submit/
    Body: {
        "ten_nguoi_dung": "Phúc",
        "ten_dia_diem": "Hồ muối khoáng đêm",
        "loai_doi_tuong": "dia_diem",  // hoặc "hoat_dong"
        "cam_xuc_khi_den": "Căng thẳng",
        "so_sao": 5,
        "comment": "Rất thư giãn!"
    }
    """
    data = request.data

    # Validate
    required = ["ten_nguoi_dung", "ten_dia_diem", "loai_doi_tuong",
                "cam_xuc_khi_den", "so_sao"]
    for field in required:
        if not data.get(field):
            return Response(
                {"success": False, "error": f"Thiếu trường: {field}"},
                status=status.HTTP_400_BAD_REQUEST
            )

    so_sao = int(data.get("so_sao", 0))
    if not 1 <= so_sao <= 5:
        return Response(
            {"success": False, "error": "Số sao phải từ 1 đến 5"},
            status=status.HTTP_400_BAD_REQUEST
        )

    result = ReviewNeo4jService.submit_review(
        ten_nguoi_dung = data["ten_nguoi_dung"],
        ten_dia_diem   = data["ten_dia_diem"],
        loai_doi_tuong = data["loai_doi_tuong"],
        cam_xuc_khi_den= data["cam_xuc_khi_den"],
        so_sao         = so_sao,
        comment        = data.get("comment", ""),
    )
    return Response(result, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def get_reviews(request, ten_dia_diem):
    """
    GET /api/v1/reviews/?ten=Hồ muối khoáng đêm
    """
    ten = request.query_params.get("ten", ten_dia_diem)
    reviews = ReviewNeo4jService.get_reviews(ten)
    stats   = ReviewNeo4jService.get_stats(ten)
    return Response({
        "success": True,
        "ten_dia_diem": ten,
        "stats":   stats,
        "reviews": reviews,
        "total":   len(reviews),
    })
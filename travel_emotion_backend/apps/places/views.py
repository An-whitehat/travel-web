"""
apps/places/views.py
"""
import logging
from urllib.parse import unquote
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .neo4j_service import PlaceNeo4jService

logger = logging.getLogger(__name__)


class PlacesByEmotionView(APIView):
    """
    GET /api/v1/places/?emotion=Căng thẳng&limit=10&offset=0
    GET /api/v1/places/?emotion=Bình yên&loai=Quán Ăn
    GET /api/v1/places/?emotion=Căng thẳng&dac_tinh=Trong nhà

    Response trả về CẢ Địa_Điểm VÀ Hoạt_Động, phân theo key riêng.
    """
    def get(self, request):
        emotion  = unquote(request.query_params.get("emotion", "")).strip()
        limit    = min(int(request.query_params.get("limit", 10)), 50)
        offset   = int(request.query_params.get("offset", 0))
        loai     = request.query_params.get("loai")
        dac_tinh = request.query_params.get("dac_tinh")

        if not emotion:
            return Response(
                {"success": False, "error": "Query param 'emotion' là bắt buộc. Ví dụ: ?emotion=Căng thẳng"},
                status=status.HTTP_400_BAD_REQUEST,
            )

        try:
            data = PlaceNeo4jService.get_by_emotion(
                cam_xuc=emotion, limit=limit, offset=offset,
                loai=loai, dac_tinh=dac_tinh,
            )
            return Response({
                "success":       True,
                "emotion":       emotion,
                "data":          data["results"],
                "dia_diem":      data["dia_diem"],
                "hoat_dong":     data["hoat_dong"],
                "total":         data["total"],
                "limit":         limit,
                "offset":        offset,
                "emotion_found": data["emotion_found"],
                "filters":       {"loai": loai, "dac_tinh": dac_tinh},
            })
        except Exception as e:
            logger.exception("PlacesByEmotionView error")
            return Response(
                {"success": False, "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class PlaceDetailView(APIView):
    """GET /api/v1/places/dia-diem/<ten>/"""
    def get(self, request, ten):
        ten = unquote(ten).strip()
        try:
            place = PlaceNeo4jService.get_dia_diem_by_ten(ten)
            if not place:
                return Response(
                    {"success": False, "error": f"Địa điểm '{ten}' không tồn tại."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            return Response({"success": True, "data": place})
        except Exception as e:
            logger.exception("PlaceDetailView error")
            return Response({"success": False, "error": str(e)}, status=500)


class ActivityDetailView(APIView):
    """GET /api/v1/places/hoat-dong/<ten>/"""
    def get(self, request, ten):
        ten = unquote(ten).strip()
        try:
            activity = PlaceNeo4jService.get_hoat_dong_by_ten(ten)
            if not activity:
                return Response(
                    {"success": False, "error": f"Hoạt động '{ten}' không tồn tại."},
                    status=status.HTTP_404_NOT_FOUND,
                )
            return Response({"success": True, "data": activity})
        except Exception as e:
            logger.exception("ActivityDetailView error")
            return Response({"success": False, "error": str(e)}, status=500)


class RecommendationsView(APIView):
    """
    GET /api/v1/places/recommendations/?nguoi=Phúc
    Gợi ý từ mạng xã hội — ai gợi ý, lý do gì, địa điểm/hoạt động nào.
    """
    def get(self, request):
        nguoi = unquote(request.query_params.get("nguoi", "Phúc")).strip()
        try:
            recs = PlaceNeo4jService.get_recommendations_with_reason(nguoi)
            return Response({
                "success":           True,
                "nguoi_duoc_goi_y": nguoi,
                "data":              recs,
                "total":             len(recs),
            })
        except Exception as e:
            logger.exception("RecommendationsView error")
            return Response({"success": False, "error": str(e)}, status=500)


class PlaceSearchView(APIView):
    """GET /api/v1/places/search/?q=<keyword>&limit=10"""
    def get(self, request):
        q     = unquote(request.query_params.get("q", "")).strip()
        limit = min(int(request.query_params.get("limit", 10)), 30)
        if len(q) < 2:
            return Response(
                {"success": False, "error": "Từ khoá phải có ít nhất 2 ký tự."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            results = PlaceNeo4jService.search(q, limit)
            return Response({"success": True, "data": results, "total": len(results), "query": q})
        except Exception as e:
            logger.exception("PlaceSearchView error")
            return Response({"success": False, "error": str(e)}, status=500)


class FilterOptionsView(APIView):
    """GET /api/v1/places/filters/ — Đặc_Tính + Loại_hình cho filter UI"""
    def get(self, request):
        try:
            return Response({
                "success": True,
                "data": {
                    "dac_tinh":  PlaceNeo4jService.get_all_dac_tinh(),
                    "loai_hinh": PlaceNeo4jService.get_all_loai_hinh(),
                },
            })
        except Exception as e:
            return Response({"success": False, "error": str(e)}, status=500)


class DacTinhFilterView(APIView):
    """GET /api/v1/places/dac-tinh/?ten=Trong nhà&emotion=Căng thẳng"""
    def get(self, request):
        dac_tinh = unquote(request.query_params.get("ten", "")).strip()
        cam_xuc  = unquote(request.query_params.get("emotion", "")).strip() or None
        if not dac_tinh:
            return Response(
                {"success": False, "error": "Query param 'ten' là bắt buộc."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            results = PlaceNeo4jService.get_by_dac_tinh(dac_tinh, cam_xuc)
            return Response({
                "success":  True,
                "dac_tinh": dac_tinh,
                "cam_xuc":  cam_xuc,
                "data":     results,
                "total":    len(results),
            })
        except Exception as e:
            return Response({"success": False, "error": str(e)}, status=500)

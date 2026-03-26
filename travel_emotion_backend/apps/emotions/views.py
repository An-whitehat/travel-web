"""
apps/emotions/views.py
"""
import logging
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .neo4j_service import EmotionNeo4jService

logger = logging.getLogger(__name__)


class EmotionListView(APIView):
    """
    GET /api/v1/emotions/
    Trả về tất cả Cảm_Xúc với số địa điểm + hoạt động liên quan.

    Response mẫu:
    {
      "success": true,
      "data": [
        {
          "tên": "Căng thẳng", "nhóm": "Tiêu cực",
          "màu": "#FCA5A1",   "emoji": "😤",
          "name": "Căng thẳng",   // alias cho Frontend
          "color": "#FCA5A1",     // alias cho Frontend
          "place_count": 5        // tổng Địa_Điểm + Hoạt_Động
        }
      ],
      "total": 6
    }
    """
    def get(self, request):
        try:
            emotions = EmotionNeo4jService.get_all()
            return Response({
                "success": True,
                "data":    emotions,
                "total":   len(emotions),
            })
        except Exception as e:
            logger.exception("EmotionListView error")
            return Response(
                {"success": False, "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )


class EmotionDetailView(APIView):
    """
    GET /api/v1/emotions/<ten>/
    Ví dụ: /api/v1/emotions/Căng thẳng/
            /api/v1/emotions/Bình yên/
    """
    def get(self, request, ten):
        try:
            # URL decode (browser encode dấu tiếng Việt)
            from urllib.parse import unquote
            ten_decoded = unquote(ten).strip()

            emotion = EmotionNeo4jService.get_by_ten(ten_decoded)
            if not emotion:
                return Response(
                    {"success": False, "error": f"Cảm xúc '{ten_decoded}' không tồn tại."},
                    status=status.HTTP_404_NOT_FOUND,
                )

            # Kèm nhu cầu liên quan
            nhu_cau = EmotionNeo4jService.get_nhu_cau_of_emotion(ten_decoded)
            emotion["nhu_cau_lien_quan"] = nhu_cau

            return Response({"success": True, "data": emotion})
        except Exception as e:
            logger.exception("EmotionDetailView error")
            return Response(
                {"success": False, "error": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

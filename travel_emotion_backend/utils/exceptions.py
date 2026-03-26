"""
utils/exceptions.py — Custom DRF exception handler
"""
import logging
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status

logger = logging.getLogger(__name__)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        response.data = {
            "success": False,
            "error": {
                "code": response.status_code,
                "message": _flatten_errors(response.data),
            },
        }
        return response

    # Unhandled exceptions
    logger.exception("Unhandled exception in %s", context.get("view"))
    return Response(
        {"success": False, "error": {"code": 500, "message": "Lỗi server nội bộ."}},
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )


def _flatten_errors(data):
    if isinstance(data, list):
        return " ".join(str(e) for e in data)
    if isinstance(data, dict):
        msgs = []
        for v in data.values():
            msgs.append(_flatten_errors(v))
        return " ".join(msgs)
    return str(data)

from rest_framework.views import exception_handler


def custom_exception_handler(exc, context):
    """Normalize DRF error responses with consistent error envelope."""
    response = exception_handler(exc, context)
    if response is not None:
        detail = response.data
        message = "Request failed."
        if isinstance(detail, dict) and "detail" in detail:
            message = str(detail["detail"])
        elif isinstance(detail, dict):
            first_key = next(iter(detail), None)
            if first_key is not None:
                val = detail[first_key]
                message = f"{first_key}: {val[0] if isinstance(val, list) and val else val}"
        elif isinstance(detail, list) and detail:
            message = str(detail[0])

        response.data = {
            "success": False,
            "message": message,
            "errors": detail,
            "status_code": response.status_code,
        }
    return response

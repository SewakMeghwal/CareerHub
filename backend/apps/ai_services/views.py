from django.conf import settings
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from .ai_assistant import ask_career_assistant
from .providers.base import AIConfigurationError, AIProviderError, AIQuotaExceededError
from .providers.openai_compat import is_ai_configured


class AIStatusView(APIView):
    """Report whether an AI provider is configured without exposing secrets."""

    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        configured = is_ai_configured()
        return Response(
            {
                "ai_configured": configured,
                "provider": settings.AI_PROVIDER if configured else "disabled",
                "model": settings.AI_MODEL if configured else None,
                "daily_quota": settings.AI_DAILY_USER_QUOTA,
                "message": (
                    "AI provider is configured and ready."
                    if configured
                    else "AI features require setting AI_API_KEY in backend environment variables."
                ),
            }
        )


class AICareerAssistantView(APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "ai"

    def post(self, request):
        message = (request.data.get("message") or "").strip()
        history = request.data.get("history") or []
        if not message:
            return Response(
                {"detail": "Message cannot be empty."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            result = ask_career_assistant(request.user, message=message, history=history)
            return Response({"ai_configured": True, **result})
        except AIConfigurationError as exc:
            return Response(
                {"ai_configured": False, "detail": str(exc)},
                status=status.HTTP_503_SERVICE_UNAVAILABLE,
            )
        except AIQuotaExceededError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_429_TOO_MANY_REQUESTS)
        except AIProviderError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_502_BAD_GATEWAY)

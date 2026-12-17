from datetime import timedelta
from decimal import Decimal
from django.conf import settings
from django.utils import timezone

from .models import AIUsageLog
from .providers.base import AIProviderError, AIQuotaExceededError, AIResponse
from .providers.openai_compat import get_ai_provider


def check_and_invoke_ai(
    user,
    feature: str,
    system_prompt: str,
    user_prompt: str,
    json_mode: bool = False,
    temperature: float = 0.3,
) -> AIResponse:
    """Enforce daily per-user quota, invoke the configured AI provider, and log token usage."""
    quota = int(getattr(settings, "AI_DAILY_USER_QUOTA", 50))
    since = timezone.now() - timedelta(hours=24)
    used_today = AIUsageLog.objects.filter(user=user, created_at__gte=since, success=True).count()
    if used_today >= quota:
        raise AIQuotaExceededError(
            f"Daily AI quota ({quota} requests/24h) reached. Please try again later."
        )

    provider = get_ai_provider()
    try:
        resp = provider.generate(
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            json_mode=json_mode,
            temperature=temperature,
        )
        # Approximate blended token cost tracking ($0.50 per 1M tokens baseline)
        cost = Decimal(resp.total_tokens) * Decimal("0.0000005")
        AIUsageLog.objects.create(
            user=user,
            feature=feature,
            provider=resp.provider,
            model=resp.model,
            prompt_tokens=resp.prompt_tokens,
            completion_tokens=resp.completion_tokens,
            total_tokens=resp.total_tokens,
            estimated_cost_usd=cost,
            success=True,
        )
        return resp
    except AIProviderError as exc:
        AIUsageLog.objects.create(
            user=user,
            feature=feature,
            provider=getattr(settings, "AI_PROVIDER", ""),
            model=getattr(settings, "AI_MODEL", ""),
            success=False,
            error_message=str(exc),
        )
        raise

import json
import httpx
from django.conf import settings

from .base import AIProviderError, AIResponse, BaseAIProvider


def extract_json_payload(raw_text: str):
    """Parse JSON safely, stripping optional markdown code fences."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()
    return json.loads(cleaned)


class OpenAICompatibleProvider(BaseAIProvider):
    """Provider supporting OpenAI, Groq, OpenRouter, Together, vLLM, and compatible chat-completions APIs."""

    def __init__(self, api_key: str, base_url: str, model: str, timeout: int = 30):
        self.api_key = api_key
        self.base_url = base_url.rstrip("/")
        self.model = model
        self.timeout = timeout

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = False,
        temperature: float = 0.3,
    ) -> AIResponse:
        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload = {
            "model": self.model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        }
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        try:
            response = httpx.post(url, headers=headers, json=payload, timeout=float(self.timeout))
        except httpx.TimeoutException as exc:
            raise AIProviderError("AI provider request timed out.") from exc
        except httpx.HTTPError as exc:
            raise AIProviderError(f"AI provider network error: {exc}") from exc

        if response.status_code == 429:
            raise AIProviderError("AI provider rate limit exceeded. Please try again shortly.")
        if response.status_code >= 400:
            raise AIProviderError(f"AI provider error ({response.status_code}): {response.text[:300]}")

        try:
            data = response.json()
            content = data["choices"][0]["message"]["content"]
            usage = data.get("usage") or {}
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise AIProviderError("Invalid response payload from AI provider.") from exc

        parsed = None
        if json_mode:
            try:
                parsed = extract_json_payload(content)
            except ValueError as exc:
                raise AIProviderError("AI provider returned malformed JSON.") from exc

        return AIResponse(
            text=content,
            parsed_json=parsed,
            prompt_tokens=int(usage.get("prompt_tokens", 0)),
            completion_tokens=int(usage.get("completion_tokens", 0)),
            total_tokens=int(usage.get("total_tokens", 0)),
            provider="openai_compatible",
            model=self.model,
        )


class GeminiProvider(BaseAIProvider):
    """Provider supporting Google Gemini REST API."""

    def __init__(self, api_key: str, model: str = "gemini-2.0-flash", timeout: int = 30):
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = False,
        temperature: float = 0.3,
    ) -> AIResponse:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        payload = {
            "systemInstruction": {"parts": [{"text": system_prompt}]},
            "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
            "generationConfig": {"temperature": temperature},
        }
        if json_mode:
            payload["generationConfig"]["responseMimeType"] = "application/json"

        try:
            response = httpx.post(
                url,
                params={"key": self.api_key},
                json=payload,
                timeout=float(self.timeout),
            )
        except httpx.TimeoutException as exc:
            raise AIProviderError("Gemini API request timed out.") from exc
        except httpx.HTTPError as exc:
            raise AIProviderError(f"Gemini API network error: {exc}") from exc

        if response.status_code == 429:
            raise AIProviderError("Gemini API rate limit exceeded. Please retry shortly.")
        if response.status_code >= 400:
            raise AIProviderError(f"Gemini API error ({response.status_code}): {response.text[:300]}")

        try:
            data = response.json()
            content = data["candidates"][0]["content"]["parts"][0]["text"]
            usage = data.get("usageMetadata") or {}
        except (ValueError, KeyError, IndexError, TypeError) as exc:
            raise AIProviderError("Invalid response payload from Gemini API.") from exc

        parsed = None
        if json_mode:
            try:
                parsed = extract_json_payload(content)
            except ValueError as exc:
                raise AIProviderError("Gemini API returned malformed JSON.") from exc

        prompt_tok = int(usage.get("promptTokenCount", 0))
        comp_tok = int(usage.get("candidatesTokenCount", 0))
        return AIResponse(
            text=content,
            parsed_json=parsed,
            prompt_tokens=prompt_tok,
            completion_tokens=comp_tok,
            total_tokens=int(usage.get("totalTokenCount", prompt_tok + comp_tok)),
            provider="gemini",
            model=self.model,
        )


def is_ai_configured() -> bool:
    provider = getattr(settings, "AI_PROVIDER", "disabled").lower()
    api_key = (getattr(settings, "AI_API_KEY", "") or "").strip()
    return provider != "disabled" and bool(api_key)


def get_ai_provider() -> BaseAIProvider:
    from .base import AIConfigurationError

    provider_name = (getattr(settings, "AI_PROVIDER", "openai_compatible") or "").lower()
    api_key = (getattr(settings, "AI_API_KEY", "") or "").strip()
    model = getattr(settings, "AI_MODEL", "gpt-4o-mini")
    timeout = int(getattr(settings, "AI_TIMEOUT_SECONDS", 30))

    if provider_name == "disabled" or not api_key:
        raise AIConfigurationError(
            "AI provider is not configured. Set AI_PROVIDER and AI_API_KEY in environment variables."
        )
    if provider_name == "gemini":
        return GeminiProvider(api_key=api_key, model=model, timeout=timeout)
    return OpenAICompatibleProvider(
        api_key=api_key,
        base_url=getattr(settings, "AI_API_BASE_URL", "https://api.openai.com/v1"),
        model=model,
        timeout=timeout,
    )

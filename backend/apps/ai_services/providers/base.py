from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional


class AIConfigurationError(Exception):
    """Raised when AI provider credentials or configuration are missing."""


class AIQuotaExceededError(Exception):
    """Raised when a user exceeds their daily AI quota."""


class AIProviderError(Exception):
    """Raised when the upstream AI provider fails, times out, or returns invalid output."""


@dataclass
class AIResponse:
    text: str
    parsed_json: Optional[Any] = None
    prompt_tokens: int = 0
    completion_tokens: int = 0
    total_tokens: int = 0
    provider: str = ""
    model: str = ""


class BaseAIProvider(ABC):
    """Abstract interface for provider-independent LLM integration."""

    @abstractmethod
    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        json_mode: bool = False,
        temperature: float = 0.3,
    ) -> AIResponse:
        raise NotImplementedError

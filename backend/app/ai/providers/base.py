"""LLM provider abstraction and structured output contract."""

from abc import ABC, abstractmethod
from typing import Any

from pydantic import BaseModel, Field


class LLMResponse(BaseModel):
    provider: str
    model: str
    configured: bool
    content: str
    structured: dict[str, Any] = Field(default_factory=dict)
    mode: str = "live_llm"


class LLMProvider(ABC):
    name: str = "base"

    @abstractmethod
    def is_configured(self) -> bool:
        """Return True if API key or local endpoint is configured."""

    @abstractmethod
    def health(self) -> dict[str, Any]:
        """Return provider status without leaking secrets."""

    @abstractmethod
    async def generate_structured(
        self, system_prompt: str, user_prompt: str, context: dict[str, Any]
    ) -> LLMResponse:
        """Generate structured research synthesis when configured."""

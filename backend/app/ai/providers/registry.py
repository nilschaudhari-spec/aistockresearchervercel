"""Multi-provider LLM registry."""

from app.ai.providers.anthropic_provider import AnthropicProvider
from app.ai.providers.base import LLMProvider
from app.ai.providers.gemini_provider import GeminiProvider
from app.ai.providers.ollama_provider import OllamaProvider
from app.ai.providers.openai_provider import OpenAIProvider
from app.core.config import get_settings


class LLMProviderRegistry:
    def __init__(self) -> None:
        self._providers: dict[str, LLMProvider] = {
            "openai": OpenAIProvider(),
            "anthropic": AnthropicProvider(),
            "gemini": GeminiProvider(),
            "ollama": OllamaProvider(),
        }

    def get(self, name: str | None = None) -> LLMProvider:
        key = name or get_settings().default_ai_provider
        return self._providers.get(key, self._providers["openai"])

    def status_all(self) -> list[dict]:
        return [p.health() for p in self._providers.values()]


def get_llm_registry() -> LLMProviderRegistry:
    return LLMProviderRegistry()

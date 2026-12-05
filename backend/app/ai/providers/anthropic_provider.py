"""Anthropic LLM provider adapter."""

import httpx

from app.ai.providers.base import LLMProvider, LLMResponse
from app.core.config import get_settings
from app.core.exceptions import ProviderNotConfiguredError


class AnthropicProvider(LLMProvider):
    name = "anthropic"

    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.anthropic_api_key.strip()
        self.model = settings.anthropic_model

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def health(self) -> dict:
        return {
            "provider": self.name,
            "model": self.model,
            "configured": self.is_configured(),
            "status": "ready" if self.is_configured() else "unconfigured",
        }

    async def generate_structured(
        self, system_prompt: str, user_prompt: str, context: dict
    ) -> LLMResponse:
        if not self.is_configured():
            raise ProviderNotConfiguredError(self.name)
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": self.api_key,
                    "anthropic-version": "2023-06-01",
                },
                json={
                    "model": self.model,
                    "max_tokens": 1024,
                    "system": system_prompt,
                    "messages": [{"role": "user", "content": f"{user_prompt}\nContext: {context}"}],
                },
            )
            resp.raise_for_status()
            text = resp.json()["content"][0]["text"]
            return LLMResponse(provider=self.name, model=self.model, configured=True, content=text)

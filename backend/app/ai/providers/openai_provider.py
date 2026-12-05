"""OpenAI LLM provider adapter."""

import httpx

from app.ai.providers.base import LLMProvider, LLMResponse
from app.core.config import get_settings
from app.core.exceptions import ProviderNotConfiguredError


class OpenAIProvider(LLMProvider):
    name = "openai"

    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.openai_api_key.strip()
        self.model = settings.openai_model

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
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}"},
                json={
                    "model": self.model,
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": f"{user_prompt}\nContext: {context}"},
                    ],
                    "temperature": 0.1,
                },
            )
            resp.raise_for_status()
            text = resp.json()["choices"][0]["message"]["content"]
            return LLMResponse(provider=self.name, model=self.model, configured=True, content=text)

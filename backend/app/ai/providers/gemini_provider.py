"""Google Gemini LLM provider adapter."""

import httpx

from app.ai.providers.base import LLMProvider, LLMResponse
from app.core.config import get_settings
from app.core.exceptions import ProviderNotConfiguredError


class GeminiProvider(LLMProvider):
    name = "gemini"

    def __init__(self) -> None:
        settings = get_settings()
        self.api_key = settings.gemini_api_key.strip()
        self.model = settings.gemini_model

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
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                url,
                params={"key": self.api_key},
                json={
                    "contents": [
                        {"parts": [{"text": f"{system_prompt}\n\n{user_prompt}\nContext: {context}"}]}
                    ]
                },
            )
            resp.raise_for_status()
            text = resp.json()["candidates"][0]["content"]["parts"][0]["text"]
            return LLMResponse(provider=self.name, model=self.model, configured=True, content=text)

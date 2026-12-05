"""Local Ollama LLM provider adapter."""

import httpx

from app.ai.providers.base import LLMProvider, LLMResponse
from app.core.config import get_settings
from app.core.exceptions import ProviderNotConfiguredError


class OllamaProvider(LLMProvider):
    name = "ollama"

    def __init__(self) -> None:
        settings = get_settings()
        self.base_url = settings.ollama_base_url.strip().rstrip("/")
        self.model = settings.ollama_model

    def is_configured(self) -> bool:
        return bool(self.base_url)

    def health(self) -> dict:
        return {
            "provider": self.name,
            "model": self.model,
            "base_url": self.base_url,
            "configured": self.is_configured(),
            "status": "configured_local" if self.is_configured() else "unconfigured",
        }

    async def generate_structured(
        self, system_prompt: str, user_prompt: str, context: dict
    ) -> LLMResponse:
        if not self.is_configured():
            raise ProviderNotConfiguredError(self.name)
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                resp = await client.post(
                    f"{self.base_url}/api/generate",
                    json={
                        "model": self.model,
                        "prompt": f"{system_prompt}\n\n{user_prompt}\n{context}",
                        "stream": False,
                    },
                )
                resp.raise_for_status()
                text = resp.json().get("response", "")
                return LLMResponse(provider=self.name, model=self.model, configured=True, content=text)
        except Exception as exc:
            raise ProviderNotConfiguredError(self.name, {"error": str(exc)}) from exc

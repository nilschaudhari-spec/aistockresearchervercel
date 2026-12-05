"""Market data TTL cache using Redis when available, with deterministic in-memory fallback."""

import json
import time
from typing import Any

from app.core.config import get_settings
from app.utils.serialization import safe_json_dumps


class MarketDataCache:
    """Async cache wrapper for quotes, historical slices, and indicator outputs."""

    def __init__(self) -> None:
        self._memory: dict[str, tuple[float, str]] = {}

    async def _get_redis(self):
        settings = get_settings()
        if settings.app_env == "test":
            return None
        try:
            import redis.asyncio as aioredis

            client = aioredis.from_url(settings.redis_url, decode_responses=True)
            await client.ping()
            return client
        except Exception:
            return None

    async def get(self, key: str) -> Any | None:
        r = await self._get_redis()
        if r is not None:
            try:
                raw = await r.get(key)
                return json.loads(raw) if raw else None
            except Exception:
                pass
            finally:
                try:
                    await r.aclose()
                except Exception:
                    pass

        entry = self._memory.get(key)
        if not entry:
            return None
        expires_at, raw = entry
        if time.monotonic() > expires_at:
            self._memory.pop(key, None)
            return None
        return json.loads(raw)

    async def set(self, key: str, value: Any, ttl_seconds: int = 60) -> None:
        payload = safe_json_dumps(value)
        r = await self._get_redis()
        if r is not None:
            try:
                await r.setex(key, ttl_seconds, payload)
                return
            except Exception:
                pass
            finally:
                try:
                    await r.aclose()
                except Exception:
                    pass
        self._memory[key] = (time.monotonic() + ttl_seconds, payload)

    async def clear(self) -> None:
        self._memory.clear()


market_cache = MarketDataCache()

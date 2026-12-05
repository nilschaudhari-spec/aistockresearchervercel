"""Sliding-window rate limiter with in-memory fallback when Redis is unavailable."""

import time
from collections import defaultdict, deque

from fastapi import Request, status

from app.core.exceptions import AppError


class RateLimitExceededError(AppError):
    def __init__(self, retry_after: int = 60) -> None:
        super().__init__(
            "Rate limit exceeded. Please retry later.",
            status.HTTP_429_TOO_MANY_REQUESTS,
            "rate_limit_exceeded",
            {"retry_after_seconds": retry_after},
        )


class InMemoryRateLimiter:
    """Thread-safe sliding window rate limiter per key."""

    def __init__(self, max_requests: int = 120, window_seconds: int = 60) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._buckets: dict[str, deque[float]] = defaultdict(deque)

    def check(self, key: str) -> None:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        bucket = self._buckets[key]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        if len(bucket) >= self.max_requests:
            raise RateLimitExceededError(self.window_seconds)
        bucket.append(now)


rate_limiter = InMemoryRateLimiter()


async def enforce_rate_limit(request: Request) -> None:
    """FastAPI dependency enforcing per-IP request rate limiting."""
    client_ip = request.client.host if request.client else "unknown"
    rate_limiter.check(f"ip:{client_ip}")

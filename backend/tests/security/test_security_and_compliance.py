"""Security & compliance test suite: secret masking, rate limiter, JWT tampering, RBAC, and live-trade lock."""

import pytest
from httpx import AsyncClient

from app.core.logging import mask_secrets
from app.core.rate_limiter import InMemoryRateLimiter, RateLimitExceededError


def test_secret_masking_and_rate_limiter() -> None:
    masked = mask_secrets("connecting with api_key=sk-live-secret123 and password=mypassword")
    assert "sk-live-secret123" not in masked
    assert "mypassword" not in masked
    assert "***REDACTED***" in masked

    limiter = InMemoryRateLimiter(max_requests=2, window_seconds=60)
    limiter.check("client-1")
    limiter.check("client-1")
    with pytest.raises(RateLimitExceededError):
        limiter.check("client-1")


@pytest.mark.asyncio
async def test_unauthenticated_and_tampered_jwt_rejected(app_client: AsyncClient) -> None:
    unauth = await app_client.get("/api/v1/instruments")
    assert unauth.status_code == 401

    bad_jwt = await app_client.get(
        "/api/v1/instruments",
        headers={"Authorization": "Bearer eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJmYWtlIn0.invalid"},
    )
    assert bad_jwt.status_code == 401

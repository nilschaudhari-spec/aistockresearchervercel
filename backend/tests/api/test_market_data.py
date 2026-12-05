"""API tests for Instrument Master and Market Data ingestion/retrieval."""

import pytest
from httpx import AsyncClient

from app.services.market_data_service import generate_sample_ohlcv


@pytest.mark.asyncio
async def test_instruments_and_market_data_flow(app_client: AsyncClient) -> None:
    await app_client.post(
        "/api/v1/auth/register",
        json={"email": "user@example.com", "full_name": "Test User", "password": "Password123!"},
    )
    login = await app_client.post(
        "/api/v1/auth/login",
        json={"email": "user@example.com", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # Seeded NSE/BSE/MCX instruments
    inst_res = await app_client.get("/api/v1/instruments?exchange=MCX", headers=headers)
    assert inst_res.status_code == 200
    symbols = [x["canonical_symbol"] for x in inst_res.json()]
    assert "MCX:GOLD" in symbols

    # Provider health shows unconfigured cleanly
    prov_res = await app_client.get("/api/v1/market-data/providers/health", headers=headers)
    assert prov_res.status_code == 200
    assert any(p["status"] == "unconfigured" for p in prov_res.json())

    # Idempotent candle ingestion
    sample_bars = [b.model_dump(mode="json") for b in generate_sample_ohlcv("NSE:RELIANCE", days=30)]
    ingest_res = await app_client.post(
        "/api/v1/market-data/candles/ingest",
        json={"canonical_symbol": "NSE:RELIANCE", "timeframe": "1D", "bars": sample_bars},
        headers=headers,
    )
    assert ingest_res.status_code == 200
    assert ingest_res.json()["inserted"] == 30

    # Re-ingesting same bars inserts 0 (idempotent)
    ingest_again = await app_client.post(
        "/api/v1/market-data/candles/ingest",
        json={"canonical_symbol": "NSE:RELIANCE", "timeframe": "1D", "bars": sample_bars},
        headers=headers,
    )
    assert ingest_again.status_code == 200
    assert ingest_again.json()["inserted"] == 0

    # Fetch candles and quote with explicit freshness
    candles_res = await app_client.get("/api/v1/market-data/candles/NSE:RELIANCE?timeframe=1D", headers=headers)
    assert candles_res.status_code == 200
    assert candles_res.json()["count"] == 30

    quote_res = await app_client.get("/api/v1/market-data/quote/NSE:RELIANCE", headers=headers)
    assert quote_res.status_code == 200
    assert quote_res.json()["freshness"]["is_delayed"] is True

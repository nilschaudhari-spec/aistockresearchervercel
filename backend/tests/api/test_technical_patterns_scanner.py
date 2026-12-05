"""API tests for technical analysis, pattern recognition, and market scanner."""

import pytest
from httpx import AsyncClient

from app.services.market_data_service import generate_sample_ohlcv


@pytest.mark.asyncio
async def test_technical_patterns_and_scanner_apis(app_client: AsyncClient) -> None:
    await app_client.post(
        "/api/v1/auth/register",
        json={"email": "analyst@example.com", "full_name": "Analyst", "password": "Password123!"},
    )
    login = await app_client.post(
        "/api/v1/auth/login",
        json={"email": "analyst@example.com", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # Ingest sample data for two NSE stocks
    for sym, px in [("NSE:RELIANCE", 2500.0), ("NSE:TCS", 3900.0)]:
        bars = [b.model_dump(mode="json") for b in generate_sample_ohlcv(sym, days=60, start_price=px)]
        res = await app_client.post(
            "/api/v1/market-data/candles/ingest",
            json={"canonical_symbol": sym, "timeframe": "1D", "bars": bars},
            headers=headers,
        )
        assert res.status_code == 200

    # Technical analysis endpoint
    ta_res = await app_client.get("/api/v1/technical-analysis/NSE:RELIANCE?timeframe=1D", headers=headers)
    assert ta_res.status_code == 200
    ta_json = ta_res.json()
    assert ta_json["indicators"]["rsi_14"] is not None
    assert ta_json["indicators"]["supertrend"] is not None
    assert len(ta_json["support_levels"]) >= 1

    # Pattern recognition endpoint
    pat_res = await app_client.get("/api/v1/patterns/NSE:RELIANCE?timeframe=1D", headers=headers)
    assert pat_res.status_code == 200
    assert "pattern_score" in pat_res.json()

    # Scanner profiles & run
    prof_res = await app_client.get("/api/v1/scanner/profiles", headers=headers)
    assert prof_res.status_code == 200
    assert len(prof_res.json()) >= 5

    scan_res = await app_client.post(
        "/api/v1/scanner/run",
        json={"filters": {"exchanges": ["NSE"], "timeframe": "1D"}, "page": 1, "page_size": 10},
        headers=headers,
    )
    assert scan_res.status_code == 200
    assert scan_res.json()["total"] == 2

    # Save scan profile & export CSV
    save_res = await app_client.post(
        "/api/v1/scanner/saved",
        json={"name": "My NSE Scan", "category": "swing", "filters": {"exchanges": ["NSE"]}},
        headers=headers,
    )
    assert save_res.status_code == 201

    csv_res = await app_client.post(
        "/api/v1/scanner/export/csv",
        json={"filters": {"exchanges": ["NSE"]}},
        headers=headers,
    )
    assert csv_res.status_code == 200
    assert "NSE:RELIANCE" in csv_res.text

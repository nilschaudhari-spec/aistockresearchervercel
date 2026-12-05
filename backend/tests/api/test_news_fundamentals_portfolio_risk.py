"""API tests for News, Fundamentals, Portfolio, Watchlists, Risk, and Derivatives."""

import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_news_fundamentals_portfolio_and_risk_apis(app_client: AsyncClient) -> None:
    await app_client.post(
        "/api/v1/auth/register",
        json={"email": "pm@example.com", "full_name": "PM", "password": "Password123!"},
    )
    login = await app_client.post(
        "/api/v1/auth/login",
        json={"email": "pm@example.com", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # News ingest + deduplication
    news_res = await app_client.post(
        "/api/v1/news/ingest",
        json={
            "items": [
                {"title": "TCS wins major banking order", "summary": "Strong growth outlook", "source": "Mint"},
                {"title": "TCS wins major banking order", "summary": "Duplicate", "source": "Mint"},
            ]
        },
        headers=headers,
    )
    assert news_res.status_code == 200
    assert news_res.json()["inserted"] == 1
    assert news_res.json()["deduplicated"] == 1

    get_news = await app_client.get("/api/v1/news?symbol=NSE:TCS", headers=headers)
    assert get_news.status_code == 200
    assert get_news.json()["count"] == 1

    # Fundamentals
    fund_res = await app_client.post(
        "/api/v1/fundamentals/analyze",
        json={
            "canonical_symbol": "NSE:TCS",
            "metrics": {
                "revenue": 100000,
                "prev_revenue": 90000,
                "ebitda": 25000,
                "net_profit": 18000,
                "eps": 100,
                "prev_eps": 88,
                "equity": 50000,
                "total_debt": 2000,
                "operating_cash_flow": 20000,
                "capex": 2000,
                "price": 3500,
                "shares": 1000,
            },
        },
        headers=headers,
    )
    assert fund_res.status_code == 200
    assert fund_res.json()["fundamental_score"] > 50.0

    # Portfolio & Watchlist
    port_res = await app_client.post(
        "/api/v1/portfolio",
        json={"name": "Core India Portfolio", "cash_balance": 500000.0},
        headers=headers,
    )
    assert port_res.status_code == 201
    pid = port_res.json()["id"]

    hold_res = await app_client.post(
        f"/api/v1/portfolio/{pid}/holdings",
        json={"canonical_symbol": "NSE:TCS", "quantity": 10, "average_price": 3800.0, "sector": "IT"},
        headers=headers,
    )
    assert hold_res.status_code == 200
    assert hold_res.json()["performance"]["total_invested"] == 38000.0

    wl_res = await app_client.post(
        "/api/v1/watchlists",
        json={"name": "Nifty Focus", "symbols": ["NSE:RELIANCE", "NSE:TCS"]},
        headers=headers,
    )
    assert wl_res.status_code == 201

    # Risk & Greeks
    risk_res = await app_client.post(
        "/api/v1/risk/evaluate-trade",
        json={"canonical_symbol": "NSE:TCS", "entry_price": 3800, "stop_loss": 3650, "target_price": 4200},
        headers=headers,
    )
    assert risk_res.status_code == 200
    assert risk_res.json()["approved"] is True

    greeks_res = await app_client.post(
        "/api/v1/risk/derivatives/greeks",
        json={"spot": 24500, "strike": 24500, "days_to_expiry": 7, "iv": 0.15, "option_type": "CE"},
        headers=headers,
    )
    assert greeks_res.status_code == 200
    assert greeks_res.json()["theoretical_price"] > 0

"""Tests for LangGraph human-approval, expanded derivatives/regime/report/metrics APIs, backtest enhancements, and WebSocket."""

import pytest
from fastapi.testclient import TestClient
from httpx import AsyncClient

from app.backtesting.engine import run_backtest
from app.main import create_app
from app.services.market_data_service import generate_sample_ohlcv


def test_backtest_corporate_actions_rollover_and_benchmark() -> None:
    bars = generate_sample_ohlcv("NSE:RELIANCE", days=80, start_price=2400.0)
    bench = generate_sample_ohlcv("NSE:NIFTY50", days=80, start_price=24000.0)
    split_day = bars[45].timestamp.date().isoformat()
    res = run_backtest(
        bars,
        {
            "fast_ema": 5,
            "slow_ema": 15,
            "rsi_entry_min": 35.0,
            "futures_rollover_bars": 20,
            "corporate_actions": {split_day: {"split_ratio": 2.0, "dividend": 5.0}},
        },
        initial_capital=500_000.0,
        benchmark_bars=bench,
    )
    assert res["metrics"]["benchmark_return_pct"] is not None
    assert res["metrics"]["alpha_pct"] is not None
    assert res["rollover_events"] >= 1


def test_websocket_market_endpoint() -> None:
    app = create_app()
    with TestClient(app) as client:
        with client.websocket_connect("/ws/market") as ws:
            hello = ws.receive_json()
            assert hello["type"] == "connected"
            ws.send_text("subscribe:NSE:RELIANCE")
            ack = ws.receive_json()
            assert ack["type"] == "ack"


@pytest.mark.asyncio
async def test_langgraph_human_approval_and_new_endpoints(app_client: AsyncClient) -> None:
    await app_client.post(
        "/api/v1/auth/register",
        json={"email": "lead2@example.com", "full_name": "Lead Two", "password": "Password123!"},
    )
    login = await app_client.post(
        "/api/v1/auth/login",
        json={"email": "lead2@example.com", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # Seed sample data
    await app_client.post("/api/v1/admin/seed-sample-market-data", headers=headers)

    # Preferences endpoint
    pref = await app_client.patch(
        "/api/v1/users/me/preferences",
        json={"preferences": {"default_exchange": "MCX"}},
        headers=headers,
    )
    assert pref.status_code == 200
    assert pref.json()["preferences"]["default_exchange"] == "MCX"

    # Market regime & market summary
    reg = await app_client.get("/api/v1/market-data/regime", headers=headers)
    assert reg.status_code == 200
    assert "regime" in reg.json()

    ms = await app_client.get("/api/v1/research/market-summary", headers=headers)
    assert ms.status_code == 200
    assert "top_gainers" in ms.json()

    # Derivatives: futures, iv, payoff
    fut = await app_client.post(
        "/api/v1/risk/derivatives/futures",
        json={"spot": 24500, "futures_price": 24580, "price_change_pct": 1.1, "oi_change_pct": 3.5},
        headers=headers,
    )
    assert fut.status_code == 200
    assert fut.json()["buildup"] == "long_buildup"

    iv = await app_client.post(
        "/api/v1/risk/derivatives/iv",
        json={"market_price": 320.0, "spot": 24500, "strike": 24500, "days_to_expiry": 14, "option_type": "CE"},
        headers=headers,
    )
    assert iv.status_code == 200
    assert iv.json()["implied_volatility_pct"] > 0

    payoff = await app_client.post(
        "/api/v1/risk/derivatives/payoff",
        json={"spot": 24500, "legs": [{"side": "BUY", "option_type": "CE", "strike": 24500, "premium": 200, "quantity": 75}]},
        headers=headers,
    )
    assert payoff.status_code == 200
    assert len(payoff.json()["payoff_curve"]) > 10

    # Portfolio report
    p = await app_client.post("/api/v1/portfolio", json={"name": "Test Port", "cash_balance": 500000}, headers=headers)
    pid = p.json()["id"]
    rep = await app_client.get(f"/api/v1/portfolio/{pid}/report", headers=headers)
    assert rep.status_code == 200
    assert "disclaimer" in rep.json()

    # Backtesting with benchmark & history endpoint
    bt = await app_client.post(
        "/api/v1/backtesting/run",
        json={"canonical_symbol": "NSE:RELIANCE", "benchmark_symbol": "NSE:NIFTY50"},
        headers=headers,
    )
    assert bt.status_code == 200
    assert bt.json()["metrics"]["benchmark_return_pct"] is not None

    hist = await app_client.get("/api/v1/backtesting/history", headers=headers)
    assert hist.status_code == 200
    assert len(hist.json()) == 1

    # Human approval workflow via LangGraph
    wf = await app_client.post(
        "/api/v1/research/run",
        json={
            "canonical_symbol": "NSE:RELIANCE",
            "request_text": "Human-reviewed full research",
            "require_human_approval": True,
        },
        headers=headers,
    )
    assert wf.status_code == 200
    assert wf.json()["status"] == "awaiting_human_approval"
    assert wf.json()["report_id"] is None

    wf_id = wf.json()["workflow_id"]
    app_res = await app_client.post(
        f"/api/v1/research/workflows/{wf_id}/approve",
        json={"approved": True, "reviewer_notes": "Evidence verified"},
        headers=headers,
    )
    assert app_res.status_code == 200
    assert app_res.json()["status"] == "completed"
    assert app_res.json()["report_id"] is not None

    # Metrics endpoint
    met = await app_client.get("/metrics")
    assert met.status_code == 200
    assert "stock_researcher_live_trading_enabled 0" in met.text

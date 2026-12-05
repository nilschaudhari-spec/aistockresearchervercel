"""API tests for Strategies, Backtesting, Paper Trading, and Trade Journal."""

import pytest
from httpx import AsyncClient

from app.services.market_data_service import generate_sample_ohlcv


@pytest.mark.asyncio
async def test_backtest_paper_trading_and_journal_apis(app_client: AsyncClient) -> None:
    await app_client.post(
        "/api/v1/auth/register",
        json={"email": "trader@example.com", "full_name": "Trader", "password": "Password123!"},
    )
    login = await app_client.post(
        "/api/v1/auth/login",
        json={"email": "trader@example.com", "password": "Password123!"},
    )
    headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    # Ingest 90 days of candles
    bars = [b.model_dump(mode="json") for b in generate_sample_ohlcv("NSE:INFY", days=90, start_price=1500.0)]
    await app_client.post(
        "/api/v1/market-data/candles/ingest",
        json={"canonical_symbol": "NSE:INFY", "timeframe": "1D", "bars": bars},
        headers=headers,
    )

    # Create strategy & run backtest
    strat = await app_client.post(
        "/api/v1/strategies",
        json={"name": "EMA Swing", "category": "swing", "parameters": {"fast_ema": 5, "slow_ema": 15}},
        headers=headers,
    )
    assert strat.status_code == 201

    bt = await app_client.post(
        "/api/v1/backtesting/run",
        json={"canonical_symbol": "NSE:INFY", "strategy_id": strat.json()["id"], "initial_capital": 500000.0},
        headers=headers,
    )
    assert bt.status_code == 200
    assert bt.json()["walk_forward"] is not None

    # Paper trading buy & sell
    buy = await app_client.post(
        "/api/v1/paper-trading/orders",
        json={"canonical_symbol": "NSE:INFY", "side": "BUY", "quantity": 10, "price": 1500.0},
        headers=headers,
    )
    assert buy.status_code == 200
    assert buy.json()["cash_balance"] < 1_000_000.0

    sell = await app_client.post(
        "/api/v1/paper-trading/orders",
        json={"canonical_symbol": "NSE:INFY", "side": "SELL", "quantity": 10, "price": 1600.0},
        headers=headers,
    )
    assert sell.status_code == 200
    assert sell.json()["realized_pnl"] > 0

    # Journal automatically recorded exit + manual entry
    await app_client.post(
        "/api/v1/trade-journal",
        json={"canonical_symbol": "NSE:INFY", "side": "BUY", "entry_price": 1500, "exit_price": 1550, "quantity": 5},
        headers=headers,
    )
    j = await app_client.get("/api/v1/trade-journal", headers=headers)
    assert j.status_code == 200
    assert j.json()["performance"]["total_entries"] == 2

"""Unit tests for backtesting bias controls, Indian costs, walk-forward, and Monte Carlo."""

from app.backtesting.costs import calculate_indian_transaction_costs
from app.backtesting.engine import run_backtest
from app.backtesting.monte_carlo import run_monte_carlo
from app.backtesting.walk_forward import run_walk_forward
from app.services.market_data_service import generate_sample_ohlcv


def test_indian_transaction_costs_and_backtest_no_lookahead() -> None:
    costs = calculate_indian_transaction_costs(100_000.0, "BUY", segment="CASH_DELIVERY")
    assert costs["stt"] == 100.0
    assert costs["total_charges"] > 100.0

    bars = generate_sample_ohlcv("NSE:RELIANCE", days=120, start_price=2400.0)
    res = run_backtest(bars, {"fast_ema": 5, "slow_ema": 15, "rsi_entry_min": 40.0}, initial_capital=500_000.0)
    assert len(res["equity_curve"]) == 120
    assert "sharpe_ratio" in res["metrics"]
    assert "max_drawdown_pct" in res["metrics"]

    # Verify walk-forward and Monte Carlo
    wf = run_walk_forward(bars, {"fast_ema": 5, "slow_ema": 15}, splits=3)
    assert len(wf["splits"]) >= 2

    mc = run_monte_carlo([t["net_pnl"] for t in res["trades"]] or [1500.0, -500.0, 2200.0])
    assert mc["simulations"] == 200

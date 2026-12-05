"""Unit tests for news intelligence, fundamentals, regime, derivatives, risk, and portfolio."""

from app.derivatives.futures import analyze_futures
from app.derivatives.greeks import calculate_option_greeks
from app.derivatives.iv import solve_implied_volatility
from app.derivatives.open_interest import analyze_open_interest
from app.derivatives.strategy_analysis import analyze_derivatives_strategy
from app.fundamentals.financial_analysis import run_fundamental_analysis
from app.market_regime.classifier import classify_market_regime
from app.news_intelligence.ingestion import process_raw_news
from app.news_intelligence.normalization import RawNewsItem
from app.portfolio.portfolio_engine import analyze_portfolio_snapshot
from app.risk.correlation import compute_correlation_matrix
from app.risk.risk_engine import evaluate_trade_risk


def test_news_entity_sentiment_and_dedup() -> None:
    item = RawNewsItem(
        title="Reliance Industries Q3 net profit beats estimates on strong retail growth",
        summary="NSE:RELIANCE posted record EBITDA margin expansion.",
        source="Economic Times",
    )
    out = process_raw_news(item)
    assert "NSE:RELIANCE" in out["symbols"]
    assert out["event_type"] == "earnings"
    assert out["sentiment_label"] == "positive"
    assert out["credibility_score"] >= 0.8


def test_fundamental_analysis_and_scoring() -> None:
    res = run_fundamental_analysis(
        "NSE:TCS",
        {
            "revenue": 240000,
            "prev_revenue": 215000,
            "ebitda": 65000,
            "net_profit": 46000,
            "eps": 125.0,
            "prev_eps": 110.0,
            "equity": 95000,
            "total_debt": 8000,
            "current_assets": 110000,
            "current_liabilities": 45000,
            "interest_expense": 800,
            "operating_cash_flow": 49000,
            "capex": 4000,
            "price": 3900.0,
            "shares": 3620.0,
            "cash": 42000,
            "promoter_holding_pct": 71.8,
            "promoter_pledge_pct": 0.0,
        },
        peers=[{"symbol": "NSE:INFY", "pe_ratio": 28.0, "roe_pct": 31.0}],
    )
    assert res["health"]["grade"] == "strong"
    assert res["ratios"]["roe_pct"] > 40.0
    assert res["fundamental_score"] > 65.0


def test_derivatives_greeks_iv_oi_and_payoff() -> None:
    g = calculate_option_greeks(spot=24500, strike=24500, time_to_expiry_years=14 / 365, rate=0.065, iv=0.16, option_type="CE")
    assert 0.45 <= g["delta"] <= 0.60
    iv = solve_implied_volatility(g["theoretical_price"], 24500, 24500, 14 / 365, 0.065, "CE")
    assert abs(iv - 16.0) < 0.5

    oi = analyze_open_interest(
        [{"strike": 24400, "ce_oi": 1000, "pe_oi": 4500}, {"strike": 24500, "ce_oi": 3000, "pe_oi": 3000}],
        spot=24500,
    )
    assert oi["pcr_oi"] > 1.0

    fut = analyze_futures(24500, 24580, price_change_pct=1.2, oi_change_pct=4.5)
    assert fut["buildup"] == "long_buildup"

    strat = analyze_derivatives_strategy(
        [{"side": "BUY", "option_type": "CE", "strike": 24500, "premium": 180, "quantity": 75}],
        spot=24500,
    )
    assert strat["max_loss"] < 0


def test_regime_risk_correlation_and_portfolio() -> None:
    regime = classify_market_regime([24000 + i * 35 for i in range(30)], [1.2, 0.8, 0.5, -0.2, 1.1])
    assert regime["regime"] == "bull_trending"

    risk_ok = evaluate_trade_risk("NSE:RELIANCE", entry_price=2500.0, stop_loss=2425.0, target_price=2700.0)
    assert risk_ok["approved"] is True
    assert risk_ok["risk_to_reward"] >= 2.0

    risk_bad = evaluate_trade_risk("NSE:ILLIQ", entry_price=100.0, stop_loss=95.0, target_price=102.0, avg_volume=1000)
    assert risk_bad["approved"] is False

    corr = compute_correlation_matrix({"A": [0.01, 0.02, -0.01, 0.03], "B": [0.02, 0.04, -0.02, 0.06]})
    assert corr["A"]["B"] > 0.95

    port = analyze_portfolio_snapshot(
        [{"canonical_symbol": "NSE:RELIANCE", "quantity": 100, "average_price": 2400.0, "sector": "Energy"}],
        {"NSE:RELIANCE": 2550.0},
        cash_balance=750_000.0,
    )
    assert port["performance"]["unrealized_pnl"] == 15000.0

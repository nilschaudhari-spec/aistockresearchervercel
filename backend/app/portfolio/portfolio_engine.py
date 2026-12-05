"""Portfolio analytics engine."""

from app.portfolio.allocation import analyze_allocation
from app.portfolio.holdings import valuate_holdings
from app.portfolio.performance import summarize_performance
from app.risk.portfolio_risk import evaluate_portfolio_risk
from app.risk.risk_limits import RiskLimitsConfig


def analyze_portfolio_snapshot(
    holdings: list[dict],
    latest_prices: dict[str, float],
    cash_balance: float,
    limits: RiskLimitsConfig | None = None,
) -> dict:
    valued = valuate_holdings(holdings, latest_prices)
    perf = summarize_performance(valued, cash_balance)
    alloc = analyze_allocation(valued, cash_balance)
    risk = evaluate_portfolio_risk(valued, cash_balance, limits or RiskLimitsConfig())
    return {
        "holdings": valued,
        "performance": perf,
        "allocation": alloc,
        "risk": risk,
    }

"""Portfolio-level risk aggregation."""

from app.risk.drawdown import compute_drawdown_stats
from app.risk.exposure import compute_exposures
from app.risk.risk_limits import RiskLimitsConfig


def evaluate_portfolio_risk(
    holdings: list[dict],
    cash_balance: float,
    limits: RiskLimitsConfig,
    equity_history: list[float] | None = None,
) -> dict:
    holdings_val = sum(float(h.get("market_value", 0.0)) for h in holdings)
    total_equity = max(1.0, cash_balance + holdings_val)
    exposures = compute_exposures(holdings, total_equity)
    dd = compute_drawdown_stats(equity_history or [total_equity])

    breaches: list[str] = []
    if len(holdings) > limits.max_positions:
        breaches.append(f"Positions {len(holdings)} exceed limit {limits.max_positions}")
    if exposures["leverage"] > limits.max_leverage:
        breaches.append(f"Leverage {exposures['leverage']}x exceeds {limits.max_leverage}x")
    for sec, pct in exposures["sector_exposure_pct"].items():
        if pct > limits.max_sector_exposure_pct:
            breaches.append(f"Sector {sec} exposure {pct}% exceeds {limits.max_sector_exposure_pct}%")
    for sym, pct in exposures["instrument_exposure_pct"].items():
        if pct > limits.max_instrument_exposure_pct:
            breaches.append(f"Instrument {sym} exposure {pct}% exceeds {limits.max_instrument_exposure_pct}%")
    if dd["max_drawdown_pct"] > limits.max_drawdown_pct:
        breaches.append(f"Drawdown {dd['max_drawdown_pct']}% exceeds {limits.max_drawdown_pct}%")

    return {
        "total_equity": round(total_equity, 2),
        "cash_balance": round(cash_balance, 2),
        "exposures": exposures,
        "drawdown": dd,
        "breaches": breaches,
        "within_limits": len(breaches) == 0,
    }

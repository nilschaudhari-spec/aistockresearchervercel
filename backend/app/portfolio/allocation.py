"""Portfolio allocation and diversification metrics."""

from app.risk.exposure import compute_exposures


def analyze_allocation(valued_holdings: list[dict], cash_balance: float) -> dict:
    holdings_total = sum(h["market_value"] for h in valued_holdings)
    total_equity = max(1.0, holdings_total + cash_balance)
    exp = compute_exposures(valued_holdings, total_equity)
    cash_pct = round(cash_balance / total_equity * 100.0, 2)
    diversification_score = round(max(0.0, min(100.0, (1.0 - exp["concentration_hhi"]) * 100.0)), 2)
    return {
        "cash_pct": cash_pct,
        "invested_pct": round(100.0 - cash_pct, 2),
        "sector_allocation_pct": exp["sector_exposure_pct"],
        "instrument_allocation_pct": exp["instrument_exposure_pct"],
        "diversification_score": diversification_score,
    }

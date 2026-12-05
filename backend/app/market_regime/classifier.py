"""Market regime classifier combining trend, breadth, volatility, and sector strength."""

from app.market_regime.breadth import compute_market_breadth
from app.market_regime.sector_strength import rank_sector_strength
from app.market_regime.volatility import classify_volatility, compute_realized_volatility


def classify_market_regime(
    index_closes: list[float],
    constituent_changes_pct: list[float],
    sector_returns: dict[str, list[float]] | None = None,
) -> dict:
    breadth = compute_market_breadth(constituent_changes_pct)
    vol_pct = compute_realized_volatility(index_closes)
    vol_regime = classify_volatility(vol_pct)
    sectors = rank_sector_strength(sector_returns or {})

    trend_pct = 0.0
    if len(index_closes) >= 20 and index_closes[-20] > 0:
        trend_pct = (index_closes[-1] - index_closes[-20]) / index_closes[-20] * 100.0

    if vol_regime == "extreme":
        regime = "high_volatility_risk_off"
    elif trend_pct >= 2.0 and breadth["advance_pct"] >= 55.0:
        regime = "bull_trending"
    elif trend_pct <= -2.0 and breadth["advance_pct"] <= 45.0:
        regime = "bear_trending"
    else:
        regime = "sideways_consolidation"

    return {
        "regime": regime,
        "trend_20d_pct": round(trend_pct, 2),
        "volatility_pct": vol_pct,
        "volatility_regime": vol_regime,
        "breadth": breadth,
        "top_sectors": sectors[:5],
    }

"""Liquidity evaluation based on average daily turnover."""


def evaluate_liquidity(avg_volume: float, price: float, order_value: float = 100_000.0) -> dict:
    turnover = avg_volume * price
    impact_ratio = order_value / max(1.0, turnover)
    tier = "high" if turnover >= 50_000_000 else ("medium" if turnover >= 5_000_000 else "low")
    return {
        "avg_daily_turnover_inr": round(turnover, 2),
        "order_to_turnover_pct": round(impact_ratio * 100.0, 4),
        "liquidity_tier": tier,
        "liquid_enough": turnover >= 5_000_000,
    }

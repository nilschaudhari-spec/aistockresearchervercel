"""Derivatives strategy risk/reward and breakeven summary."""

from app.derivatives.payoff import compute_strategy_payoff


def analyze_derivatives_strategy(legs: list[dict], spot: float) -> dict:
    step = max(10.0, round(spot * 0.01, 2))
    grid = [round(spot + i * step, 2) for i in range(-15, 16)]
    curve = compute_strategy_payoff(legs, grid)
    pnls = [pt["pnl"] for pt in curve]
    max_profit = max(pnls) if pnls else 0.0
    max_loss = min(pnls) if pnls else 0.0
    breakevens = [
        curve[i]["spot"]
        for i in range(1, len(curve))
        if (curve[i - 1]["pnl"] <= 0 < curve[i]["pnl"]) or (curve[i - 1]["pnl"] >= 0 > curve[i]["pnl"])
    ]
    return {
        "max_profit": round(max_profit, 2),
        "max_loss": round(max_loss, 2),
        "breakevens": breakevens,
        "payoff_curve": curve,
    }

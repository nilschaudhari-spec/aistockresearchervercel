"""Monte Carlo trade sequence resampling for drawdown & return confidence intervals."""

import random


def run_monte_carlo(
    trade_pnls: list[float],
    initial_capital: float = 1_000_000.0,
    simulations: int = 200,
    seed: int = 42,
) -> dict:
    if not trade_pnls:
        return {"simulations": 0, "median_return_pct": 0.0, "p5_return_pct": 0.0, "p95_max_drawdown_pct": 0.0}

    rng = random.Random(seed)
    final_returns: list[float] = []
    max_drawdowns: list[float] = []

    for _ in range(simulations):
        sampled = rng.choices(trade_pnls, k=len(trade_pnls))
        eq = initial_capital
        peak = initial_capital
        max_dd = 0.0
        for p in sampled:
            eq += p
            if eq > peak:
                peak = eq
            dd = ((peak - eq) / peak * 100.0) if peak > 0 else 0.0
            if dd > max_dd:
                max_dd = dd
        final_returns.append(((eq - initial_capital) / initial_capital) * 100.0)
        max_drawdowns.append(max_dd)

    final_returns.sort()
    max_drawdowns.sort()
    mid = simulations // 2
    p5 = max(0, int(simulations * 0.05))
    p95 = min(simulations - 1, int(simulations * 0.95))

    return {
        "simulations": simulations,
        "median_return_pct": round(final_returns[mid], 2),
        "p5_return_pct": round(final_returns[p5], 2),
        "p95_return_pct": round(final_returns[p95], 2),
        "p95_max_drawdown_pct": round(max_drawdowns[p95], 2),
    }

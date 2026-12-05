"""Backtesting performance metrics: CAGR, Sharpe, Sortino, Profit Factor, Drawdown, Monthly & Benchmark."""

import math
from collections import defaultdict


def compute_backtest_metrics(
    initial_capital: float,
    equity_curve: list[dict],
    trades: list[dict],
    bars_in_position: int,
    total_bars: int,
    benchmark_closes: list[float] | None = None,
) -> dict:
    if not equity_curve:
        return {
            "total_return_pct": 0.0,
            "cagr_pct": 0.0,
            "win_rate_pct": 0.0,
            "profit_factor": 0.0,
            "expectancy": 0.0,
            "avg_win": 0.0,
            "avg_loss": 0.0,
            "max_drawdown_pct": 0.0,
            "sharpe_ratio": 0.0,
            "sortino_ratio": 0.0,
            "exposure_pct": 0.0,
            "total_trades": 0,
            "monthly_returns": {},
            "benchmark_return_pct": None,
            "alpha_pct": None,
        }

    final_eq = equity_curve[-1]["equity"]
    total_ret = ((final_eq - initial_capital) / initial_capital) * 100.0
    years = max(1 / 252.0, total_bars / 252.0)
    cagr = ((max(1.0, final_eq) / initial_capital) ** (1.0 / years) - 1.0) * 100.0

    pnls = [t["net_pnl"] for t in trades]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p <= 0]
    win_rate = (len(wins) / len(pnls) * 100.0) if pnls else 0.0
    gross_win = sum(wins)
    gross_loss = abs(sum(losses))
    profit_factor = (gross_win / gross_loss) if gross_loss > 0 else (gross_win if gross_win > 0 else 0.0)
    avg_win = (gross_win / len(wins)) if wins else 0.0
    avg_loss = (sum(losses) / len(losses)) if losses else 0.0
    expectancy = (sum(pnls) / len(pnls)) if pnls else 0.0

    peak = equity_curve[0]["equity"]
    max_dd = 0.0
    daily_rets: list[float] = []
    monthly_buckets: dict[str, list[float]] = defaultdict(list)

    for i, pt in enumerate(equity_curve):
        eq = pt["equity"]
        if eq > peak:
            peak = eq
        dd = ((peak - eq) / peak * 100.0) if peak > 0 else 0.0
        if dd > max_dd:
            max_dd = dd
        if i > 0 and equity_curve[i - 1]["equity"] > 0:
            r = (eq - equity_curve[i - 1]["equity"]) / equity_curve[i - 1]["equity"]
            daily_rets.append(r)
            ym = str(pt["timestamp"])[:7]
            monthly_buckets[ym].append(r)

    if len(daily_rets) >= 2:
        mean_r = sum(daily_rets) / len(daily_rets)
        std_r = math.sqrt(sum((r - mean_r) ** 2 for r in daily_rets) / (len(daily_rets) - 1))
        downside = [r for r in daily_rets if r < 0]
        down_std = (
            math.sqrt(sum(r * r for r in downside) / max(1, len(downside)))
            if downside
            else 0.0
        )
        sharpe = (mean_r / std_r * math.sqrt(252)) if std_r > 0 else 0.0
        sortino = (mean_r / down_std * math.sqrt(252)) if down_std > 0 else 0.0
    else:
        sharpe = 0.0
        sortino = 0.0

    monthly_returns: dict[str, float] = {}
    for ym, rets in monthly_buckets.items():
        comp = 1.0
        for r in rets:
            comp *= 1.0 + r
        monthly_returns[ym] = round((comp - 1.0) * 100.0, 2)

    bench_ret: float | None = None
    alpha: float | None = None
    if benchmark_closes and len(benchmark_closes) >= 2 and benchmark_closes[0] > 0:
        bench_ret = round(((benchmark_closes[-1] - benchmark_closes[0]) / benchmark_closes[0]) * 100.0, 2)
        alpha = round(total_ret - bench_ret, 2)

    return {
        "total_return_pct": round(total_ret, 2),
        "cagr_pct": round(cagr, 2),
        "win_rate_pct": round(win_rate, 2),
        "profit_factor": round(profit_factor, 2),
        "expectancy": round(expectancy, 2),
        "avg_win": round(avg_win, 2),
        "avg_loss": round(avg_loss, 2),
        "max_drawdown_pct": round(max_dd, 2),
        "sharpe_ratio": round(sharpe, 2),
        "sortino_ratio": round(sortino, 2),
        "exposure_pct": round((bars_in_position / max(1, total_bars)) * 100.0, 2),
        "total_trades": len(trades),
        "monthly_returns": monthly_returns,
        "benchmark_return_pct": bench_ret,
        "alpha_pct": alpha,
    }

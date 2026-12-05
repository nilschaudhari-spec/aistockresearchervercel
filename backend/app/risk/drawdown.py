"""Equity curve drawdown tracking."""


def compute_drawdown_stats(equity_curve: list[float]) -> dict:
    if not equity_curve:
        return {"max_drawdown_pct": 0.0, "current_drawdown_pct": 0.0, "peak_equity": 0.0}
    peak = equity_curve[0]
    max_dd = 0.0
    cur_dd = 0.0
    for val in equity_curve:
        if val > peak:
            peak = val
        dd = ((peak - val) / peak * 100.0) if peak > 0 else 0.0
        if dd > max_dd:
            max_dd = dd
        cur_dd = dd
    return {
        "max_drawdown_pct": round(max_dd, 2),
        "current_drawdown_pct": round(cur_dd, 2),
        "peak_equity": round(peak, 2),
    }

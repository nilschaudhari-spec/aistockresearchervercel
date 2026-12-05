"""Walk-forward out-of-sample validation."""

from typing import Sequence

from app.backtesting.engine import run_backtest
from app.market_data.base import CandleBar


def run_walk_forward(
    bars: Sequence[CandleBar],
    strategy_config: dict,
    splits: int = 3,
    initial_capital: float = 1_000_000.0,
) -> dict:
    n = len(bars)
    if n < 45 or splits < 2:
        return {"splits": [], "avg_oos_return_pct": 0.0, "consistent": False}

    chunk = n // splits
    fold_results: list[dict] = []
    for k in range(splits):
        start = k * chunk
        end = (k + 1) * chunk if k < splits - 1 else n
        sub = bars[start:end]
        if len(sub) < 25:
            continue
        res = run_backtest(sub, strategy_config, initial_capital=initial_capital)
        fold_results.append(
            {
                "fold": k + 1,
                "bars": len(sub),
                "return_pct": res["metrics"]["total_return_pct"],
                "sharpe": res["metrics"]["sharpe_ratio"],
                "max_drawdown_pct": res["metrics"]["max_drawdown_pct"],
                "trades": res["metrics"]["total_trades"],
            }
        )

    avg_ret = (
        round(sum(f["return_pct"] for f in fold_results) / len(fold_results), 2)
        if fold_results
        else 0.0
    )
    pos_folds = sum(1 for f in fold_results if f["return_pct"] >= 0)
    return {
        "splits": fold_results,
        "avg_oos_return_pct": avg_ret,
        "positive_folds": pos_folds,
        "consistent": len(fold_results) > 0 and pos_folds >= max(1, len(fold_results) // 2),
    }

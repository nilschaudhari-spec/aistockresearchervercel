"""Backtesting bias controls and parameter/data validation."""

from typing import Sequence

from app.market_data.base import CandleBar


def validate_backtest_inputs(bars: Sequence[CandleBar], initial_capital: float) -> list[str]:
    warnings: list[str] = []
    if len(bars) < 30:
        warnings.append("Short sample size (<30 bars) reduces statistical significance.")
    if initial_capital <= 0:
        raise ValueError("Initial capital must be positive.")
    for i in range(1, len(bars)):
        if bars[i].timestamp <= bars[i - 1].timestamp:
            raise ValueError("Candles must be strictly ordered in time to prevent data leakage.")
    return warnings

"""Bollinger Bands."""

import pandas as pd

from app.indicators.sma import calculate_sma


def calculate_bollinger(
    close: pd.Series, period: int = 20, std_dev: float = 2.0
) -> dict[str, pd.Series]:
    middle = calculate_sma(close, period)
    std = close.rolling(window=period, min_periods=period).std(ddof=0)
    upper = middle + std_dev * std
    lower = middle - std_dev * std
    bandwidth = (upper - lower) / middle.replace(0.0, float("nan"))
    percent_b = (close - lower) / (upper - lower).replace(0.0, float("nan"))
    return {
        "upper": upper,
        "middle": middle,
        "lower": lower,
        "bandwidth": bandwidth,
        "percent_b": percent_b,
    }

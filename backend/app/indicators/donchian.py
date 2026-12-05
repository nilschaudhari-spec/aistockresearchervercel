"""Donchian Channels."""

import pandas as pd


def calculate_donchian(
    high: pd.Series, low: pd.Series, period: int = 20
) -> dict[str, pd.Series]:
    upper = high.rolling(window=period, min_periods=period).max()
    lower = low.rolling(window=period, min_periods=period).min()
    middle = (upper + lower) / 2.0
    return {"upper": upper, "middle": middle, "lower": lower}

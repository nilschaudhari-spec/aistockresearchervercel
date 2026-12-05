"""Average Directional Index (ADX)."""

import pandas as pd

from app.indicators.dmi import calculate_dmi


def calculate_adx(
    high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14
) -> pd.Series:
    return calculate_dmi(high, low, close, period=period)["adx"]

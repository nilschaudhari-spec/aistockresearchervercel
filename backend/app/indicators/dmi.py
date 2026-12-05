"""Directional Movement Index (DMI) and Average Directional Index (ADX)."""

import numpy as np
import pandas as pd

from app.indicators.atr import calculate_true_range


def calculate_dmi(
    high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14
) -> dict[str, pd.Series]:
    up_move = high.diff()
    down_move = -low.diff()

    plus_dm = np.where((up_move > down_move) & (up_move > 0), up_move, 0.0)
    minus_dm = np.where((down_move > up_move) & (down_move > 0), down_move, 0.0)

    tr = calculate_true_range(high, low, close)
    atr = tr.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()

    plus_di = 100.0 * (
        pd.Series(plus_dm, index=close.index).ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()
        / atr.replace(0.0, np.nan)
    )
    minus_di = 100.0 * (
        pd.Series(minus_dm, index=close.index).ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()
        / atr.replace(0.0, np.nan)
    )

    dx = 100.0 * (plus_di - minus_di).abs() / (plus_di + minus_di).replace(0.0, np.nan)
    adx = dx.ewm(alpha=1.0 / period, adjust=False, min_periods=period).mean()

    return {"plus_di": plus_di, "minus_di": minus_di, "adx": adx}

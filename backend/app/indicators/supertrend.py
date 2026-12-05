"""Supertrend indicator."""

import numpy as np
import pandas as pd

from app.indicators.atr import calculate_atr


def calculate_supertrend(
    high: pd.Series,
    low: pd.Series,
    close: pd.Series,
    period: int = 10,
    multiplier: float = 3.0,
) -> dict[str, pd.Series]:
    atr = calculate_atr(high, low, close, period=period)
    hl2 = (high + low) / 2.0
    upper_basic = hl2 + multiplier * atr
    lower_basic = hl2 - multiplier * atr

    n = len(close)
    final_upper = np.array(upper_basic, dtype=float, copy=True)
    final_lower = np.array(lower_basic, dtype=float, copy=True)
    supertrend = np.full(n, np.nan, dtype=float)
    direction = np.zeros(n, dtype=int)  # 1 bullish, -1 bearish

    close_arr = np.array(close, dtype=float, copy=True)
    for i in range(1, n):
        if np.isnan(final_upper[i]) or np.isnan(final_lower[i]):
            continue
        if np.isnan(final_upper[i - 1]):
            direction[i] = 1
            supertrend[i] = final_lower[i]
            continue

        if upper_basic.iloc[i] < final_upper[i - 1] or close_arr[i - 1] > final_upper[i - 1]:
            final_upper[i] = upper_basic.iloc[i]
        else:
            final_upper[i] = final_upper[i - 1]

        if lower_basic.iloc[i] > final_lower[i - 1] or close_arr[i - 1] < final_lower[i - 1]:
            final_lower[i] = lower_basic.iloc[i]
        else:
            final_lower[i] = final_lower[i - 1]

        prev_st = supertrend[i - 1]
        if prev_st == final_upper[i - 1]:
            if close_arr[i] <= final_upper[i]:
                supertrend[i] = final_upper[i]
                direction[i] = -1
            else:
                supertrend[i] = final_lower[i]
                direction[i] = 1
        else:
            if close_arr[i] >= final_lower[i]:
                supertrend[i] = final_lower[i]
                direction[i] = 1
            else:
                supertrend[i] = final_upper[i]
                direction[i] = -1

    return {
        "supertrend": pd.Series(supertrend, index=close.index),
        "direction": pd.Series(direction, index=close.index),
        "upper": pd.Series(final_upper, index=close.index),
        "lower": pd.Series(final_lower, index=close.index),
    }

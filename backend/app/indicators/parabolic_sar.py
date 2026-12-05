"""Parabolic Stop and Reverse (Parabolic SAR)."""

import numpy as np
import pandas as pd


def calculate_parabolic_sar(
    high: pd.Series,
    low: pd.Series,
    af_start: float = 0.02,
    af_step: float = 0.02,
    af_max: float = 0.20,
) -> pd.Series:
    n = len(high)
    if n == 0:
        return pd.Series(dtype=float)
    if n == 1:
        return pd.Series([float(low.iloc[0])], index=high.index)

    h = high.to_numpy(dtype=float)
    l = low.to_numpy(dtype=float)
    psar = np.zeros(n, dtype=float)
    bull = True
    af = af_start
    ep = h[0]
    psar[0] = l[0]

    for i in range(1, n):
        prev_psar = psar[i - 1]
        if bull:
            psar[i] = prev_psar + af * (ep - prev_psar)
            psar[i] = min(psar[i], l[i - 1], l[i - 2] if i >= 2 else l[i - 1])
            if l[i] < psar[i]:
                bull = False
                psar[i] = ep
                ep = l[i]
                af = af_start
            else:
                if h[i] > ep:
                    ep = h[i]
                    af = min(af + af_step, af_max)
        else:
            psar[i] = prev_psar + af * (ep - prev_psar)
            psar[i] = max(psar[i], h[i - 1], h[i - 2] if i >= 2 else h[i - 1])
            if h[i] > psar[i]:
                bull = True
                psar[i] = ep
                ep = h[i]
                af = af_start
            else:
                if l[i] < ep:
                    ep = l[i]
                    af = min(af + af_step, af_max)

    return pd.Series(psar, index=high.index)

"""Pairwise return correlation matrix for portfolio holdings."""

import numpy as np


def compute_correlation_matrix(return_series: dict[str, list[float]]) -> dict[str, dict[str, float]]:
    symbols = list(return_series.keys())
    if len(symbols) < 2:
        return {s: {s: 1.0} for s in symbols}

    min_len = min(len(v) for v in return_series.values())
    if min_len < 3:
        return {s: {t: (1.0 if s == t else 0.0) for t in symbols} for s in symbols}

    mat = np.array([return_series[s][-min_len:] for s in symbols], dtype=float)
    corr = np.corrcoef(mat)
    result: dict[str, dict[str, float]] = {}
    for i, s1 in enumerate(symbols):
        result[s1] = {}
        for j, s2 in enumerate(symbols):
            val = float(corr[i, j])
            result[s1][s2] = 0.0 if np.isnan(val) else round(val, 3)
    return result

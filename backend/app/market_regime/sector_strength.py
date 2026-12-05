"""Sector relative strength ranking."""


def rank_sector_strength(sector_returns: dict[str, list[float]]) -> list[dict]:
    ranked = []
    for sector, rets in sector_returns.items():
        avg_ret = round(sum(rets) / len(rets), 2) if rets else 0.0
        ranked.append({"sector": sector, "avg_return_pct": avg_ret, "count": len(rets)})
    ranked.sort(key=lambda x: x["avg_return_pct"], reverse=True)
    return ranked

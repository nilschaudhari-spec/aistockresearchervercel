"""Peer comparison analysis."""


def compare_with_peers(target_symbol: str, target_ratios: dict[str, float], peers: list[dict]) -> dict:
    if not peers:
        return {"peer_count": 0, "relative_rank": 1, "peers": []}
    pe_vals = [float(p.get("pe_ratio", 0.0)) for p in peers if p.get("pe_ratio", 0.0) > 0]
    roe_vals = [float(p.get("roe_pct", 0.0)) for p in peers]
    avg_pe = round(sum(pe_vals) / len(pe_vals), 2) if pe_vals else 0.0
    avg_roe = round(sum(roe_vals) / len(roe_vals), 2) if roe_vals else 0.0
    return {
        "target": target_symbol,
        "peer_count": len(peers),
        "peer_avg_pe": avg_pe,
        "peer_avg_roe_pct": avg_roe,
        "roe_premium_pct": round(target_ratios.get("roe_pct", 0.0) - avg_roe, 2),
        "peers": peers,
    }

"""Valuation classification using P/E, P/B, and EV/EBITDA."""


def assess_valuation(ratios: dict[str, float], peer_avg_pe: float = 25.0) -> dict:
    pe = ratios.get("pe_ratio", 0.0)
    pb = ratios.get("pb_ratio", 0.0)
    ev_ebitda = ratios.get("ev_ebitda", 0.0)

    score = 50.0
    if 0 < pe <= peer_avg_pe * 0.85:
        score += 20
        status = "undervalued"
    elif pe > peer_avg_pe * 1.35:
        score -= 18
        status = "expensive"
    elif pe <= 0:
        score -= 25
        status = "loss_making"
    else:
        status = "fairly_valued"

    if 0 < ev_ebitda <= 14.0:
        score += 10
    elif ev_ebitda > 25.0:
        score -= 10

    if 0 < pb <= 4.0:
        score += 5
    return {
        "valuation_score": round(max(0.0, min(100.0, score)), 2),
        "valuation_status": status,
        "pe_vs_peer_pct": round(((pe - peer_avg_pe) / peer_avg_pe) * 100.0, 2) if peer_avg_pe else 0.0,
    }

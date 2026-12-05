"""Open interest analysis: Put-Call Ratio (PCR), Max Pain, and OI buildup."""


def analyze_open_interest(chain: list[dict], spot: float) -> dict:
    if not chain:
        return {"pcr_oi": 1.0, "max_pain": spot, "highest_ce_oi_strike": spot, "highest_pe_oi_strike": spot}

    total_ce = sum(float(r.get("ce_oi", 0.0)) for r in chain)
    total_pe = sum(float(r.get("pe_oi", 0.0)) for r in chain)
    pcr = round(total_pe / max(1.0, total_ce), 3)

    highest_ce = max(chain, key=lambda r: float(r.get("ce_oi", 0.0)))["strike"]
    highest_pe = max(chain, key=lambda r: float(r.get("pe_oi", 0.0)))["strike"]

    strikes = [float(r["strike"]) for r in chain]
    min_pain_strike = strikes[0]
    min_pain_val = float("inf")
    for test_s in strikes:
        pain = 0.0
        for row in chain:
            k = float(row["strike"])
            pain += max(0.0, test_s - k) * float(row.get("ce_oi", 0.0))
            pain += max(0.0, k - test_s) * float(row.get("pe_oi", 0.0))
        if pain < min_pain_val:
            min_pain_val = pain
            min_pain_strike = test_s

    sentiment = "bullish" if pcr >= 1.15 else ("bearish" if pcr <= 0.75 else "neutral")
    return {
        "pcr_oi": pcr,
        "oi_sentiment": sentiment,
        "max_pain": min_pain_strike,
        "highest_ce_oi_strike": highest_ce,
        "highest_pe_oi_strike": highest_pe,
        "total_ce_oi": total_ce,
        "total_pe_oi": total_pe,
    }

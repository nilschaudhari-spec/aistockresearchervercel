"""Financial health and balance-sheet quality evaluation."""


def assess_financial_health(ratios: dict[str, float]) -> dict:
    flags: list[str] = []
    score = 60.0

    de = ratios.get("debt_to_equity", 0.0)
    if de <= 0.5:
        score += 15
    elif de > 1.5:
        score -= 20
        flags.append(f"High leverage (Debt/Equity {de})")

    ic = ratios.get("interest_coverage", 0.0)
    if ic >= 5.0:
        score += 10
    elif ic < 2.0:
        score -= 15
        flags.append(f"Weak interest coverage ({ic}x)")

    cr = ratios.get("current_ratio", 1.0)
    if cr >= 1.5:
        score += 5
    elif cr < 1.0:
        score -= 10
        flags.append(f"Tight short-term liquidity (Current ratio {cr})")

    pledge = ratios.get("promoter_pledge_pct", 0.0)
    if pledge > 10.0:
        score -= 15
        flags.append(f"Elevated promoter pledging ({pledge}%)")

    fcf = ratios.get("free_cash_flow", 0.0)
    if fcf > 0:
        score += 10
    else:
        score -= 10
        flags.append("Negative free cash flow")

    score = max(0.0, min(100.0, score))
    grade = "strong" if score >= 75 else ("moderate" if score >= 50 else "weak")
    return {"health_score": round(score, 2), "grade": grade, "risk_flags": flags}

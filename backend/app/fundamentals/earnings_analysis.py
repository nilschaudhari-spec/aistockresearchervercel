"""Earnings quality and growth analysis."""


def analyze_earnings(ratios: dict[str, float]) -> dict:
    rev_g = ratios.get("revenue_growth_pct", 0.0)
    eps_g = ratios.get("eps_growth_pct", 0.0)
    roe = ratios.get("roe_pct", 0.0)
    roce = ratios.get("roce_pct", 0.0)
    ebitda_m = ratios.get("ebitda_margin_pct", 0.0)

    growth_score = 50.0 + min(25.0, max(-25.0, rev_g * 0.8 + eps_g * 0.7))
    profitability_score = 40.0 + min(30.0, max(-20.0, roe * 0.8 + roce * 0.5)) + min(20.0, ebitda_m * 0.5)
    return {
        "growth_score": round(max(0.0, min(100.0, growth_score)), 2),
        "profitability_score": round(max(0.0, min(100.0, profitability_score)), 2),
        "earnings_quality": "high" if ratios.get("free_cash_flow", 0.0) > 0 and roe >= 15.0 else "moderate",
    }

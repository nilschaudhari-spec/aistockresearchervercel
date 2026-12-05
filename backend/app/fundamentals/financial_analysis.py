"""Comprehensive fundamental analysis orchestrator."""

from app.fundamentals.earnings_analysis import analyze_earnings
from app.fundamentals.financial_health import assess_financial_health
from app.fundamentals.peer_comparison import compare_with_peers
from app.fundamentals.ratios import compute_ratios
from app.fundamentals.valuation import assess_valuation


def run_fundamental_analysis(
    symbol: str,
    financial_data: dict,
    peers: list[dict] | None = None,
) -> dict:
    ratios = compute_ratios(financial_data)
    health = assess_financial_health(ratios)
    peer_info = compare_with_peers(symbol, ratios, peers or [])
    peer_pe = peer_info.get("peer_avg_pe") or 25.0
    valuation = assess_valuation(ratios, peer_avg_pe=peer_pe)
    earnings = analyze_earnings(ratios)

    composite = (
        earnings["growth_score"] * 0.25
        + earnings["profitability_score"] * 0.30
        + health["health_score"] * 0.25
        + valuation["valuation_score"] * 0.20
    )
    return {
        "canonical_symbol": symbol,
        "ratios": ratios,
        "health": health,
        "valuation": valuation,
        "earnings": earnings,
        "peer_comparison": peer_info,
        "fundamental_score": round(composite, 2),
    }

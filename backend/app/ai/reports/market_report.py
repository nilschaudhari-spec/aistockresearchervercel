"""Daily market summary report builder."""

from datetime import datetime, timezone


def build_market_summary_report(
    regime: dict,
    top_gainers: list[dict],
    top_losers: list[dict],
    scanner_highlights: list[dict],
) -> dict:
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "market_regime": regime,
        "top_gainers": top_gainers[:5],
        "top_losers": top_losers[:5],
        "scanner_highlights": scanner_highlights[:10],
    }

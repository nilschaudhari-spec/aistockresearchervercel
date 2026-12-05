"""Portfolio review report builder."""

from datetime import datetime, timezone


def build_portfolio_report(portfolio_snapshot: dict) -> dict:
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "portfolio": portfolio_snapshot,
        "disclaimer": "Portfolio report is analytical only; holdings are never modified automatically.",
    }

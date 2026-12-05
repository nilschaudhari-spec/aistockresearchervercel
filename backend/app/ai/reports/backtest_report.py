"""Backtest summary report builder."""

from datetime import datetime, timezone


def build_backtest_report(canonical_symbol: str, backtest_result: dict) -> dict:
    return {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "canonical_symbol": canonical_symbol,
        "metrics": backtest_result.get("metrics", {}),
        "warnings": backtest_result.get("warnings", []),
    }

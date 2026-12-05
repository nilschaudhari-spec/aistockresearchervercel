"""Bounded context builder for specialist agents."""

from typing import Any


def build_agent_context(
    canonical_symbol: str,
    timeframe: str,
    prior_memory: list[dict] | None = None,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "canonical_symbol": canonical_symbol,
        "timeframe": timeframe,
        "prior_reports": (prior_memory or [])[:3],
        **(extra or {}),
    }

"""Permission-guarded technical & pattern tools for AI agents."""

from app.core.exceptions import AuthorizationError
from app.core.permissions import is_agent_tool_allowed
from app.market_data.base import CandleBar
from app.services.pattern_service import detect_patterns_from_bars
from app.services.technical_service import analyze_technical_bars


def tool_analyze_technicals(
    agent_name: str, canonical_symbol: str, timeframe: str, bars: list[CandleBar]
) -> dict:
    if not is_agent_tool_allowed(agent_name, "technical:analyze"):
        raise AuthorizationError(f"Agent '{agent_name}' not authorized for technical analysis")
    res = analyze_technical_bars(canonical_symbol, timeframe, bars, include_series=False)
    return res.model_dump(mode="json")


def tool_detect_patterns(
    agent_name: str, canonical_symbol: str, timeframe: str, bars: list[CandleBar]
) -> dict:
    if not is_agent_tool_allowed(agent_name, "patterns:detect"):
        raise AuthorizationError(f"Agent '{agent_name}' not authorized for pattern detection")
    res = detect_patterns_from_bars(canonical_symbol, timeframe, bars)
    return res.model_dump(mode="json")

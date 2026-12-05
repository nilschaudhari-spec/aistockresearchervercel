"""Permission-guarded market data tools for AI agents."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError
from app.core.permissions import is_agent_tool_allowed
from app.services.instrument_service import get_instrument_by_symbol
from app.services.market_data_service import fetch_symbol_candles, fetch_symbol_quote


async def tool_get_market_snapshot(
    agent_name: str, db: AsyncSession, canonical_symbol: str, timeframe: str = "1D"
) -> dict:
    if not (
        is_agent_tool_allowed(agent_name, "market:read")
        or is_agent_tool_allowed(agent_name, "candles:read")
    ):
        raise AuthorizationError(f"Agent '{agent_name}' not authorized for market data read")
    inst = await get_instrument_by_symbol(db, canonical_symbol)
    bars, freshness, quality = await fetch_symbol_candles(db, inst.canonical_symbol, timeframe, 250)
    quote = await fetch_symbol_quote(db, inst.canonical_symbol)
    return {
        "instrument": {
            "canonical_symbol": inst.canonical_symbol,
            "exchange": inst.exchange,
            "name": inst.name,
            "sector": inst.sector,
            "instrument_type": inst.instrument_type,
            "lot_size": inst.lot_size,
        },
        "bars": bars,
        "freshness": freshness.model_dump(mode="json"),
        "quality": quality.model_dump(mode="json"),
        "quote": quote.model_dump(mode="json") if quote else None,
    }

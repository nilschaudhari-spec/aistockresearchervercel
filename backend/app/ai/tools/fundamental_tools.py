"""Permission-guarded fundamental analysis tool for FundamentalAgent."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError
from app.core.permissions import is_agent_tool_allowed
from app.services.fundamental_service import get_latest_fundamentals


async def tool_analyze_fundamentals(
    agent_name: str, db: AsyncSession, canonical_symbol: str
) -> dict | None:
    if not is_agent_tool_allowed(agent_name, "fundamentals:analyze"):
        raise AuthorizationError(f"Agent '{agent_name}' not authorized for fundamentals:analyze")
    return await get_latest_fundamentals(db, canonical_symbol)

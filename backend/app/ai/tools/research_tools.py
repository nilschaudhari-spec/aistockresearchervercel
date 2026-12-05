"""Permission-guarded journal & research helper tools."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError
from app.core.permissions import is_agent_tool_allowed
from app.journal.trade_journal import get_journal_summary


async def tool_read_journal(agent_name: str, db: AsyncSession, user_id: str) -> dict:
    if not is_agent_tool_allowed(agent_name, "journal:analyze"):
        raise AuthorizationError(f"Agent '{agent_name}' not authorized for journal:analyze")
    summary = await get_journal_summary(db, user_id)
    return {
        "performance": summary["performance"],
        "behavioral": summary["behavioral"],
    }

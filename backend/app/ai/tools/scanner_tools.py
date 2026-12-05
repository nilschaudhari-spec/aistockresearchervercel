"""Permission-guarded scanner tool for ScannerAgent."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError
from app.core.permissions import is_agent_tool_allowed
from app.schemas.scanner import ScannerRunRequest
from app.services.scanner_service import run_market_scan


async def tool_run_scanner(agent_name: str, db: AsyncSession, req: ScannerRunRequest) -> dict:
    if not is_agent_tool_allowed(agent_name, "scanner:run"):
        raise AuthorizationError(f"Agent '{agent_name}' not authorized for scanner:run")
    res = await run_market_scan(db, req)
    return res.model_dump(mode="json")

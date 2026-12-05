"""Permission-guarded portfolio analysis tool for PortfolioAgent."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AuthorizationError
from app.core.permissions import is_agent_tool_allowed
from app.services.portfolio_service import get_portfolio_analysis, list_user_portfolios


async def tool_analyze_portfolio(
    agent_name: str, db: AsyncSession, user_id: str, portfolio_id: str | None = None
) -> dict | None:
    if not is_agent_tool_allowed(agent_name, "portfolio:analyze"):
        raise AuthorizationError(f"Agent '{agent_name}' not authorized for portfolio:analyze")
    if portfolio_id:
        return await get_portfolio_analysis(db, user_id, portfolio_id)
    portfolios = await list_user_portfolios(db, user_id)
    if not portfolios:
        return None
    return await get_portfolio_analysis(db, user_id, portfolios[0].id)

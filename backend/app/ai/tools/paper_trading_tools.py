"""Read-only paper trading summary tool (live orders strictly forbidden)."""

from sqlalchemy.ext.asyncio import AsyncSession

from app.services.paper_trading_service import get_paper_account_summary


async def tool_read_paper_summary(db: AsyncSession, user_id: str) -> dict:
    summary = await get_paper_account_summary(db, user_id)
    return {
        "cash_balance": summary["cash_balance"],
        "realized_pnl": summary["realized_pnl"],
        "open_positions_count": len(summary["positions"]),
        "recent_orders_count": len(summary["orders"]),
    }

"""Paper trading service layer."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit.audit_service import AuditService
from app.audit.events import PAPER_ORDER_PLACED
from app.models.paper_trade import PaperOrder, PaperPosition
from app.paper_trading.engine import execute_paper_order, get_or_create_paper_account
from app.paper_trading.orders import VirtualOrderRequest


async def get_paper_account_summary(db: AsyncSession, user_id: str) -> dict:
    acc = await get_or_create_paper_account(db, user_id)
    positions = list(
        (
            await db.execute(
                select(PaperPosition).where(
                    PaperPosition.account_id == acc.id,
                    PaperPosition.quantity > 0,
                )
            )
        )
        .scalars()
        .all()
    )
    orders = list(
        (
            await db.execute(
                select(PaperOrder)
                .where(PaperOrder.account_id == acc.id)
                .order_by(PaperOrder.created_at.desc())
                .limit(100)
            )
        )
        .scalars()
        .all()
    )
    return {
        "account_id": acc.id,
        "initial_capital": acc.initial_capital,
        "cash_balance": acc.cash_balance,
        "realized_pnl": acc.realized_pnl,
        "positions": positions,
        "orders": orders,
    }


async def place_paper_order(
    db: AsyncSession, user_id: str, req: VirtualOrderRequest
) -> dict:
    res = await execute_paper_order(db, user_id, req)
    await AuditService.record(
        db,
        PAPER_ORDER_PLACED,
        "paper_trading",
        req.side,
        user_id=user_id,
        details={"symbol": req.canonical_symbol, "qty": req.quantity, "price": req.price},
    )
    return res

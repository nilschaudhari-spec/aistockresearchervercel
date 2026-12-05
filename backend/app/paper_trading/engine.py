"""Paper trading engine orchestrator."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppError
from app.models.journal import TradeJournalEntry
from app.models.paper_trade import PaperAccount, PaperOrder, PaperPosition
from app.paper_trading.execution import simulate_paper_fill
from app.paper_trading.ledger import update_cash_balance
from app.paper_trading.orders import VirtualOrderRequest
from app.paper_trading.positions import apply_position_fill


async def get_or_create_paper_account(db: AsyncSession, user_id: str) -> PaperAccount:
    acc = (
        await db.execute(select(PaperAccount).where(PaperAccount.user_id == user_id))
    ).scalar_one_or_none()
    if acc is None:
        acc = PaperAccount(user_id=user_id, initial_capital=1_000_000.0, cash_balance=1_000_000.0)
        db.add(acc)
        await db.commit()
        await db.refresh(acc)
    return acc


async def execute_paper_order(
    db: AsyncSession, user_id: str, req: VirtualOrderRequest
) -> dict:
    acc = await get_or_create_paper_account(db, user_id)
    symbol = req.canonical_symbol.upper()
    pos = (
        await db.execute(
            select(PaperPosition).where(
                PaperPosition.account_id == acc.id,
                PaperPosition.canonical_symbol == symbol,
            )
        )
    ).scalar_one_or_none()

    cur_qty = pos.quantity if pos else 0
    cur_avg = pos.average_price if pos else 0.0
    fill = simulate_paper_fill(req.price, req.side, req.quantity, segment=req.segment)

    try:
        new_cash = update_cash_balance(acc.cash_balance, req.side, fill["turnover"], fill["charges"])
        new_qty, new_avg, realized = apply_position_fill(
            cur_qty, cur_avg, req.side, req.quantity, fill["fill_price"]
        )
    except ValueError as exc:
        raise AppError(str(exc), status_code=400, error_code="paper_order_rejected") from exc

    acc.cash_balance = new_cash
    acc.realized_pnl = round(acc.realized_pnl + realized - fill["charges"], 2)

    if pos is None and new_qty > 0:
        pos = PaperPosition(
            account_id=acc.id,
            canonical_symbol=symbol,
            quantity=new_qty,
            average_price=new_avg,
        )
        db.add(pos)
    elif pos is not None:
        pos.quantity = new_qty
        pos.average_price = new_avg

    order = PaperOrder(
        account_id=acc.id,
        canonical_symbol=symbol,
        side=req.side,
        order_type=req.order_type,
        quantity=req.quantity,
        requested_price=req.price,
        filled_price=fill["fill_price"],
        charges=fill["charges"],
        slippage_cost=fill["slippage_cost"],
        status="FILLED",
        notes=req.notes,
    )
    db.add(order)

    # Auto-log realized exits into Trade Journal
    if req.side == "SELL":
        db.add(
            TradeJournalEntry(
                user_id=user_id,
                canonical_symbol=symbol,
                side="LONG_EXIT",
                entry_price=cur_avg,
                exit_price=fill["fill_price"],
                quantity=req.quantity,
                pnl=round(realized - fill["charges"], 2),
                setup_tag="paper_trade",
                emotion_tag="disciplined",
                notes=req.notes or "Auto-logged from paper trading exit",
            )
        )

    await db.commit()
    await db.refresh(order)
    return {
        "order": order,
        "cash_balance": acc.cash_balance,
        "realized_pnl": acc.realized_pnl,
    }

"""Paper trading API routes (strictly separated from live brokerage)."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_permission
from app.database.session import get_db
from app.models.user import User
from app.paper_trading.orders import VirtualOrderRequest
from app.schemas.paper_trading import PaperOrderOut, PaperPositionOut
from app.services.paper_trading_service import get_paper_account_summary, place_paper_order

router = APIRouter(prefix="/paper-trading", tags=["Paper Trading"])


@router.get("/account")
async def get_account(
    current_user: User = Depends(require_permission("paper_trading:trade")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    data = await get_paper_account_summary(db, current_user.id)
    data["positions"] = [PaperPositionOut.model_validate(p) for p in data["positions"]]
    data["orders"] = [PaperOrderOut.model_validate(o) for o in data["orders"]]
    return data


@router.post("/orders")
async def submit_paper_order(
    payload: VirtualOrderRequest,
    current_user: User = Depends(require_permission("paper_trading:trade")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    res = await place_paper_order(db, current_user.id, payload)
    return {
        "order": PaperOrderOut.model_validate(res["order"]),
        "cash_balance": res["cash_balance"],
        "realized_pnl": res["realized_pnl"],
    }

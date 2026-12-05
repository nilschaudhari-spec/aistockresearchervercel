"""Strategy CRUD API routes."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_permission
from app.database.session import get_db
from app.models.user import User
from app.schemas.backtest import StrategyCreate, StrategyOut
from app.services.backtesting_service import create_strategy, list_strategies

router = APIRouter(prefix="/strategies", tags=["Strategies"])


@router.post("", response_model=StrategyOut, status_code=status.HTTP_201_CREATED)
async def add_strategy(
    payload: StrategyCreate,
    current_user: User = Depends(require_permission("backtest:run")),
    db: AsyncSession = Depends(get_db),
) -> object:
    return await create_strategy(db, current_user.id, payload)


@router.get("", response_model=list[StrategyOut])
async def get_strategies(
    current_user: User = Depends(require_permission("backtest:run")),
    db: AsyncSession = Depends(get_db),
) -> list:
    return await list_strategies(db, current_user.id)

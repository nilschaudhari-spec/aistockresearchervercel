"""Backtesting API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_permission
from app.database.session import get_db
from app.models.user import User
from app.schemas.backtest import BacktestRequest
from app.services.backtesting_service import execute_and_save_backtest, list_backtest_runs

router = APIRouter(prefix="/backtesting", tags=["Backtesting"])


@router.post("/run")
async def run_backtest_endpoint(
    payload: BacktestRequest,
    current_user: User = Depends(require_permission("backtest:run")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await execute_and_save_backtest(db, current_user.id, payload)


@router.get("/history")
async def get_backtest_history(
    current_user: User = Depends(require_permission("backtest:run")),
    db: AsyncSession = Depends(get_db),
) -> list[dict]:
    runs = await list_backtest_runs(db, current_user.id)
    return [
        {
            "id": r.id,
            "canonical_symbol": r.canonical_symbol,
            "timeframe": r.timeframe,
            "total_return_pct": r.total_return_pct,
            "sharpe_ratio": r.sharpe_ratio,
            "max_drawdown_pct": r.max_drawdown_pct,
            "created_at": r.created_at,
        }
        for r in runs
    ]

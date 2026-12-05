"""Fundamental analysis API routes."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_permission
from app.core.exceptions import NotFoundError
from app.database.session import get_db
from app.models.user import User
from app.schemas.fundamental import FundamentalAnalysisOut, FundamentalInputRequest
from app.services.fundamental_service import (
    get_latest_fundamentals,
    upsert_and_analyze_fundamentals,
)

router = APIRouter(prefix="/fundamentals", tags=["Fundamentals"])


@router.post("/analyze", response_model=FundamentalAnalysisOut)
async def analyze_fundamentals(
    payload: FundamentalInputRequest,
    _: User = Depends(require_permission("fundamentals:read")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await upsert_and_analyze_fundamentals(db, payload)


@router.get("/{symbol}", response_model=FundamentalAnalysisOut)
async def get_fundamentals(
    symbol: str,
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    res = await get_latest_fundamentals(db, symbol)
    if res is None:
        raise NotFoundError(f"No fundamental data stored for '{symbol}'")
    return res

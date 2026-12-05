"""Technical analysis API routes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.technical import TechnicalAnalysisResponse
from app.services.technical_service import compute_technical_analysis

router = APIRouter(prefix="/technical-analysis", tags=["Technical Analysis"])


@router.get("/{symbol}", response_model=TechnicalAnalysisResponse)
async def get_technical_analysis(
    symbol: str,
    timeframe: str = Query(default="1D"),
    limit: int = Query(default=250, ge=5, le=2000),
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> TechnicalAnalysisResponse:
    return await compute_technical_analysis(db, symbol, timeframe, limit)

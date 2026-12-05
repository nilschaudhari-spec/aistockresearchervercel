"""Pattern recognition API routes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.database.session import get_db
from app.models.user import User
from app.schemas.pattern import PatternAnalysisResponse
from app.services.pattern_service import analyze_symbol_patterns

router = APIRouter(prefix="/patterns", tags=["Patterns"])


@router.get("/{symbol}", response_model=PatternAnalysisResponse)
async def get_patterns(
    symbol: str,
    timeframe: str = Query(default="1D"),
    limit: int = Query(default=200, ge=10, le=1000),
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> PatternAnalysisResponse:
    return await analyze_symbol_patterns(db, symbol, timeframe, limit)

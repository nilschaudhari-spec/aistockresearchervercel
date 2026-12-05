"""News intelligence API routes."""

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, require_permission
from app.database.session import get_db
from app.models.user import User
from app.schemas.news import NewsArticleOut, NewsIngestRequest
from app.services.news_service import ingest_news_items, query_news

router = APIRouter(prefix="/news", tags=["News Intelligence"])


@router.post("/ingest")
async def ingest_news(
    payload: NewsIngestRequest,
    _: User = Depends(require_permission("scanner:write")),
    db: AsyncSession = Depends(get_db),
) -> dict:
    return await ingest_news_items(db, payload.items)


@router.get("")
async def get_news(
    symbol: str | None = Query(default=None),
    sector: str | None = Query(default=None),
    limit: int = Query(default=50, ge=1, le=200),
    _: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> dict:
    data = await query_news(db, symbol=symbol, sector=sector, limit=limit)
    data["articles"] = [NewsArticleOut.model_validate(a) for a in data["articles"]]
    return data

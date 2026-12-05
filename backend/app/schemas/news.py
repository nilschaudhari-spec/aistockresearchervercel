"""News intelligence API schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.news_intelligence.normalization import RawNewsItem


class NewsIngestRequest(BaseModel):
    items: list[RawNewsItem] = Field(min_length=1)


class NewsArticleOut(BaseModel):
    id: str
    title: str
    summary: str
    source: str
    url: str
    published_at: datetime
    event_type: str
    sentiment_label: str
    sentiment_score: float
    credibility_score: float
    impact_score: float
    symbols: list[str]
    sectors: list[str]

    model_config = {"from_attributes": True}

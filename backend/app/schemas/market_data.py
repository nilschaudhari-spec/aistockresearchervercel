"""Market data API schemas."""

from pydantic import BaseModel, Field

from app.market_data.base import CandleBar, DataFreshness, ProviderHealth, QuoteSnapshot
from app.market_data.validation import DataQualityReport


class CandleIngestRequest(BaseModel):
    canonical_symbol: str
    timeframe: str = "1D"
    bars: list[CandleBar] = Field(min_length=1)


class CandleIngestResponse(BaseModel):
    canonical_symbol: str
    timeframe: str
    inserted: int
    quality: DataQualityReport


class HistoricalCandlesResponse(BaseModel):
    canonical_symbol: str
    timeframe: str
    count: int
    freshness: DataFreshness
    quality: DataQualityReport
    candles: list[CandleBar]


__all__ = [
    "CandleIngestRequest",
    "CandleIngestResponse",
    "HistoricalCandlesResponse",
    "ProviderHealth",
    "QuoteSnapshot",
]

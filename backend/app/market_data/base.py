"""Market data provider contract, normalized DTOs, and freshness metadata."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


class ProviderCapabilities(BaseModel):
    exchanges: list[str] = Field(default_factory=lambda: ["NSE"])
    supports_live_quotes: bool = False
    supports_historical_ohlcv: bool = True
    supports_option_chain: bool = False
    supports_fundamentals: bool = False
    supported_timeframes: list[str] = Field(
        default_factory=lambda: ["1m", "5m", "15m", "1h", "1D", "1W", "1M"]
    )
    supports_live_orders: bool = False


class DataFreshness(BaseModel):
    provider: str
    timestamp: datetime
    is_delayed: bool = True
    delay_seconds: int = 900
    quality_score: float = 100.0
    status: Literal["live", "delayed", "historical", "stale", "unconfigured"] = "delayed"
    last_successful_update: datetime


class CandleBar(BaseModel):
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float = 0.0
    open_interest: float | None = None
    provider: str = "unknown"


class QuoteSnapshot(BaseModel):
    canonical_symbol: str
    last_price: float
    prev_close: float
    change: float
    change_pct: float
    volume: float
    freshness: DataFreshness


class ProviderHealth(BaseModel):
    name: str
    configured: bool
    healthy: bool
    status: Literal["ready", "unconfigured", "degraded", "error"]
    message: str
    capabilities: ProviderCapabilities


class MarketDataProvider(ABC):
    """Abstract base adapter for Indian market data and broker feeds."""

    name: str = "base"

    @abstractmethod
    def is_configured(self) -> bool:
        """Return True only when required credentials/licenses are present."""

    @abstractmethod
    def capabilities(self) -> ProviderCapabilities:
        """Describe supported exchanges, timeframes, and data categories."""

    @abstractmethod
    async def health_check(self) -> ProviderHealth:
        """Validate configuration and connectivity without faking external success."""

    @abstractmethod
    async def get_historical_candles(
        self,
        canonical_symbol: str,
        timeframe: str,
        start: datetime,
        end: datetime,
    ) -> list[CandleBar]:
        """Fetch historical OHLCV bars."""

    @abstractmethod
    async def get_quote(self, canonical_symbol: str) -> QuoteSnapshot:
        """Fetch latest quote with explicit DataFreshness."""

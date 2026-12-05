"""Scanner API schemas."""

from datetime import datetime

from pydantic import BaseModel, Field

from app.scanner.profiles import ScannerFilterSpec


class ScannerResultItem(BaseModel):
    instrument_id: str
    canonical_symbol: str
    symbol: str
    name: str
    exchange: str
    instrument_type: str
    sector: str
    price: float
    change_pct: float
    volume: float
    relative_volume: float
    trend: str
    technical_score: float
    pattern: str
    market_regime: str
    research_score: float
    risk_score: float
    trigger: str
    evidence: list[str] = Field(default_factory=list)
    timestamp: datetime


class ScannerRunRequest(BaseModel):
    profile_id: str | None = None
    filters: ScannerFilterSpec = Field(default_factory=ScannerFilterSpec)
    sort_by: str = "research_score"
    sort_desc: bool = True
    page: int = Field(default=1, ge=1)
    page_size: int = Field(default=25, ge=1, le=200)


class ScannerRunResponse(BaseModel):
    total: int
    page: int
    page_size: int
    timeframe: str
    results: list[ScannerResultItem]


class SavedScanCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    category: str = "swing"
    filters: ScannerFilterSpec


class SavedScanOut(BaseModel):
    id: str
    name: str
    category: str
    filters: dict

    model_config = {"from_attributes": True}

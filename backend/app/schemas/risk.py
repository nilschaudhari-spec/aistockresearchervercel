"""Risk and derivatives evaluation schemas."""

from typing import Any

from pydantic import BaseModel, Field

from app.risk.risk_limits import RiskLimitsConfig


class TradeRiskRequest(BaseModel):
    canonical_symbol: str
    entry_price: float = Field(gt=0)
    stop_loss: float = Field(gt=0)
    target_price: float = Field(gt=0)
    capital: float = Field(default=1_000_000.0, gt=0)
    atr: float | None = None
    avg_volume: float = Field(default=500_000.0, ge=0)
    lot_size: int = Field(default=1, ge=1)
    event_risk_flag: bool = False
    limits: RiskLimitsConfig = Field(default_factory=RiskLimitsConfig)


class OptionGreeksRequest(BaseModel):
    spot: float = Field(gt=0)
    strike: float = Field(gt=0)
    days_to_expiry: int = Field(default=14, ge=1)
    rate: float = 0.065
    iv: float = Field(default=0.18, gt=0)
    option_type: str = "CE"


class OptionChainRequest(BaseModel):
    spot: float = Field(gt=0)
    days_to_expiry: int = Field(default=14, ge=1)
    strikes: list[dict[str, Any]]


class FuturesAnalysisRequest(BaseModel):
    spot: float = Field(gt=0)
    futures_price: float = Field(gt=0)
    price_change_pct: float = 0.0
    oi_change_pct: float = 0.0
    days_to_expiry: int = Field(default=20, ge=1)


class ImpliedVolRequest(BaseModel):
    market_price: float = Field(gt=0)
    spot: float = Field(gt=0)
    strike: float = Field(gt=0)
    days_to_expiry: int = Field(default=14, ge=1)
    rate: float = 0.065
    option_type: str = "CE"


class StrategyPayoffRequest(BaseModel):
    spot: float = Field(gt=0)
    legs: list[dict[str, Any]] = Field(min_length=1)

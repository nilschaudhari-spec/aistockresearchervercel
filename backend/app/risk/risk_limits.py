"""Configurable independent risk limit specification."""

from pydantic import BaseModel, Field


class RiskLimitsConfig(BaseModel):
    max_trade_risk_pct: float = Field(default=1.5, gt=0, le=10.0)
    max_daily_loss_pct: float = Field(default=3.0, gt=0, le=20.0)
    max_portfolio_risk_pct: float = Field(default=10.0, gt=0, le=50.0)
    max_sector_exposure_pct: float = Field(default=30.0, gt=0, le=100.0)
    max_instrument_exposure_pct: float = Field(default=15.0, gt=0, le=100.0)
    max_leverage: float = Field(default=2.0, ge=1.0, le=10.0)
    max_drawdown_pct: float = Field(default=15.0, gt=0, le=50.0)
    max_positions: int = Field(default=15, ge=1, le=100)
    min_daily_turnover_inr: float = Field(default=5_000_000.0, ge=0.0)
    min_risk_reward: float = Field(default=1.5, gt=0.0)

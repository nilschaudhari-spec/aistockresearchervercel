"""Technical analysis request/response schemas."""

from typing import Any

from pydantic import BaseModel, Field


class IndicatorSnapshot(BaseModel):
    sma_20: float | None = None
    sma_50: float | None = None
    sma_200: float | None = None
    ema_12: float | None = None
    ema_20: float | None = None
    ema_50: float | None = None
    rsi_14: float | None = None
    macd: float | None = None
    macd_signal: float | None = None
    macd_histogram: float | None = None
    supertrend: float | None = None
    supertrend_direction: int | None = None
    bb_upper: float | None = None
    bb_middle: float | None = None
    bb_lower: float | None = None
    atr_14: float | None = None
    adx_14: float | None = None
    plus_di: float | None = None
    minus_di: float | None = None
    vwap: float | None = None
    stoch_k: float | None = None
    stoch_d: float | None = None
    stoch_rsi_k: float | None = None
    cci_20: float | None = None
    obv: float | None = None
    mfi_14: float | None = None
    roc_12: float | None = None
    williams_r_14: float | None = None
    parabolic_sar: float | None = None
    keltner_upper: float | None = None
    keltner_lower: float | None = None
    donchian_upper: float | None = None
    donchian_lower: float | None = None
    ichimoku_tenkan: float | None = None
    ichimoku_kijun: float | None = None


class TechnicalAnalysisResponse(BaseModel):
    canonical_symbol: str
    timeframe: str
    last_close: float
    trend: str
    momentum: str
    technical_score: float
    support_levels: list[float] = Field(default_factory=list)
    resistance_levels: list[float] = Field(default_factory=list)
    pivots: dict[str, float] = Field(default_factory=dict)
    fibonacci: dict[str, float] = Field(default_factory=dict)
    indicators: IndicatorSnapshot
    series: dict[str, list[float | None]] = Field(default_factory=dict)
    evidence: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)

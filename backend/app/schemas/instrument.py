"""Instrument master Pydantic schemas."""

from typing import Any

from pydantic import BaseModel, Field


class InstrumentCreate(BaseModel):
    exchange: str = Field(pattern="^(NSE|BSE|MCX)$")
    symbol: str = Field(min_length=1, max_length=48)
    name: str = Field(min_length=1, max_length=200)
    isin: str | None = None
    instrument_type: str = Field(
        default="EQ",
        pattern="^(EQ|INDEX|FUT|OPT|COMMODITY_FUT|COMMODITY_OPT)$",
    )
    segment: str = "CASH"
    sector: str = "Diversified"
    lot_size: int = Field(default=1, ge=1)
    tick_size: float = Field(default=0.05, gt=0)
    underlying_symbol: str | None = None
    expiry_date: str | None = None
    strike_price: float | None = None
    option_type: str | None = None
    metadata_json: dict[str, Any] = Field(default_factory=dict)


class InstrumentOut(BaseModel):
    id: str
    canonical_symbol: str
    exchange: str
    symbol: str
    name: str
    isin: str | None
    instrument_type: str
    segment: str
    sector: str
    lot_size: int
    tick_size: float
    underlying_symbol: str | None
    expiry_date: str | None
    strike_price: float | None
    option_type: str | None
    is_active: bool

    model_config = {"from_attributes": True}

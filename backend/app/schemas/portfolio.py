"""Portfolio & watchlist schemas."""

from pydantic import BaseModel, Field


class PortfolioCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    cash_balance: float = Field(default=1_000_000.0, ge=0.0)


class HoldingInput(BaseModel):
    canonical_symbol: str
    quantity: int = Field(gt=0)
    average_price: float = Field(gt=0.0)
    sector: str = "Diversified"


class PortfolioOut(BaseModel):
    id: str
    name: str
    cash_balance: float
    currency: str

    model_config = {"from_attributes": True}


class WatchlistCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    symbols: list[str] = Field(default_factory=list)


class WatchlistOut(BaseModel):
    id: str
    name: str
    symbols: list[str]

    model_config = {"from_attributes": True}

"""Paper trading order validation."""

from pydantic import BaseModel, Field


class VirtualOrderRequest(BaseModel):
    canonical_symbol: str
    side: str = Field(pattern="^(BUY|SELL)$")
    order_type: str = Field(default="MARKET", pattern="^(MARKET|LIMIT)$")
    quantity: int = Field(gt=0)
    price: float = Field(gt=0.0)
    segment: str = "CASH_DELIVERY"
    notes: str = ""

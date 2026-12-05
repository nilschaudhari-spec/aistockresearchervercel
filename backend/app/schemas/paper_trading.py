"""Paper trading and Trade Journal API schemas."""

from datetime import datetime

from pydantic import BaseModel, Field


class PaperOrderOut(BaseModel):
    id: str
    canonical_symbol: str
    side: str
    order_type: str
    quantity: int
    requested_price: float
    filled_price: float
    charges: float
    slippage_cost: float
    status: str
    notes: str
    created_at: datetime

    model_config = {"from_attributes": True}


class PaperPositionOut(BaseModel):
    id: str
    canonical_symbol: str
    quantity: int
    average_price: float

    model_config = {"from_attributes": True}


class JournalEntryCreate(BaseModel):
    canonical_symbol: str
    side: str = Field(pattern="^(BUY|SELL|LONG|SHORT)$")
    entry_price: float = Field(gt=0)
    exit_price: float | None = Field(default=None, gt=0)
    quantity: int = Field(gt=0)
    setup_tag: str = "breakout"
    emotion_tag: str = "disciplined"
    notes: str = ""


class JournalEntryOut(BaseModel):
    id: str
    canonical_symbol: str
    side: str
    entry_price: float
    exit_price: float | None
    quantity: int
    pnl: float
    setup_tag: str
    emotion_tag: str
    notes: str
    created_at: datetime

    model_config = {"from_attributes": True}

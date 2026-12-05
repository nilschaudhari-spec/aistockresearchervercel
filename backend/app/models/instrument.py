"""Instrument master model for NSE, BSE, and MCX."""

from sqlalchemy import Boolean, Float, Index, Integer, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Instrument(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "instruments"

    canonical_symbol: Mapped[str] = mapped_column(
        String(64), unique=True, index=True, nullable=False
    )  # e.g. NSE:RELIANCE
    exchange: Mapped[str] = mapped_column(String(16), index=True, nullable=False)  # NSE, BSE, MCX
    symbol: Mapped[str] = mapped_column(String(48), index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    isin: Mapped[str | None] = mapped_column(String(24), index=True, nullable=True)
    instrument_type: Mapped[str] = mapped_column(
        String(32), index=True, nullable=False
    )  # EQ, INDEX, FUT, OPT, COMMODITY_FUT, COMMODITY_OPT
    segment: Mapped[str] = mapped_column(String(32), default="CASH", nullable=False)
    sector: Mapped[str] = mapped_column(String(64), default="Diversified", index=True, nullable=False)
    lot_size: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    tick_size: Mapped[float] = mapped_column(Float, default=0.05, nullable=False)
    underlying_symbol: Mapped[str | None] = mapped_column(String(48), nullable=True)
    expiry_date: Mapped[str | None] = mapped_column(String(20), nullable=True)
    strike_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    option_type: Mapped[str | None] = mapped_column(String(4), nullable=True)  # CE / PE
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

    __table_args__ = (
        Index("ix_instruments_exchange_symbol", "exchange", "symbol"),
        Index("ix_instruments_type_sector", "instrument_type", "sector"),
    )

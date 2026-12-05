"""Trade journal entry model."""

from sqlalchemy import Float, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class TradeJournalEntry(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "trade_journal_entries"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    canonical_symbol: Mapped[str] = mapped_column(String(64), nullable=False)
    side: Mapped[str] = mapped_column(String(8), nullable=False)
    entry_price: Mapped[float] = mapped_column(Float, nullable=False)
    exit_price: Mapped[float | None] = mapped_column(Float, nullable=True)
    quantity: Mapped[int] = mapped_column(nullable=False)
    pnl: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    setup_tag: Mapped[str] = mapped_column(String(64), default="breakout", nullable=False)
    emotion_tag: Mapped[str] = mapped_column(String(64), default="disciplined", nullable=False)
    notes: Mapped[str] = mapped_column(Text, default="", nullable=False)
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

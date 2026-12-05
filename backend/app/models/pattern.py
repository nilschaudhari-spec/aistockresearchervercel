"""Saved scanner profile model (and pattern export alias)."""

from sqlalchemy import ForeignKey, JSON, String
from sqlalchemy.orm import Mapped, mapped_column

from app.database.base import Base, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.technical_signal import DetectedPattern

__all__ = ["DetectedPattern", "SavedScanProfile"]


class SavedScanProfile(Base, UUIDPrimaryKeyMixin, TimestampMixin):
    __tablename__ = "saved_scan_profiles"

    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    category: Mapped[str] = mapped_column(String(32), default="swing", nullable=False)
    filters: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)

"""Indian financial market calendar for NSE, BSE, and MCX sessions and holidays."""

from datetime import date, datetime, time
from typing import Literal

from app.utils.date_time import IST, now_ist

# Representative Indian market trading holidays (configurable/extensible)
INDIAN_MARKET_HOLIDAYS: dict[date, str] = {
    date(2026, 1, 26): "Republic Day",
    date(2026, 3, 3): "Holi",
    date(2026, 3, 26): "Shri Ram Navami",
    date(2026, 3, 31): "Shri Mahavir Jayanti",
    date(2026, 4, 3): "Good Friday",
    date(2026, 4, 14): "Dr. Baba Saheb Ambedkar Jayanti",
    date(2026, 5, 1): "Maharashtra Day",
    date(2026, 5, 28): "Bakri Id",
    date(2026, 6, 26): "Muharram",
    date(2026, 9, 14): "Ganesh Chaturthi",
    date(2026, 10, 2): "Mahatma Gandhi Jayanti",
    date(2026, 10, 20): "Dussehra",
    date(2026, 11, 10): "Diwali Balipratipada",
    date(2026, 11, 24): "Prakash Gurpurb Sri Guru Nanak Dev",
    date(2026, 12, 25): "Christmas",
}


def is_trading_day(day: date, exchange: str = "NSE") -> bool:
    """Return True if the exchange is normally open on the given date."""
    if day.weekday() >= 5:  # Saturday / Sunday
        return False
    if day in INDIAN_MARKET_HOLIDAYS:
        # MCX evening session may still open on select regional holidays,
        # but default holiday guard treats listed national holidays as closed.
        return False
    return True


def get_market_session(
    dt: datetime | None = None,
    exchange: Literal["NSE", "BSE", "MCX"] = "NSE",
) -> str:
    """Classify the current Indian market session."""
    current = (dt or now_ist()).astimezone(IST)
    if not is_trading_day(current.date(), exchange):
        return "holiday_or_weekend"

    t = current.time()
    if exchange in ("NSE", "BSE"):
        if time(9, 0) <= t < time(9, 15):
            return "pre_open"
        if time(9, 15) <= t <= time(15, 30):
            return "regular_open"
        if time(15, 30) < t <= time(16, 0):
            return "post_close"
        return "closed"

    # MCX commodity derivatives operate 09:00 to 23:30/23:55 IST
    if time(9, 0) <= t <= time(23, 30):
        return "mcx_open"
    return "closed"

"""Historical OHLCV ingestion and query with idempotent deduplication."""

from datetime import datetime, timezone

from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.market_data.base import CandleBar
from app.market_data.normalization import normalize_candle_series, resample_candles
from app.market_data.validation import DataQualityReport, validate_candles
from app.models.candle import Candle
from app.models.instrument import Instrument


async def ingest_candles(
    db: AsyncSession,
    instrument: Instrument,
    timeframe: str,
    bars: list[CandleBar],
) -> tuple[int, DataQualityReport]:
    """Validate and idempotently ingest OHLCV candles into the database."""
    normalized = normalize_candle_series(bars)
    report = validate_candles(normalized)
    if not report.valid:
        return 0, report

    has_real_feed = any(b.provider != "local_historical_fixture" for b in normalized)
    if has_real_feed:
        await db.execute(
            delete(Candle).where(
                Candle.instrument_id == instrument.id,
                Candle.timeframe == timeframe,
                Candle.provider == "local_historical_fixture",
            )
        )

    existing_rows = (
        await db.execute(
            select(Candle).where(
                Candle.instrument_id == instrument.id,
                Candle.timeframe == timeframe,
            )
        )
    ).scalars().all()
    existing_by_ts: dict[datetime, Candle] = {
        (row.timestamp if row.timestamp.tzinfo else row.timestamp.replace(tzinfo=timezone.utc)): row
        for row in existing_rows
    }

    inserted = 0
    updated = 0
    for bar in normalized:
        existing_row = existing_by_ts.get(bar.timestamp)
        if existing_row is not None:
            if (
                existing_row.open != bar.open
                or existing_row.high != bar.high
                or existing_row.low != bar.low
                or existing_row.close != bar.close
                or existing_row.volume != bar.volume
                or existing_row.provider != bar.provider
            ):
                existing_row.open = bar.open
                existing_row.high = bar.high
                existing_row.low = bar.low
                existing_row.close = bar.close
                existing_row.volume = bar.volume
                existing_row.open_interest = bar.open_interest
                existing_row.provider = bar.provider
                updated += 1
            continue

        row = Candle(
            instrument_id=instrument.id,
            timeframe=timeframe,
            timestamp=bar.timestamp,
            open=bar.open,
            high=bar.high,
            low=bar.low,
            close=bar.close,
            volume=bar.volume,
            open_interest=bar.open_interest,
            provider=bar.provider,
        )
        db.add(row)
        existing_by_ts[bar.timestamp] = row
        inserted += 1

    if inserted or updated:
        await db.commit()
    return inserted, report


async def load_candles(
    db: AsyncSession,
    instrument: Instrument,
    timeframe: str = "1D",
    limit: int = 250,
) -> list[CandleBar]:
    """Load candles from DB for exact timeframe or resample from available 1D/1m bars."""
    rows = (
        await db.execute(
            select(Candle)
            .where(Candle.instrument_id == instrument.id, Candle.timeframe == timeframe)
            .order_by(Candle.timestamp.desc())
            .limit(limit)
        )
    ).scalars().all()

    if rows:
        bars = [
            CandleBar(
                timestamp=r.timestamp if r.timestamp.tzinfo else r.timestamp.replace(tzinfo=timezone.utc),
                open=r.open,
                high=r.high,
                low=r.low,
                close=r.close,
                volume=r.volume,
                open_interest=r.open_interest,
                provider=r.provider,
            )
            for r in reversed(rows)
        ]
        return bars

    # Fallback: check 1D or 1m stored candles and resample if possible
    for base_tf in ("1m", "5m", "15m", "1h", "1D"):
        if base_tf == timeframe:
            continue
        base_rows = (
            await db.execute(
                select(Candle)
                .where(Candle.instrument_id == instrument.id, Candle.timeframe == base_tf)
                .order_by(Candle.timestamp.asc())
            )
        ).scalars().all()
        if base_rows:
            base_bars = [
                CandleBar(
                    timestamp=r.timestamp if r.timestamp.tzinfo else r.timestamp.replace(tzinfo=timezone.utc),
                    open=r.open,
                    high=r.high,
                    low=r.low,
                    close=r.close,
                    volume=r.volume,
                    open_interest=r.open_interest,
                    provider=r.provider,
                )
                for r in base_rows
            ]
            try:
                resampled = resample_candles(base_bars, timeframe)
                return resampled[-limit:]
            except ValueError:
                return base_bars[-limit:]
    return []

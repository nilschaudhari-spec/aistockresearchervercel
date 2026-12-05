"""OHLCV data quality validation (duplicates, gaps, OHLC invariants, outliers, staleness)."""

from datetime import datetime, timedelta, timezone

from pydantic import BaseModel, Field

from app.market_data.base import CandleBar


class DataQualityIssue(BaseModel):
    code: str
    severity: str
    message: str
    index: int | None = None


class DataQualityReport(BaseModel):
    valid: bool
    total_bars: int
    quality_score: float
    is_stale: bool
    issues: list[DataQualityIssue] = Field(default_factory=list)


def validate_candles(
    bars: list[CandleBar],
    expected_step_minutes: int | None = None,
    stale_after_minutes: int | None = None,
    reference_time: datetime | None = None,
) -> DataQualityReport:
    """Validate OHLCV integrity, ordering, duplicates, volume, outliers, and staleness."""
    issues: list[DataQualityIssue] = []
    if not bars:
        return DataQualityReport(
            valid=False,
            total_bars=0,
            quality_score=0.0,
            is_stale=True,
            issues=[DataQualityIssue(code="empty_series", severity="error", message="No candles provided")],
        )

    seen_ts: set[datetime] = set()
    prev_ts: datetime | None = None
    prev_close: float | None = None

    for idx, bar in enumerate(bars):
        if bar.timestamp in seen_ts:
            issues.append(
                DataQualityIssue(
                    code="duplicate_timestamp",
                    severity="error",
                    message=f"Duplicate timestamp at {bar.timestamp.isoformat()}",
                    index=idx,
                )
            )
        seen_ts.add(bar.timestamp)

        if prev_ts is not None and bar.timestamp < prev_ts:
            issues.append(
                DataQualityIssue(
                    code="unordered_timestamp",
                    severity="error",
                    message=f"Timestamp {bar.timestamp.isoformat()} precedes {prev_ts.isoformat()}",
                    index=idx,
                )
            )

        if expected_step_minutes and prev_ts is not None:
            gap = (bar.timestamp - prev_ts).total_seconds() / 60.0
            if gap > expected_step_minutes * 1.5:
                issues.append(
                    DataQualityIssue(
                        code="missing_candles",
                        severity="warning",
                        message=f"Gap of {gap:.1f} minutes detected",
                        index=idx,
                    )
                )

        if bar.open <= 0 or bar.high <= 0 or bar.low <= 0 or bar.close <= 0:
            issues.append(
                DataQualityIssue(
                    code="non_positive_price",
                    severity="error",
                    message="OHLC prices must be strictly positive",
                    index=idx,
                )
            )

        if bar.high < max(bar.open, bar.close) or bar.low > min(bar.open, bar.close) or bar.high < bar.low:
            issues.append(
                DataQualityIssue(
                    code="invalid_ohlc",
                    severity="error",
                    message="Invalid OHLC relationship (high/low bounds violated)",
                    index=idx,
                )
            )

        if bar.volume < 0:
            issues.append(
                DataQualityIssue(
                    code="negative_volume",
                    severity="error",
                    message="Volume cannot be negative",
                    index=idx,
                )
            )

        if prev_close is not None and prev_close > 0:
            jump_pct = abs(bar.close - prev_close) / prev_close * 100.0
            if jump_pct > 45.0:
                issues.append(
                    DataQualityIssue(
                        code="price_outlier",
                        severity="warning",
                        message=f"Extreme single-bar move of {jump_pct:.2f}%",
                        index=idx,
                    )
                )

        prev_ts = bar.timestamp
        prev_close = bar.close

    is_stale = False
    if stale_after_minutes is not None and prev_ts is not None:
        now = reference_time or datetime.now(timezone.utc)
        last_ts = prev_ts if prev_ts.tzinfo else prev_ts.replace(tzinfo=timezone.utc)
        if now - last_ts > timedelta(minutes=stale_after_minutes):
            is_stale = True
            issues.append(
                DataQualityIssue(
                    code="stale_data",
                    severity="warning",
                    message=f"Latest candle {last_ts.isoformat()} exceeds freshness threshold",
                )
            )

    errors = sum(1 for i in issues if i.severity == "error")
    warnings = sum(1 for i in issues if i.severity == "warning")
    score = max(0.0, 100.0 - errors * 25.0 - warnings * 5.0)
    return DataQualityReport(
        valid=errors == 0,
        total_bars=len(bars),
        quality_score=round(score, 2),
        is_stale=is_stale,
        issues=issues,
    )


def detect_provider_mismatch(
    bars_a: list[CandleBar],
    bars_b: list[CandleBar],
    tolerance_pct: float = 1.0,
) -> list[DataQualityIssue]:
    """Compare close prices across two providers on matching timestamps."""
    map_b = {b.timestamp: b for b in bars_b}
    mismatches: list[DataQualityIssue] = []
    for idx, a in enumerate(bars_a):
        b = map_b.get(a.timestamp)
        if b is None or a.close <= 0:
            continue
        diff_pct = abs(a.close - b.close) / a.close * 100.0
        if diff_pct > tolerance_pct:
            mismatches.append(
                DataQualityIssue(
                    code="provider_mismatch",
                    severity="warning",
                    message=f"Close mismatch {diff_pct:.2f}% at {a.timestamp.isoformat()}",
                    index=idx,
                )
            )
    return mismatches

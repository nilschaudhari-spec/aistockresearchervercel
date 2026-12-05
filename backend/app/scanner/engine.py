"""Market scanner execution engine."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.market_data.historical import load_candles
from app.models.candle import Candle
from app.models.instrument import Instrument
from app.patterns.breakout.base import volume_ratio
from app.scanner.filters import matches_instrument_filters, matches_metric_filters
from app.scanner.profiles import DEFAULT_SCAN_PROFILES, ScannerFilterSpec
from app.scanner.ranking import rank_and_paginate
from app.scanner.rules import evaluate_triggers_and_evidence
from app.schemas.scanner import ScannerResultItem, ScannerRunRequest, ScannerRunResponse
from app.services.instrument_service import ensure_default_instruments
from app.services.pattern_service import detect_patterns_from_bars
from app.services.technical_service import analyze_technical_bars
from app.utils.math_utils import clamp, pct_change


async def execute_scan(db: AsyncSession, req: ScannerRunRequest) -> ScannerRunResponse:
    spec: ScannerFilterSpec = req.filters
    if req.profile_id and req.profile_id in DEFAULT_SCAN_PROFILES:
        spec = DEFAULT_SCAN_PROFILES[req.profile_id].filters

    await ensure_default_instruments(db)
    # Query only instruments that have stored candles so full 7,000+ NSE/BSE catalog scans stay fast
    inst_with_candles = select(Candle.instrument_id).distinct()
    instruments = list(
        (
            await db.execute(
                select(Instrument).where(
                    Instrument.is_active.is_(True),
                    Instrument.id.in_(inst_with_candles),
                )
            )
        )
        .scalars()
        .all()
    )
    matched: list[ScannerResultItem] = []

    for inst in instruments:
        if not matches_instrument_filters(inst, spec):
            continue
        bars = await load_candles(db, inst, timeframe=spec.timeframe, limit=150)
        if len(bars) < 5:
            continue

        tech = analyze_technical_bars(inst.canonical_symbol, spec.timeframe, bars, include_series=False)
        patterns = detect_patterns_from_bars(inst.canonical_symbol, spec.timeframe, bars)
        rel_vol = round(volume_ratio(bars, lookback=20), 2)
        last_bar = bars[-1]
        prev_close = bars[-2].close if len(bars) >= 2 else last_bar.open
        chg_pct = round(pct_change(prev_close, last_bar.close), 2)

        if not matches_metric_filters(spec, last_bar.close, last_bar.volume, rel_vol, tech, patterns):
            continue

        top_pattern = (
            patterns.breakouts[0].pattern_name
            if patterns.breakouts
            else (
                patterns.chart_patterns[0].pattern_name
                if patterns.chart_patterns
                else (
                    patterns.candlestick_patterns[-1].pattern_name
                    if patterns.candlestick_patterns
                    else "None"
                )
            )
        )
        trigger, evidence = evaluate_triggers_and_evidence(tech, patterns, rel_vol)

        # Preliminary deterministic research & risk scores
        research_score = round(clamp(tech.technical_score * 0.65 + patterns.pattern_score * 0.35, 0.0, 100.0), 2)
        atr_pct = ((tech.indicators.atr_14 or 0.0) / max(1.0, last_bar.close)) * 100.0
        risk_score = round(clamp(25.0 + atr_pct * 10.0, 5.0, 95.0), 2)
        regime = "trending" if (tech.indicators.adx_14 or 0.0) >= 25.0 else "range_bound"

        matched.append(
            ScannerResultItem(
                instrument_id=inst.id,
                canonical_symbol=inst.canonical_symbol,
                symbol=inst.symbol,
                name=inst.name,
                exchange=inst.exchange,
                instrument_type=inst.instrument_type,
                sector=inst.sector,
                price=last_bar.close,
                change_pct=chg_pct,
                volume=last_bar.volume,
                relative_volume=rel_vol,
                trend=tech.trend,
                technical_score=tech.technical_score,
                pattern=top_pattern,
                market_regime=regime,
                research_score=research_score,
                risk_score=risk_score,
                trigger=trigger,
                evidence=evidence,
                timestamp=last_bar.timestamp,
            )
        )

    paged, total = rank_and_paginate(matched, req.sort_by, req.sort_desc, req.page, req.page_size)
    return ScannerRunResponse(
        total=total,
        page=req.page,
        page_size=req.page_size,
        timeframe=spec.timeframe,
        results=paged,
    )

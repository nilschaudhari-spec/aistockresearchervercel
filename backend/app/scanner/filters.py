"""Scanner filter predicate evaluation."""

from app.models.instrument import Instrument
from app.scanner.profiles import ScannerFilterSpec
from app.schemas.pattern import PatternAnalysisResponse
from app.schemas.technical import TechnicalAnalysisResponse


def matches_instrument_filters(inst: Instrument, spec: ScannerFilterSpec) -> bool:
    if spec.exchanges and inst.exchange not in {e.upper() for e in spec.exchanges}:
        return False
    if spec.instrument_types and inst.instrument_type not in {t.upper() for t in spec.instrument_types}:
        return False
    if spec.sectors and inst.sector not in spec.sectors:
        return False
    if spec.query:
        q = spec.query.strip().lower()
        if q not in inst.symbol.lower() and q not in inst.name.lower() and q not in inst.canonical_symbol.lower():
            return False
    return True


def matches_metric_filters(
    spec: ScannerFilterSpec,
    price: float,
    volume: float,
    rel_volume: float,
    tech: TechnicalAnalysisResponse,
    patterns: PatternAnalysisResponse,
) -> bool:
    if spec.min_price is not None and price < spec.min_price:
        return False
    if spec.max_price is not None and price > spec.max_price:
        return False
    if spec.min_volume is not None and volume < spec.min_volume:
        return False
    if spec.min_relative_volume is not None and rel_volume < spec.min_relative_volume:
        return False
    if spec.rsi_min is not None and (tech.indicators.rsi_14 is None or tech.indicators.rsi_14 < spec.rsi_min):
        return False
    if spec.rsi_max is not None and (tech.indicators.rsi_14 is None or tech.indicators.rsi_14 > spec.rsi_max):
        return False
    if spec.trend and tech.trend != spec.trend:
        return False
    if spec.supertrend_direction is not None and tech.indicators.supertrend_direction != spec.supertrend_direction:
        return False
    if spec.min_adx is not None and (tech.indicators.adx_14 is None or tech.indicators.adx_14 < spec.min_adx):
        return False
    if spec.min_technical_score is not None and tech.technical_score < spec.min_technical_score:
        return False
    if spec.require_pattern and not (patterns.candlestick_patterns or patterns.chart_patterns):
        return False
    if spec.require_breakout and not patterns.breakouts:
        return False
    return True

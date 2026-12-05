"""Pattern recognition service orchestrating candlestick, chart, and breakout detectors."""

from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.market_data.base import CandleBar
from app.patterns.breakout.opening_range import detect_opening_range_breakout
from app.patterns.breakout.previous_high_low import detect_previous_high_low
from app.patterns.breakout.range_breakout import detect_range_breakout
from app.patterns.breakout.resistance_breakout import detect_resistance_breakout
from app.patterns.breakout.retest import detect_breakout_retest
from app.patterns.breakout.support_breakdown import detect_support_breakdown
from app.patterns.breakout.volume_confirmation import check_volume_confirmation
from app.patterns.candlestick.base import PatternMatch
from app.patterns.candlestick.bearish_engulfing import detect_bearish_engulfing
from app.patterns.candlestick.bearish_harami import detect_bearish_harami
from app.patterns.candlestick.bullish_engulfing import detect_bullish_engulfing
from app.patterns.candlestick.bullish_harami import detect_bullish_harami
from app.patterns.candlestick.dark_cloud_cover import detect_dark_cloud_cover
from app.patterns.candlestick.doji import detect_doji
from app.patterns.candlestick.evening_star import detect_evening_star
from app.patterns.candlestick.hammer import detect_hammer
from app.patterns.candlestick.hanging_man import detect_hanging_man
from app.patterns.candlestick.inside_bar import detect_inside_bar
from app.patterns.candlestick.inverse_hammer import detect_inverse_hammer
from app.patterns.candlestick.marubozu import detect_marubozu
from app.patterns.candlestick.morning_star import detect_morning_star
from app.patterns.candlestick.outside_bar import detect_outside_bar
from app.patterns.candlestick.piercing import detect_piercing
from app.patterns.candlestick.shooting_star import detect_shooting_star
from app.patterns.candlestick.spinning_top import detect_spinning_top
from app.patterns.candlestick.three_black_crows import detect_three_black_crows
from app.patterns.candlestick.three_white_soldiers import detect_three_white_soldiers
from app.patterns.candlestick.tweezer_bottom import detect_tweezer_bottom
from app.patterns.candlestick.tweezer_top import detect_tweezer_top
from app.patterns.chart_patterns.cup_handle import detect_cup_handle
from app.patterns.chart_patterns.double_bottom import detect_double_bottom
from app.patterns.chart_patterns.double_top import detect_double_top
from app.patterns.chart_patterns.flags import detect_flag
from app.patterns.chart_patterns.head_shoulders import detect_head_shoulders
from app.patterns.chart_patterns.inverse_head_shoulders import detect_inverse_head_shoulders
from app.patterns.chart_patterns.rectangle import detect_rectangle
from app.patterns.chart_patterns.triangles import detect_triangle
from app.patterns.chart_patterns.wedges import detect_wedge
from app.schemas.pattern import PatternAnalysisResponse
from app.services.market_data_service import fetch_symbol_candles
from app.utils.math_utils import clamp

_CANDLE_DETECTORS = [
    detect_hammer,
    detect_inverse_hammer,
    detect_hanging_man,
    detect_shooting_star,
    detect_bullish_engulfing,
    detect_bearish_engulfing,
    detect_bullish_harami,
    detect_bearish_harami,
    detect_morning_star,
    detect_evening_star,
    detect_piercing,
    detect_dark_cloud_cover,
    detect_doji,
    detect_spinning_top,
    detect_marubozu,
    detect_three_white_soldiers,
    detect_three_black_crows,
    detect_tweezer_top,
    detect_tweezer_bottom,
    detect_inside_bar,
    detect_outside_bar,
]


def detect_patterns_from_bars(
    canonical_symbol: str,
    timeframe: str,
    bars: Sequence[CandleBar],
    scan_recent_bars: int = 5,
) -> PatternAnalysisResponse:
    if not bars:
        raise NotFoundError(f"No candle data available for {canonical_symbol}")

    candlestick_matches: list[PatternMatch] = []
    start_idx = max(0, len(bars) - scan_recent_bars)
    for idx in range(start_idx, len(bars)):
        for detector in _CANDLE_DETECTORS:
            match = detector(bars, idx)
            if match is not None:
                candlestick_matches.append(match)

    chart_matches: list[PatternMatch] = []
    for chart_detector in (
        detect_double_top,
        detect_double_bottom,
        detect_head_shoulders,
        detect_inverse_head_shoulders,
        detect_triangle,
        detect_flag,
        detect_wedge,
        detect_rectangle,
        detect_cup_handle,
    ):
        match = chart_detector(bars)
        if match is not None:
            chart_matches.append(match)

    breakout_matches: list[PatternMatch] = []
    for bo_detector in (
        detect_resistance_breakout,
        detect_support_breakdown,
        detect_range_breakout,
        detect_opening_range_breakout,
        detect_previous_high_low,
        detect_breakout_retest,
    ):
        match = bo_detector(bars)
        if match is not None:
            breakout_matches.append(match)

    all_matches = candlestick_matches + chart_matches + breakout_matches
    bull_weight = sum(m.confidence * m.reliability_weight for m in all_matches if m.direction == "bullish")
    bear_weight = sum(m.confidence * m.reliability_weight for m in all_matches if m.direction == "bearish")

    if bull_weight > bear_weight * 1.15:
        bias = "bullish"
    elif bear_weight > bull_weight * 1.15:
        bias = "bearish"
    else:
        bias = "neutral"

    score = clamp(50.0 + (bull_weight - bear_weight) * 0.15, 0.0, 100.0)
    return PatternAnalysisResponse(
        canonical_symbol=canonical_symbol,
        timeframe=timeframe,
        candlestick_patterns=candlestick_matches,
        chart_patterns=chart_matches,
        breakouts=breakout_matches,
        volume_confirmation=check_volume_confirmation(bars),
        dominant_bias=bias,
        pattern_score=round(score, 2),
    )


async def analyze_symbol_patterns(
    db: AsyncSession, canonical_symbol: str, timeframe: str = "1D", limit: int = 200
) -> PatternAnalysisResponse:
    bars, _, _ = await fetch_symbol_candles(db, canonical_symbol, timeframe, limit)
    return detect_patterns_from_bars(canonical_symbol, timeframe, bars)

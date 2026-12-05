"""Technical analysis service computing deterministic indicators, levels, and trend scoring."""

from typing import Sequence

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import NotFoundError
from app.indicators.atr import calculate_atr
from app.indicators.base import candles_to_df, clean_series, last_valid
from app.indicators.bollinger import calculate_bollinger
from app.indicators.cci import calculate_cci
from app.indicators.dmi import calculate_dmi
from app.indicators.donchian import calculate_donchian
from app.indicators.ema import calculate_ema
from app.indicators.fibonacci import calculate_fibonacci_levels
from app.indicators.ichimoku import calculate_ichimoku
from app.indicators.keltner import calculate_keltner
from app.indicators.macd import calculate_macd
from app.indicators.mfi import calculate_mfi
from app.indicators.obv import calculate_obv
from app.indicators.parabolic_sar import calculate_parabolic_sar
from app.indicators.pivots import calculate_pivots
from app.indicators.roc import calculate_roc
from app.indicators.rsi import calculate_rsi
from app.indicators.sma import calculate_sma
from app.indicators.stochastic import calculate_stochastic
from app.indicators.stochastic_rsi import calculate_stochastic_rsi
from app.indicators.supertrend import calculate_supertrend
from app.indicators.vwap import calculate_vwap
from app.indicators.williams_r import calculate_williams_r
from app.market_data.base import CandleBar
from app.schemas.technical import IndicatorSnapshot, TechnicalAnalysisResponse
from app.services.market_data_service import fetch_symbol_candles
from app.utils.math_utils import clamp


def analyze_technical_bars(
    canonical_symbol: str,
    timeframe: str,
    bars: Sequence[CandleBar],
    include_series: bool = True,
) -> TechnicalAnalysisResponse:
    """Compute all 23+ deterministic technical indicators and support/resistance levels."""
    if not bars:
        raise NotFoundError(f"No candle data available for {canonical_symbol}")

    df = candles_to_df(bars)
    close = df["close"]
    high = df["high"]
    low = df["low"]
    volume = df["volume"]

    sma_20 = calculate_sma(close, 20)
    sma_50 = calculate_sma(close, 50)
    sma_200 = calculate_sma(close, 200)
    ema_12 = calculate_ema(close, 12)
    ema_20 = calculate_ema(close, 20)
    ema_50 = calculate_ema(close, 50)
    rsi_14 = calculate_rsi(close, 14)
    macd = calculate_macd(close)
    supertrend = calculate_supertrend(high, low, close)
    bb = calculate_bollinger(close)
    atr_14 = calculate_atr(high, low, close, 14)
    dmi = calculate_dmi(high, low, close, 14)
    vwap = calculate_vwap(high, low, close, volume)
    stoch = calculate_stochastic(high, low, close)
    stoch_rsi = calculate_stochastic_rsi(close)
    cci = calculate_cci(high, low, close)
    obv = calculate_obv(close, volume)
    mfi = calculate_mfi(high, low, close, volume)
    roc = calculate_roc(close)
    williams = calculate_williams_r(high, low, close)
    psar = calculate_parabolic_sar(high, low)
    keltner = calculate_keltner(high, low, close)
    donchian = calculate_donchian(high, low)
    ichimoku = calculate_ichimoku(high, low, close)

    last_close = round(float(close.iloc[-1]), 4)
    prev_bar = bars[-2] if len(bars) >= 2 else bars[-1]
    pivots = calculate_pivots(prev_bar.high, prev_bar.low, prev_bar.close)

    lookback = df.tail(min(60, len(df)))
    swing_high = float(lookback["high"].max())
    swing_low = float(lookback["low"].min())
    fib = calculate_fibonacci_levels(swing_high, swing_low)

    snap = IndicatorSnapshot(
        sma_20=last_valid(sma_20),
        sma_50=last_valid(sma_50),
        sma_200=last_valid(sma_200),
        ema_12=last_valid(ema_12),
        ema_20=last_valid(ema_20),
        ema_50=last_valid(ema_50),
        rsi_14=last_valid(rsi_14),
        macd=last_valid(macd["macd"]),
        macd_signal=last_valid(macd["signal"]),
        macd_histogram=last_valid(macd["histogram"]),
        supertrend=last_valid(supertrend["supertrend"]),
        supertrend_direction=int(supertrend["direction"].iloc[-1]) if len(bars) > 1 else 0,
        bb_upper=last_valid(bb["upper"]),
        bb_middle=last_valid(bb["middle"]),
        bb_lower=last_valid(bb["lower"]),
        atr_14=last_valid(atr_14),
        adx_14=last_valid(dmi["adx"]),
        plus_di=last_valid(dmi["plus_di"]),
        minus_di=last_valid(dmi["minus_di"]),
        vwap=last_valid(vwap),
        stoch_k=last_valid(stoch["k"]),
        stoch_d=last_valid(stoch["d"]),
        stoch_rsi_k=last_valid(stoch_rsi["k"]),
        cci_20=last_valid(cci),
        obv=last_valid(obv),
        mfi_14=last_valid(mfi),
        roc_12=last_valid(roc),
        williams_r_14=last_valid(williams),
        parabolic_sar=last_valid(psar),
        keltner_upper=last_valid(keltner["upper"]),
        keltner_lower=last_valid(keltner["lower"]),
        donchian_upper=last_valid(donchian["upper"]),
        donchian_lower=last_valid(donchian["lower"]),
        ichimoku_tenkan=last_valid(ichimoku["tenkan"]),
        ichimoku_kijun=last_valid(ichimoku["kijun"]),
    )

    score = 50.0
    evidence: list[str] = []
    if snap.ema_20 and last_close > snap.ema_20:
        score += 10
        evidence.append(f"Price {last_close} is above EMA(20) {snap.ema_20}")
    elif snap.ema_20:
        score -= 10
        evidence.append(f"Price {last_close} is below EMA(20) {snap.ema_20}")

    if snap.ema_50 and last_close > snap.ema_50:
        score += 8
        evidence.append(f"Price above EMA(50) {snap.ema_50}")
    elif snap.ema_50:
        score -= 8

    if snap.supertrend_direction == 1:
        score += 10
        evidence.append("Supertrend is bullish")
    elif snap.supertrend_direction == -1:
        score -= 10
        evidence.append("Supertrend is bearish")

    if snap.macd_histogram is not None:
        if snap.macd_histogram > 0:
            score += 7
            evidence.append("MACD histogram positive")
        else:
            score -= 7

    if snap.rsi_14 is not None:
        if 50 <= snap.rsi_14 <= 70:
            score += 7
            evidence.append(f"RSI(14) healthy bullish momentum ({snap.rsi_14})")
        elif snap.rsi_14 > 75:
            score -= 3
            evidence.append(f"RSI(14) overbought ({snap.rsi_14})")
        elif snap.rsi_14 < 30:
            score -= 5
            evidence.append(f"RSI(14) oversold ({snap.rsi_14})")

    if snap.adx_14 is not None and snap.adx_14 >= 25:
        evidence.append(f"ADX(14) indicates trending market ({snap.adx_14})")

    score = round(clamp(score, 0.0, 100.0), 2)
    trend = "bullish" if score >= 60 else ("bearish" if score <= 40 else "neutral")
    momentum = (
        "strong"
        if (snap.rsi_14 and snap.rsi_14 >= 60)
        else ("weak" if (snap.rsi_14 and snap.rsi_14 <= 40) else "moderate")
    )

    supports = sorted({round(pivots["s1"], 2), round(pivots["s2"], 2), round(swing_low, 2)})
    resistances = sorted({round(pivots["r1"], 2), round(pivots["r2"], 2), round(swing_high, 2)})

    series = {}
    if include_series:
        series = {
            "sma_20": clean_series(sma_20),
            "ema_20": clean_series(ema_20),
            "rsi_14": clean_series(rsi_14),
            "macd": clean_series(macd["macd"]),
            "macd_signal": clean_series(macd["signal"]),
            "bb_upper": clean_series(bb["upper"]),
            "bb_lower": clean_series(bb["lower"]),
            "vwap": clean_series(vwap),
            "supertrend": clean_series(supertrend["supertrend"]),
        }

    return TechnicalAnalysisResponse(
        canonical_symbol=canonical_symbol,
        timeframe=timeframe,
        last_close=last_close,
        trend=trend,
        momentum=momentum,
        technical_score=score,
        support_levels=supports,
        resistance_levels=resistances,
        pivots=pivots,
        fibonacci=fib,
        indicators=snap,
        series=series,
        evidence=evidence,
        metadata={"bars_analyzed": len(bars)},
    )


async def compute_technical_analysis(
    db: AsyncSession,
    canonical_symbol: str,
    timeframe: str = "1D",
    limit: int = 250,
) -> TechnicalAnalysisResponse:
    bars, freshness, _ = await fetch_symbol_candles(db, canonical_symbol, timeframe, limit)
    result = analyze_technical_bars(canonical_symbol, timeframe, bars)
    result.metadata["freshness"] = freshness.model_dump(mode="json")
    return result

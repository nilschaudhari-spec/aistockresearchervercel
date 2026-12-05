"""Configurable market scanner profiles across Indian market horizons and segments."""

from pydantic import BaseModel, Field


class ScannerFilterSpec(BaseModel):
    exchanges: list[str] = Field(default_factory=list)
    instrument_types: list[str] = Field(default_factory=list)
    sectors: list[str] = Field(default_factory=list)
    timeframe: str = "1D"
    min_price: float | None = None
    max_price: float | None = None
    min_volume: float | None = None
    min_relative_volume: float | None = None
    rsi_min: float | None = None
    rsi_max: float | None = None
    trend: str | None = None  # bullish, bearish, neutral
    supertrend_direction: int | None = None  # 1 or -1
    min_adx: float | None = None
    require_pattern: bool = False
    require_breakout: bool = False
    min_technical_score: float | None = None
    query: str = ""


class ScanProfile(BaseModel):
    id: str
    name: str
    category: str  # intraday, swing, positional, long_term, futures, options, commodity
    description: str
    filters: ScannerFilterSpec


DEFAULT_SCAN_PROFILES: dict[str, ScanProfile] = {
    "intraday_momentum": ScanProfile(
        id="intraday_momentum",
        name="Intraday Momentum Breakouts",
        category="intraday",
        description="Liquid NSE equities breaking resistance with elevated relative volume",
        filters=ScannerFilterSpec(
            exchanges=["NSE"],
            instrument_types=["EQ"],
            timeframe="15m",
            min_relative_volume=1.2,
            min_technical_score=55.0,
        ),
    ),
    "swing_bullish": ScanProfile(
        id="swing_bullish",
        name="Swing Trend & Supertrend Bullish",
        category="swing",
        description="Stocks in bullish trend above EMA20 with healthy RSI (50-75)",
        filters=ScannerFilterSpec(
            exchanges=["NSE", "BSE"],
            instrument_types=["EQ"],
            timeframe="1D",
            rsi_min=48.0,
            rsi_max=78.0,
            supertrend_direction=1,
        ),
    ),
    "positional_breakout": ScanProfile(
        id="positional_breakout",
        name="Positional Pattern & Breakout",
        category="positional",
        description="Multi-week chart/breakout setups across cash equities",
        filters=ScannerFilterSpec(
            exchanges=["NSE"],
            instrument_types=["EQ"],
            timeframe="1D",
            require_breakout=True,
        ),
    ),
    "long_term_leaders": ScanProfile(
        id="long_term_leaders",
        name="Long-Term Trend Leaders",
        category="long_term",
        description="Weekly structural uptrend leaders",
        filters=ScannerFilterSpec(
            exchanges=["NSE", "BSE"],
            instrument_types=["EQ"],
            timeframe="1W",
            min_technical_score=55.0,
        ),
    ),
    "futures_active": ScanProfile(
        id="futures_active",
        name="Active Index & Stock Futures",
        category="futures",
        description="NSE futures momentum scan",
        filters=ScannerFilterSpec(
            exchanges=["NSE"],
            instrument_types=["FUT"],
            timeframe="1D",
        ),
    ),
    "options_active": ScanProfile(
        id="options_active",
        name="Active Options Universe",
        category="options",
        description="NSE & MCX option contracts scan",
        filters=ScannerFilterSpec(
            exchanges=["NSE", "MCX"],
            instrument_types=["OPT", "COMMODITY_OPT"],
            timeframe="1D",
        ),
    ),
    "mcx_commodity_trend": ScanProfile(
        id="mcx_commodity_trend",
        name="MCX Commodity Trend Scanner",
        category="commodity",
        description="Gold, Silver, Crude Oil, and Natural Gas trend & breakout scan",
        filters=ScannerFilterSpec(
            exchanges=["MCX"],
            instrument_types=["COMMODITY_FUT", "COMMODITY_OPT"],
            timeframe="1D",
        ),
    ),
}

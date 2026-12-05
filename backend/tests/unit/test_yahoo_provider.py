"""Offline unit tests for Yahoo Finance ticker resolution & OHLCV bar extraction."""

from app.market_data.providers.yahoo_finance import _extract_bars, resolve_yahoo_ticker


def test_resolve_yahoo_ticker_indian_exchanges() -> None:
    assert resolve_yahoo_ticker("NSE:RELIANCE") == ("RELIANCE.NS", None, "yahoo_finance")
    assert resolve_yahoo_ticker("NSE:NIFTY50") == ("^NSEI", None, "yahoo_finance")
    assert resolve_yahoo_ticker("BSE:SENSEX") == ("^BSESN", None, "yahoo_finance")
    assert resolve_yahoo_ticker("BSE:500002", bse_scrip_id="ABB") == ("ABB.BO", None, "yahoo_finance")
    ticker, mult, provider = resolve_yahoo_ticker("MCX:GOLD")
    assert ticker == "GC=F"
    assert mult is not None and mult > 0
    assert provider == "yahoo_finance_mcx_parity"


def test_extract_bars_handles_valid_and_null_entries() -> None:
    payload = {
        "timestamp": [1732608000, 1732694400],
        "indicators": {
            "quote": [
                {
                    "open": [1370.0, None],
                    "high": [1390.0, None],
                    "low": [1365.0, None],
                    "close": [1382.6, None],
                    "volume": [4500000, None],
                }
            ]
        },
    }
    bars = _extract_bars(payload, "yahoo_finance")
    assert len(bars) == 1
    assert bars[0].close == 1382.6
    assert bars[0].provider == "yahoo_finance"

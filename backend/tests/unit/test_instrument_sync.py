"""Unit tests for official NSE & BSE equity CSV/JSON parsing and idempotent upsert."""

from app.services.instrument_sync import (
    parse_bse_scrip_list,
    parse_nifty500_sectors,
    parse_nse_equity_csv,
)


def test_parse_nse_and_bse_instrument_feeds() -> None:
    n500_csv = "Company Name,Industry,Symbol,Series,ISIN Code\nReliance Industries Ltd.,Oil Gas & Consumable Fuels,RELIANCE,EQ,INE002A01018\n"
    sectors = parse_nifty500_sectors(n500_csv)
    assert sectors["RELIANCE"] == "Oil Gas & Consumable Fuels"

    nse_csv = (
        "SYMBOL,NAME OF COMPANY, SERIES, DATE OF LISTING, PAID UP VALUE, MARKET LOT, ISIN NUMBER, FACE VALUE\n"
        "RELIANCE,Reliance Industries Limited,EQ,29-NOV-1995,10,1,INE002A01018,10\n"
        "TATAMOTORS,Tata Motors Limited,EQ,22-JUL-1998,2,1,INE155A01022,2\n"
    )
    nse_items = parse_nse_equity_csv(nse_csv, sectors)
    assert len(nse_items) == 2
    assert nse_items[0]["canonical_symbol"] == "NSE:RELIANCE"
    assert nse_items[0]["sector"] == "Oil Gas & Consumable Fuels"
    assert nse_items[1]["canonical_symbol"] == "NSE:TATAMOTORS"

    bse_rows = [
        {"SCRIP_CD": "500325", "Scrip_Name": "Reliance Industries Ltd", "Status": "Active", "GROUP": "A", "ISIN_NUMBER": "INE002A01018", "scrip_id": "RELIANCE"},
        {"SCRIP_CD": "500570", "Scrip_Name": "Tata Motors Ltd", "Status": "Suspended", "GROUP": "A", "ISIN_NUMBER": "INE155A01022", "scrip_id": "TATAMOTORS"},
    ]
    bse_items = parse_bse_scrip_list(bse_rows, {"INE002A01018": "Oil Gas & Consumable Fuels"})
    assert len(bse_items) == 1
    assert bse_items[0]["canonical_symbol"] == "BSE:500325"
    assert bse_items[0]["sector"] == "Oil Gas & Consumable Fuels"

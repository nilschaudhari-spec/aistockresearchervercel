"""Official NSE & BSE Equity Instrument Master synchronization."""

import csv
import io
from typing import Any

import httpx
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.market_data.normalization import normalize_canonical_symbol
from app.models.instrument import Instrument

NSE_EQUITY_CSV_URL = "https://nsearchives.nseindia.com/content/equities/EQUITY_L.csv"
NSE_NIFTY500_CSV_URL = "https://nsearchives.nseindia.com/content/indices/ind_nifty500list.csv"
BSE_ACTIVE_EQUITY_URL = (
    "https://api.bseindia.com/BseIndiaAPI/api/ListofScripData/w"
    "?Group=&Scripcode=&industry=&segment=Equity&status=Active"
)


def parse_nse_equity_csv(csv_text: str, sector_by_symbol: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """Parse NSE official EQUITY_L.csv rows into normalized instrument dicts."""
    sector_map = sector_by_symbol or {}
    reader = csv.DictReader(io.StringIO(csv_text))
    items: list[dict[str, Any]] = []
    for row in reader:
        # Normalize header whitespace (NSE CSV has spaces like ' NAME OF COMPANY')
        clean = {k.strip(): (v.strip() if isinstance(v, str) else "") for k, v in row.items() if k}
        symbol = clean.get("SYMBOL", "").upper()
        name = clean.get("NAME OF COMPANY", "")
        isin = clean.get("ISIN NUMBER") or None
        lot_raw = clean.get("MARKET LOT", "1")
        if not symbol or not name:
            continue
        try:
            lot_size = max(1, int(float(lot_raw)))
        except ValueError:
            lot_size = 1
        items.append(
            {
                "canonical_symbol": normalize_canonical_symbol(symbol, "NSE"),
                "exchange": "NSE",
                "symbol": symbol,
                "name": name,
                "isin": isin,
                "instrument_type": "EQ",
                "segment": "CASH",
                "sector": sector_map.get(symbol, "Equity"),
                "lot_size": lot_size,
                "tick_size": 0.05,
                "metadata_json": {"series": clean.get("SERIES", "EQ"), "source": "NSE_EQUITY_L"},
            }
        )
    return items


def parse_nifty500_sectors(csv_text: str) -> dict[str, str]:
    """Extract Symbol -> Industry mapping from NSE Nifty 500 CSV."""
    reader = csv.DictReader(io.StringIO(csv_text))
    mapping: dict[str, str] = {}
    for row in reader:
        clean = {k.strip(): (v.strip() if isinstance(v, str) else "") for k, v in row.items() if k}
        sym = clean.get("Symbol", "").upper()
        ind = clean.get("Industry", "")
        if sym and ind:
            mapping[sym] = ind
    return mapping


def parse_bse_scrip_list(rows: list[dict[str, Any]], sector_by_isin: dict[str, str] | None = None) -> list[dict[str, Any]]:
    """Parse BSE ListofScripData JSON rows into normalized instrument dicts."""
    sec_isin = sector_by_isin or {}
    items: list[dict[str, Any]] = []
    seen: set[str] = set()
    for row in rows:
        scrip_cd = str(row.get("SCRIP_CD") or "").strip()
        scrip_id = str(row.get("scrip_id") or "").strip().upper()
        name = str(row.get("Scrip_Name") or "").strip()
        isin = str(row.get("ISIN_NUMBER") or "").strip() or None
        status = str(row.get("Status") or "Active").strip()
        if not scrip_cd or not name or status.lower() != "active":
            continue
        canon = normalize_canonical_symbol(scrip_cd, "BSE")
        if canon in seen:
            continue
        seen.add(canon)
        industry = str(row.get("INDUSTRY") or "").strip()
        sector = industry or (sec_isin.get(isin, "Equity") if isin else "Equity")
        items.append(
            {
                "canonical_symbol": canon,
                "exchange": "BSE",
                "symbol": scrip_cd,
                "name": f"{name} ({scrip_id})" if scrip_id else name,
                "isin": isin,
                "instrument_type": "EQ",
                "segment": "CASH",
                "sector": sector,
                "lot_size": 1,
                "tick_size": 0.05,
                "metadata_json": {
                    "bse_scrip_id": scrip_id,
                    "group": str(row.get("GROUP") or "").strip(),
                    "source": "BSE_LISTOFSCRIPDATA",
                },
            }
        )
    return items


async def upsert_instrument_batch(db: AsyncSession, items: list[dict[str, Any]]) -> tuple[int, int]:
    """Idempotently insert new instruments and enrich sectors where missing."""
    existing_rows = (await db.execute(select(Instrument))).scalars().all()
    existing_map = {r.canonical_symbol: r for r in existing_rows}

    inserted = 0
    updated = 0
    for item in items:
        canon = item["canonical_symbol"]
        cur = existing_map.get(canon)
        if cur is None:
            inst = Instrument(**item)
            db.add(inst)
            existing_map[canon] = inst
            inserted += 1
        else:
            if cur.sector in ("Diversified", "Equity") and item.get("sector") not in ("Diversified", "Equity", ""):
                cur.sector = item["sector"]
                updated += 1
    await db.commit()
    return inserted, updated


async def sync_all_nse_bse_instruments(db: AsyncSession) -> dict[str, Any]:
    """Download official NSE & BSE active equity lists and upsert into the instrument master."""
    nse_headers = {"User-Agent": "Mozilla/5.0"}
    bse_headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": "https://www.bseindia.com/",
        "Origin": "https://www.bseindia.com",
    }

    errors: list[str] = []
    sector_by_symbol: dict[str, str] = {}
    nse_items: list[dict[str, Any]] = []
    bse_items: list[dict[str, Any]] = []

    async with httpx.AsyncClient(timeout=25.0, follow_redirects=True) as client:
        try:
            r_n500 = await client.get(NSE_NIFTY500_CSV_URL, headers=nse_headers)
            if r_n500.status_code == 200:
                sector_by_symbol = parse_nifty500_sectors(r_n500.text)
        except Exception as exc:
            errors.append(f"Nifty500 sector fetch skipped: {exc}")

        try:
            r_nse = await client.get(NSE_EQUITY_CSV_URL, headers=nse_headers)
            r_nse.raise_for_status()
            nse_items = parse_nse_equity_csv(r_nse.text, sector_by_symbol)
        except Exception as exc:
            errors.append(f"NSE sync error: {exc}")

        sector_by_isin = {
            item["isin"]: item["sector"]
            for item in nse_items
            if item.get("isin") and item.get("sector") not in ("Equity", "Diversified", "")
        }

        try:
            r_bse = await client.get(BSE_ACTIVE_EQUITY_URL, headers=bse_headers)
            r_bse.raise_for_status()
            bse_json = r_bse.json()
            if isinstance(bse_json, list):
                bse_items = parse_bse_scrip_list(bse_json, sector_by_isin)
        except Exception as exc:
            errors.append(f"BSE sync error: {exc}")

    all_items = nse_items + bse_items
    inserted, updated = await upsert_instrument_batch(db, all_items)
    return {
        "nse_fetched": len(nse_items),
        "bse_fetched": len(bse_items),
        "inserted": inserted,
        "updated": updated,
        "errors": errors,
    }

"""Entity, Indian market instrument, and sector extraction from financial news."""

SYMBOL_ALIAS_MAP: dict[str, tuple[str, str]] = {
    "reliance": ("NSE:RELIANCE", "Energy"),
    "tcs": ("NSE:TCS", "IT"),
    "tata consultancy": ("NSE:TCS", "IT"),
    "hdfc bank": ("NSE:HDFCBANK", "Banking"),
    "hdfcbank": ("NSE:HDFCBANK", "Banking"),
    "infosys": ("NSE:INFY", "IT"),
    "infy": ("NSE:INFY", "IT"),
    "icici bank": ("NSE:ICICIBANK", "Banking"),
    "sbi": ("NSE:SBIN", "Banking"),
    "state bank": ("NSE:SBIN", "Banking"),
    "airtel": ("NSE:BHARTIARTL", "Telecom"),
    "larsen": ("NSE:LT", "Infrastructure"),
    "nifty": ("NSE:NIFTY50", "Broad Market"),
    "sensex": ("BSE:SENSEX", "Broad Market"),
    "gold": ("MCX:GOLD", "Precious Metals"),
    "silver": ("MCX:SILVER", "Precious Metals"),
    "crude": ("MCX:CRUDEOIL", "Energy"),
    "natural gas": ("MCX:NATURALGAS", "Energy"),
}

MACRO_SECTOR_KEYWORDS: dict[str, str] = {
    "rbi": "Banking",
    "repo rate": "Banking",
    "sebi": "Broad Market",
    "inflation": "Macro",
    "cpi": "Macro",
    "gdp": "Macro",
    "rupee": "Currency",
    "opec": "Energy",
}


def extract_entities(text: str, explicit_symbols: list[str] | None = None) -> tuple[list[str], list[str]]:
    lower = text.lower()
    symbols: set[str] = set(explicit_symbols or [])
    sectors: set[str] = set()
    for alias, (canon, sector) in SYMBOL_ALIAS_MAP.items():
        if alias in lower:
            symbols.add(canon)
            sectors.add(sector)
    for kw, sector in MACRO_SECTOR_KEYWORDS.items():
        if kw in lower:
            sectors.add(sector)
    return sorted(symbols), sorted(sectors)

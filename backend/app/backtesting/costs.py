"""Indian market brokerage, STT, exchange fees, SEBI charges, stamp duty, and GST."""


def calculate_indian_transaction_costs(
    turnover: float,
    side: str,
    segment: str = "CASH_DELIVERY",
    brokerage_flat: float = 20.0,
) -> dict[str, float]:
    """Compute realistic Indian equity/F&O statutory charges."""
    seg = segment.upper()
    s = side.upper()
    if seg == "CASH_DELIVERY":
        brokerage = 0.0
        stt = turnover * 0.001  # 0.1% on buy & sell
        exchange_txn = turnover * 0.0000325
        stamp = turnover * 0.00015 if s == "BUY" else 0.0
    elif seg == "CASH_INTRADAY":
        brokerage = min(brokerage_flat, turnover * 0.0003)
        stt = turnover * 0.00025 if s == "SELL" else 0.0
        exchange_txn = turnover * 0.0000325
        stamp = turnover * 0.00003 if s == "BUY" else 0.0
    else:  # FUT / OPT
        brokerage = brokerage_flat
        stt = turnover * 0.0002 if s == "SELL" else 0.0
        exchange_txn = turnover * 0.00002
        stamp = turnover * 0.00002 if s == "BUY" else 0.0

    sebi_fee = turnover * 0.000001
    gst = 0.18 * (brokerage + exchange_txn + sebi_fee)
    total = brokerage + stt + exchange_txn + sebi_fee + stamp + gst
    return {
        "brokerage": round(brokerage, 2),
        "stt": round(stt, 2),
        "exchange_txn": round(exchange_txn, 2),
        "sebi_fee": round(sebi_fee, 2),
        "stamp_duty": round(stamp, 2),
        "gst": round(gst, 2),
        "total_charges": round(total, 2),
    }

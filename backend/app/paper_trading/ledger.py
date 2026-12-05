"""Paper trading virtual cash ledger accounting."""


def update_cash_balance(
    cash_balance: float, side: str, turnover: float, charges: float
) -> float:
    if side.upper() == "BUY":
        needed = turnover + charges
        if needed > cash_balance:
            raise ValueError(f"Insufficient virtual cash: required {needed:.2f}, available {cash_balance:.2f}")
        return round(cash_balance - needed, 2)
    return round(cash_balance + turnover - charges, 2)

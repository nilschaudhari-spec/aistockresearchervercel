"""Backtest open position state and trailing stop management."""

from dataclasses import dataclass
from datetime import datetime


@dataclass
class OpenBacktestPosition:
    entry_time: datetime
    entry_price: float
    quantity: int
    stop_loss: float
    target_price: float
    trailing_stop_pct: float | None = None
    highest_seen: float = 0.0
    entry_charges: float = 0.0

    def update_trailing_stop(self, high: float) -> None:
        if high > self.highest_seen:
            self.highest_seen = high
            if self.trailing_stop_pct and self.trailing_stop_pct > 0:
                candidate = self.highest_seen * (1.0 - self.trailing_stop_pct / 100.0)
                if candidate > self.stop_loss:
                    self.stop_loss = round(candidate, 4)

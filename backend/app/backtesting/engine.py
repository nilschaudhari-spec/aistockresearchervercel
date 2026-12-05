"""Deterministic, look-ahead-free strategy backtesting engine with corporate actions, rollover & benchmark support."""

from typing import Sequence

from app.backtesting.execution_simulator import simulate_fill
from app.backtesting.metrics import compute_backtest_metrics
from app.backtesting.position_manager import OpenBacktestPosition
from app.backtesting.validation import validate_backtest_inputs
from app.indicators.base import candles_to_df
from app.indicators.ema import calculate_ema
from app.indicators.rsi import calculate_rsi
from app.market_data.base import CandleBar
from app.risk.position_sizing import fixed_risk_position_size
from app.utils.market_calendar import is_trading_day


def run_backtest(
    bars: Sequence[CandleBar],
    strategy_config: dict | None = None,
    initial_capital: float = 1_000_000.0,
    benchmark_bars: Sequence[CandleBar] | None = None,
) -> dict:
    """Execute historical strategy simulation without look-ahead bias.

    Supports corporate action split/bonus adjustments, futures rollover slippage,
    Indian statutory costs, and benchmark alpha comparison.
    """
    cfg = strategy_config or {}
    warnings = validate_backtest_inputs(bars, initial_capital)
    fast_len = int(cfg.get("fast_ema", 9))
    slow_len = int(cfg.get("slow_ema", 21))
    rsi_entry_min = float(cfg.get("rsi_entry_min", 45.0))
    rsi_exit_max = float(cfg.get("rsi_exit_max", 80.0))
    stop_loss_pct = float(cfg.get("stop_loss_pct", 4.0))
    target_pct = float(cfg.get("target_pct", 8.0))
    trailing_stop_pct = cfg.get("trailing_stop_pct")
    risk_per_trade_pct = float(cfg.get("risk_per_trade_pct", 2.0))
    slippage_bps = float(cfg.get("slippage_bps", 5.0))
    segment = str(cfg.get("segment", "CASH_DELIVERY"))
    skip_holidays = bool(cfg.get("respect_indian_holidays", False))
    rollover_interval_bars = int(cfg.get("futures_rollover_bars", 0))
    rollover_cost_bps = float(cfg.get("futures_rollover_bps", 4.0))
    # Optional corporate actions map: {"YYYY-MM-DD": {"split_ratio": 2.0, "dividend": 10.0}}
    corporate_actions: dict[str, dict] = cfg.get("corporate_actions", {})

    df = candles_to_df(bars)
    ema_fast = calculate_ema(df["close"], fast_len)
    ema_slow = calculate_ema(df["close"], slow_len)
    rsi = calculate_rsi(df["close"], 14)

    cash = initial_capital
    pos: OpenBacktestPosition | None = None
    trades: list[dict] = []
    equity_curve: list[dict] = []
    bars_in_pos = 0
    rollover_events = 0
    corporate_action_events = 0

    for i in range(len(bars)):
        bar = bars[i]
        if skip_holidays and not is_trading_day(bar.timestamp.date()):
            continue

        day_key = bar.timestamp.date().isoformat()
        if pos is not None and day_key in corporate_actions:
            ca = corporate_actions[day_key]
            split_ratio = float(ca.get("split_ratio", 1.0))
            dividend = float(ca.get("dividend", 0.0))
            if split_ratio > 0 and split_ratio != 1.0:
                pos.quantity = int(round(pos.quantity * split_ratio))
                pos.entry_price = round(pos.entry_price / split_ratio, 4)
                pos.stop_loss = round(pos.stop_loss / split_ratio, 4)
                pos.target_price = round(pos.target_price / split_ratio, 4)
                corporate_action_events += 1
            if dividend > 0:
                cash += round(dividend * pos.quantity, 2)
                corporate_action_events += 1

        if pos is not None and rollover_interval_bars > 0 and i > 0 and i % rollover_interval_bars == 0:
            roll_fee = round(pos.quantity * bar.open * (rollover_cost_bps / 10_000.0), 2)
            cash = max(0.0, cash - roll_fee)
            pos.entry_charges += roll_fee
            rollover_events += 1

        # 1. Check stop/target or signal-based exit on current bar
        if pos is not None:
            bars_in_pos += 1
            pos.update_trailing_stop(bar.high)
            exit_price: float | None = None
            exit_reason = ""

            if bar.low <= pos.stop_loss:
                exit_price = min(bar.open, pos.stop_loss) if bar.open < pos.stop_loss else pos.stop_loss
                exit_reason = "stop_loss"
            elif bar.high >= pos.target_price:
                exit_price = max(bar.open, pos.target_price) if bar.open > pos.target_price else pos.target_price
                exit_reason = "target"
            elif i >= 1 and i - 1 >= slow_len:
                prev_fast = ema_fast.iloc[i - 1]
                prev_slow = ema_slow.iloc[i - 1]
                prev_rsi = rsi.iloc[i - 1]
                if prev_fast < prev_slow or (not pd_isna(prev_rsi) and prev_rsi >= rsi_exit_max):
                    exit_price = bar.open
                    exit_reason = "signal_exit"

            if exit_price is not None:
                fill = simulate_fill(
                    bar, "SELL", pos.quantity, slippage_bps=slippage_bps, segment=segment, override_price=exit_price
                )
                proceeds = fill["turnover"] - fill["charges"]
                cash += proceeds
                gross_pnl = (fill["fill_price"] - pos.entry_price) * pos.quantity
                net_pnl = gross_pnl - pos.entry_charges - fill["charges"]
                trades.append(
                    {
                        "entry_time": pos.entry_time.isoformat(),
                        "exit_time": bar.timestamp.isoformat(),
                        "entry_price": pos.entry_price,
                        "exit_price": fill["fill_price"],
                        "quantity": pos.quantity,
                        "gross_pnl": round(gross_pnl, 2),
                        "charges": round(pos.entry_charges + fill["charges"], 2),
                        "net_pnl": round(net_pnl, 2),
                        "exit_reason": exit_reason,
                    }
                )
                pos = None

        # 2. Check signal-based entry strictly from prior bar i-1 (no look-ahead bias)
        if pos is None and i >= 1 and i - 1 >= slow_len:
            prev_fast = ema_fast.iloc[i - 1]
            prev_slow = ema_slow.iloc[i - 1]
            prev_rsi = rsi.iloc[i - 1]
            if prev_fast > prev_slow and (pd_isna(prev_rsi) or prev_rsi >= rsi_entry_min):
                est_entry = bar.open
                est_sl = est_entry * (1.0 - stop_loss_pct / 100.0)
                sizing = fixed_risk_position_size(cash, risk_per_trade_pct, est_entry, est_sl)
                max_affordable = int((cash * 0.95) // max(1.0, est_entry))
                qty = min(sizing["quantity"], max_affordable)
                if qty > 0:
                    fill = simulate_fill(bar, "BUY", qty, slippage_bps=slippage_bps, segment=segment)
                    total_cost = fill["turnover"] + fill["charges"]
                    if total_cost <= cash:
                        cash -= total_cost
                        sl = fill["fill_price"] * (1.0 - stop_loss_pct / 100.0)
                        tp = fill["fill_price"] * (1.0 + target_pct / 100.0)
                        pos = OpenBacktestPosition(
                            entry_time=bar.timestamp,
                            entry_price=fill["fill_price"],
                            quantity=qty,
                            stop_loss=round(sl, 4),
                            target_price=round(tp, 4),
                            trailing_stop_pct=float(trailing_stop_pct) if trailing_stop_pct else None,
                            highest_seen=bar.high,
                            entry_charges=fill["charges"],
                        )

        mark_to_market = cash + (pos.quantity * bar.close if pos is not None else 0.0)
        equity_curve.append({"timestamp": bar.timestamp.isoformat(), "equity": round(mark_to_market, 2)})

    bench_closes = [b.close for b in benchmark_bars] if benchmark_bars else None
    metrics = compute_backtest_metrics(
        initial_capital, equity_curve, trades, bars_in_pos, len(bars), benchmark_closes=bench_closes
    )
    return {
        "initial_capital": initial_capital,
        "final_equity": equity_curve[-1]["equity"] if equity_curve else initial_capital,
        "metrics": metrics,
        "trades": trades,
        "equity_curve": equity_curve,
        "warnings": warnings,
        "rollover_events": rollover_events,
        "corporate_action_events": corporate_action_events,
    }


def pd_isna(val: object) -> bool:
    import math

    try:
        return val is None or math.isnan(float(val))  # type: ignore[arg-type]
    except Exception:
        return True

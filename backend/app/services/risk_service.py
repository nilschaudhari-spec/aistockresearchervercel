"""Risk and derivatives service wrappers."""

from app.derivatives.futures import analyze_futures
from app.derivatives.greeks import calculate_option_greeks
from app.derivatives.iv import solve_implied_volatility
from app.derivatives.options_chain import build_option_chain_summary
from app.derivatives.strategy_analysis import analyze_derivatives_strategy
from app.risk.risk_engine import evaluate_trade_risk
from app.schemas.risk import (
    FuturesAnalysisRequest,
    ImpliedVolRequest,
    OptionChainRequest,
    OptionGreeksRequest,
    StrategyPayoffRequest,
    TradeRiskRequest,
)


def evaluate_trade_risk_service(payload: TradeRiskRequest) -> dict:
    return evaluate_trade_risk(
        canonical_symbol=payload.canonical_symbol,
        entry_price=payload.entry_price,
        stop_loss=payload.stop_loss,
        target_price=payload.target_price,
        capital=payload.capital,
        atr=payload.atr,
        avg_volume=payload.avg_volume,
        lot_size=payload.lot_size,
        limits=payload.limits,
        event_risk_flag=payload.event_risk_flag,
    )


def compute_greeks_service(payload: OptionGreeksRequest) -> dict:
    return calculate_option_greeks(
        spot=payload.spot,
        strike=payload.strike,
        time_to_expiry_years=payload.days_to_expiry / 365.0,
        rate=payload.rate,
        iv=payload.iv,
        option_type=payload.option_type,
    )


def analyze_option_chain_service(payload: OptionChainRequest) -> dict:
    return build_option_chain_summary(
        spot=payload.spot,
        strikes=payload.strikes,
        days_to_expiry=payload.days_to_expiry,
    )


def analyze_futures_service(payload: FuturesAnalysisRequest) -> dict:
    return analyze_futures(
        spot=payload.spot,
        futures_price=payload.futures_price,
        price_change_pct=payload.price_change_pct,
        oi_change_pct=payload.oi_change_pct,
        days_to_expiry=payload.days_to_expiry,
    )


def solve_iv_service(payload: ImpliedVolRequest) -> dict:
    iv_pct = solve_implied_volatility(
        market_price=payload.market_price,
        spot=payload.spot,
        strike=payload.strike,
        time_to_expiry_years=payload.days_to_expiry / 365.0,
        rate=payload.rate,
        option_type=payload.option_type,
    )
    return {"implied_volatility_pct": iv_pct}


def analyze_strategy_payoff_service(payload: StrategyPayoffRequest) -> dict:
    return analyze_derivatives_strategy(payload.legs, payload.spot)

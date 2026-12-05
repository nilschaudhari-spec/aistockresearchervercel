"""Risk management and derivatives analytics API routes."""

from fastapi import APIRouter, Depends

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.risk import (
    FuturesAnalysisRequest,
    ImpliedVolRequest,
    OptionChainRequest,
    OptionGreeksRequest,
    StrategyPayoffRequest,
    TradeRiskRequest,
)
from app.services.risk_service import (
    analyze_futures_service,
    analyze_option_chain_service,
    analyze_strategy_payoff_service,
    compute_greeks_service,
    evaluate_trade_risk_service,
    solve_iv_service,
)

router = APIRouter(prefix="/risk", tags=["Risk & Derivatives"])


@router.post("/evaluate-trade")
async def evaluate_trade(
    payload: TradeRiskRequest,
    _: User = Depends(get_current_user),
) -> dict:
    return evaluate_trade_risk_service(payload)


@router.post("/derivatives/greeks")
async def compute_greeks(
    payload: OptionGreeksRequest,
    _: User = Depends(get_current_user),
) -> dict:
    return compute_greeks_service(payload)


@router.post("/derivatives/option-chain")
async def analyze_option_chain(
    payload: OptionChainRequest,
    _: User = Depends(get_current_user),
) -> dict:
    return analyze_option_chain_service(payload)


@router.post("/derivatives/futures")
async def analyze_futures_endpoint(
    payload: FuturesAnalysisRequest,
    _: User = Depends(get_current_user),
) -> dict:
    return analyze_futures_service(payload)


@router.post("/derivatives/iv")
async def solve_iv_endpoint(
    payload: ImpliedVolRequest,
    _: User = Depends(get_current_user),
) -> dict:
    return solve_iv_service(payload)


@router.post("/derivatives/payoff")
async def strategy_payoff_endpoint(
    payload: StrategyPayoffRequest,
    _: User = Depends(get_current_user),
) -> dict:
    return analyze_strategy_payoff_service(payload)

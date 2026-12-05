"""Backtest & Strategy API schemas."""

from typing import Any

from pydantic import BaseModel, Field


class StrategyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)
    description: str = ""
    category: str = "swing"
    rules: dict[str, Any] = Field(default_factory=dict)
    parameters: dict[str, Any] = Field(default_factory=dict)


class StrategyOut(BaseModel):
    id: str
    name: str
    description: str
    category: str
    rules: dict[str, Any]
    parameters: dict[str, Any]

    model_config = {"from_attributes": True}


class BacktestRequest(BaseModel):
    canonical_symbol: str
    timeframe: str = "1D"
    initial_capital: float = Field(default=1_000_000.0, gt=0)
    strategy_id: str | None = None
    benchmark_symbol: str | None = None
    strategy_config: dict[str, Any] = Field(default_factory=dict)
    run_walk_forward: bool = True
    run_monte_carlo: bool = True

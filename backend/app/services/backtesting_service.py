"""Backtesting and Strategy service layer."""

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.backtesting.engine import run_backtest
from app.backtesting.monte_carlo import run_monte_carlo
from app.backtesting.walk_forward import run_walk_forward
from app.core.exceptions import NotFoundError
from app.models.backtest import BacktestRun
from app.models.strategy import Strategy
from app.schemas.backtest import BacktestRequest, StrategyCreate
from app.services.market_data_service import fetch_symbol_candles


async def create_strategy(db: AsyncSession, user_id: str, payload: StrategyCreate) -> Strategy:
    strat = Strategy(
        user_id=user_id,
        name=payload.name,
        description=payload.description,
        category=payload.category,
        rules=payload.rules,
        parameters=payload.parameters,
    )
    db.add(strat)
    await db.commit()
    await db.refresh(strat)
    return strat


async def list_strategies(db: AsyncSession, user_id: str) -> list[Strategy]:
    return list(
        (
            await db.execute(
                select(Strategy).where(Strategy.user_id == user_id).order_by(Strategy.created_at.desc())
            )
        )
        .scalars()
        .all()
    )


async def execute_and_save_backtest(
    db: AsyncSession, user_id: str, req: BacktestRequest
) -> dict:
    bars, freshness, _ = await fetch_symbol_candles(db, req.canonical_symbol, req.timeframe, limit=1000)
    if not bars:
        raise NotFoundError(f"No historical candles available for {req.canonical_symbol}")

    cfg = dict(req.strategy_config)
    if req.strategy_id:
        strat = (
            await db.execute(select(Strategy).where(Strategy.id == req.strategy_id, Strategy.user_id == user_id))
        ).scalar_one_or_none()
        if strat:
            cfg = {**strat.parameters, **cfg}

    benchmark_bars = None
    if req.benchmark_symbol:
        try:
            benchmark_bars, _, _ = await fetch_symbol_candles(db, req.benchmark_symbol, req.timeframe, limit=1000)
        except NotFoundError:
            benchmark_bars = None

    res = run_backtest(bars, cfg, initial_capital=req.initial_capital, benchmark_bars=benchmark_bars)
    walk_forward = run_walk_forward(bars, cfg, initial_capital=req.initial_capital) if req.run_walk_forward else None
    monte_carlo = (
        run_monte_carlo([t["net_pnl"] for t in res["trades"]], initial_capital=req.initial_capital)
        if req.run_monte_carlo
        else None
    )

    run_row = BacktestRun(
        user_id=user_id,
        strategy_id=req.strategy_id,
        canonical_symbol=req.canonical_symbol.upper(),
        timeframe=req.timeframe,
        initial_capital=req.initial_capital,
        total_return_pct=res["metrics"]["total_return_pct"],
        sharpe_ratio=res["metrics"]["sharpe_ratio"],
        max_drawdown_pct=res["metrics"]["max_drawdown_pct"],
        config=cfg,
        metrics=res["metrics"],
        trades=res["trades"],
        equity_curve=res["equity_curve"],
    )
    db.add(run_row)
    await db.commit()
    await db.refresh(run_row)

    return {
        "id": run_row.id,
        "canonical_symbol": run_row.canonical_symbol,
        "timeframe": run_row.timeframe,
        "freshness": freshness.model_dump(mode="json"),
        "walk_forward": walk_forward,
        "monte_carlo": monte_carlo,
        **res,
    }


async def list_backtest_runs(db: AsyncSession, user_id: str) -> list[BacktestRun]:
    return list(
        (
            await db.execute(
                select(BacktestRun)
                .where(BacktestRun.user_id == user_id)
                .order_by(BacktestRun.created_at.desc())
            )
        )
        .scalars()
        .all()
    )

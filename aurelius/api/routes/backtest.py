"""Backtesting API routes."""

from __future__ import annotations

import contextlib
import logging
from datetime import date, timedelta

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from aurelius.backtesting.engine import BacktestEngine
from aurelius.backtesting.strategies import STRATEGY_REGISTRY, get_strategy
from aurelius.models.backtest import BacktestConfig
from aurelius.providers.sample import SampleDataProvider

logger = logging.getLogger(__name__)
router = APIRouter()

sample_provider = SampleDataProvider()


class BacktestRequest(BaseModel):
    symbol: str = "AAPL"
    strategy: str = "buy-and-hold"
    start_date: str | None = None
    end_date: str | None = None
    initial_capital: float = 100_000.0
    commission: float = 0.001
    slippage: float = 0.0005
    risk_free_rate: float = 0.05
    benchmark: str = "SPY"
    params: dict = Field(default_factory=dict)


class StrategyInfo(BaseModel):
    name: str
    description: str
    parameters: dict = Field(default_factory=dict)


class BacktestResponse(BaseModel):
    strategy: str
    symbol: str
    start_date: str
    end_date: str
    initial_capital: float
    final_equity: float
    total_return: float
    annualized_return: float
    sharpe_ratio: float
    sortino_ratio: float
    max_drawdown: float
    calmar_ratio: float
    volatility: float
    annualized_volatility: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    profit_factor: float
    benchmark_return: float
    alpha: float
    beta: float
    equity_curve: list[dict]
    trades: list[dict]


@router.get("/backtest/strategies", response_model=list[StrategyInfo])
async def list_strategies():
    """List all available backtesting strategies."""
    strategies = []
    for name, cls in STRATEGY_REGISTRY.items():
        instance = cls()
        strategies.append(
            StrategyInfo(
                name=name,
                description=instance.description,
                parameters=getattr(instance, "params", {}),
            )
        )
    return strategies


@router.post("/backtest/run", response_model=BacktestResponse)
async def run_backtest(request: BacktestRequest):
    """Run a backtest with the specified strategy and parameters."""
    # Validate strategy
    if request.strategy not in STRATEGY_REGISTRY:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown strategy '{request.strategy}'. Available: {list(STRATEGY_REGISTRY.keys())}",
        )

    try:
        end = date.fromisoformat(request.end_date) if request.end_date else date.today()
        start = (
            date.fromisoformat(request.start_date)
            if request.start_date
            else end - timedelta(days=365)
        )

        # Fetch data
        data = sample_provider.get_historical_prices(request.symbol, start, end)
        if data.empty:
            raise HTTPException(status_code=400, detail=f"No data available for {request.symbol}")

        # Benchmark data
        benchmark_data = None
        if request.benchmark:
            with contextlib.suppress(Exception):
                benchmark_data = sample_provider.get_historical_prices(
                    request.benchmark, start, end
                )

        # Configure backtest
        config = BacktestConfig(
            strategy=request.strategy,
            symbol=request.symbol,
            start_date=str(start),
            end_date=str(end),
            initial_capital=request.initial_capital,
            commission=request.commission,
            slippage=request.slippage,
            risk_free_rate=request.risk_free_rate,
            benchmark=request.benchmark,
            params=request.params,
        )

        # Create strategy
        strategy = get_strategy(request.strategy, request.params)

        # Run backtest
        engine = BacktestEngine(config)
        result = engine.run(data, strategy, benchmark_data)

        return BacktestResponse(
            strategy=result.config.strategy,
            symbol=result.config.symbol,
            start_date=result.config.start_date,
            end_date=result.config.end_date,
            initial_capital=result.config.initial_capital,
            final_equity=round(result.final_equity, 2),
            total_return=round(result.total_return, 4),
            annualized_return=round(result.annualized_return, 4),
            sharpe_ratio=round(result.sharpe_ratio, 4),
            sortino_ratio=round(result.sortino_ratio, 4),
            max_drawdown=round(result.max_drawdown, 4),
            calmar_ratio=round(result.calmar_ratio, 4),
            volatility=round(result.volatility, 4),
            annualized_volatility=round(result.annualized_volatility, 4),
            total_trades=result.total_trades,
            winning_trades=result.winning_trades,
            losing_trades=result.losing_trades,
            win_rate=round(result.win_rate, 4),
            profit_factor=round(result.profit_factor, 4),
            benchmark_return=round(result.benchmark_return, 4),
            alpha=round(result.alpha, 4),
            beta=round(result.beta, 4),
            equity_curve=[
                {"date": ep.date, "equity": round(ep.equity, 2), "drawdown": round(ep.drawdown, 4)}
                for ep in result.equity_curve
            ],
            trades=[t.model_dump() for t in result.trades],
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.error("Backtest error: %s", e, exc_info=True)
        raise HTTPException(status_code=500, detail=f"Backtest failed: {e}") from None


@router.get("/backtest/compare")
async def compare_strategies(
    symbol: str = Query(default="AAPL"),
    strategies: str = Query(default="buy-and-hold,sma-cross,rsi-reversion"),
    start_date: str = Query(default=None),
    end_date: str = Query(default=None),
    initial_capital: float = Query(default=100_000.0),
):
    """Compare multiple strategies on the same symbol."""
    strategy_names = [s.strip() for s in strategies.split(",")]
    results = []

    for name in strategy_names:
        if name not in STRATEGY_REGISTRY:
            results.append({"strategy": name, "error": "Unknown strategy"})
            continue

        try:
            request = BacktestRequest(
                symbol=symbol,
                strategy=name,
                start_date=start_date,
                end_date=end_date,
                initial_capital=initial_capital,
            )
            result = await run_backtest(request)
            results.append(
                {
                    "strategy": name,
                    "total_return": result.total_return,
                    "sharpe_ratio": result.sharpe_ratio,
                    "max_drawdown": result.max_drawdown,
                    "total_trades": result.total_trades,
                    "final_equity": result.final_equity,
                }
            )
        except Exception as e:
            results.append({"strategy": name, "error": str(e)})

    return {"symbol": symbol, "results": results}

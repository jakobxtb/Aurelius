"""Backtesting engine models."""

from __future__ import annotations

import enum
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field

from aurelius.models.portfolio import TradeSide


class OrderType(str, enum.Enum):
    """Order types for the backtesting engine."""

    MARKET = "market"
    LIMIT = "limit"
    STOP = "stop"
    STOP_LIMIT = "stop_limit"


class SignalType(str, enum.Enum):
    """Trading signals."""

    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"
    CLOSE = "close"


class BacktestConfig(BaseModel):
    """Configuration for a backtest run."""

    strategy: str
    symbol: str
    start_date: str
    end_date: str
    initial_capital: float = 100_000.0
    commission: float = 0.001
    slippage: float = 0.0005
    risk_free_rate: float = 0.05
    benchmark: str = "SPY"
    params: dict[str, Any] = Field(default_factory=dict)


class BacktestTrade(BaseModel):
    """A trade executed during backtesting."""

    timestamp: str
    symbol: str
    side: str
    quantity: float
    price: float
    value: float
    commission: float = 0.0
    slippage: float = 0.0
    pnl: float = 0.0
    reason: str = ""


class EquityPoint(BaseModel):
    """A point on the equity curve."""

    date: str
    equity: float
    benchmark: float = 0.0
    drawdown: float = 0.0


class BacktestResult(BaseModel):
    """Complete results from a backtest run."""

    config: BacktestConfig
    trades: list[BacktestTrade] = Field(default_factory=list)
    equity_curve: list[EquityPoint] = Field(default_factory=list)

    # Performance metrics
    total_return: float = 0.0
    annualized_return: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    max_drawdown: float = 0.0
    max_drawdown_duration_days: int = 0
    volatility: float = 0.0
    annualized_volatility: float = 0.0
    calmar_ratio: float = 0.0

    # Trade stats
    total_trades: int = 0
    winning_trades: int = 0
    losing_trades: int = 0
    win_rate: float = 0.0
    avg_win: float = 0.0
    avg_loss: float = 0.0
    profit_factor: float = 0.0
    max_consecutive_losses: int = 0
    avg_holding_period_days: float = 0.0

    # Benchmark comparison
    benchmark_return: float = 0.0
    alpha: float = 0.0
    beta: float = 0.0
    information_ratio: float = 0.0
    tracking_error: float = 0.0

    # Final state
    final_equity: float = 0.0
    final_positions: dict[str, float] = Field(default_factory=dict)


class Strategy(BaseModel):
    """Strategy metadata."""

    name: str
    description: str = ""
    parameters: dict[str, Any] = Field(default_factory=dict)
    version: str = "1.0.0"
    author: str = ""

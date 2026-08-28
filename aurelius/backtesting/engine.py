"""Core backtesting engine.

Implements event-driven portfolio simulation with:
- Position tracking
- Commission and slippage modeling
- Trade ledger
- Equity curve generation
- Performance analytics

The engine is strategy-agnostic; strategies implement the Strategy interface
and generate signals that the engine executes.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from decimal import Decimal

import numpy as np
import pandas as pd

from aurelius.analytics.calculator import PortfolioCalculator
from aurelius.models.backtest import (
    BacktestConfig,
    BacktestResult,
    BacktestTrade,
    EquityPoint,
    SignalType,
)

logger = logging.getLogger(__name__)


@dataclass
class Position:
    """Internal position tracking during backtest."""

    symbol: str
    quantity: float = 0.0
    avg_entry_price: float = 0.0
    current_price: float = 0.0
    unrealized_pnl: float = field(init=False, default=0.0)

    def __post_init__(self) -> None:
        self.unrealized_pnl = (self.current_price - self.avg_entry_price) * self.quantity

    @property
    def market_value(self) -> float:
        return self.quantity * self.current_price

    @property
    def is_long(self) -> bool:
        return self.quantity > 0

    @property
    def is_short(self) -> bool:
        return self.quantity < 0

    @property
    def is_flat(self) -> bool:
        return self.quantity == 0


@dataclass
class Order:
    """An order to be executed by the engine."""

    symbol: str
    signal: SignalType
    quantity: float
    price: float
    reason: str = ""


class BacktestStrategy:
    """Base class for backtesting strategies.

    Subclass this to implement custom strategies. Override `generate_signals`
    to emit buy/sell signals based on price history.

    Example:
        class MyStrategy(BacktestStrategy):
            name = "my-strategy"

            def generate_signals(self, data: pd.DataFrame, position: Position) -> Order | None:
                # Your logic here
                return None
    """

    name: str = "base"
    description: str = "Base strategy"

    def __init__(self, params: dict | None = None) -> None:
        self.params = params or {}

    def initialize(self, data: pd.DataFrame) -> None:
        """Called once before backtest starts. Pre-compute indicators here."""
        pass

    def generate_signals(
        self,
        data: pd.DataFrame,
        current_idx: int,
        position: Position,
        equity: float,
    ) -> Order | None:
        """Generate a trading signal for the current bar.

        Args:
            data: Full historical price data.
            current_idx: Current bar index in the data.
            position: Current position state.
            equity: Current portfolio equity.

        Returns:
            Order to execute, or None to hold.
        """

    def position_size(
        self,
        price: float,
        equity: float,
        atr: float | None = None,
    ) -> float:
        """Calculate position size. Override for custom sizing logic.

        Default: invest 100% of equity.
        """
        return equity / price if price > 0 else 0.0


class BacktestEngine:
    """Event-driven backtesting engine.

    Simulates portfolio execution with realistic transaction costs.
    """

    def __init__(self, config: BacktestConfig) -> None:
        self.config = config
        self.calculator = PortfolioCalculator(risk_free_rate=config.risk_free_rate)

    def run(
        self,
        data: pd.DataFrame,
        strategy: BacktestStrategy,
        benchmark_data: pd.DataFrame | None = None,
    ) -> BacktestResult:
        """Run a backtest with the given data and strategy.

        Args:
            data: OHLCV price data (DatetimeIndex).
            strategy: Strategy instance to generate signals.
            benchmark_data: Optional benchmark price data.

        Returns:
            BacktestResult with full performance analytics.
        """
        if data.empty or len(data) < 2:
            return BacktestResult(config=self.config)

        # Initialize strategy
        strategy.initialize(data)

        # State
        cash = self.config.initial_capital
        position = Position(symbol=self.config.symbol)
        trades: list[BacktestTrade] = []
        equity_curve: list[EquityPoint] = []

        logger.info(
            "Starting backtest: %s on %s (%s to %s), capital=$%,.0f",
            strategy.name,
            self.config.symbol,
            data.index[0],
            data.index[-1],
            self.config.initial_capital,
        )

        for i in range(len(data)):
            current_price = float(data["Close"].iloc[i])
            current_date = str(data.index[i].date()) if hasattr(data.index[i], "date") else str(data.index[i])

            # Update position
            position.current_price = current_price
            if not position.is_flat:
                position.unrealized_pnl = (current_price - position.avg_entry_price) * position.quantity

            # Calculate equity
            equity = cash + position.market_value

            # Get strategy signal
            signal = strategy.generate_signals(data, i, position, equity)

            # Execute signal
            if signal is not None:
                trade = self._execute_order(signal, current_price, current_date, equity)
                if trade is not None:
                    trades.append(trade)

                    # Update cash and position
                    if signal.signal == SignalType.BUY:
                        cost = trade.price * trade.quantity + trade.commission + trade.slippage
                        cash -= cost
                        total_qty = position.quantity + trade.quantity
                        if total_qty > 0:
                            position.avg_entry_price = (
                                (position.avg_entry_price * position.quantity + trade.price * trade.quantity)
                                / total_qty
                            )
                        position.quantity = total_qty

                    elif signal.signal == SignalType.SELL:
                        revenue = trade.price * trade.quantity - trade.commission - trade.slippage
                        cash += revenue
                        position.quantity -= trade.quantity
                        if position.quantity == 0:
                            position.avg_entry_price = 0.0

            # Record equity curve point
            equity = cash + position.market_value
            dd = 0.0
            if equity_curve:
                peak = max(ep.equity for ep in equity_curve)
                dd = (equity - peak) / peak if peak > 0 else 0.0

            equity_curve.append(
                EquityPoint(
                    date=current_date,
                    equity=equity,
                    drawdown=dd,
                )
            )

        # Calculate performance metrics
        result = self._calculate_results(
            equity_curve, trades, benchmark_data, strategy
        )

        logger.info(
            "Backtest complete: %.2f%% return, Sharpe=%.2f, MaxDD=%.2f%%, %d trades",
            result.total_return * 100,
            result.sharpe_ratio,
            result.max_drawdown * 100,
            result.total_trades,
        )

        return result

    def _execute_order(
        self,
        signal_order: Order,
        current_price: float,
        current_date: str,
        equity: float,
    ) -> BacktestTrade | None:
        """Execute an order with commission and slippage."""
        if signal_order.quantity <= 0:
            return None

        # Apply slippage
        if signal_order.signal == SignalType.BUY:
            exec_price = current_price * (1 + self.config.slippage)
        else:
            exec_price = current_price * (1 - self.config.slippage)

        # Calculate commission
        trade_value = exec_price * signal_order.quantity
        commission = trade_value * self.config.commission

        # Apply position limits
        if signal_order.signal == SignalType.BUY:
            total_cost = exec_price * signal_order.quantity + commission
            if total_cost > equity:
                # Reduce quantity to fit available equity
                available = equity * 0.99  # Leave 1% buffer
                signal_order.quantity = available / (exec_price * (1 + self.config.commission))
                trade_value = exec_price * signal_order.quantity
                commission = trade_value * self.config.commission

        slippage_cost = abs(exec_price - current_price) * signal_order.quantity

        # Calculate PnL for sell orders
        pnl = 0.0
        if signal_order.signal == SignalType.SELL:
            pnl = (exec_price - signal_order.price) * signal_order.quantity - commission

        return BacktestTrade(
            timestamp=current_date,
            symbol=signal_order.symbol,
            side=signal_order.signal.value,
            quantity=round(signal_order.quantity, 6),
            price=round(exec_price, 2),
            value=round(trade_value, 2),
            commission=round(commission, 2),
            slippage=round(slippage_cost, 2),
            pnl=round(pnl, 2),
            reason=signal_order.reason,
        )

    def _calculate_results(
        self,
        equity_curve: list[EquityPoint],
        trades: list[BacktestTrade],
        benchmark_data: pd.DataFrame | None,
        strategy: BacktestStrategy,
    ) -> BacktestResult:
        """Calculate comprehensive backtest results."""
        result = BacktestResult(config=self.config, trades=trades, equity_curve=equity_curve)

        if not equity_curve:
            return result

        # Equity series
        equities = pd.Series(
            [ep.equity for ep in equity_curve],
            index=pd.to_datetime([ep.date for ep in equity_curve]),
        )

        # Returns series
        returns = equities.pct_change().dropna()

        # Calculate portfolio metrics
        benchmark_returns = None
        if benchmark_data is not None and not benchmark_data.empty:
            bench_prices = benchmark_data["Close"]
            benchmark_returns = bench_prices.pct_change().dropna()

        # Use the calculator
        metrics = self.calculator.calculate_metrics(returns, benchmark_returns)

        # Map metrics to result
        result.total_return = metrics.total_return
        result.annualized_return = metrics.annualized_return
        result.sharpe_ratio = metrics.sharpe_ratio
        result.sortino_ratio = metrics.sortino_ratio
        result.max_drawdown = metrics.max_drawdown
        result.max_drawdown_duration_days = metrics.max_drawdown_duration_days
        result.volatility = metrics.volatility
        result.annualized_volatility = metrics.annualized_volatility
        result.calmar_ratio = metrics.calmar_ratio
        result.alpha = metrics.alpha
        result.beta = metrics.beta
        result.information_ratio = metrics.information_ratio
        result.tracking_error = metrics.tracking_error

        # Trade statistics
        result.total_trades = len(trades)
        if trades:
            sell_trades = [t for t in trades if t.side == "sell" and t.pnl != 0]
            winning = [t for t in sell_trades if t.pnl > 0]
            losing = [t for t in sell_trades if t.pnl < 0]

            result.winning_trades = len(winning)
            result.losing_trades = len(losing)
            result.win_rate = len(winning) / len(sell_trades) if sell_trades else 0.0
            result.avg_win = np.mean([t.pnl for t in winning]) if winning else 0.0
            result.avg_loss = np.mean([t.pnl for t in losing]) if losing else 0.0

            total_wins = sum(t.pnl for t in winning)
            total_losses = abs(sum(t.pnl for t in losing))
            result.profit_factor = total_wins / total_losses if total_losses > 0 else 9999.99

            # Max consecutive losses
            max_consec = 0
            current_consec = 0
            for t in trades:
                if t.side == "sell" and t.pnl < 0:
                    current_consec += 1
                    max_consec = max(max_consec, current_consec)
                elif t.side == "sell":
                    current_consec = 0
            result.max_consecutive_losses = max_consec

        # Benchmark return
        if benchmark_returns is not None and len(benchmark_returns) > 0:
            result.benchmark_return = float(
                (1 + benchmark_returns).prod() - 1
            )

        # Final equity
        result.final_equity = equity_curve[-1].equity

        return result

"""SMA Crossover strategy.

Generates signals based on the crossover of two Simple Moving Averages.

When the fast SMA crosses above the slow SMA → BUY (golden cross).
When the fast SMA crosses below the slow SMA → SELL (death cross).

Parameters:
    fast_period: Fast SMA period (default: 20).
    slow_period: Slow SMA period (default: 50).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

from aurelius.backtesting.engine import BacktestStrategy, Order, Position
from aurelius.models.backtest import SignalType


class SMACrossoverStrategy(BacktestStrategy):
    """Simple Moving Average crossover strategy.

    Uses two SMAs to generate trend-following signals.
    """

    name = "sma-cross"
    description = "Trend-following SMA crossover (golden/death cross)."

    def __init__(self, params: dict | None = None) -> None:
        super().__init__(params)
        self.fast_period = self.params.get("fast_period", 20)
        self.slow_period = self.params.get("slow_period", 50)

    def initialize(self, data: pd.DataFrame) -> None:
        """Pre-compute SMA indicators."""
        self.sma_fast = data["Close"].rolling(window=self.fast_period).mean()
        self.sma_slow = data["Close"].rolling(window=self.slow_period).mean()

    def generate_signals(
        self,
        data: pd.DataFrame,
        current_idx: int,
        position: Position,
        equity: float,
    ) -> Order | None:
        """Generate buy/sell signals on SMA crossover."""
        if current_idx < self.slow_period:
            return None  # Not enough data for slow SMA

        price = float(data["Close"].iloc[current_idx])
        fast_now = float(self.sma_fast.iloc[current_idx])
        slow_now = float(self.sma_slow.iloc[current_idx])
        fast_prev = float(self.sma_fast.iloc[current_idx - 1])
        slow_prev = float(self.sma_slow.iloc[current_idx - 1])

        # Golden cross: fast crosses above slow
        if fast_prev <= slow_prev and fast_now > slow_now and position.is_flat:
            qty = self.position_size(price, equity)
            return Order(
                symbol="",
                signal=SignalType.BUY,
                quantity=qty,
                price=price,
                reason=f"SMA{self.fast_period} crossed above SMA{self.slow_period} (golden cross)",
            )

        # Death cross: fast crosses below slow
        if fast_prev >= slow_prev and fast_now < slow_now and not position.is_flat:
            return Order(
                symbol="",
                signal=SignalType.SELL,
                quantity=abs(position.quantity),
                price=price,
                reason=f"SMA{self.fast_period} crossed below SMA{self.slow_period} (death cross)",
            )

        return None

"""Buy and Hold strategy.

The simplest possible strategy: invest the entire portfolio on day 1
and hold until the end of the backtest period.

This serves as a benchmark for more complex strategies.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

from aurelius.backtesting.engine import BacktestStrategy, Order, Position
from aurelius.models.backtest import SignalType


class BuyAndHoldStrategy(BacktestStrategy):
    """Buy and hold strategy.

    Invests 100% of capital on the first bar and never trades again.
    """

    name = "buy-and-hold"
    description = "Buy on day 1, hold until the end."

    def initialize(self, data: pd.DataFrame) -> None:
        self._bought = False

    def generate_signals(
        self,
        data: pd.DataFrame,
        current_idx: int,
        position: Position,
        equity: float,
    ) -> Order | None:
        """Buy once on the first bar."""
        if current_idx == 0 and not self._bought and position.is_flat:
            price = float(data["Close"].iloc[current_idx])
            qty = self.position_size(price, equity)
            self._bought = True
            return Order(
                symbol="",
                signal=SignalType.BUY,
                quantity=qty,
                price=price,
                reason="Initial buy-and-hold allocation",
            )
        return None

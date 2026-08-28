"""RSI Mean Reversion strategy.

Generates signals based on the Relative Strength Index (RSI).
Buys when RSI drops below the oversold level (expecting reversion).
Sells when RSI rises above the overbought level.

Parameters:
    rsi_period: RSI calculation period (default: 14).
    oversold: Oversold threshold (default: 30).
    overbought: Overbought threshold (default: 70).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    import pandas as pd

from aurelius.backtesting.engine import BacktestStrategy, Order, Position
from aurelius.models.backtest import SignalType


class RSIMeanReversionStrategy(BacktestStrategy):
    """RSI-based mean reversion strategy.

    Buys oversold conditions and sells overbought conditions.
    """

    name = "rsi-reversion"
    description = "Mean reversion using RSI oversold/overbought levels."

    def __init__(self, params: dict | None = None) -> None:
        super().__init__(params)
        self.rsi_period = self.params.get("rsi_period", 14)
        self.oversold = self.params.get("oversold", 30)
        self.overbought = self.params.get("overbought", 70)

    def initialize(self, data: pd.DataFrame) -> None:
        """Pre-compute RSI indicator."""
        self.rsi = self._calculate_rsi(data["Close"], self.rsi_period)

    def generate_signals(
        self,
        data: pd.DataFrame,
        current_idx: int,
        position: Position,
        equity: float,
    ) -> Order | None:
        """Generate buy/sell signals based on RSI levels."""
        if current_idx < self.rsi_period + 1:
            return None

        price = float(data["Close"].iloc[current_idx])
        current_rsi = float(self.rsi.iloc[current_idx])
        prev_rsi = float(self.rsi.iloc[current_idx - 1])

        # Buy when RSI crosses above oversold level from below
        if prev_rsi <= self.oversold and current_rsi > self.oversold and position.is_flat:
            qty = self.position_size(price, equity)
            return Order(
                signal=SignalType.BUY,
                symbol="",
                quantity=qty,
                price=price,
                reason=f"RSI={current_rsi:.1f} crossed above oversold ({self.oversold})",
            )

        # Sell when RSI crosses above overbought level
        if current_rsi > self.overbought and not position.is_flat:
            return Order(
                signal=SignalType.SELL,
                symbol="",
                quantity=abs(position.quantity),
                price=price,
                reason=f"RSI={current_rsi:.1f} reached overbought ({self.overbought})",
            )

        return None

    @staticmethod
    def _calculate_rsi(prices: pd.Series, period: int) -> pd.Series:
        """Calculate Relative Strength Index.

        RSI = 100 - (100 / (1 + RS))
        RS = Average Gain / Average Loss over period.
        """
        delta = prices.diff()
        gain = delta.where(delta > 0, 0.0)
        loss = (-delta).where(delta < 0, 0.0)

        avg_gain = gain.rolling(window=period, min_periods=period).mean()
        avg_loss = loss.rolling(window=period, min_periods=period).mean()

        rs = avg_gain / avg_loss.replace(0, np.inf)
        rsi = 100 - (100 / (1 + rs))

        return rsi

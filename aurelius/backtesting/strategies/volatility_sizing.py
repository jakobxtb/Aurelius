"""Volatility-based position sizing strategy.

Adjusts position size inversely proportional to recent volatility.
Higher volatility → smaller position, lower volatility → larger position.

This implements a basic risk-parity approach where the goal is to
maintain approximately constant portfolio risk regardless of market
conditions.

Parameters:
    lookback: Volatility lookback period (default: 20).
    target_vol: Annualized target volatility (default: 0.15 = 15%).
    max_leverage: Maximum position leverage (default: 1.0).
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    import pandas as pd

from aurelius.backtesting.engine import BacktestStrategy, Order, Position
from aurelius.models.backtest import SignalType

ANNUALIZATION_FACTOR = 252


class VolatilitySizingStrategy(BacktestStrategy):
    """Volatility target position sizing strategy.

    Sizes positions to target a specific annualized volatility level.
    Rebalances when realized volatility deviates significantly.
    """

    name = "volatility-sizing"
    description = "Position sizing targeting constant volatility exposure."

    def __init__(self, params: dict | None = None) -> None:
        super().__init__(params)
        self.lookback = self.params.get("lookback", 20)
        self.target_vol = self.params.get("target_vol", 0.15)
        self.max_leverage = self.params.get("max_leverage", 1.0)
        self.rebalance_threshold = self.params.get("rebalance_threshold", 0.3)

    def initialize(self, data: pd.DataFrame) -> None:
        """Pre-compute rolling volatility."""
        returns = data["Close"].pct_change()
        self.rolling_vol = returns.rolling(window=self.lookback).std() * np.sqrt(
            ANNUALIZATION_FACTOR
        )

    def generate_signals(
        self,
        data: pd.DataFrame,
        current_idx: int,
        position: Position,
        equity: float,
    ) -> Order | None:
        """Adjust position size based on realized volatility."""
        if current_idx < self.lookback + 1:
            return None

        price = float(data["Close"].iloc[current_idx])
        current_vol = float(self.rolling_vol.iloc[current_idx])

        if current_vol <= 0:
            return None

        # Target weight: target_vol / realized_vol
        target_weight = self.target_vol / current_vol
        target_weight = min(target_weight, self.max_leverage)
        target_weight = max(target_weight, 0.0)

        # Target dollar exposure
        target_exposure = equity * target_weight
        target_qty = target_exposure / price if price > 0 else 0.0

        current_qty = position.quantity

        # Only rebalance if deviation exceeds threshold
        qty_diff = target_qty - current_qty
        equity_pct = abs(qty_diff * price) / equity if equity > 0 else 0

        if equity_pct < self.rebalance_threshold:
            return None

        if qty_diff > 0:
            # Need to increase position
            return Order(
                signal=SignalType.BUY,
                symbol="",
                quantity=abs(qty_diff),
                price=price,
                reason=(
                    f"Volatility sizing: target={target_weight:.1%}, realized_vol={current_vol:.1%}"
                ),
            )
        elif qty_diff < 0 and not position.is_flat:
            # Need to decrease position
            sell_qty = min(abs(qty_diff), abs(current_qty))
            return Order(
                signal=SignalType.SELL,
                symbol="",
                quantity=sell_qty,
                price=price,
                reason=(
                    f"Volatility sizing: reduce from {current_qty:.2f} to {target_qty:.2f}, "
                    f"realized_vol={current_vol:.1%}"
                ),
            )

        return None

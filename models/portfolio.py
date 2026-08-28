"""Portfolio domain models."""

from __future__ import annotations

import enum
import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class TradeSide(str, enum.Enum):
    """Trade direction."""

    BUY = "buy"
    SELL = "sell"


class Asset(BaseModel):
    """Represents a tradeable asset."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    symbol: str
    name: str = ""
    asset_class: str = "equity"
    currency: str = "USD"
    exchange: str = ""
    sector: str = ""
    market_cap: Decimal | None = None

    model_config = {"populate_by_name": True}


class Position(BaseModel):
    """Represents a current holding in a portfolio."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    asset: Asset
    quantity: Decimal
    avg_cost_basis: Decimal
    current_price: Decimal = Decimal("0")
    market_value: Decimal = Decimal("0")
    unrealized_pnl: Decimal = Decimal("0")
    realized_pnl: Decimal = Decimal("0")
    weight: float = 0.0

    model_config = {"populate_by_name": True}

    def update_market_value(self, price: Decimal) -> None:
        """Recalculate market value and unrealized PnL from current price."""
        self.current_price = price
        self.market_value = self.quantity * price
        self.unrealized_pnl = (price - self.avg_cost_basis) * self.quantity


class Trade(BaseModel):
    """A completed or simulated trade."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    asset: Asset
    side: TradeSide
    quantity: Decimal
    price: Decimal
    timestamp: datetime
    commission: Decimal = Decimal("0")
    slippage: Decimal = Decimal("0")
    total_cost: Decimal = Decimal("0")
    pnl: Decimal = Decimal("0")
    notes: str = ""

    model_config = {"populate_by_name": True}

    @property
    def net_cost(self) -> Decimal:
        """Total cost including commission and slippage."""
        base = self.price * self.quantity
        if self.side == TradeSide.BUY:
            return base + self.commission + self.slippage
        return base - self.commission - self.slippage


class Portfolio(BaseModel):
    """A collection of positions and trade history."""

    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str = ""
    positions: list[Position] = Field(default_factory=list)
    trades: list[Trade] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    benchmark: str = "SPY"
    currency: str = "USD"

    model_config = {"populate_by_name": True}

    @property
    def total_value(self) -> Decimal:
        """Sum of all position market values."""
        return sum((p.market_value for p in self.positions), Decimal("0"))

    @property
    def total_pnl(self) -> Decimal:
        """Sum of all unrealized + realized PnL."""
        return sum(
            (p.unrealized_pnl + p.realized_pnl for p in self.positions), Decimal("0")
        )

    def recalculate_weights(self) -> None:
        """Recalculate position weights based on current market values."""
        total = self.total_value
        for pos in self.positions:
            pos.weight = float(pos.market_value / total) if total > 0 else 0.0

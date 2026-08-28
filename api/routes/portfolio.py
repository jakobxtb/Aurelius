"""Portfolio management API routes."""

from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)
router = APIRouter()


class PositionInput(BaseModel):
    symbol: str
    name: str = ""
    quantity: float
    avg_cost_basis: float
    current_price: float = 0.0
    asset_class: str = "equity"
    sector: str = ""


class PortfolioInput(BaseModel):
    name: str = "My Portfolio"
    positions: list[PositionInput] = Field(default_factory=list)
    benchmark: str = "SPY"


class PositionOutput(BaseModel):
    symbol: str
    name: str
    quantity: float
    avg_cost_basis: float
    current_price: float
    market_value: float
    unrealized_pnl: float
    weight: float
    asset_class: str = ""
    sector: str = ""


class PortfolioOutput(BaseModel):
    name: str
    positions: list[PositionOutput]
    total_value: float
    total_pnl: float
    num_positions: int
    benchmark: str


class AllocationOutput(BaseModel):
    asset: str
    weight: float
    value: float
    pnl: float
    asset_class: str = ""
    sector: str = ""


@router.post("/portfolio/analyze", response_model=PortfolioOutput)
async def analyze_portfolio(portfolio: PortfolioInput):
    """Analyze a portfolio from provided positions.

    Calculate weights, market values, and PnL for each position.
    """
    if not portfolio.positions:
        return PortfolioOutput(
            name=portfolio.name,
            positions=[],
            total_value=0,
            total_pnl=0,
            num_positions=0,
            benchmark=portfolio.benchmark,
        )

    positions = []
    total_value = 0.0

    for pos in portfolio.positions:
        market_value = pos.quantity * (pos.current_price or pos.avg_cost_basis)
        unrealized_pnl = (pos.current_price - pos.avg_cost_basis) * pos.quantity
        total_value += market_value

        positions.append(
            PositionOutput(
                symbol=pos.symbol,
                name=pos.name or pos.symbol,
                quantity=pos.quantity,
                avg_cost_basis=pos.avg_cost_basis,
                current_price=pos.current_price or pos.avg_cost_basis,
                market_value=round(market_value, 2),
                unrealized_pnl=round(unrealized_pnl, 2),
                weight=0.0,
                asset_class=pos.asset_class,
                sector=pos.sector,
            )
        )

    # Calculate weights
    for pos in positions:
        pos.weight = round(pos.market_value / total_value, 4) if total_value > 0 else 0.0

    total_pnl = sum(p.unrealized_pnl for p in positions)

    return PortfolioOutput(
        name=portfolio.name,
        positions=positions,
        total_value=round(total_value, 2),
        total_pnl=round(total_pnl, 2),
        num_positions=len(positions),
        benchmark=portfolio.benchmark,
    )


@router.post("/portfolio/allocation", response_model=list[AllocationOutput])
async def get_allocation(portfolio: PortfolioInput):
    """Get portfolio allocation breakdown."""
    from aurelius.analytics.calculator import PortfolioCalculator

    calc = PortfolioCalculator()
    positions_dict = [
        {
            "symbol": p.symbol,
            "market_value": p.quantity * (p.current_price or p.avg_cost_basis),
            "unrealized_pnl": (p.current_price - p.avg_cost_basis) * p.quantity,
            "asset_class": p.asset_class,
            "sector": p.sector,
        }
        for p in portfolio.positions
    ]

    allocations = calc.calculate_allocations(positions_dict)
    return allocations

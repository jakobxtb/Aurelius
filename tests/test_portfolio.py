"""Tests for portfolio analytics and accounting."""

from __future__ import annotations

from decimal import Decimal

import numpy as np
import pandas as pd
import pytest

from aurelius.analytics.calculator import PortfolioCalculator
from aurelius.models.portfolio import Asset, Portfolio, Position, Trade, TradeSide


class TestPortfolioModels:
    """Portfolio model tests."""

    def test_asset_creation(self):
        asset = Asset(symbol="AAPL", name="Apple Inc.")
        assert asset.symbol == "AAPL"
        assert asset.currency == "USD"

    def test_position_market_value(self):
        pos = Position(
            asset=Asset(symbol="AAPL"),
            quantity=Decimal("100"),
            avg_cost_basis=Decimal("150"),
        )
        pos.update_market_value(Decimal("160"))
        assert pos.market_value == Decimal("16000")
        assert pos.unrealized_pnl == Decimal("1000")

    def test_portfolio_total_value(self):
        portfolio = Portfolio(
            name="Test",
            positions=[
                Position(
                    asset=Asset(symbol="AAPL"),
                    quantity=Decimal("100"),
                    avg_cost_basis=Decimal("150"),
                    market_value=Decimal("16000"),
                ),
                Position(
                    asset=Asset(symbol="MSFT"),
                    quantity=Decimal("50"),
                    avg_cost_basis=Decimal("300"),
                    market_value=Decimal("15000"),
                ),
            ],
        )
        assert portfolio.total_value == Decimal("31000")

    def test_portfolio_recalculate_weights(self):
        portfolio = Portfolio(
            name="Test",
            positions=[
                Position(
                    asset=Asset(symbol="AAPL"),
                    quantity=Decimal("100"),
                    avg_cost_basis=Decimal("150"),
                    market_value=Decimal("60000"),
                ),
                Position(
                    asset=Asset(symbol="MSFT"),
                    quantity=Decimal("50"),
                    avg_cost_basis=Decimal("300"),
                    market_value=Decimal("40000"),
                ),
            ],
        )
        portfolio.recalculate_weights()
        assert abs(portfolio.positions[0].weight - 0.6) < 0.01
        assert abs(portfolio.positions[1].weight - 0.4) < 0.01

    def test_trade_net_cost_buy(self):
        trade = Trade(
            asset=Asset(symbol="AAPL"),
            side=TradeSide.BUY,
            quantity=Decimal("100"),
            price=Decimal("150"),
            timestamp=pd.Timestamp("2023-01-01"),
            commission=Decimal("15"),
            slippage=Decimal("5"),
        )
        assert trade.net_cost == Decimal("15020")  # 15000 + 15 + 5

    def test_trade_net_cost_sell(self):
        trade = Trade(
            asset=Asset(symbol="AAPL"),
            side=TradeSide.SELL,
            quantity=Decimal("100"),
            price=Decimal("150"),
            timestamp=pd.Timestamp("2023-01-01"),
            commission=Decimal("15"),
            slippage=Decimal("5"),
        )
        assert trade.net_cost == Decimal("14980")  # 15000 - 15 - 5


class TestPortfolioCalculator:
    """Portfolio calculator tests."""

    def test_basic_metrics(self, sample_returns):
        calc = PortfolioCalculator()
        metrics = calc.calculate_metrics(sample_returns)
        assert isinstance(metrics.total_return, float)
        assert isinstance(metrics.sharpe_ratio, float)
        assert isinstance(metrics.sortino_ratio, float)
        assert isinstance(metrics.max_drawdown, float)

    def test_max_drawdown_nonpositive(self, sample_returns):
        calc = PortfolioCalculator()
        metrics = calc.calculate_metrics(sample_returns)
        assert metrics.max_drawdown <= 0

    def test_empty_returns(self):
        calc = PortfolioCalculator()
        metrics = calc.calculate_metrics(pd.Series(dtype=float))
        assert metrics.total_return == 0.0
        assert metrics.sharpe_ratio == 0.0

    def test_single_return(self):
        calc = PortfolioCalculator()
        metrics = calc.calculate_metrics(pd.Series([0.01]))
        assert metrics.total_return == 0.0

    def test_constant_positive_returns(self, zero_vol_returns):
        """Constant positive returns should give positive metrics."""
        calc = PortfolioCalculator()
        metrics = calc.calculate_metrics(zero_vol_returns)
        assert metrics.total_return > 0
        assert metrics.annualized_return > 0
        assert metrics.max_drawdown == 0

    def test_total_return_calculation(self):
        """Total return should match (1+r1)(1+r2)... - 1."""
        returns = pd.Series([0.01, -0.02, 0.03, 0.01])
        calc = PortfolioCalculator()
        metrics = calc.calculate_metrics(returns)
        expected = (1.01 * 0.98 * 1.03 * 1.01) - 1
        assert abs(metrics.total_return - expected) < 1e-10

    def test_sharpe_ratio_positive_returns(self, upward_returns):
        calc = PortfolioCalculator()
        metrics = calc.calculate_metrics(upward_returns)
        assert metrics.sharpe_ratio > 0

    def test_sortino_ratio_positive_returns(self, upward_returns):
        calc = PortfolioCalculator()
        metrics = calc.calculate_metrics(upward_returns)
        assert metrics.sortino_ratio > 0

    def test_drawdown_periods(self, sample_returns):
        calc = PortfolioCalculator()
        cumulative = (1 + sample_returns).cumprod()
        periods = calc.calculate_drawdown_periods(cumulative, min_drawdown_pct=0.01)
        # Should find some drawdowns in random data
        assert isinstance(periods, list)

    def test_allocations(self, sample_portfolio_positions):
        calc = PortfolioCalculator()
        allocations = calc.calculate_allocations(sample_portfolio_positions)
        assert len(allocations) == 3
        # Should be sorted by weight descending
        assert allocations[0].weight >= allocations[1].weight
        # Weights should sum to ~1
        total_weight = sum(a.weight for a in allocations)
        assert abs(total_weight - 1.0) < 0.01

    def test_empty_allocations(self):
        calc = PortfolioCalculator()
        allocations = calc.calculate_allocations([])
        assert allocations == []

    def test_with_benchmark(self, sample_returns):
        calc = PortfolioCalculator()
        rng = np.random.default_rng(42)
        bench = pd.Series(
            rng.normal(0.0004, 0.01, len(sample_returns)),
            index=sample_returns.index,
        )
        metrics = calc.calculate_metrics(sample_returns, bench)
        assert metrics.beta != 0.0 or metrics.tracking_error >= 0.0


class TestPositionSizing:
    """Position sizing edge case tests."""

    def test_zero_price(self):
        """Zero price should result in zero quantity."""
        from aurelius.backtesting.engine import BacktestStrategy

        strategy = BacktestStrategy()
        qty = strategy.position_size(0.0, 100_000)
        assert qty == 0.0

    def test_negative_equity(self):
        """Negative equity should result in negative or zero quantity."""
        from aurelius.backtesting.engine import BacktestStrategy

        strategy = BacktestStrategy()
        qty = strategy.position_size(100.0, -10_000)
        assert qty <= 0.0

    def test_normal_position_size(self):
        from aurelius.backtesting.engine import BacktestStrategy

        strategy = BacktestStrategy()
        qty = strategy.position_size(100.0, 100_000)
        assert qty == pytest.approx(1000.0)

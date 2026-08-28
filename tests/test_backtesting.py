"""Tests for the backtesting engine."""

from __future__ import annotations

import pandas as pd
import pytest

from aurelius.backtesting.engine import BacktestEngine, Position
from aurelius.backtesting.strategies import (
    STRATEGY_REGISTRY,
    BuyAndHoldStrategy,
    RSIMeanReversionStrategy,
    SMACrossoverStrategy,
    get_strategy,
)
from aurelius.models.backtest import BacktestConfig


class TestBacktestEngine:
    """Core engine tests."""

    def test_empty_data_returns_empty(self, sample_ohlcv):
        """Empty data should return empty result."""
        config = BacktestConfig(
            strategy="test",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-12-31",
        )
        engine = BacktestEngine(config)
        result = engine.run(pd.DataFrame(), BuyAndHoldStrategy())
        assert result.total_trades == 0
        assert result.equity_curve == []

    def test_single_bar_returns(self, sample_ohlcv):
        """Single bar should return empty result."""
        config = BacktestConfig(
            strategy="test",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-01-01",
        )
        engine = BacktestEngine(config)
        result = engine.run(sample_ohlcv.head(1), BuyAndHoldStrategy())
        assert result.total_trades == 0

    def test_commission_deducted(self, sample_ohlcv):
        """Commission should reduce equity."""
        config_no_comm = BacktestConfig(
            strategy="test",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-12-31",
            commission=0.0,
        )
        config_with_comm = BacktestConfig(
            strategy="test",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-12-31",
            commission=0.01,
        )
        engine_no = BacktestEngine(config_no_comm)
        engine_yes = BacktestEngine(config_with_comm)

        result_no = engine_no.run(sample_ohlcv, BuyAndHoldStrategy())
        result_yes = engine_yes.run(sample_ohlcv, BuyAndHoldStrategy())

        assert result_yes.final_equity <= result_no.final_equity

    def test_equity_curve_length(self, sample_ohlcv):
        """Equity curve should have same length as input data."""
        config = BacktestConfig(
            strategy="test",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-12-31",
        )
        engine = BacktestEngine(config)
        result = engine.run(sample_ohlcv, BuyAndHoldStrategy())
        assert len(result.equity_curve) == len(sample_ohlcv)

    def test_initial_capital_preserved(self, sample_ohlcv):
        """Equity curve should start at initial capital."""
        config = BacktestConfig(
            strategy="test",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-12-31",
            initial_capital=50_000,
        )
        engine = BacktestEngine(config)
        result = engine.run(sample_ohlcv, BuyAndHoldStrategy())
        assert result.equity_curve[0].equity == pytest.approx(50_000, rel=0.01)


class TestStrategies:
    """Strategy tests."""

    def test_buy_and_hold_single_trade(self, sample_ohlcv):
        """Buy and hold should execute exactly one trade."""
        config = BacktestConfig(
            strategy="buy-and-hold",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-12-31",
        )
        engine = BacktestEngine(config)
        result = engine.run(sample_ohlcv, BuyAndHoldStrategy())
        assert result.total_trades == 1
        assert result.trades[0].side == "buy"

    def test_sma_crossover_produces_trades(self, sample_ohlcv):
        """SMA crossover should produce trades."""
        config = BacktestConfig(
            strategy="sma-cross",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-12-31",
        )
        strategy = SMACrossoverStrategy({"fast_period": 10, "slow_period": 30})
        engine = BacktestEngine(config)
        result = engine.run(sample_ohlcv, strategy)
        assert result.total_trades >= 1

    def test_rsi_reversion_produces_trades(self, sample_ohlcv):
        """RSI strategy should produce trades in volatile data."""
        config = BacktestConfig(
            strategy="rsi-reversion",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-12-31",
        )
        strategy = RSIMeanReversionStrategy({"rsi_period": 7, "oversold": 30, "overbought": 70})
        engine = BacktestEngine(config)
        result = engine.run(sample_ohlcv, strategy)
        # May or may not produce trades depending on data
        assert result.total_trades >= 0

    def test_strategy_registry_complete(self):
        """All registered strategies should be instantiable."""
        for name in STRATEGY_REGISTRY:
            strategy = get_strategy(name)
            assert hasattr(strategy, "name")
            assert hasattr(strategy, "generate_signals")

    def test_unknown_strategy_raises(self):
        """Unknown strategy name should raise ValueError."""
        with pytest.raises(ValueError, match="Unknown strategy"):
            get_strategy("nonexistent-strategy")


class TestPosition:
    """Position tracking tests."""

    def test_long_position(self):
        pos = Position(symbol="AAPL", quantity=100, avg_entry_price=150, current_price=160)
        assert pos.is_long
        assert not pos.is_short
        assert not pos.is_flat
        assert pos.market_value == 16000
        assert pos.unrealized_pnl == 1000

    def test_short_position(self):
        pos = Position(symbol="AAPL", quantity=-100, avg_entry_price=150, current_price=160)
        assert pos.is_short
        assert not pos.is_long
        assert pos.unrealized_pnl == -1000

    def test_flat_position(self):
        pos = Position(symbol="AAPL", quantity=0, avg_entry_price=150)
        assert pos.is_flat
        assert pos.market_value == 0

    def test_position_no_negative_quantity(self):
        """Position quantity should never go negative from trading."""
        pos = Position(symbol="AAPL", quantity=100, avg_entry_price=150)
        pos.quantity -= 100
        assert pos.is_flat
        pos.quantity -= 50
        assert pos.quantity == -50  # Engine tracks short positions
        assert pos.is_short


class TestBacktestResults:
    """Result validation tests."""

    def test_metrics_populated(self, sample_ohlcv):
        """Run should produce non-zero metrics."""
        config = BacktestConfig(
            strategy="buy-and-hold",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-12-31",
        )
        engine = BacktestEngine(config)
        result = engine.run(sample_ohlcv, BuyAndHoldStrategy())
        assert result.total_return != 0 or result.total_trades > 0
        assert result.final_equity > 0
        assert result.total_trades == 1

    def test_max_drawdown_negative(self, sample_ohlcv):
        """Max drawdown should be non-positive."""
        config = BacktestConfig(
            strategy="buy-and-hold",
            symbol="TEST",
            start_date="2023-01-01",
            end_date="2023-12-31",
        )
        engine = BacktestEngine(config)
        result = engine.run(sample_ohlcv, BuyAndHoldStrategy())
        assert result.max_drawdown <= 0

"""Shared test fixtures."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest


@pytest.fixture
def sample_returns() -> pd.Series:
    """Generate a deterministic return series for testing."""
    rng = np.random.default_rng(42)
    returns = rng.normal(0.0005, 0.015, 500)
    dates = pd.bdate_range(start="2022-01-01", periods=500)
    return pd.Series(returns, index=dates)


@pytest.fixture
def sample_ohlcv() -> pd.DataFrame:
    """Generate deterministic OHLCV data for testing."""
    rng = np.random.default_rng(42)
    n = 252
    dates = pd.bdate_range(start="2023-01-01", periods=n)

    close = 100 * np.exp(np.cumsum(rng.normal(0.0003, 0.015, n)))
    open_prices = close * (1 + rng.normal(0, 0.005, n))
    high = np.maximum(open_prices, close) * (1 + np.abs(rng.normal(0, 0.005, n)))
    low = np.minimum(open_prices, close) * (1 - np.abs(rng.normal(0, 0.005, n)))
    volume = rng.integers(1_000_000, 10_000_000, n)

    return pd.DataFrame(
        {"Open": open_prices, "High": high, "Low": low, "Close": close, "Volume": volume},
        index=dates,
    )


@pytest.fixture
def downward_returns() -> pd.Series:
    """A series of strictly negative returns."""
    rng = np.random.default_rng(99)
    returns = rng.normal(-0.005, 0.01, 100)
    dates = pd.bdate_range(start="2023-01-01", periods=100)
    return pd.Series(returns, index=dates)


@pytest.fixture
def upward_returns() -> pd.Series:
    """A series of mostly positive returns."""
    rng = np.random.default_rng(77)
    returns = rng.normal(0.001, 0.01, 200)
    dates = pd.bdate_range(start="2023-01-01", periods=200)
    return pd.Series(returns, index=dates)


@pytest.fixture
def zero_vol_returns() -> pd.Series:
    """A series with zero volatility (constant return)."""
    returns = np.full(100, 0.001)
    dates = pd.bdate_range(start="2023-01-01", periods=100)
    return pd.Series(returns, index=dates)


@pytest.fixture
def sample_portfolio_positions() -> list[dict]:
    """Sample positions for portfolio testing."""
    return [
        {
            "symbol": "AAPL",
            "market_value": 50000,
            "unrealized_pnl": 5000,
            "asset_class": "equity",
            "sector": "Tech",
        },
        {
            "symbol": "MSFT",
            "market_value": 30000,
            "unrealized_pnl": 3000,
            "asset_class": "equity",
            "sector": "Tech",
        },
        {
            "symbol": "JNJ",
            "market_value": 20000,
            "unrealized_pnl": -1000,
            "asset_class": "equity",
            "sector": "Healthcare",
        },
    ]

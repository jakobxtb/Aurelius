"""Sample data provider with built-in synthetic market data.

This provider generates realistic synthetic market data for demonstration
and offline testing. No network access required.
"""

from __future__ import annotations

import logging
from datetime import date, timedelta

import numpy as np
import pandas as pd

from aurelius.providers.base import MarketDataProvider

logger = logging.getLogger(__name__)

# Pre-configured sample assets with realistic parameters
SAMPLE_ASSETS: dict[str, dict] = {
    "AAPL": {
        "name": "Apple Inc.",
        "sector": "Technology",
        "annual_drift": 0.12,
        "annual_vol": 0.25,
        "start_price": 150.0,
    },
    "MSFT": {
        "name": "Microsoft Corporation",
        "sector": "Technology",
        "annual_drift": 0.15,
        "annual_vol": 0.22,
        "start_price": 300.0,
    },
    "GOOGL": {
        "name": "Alphabet Inc.",
        "sector": "Technology",
        "annual_drift": 0.10,
        "annual_vol": 0.28,
        "start_price": 120.0,
    },
    "AMZN": {
        "name": "Amazon.com Inc.",
        "sector": "Consumer Discretionary",
        "annual_drift": 0.11,
        "annual_vol": 0.30,
        "start_price": 130.0,
    },
    "NVDA": {
        "name": "NVIDIA Corporation",
        "sector": "Technology",
        "annual_drift": 0.35,
        "annual_vol": 0.45,
        "start_price": 40.0,
    },
    "JPM": {
        "name": "JPMorgan Chase & Co.",
        "sector": "Financials",
        "annual_drift": 0.09,
        "annual_vol": 0.20,
        "start_price": 140.0,
    },
    "JNJ": {
        "name": "Johnson & Johnson",
        "sector": "Healthcare",
        "annual_drift": 0.05,
        "annual_vol": 0.15,
        "start_price": 160.0,
    },
    "SPY": {
        "name": "SPDR S&P 500 ETF",
        "sector": "Index",
        "annual_drift": 0.08,
        "annual_vol": 0.18,
        "start_price": 420.0,
    },
    "BTC-USD": {
        "name": "Bitcoin USD",
        "sector": "Crypto",
        "annual_drift": 0.50,
        "annual_vol": 0.70,
        "start_price": 20000.0,
    },
    "GLD": {
        "name": "SPDR Gold Shares",
        "sector": "Commodities",
        "annual_drift": 0.04,
        "annual_vol": 0.15,
        "start_price": 170.0,
    },
}


def _generate_ohlcv(
    symbol: str,
    start_date: date,
    end_date: date,
    seed: int | None = None,
) -> pd.DataFrame:
    """Generate synthetic OHLCV data using geometric Brownian motion.

    The generated data has realistic properties:
    - Log-normal price distribution
    - Mean-reverting volatility (simple)
    - Open/High/Low consistent with Close
    - Volume correlated with volatility

    Args:
        symbol: Asset symbol (used to look up parameters).
        start_date: Start date.
        end_date: End date.
        seed: Random seed for reproducibility.

    Returns:
        DataFrame with OHLCV columns and DatetimeIndex.
    """
    params = SAMPLE_ASSETS.get(symbol, SAMPLE_ASSETS["SPY"])

    # Generate trading days (skip weekends)
    all_days = pd.bdate_range(start=start_date, end=end_date)

    n_days = len(all_days)
    if n_days == 0:
        return pd.DataFrame(columns=["Open", "High", "Low", "Close", "Volume"])

    rng = np.random.default_rng(seed if seed is not None else hash(symbol) % (2**31))

    # GBM parameters
    annual_drift = params["annual_drift"]
    annual_vol = params["annual_vol"]
    dt = 1 / 252
    daily_drift = (annual_drift - 0.5 * annual_vol**2) * dt
    daily_vol = annual_vol * np.sqrt(dt)

    # Generate log returns with mean-reverting volatility
    base_returns = rng.normal(daily_drift, daily_vol, n_days)

    # Add some volatility clustering (simple GARCH-like effect)
    vol_shock = np.zeros(n_days)
    for i in range(1, n_days):
        vol_shock[i] = 0.9 * vol_shock[i - 1] + 0.1 * abs(base_returns[i - 1] / daily_vol)

    returns = base_returns * (1 + 0.3 * vol_shock)

    # Generate close prices
    log_prices = np.cumsum(returns)
    close_prices = params["start_price"] * np.exp(log_prices)

    # Generate OHLC from close
    intra_vol = daily_vol * 0.3
    open_prices = close_prices * np.exp(rng.normal(0, intra_vol, n_days))

    highs = np.maximum(open_prices, close_prices) * (1 + np.abs(rng.normal(0, intra_vol, n_days)))
    lows = np.minimum(open_prices, close_prices) * (1 - np.abs(rng.normal(0, intra_vol, n_days)))

    # Ensure OHLC consistency
    highs = np.maximum(highs, np.maximum(open_prices, close_prices))
    lows = np.minimum(lows, np.minimum(open_prices, close_prices))

    # Generate volume (correlated with volatility)
    base_volume = 50_000_000 if symbol in ("SPY", "QQQ") else 20_000_000
    vol_multiplier = 1 + 2 * np.abs(returns / daily_vol)
    volume = (base_volume * vol_multiplier * rng.lognormal(0, 0.3, n_days)).astype(int)

    df = pd.DataFrame(
        {
            "Open": open_prices,
            "High": highs,
            "Low": lows,
            "Close": close_prices,
            "Volume": volume,
        },
        index=all_days,
    )
    df.index.name = "Date"

    return df


class SampleDataProvider(MarketDataProvider):
    """Market data provider using built-in synthetic data.

    Generates realistic synthetic market data based on asset-specific
    parameters. Useful for demo, testing, and offline development.

    Data is regenerated each time (seeded by symbol for consistency).
    """

    def __init__(self, seed: int = 42) -> None:
        self._seed = seed

    def get_historical_prices(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        interval: str = "1d",
    ) -> pd.DataFrame:
        """Generate synthetic OHLCV data for demonstration.

        Args:
            symbol: Asset symbol.
            start_date: Start of data range.
            end_date: End of data range.
            interval: Ignored (always daily).

        Returns:
            DataFrame with OHLCV columns.
        """
        # Use symbol hash as seed modifier for reproducibility
        symbol_seed = self._seed + hash(symbol) % 10000
        df = _generate_ohlcv(symbol, start_date, end_date, seed=symbol_seed)

        logger.info(
            "Generated %d rows of sample data for %s (%s to %s)",
            len(df),
            symbol,
            start_date,
            end_date,
        )
        return df

    def get_current_price(self, symbol: str) -> float:
        """Return latest generated close price as current price."""
        today = date.today()
        start = today - timedelta(days=7)
        df = self.get_historical_prices(symbol, start, today)
        return float(df["Close"].iloc[-1])

    def get_available_symbols(self, search: str = "") -> list[dict]:
        """Return list of available sample assets."""
        results = []
        for sym, params in SAMPLE_ASSETS.items():
            if (
                search
                and search.upper() not in sym
                and search.upper() not in params["name"].upper()
            ):
                continue
            results.append(
                {
                    "symbol": sym,
                    "name": params["name"],
                    "sector": params["sector"],
                }
            )
        return results

    def is_available(self) -> bool:
        """Sample data is always available."""
        return True

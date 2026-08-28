"""Tests for the sample data provider."""

from __future__ import annotations

from datetime import date

import pandas as pd
import pytest

from aurelius.providers.sample import SampleDataProvider, SAMPLE_ASSETS


class TestSampleDataProvider:
    """Sample data provider tests."""

    def test_basic_generation(self):
        provider = SampleDataProvider()
        df = provider.get_historical_prices("AAPL", date(2023, 1, 1), date(2023, 12, 31))
        assert not df.empty
        assert len(df) > 200  # ~252 trading days
        assert list(df.columns) == ["Open", "High", "Low", "Close", "Volume"]

    def test_ohlc_consistency(self):
        """High should be >= Open and Close, Low should be <= Open and Close."""
        provider = SampleDataProvider()
        df = provider.get_historical_prices("AAPL", date(2023, 1, 1), date(2023, 12, 31))
        assert (df["High"] >= df["Open"]).all()
        assert (df["High"] >= df["Close"]).all()
        assert (df["Low"] <= df["Open"]).all()
        assert (df["Low"] <= df["Close"]).all()

    def test_positive_prices(self):
        """All prices should be positive."""
        provider = SampleDataProvider()
        df = provider.get_historical_prices("AAPL", date(2023, 1, 1), date(2023, 12, 31))
        assert (df["Close"] > 0).all()
        assert (df["Open"] > 0).all()

    def test_positive_volume(self):
        """Volume should be positive."""
        provider = SampleDataProvider()
        df = provider.get_historical_prices("AAPL", date(2023, 1, 1), date(2023, 12, 31))
        assert (df["Volume"] > 0).all()

    def test_reproducibility(self):
        """Same inputs should produce same outputs."""
        provider = SampleDataProvider(seed=42)
        df1 = provider.get_historical_prices("AAPL", date(2023, 1, 1), date(2023, 6, 30))
        df2 = provider.get_historical_prices("AAPL", date(2023, 1, 1), date(2023, 6, 30))
        pd.testing.assert_frame_equal(df1, df2)

    def test_different_symbols_different_data(self):
        """Different symbols should produce different price series."""
        provider = SampleDataProvider()
        aapl = provider.get_historical_prices("AAPL", date(2023, 1, 1), date(2023, 6, 30))
        msft = provider.get_historical_prices("MSFT", date(2023, 1, 1), date(2023, 6, 30))
        assert not aapl["Close"].equals(msft["Close"])

    def test_current_price(self):
        provider = SampleDataProvider()
        price = provider.get_current_price("AAPL")
        assert price > 0

    def test_available_symbols(self):
        provider = SampleDataProvider()
        symbols = provider.get_available_symbols()
        assert len(symbols) > 0
        assert all("symbol" in s for s in symbols)

    def test_available_symbols_search(self):
        provider = SampleDataProvider()
        symbols = provider.get_available_symbols("AAPL")
        assert any(s["symbol"] == "AAPL" for s in symbols)

    def test_is_available(self):
        provider = SampleDataProvider()
        assert provider.is_available()

    def test_all_sample_assets(self):
        """All sample assets should generate valid data."""
        provider = SampleDataProvider()
        for symbol in SAMPLE_ASSETS:
            df = provider.get_historical_prices(symbol, date(2023, 1, 1), date(2023, 6, 30))
            assert not df.empty, f"Empty data for {symbol}"
            assert (df["Close"] > 0).all(), f"Non-positive prices for {symbol}"

    def test_empty_date_range(self):
        """Empty date range should return empty DataFrame."""
        provider = SampleDataProvider()
        df = provider.get_historical_prices(
            "AAPL", date(2023, 12, 31), date(2023, 12, 31)
        )
        assert df.empty

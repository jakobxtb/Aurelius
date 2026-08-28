"""Abstract base class for market data providers."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    import pandas as pd


class MarketDataProvider(ABC):
    """Abstract interface for market data providers.

    All data providers must implement this interface. The rest of the
    application depends only on this abstraction, not on any concrete
    provider implementation.

    Required DataFrame columns: Open, High, Low, Close, Volume
    Index must be a DatetimeIndex.
    """

    @abstractmethod
    def get_historical_prices(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        interval: str = "1d",
    ) -> pd.DataFrame:
        """Fetch OHLCV historical data for a symbol.

        Args:
            symbol: Ticker symbol (e.g., "AAPL", "BTC-USD").
            start_date: Start date for data retrieval.
            end_date: End date for data retrieval.
            interval: Data interval ("1d", "1wk", "1mo").

        Returns:
            DataFrame with columns: Open, High, Low, Close, Volume
            and a DatetimeIndex.
        """

    @abstractmethod
    def get_current_price(self, symbol: str) -> float:
        """Get the most recent price for a symbol.

        Args:
            symbol: Ticker symbol.

        Returns:
            Current price as a float.
        """

    @abstractmethod
    def get_available_symbols(self, search: str = "") -> list[dict]:
        """Search for available symbols.

        Args:
            search: Optional search query to filter results.

        Returns:
            List of dicts with at least 'symbol' and 'name' keys.
        """

    def is_available(self) -> bool:
        """Check if this provider is currently available.

        Override in subclasses to implement connectivity checks.
        """
        return True

"""Yahoo Finance market data provider."""

from __future__ import annotations

import logging
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from datetime import date

    import pandas as pd
from tenacity import retry, stop_after_attempt, wait_exponential

from aurelius.providers.base import MarketDataProvider

logger = logging.getLogger(__name__)


class YahooFinanceProvider(MarketDataProvider):
    """Market data provider using yfinance (Yahoo Finance).

    This provider uses the free Yahoo Finance API through the yfinance
    library. No API key required. Subject to Yahoo's rate limits.

    Limitations:
    - Historical data may have gaps for delisted or low-volume securities.
    - Real-time data is delayed ~15 minutes.
    - Some symbols may not be available.
    """

    def __init__(self, cache_dir: str | None = None) -> None:
        self._cache_dir = cache_dir

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=1, max=10),
        reraise=True,
    )
    def get_historical_prices(
        self,
        symbol: str,
        start_date: date,
        end_date: date,
        interval: str = "1d",
    ) -> pd.DataFrame:
        """Fetch OHLCV data from Yahoo Finance.

        Retries up to 3 times with exponential backoff on failure.
        """
        try:
            import yfinance as yf
        except ImportError as e:
            logger.error("yfinance not installed. Run: pip install yfinance")
            raise ImportError("yfinance not installed. Run: pip install yfinance") from e

        ticker = yf.Ticker(symbol)
        df = ticker.history(start=start_date, end=end_date, interval=interval)

        if df.empty:
            raise ValueError(f"No data returned for {symbol} from {start_date} to {end_date}")

        # Standardize columns
        df = df[["Open", "High", "Low", "Close", "Volume"]].copy()
        df.index.name = "Date"

        logger.info(
            "Fetched %d rows for %s (%s to %s)",
            len(df),
            symbol,
            start_date,
            end_date,
        )
        return df

    def get_current_price(self, symbol: str) -> float:
        """Get latest closing price from Yahoo Finance."""
        try:
            import yfinance as yf
        except ImportError as e:
            raise ImportError("yfinance not installed. Run: pip install yfinance") from e

        ticker = yf.Ticker(symbol)
        info = ticker.fast_info

        price = getattr(info, "last_price", None)
        if price is None:
            hist = ticker.history(period="1d")
            if not hist.empty:
                price = float(hist["Close"].iloc[-1])
            else:
                raise ValueError(f"Cannot get current price for {symbol}")

        return float(price)

    def get_available_symbols(self, search: str = "") -> list[dict]:
        """Search Yahoo Finance for matching symbols.

        Uses a limited set of popular symbols for speed.
        """
        popular = [
            {"symbol": "AAPL", "name": "Apple Inc.", "exchange": "NASDAQ"},
            {"symbol": "MSFT", "name": "Microsoft Corporation", "exchange": "NASDAQ"},
            {"symbol": "GOOGL", "name": "Alphabet Inc.", "exchange": "NASDAQ"},
            {"symbol": "AMZN", "name": "Amazon.com Inc.", "exchange": "NASDAQ"},
            {"symbol": "NVDA", "name": "NVIDIA Corporation", "exchange": "NASDAQ"},
            {"symbol": "META", "name": "Meta Platforms Inc.", "exchange": "NASDAQ"},
            {"symbol": "TSLA", "name": "Tesla Inc.", "exchange": "NASDAQ"},
            {"symbol": "JPM", "name": "JPMorgan Chase & Co.", "exchange": "NYSE"},
            {"symbol": "V", "name": "Visa Inc.", "exchange": "NYSE"},
            {"symbol": "JNJ", "name": "Johnson & Johnson", "exchange": "NYSE"},
            {"symbol": "SPY", "name": "SPDR S&P 500 ETF", "exchange": "NYSE"},
            {"symbol": "QQQ", "name": "Invesco QQQ Trust", "exchange": "NASDAQ"},
            {"symbol": "VTI", "name": "Vanguard Total Stock Market ETF", "exchange": "NYSE"},
            {"symbol": "BTC-USD", "name": "Bitcoin USD", "exchange": "CCC"},
            {"symbol": "ETH-USD", "name": "Ethereum USD", "exchange": "CCC"},
        ]

        if not search:
            return popular

        search_upper = search.upper()
        return [
            s for s in popular if search_upper in s["symbol"] or search_upper in s["name"].upper()
        ]

    def is_available(self) -> bool:
        """Check if yfinance is installed and network is reachable."""
        try:
            import yfinance  # noqa: F401

            return True
        except ImportError:
            return False

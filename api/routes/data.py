"""Market data API routes."""

from __future__ import annotations

from datetime import date, timedelta
import logging

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from aurelius.providers.sample import SampleDataProvider
from aurelius.providers.yahoo import YahooFinanceProvider

logger = logging.getLogger(__name__)
router = APIRouter()

sample_provider = SampleDataProvider()
yahoo_provider = YahooFinanceProvider()


class OHLCVResponse(BaseModel):
    symbol: str
    data: list[dict]
    count: int


class SymbolSearchResult(BaseModel):
    symbol: str
    name: str
    exchange: str = ""
    sector: str = ""


class CurrentPriceResponse(BaseModel):
    symbol: str
    price: float
    provider: str


def _get_provider(provider: str | None = None):
    """Get data provider by name."""
    if provider == "yahoo" and yahoo_provider.is_available():
        return yahoo_provider
    return sample_provider


@router.get("/symbols", response_model=list[SymbolSearchResult])
async def search_symbols(
    q: str = Query(default="", description="Search query"),
    provider: str = Query(default=None, description="Data provider: 'sample' or 'yahoo'"),
):
    """Search for available symbols."""
    p = _get_provider(provider)
    results = p.get_available_symbols(q)
    return results


@router.get("/prices/{symbol}", response_model=OHLCVResponse)
async def get_historical_prices(
    symbol: str,
    start_date: str = Query(
        default=None,
        description="Start date (YYYY-MM-DD). Default: 1 year ago.",
    ),
    end_date: str = Query(
        default=None,
        description="End date (YYYY-MM-DD). Default: today.",
    ),
    provider: str = Query(default=None, description="Data provider"),
):
    """Get historical OHLCV price data for a symbol."""
    p = _get_provider(provider)

    try:
        if end_date:
            end = date.fromisoformat(end_date)
        else:
            end = date.today()

        if start_date:
            start = date.fromisoformat(start_date)
        else:
            start = end - timedelta(days=365)

        df = p.get_historical_prices(symbol, start, end)

        # Convert to list of dicts
        records = df.reset_index()
        records["Date"] = records["Date"].astype(str)
        data = records.to_dict(orient="records")

        return OHLCVResponse(symbol=symbol, data=data, count=len(data))

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        logger.error("Error fetching prices for %s: %s", symbol, e)
        raise HTTPException(status_code=500, detail=f"Failed to fetch data: {e}")


@router.get("/price/{symbol}", response_model=CurrentPriceResponse)
async def get_current_price(
    symbol: str,
    provider: str = Query(default=None, description="Data provider"),
):
    """Get current price for a symbol."""
    p = _get_provider(provider)

    try:
        price = p.get_current_price(symbol)
        return CurrentPriceResponse(
            symbol=symbol,
            price=price,
            provider="sample" if isinstance(p, SampleDataProvider) else "yahoo",
        )
    except Exception as e:
        raise HTTPException(status_code=404, detail=f"Price not available for {symbol}: {e}")


@router.get("/provider/status")
async def provider_status():
    """Check availability of data providers."""
    return {
        "sample": {"available": True, "name": "Sample Data (synthetic)"},
        "yahoo": {
            "available": yahoo_provider.is_available(),
            "name": "Yahoo Finance",
        },
    }

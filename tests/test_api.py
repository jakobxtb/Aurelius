"""Tests for API routes."""

from __future__ import annotations

import pytest
from httpx import ASGITransport, AsyncClient

from aurelius.api.app import create_app


@pytest.fixture
def app():
    return create_app()


@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


class TestHealthEndpoints:
    """Health check tests."""

    @pytest.mark.asyncio
    async def test_health_check(self, client):
        response = await client.get("/health")
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "healthy"

    @pytest.mark.asyncio
    async def test_root(self, client):
        response = await client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "Aurelius" in data["name"]


class TestDataEndpoints:
    """Market data endpoint tests."""

    @pytest.mark.asyncio
    async def test_search_symbols(self, client):
        response = await client.get("/api/v1/data/symbols")
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data, list)
        assert len(data) > 0
        assert "symbol" in data[0]

    @pytest.mark.asyncio
    async def test_search_symbols_with_query(self, client):
        response = await client.get("/api/v1/data/symbols?q=AAPL")
        assert response.status_code == 200
        data = response.json()
        assert any(s["symbol"] == "AAPL" for s in data)

    @pytest.mark.asyncio
    async def test_get_historical_prices(self, client):
        response = await client.get(
            "/api/v1/data/prices/AAPL",
            params={"start_date": "2023-01-01", "end_date": "2023-06-30"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["symbol"] == "AAPL"
        assert data["count"] > 0
        assert "Open" in data["data"][0]
        assert "Close" in data["data"][0]

    @pytest.mark.asyncio
    async def test_get_current_price(self, client):
        response = await client.get("/api/v1/data/price/AAPL")
        assert response.status_code == 200
        data = response.json()
        assert data["price"] > 0

    @pytest.mark.asyncio
    async def test_provider_status(self, client):
        response = await client.get("/api/v1/data/provider/status")
        assert response.status_code == 200
        data = response.json()
        assert "sample" in data


class TestPortfolioEndpoints:
    """Portfolio endpoint tests."""

    @pytest.mark.asyncio
    async def test_analyze_portfolio(self, client):
        portfolio = {
            "name": "Test Portfolio",
            "positions": [
                {
                    "symbol": "AAPL",
                    "name": "Apple",
                    "quantity": 100,
                    "avg_cost_basis": 150,
                    "current_price": 160,
                },
                {
                    "symbol": "MSFT",
                    "name": "Microsoft",
                    "quantity": 50,
                    "avg_cost_basis": 300,
                    "current_price": 320,
                },
            ],
        }
        response = await client.post("/api/v1/portfolio/analyze", json=portfolio)
        assert response.status_code == 200
        data = response.json()
        assert data["num_positions"] == 2
        assert data["total_value"] > 0
        assert any(p["weight"] > 0 for p in data["positions"])

    @pytest.mark.asyncio
    async def test_analyze_empty_portfolio(self, client):
        portfolio = {"name": "Empty", "positions": []}
        response = await client.post("/api/v1/portfolio/analyze", json=portfolio)
        assert response.status_code == 200
        data = response.json()
        assert data["num_positions"] == 0

    @pytest.mark.asyncio
    async def test_allocation(self, client):
        portfolio = {
            "positions": [
                {"symbol": "AAPL", "quantity": 100, "avg_cost_basis": 150, "current_price": 160},
                {"symbol": "MSFT", "quantity": 50, "avg_cost_basis": 300, "current_price": 320},
            ],
        }
        response = await client.post("/api/v1/portfolio/allocation", json=portfolio)
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 2


class TestAnalyticsEndpoints:
    """Analytics endpoint tests."""

    @pytest.mark.asyncio
    async def test_metrics(self, client):
        request = {
            "symbols": ["AAPL", "MSFT"],
            "weights": [0.5, 0.5],
        }
        response = await client.post("/api/v1/analytics/metrics", json=request)
        assert response.status_code == 200
        data = response.json()
        assert isinstance(data["sharpe_ratio"], float)
        assert isinstance(data["max_drawdown"], float)

    @pytest.mark.asyncio
    async def test_risk_report(self, client):
        request = {
            "symbols": ["AAPL", "MSFT", "GOOGL"],
            "weights": [0.4, 0.3, 0.3],
        }
        response = await client.post("/api/v1/analytics/risk", json=request)
        assert response.status_code == 200
        data = response.json()
        assert data["historical_var_95"] > 0
        assert data["num_positions"] == 3


class TestBacktestEndpoints:
    """Backtest endpoint tests."""

    @pytest.mark.asyncio
    async def test_list_strategies(self, client):
        response = await client.get("/api/v1/backtest/strategies")
        assert response.status_code == 200
        data = response.json()
        assert len(data) >= 4
        names = [s["name"] for s in data]
        assert "buy-and-hold" in names
        assert "sma-cross" in names

    @pytest.mark.asyncio
    async def test_run_backtest(self, client):
        request = {
            "symbol": "AAPL",
            "strategy": "buy-and-hold",
            "start_date": "2023-01-01",
            "end_date": "2023-12-31",
            "initial_capital": 100_000,
        }
        response = await client.post("/api/v1/backtest/run", json=request)
        assert response.status_code == 200
        data = response.json()
        assert data["strategy"] == "buy-and-hold"
        assert data["total_trades"] == 1
        assert len(data["equity_curve"]) > 0

    @pytest.mark.asyncio
    async def test_run_backtest_unknown_strategy(self, client):
        request = {
            "symbol": "AAPL",
            "strategy": "nonexistent",
        }
        response = await client.post("/api/v1/backtest/run", json=request)
        assert response.status_code == 400

    @pytest.mark.asyncio
    async def test_compare_strategies(self, client):
        response = await client.get(
            "/api/v1/backtest/compare",
            params={
                "symbol": "AAPL",
                "strategies": "buy-and-hold,sma-cross",
                "start_date": "2023-01-01",
                "end_date": "2023-12-31",
            },
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data["results"]) == 2

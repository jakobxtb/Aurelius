# API Documentation

## Base URL

```
http://localhost:8000
```

Interactive documentation available at `/docs` (Swagger) and `/redoc` (ReDoc).

## Endpoints

### Health

#### `GET /health`
Health check endpoint.

```json
{
  "status": "healthy",
  "version": "1.0.0",
  "service": "Aurelius"
}
```

### Data

#### `GET /api/v1/data/symbols`
Search available symbols.

**Parameters:**
- `q` (string, optional) — Search query to filter results

#### `GET /api/v1/data/prices/{symbol}`
Get historical OHLCV data.

**Parameters:**
- `symbol` (path) — Ticker symbol
- `start_date` (string, optional) — Start date (YYYY-MM-DD), default: 1 year ago
- `end_date` (string, optional) — End date (YYYY-MM-DD), default: today
- `provider` (string, optional) — Data provider (`sample` or `yahoo`)

#### `GET /api/v1/data/price/{symbol}`
Get current price for a symbol.

#### `GET /api/v1/data/provider/status`
Check data provider availability.

### Portfolio

#### `POST /api/v1/portfolio/analyze`
Analyze portfolio positions.

**Request body:**
```json
{
  "name": "My Portfolio",
  "benchmark": "SPY",
  "positions": [
    {
      "symbol": "AAPL",
      "name": "Apple Inc.",
      "quantity": 100,
      "avg_cost_basis": 165.50,
      "current_price": 192.50,
      "asset_class": "equity",
      "sector": "Technology"
    }
  ]
}
```

#### `POST /api/v1/portfolio/allocation`
Get portfolio allocation breakdown.

### Analytics

#### `POST /api/v1/analytics/metrics`
Calculate portfolio performance metrics.

**Request body:**
```json
{
  "symbols": ["AAPL", "MSFT", "GOOGL"],
  "weights": [0.4, 0.3, 0.3],
  "start_date": "2023-01-01",
  "end_date": "2024-01-01",
  "risk_free_rate": 0.05,
  "benchmark": "SPY"
}
```

#### `POST /api/v1/analytics/risk`
Generate comprehensive risk report.

### Backtest

#### `GET /api/v1/backtest/strategies`
List available strategies.

#### `POST /api/v1/backtest/run`
Run a backtest.

**Request body:**
```json
{
  "symbol": "AAPL",
  "strategy": "sma-cross",
  "start_date": "2022-01-01",
  "end_date": "2024-01-01",
  "initial_capital": 100000,
  "commission": 0.001,
  "slippage": 0.0005,
  "params": {
    "fast_period": 20,
    "slow_period": 50
  }
}
```

#### `GET /api/v1/backtest/compare`
Compare multiple strategies on the same symbol.

**Parameters:**
- `symbol` (string) — Symbol to test
- `strategies` (string) — Comma-separated strategy names
- `start_date` (string, optional) — Start date
- `end_date` (string, optional) — End date

## Error Handling

All errors return JSON with a `detail` field:

```json
{
  "detail": "Error description"
}
```

Status codes:
- `400` — Bad request / validation error
- `404` — Resource not found
- `500` — Internal server error

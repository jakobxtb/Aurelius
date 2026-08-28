# Aurelius — Final Report

## Project status

Aurelius is a runnable open-source portfolio intelligence, risk analytics, and quantitative backtesting application. The repository contains the Python backend, FastAPI API, Next.js frontend, CLI, deterministic demo data provider, Yahoo Finance adapter, tests, Docker configuration, CI workflow, and documentation.

The working tree is maintained as a single repository with the intended GitHub remote:

`https://github.com/jakobxtb/Aurelius.git`

## Architecture

```text
Next.js + TypeScript frontend (:3000)
        ↓ HTTP/JSON
FastAPI application (:8000)
        ↓
Portfolio analytics / risk engine / backtesting engine
        ↓
Sample provider (offline) or Yahoo Finance provider
        ↓
Optional PostgreSQL configuration
```

## Implemented functionality

- Portfolio position valuation, weights, PnL, allocation, and exposure.
- Return, annualized return, volatility, Sharpe, Sortino, Calmar, drawdown, beta, alpha, tracking error, information ratio, skewness, and kurtosis metrics.
- Historical and parametric VaR, CVaR/expected shortfall, downside deviation, correlation matrices, and concentration metrics.
- Event-driven single-asset backtesting with capital limits, commission, slippage, positions, trade ledger, equity curve, drawdown, benchmark comparison, and performance statistics.
- Buy-and-hold, SMA crossover, RSI mean reversion, and volatility-sizing strategies.
- Deterministic offline sample OHLCV data for demo operation without credentials.
- Optional Yahoo Finance market data provider with retry handling.
- FastAPI routes for health, market data, portfolio analysis, analytics, risk, and backtests.
- CLI commands: `serve`, `strategies`, `backtest`, `risk`, and `analyze`.
- Next.js pages for dashboard, portfolio, risk, backtests, strategies, assets, trades, and settings.
- Docker Compose services for backend, frontend, and PostgreSQL.

## Verification results

| Check | Result |
|---|---|
| Backend test suite | **87 passed** |
| Ruff lint | **Passed** |
| Ruff format check | **Passed** |
| Frontend TypeScript check | **Passed** |
| Frontend production build | **Passed; 9 routes generated** |
| CLI `--help` / `--version` | **Passed** |
| CLI strategies | **Passed; 4 strategies listed** |
| CLI backtest | **Passed** |
| CLI risk | **Passed** |
| CLI analyze | **Passed** |
| FastAPI startup | **Passed** |
| `/health` | **Passed** |
| OpenAPI schema | **Passed; 14 paths registered** |
| Data API endpoint | **Passed** |
| Strategy API endpoint | **Passed** |
| Docker runtime | **Not executed: Docker is not installed in the verification environment** |

## Exact local startup

```bash
cd Aurelius
./scripts/start.sh
```

Manual startup:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
aurelius serve
```

In another terminal:

```bash
cd frontend
npm install
npm run dev
```

## URLs

- Web interface: `http://localhost:3000`
- API: `http://localhost:8000`
- Swagger: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health: `http://localhost:8000/health`

## Docker

```bash
docker compose up --build -d
docker compose logs -f
docker compose down
```

Docker configuration was reviewed but not runtime-tested because the Docker CLI was unavailable.

## Known limitations

1. Built-in strategies are primarily long-only.
2. Backtesting currently operates on one asset at a time and daily OHLCV data.
3. PostgreSQL persistence is configured but complete portfolio CRUD storage is not yet implemented.
4. Yahoo Finance depends on network availability, upstream behavior, and rate limits.
5. The frontend has no dedicated browser automation test suite yet.

## Recommended next steps

- Add persistent portfolio and trade repositories with migrations.
- Add multi-asset portfolio backtesting and rebalancing.
- Add browser-level frontend tests.
- Add a production reverse proxy and deployment manifests.
- Add walk-forward testing and parameter sensitivity analysis.

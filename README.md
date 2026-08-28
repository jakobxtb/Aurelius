<p align="center">
  <img src="docs/banner.svg" alt="Aurelius" width="100%" />
</p>

<h3 align="center">Institutional-grade portfolio intelligence, risk analytics and backtesting — built for developers and serious investors.</h3>

<p align="center">
  <a href="https://github.com/jakobxtb/Aurelius/actions"><img src="https://github.com/jakobxtb/Aurelius/actions/workflows/ci.yml/badge.svg" alt="CI" /></a>
  <a href="https://github.com/jakobxtb/Aurelius/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue.svg" alt="License" /></a>
  <img src="https://img.shields.io/badge/python-3.11%2B-blue" alt="Python" />
  <img src="https://img.shields.io/badge/typescript-5-blue" alt="TypeScript" />
  <img src="https://img.shields.io/badge/next.js-14-black" alt="Next.js" />
  <img src="https://img.shields.io/badge/fastapi-0.104%2B-green" alt="FastAPI" />
</p>

---

## Overview

**Aurelius** is an open-source portfolio analytics, risk management, and quantitative backtesting platform. It provides a professional-grade web interface, REST API, and CLI for analyzing portfolios, calculating risk metrics, and running strategy backtests.

Built with Python (FastAPI) on the backend and Next.js + TypeScript on the frontend. Works out of the box with synthetic sample data — no paid APIs required.

> **Disclaimer:** Aurelius is an analytics and research tool. It does not predict markets, guarantee returns, or provide financial advice. Use at your own discretion.

---

## Features

### Portfolio Analytics
- Portfolio position tracking and analysis
- Allocation breakdown with sector and asset class grouping
- PnL calculation (realized and unrealized)
- Position weight computation
- Benchmark comparison

### Risk Engine
- **Value at Risk (VaR)** — Historical and Parametric methods
- **Conditional VaR (CVaR)** / Expected Shortfall
- Sharpe ratio, Sortino ratio, Calmar ratio
- Maximum drawdown and drawdown duration
- Rolling and annualized volatility
- Downside deviation
- Beta and alpha (CAPM)
- Correlation matrix with eigenvalue decomposition
- Portfolio concentration (HHI, effective positions, top-N concentration)
- Skewness and kurtosis

### Backtesting Engine
- Event-driven simulation with commission and slippage modeling
- Equity curve generation
- Trade ledger with full execution details
- Position tracking (long positions)
- Configurable starting capital, commission, slippage
- Strategy interface for extensibility

### Built-in Strategies
| Strategy | Description |
|---|---|
| **Buy & Hold** | Invests 100% on day 1, holds until end |
| **SMA Crossover** | Golden/death cross signals via configurable SMAs |
| **RSI Mean Reversion** | Buys oversold, sells overbought conditions |
| **Volatility Sizing** | Risk-parity position sizing targeting constant volatility |

### Web Interface
- Professional dark-mode fintech dashboard
- Interactive charts (equity curves, drawdowns, allocation pie charts)
- Correlation heatmap
- 8 fully functional pages
- Responsive design

### CLI
- Run backtests directly from terminal
- Portfolio risk analysis
- Asset analysis
- Strategy listing
- JSON output mode for scripting

---

## Architecture

```mermaid
graph TB
    subgraph Frontend["Frontend (Next.js + TypeScript)"]
        Dashboard["Dashboard"]
        Portfolio["Portfolio"]
        Risk["Risk Analysis"]
        Backtests["Backtests"]
        Strategies["Strategies"]
        Assets["Assets"]
        Trades["Trade Log"]
        Settings["Settings"]
    end

    subgraph API["API Layer (FastAPI)"]
        Health["Health"]
        DataAPI["Data Routes"]
        PortfolioAPI["Portfolio Routes"]
        AnalyticsAPI["Analytics Routes"]
        BacktestAPI["Backtest Routes"]
    end

    subgraph Core["Core Engine"]
        PortfolioCalc["Portfolio Calculator"]
        RiskAnalyzer["Risk Analyzer"]
        BacktestEngine["Backtest Engine"]
        Strategies["Strategy Engine"]
    end

    subgraph Providers["Data Providers"]
        SampleProvider["Sample Data (synthetic)"]
        YahooProvider["Yahoo Finance (free)"]
    end

    subgraph Database["Database (optional)"]
        PostgreSQL["PostgreSQL"]
    end

    Frontend --> API
    API --> Core
    Core --> Providers
    API --> Database
```

---

## Requirements

| Requirement | Version |
|---|---|
| Python | 3.11 or later |
| Node.js | 18 or later |
| npm | 9+ |
| PostgreSQL | 15+ (optional — only needed for persistent storage) |
| Docker | 24+ (optional — for containerized deployment) |

---

## Quick Start

The fastest way to get Aurelius running:

```bash
# Clone the repository
git clone https://github.com/jakobxtb/Aurelius.git
cd Aurelius

# Option A: Using the startup script (recommended)
./scripts/start.sh

# Option B: Manual setup
# Backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

# Start backend (in one terminal)
aurelius serve

# Frontend (in another terminal)
cd frontend
npm install
npm run dev
```

Then open:

| Service | URL |
|---|---|
| **Web Interface** | http://localhost:3000 |
| **API** | http://localhost:8000 |
| **API Documentation** | http://localhost:8000/docs |
| **API ReDoc** | http://localhost:8000/redoc |

---

## Local Development

### Backend

```bash
# Create virtual environment
python3.11 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install -e ".[dev]"

# Start API server with auto-reload
aurelius serve --reload

# Or directly with uvicorn
uvicorn aurelius.api.app:create_app --factory --host 0.0.0.0 --port 8000 --reload
```

### Frontend

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev

# Build for production
npm run build

# Type checking
npm run type-check
```

---

## Web Interface

The web interface is built with Next.js and provides a professional dark-mode fintech dashboard.

### Pages

| Page | URL | Description |
|---|---|---|
| **Dashboard** | `/` | Portfolio overview with key metrics, equity curve, allocation chart |
| **Portfolio** | `/portfolio` | Holdings table, P&L analysis, correlation matrix |
| **Risk Analysis** | `/risk` | VaR, CVaR, volatility, concentration metrics |
| **Backtests** | `/backtests` | Run and configure strategy backtests with interactive charts |
| **Strategies** | `/strategies` | Strategy documentation and custom strategy guide |
| **Assets** | `/assets` | Browse individual assets with price history |
| **Trade Log** | `/trades` | Detailed trade execution history |
| **Settings** | `/settings` | Application configuration |

All pages display loading states, error states, and empty states appropriately.

---

## API

### Starting the API

```bash
aurelius serve              # Start on port 8000
aurelius serve --port 9000  # Custom port
aurelius serve --reload     # Auto-reload on code changes
```

### API Endpoints

| Method | Path | Description |
|---|---|---|
| GET | `/health` | Health check |
| GET | `/` | API information |
| GET | `/api/v1/data/symbols` | Search available symbols |
| GET | `/api/v1/data/prices/{symbol}` | Historical OHLCV data |
| GET | `/api/v1/data/price/{symbol}` | Current price |
| GET | `/api/v1/data/provider/status` | Provider availability |
| POST | `/api/v1/portfolio/analyze` | Analyze portfolio positions |
| POST | `/api/v1/portfolio/allocation` | Get allocation breakdown |
| POST | `/api/v1/analytics/metrics` | Calculate performance metrics |
| POST | `/api/v1/analytics/risk` | Full risk report |
| GET | `/api/v1/analytics/var` | Value at Risk calculation |
| GET | `/api/v1/backtest/strategies` | List available strategies |
| POST | `/api/v1/backtest/run` | Run a backtest |
| GET | `/api/v1/backtest/compare` | Compare multiple strategies |

### Example API Calls

**Analyze a portfolio:**
```bash
curl -X POST http://localhost:8000/api/v1/portfolio/analyze \
  -H "Content-Type: application/json" \
  -d '{
    "name": "My Portfolio",
    "positions": [
      {"symbol": "AAPL", "quantity": 100, "avg_cost_basis": 150, "current_price": 190},
      {"symbol": "MSFT", "quantity": 50, "avg_cost_basis": 300, "current_price": 380}
    ]
  }'
```

**Run a backtest:**
```bash
curl -X POST http://localhost:8000/api/v1/backtest/run \
  -H "Content-Type: application/json" \
  -d '{
    "symbol": "AAPL",
    "strategy": "sma-cross",
    "start_date": "2022-01-01",
    "end_date": "2024-01-01",
    "initial_capital": 100000
  }'
```

**Calculate risk metrics:**
```bash
curl -X POST http://localhost:8000/api/v1/analytics/risk \
  -H "Content-Type: application/json" \
  -d '{
    "symbols": ["AAPL", "MSFT", "GOOGL"],
    "weights": [0.4, 0.3, 0.3]
  }'
```

---

## CLI

### Global Commands

```bash
aurelius --version          # Show version
aurelius --help             # Show help
```

### `aurelius backtest`

Run a backtest with any available strategy.

```bash
aurelius backtest --strategy sma-cross --symbol AAPL
```

| Flag | Default | Description |
|---|---|---|
| `--strategy, -s` | `buy-and-hold` | Strategy name |
| `--symbol` | `AAPL` | Asset symbol |
| `--start` | 1 year ago | Start date (YYYY-MM-DD) |
| `--end` | today | End date (YYYY-MM-DD) |
| `--capital` | `100000` | Starting capital |
| `--commission` | `0.001` | Commission rate (0.1%) |
| `--slippage` | `0.0005` | Slippage rate (0.05%) |
| `--benchmark` | `SPY` | Benchmark symbol |
| `--json-output` | false | Output as JSON |
| `--fast-period` | `20` | Fast SMA period (sma-cross) |
| `--slow-period` | `50` | Slow SMA period (sma-cross) |
| `--rsi-period` | `14` | RSI period (rsi-reversion) |
| `--oversold` | `30` | RSI oversold level |
| `--overbought` | `70` | RSI overbought level |

**Example — RSI mean reversion backtest:**
```bash
aurelius backtest \
  --strategy rsi-reversion \
  --symbol MSFT \
  --start 2023-01-01 \
  --end 2023-12-31 \
  --capital 50000 \
  --json-output
```

### `aurelius risk`

Analyze portfolio risk metrics.

```bash
aurelius risk --symbols AAPL,MSFT,GOOGL
```

| Flag | Default | Description |
|---|---|---|
| `--symbols, -s` | `AAPL,MSFT,GOOGL` | Comma-separated symbols |
| `--start` | 1 year ago | Start date |
| `--end` | today | End date |
| `--risk-free-rate` | `0.05` | Risk-free rate |
| `--json-output` | false | Output as JSON |

### `aurelius analyze`

Analyze an individual asset.

```bash
aurelius analyze --symbol NVDA
```

| Flag | Default | Description |
|---|---|---|
| `--symbol, -s` | `AAPL` | Asset symbol |
| `--start` | 1 year ago | Start date |
| `--end` | today | End date |
| `--json-output` | false | Output as JSON |

### `aurelius strategies`

List all available strategies.

```bash
aurelius strategies
```

### `aurelius serve`

Start the API server.

```bash
aurelius serve               # Default: 0.0.0.0:8000
aurelius serve --port 9000   # Custom port
aurelius serve --reload      # Auto-reload
```

---

## Portfolio Analytics

### Computed Metrics

| Metric | Formula / Method |
|---|---|
| **Total Return** | `(1+r₁)(1+r₂)...(1+rₙ) - 1` |
| **Annualized Return** | `(1 + total_return)^(252/n) - 1` |
| **Sharpe Ratio** | `√252 × mean(excess_returns) / std(excess_returns)` |
| **Sortino Ratio** | `√252 × mean(excess_returns) / downside_deviation` |
| **Max Drawdown** | `min((wealth - peak) / peak)` |
| **Calmar Ratio** | `annualized_return / abs(max_drawdown)` |
| **Beta** | `Cov(Rp, Rb) / Var(Rb)` |
| **Alpha** | `Rp - Rf - β × (Rb - Rf)` (annualized) |
| **Treynor Ratio** | `(Rp - Rf) / β` |
| **Information Ratio** | `√252 × mean(active_returns) / std(active_returns)` |
| **Tracking Error** | `√252 × std(portfolio - benchmark)` |
| **Skewness** | Sample skewness of return distribution |
| **Kurtosis** | Excess kurtosis of return distribution |

**Assumptions:**
- Annualization factor: 252 trading days
- Returns are arithmetic percentage changes
- Risk-free rate is applied daily as `rate / 252`

---

## Risk Engine

### Value at Risk (VaR)

**Historical VaR:**
- Empirical quantile of the return distribution
- No distributional assumptions
- VaR₉₅ = negative of 5th percentile of returns

**Parametric VaR:**
- Assumes normally distributed returns
- Uses z-score from standard normal distribution
- Multi-day scaling: `VaR × √(holding_period)`

**Conditional VaR (CVaR / Expected Shortfall):**
- Mean of returns below the VaR threshold
- Represents expected loss in the worst scenarios

### Concentration Metrics

| Metric | Description |
|---|---|
| **HHI** | Herfindahl-Hirschman Index = Σ(wᵢ²). Range: 0 (diversified) to 1 (concentrated) |
| **Effective Positions** | 1 / HHI. The equivalent number of equal-weight positions |
| **Max Position Weight** | Weight of the largest single position |
| **Top-3 Concentration** | Sum of the three largest position weights |

### Volatility Metrics

| Metric | Method |
|---|---|
| **Historical Volatility** | `√252 × std(daily_returns)` |
| **Rolling Volatility** | Rolling 21-day window of annualized volatility |
| **Downside Deviation** | `√252 × √(mean(negative_returns²))` |

### Edge Cases Handled
- Empty return series → returns zero metrics
- Insufficient data (< 10 observations) → returns zero VaR
- Single observation → returns zero metrics
- Constant returns (zero volatility) → returns valid Sharpe/Sortino
- All negative returns → returns valid downside deviation

---

## Backtesting

### Engine Architecture

```
Strategy → Signal Generation → Order Execution → Portfolio Accounting → Results
```

1. **Strategy** generates Buy/Sell/Hold signals per bar
2. **Order Execution** applies slippage and commission
3. **Portfolio Accounting** tracks cash, positions, and equity
4. **Results** calculate performance metrics from equity curve

### Built-in Strategies

#### Buy & Hold
- **Signal:** Buy on bar 0, hold forever
- **Use case:** Baseline benchmark for active strategies
- **Parameters:** None

#### SMA Crossover
- **Signal:** Golden cross (fast SMA > slow SMA) → BUY. Death cross → SELL
- **Parameters:** `fast_period` (default: 20), `slow_period` (default: 50)
- **Use case:** Trend-following

#### RSI Mean Reversion
- **Signal:** RSI crosses above oversold → BUY. RSI crosses above overbought → SELL
- **Parameters:** `rsi_period` (default: 14), `oversold` (default: 30), `overbought` (default: 70)
- **Use case:** Mean-reversion in range-bound markets

#### Volatility Sizing
- **Signal:** Adjusts position size to target constant portfolio volatility
- **Parameters:** `lookback` (default: 20), `target_vol` (default: 0.15), `max_leverage` (default: 1.0)
- **Use case:** Risk parity / volatility targeting

### Writing Custom Strategies

```python
from aurelius.backtesting.engine import BacktestStrategy, Order, Position
from aurelius.models.backtest import SignalType

class MyStrategy(BacktestStrategy):
    name = "my-strategy"
    description = "My custom strategy"

    def initialize(self, data):
        """Pre-compute indicators here."""
        self.sma = data["Close"].rolling(20).mean()

    def generate_signals(self, data, idx, position, equity):
        """Return an Order or None."""
        if idx < 1:
            return None
        price = data["Close"].iloc[idx]
        if price > self.sma.iloc[idx] and position.is_flat:
            qty = self.position_size(price, equity)
            return Order(
                signal=SignalType.BUY,
                symbol="",
                quantity=qty,
                price=price,
                reason="Price above SMA",
            )
        return None
```

Register it in `aurelius/backtesting/strategies/__init__.py`:

```python
from my_strategies import MyStrategy

STRATEGY_REGISTRY["my-strategy"] = MyStrategy
```

---

## Market Data

### Data Provider Abstraction

All data access goes through the `MarketDataProvider` abstract interface:

```python
from aurelius.providers.base import MarketDataProvider

class MyProvider(MarketDataProvider):
    def get_historical_prices(self, symbol, start_date, end_date, interval="1d"):
        ...
    def get_current_price(self, symbol):
        ...
    def get_available_symbols(self, search=""):
        ...
```

### Available Providers

| Provider | Type | API Key Required | Data Quality |
|---|---|---|---|
| **SampleDataProvider** | Synthetic (GBM) | No | Realistic synthetic data |
| **YahooFinanceProvider** | Live market data | No (free) | Real historical data, delayed |

**SampleDataProvider** — Default provider. Generates realistic synthetic OHLCV data using geometric Brownian motion with volatility clustering. Pre-configured assets include AAPL, MSFT, GOOGL, AMZN, NVDA, JPM, JNJ, SPY, BTC-USD, GLD.

**YahooFinanceProvider** — Uses `yfinance` for free Yahoo Finance data. No API key required. Subject to rate limits and 15-minute delay on real-time data.

The application always starts with the sample provider. Yahoo Finance is available as an optional upgrade.

---

## Configuration

### Environment Variables

| Variable | Required | Default | Description |
|---|---|---|---|
| `APP_NAME` | No | `Aurelius` | Application name |
| `APP_VERSION` | No | `1.0.0` | Application version |
| `DEBUG` | No | `false` | Enable debug mode |
| `LOG_LEVEL` | No | `INFO` | Logging level |
| `DATABASE_URL` | No | `postgresql+asyncpg://aurelius:aurelius@localhost:5432/aurelius` | PostgreSQL connection string |
| `DATABASE_ECHO` | No | `false` | Enable SQL logging |
| `API_HOST` | No | `0.0.0.0` | API listen host |
| `API_PORT` | No | `8000` | API listen port |
| `CORS_ORIGINS` | No | `["http://localhost:3000"]` | Allowed CORS origins |
| `SECRET_KEY` | Yes (prod) | `change-me-in-production` | Application secret key |
| `RATE_LIMIT_PER_MINUTE` | No | `60` | API rate limit |
| `DEFAULT_DATA_PROVIDER` | No | `sample` | Default data provider |
| `DEFAULT_STARTING_CAPITAL` | No | `100000` | Default backtest capital |
| `DEFAULT_COMMISSION` | No | `0.001` | Default commission rate |
| `DEFAULT_SLIPPAGE` | No | `0.0005` | Default slippage rate |
| `NEXT_PUBLIC_API_URL` | No | `http://localhost:8000/api/v1` | Frontend API base URL |

### .env Example

```bash
# Copy .env.example to .env
cp .env.example .env

# Minimal .env for local development (no changes needed for demo mode)
# Only set DATABASE_URL if using PostgreSQL
# DATABASE_URL=postgresql+asyncpg://aurelius:aurelius@localhost:5432/aurelius
```

---

## Docker

### Full Stack (Backend + Frontend + Database)

```bash
# Build and start all services
docker compose up --build

# Start in background
docker compose up --build -d

# View logs
docker compose logs -f

# Stop all services
docker compose down

# Reset database (destroys data)
docker compose down -v
```

### Backend Only

```bash
docker build -f Dockerfile.backend -t aurelius-backend .
docker run -p 8000:8000 aurelius-backend
```

### Docker Services

| Service | Port | Description |
|---|---|---|
| `backend` | 8000 | FastAPI application server |
| `frontend` | 3000 | Next.js web interface |
| `database` | 5432 | PostgreSQL (optional) |

All services include health checks.

---

## Testing

### Running Tests

```bash
# Activate virtual environment first
source .venv/bin/activate

# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_risk.py -v

# Run with coverage
pytest --cov=aurelius --cov-report=term-missing

# Run tests matching a keyword
pytest -k "var" -v
```

### Test Coverage

| Module | Tests | Coverage |
|---|---|---|
| Risk Engine | 21 tests | VaR, CVaR, volatility, beta, correlation, concentration |
| Backtesting | 16 tests | Engine, strategies, positions, results |
| Portfolio | 15 tests | Models, calculator, allocations, position sizing |
| API Routes | 16 tests | All endpoints (health, data, portfolio, analytics, backtest) |
| Sample Data | 12 tests | Provider, generation, reproducibility |

### Linting

```bash
# Python linting
ruff check aurelius/ tests/

# Python formatting
ruff format aurelius/ tests/

# TypeScript type checking
cd frontend && npm run type-check

# Frontend linting
cd frontend && npm run lint
```

---

## Project Structure

```
Aurelius/
├── aurelius/                   # Python backend package
│   ├── api/                    # FastAPI routes
│   │   ├── app.py              # Application factory
│   │   └── routes/             # Route handlers
│   │       ├── health.py       # Health check
│   │       ├── data.py         # Market data endpoints
│   │       ├── portfolio.py    # Portfolio analysis
│   │       ├── analytics.py    # Risk & performance metrics
│   │       └── backtest.py     # Backtest execution
│   ├── analytics/              # Analytics engines
│   │   ├── calculator.py       # Portfolio performance calculator
│   │   └── risk.py             # Risk analysis engine
│   ├── backtesting/            # Backtesting engine
│   │   ├── engine.py           # Core simulation engine
│   │   └── strategies/         # Built-in strategies
│   │       ├── buy_and_hold.py
│   │       ├── sma_crossover.py
│   │       ├── rsi_reversion.py
│   │       └── volatility_sizing.py
│   ├── cli/                    # Command-line interface
│   │   └── main.py
│   ├── models/                 # Pydantic domain models
│   │   ├── portfolio.py
│   │   ├── analytics.py
│   │   └── backtest.py
│   ├── providers/              # Data provider abstraction
│   │   ├── base.py             # Abstract interface
│   │   ├── sample.py           # Synthetic data provider
│   │   └── yahoo.py            # Yahoo Finance provider
│   ├── database/               # Database (optional)
│   │   └── __init__.py
│   └── config.py               # Configuration
├── frontend/                   # Next.js frontend
│   ├── src/
│   │   ├── app/                # Pages (App Router)
│   │   │   ├── page.tsx        # Dashboard
│   │   │   ├── portfolio/
│   │   │   ├── risk/
│   │   │   ├── backtests/
│   │   │   ├── strategies/
│   │   │   ├── assets/
│   │   │   ├── trades/
│   │   │   └── settings/
│   │   ├── components/         # Reusable UI components
│   │   └── lib/                # API client
│   ├── package.json
│   └── tailwind.config.ts
├── tests/                      # Test suite
├── docs/                       # Documentation
├── sample_data/                # Example data
├── scripts/                    # Utility scripts
├── .github/                    # GitHub Actions & templates
├── pyproject.toml              # Python project config
├── docker-compose.yml          # Docker stack
├── Dockerfile.backend          # Backend Dockerfile
├── Dockerfile.frontend         # Frontend Dockerfile
├── README.md                   # This file
├── CONTRIBUTING.md
├── SECURITY.md
├── CODE_OF_CONDUCT.md
├── LICENSE                     # MIT
└── .env.example
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'aurelius'"
```bash
pip install -e ".[dev]"
```

### "Port 8000 already in use"
```bash
# Find and kill the process
lsof -ti:8000 | xargs kill -9
# Or use a different port
aurelius serve --port 9000
```

### "Frontend can't connect to API"
Ensure the backend is running:
```bash
curl http://localhost:8000/health
```
If using a custom port, set the environment variable:
```bash
NEXT_PUBLIC_API_URL=http://localhost:9000/api/v1 npm run dev
```

### "Failed to initialize database"
PostgreSQL is **optional** for local development. The application works with synthetic sample data without any database. To use PostgreSQL:
```bash
# Start PostgreSQL via Docker
docker run -d --name aurelius-db -p 5432:5432 \
  -e POSTGRES_DB=aurelius \
  -e POSTGRES_USER=aurelius \
  -e POSTGRES_PASSWORD=aurelius \
  postgres:15-alpine
```

### "Frontend build fails"
```bash
cd frontend
rm -rf node_modules .next
npm install
npm run build
```

### Python version issues
Aurelius requires Python 3.11 or later:
```bash
python3.11 --version
# If using pyenv:
pyenv install 3.11
pyenv local 3.11
```

---

## Security

See [SECURITY.md](SECURITY.md) for responsible disclosure guidelines.

Key security measures:
- Input validation on all API endpoints
- CORS configuration restricted to known origins
- Rate limiting on API endpoints
- No secrets committed to repository
- Environment variables for sensitive configuration
- Non-root user in Docker containers

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/my-feature`)
3. Make your changes
4. Add tests for new functionality
5. Run the test suite (`pytest`)
6. Submit a pull request

---

## License

MIT License — see [LICENSE](LICENSE).

---

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/), [Next.js](https://nextjs.org/), [Recharts](https://recharts.org/), and [Tailwind CSS](https://tailwindcss.com/)
- Risk metrics follow standard quantitative finance methodology
- Sample data generated using geometric Brownian motion

---

<p align="center">
  <sub>Built with precision. Open-sourced with purpose.</sub>
</p>

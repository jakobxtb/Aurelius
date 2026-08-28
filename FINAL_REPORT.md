# Aurelius — Final Report

## Project Status

**Status:** ✅ Verified locally (Docker unavailable in this environment)  
**Version:** 1.0.0  
**License:** MIT  
**Repository:** https://github.com/jakobxtb/Aurelius

---

## What Was Built

Aurelius is a complete, production-quality open-source portfolio intelligence, risk analytics, and backtesting platform. It includes a Python backend (FastAPI), a modern web frontend (Next.js + TypeScript), a CLI tool, and Docker deployment configuration.

### Backend (Python)
- **31 source files** across 8 modules
- FastAPI REST API with 14 endpoints
- Portfolio analytics engine (13 performance metrics)
- Risk analysis engine (VaR, CVaR, volatility, correlation, concentration)
- Backtesting engine (event-driven, commission/slippage modeling)
- 4 built-in trading strategies
- CLI tool with 5 commands
- Sample data provider (synthetic OHLCV via GBM)
- Yahoo Finance data provider (free, no API key)
- Pydantic domain models
- PostgreSQL database support (optional)

### Frontend (Next.js + TypeScript)
- **9 pages** with full functionality
- Dashboard with equity curves, allocation charts, key metrics
- Portfolio page with holdings table, P&L, correlation matrix
- Risk analysis page with VaR, concentration, volatility
- Backtesting page with configurable parameters and interactive charts
- Strategy documentation page
- Asset browser with price history
- Trade log with full execution details
- Settings page
- Dark mode with professional fintech aesthetic
- Loading, error, and empty states on all pages

### CLI
- `aurelius backtest` — Run strategy backtests
- `aurelius risk` — Portfolio risk analysis
- `aurelius analyze` — Individual asset analysis
- `aurelius strategies` — List available strategies
- `aurelius serve` — Start API server

---

## Architecture

```
Frontend (Next.js:3000)
    ↓ HTTP/JSON
API Layer (FastAPI:8000)
    ↓
Domain Services
    ├── Portfolio Calculator
    ├── Risk Analyzer
    └── Backtesting Engine
    ↓
Data Providers
    ├── Sample Data (synthetic)
    └── Yahoo Finance (optional)
    ↓
Database (PostgreSQL — optional)
```

---

## Key Technologies

| Layer | Technology |
|---|---|
| Backend | Python 3.11+, FastAPI, Pandas, NumPy, SciPy |
| Frontend | Next.js 14, TypeScript, Tailwind CSS, Recharts |
| CLI | Click, Rich |
| Database | PostgreSQL 15 (optional), SQLAlchemy |
| Deployment | Docker, docker-compose |
| Testing | Pytest, pytest-asyncio |
| Linting | Ruff, ESLint, Prettier |

---

## Verification Results

| Check | Status | Details |
|---|---|---|
| Backend Tests | ✅ 87/87 passing | Risk, backtesting, portfolio, API, sample data |
| Frontend Build | ✅ Compiles | 9 pages, zero TypeScript errors |
| CLI | ✅ Working | All 5 commands functional |
| API Server | ✅ Starts | All routes registered, health check works |
| Docker Backend | ⚠️ Not executed | Docker CLI is unavailable in the verification environment; Dockerfiles and Compose syntax were reviewed |
| Docker Compose | ✅ Configured | Backend + Frontend + Database services |

---

## Commands to Run Locally

### Quick Start
```bash
git clone https://github.com/jakobxtb/Aurelius.git
cd Aurelius
./scripts/start.sh
```

### Manual Setup
```bash
# Backend
python3.11 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
aurelius serve

# Frontend (separate terminal)
cd frontend
npm install
npm run dev
```

### Docker
```bash
docker compose up --build -d
```

---

## CLI Commands

```bash
aurelius --version                              # Show version
aurelius serve --port 8000                      # Start API server
aurelius backtest -s sma-cross --symbol AAPL   # Run backtest
aurelius risk -s AAPL,MSFT,GOOGL               # Analyze risk
aurelius analyze -s NVDA                        # Analyze asset
aurelius strategies                             # List strategies
```

---

## Localhost URLs

| Service | URL |
|---|---|
| Web Interface | http://localhost:3000 |
| API Server | http://localhost:8000 |
| API Docs (Swagger) | http://localhost:8000/docs |
| API Docs (ReDoc) | http://localhost:8000/redoc |
| Health Check | http://localhost:8000/health |

---

## Risk Engine — Implemented Metrics

| Metric | Method |
|---|---|
| Historical VaR (95%, 99%) | Empirical quantile |
| Parametric VaR (95%, 99%) | Normal distribution assumption |
| CVaR / Expected Shortfall | Mean of tail returns |
| Sharpe Ratio | Excess return / volatility, annualized |
| Sortino Ratio | Excess return / downside deviation |
| Calmar Ratio | Annualized return / max drawdown |
| Maximum Drawdown | Cumulative peak-to-trough |
| Annualized Volatility | Daily std × √252 |
| Rolling Volatility | 21-day rolling window |
| Downside Deviation | √(mean(negative²)) × √252 |
| Beta | Cov(Rp, Rb) / Var(Rb) |
| Alpha | CAPM Jensen's alpha |
| Correlation Matrix | Pearson correlation with eigenvalues |
| HHI Concentration | Σ(wᵢ²) |
| Effective Positions | 1 / HHI |
| Skewness | Sample skewness |
| Kurtosis | Excess kurtosis |

---

## Backtesting Engine

- Event-driven simulation
- Commission model (configurable rate)
- Slippage model (configurable rate)
- Position tracking
- Equity curve generation
- Trade ledger
- Performance analytics (Sharpe, Sortino, Calmar, win rate, profit factor)
- Benchmark comparison

---

## Data Providers

| Provider | Type | API Key | Offline |
|---|---|---|---|
| SampleDataProvider | Synthetic (GBM) | No | ✅ |
| YahooFinanceProvider | Live market data | No (free) | ❌ |

Default: SampleDataProvider. The demo works completely offline.

---

## Known Limitations

1. **Short positions** — Engine supports tracking shorts but strategies currently only go long
2. **Intraday data** — Only daily OHLCV data supported
3. **Portfolio persistence** — Without PostgreSQL, portfolio state is ephemeral (API-only)
4. **Real-time data** — Yahoo Finance has 15-minute delay; no websocket streaming
5. **Backtest comparison** — Sequential, not parallelized

---

## Recommended GitHub Settings

- **Repository name:** `Aurelius`
- **Description:** Portfolio intelligence, risk analytics and backtesting — built for developers and serious investors.
- **Topics:** `portfolio-analytics`, `risk-management`, `backtesting`, `fintech`, `quantitative-finance`, `python`, `typescript`, `fastapi`, `nextjs`
- **Visibility:** Public
- **License:** MIT
- **Default branch:** main

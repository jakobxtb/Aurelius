# Architecture

## Overview

Aurelius follows clean architecture principles with clear separation between layers:

```
┌─────────────────────────────────────────────────────┐
│                    Frontend                          │
│   Next.js 14 · TypeScript · Tailwind · Recharts     │
│                                                      │
│   Pages: Dashboard · Portfolio · Risk · Backtests    │
│   Components: Card · Charts · Sidebar                │
│   Client: REST API communication                     │
├─────────────────────────────────────────────────────┤
│                   REST API Layer                     │
│            FastAPI · Pydantic · CORS                 │
│                                                      │
│   Routes: /data · /portfolio · /analytics · /backtest│
│   Middleware: Timing · CORS · Rate limiting          │
├─────────────────────────────────────────────────────┤
│              Domain Services Layer                    │
│     PortfolioCalculator · RiskAnalyzer               │
│     BacktestEngine · Strategy Interface              │
│                                                      │
│   Pure business logic, no framework dependencies     │
│   Operates on pandas DataFrames and numpy arrays     │
│   Returns typed Pydantic models                      │
├─────────────────────────────────────────────────────┤
│             Data Layer                               │
│   MarketDataProvider (abstract)                      │
│   ├── SampleDataProvider (synthetic data)            │
│   ├── YahooFinanceProvider (yfinance)                │
│   └── Database (PostgreSQL, optional)                │
└─────────────────────────────────────────────────────┘
```

## Design Principles

### 1. Dependency Inversion
Domain services never depend on infrastructure. The `MarketDataProvider` abstraction means the analytics engine doesn't know (or care) whether data comes from Yahoo Finance, a database, or synthetic generation.

### 2. Typed Contracts
All data flows through Pydantic models. This provides:
- Runtime validation of API inputs/outputs
- Automatic OpenAPI schema generation
- IDE type checking and autocompletion
- Clear documentation of data shapes

### 3. Strategy Pattern (Backtesting)
The backtesting engine is strategy-agnostic. Strategies implement `BacktestStrategy.generate_signals()` and the engine handles execution, accounting, and performance measurement. Adding a new strategy requires subclassing one class and implementing one method.

### 4. Configuration via Environment
All environment-specific settings (database URLs, ports, API keys) are loaded from environment variables via `pydantic-settings`. No hardcoded values in application code.

## Data Flow

### Backtest Execution
```
Strategy.generate_signals(data, idx, position, equity)
    → Order (BUY/SELL/HOLD)
    → BacktestEngine._execute_order()
    → Commission & slippage calculation
    → Portfolio accounting update
    → Equity curve recording
    → Performance metrics calculation
```

### Risk Analysis
```
Historical prices (provider)
    → pandas DataFrame (OHLCV)
    → pct_change() → returns series
    → RiskAnalyzer methods:
        ├── calculate_var() → VaRResult
        ├── calculate_volatility_metrics() → RiskMetrics
        ├── calculate_beta_and_correlation() → (beta, corr)
        └── calculate_concentration() → concentration dict
```

## Key Files

| File | Purpose |
|---|---|
| `aurelius/backtesting/engine.py` | Core backtesting loop, position tracking, order execution |
| `aurelius/analytics/calculator.py` | Portfolio metrics (Sharpe, Sortino, drawdown) |
| `aurelius/analytics/risk.py` | VaR, CVaR, correlation, concentration |
| `aurelius/providers/base.py` | Abstract market data interface |
| `aurelius/models/*.py` | Pydantic domain models |
| `aurelius/api/app.py` | FastAPI application factory |
| `aurelius/config.py` | Environment-based settings |

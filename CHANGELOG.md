# Changelog

All notable changes to Aurelius will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [1.0.0] - 2024-01-01

### Added

- Portfolio analytics engine
- Risk analysis module with VaR, CVaR, Sharpe, Sortino, Beta
- Backtesting engine with commission and slippage modeling
- 4 built-in strategies: Buy & Hold, SMA Crossover, RSI Mean Reversion, Volatility Sizing
- Strategy interface for custom strategy development
- Sample data provider with synthetic market data
- Yahoo Finance data provider
- FastAPI REST API with full documentation
- CLI tool for backtesting, risk analysis, and asset analysis
- Portfolio allocation and concentration analysis
- Correlation matrix calculation
- Drawdown period analysis
- Performance metrics (Sharpe, Sortino, Calmar, Treynor, Information Ratio)
- Full test suite with edge case coverage
- Docker and Docker Compose configuration
- GitHub Actions CI/CD pipeline
- Professional documentation

### Architecture

- Clean architecture with separated concerns
- Abstract data provider interface
- Strategy interface pattern for extensible backtesting
- Pydantic models for validation
- Async FastAPI backend
- TypeScript/React frontend with Tailwind CSS

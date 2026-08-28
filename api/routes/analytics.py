"""Analytics and risk API routes."""

from __future__ import annotations

import logging
from datetime import date, timedelta

import pandas as pd
from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel

from aurelius.analytics.calculator import PortfolioCalculator
from aurelius.analytics.risk import RiskAnalyzer
from aurelius.providers.sample import SampleDataProvider

logger = logging.getLogger(__name__)
router = APIRouter()

sample_provider = SampleDataProvider()


class MetricsRequest(BaseModel):
    symbols: list[str]
    weights: list[float] | None = None
    start_date: str | None = None
    end_date: str | None = None
    risk_free_rate: float = 0.05
    benchmark: str = "SPY"


class MetricsResponse(BaseModel):
    total_return: float = 0.0
    annualized_return: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    calmar_ratio: float = 0.0
    max_drawdown: float = 0.0
    volatility: float = 0.0
    annualized_volatility: float = 0.0
    beta: float = 0.0
    alpha: float = 0.0
    var_95: float = 0.0
    var_99: float = 0.0
    cvar_95: float = 0.0
    skewness: float = 0.0
    kurtosis: float = 0.0


class RiskReportResponse(BaseModel):
    volatility: float = 0.0
    historical_var_95: float = 0.0
    historical_var_99: float = 0.0
    parametric_var_95: float = 0.0
    parametric_var_99: float = 0.0
    conditional_var_95: float = 0.0
    conditional_var_99: float = 0.0
    downside_deviation: float = 0.0
    beta: float = 0.0
    herfindahl_index: float = 0.0
    concentration_index: float = 0.0
    max_position_weight: float = 0.0
    num_positions: int = 0
    correlation_matrix: dict = {}


def _fetch_returns(
    symbols: list[str],
    weights: list[float] | None,
    start: date,
    end: date,
) -> tuple[pd.Series, dict[str, pd.Series]]:
    """Fetch returns for portfolio and individual assets."""
    asset_returns: dict[str, pd.Series] = {}

    for sym in symbols:
        try:
            df = sample_provider.get_historical_prices(sym, start, end)
            asset_returns[sym] = df["Close"].pct_change().dropna()
        except Exception as e:
            logger.warning("Failed to fetch data for %s: %s", sym, e)
            continue

    if not asset_returns:
        raise HTTPException(status_code=400, detail="No data available for provided symbols")

    # Build weighted portfolio returns
    returns_df = pd.DataFrame(asset_returns)

    if weights and len(weights) == len(symbols):
        weight_dict = dict(zip(symbols, weights))
    else:
        # Equal weight
        weight_dict = {s: 1.0 / len(symbols) for s in symbols}

    # Align indices
    common_idx = returns_df.dropna().index
    portfolio_returns = pd.Series(0.0, index=common_idx)
    for sym, w in weight_dict.items():
        if sym in returns_df.columns:
            portfolio_returns += returns_df[sym].reindex(common_idx, fill_value=0) * w

    return portfolio_returns, asset_returns


@router.post("/analytics/metrics", response_model=MetricsResponse)
async def calculate_metrics(request: MetricsRequest):
    """Calculate portfolio performance metrics."""
    end = date.fromisoformat(request.end_date) if request.end_date else date.today()
    start = date.fromisoformat(request.start_date) if request.start_date else end - timedelta(days=365)

    try:
        portfolio_returns, _ = _fetch_returns(
            request.symbols, request.weights, start, end
        )

        # Benchmark returns
        benchmark_returns = None
        if request.benchmark:
            try:
                bench_df = sample_provider.get_historical_prices(
                    request.benchmark, start, end
                )
                benchmark_returns = bench_df["Close"].pct_change().dropna()
            except Exception:
                pass

        calc = PortfolioCalculator(risk_free_rate=request.risk_free_rate)
        metrics = calc.calculate_metrics(portfolio_returns, benchmark_returns)

        # Risk metrics
        risk = RiskAnalyzer()
        var_95 = risk.calculate_var(portfolio_returns, 0.95)
        var_99 = risk.calculate_var(portfolio_returns, 0.99)

        return MetricsResponse(
            total_return=round(metrics.total_return, 4),
            annualized_return=round(metrics.annualized_return, 4),
            sharpe_ratio=round(metrics.sharpe_ratio, 4),
            sortino_ratio=round(metrics.sortino_ratio, 4),
            calmar_ratio=round(metrics.calmar_ratio, 4),
            max_drawdown=round(metrics.max_drawdown, 4),
            volatility=round(metrics.volatility, 4),
            annualized_volatility=round(metrics.annualized_volatility, 4),
            beta=round(metrics.beta, 4),
            alpha=round(metrics.alpha, 4),
            var_95=round(var_95.var_value, 2),
            var_99=round(var_99.var_value, 2),
            cvar_95=round(var_95.cvar_value, 2),
            skewness=round(metrics.skewness, 4),
            kurtosis=round(metrics.kurtosis, 4),
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error calculating metrics: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/analytics/risk", response_model=RiskReportResponse)
async def risk_report(request: MetricsRequest):
    """Generate comprehensive risk report."""
    end = date.fromisoformat(request.end_date) if request.end_date else date.today()
    start = date.fromisoformat(request.start_date) if request.start_date else end - timedelta(days=365)

    try:
        portfolio_returns, asset_returns = _fetch_returns(
            request.symbols, request.weights, start, end
        )

        # Benchmark
        benchmark_returns = None
        if request.benchmark:
            try:
                bench_df = sample_provider.get_historical_prices(
                    request.benchmark, start, end
                )
                benchmark_returns = bench_df["Close"].pct_change().dropna()
            except Exception:
                pass

        # Weights
        if request.weights and len(request.weights) == len(request.symbols):
            weights = dict(zip(request.symbols, request.weights))
        else:
            weights = {s: 1.0 / len(request.symbols) for s in request.symbols}

        risk = RiskAnalyzer()
        report = risk.calculate_full_risk_report(
            returns=portfolio_returns,
            weights=weights,
            asset_returns=asset_returns,
            benchmark_returns=benchmark_returns,
        )

        return RiskReportResponse(
            volatility=round(report.volatility, 4),
            historical_var_95=round(report.historical_var_95, 2),
            historical_var_99=round(report.historical_var_99, 2),
            parametric_var_95=round(report.parametric_var_95, 2),
            parametric_var_99=round(report.parametric_var_99, 2),
            conditional_var_95=round(report.conditional_var_95, 2),
            conditional_var_99=round(report.conditional_var_99, 2),
            downside_deviation=round(report.downside_deviation, 4),
            beta=round(report.beta, 4),
            herfindahl_index=round(report.herfindahl_index, 4),
            concentration_index=round(report.concentration_index, 4),
            max_position_weight=round(report.max_position_weight, 4),
            num_positions=report.num_positions,
            correlation_matrix=report.correlation_matrix,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error("Error generating risk report: %s", e)
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/analytics/var")
async def calculate_var(
    symbols: str = Query(description="Comma-separated symbols"),
    weights: str = Query(default=None, description="Comma-separated weights"),
    confidence: float = Query(default=0.95, description="Confidence level"),
    method: str = Query(default="historical", description="historical or parametric"),
    portfolio_value: float = Query(default=100000, description="Portfolio value"),
):
    """Calculate Value at Risk."""
    symbol_list = [s.strip() for s in symbols.split(",")]
    weight_list = [float(w.strip()) for w in weights.split(",")] if weights else None

    end = date.today()
    start = end - timedelta(days=365)

    portfolio_returns, _ = _fetch_returns(symbol_list, weight_list, start, end)

    risk = RiskAnalyzer()
    var = risk.calculate_var(
        portfolio_returns,
        confidence_level=confidence,
        method=method,
        portfolio_value=portfolio_value,
    )

    return {
        "var": var.model_dump(),
    }

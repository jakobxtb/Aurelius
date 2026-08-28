"""Analytics and risk metric models."""

from __future__ import annotations

from pydantic import BaseModel, Field


class PortfolioMetrics(BaseModel):
    """Computed portfolio performance metrics."""

    total_return: float = 0.0
    annualized_return: float = 0.0
    daily_pnl: float = 0.0
    daily_pnl_pct: float = 0.0
    sharpe_ratio: float = 0.0
    sortino_ratio: float = 0.0
    calmar_ratio: float = 0.0
    max_drawdown: float = 0.0
    max_drawdown_duration_days: int = 0
    volatility: float = 0.0
    annualized_volatility: float = 0.0
    beta: float = 0.0
    alpha: float = 0.0
    treynor_ratio: float = 0.0
    information_ratio: float = 0.0
    tracking_error: float = 0.0
    skewness: float = 0.0
    kurtosis: float = 0.0


class RiskMetrics(BaseModel):
    """Risk analysis results."""

    historical_var_95: float = 0.0
    historical_var_99: float = 0.0
    parametric_var_95: float = 0.0
    parametric_var_99: float = 0.0
    conditional_var_95: float = 0.0
    conditional_var_99: float = 0.0
    volatility: float = 0.0
    rolling_volatility: list[float] = Field(default_factory=list)
    downside_deviation: float = 0.0
    beta: float = 0.0
    correlation_matrix: dict[str, dict[str, float]] = Field(default_factory=dict)
    concentration_index: float = 0.0
    herfindahl_index: float = 0.0
    max_position_weight: float = 0.0
    num_positions: int = 0
    exposure_long: float = 0.0
    exposure_short: float = 0.0
    exposure_net: float = 0.0


class VaRResult(BaseModel):
    """Value at Risk calculation result."""

    method: str
    confidence_level: float
    var_value: float
    cvar_value: float
    holding_period_days: int = 1
    portfolio_value: float = 0.0
    description: str = ""


class CorrelationResult(BaseModel):
    """Correlation analysis between assets."""

    assets: list[str]
    matrix: list[list[float]]
    eigenvalues: list[float] = Field(default_factory=list)


class Allocation(BaseModel):
    """Portfolio allocation breakdown."""

    asset: str
    weight: float
    value: float
    pnl: float = 0.0
    asset_class: str = ""
    sector: str = ""


class DrawdownPeriod(BaseModel):
    """A specific drawdown period."""

    start_date: str
    end_date: str | None = None
    trough_date: str
    drawdown_pct: float
    recovery_date: str | None = None
    duration_days: int = 0
    recovery_days: int | None = None

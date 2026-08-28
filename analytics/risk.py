"""Risk analysis engine.

Implements institutional-grade risk metrics including VaR, CVaR,
volatility analysis, correlation, and concentration metrics.

All formulas are documented inline.
"""

from __future__ import annotations

import logging
from typing import Any

import numpy as np
import pandas as pd
from scipy import stats as sp_stats

from aurelius.models.analytics import CorrelationResult, RiskMetrics, VaRResult

logger = logging.getLogger(__name__)

ANNUALIZATION_FACTOR = 252


class RiskAnalyzer:
    """Comprehensive risk analysis for portfolios.

    Methods implement standard quantitative risk metrics with documented
    assumptions. This is an analytics tool, not a prediction engine.
    """

    def calculate_var(
        self,
        returns: pd.Series,
        confidence_level: float = 0.95,
        method: str = "historical",
        holding_period: int = 1,
        portfolio_value: float = 100_000.0,
    ) -> VaRResult:
        """Calculate Value at Risk.

        Methods:
            - "historical": Empirical quantile of historical returns.
            - "parametric": Assumes normal distribution (Cornish-Fisher for skew/kurtosis).

        Assumptions:
            - Returns are i.i.d. (independent and identically distributed).
            - Historical VaR: No distributional assumptions beyond stationarity.
            - Parametric VaR: Returns are approximately normally distributed.
            - VaR represents potential loss over the holding period at the
              given confidence level.

        Args:
            returns: Daily return series.
            confidence_level: Confidence level (0.90, 0.95, 0.99).
            method: "historical" or "parametric".
            holding_period: Number of days for VaR scaling.
            portfolio_value: Current portfolio value for dollar VaR.

        Returns:
            VaRResult with VaR and CVaR values.
        """
        clean_returns = returns.dropna()
        if len(clean_returns) < 10:
            return VaRResult(
                method=method,
                confidence_level=confidence_level,
                var_value=0.0,
                cvar_value=0.0,
                holding_period_days=holding_period,
                portfolio_value=portfolio_value,
                description="Insufficient data for VaR calculation",
            )

        if method == "historical":
            # Historical VaR: empirical quantile
            alpha = 1 - confidence_level
            var_pct = float(np.percentile(clean_returns, alpha * 100))

            # CVaR (Expected Shortfall): mean of returns below VaR
            tail_returns = clean_returns[clean_returns <= var_pct]
            cvar_pct = float(tail_returns.mean()) if len(tail_returns) > 0 else var_pct

        elif method == "parametric":
            # Parametric VaR: normal distribution assumption
            mu = clean_returns.mean()
            sigma = clean_returns.std()
            z = sp_stats.norm.ppf(1 - confidence_level)

            # Scale for holding period (square root of time rule)
            var_pct = float(mu + z * sigma * np.sqrt(holding_period))

            # CVaR under normal distribution
            cvar_pct = float(
                mu - sigma * sp_stats.norm.pdf(z) / (1 - confidence_level) * np.sqrt(holding_period)
            )
        else:
            raise ValueError(f"Unknown VaR method: {method}. Use 'historical' or 'parametric'.")

        # Convert to dollar terms
        var_dollar = abs(var_pct) * portfolio_value
        cvar_dollar = abs(cvar_pct) * portfolio_value

        return VaRResult(
            method=method,
            confidence_level=confidence_level,
            var_value=var_dollar,
            cvar_value=cvar_dollar,
            holding_period_days=holding_period,
            portfolio_value=portfolio_value,
            description=(
                f"With {confidence_level:.0%} confidence, the portfolio is expected to lose "
                f"no more than ${var_dollar:,.0f} over {holding_period} day(s). "
                f"If the loss exceeds VaR, expected loss is ${cvar_dollar:,.0f}."
            ),
        )

    def calculate_volatility_metrics(
        self,
        returns: pd.Series,
        window: int = 21,
    ) -> RiskMetrics:
        """Calculate comprehensive volatility metrics.

        Includes:
        - Historical volatility (annualized)
        - Rolling volatility
        - Downside deviation

        Args:
            returns: Daily return series.
            window: Rolling window size in trading days (default 21 ≈ 1 month).

        Returns:
            RiskMetrics with volatility fields populated.
        """
        clean_returns = returns.dropna()
        metrics = RiskMetrics(num_positions=0)

        if len(clean_returns) < 2:
            return metrics

        # Annualized volatility
        metrics.volatility = float(
            clean_returns.std() * np.sqrt(ANNUALIZATION_FACTOR)
        )

        # Rolling volatility (annualized)
        if len(clean_returns) >= window:
            rolling_vol = clean_returns.rolling(window=window).std() * np.sqrt(ANNUALIZATION_FACTOR)
            metrics.rolling_volatility = rolling_vol.dropna().tolist()

        # Downside deviation (annualized)
        downside = clean_returns[clean_returns < 0]
        if len(downside) > 0:
            metrics.downside_deviation = float(
                np.sqrt((downside**2).mean()) * np.sqrt(ANNUALIZATION_FACTOR)
            )

        return metrics

    def calculate_beta_and_correlation(
        self,
        portfolio_returns: pd.Series,
        benchmark_returns: pd.Series,
    ) -> tuple[float, float]:
        """Calculate portfolio beta and correlation with benchmark.

        Beta measures systematic risk relative to the benchmark.
        Uses OLS regression: Rp = alpha + beta * Rb + epsilon.

        Args:
            portfolio_returns: Portfolio daily returns.
            benchmark_returns: Benchmark daily returns.

        Returns:
            Tuple of (beta, correlation).
        """
        aligned = pd.concat([portfolio_returns, benchmark_returns], axis=1).dropna()

        if len(aligned) < 20:
            return 0.0, 0.0

        port = aligned.iloc[:, 0].values
        bench = aligned.iloc[:, 1].values

        bench_var = np.var(bench, ddof=1)
        if bench_var == 0:
            return 0.0, 0.0

        # Beta = Cov(Rp, Rb) / Var(Rb)
        cov = np.cov(port, bench)[0, 1]
        beta = float(cov / bench_var)

        # Correlation = Cov(Rp, Rb) / (Std(Rp) * Std(Rb))
        port_std = np.std(port, ddof=1)
        if port_std == 0 or np.std(bench, ddof=1) == 0:
            return beta, 0.0
        correlation = float(cov / (port_std * np.std(bench, ddof=1)))

        return beta, correlation

    def calculate_correlation_matrix(
        self,
        returns_dict: dict[str, pd.Series],
    ) -> CorrelationResult:
        """Calculate correlation matrix across multiple assets.

        Args:
            returns_dict: Dict mapping symbol -> return series.

        Returns:
            CorrelationResult with matrix and eigenvalues.
        """
        if len(returns_dict) < 2:
            return CorrelationResult(
                assets=list(returns_dict.keys()),
                matrix=[[1.0]] if returns_dict else [],
            )

        df = pd.DataFrame(returns_dict).dropna()

        if len(df) < 10:
            assets = list(returns_dict.keys())
            n = len(assets)
            return CorrelationResult(
                assets=assets,
                matrix=[[1.0 if i == j else 0.0 for j in range(n)] for i in range(n)],
            )

        corr = df.corr()
        eigenvalues = np.linalg.eigvalsh(corr.values)

        return CorrelationResult(
            assets=corr.columns.tolist(),
            matrix=corr.values.round(4).tolist(),
            eigenvalues=eigenvalues.round(4).tolist(),
        )

    def calculate_concentration(
        self,
        weights: dict[str, float],
    ) -> dict[str, float]:
        """Calculate portfolio concentration metrics.

        Metrics:
        - Herfindahl-Hirschman Index (HHI): Sum of squared weights.
          Range: 0 (perfectly diversified) to 1 (fully concentrated).
        - Effective number of positions: 1 / HHI.
        - Maximum single position weight.
        - Top-3 concentration: Sum of top 3 weights.

        Args:
            weights: Dict mapping symbol -> portfolio weight.

        Returns:
            Dict with concentration metrics.
        """
        if not weights:
            return {
                "herfindahl_index": 0.0,
                "effective_positions": 0.0,
                "max_position_weight": 0.0,
                "top_3_concentration": 0.0,
                "num_positions": 0,
            }

        weight_values = np.array(list(weights.values()))

        # HHI
        hhi = float(np.sum(weight_values**2))

        # Effective number of positions
        effective_positions = 1.0 / hhi if hhi > 0 else 0.0

        # Max position
        max_weight = float(np.max(weight_values))

        # Top 3 concentration
        sorted_weights = np.sort(weight_values)[::-1]
        top_3 = float(np.sum(sorted_weights[:3]))

        return {
            "herfindahl_index": round(hhi, 4),
            "effective_positions": round(effective_positions, 2),
            "max_position_weight": round(max_weight, 4),
            "top_3_concentration": round(top_3, 4),
            "num_positions": len(weights),
        }

    def calculate_full_risk_report(
        self,
        returns: pd.Series,
        weights: dict[str, float] | None = None,
        asset_returns: dict[str, pd.Series] | None = None,
        benchmark_returns: pd.Series | None = None,
        portfolio_value: float = 100_000.0,
    ) -> RiskMetrics:
        """Generate a complete risk report.

        Args:
            returns: Portfolio return series.
            weights: Position weights for concentration analysis.
            asset_returns: Individual asset returns for correlation matrix.
            benchmark_returns: Benchmark returns for beta calculation.
            portfolio_value: Current portfolio value.

        Returns:
            Comprehensive RiskMetrics.
        """
        # Start with volatility metrics
        metrics = self.calculate_volatility_metrics(returns)

        # VaR calculations
        var_95 = self.calculate_var(returns, 0.95, "historical", 1, portfolio_value)
        var_99 = self.calculate_var(returns, 0.99, "historical", 1, portfolio_value)
        parametric_95 = self.calculate_var(returns, 0.95, "parametric", 1, portfolio_value)
        parametric_99 = self.calculate_var(returns, 0.99, "parametric", 1, portfolio_value)

        metrics.historical_var_95 = var_95.var_value
        metrics.historical_var_99 = var_99.var_value
        metrics.parametric_var_95 = parametric_95.var_value
        metrics.parametric_var_99 = parametric_99.var_value
        metrics.conditional_var_95 = var_95.cvar_value
        metrics.conditional_var_99 = var_99.cvar_value

        # Beta
        if benchmark_returns is not None:
            beta, _ = self.calculate_beta_and_correlation(returns, benchmark_returns)
            metrics.beta = beta

        # Correlation matrix
        if asset_returns and len(asset_returns) >= 2:
            corr_result = self.calculate_correlation_matrix(asset_returns)
            metrics.correlation_matrix = {
                corr_result.assets[i]: {
                    corr_result.assets[j]: corr_result.matrix[i][j]
                    for j in range(len(corr_result.assets))
                }
                for i in range(len(corr_result.assets))
            }

        # Concentration
        if weights:
            concentration = self.calculate_concentration(weights)
            metrics.herfindahl_index = concentration["herfindahl_index"]
            metrics.concentration_index = concentration["effective_positions"]
            metrics.max_position_weight = concentration["max_position_weight"]
            metrics.num_positions = concentration["num_positions"]

        return metrics

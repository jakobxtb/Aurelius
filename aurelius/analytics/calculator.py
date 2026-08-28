"""Portfolio analytics calculator.

Computes performance metrics from return series and portfolio data.
All formulas follow standard quantitative finance conventions.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from aurelius.models.analytics import (
    Allocation,
    DrawdownPeriod,
    PortfolioMetrics,
)


class PortfolioCalculator:
    """Compute portfolio-level analytics from return series.

    Formulas and assumptions:
    - Returns are arithmetic (percentage changes) unless stated otherwise.
    - Sharpe ratio uses risk-free rate subtraction on excess returns.
    - Annualization factor is 252 (trading days).
    - Max drawdown is calculated from cumulative wealth index.
    """

    ANNUALIZATION_FACTOR = 252

    def __init__(self, risk_free_rate: float = 0.05) -> None:
        """
        Args:
            risk_free_rate: Annual risk-free rate (e.g., 0.05 for 5%).
        """
        self.risk_free_rate = risk_free_rate
        self._daily_rf = risk_free_rate / self.ANNUALIZATION_FACTOR

    def calculate_metrics(
        self,
        returns: pd.Series,
        benchmark_returns: pd.Series | None = None,
    ) -> PortfolioMetrics:
        """Calculate comprehensive portfolio metrics from a return series.

        Args:
            returns: Daily returns series (e.g., from pct_change()).
            benchmark_returns: Optional benchmark returns for relative metrics.

        Returns:
            PortfolioMetrics with all computed values.
        """
        if returns.empty or len(returns) < 2:
            return PortfolioMetrics()

        clean_returns = returns.dropna()
        if len(clean_returns) < 2:
            return PortfolioMetrics()

        metrics = PortfolioMetrics()

        # Basic return metrics
        cumulative = (1 + clean_returns).cumprod()
        metrics.total_return = float(cumulative.iloc[-1] - 1)

        n_years = len(clean_returns) / self.ANNUALIZATION_FACTOR
        if n_years > 0:
            metrics.annualized_return = float((1 + metrics.total_return) ** (1 / n_years) - 1)

        # Daily PnL
        metrics.daily_pnl = float(clean_returns.iloc[-1])
        metrics.daily_pnl_pct = metrics.daily_pnl

        # Volatility
        metrics.volatility = float(clean_returns.std())
        metrics.annualized_volatility = float(
            clean_returns.std() * np.sqrt(self.ANNUALIZATION_FACTOR)
        )

        # Sharpe ratio
        excess_returns = clean_returns - self._daily_rf
        if excess_returns.std() > 0:
            metrics.sharpe_ratio = float(
                excess_returns.mean() / excess_returns.std() * np.sqrt(self.ANNUALIZATION_FACTOR)
            )

        # Sortino ratio (uses downside deviation)
        downside_returns = clean_returns[clean_returns < 0]
        if len(downside_returns) > 0:
            downside_dev = np.sqrt((downside_returns**2).mean())
            if downside_dev > 0:
                metrics.sortino_ratio = float(
                    (clean_returns.mean() - self._daily_rf)
                    / downside_dev
                    * np.sqrt(self.ANNUALIZATION_FACTOR)
                )

        # Maximum drawdown
        max_dd, max_dd_duration = self._calculate_max_drawdown(cumulative)
        metrics.max_drawdown = max_dd
        metrics.max_drawdown_duration_days = max_dd_duration

        # Calmar ratio
        if metrics.max_drawdown > 0:
            metrics.calmar_ratio = float(metrics.annualized_return / abs(metrics.max_drawdown))

        # Higher moments
        if len(clean_returns) > 2:
            metrics.skewness = float(clean_returns.skew())
            metrics.kurtosis = float(clean_returns.kurtosis())

        # Benchmark-relative metrics
        if benchmark_returns is not None and len(benchmark_returns) >= 2:
            aligned = pd.concat([clean_returns, benchmark_returns], axis=1).dropna()
            if len(aligned) > 10:
                port_ret = aligned.iloc[:, 0]
                bench_ret = aligned.iloc[:, 1]

                # Beta and alpha (CAPM)
                cov_matrix = np.cov(port_ret, bench_ret)
                bench_var = bench_ret.var()
                if bench_var > 0:
                    metrics.beta = float(cov_matrix[0, 1] / bench_var)
                    metrics.alpha = (
                        float(
                            port_ret.mean()
                            - self._daily_rf
                            - metrics.beta * (bench_ret.mean() - self._daily_rf)
                        )
                        * self.ANNUALIZATION_FACTOR
                    )

                # Treynor ratio
                if metrics.beta != 0:
                    metrics.treynor_ratio = float(
                        (metrics.annualized_return - self.risk_free_rate) / metrics.beta
                    )

                # Tracking error and information ratio
                active_returns = port_ret - bench_ret
                metrics.tracking_error = float(
                    active_returns.std() * np.sqrt(self.ANNUALIZATION_FACTOR)
                )
                if metrics.tracking_error > 0:
                    metrics.information_ratio = float(
                        active_returns.mean()
                        / active_returns.std()
                        * np.sqrt(self.ANNUALIZATION_FACTOR)
                    )

        return metrics

    def calculate_allocations(self, positions: list[dict]) -> list[Allocation]:
        """Calculate portfolio allocation breakdown.

        Args:
            positions: List of dicts with keys: symbol, market_value, unrealized_pnl,
                       asset_class, sector.

        Returns:
            List of Allocation objects sorted by weight descending.
        """
        total_value = sum(p.get("market_value", 0) for p in positions)
        if total_value <= 0:
            return []

        allocations = []
        for pos in positions:
            weight = pos.get("market_value", 0) / total_value
            allocations.append(
                Allocation(
                    asset=pos.get("symbol", ""),
                    weight=weight,
                    value=pos.get("market_value", 0),
                    pnl=pos.get("unrealized_pnl", 0),
                    asset_class=pos.get("asset_class", ""),
                    sector=pos.get("sector", ""),
                )
            )

        allocations.sort(key=lambda a: a.weight, reverse=True)
        return allocations

    def calculate_drawdown_periods(
        self,
        cumulative_returns: pd.Series,
        min_drawdown_pct: float = 0.01,
    ) -> list[DrawdownPeriod]:
        """Identify individual drawdown periods from a cumulative returns series.

        Args:
            cumulative_returns: Cumulative wealth index (starting at 1.0).
            min_drawdown_pct: Minimum drawdown to include (default 1%).

        Returns:
            List of DrawdownPeriod objects.
        """
        if cumulative_returns.empty:
            return []

        running_max = cumulative_returns.cummax()
        drawdown = (cumulative_returns - running_max) / running_max

        in_drawdown = False
        periods: list[DrawdownPeriod] = []
        start_idx = None
        trough_idx = None
        trough_val = 0.0

        for i, (date, dd_val) in enumerate(drawdown.items()):
            if dd_val < -min_drawdown_pct:
                if not in_drawdown:
                    in_drawdown = True
                    start_idx = date
                    trough_idx = date
                    trough_val = float(dd_val)
                elif dd_val < trough_val:
                    trough_idx = date
                    trough_val = float(dd_val)
            elif in_drawdown:
                # Drawdown recovered
                periods.append(
                    DrawdownPeriod(
                        start_date=str(start_idx.date())
                        if hasattr(start_idx, "date")
                        else str(start_idx),
                        end_date=str(date.date()) if hasattr(date, "date") else str(date),
                        trough_date=str(trough_idx.date())
                        if hasattr(trough_idx, "date")
                        else str(trough_idx),
                        drawdown_pct=trough_val,
                        duration_days=i - list(drawdown.index).index(start_idx),
                    )
                )
                in_drawdown = False

        # Handle ongoing drawdown at end of series
        if in_drawdown and start_idx is not None:
            periods.append(
                DrawdownPeriod(
                    start_date=str(start_idx.date())
                    if hasattr(start_idx, "date")
                    else str(start_idx),
                    trough_date=str(trough_idx.date())
                    if hasattr(trough_idx, "date")
                    else str(trough_idx),
                    drawdown_pct=trough_val,
                    duration_days=len(drawdown) - list(drawdown.index).index(start_idx),
                )
            )

        return periods

    @staticmethod
    def _calculate_max_drawdown(
        cumulative: pd.Series,
    ) -> tuple[float, int]:
        """Calculate maximum drawdown and its duration.

        Args:
            cumulative: Cumulative wealth index.

        Returns:
            Tuple of (max_drawdown_pct, duration_days).
        """
        running_max = cumulative.cummax()
        drawdown = (cumulative - running_max) / running_max

        max_dd = float(drawdown.min())

        # Calculate duration
        max_dd_duration = 0
        current_duration = 0
        for i in range(len(drawdown)):
            if drawdown.iloc[i] < 0:
                current_duration += 1
                max_dd_duration = max(max_dd_duration, current_duration)
            else:
                current_duration = 0

        return max_dd, max_dd_duration

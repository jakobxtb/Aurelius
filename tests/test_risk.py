"""Tests for risk analysis engine."""

from __future__ import annotations

import numpy as np
import pandas as pd
import pytest

from aurelius.analytics.risk import RiskAnalyzer


class TestVaR:
    """Value at Risk calculation tests."""

    def test_historical_var_basic(self, sample_returns):
        """Historical VaR should return a positive dollar amount."""
        analyzer = RiskAnalyzer()
        var = analyzer.calculate_var(
            sample_returns,
            confidence_level=0.95,
            method="historical",
            portfolio_value=100_000,
        )
        assert var.var_value >= 0
        assert var.method == "historical"
        assert var.confidence_level == 0.95
        assert var.portfolio_value == 100_000

    def test_historical_var_99_gt_95(self, sample_returns):
        """99% VaR should be larger than 95% VaR."""
        analyzer = RiskAnalyzer()
        var_95 = analyzer.calculate_var(sample_returns, 0.95, "historical", 1, 100_000)
        var_99 = analyzer.calculate_var(sample_returns, 0.99, "historical", 1, 100_000)
        assert var_99.var_value >= var_95.var_value

    def test_parametric_var_basic(self, sample_returns):
        """Parametric VaR should return valid results."""
        analyzer = RiskAnalyzer()
        var = analyzer.calculate_var(
            sample_returns,
            0.95,
            "parametric",
            1,
            100_000,
        )
        assert var.var_value >= 0
        assert var.method == "parametric"

    def test_cvar_exceeds_var(self, sample_returns):
        """CVaR (expected shortfall) should be >= VaR."""
        analyzer = RiskAnalyzer()
        var = analyzer.calculate_var(sample_returns, 0.95, "historical", 1, 100_000)
        assert var.cvar_value >= var.var_value

    def test_var_empty_returns(self):
        """VaR on empty returns should return zeros."""
        analyzer = RiskAnalyzer()
        empty = pd.Series(dtype=float)
        var = analyzer.calculate_var(empty, 0.95, "historical", 1, 100_000)
        assert var.var_value == 0.0
        assert var.cvar_value == 0.0

    def test_var_insufficient_data(self):
        """VaR with insufficient data should return zeros."""
        analyzer = RiskAnalyzer()
        short = pd.Series([0.01, -0.01])
        var = analyzer.calculate_var(short, 0.95, "historical", 1, 100_000)
        assert var.var_value == 0.0

    def test_var_holding_period_scaling(self, sample_returns):
        """Multi-day VaR should be larger than 1-day VaR."""
        analyzer = RiskAnalyzer()
        var_1d = analyzer.calculate_var(sample_returns, 0.95, "parametric", 1, 100_000)
        var_10d = analyzer.calculate_var(sample_returns, 0.95, "parametric", 10, 100_000)
        assert var_10d.var_value >= var_1d.var_value

    def test_var_unknown_method_raises(self, sample_returns):
        """Unknown VaR method should raise ValueError."""
        analyzer = RiskAnalyzer()
        with pytest.raises(ValueError, match="Unknown VaR method"):
            analyzer.calculate_var(sample_returns, 0.95, "invalid", 1, 100_000)


class TestVolatility:
    """Volatility metric tests."""

    def test_volatility_positive(self, sample_returns):
        """Volatility should be positive."""
        analyzer = RiskAnalyzer()
        metrics = analyzer.calculate_volatility_metrics(sample_returns)
        assert metrics.volatility > 0

    def test_rolling_volatility_length(self, sample_returns):
        """Rolling volatility should have correct number of elements."""
        analyzer = RiskAnalyzer()
        metrics = analyzer.calculate_volatility_metrics(sample_returns, window=21)
        assert len(metrics.rolling_volatility) > 0
        assert len(metrics.rolling_volatility) <= len(sample_returns)

    def test_downside_deviation_nonnegative(self, sample_returns):
        """Downside deviation should be non-negative."""
        analyzer = RiskAnalyzer()
        metrics = analyzer.calculate_volatility_metrics(sample_returns)
        assert metrics.downside_deviation >= 0

    def test_volatility_empty_returns(self):
        """Volatility on empty returns should be zero."""
        analyzer = RiskAnalyzer()
        metrics = analyzer.calculate_volatility_metrics(pd.Series(dtype=float))
        assert metrics.volatility == 0.0


class TestBetaAndCorrelation:
    """Beta and correlation tests."""

    def test_beta_self_correlation(self, sample_returns):
        """Asset's beta with itself should be ~1."""
        analyzer = RiskAnalyzer()
        beta, corr = analyzer.calculate_beta_and_correlation(sample_returns, sample_returns)
        assert abs(beta - 1.0) < 0.01
        assert abs(corr - 1.0) < 0.01

    def test_beta_range(self, sample_returns):
        """Beta should be a finite number."""
        rng = np.random.default_rng(123)
        bench = pd.Series(
            rng.normal(0.0004, 0.012, len(sample_returns)),
            index=sample_returns.index,
        )
        analyzer = RiskAnalyzer()
        beta, corr = analyzer.calculate_beta_and_correlation(sample_returns, bench)
        assert np.isfinite(beta)
        assert -1.0 <= corr <= 1.0

    def test_beta_insufficient_data(self):
        """Beta with insufficient data should return 0."""
        analyzer = RiskAnalyzer()
        short = pd.Series([0.01, 0.02, -0.01])
        beta, _corr = analyzer.calculate_beta_and_correlation(short, short)
        assert beta == 0.0

    def test_correlation_matrix(self):
        """Correlation matrix should be square and diagonal = 1."""
        analyzer = RiskAnalyzer()
        rng = np.random.default_rng(42)
        assets = {
            "A": pd.Series(rng.normal(0.001, 0.01, 200)),
            "B": pd.Series(rng.normal(0.002, 0.015, 200)),
            "C": pd.Series(rng.normal(-0.001, 0.02, 200)),
        }
        result = analyzer.calculate_correlation_matrix(assets)
        assert len(result.assets) == 3
        assert len(result.matrix) == 3
        assert len(result.matrix[0]) == 3
        # Diagonal should be ~1
        for i in range(3):
            assert abs(result.matrix[i][i] - 1.0) < 0.01


class TestConcentration:
    """Concentration metric tests."""

    def test_equal_weight(self):
        """Equal weight portfolio should have HHI = 1/N."""
        analyzer = RiskAnalyzer()
        weights = {"A": 0.25, "B": 0.25, "C": 0.25, "D": 0.25}
        result = analyzer.calculate_concentration(weights)
        assert abs(result["herfindahl_index"] - 0.25) < 0.01
        assert abs(result["effective_positions"] - 4.0) < 0.1

    def test_concentrated_portfolio(self):
        """Concentrated portfolio should have high HHI."""
        analyzer = RiskAnalyzer()
        weights = {"A": 0.9, "B": 0.05, "C": 0.05}
        result = analyzer.calculate_concentration(weights)
        assert result["herfindahl_index"] > 0.8
        assert result["max_position_weight"] == 0.9

    def test_empty_weights(self):
        """Empty weights should return zeros."""
        analyzer = RiskAnalyzer()
        result = analyzer.calculate_concentration({})
        assert result["herfindahl_index"] == 0.0
        assert result["num_positions"] == 0

    def test_single_position(self):
        """Single position should have HHI = 1."""
        analyzer = RiskAnalyzer()
        result = analyzer.calculate_concentration({"A": 1.0})
        assert result["herfindahl_index"] == 1.0
        assert result["effective_positions"] == 1.0


class TestFullRiskReport:
    """Integration tests for full risk report."""

    def test_full_report(self, sample_returns):
        """Full risk report should populate all fields."""
        analyzer = RiskAnalyzer()
        weights = {"A": 0.5, "B": 0.5}
        report = analyzer.calculate_full_risk_report(
            sample_returns,
            weights=weights,
            portfolio_value=100_000,
        )
        assert report.volatility > 0
        assert report.historical_var_95 > 0
        assert report.historical_var_99 > 0
        assert report.num_positions == 2

    def test_full_report_with_benchmark(self, sample_returns):
        """Report with benchmark should calculate beta."""
        analyzer = RiskAnalyzer()
        rng = np.random.default_rng(99)
        bench = pd.Series(
            rng.normal(0.0004, 0.01, len(sample_returns)),
            index=sample_returns.index,
        )
        report = analyzer.calculate_full_risk_report(
            sample_returns,
            benchmark_returns=bench,
        )
        assert np.isfinite(report.beta)

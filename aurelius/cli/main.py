"""Aurelius CLI - command-line interface for portfolio analytics and backtesting.

Usage:
    aurelius backtest --strategy sma-cross --symbol AAPL
    aurelius risk --symbols AAPL,MSFT,GOOGL
    aurelius analyze --symbol AAPL
    aurelius serve
"""

from __future__ import annotations

import json
import sys
from datetime import date, timedelta

import click
from rich import box
from rich.console import Console
from rich.table import Table

console = Console()

VERSION = "1.0.0"


@click.group()
@click.version_option(version=VERSION, prog_name="Aurelius")
def cli():
    """Aurelius - Portfolio intelligence, risk analytics and backtesting."""
    pass


@cli.command()
@click.option("--strategy", "-s", default="buy-and-hold", help="Strategy name")
@click.option("--symbol", default="AAPL", help="Asset symbol to backtest")
@click.option("--start", default=None, help="Start date (YYYY-MM-DD)")
@click.option("--end", default=None, help="End date (YYYY-MM-DD)")
@click.option("--capital", default=100_000.0, help="Starting capital")
@click.option("--commission", default=0.001, help="Commission rate")
@click.option("--slippage", default=0.0005, help="Slippage rate")
@click.option("--benchmark", default="SPY", help="Benchmark symbol")
@click.option("--json-output", is_flag=True, help="Output as JSON")
@click.option("--fast-period", default=20, help="Fast SMA period (sma-cross)")
@click.option("--slow-period", default=50, help="Slow SMA period (sma-cross)")
@click.option("--rsi-period", default=14, help="RSI period (rsi-reversion)")
@click.option("--oversold", default=30, help="RSI oversold level (rsi-reversion)")
@click.option("--overbought", default=70, help="RSI overbought level (rsi-reversion)")
def backtest(
    strategy,
    symbol,
    start,
    end,
    capital,
    commission,
    slippage,
    benchmark,
    json_output,
    fast_period,
    slow_period,
    rsi_period,
    oversold,
    overbought,
):
    """Run a backtest with the specified strategy."""
    from aurelius.backtesting.engine import BacktestEngine
    from aurelius.backtesting.strategies import get_strategy
    from aurelius.models.backtest import BacktestConfig
    from aurelius.providers.sample import SampleDataProvider

    provider = SampleDataProvider()
    end_date = date.fromisoformat(end) if end else date.today()
    start_date = date.fromisoformat(start) if start else end_date - timedelta(days=365)

    console.print("\n[bold blue]Aurelius Backtest[/bold blue]")
    console.print(f"Strategy: [cyan]{strategy}[/cyan] | Symbol: [cyan]{symbol}[/cyan]")
    console.print(f"Period: {start_date} to {end_date} | Capital: ${capital:,.0f}\n")

    # Fetch data
    try:
        data = provider.get_historical_prices(symbol, start_date, end_date)
    except Exception as e:
        console.print(f"[red]Error fetching data: {e}[/red]")
        sys.exit(1)

    # Configure
    config = BacktestConfig(
        strategy=strategy,
        symbol=symbol,
        start_date=str(start_date),
        end_date=str(end_date),
        initial_capital=capital,
        commission=commission,
        slippage=slippage,
        benchmark=benchmark,
    )

    # Strategy params
    params = {}
    if strategy == "sma-cross":
        params = {"fast_period": fast_period, "slow_period": slow_period}
    elif strategy == "rsi-reversion":
        params = {"rsi_period": rsi_period, "oversold": oversold, "overbought": overbought}

    # Run
    try:
        strat = get_strategy(strategy, params)
        engine = BacktestEngine(config)
        result = engine.run(data, strat)
    except Exception as e:
        console.print(f"[red]Backtest failed: {e}[/red]")
        sys.exit(1)

    if json_output:
        click.echo(
            json.dumps(
                {
                    "strategy": strategy,
                    "symbol": symbol,
                    "total_return": result.total_return,
                    "annualized_return": result.annualized_return,
                    "sharpe_ratio": result.sharpe_ratio,
                    "max_drawdown": result.max_drawdown,
                    "total_trades": result.total_trades,
                    "final_equity": result.final_equity,
                },
                indent=2,
            )
        )
        return

    # Display results
    table = Table(title="Backtest Results", box=box.ROUNDED, show_header=True)
    table.add_column("Metric", style="dim")
    table.add_column("Value", justify="right")

    metrics = [
        ("Initial Capital", f"${capital:,.2f}"),
        ("Final Equity", f"${result.final_equity:,.2f}"),
        ("Total Return", f"{result.total_return:.2%}"),
        ("Annualized Return", f"{result.annualized_return:.2%}"),
        ("Sharpe Ratio", f"{result.sharpe_ratio:.3f}"),
        ("Sortino Ratio", f"{result.sortino_ratio:.3f}"),
        ("Max Drawdown", f"{result.max_drawdown:.2%}"),
        ("Calmar Ratio", f"{result.calmar_ratio:.3f}"),
        ("Volatility (annual)", f"{result.annualized_volatility:.2%}"),
        ("---", "---"),
        ("Total Trades", str(result.total_trades)),
        ("Win Rate", f"{result.win_rate:.1%}"),
        ("Profit Factor", f"{result.profit_factor:.2f}"),
        ("Max Consec. Losses", str(result.max_consecutive_losses)),
        ("---", "---"),
        ("Benchmark Return", f"{result.benchmark_return:.2%}"),
        ("Alpha", f"{result.alpha:.4f}"),
        ("Beta", f"{result.beta:.4f}"),
    ]

    for label, value in metrics:
        if label == "---":
            table.add_section()
        else:
            table.add_row(label, value)

    console.print(table)

    if result.trades:
        console.print(f"\n[dim]Trade Log ({len(result.trades)} trades)[/dim]")
        trade_table = Table(box=box.SIMPLE, show_header=True)
        trade_table.add_column("Date")
        trade_table.add_column("Side")
        trade_table.add_column("Qty", justify="right")
        trade_table.add_column("Price", justify="right")
        trade_table.add_column("PnL", justify="right")
        trade_table.add_column("Reason")

        for t in result.trades[:20]:  # Show first 20
            pnl_style = "green" if t.pnl > 0 else "red" if t.pnl < 0 else ""
            trade_table.add_row(
                t.timestamp,
                t.side.upper(),
                f"{t.quantity:.4f}",
                f"${t.price:,.2f}",
                f"[{pnl_style}]${t.pnl:,.2f}[/{pnl_style}]" if pnl_style else f"${t.pnl:,.2f}",
                t.reason[:50],
            )

        if len(result.trades) > 20:
            trade_table.add_row("...", "", "", "", "", f"and {len(result.trades) - 20} more")

        console.print(trade_table)


@cli.command()
@click.option("--symbols", "-s", default="AAPL,MSFT,GOOGL", help="Comma-separated symbols")
@click.option("--weights", default=None, help="Comma-separated weights")
@click.option("--start", default=None, help="Start date (YYYY-MM-DD)")
@click.option("--end", default=None, help="End date (YYYY-MM-DD)")
@click.option("--risk-free-rate", default=0.05, help="Risk-free rate")
@click.option("--json-output", is_flag=True, help="Output as JSON")
def risk(symbols, weights, start, end, risk_free_rate, json_output):
    """Analyze portfolio risk metrics."""
    import pandas as pd

    from aurelius.analytics.risk import RiskAnalyzer
    from aurelius.providers.sample import SampleDataProvider

    provider = SampleDataProvider()
    symbol_list = [s.strip() for s in symbols.split(",")]
    end_date = date.fromisoformat(end) if end else date.today()
    start_date = date.fromisoformat(start) if start else end_date - timedelta(days=365)

    console.print("\n[bold blue]Aurelius Risk Analysis[/bold blue]")
    console.print(f"Symbols: [cyan]{', '.join(symbol_list)}[/cyan]")
    console.print(f"Period: {start_date} to {end_date}\n")

    # Fetch returns
    asset_returns = {}
    for sym in symbol_list:
        try:
            df = provider.get_historical_prices(sym, start_date, end_date)
            asset_returns[sym] = df["Close"].pct_change().dropna()
        except Exception as e:
            console.print(f"[yellow]Warning: Could not fetch data for {sym}: {e}[/yellow]")

    if not asset_returns:
        console.print("[red]No data available for analysis.[/red]")
        sys.exit(1)

    # Portfolio returns (equal weight)
    returns_df = pd.DataFrame(asset_returns)
    portfolio_returns = returns_df.mean(axis=1).dropna()

    # Run risk analysis
    risk_analyzer = RiskAnalyzer()

    # VaR
    var_95 = risk_analyzer.calculate_var(portfolio_returns, 0.95, "historical", 1, 100_000)
    var_99 = risk_analyzer.calculate_var(portfolio_returns, 0.99, "historical", 1, 100_000)
    param_95 = risk_analyzer.calculate_var(portfolio_returns, 0.95, "parametric", 1, 100_000)
    param_99 = risk_analyzer.calculate_var(portfolio_returns, 0.99, "parametric", 1, 100_000)

    # Concentration
    weights_dict = {s: 1.0 / len(symbol_list) for s in symbol_list}
    concentration = risk_analyzer.calculate_concentration(weights_dict)

    # Correlation
    corr = risk_analyzer.calculate_correlation_matrix(asset_returns)

    if json_output:
        output = {
            "var_historical_95": var_95.var_value,
            "var_historical_99": var_99.var_value,
            "var_parametric_95": param_95.var_value,
            "var_parametric_99": param_99.var_value,
            "cvar_95": var_95.cvar_value,
            "cvar_99": var_99.cvar_value,
            "concentration": concentration,
            "correlation": corr.model_dump(),
        }
        click.echo(json.dumps(output, indent=2))
        return

    # Display
    table = Table(title="Risk Metrics ($100k portfolio)", box=box.ROUNDED)
    table.add_column("Metric", style="dim")
    table.add_column("Value", justify="right")

    metrics = [
        ("Historical VaR (95%)", f"${var_95.var_value:,.0f}"),
        ("Historical VaR (99%)", f"${var_99.var_value:,.0f}"),
        ("Parametric VaR (95%)", f"${param_95.var_value:,.0f}"),
        ("Parametric VaR (99%)", f"${param_99.var_value:,.0f}"),
        ("CVaR / ES (95%)", f"${var_95.cvar_value:,.0f}"),
        ("CVaR / ES (99%)", f"${var_99.cvar_value:,.0f}"),
        ("---", "---"),
        ("HHI Concentration", f"{concentration['herfindahl_index']:.4f}"),
        ("Effective Positions", f"{concentration['effective_positions']:.1f}"),
        ("Max Position Weight", f"{concentration['max_position_weight']:.1%}"),
        ("Top 3 Concentration", f"{concentration['top_3_concentration']:.1%}"),
        ("---", "---"),
        ("Correlation Matrix", ""),
    ]

    for label, value in metrics:
        if label == "---":
            table.add_section()
        elif label == "Correlation Matrix":
            table.add_row(label, "")
            for i, sym1 in enumerate(corr.assets):
                for j, sym2 in enumerate(corr.assets):
                    if j > i:
                        table.add_row(
                            f"  {sym1} / {sym2}",
                            f"{corr.matrix[i][j]:.3f}",
                        )
        else:
            table.add_row(label, value)

    console.print(table)


@cli.command()
@click.option("--symbol", "-s", default="AAPL", help="Asset symbol")
@click.option("--start", default=None, help="Start date (YYYY-MM-DD)")
@click.option("--end", default=None, help="End date (YYYY-MM-DD)")
@click.option("--json-output", is_flag=True, help="Output as JSON")
def analyze(symbol, start, end, json_output):
    """Analyze an individual asset."""
    from aurelius.analytics.calculator import PortfolioCalculator
    from aurelius.analytics.risk import RiskAnalyzer
    from aurelius.providers.sample import SampleDataProvider

    provider = SampleDataProvider()
    end_date = date.fromisoformat(end) if end else date.today()
    start_date = date.fromisoformat(start) if start else end_date - timedelta(days=365)

    console.print(f"\n[bold blue]Aurelius Asset Analysis: {symbol}[/bold blue]\n")

    try:
        df = provider.get_historical_prices(symbol, start_date, end_date)
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)

    returns = df["Close"].pct_change().dropna()
    calc = PortfolioCalculator()
    risk = RiskAnalyzer()

    metrics = calc.calculate_metrics(returns)
    var = risk.calculate_var(returns, 0.95, "historical", 1, 100_000)

    if json_output:
        click.echo(
            json.dumps(
                {
                    "symbol": symbol,
                    "total_return": metrics.total_return,
                    "annualized_return": metrics.annualized_return,
                    "sharpe_ratio": metrics.sharpe_ratio,
                    "sortino_ratio": metrics.sortino_ratio,
                    "max_drawdown": metrics.max_drawdown,
                    "volatility": metrics.volatility,
                    "annualized_volatility": metrics.annualized_volatility,
                    "var_95": var.var_value,
                },
                indent=2,
            )
        )
        return

    table = Table(title=f"Asset Analysis: {symbol}", box=box.ROUNDED)
    table.add_column("Metric", style="dim")
    table.add_column("Value", justify="right")

    rows = [
        ("Total Return", f"{metrics.total_return:.2%}"),
        ("Annualized Return", f"{metrics.annualized_return:.2%}"),
        ("Sharpe Ratio", f"{metrics.sharpe_ratio:.3f}"),
        ("Sortino Ratio", f"{metrics.sortino_ratio:.3f}"),
        ("Max Drawdown", f"{metrics.max_drawdown:.2%}"),
        ("Volatility (daily)", f"{metrics.volatility:.2%}"),
        ("Volatility (annual)", f"{metrics.annualized_volatility:.2%}"),
        ("VaR (95%, $100k)", f"${var.var_value:,.0f}"),
        ("CVaR (95%, $100k)", f"${var.cvar_value:,.0f}"),
        ("Skewness", f"{metrics.skewness:.3f}"),
        ("Kurtosis", f"{metrics.kurtosis:.3f}"),
    ]

    for label, value in rows:
        table.add_row(label, value)

    console.print(table)


@cli.command()
def strategies():
    """List available strategies."""
    from aurelius.backtesting.strategies import STRATEGY_REGISTRY

    table = Table(title="Available Strategies", box=box.ROUNDED)
    table.add_column("Name", style="cyan")
    table.add_column("Description")
    table.add_column("Parameters")

    for name, cls in STRATEGY_REGISTRY.items():
        instance = cls()
        params = getattr(instance, "params", {})
        param_str = json.dumps(params) if params else "None"
        table.add_row(name, instance.description, param_str)

    console.print(table)


@cli.command()
@click.option("--host", default="0.0.0.0", help="Host")
@click.option("--port", default=8000, help="Port")
@click.option("--reload", is_flag=True, help="Enable auto-reload")
def serve(host, port, reload):
    """Start the API server."""
    import uvicorn

    console.print("\n[bold blue]Starting Aurelius API[/bold blue]")
    console.print(f"Server: http://{host}:{port}")
    console.print(f"Docs: http://{host}:{port}/docs\n")

    uvicorn.run(
        "aurelius.api.app:create_app",
        factory=True,
        host=host,
        port=port,
        reload=reload,
    )


if __name__ == "__main__":
    cli()

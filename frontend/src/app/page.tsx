'use client';

import React, { useState, useEffect } from 'react';
import { Card, MetricCard, LoadingCard, ErrorCard } from '@/components/Card';
import { EquityCurveChart, AllocationPieChart } from '@/components/Charts';
import { api, type MetricsData, type RiskData, type BacktestData, type AllocationData } from '@/lib/api';

const SAMPLE_SYMBOLS = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'JPM', 'JNJ', 'GLD'];

export default function Dashboard() {
  const [metrics, setMetrics] = useState<MetricsData | null>(null);
  const [risk, setRisk] = useState<RiskData | null>(null);
  const [backtest, setBacktest] = useState<BacktestData | null>(null);
  const [allocations, setAllocations] = useState<AllocationData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        const weights = [0.2, 0.15, 0.15, 0.1, 0.1, 0.1, 0.1, 0.1];

        const [metricsRes, riskRes, backtestRes] = await Promise.all([
          api.getMetrics(SAMPLE_SYMBOLS, weights),
          api.getRiskReport(SAMPLE_SYMBOLS, weights),
          api.runBacktest({
            symbol: 'AAPL',
            strategy: 'sma-cross',
            start_date: '2022-01-01',
            end_date: '2024-01-01',
            initial_capital: 100_000,
          }),
        ]);

        setMetrics(metricsRes);
        setRisk(riskRes);

        // Build allocations from risk data
        const allocData = SAMPLE_SYMBOLS.map((sym, i) => ({
          asset: sym,
          weight: weights[i],
          value: 100_000 * weights[i],
          pnl: 0,
          asset_class: 'equity',
          sector: '',
        }));
        setAllocations(allocData);
        setBacktest(backtestRes);
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Failed to load dashboard data');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6 animate-fade-in">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Dashboard</h1>
          <p className="text-sm text-muted-foreground mt-1">Portfolio overview and key metrics</p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          {[...Array(8)].map((_, i) => <LoadingCard key={i} />)}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="space-y-6">
        <h1 className="text-2xl font-bold tracking-tight">Dashboard</h1>
        <ErrorCard message={error} />
      </div>
    );
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Dashboard</h1>
        <p className="text-sm text-muted-foreground mt-1">Portfolio overview and key metrics</p>
      </div>

      {/* Key Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard
          label="Portfolio Value"
          value="$100,000"
          prefix=""
        />
        <MetricCard
          label="Total Return"
          value={`${(metrics?.total_return ?? 0) * 100}%`}
          change={(metrics?.annualized_return ?? 0) * 100}
        />
        <MetricCard
          label="Sharpe Ratio"
          value={`${(metrics?.sharpe_ratio ?? 0).toFixed(3)}`}
        />
        <MetricCard
          label="Max Drawdown"
          value={`${((metrics?.max_drawdown ?? 0) * 100).toFixed(2)}%`}
        />
        <MetricCard
          label="Portfolio Volatility"
          value={`${((metrics?.annualized_volatility ?? 0) * 100).toFixed(2)}%`}
        />
        <MetricCard
          label="Value at Risk (95%)"
          value={`$${(risk?.historical_var_95 ?? 0).toLocaleString()}`}
          prefix=""
        />
        <MetricCard
          label="Sortino Ratio"
          value={`${(metrics?.sortino_ratio ?? 0).toFixed(3)}`}
        />
        <MetricCard
          label="Calmar Ratio"
          value={`${(metrics?.calmar_ratio ?? 0).toFixed(3)}`}
        />
      </div>

      {/* Charts Row */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
        {/* Equity Curve */}
        <Card title="Equity Curve" subtitle="SMA Cross Strategy on AAPL" className="lg:col-span-2">
          {backtest && (
            <EquityCurveChart
              data={backtest.equity_curve.map((ep) => ({
                date: ep.date,
                equity: ep.equity,
              }))}
              height={300}
            />
          )}
        </Card>

        {/* Allocation */}
        <Card title="Allocation" subtitle="Portfolio Distribution">
          <AllocationPieChart
            data={allocations.map((a) => ({
              name: a.asset,
              value: a.value,
              weight: a.weight,
            }))}
            height={300}
          />
        </Card>
      </div>

      {/* Bottom Row */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Backtest Results */}
        {backtest && (
          <Card title="Backtest Summary" subtitle="SMA Cross on AAPL">
            <div className="space-y-3">
              {[
                ['Strategy', backtest.strategy],
                ['Total Return', `${(backtest.total_return * 100).toFixed(2)}%`],
                ['Sharpe Ratio', backtest.sharpe_ratio.toFixed(3)],
                ['Max Drawdown', `${(backtest.max_drawdown * 100).toFixed(2)}%`],
                ['Win Rate', `${(backtest.win_rate * 100).toFixed(1)}%`],
                ['Total Trades', `${backtest.total_trades}`],
                ['Final Equity', `$${backtest.final_equity.toLocaleString()}`],
              ].map(([label, value]) => (
                <div key={label} className="flex justify-between items-center text-sm">
                  <span className="text-muted-foreground">{label}</span>
                  <span className="font-mono font-medium">{value}</span>
                </div>
              ))}
            </div>
          </Card>
        )}

        {/* Risk Summary */}
        {risk && (
          <Card title="Risk Summary" subtitle="Key risk metrics">
            <div className="space-y-3">
              {[
                ['Volatility (annual)', `${(risk.volatility * 100).toFixed(2)}%`],
                ['VaR (95%)', `$${risk.historical_var_95.toLocaleString()}`],
                ['VaR (99%)', `$${risk.historical_var_99.toLocaleString()}`],
                ['CVaR / ES (95%)', `$${risk.conditional_var_95.toLocaleString()}`],
                ['Downside Deviation', `${(risk.downside_deviation * 100).toFixed(2)}%`],
                ['HHI Concentration', risk.herfindahl_index.toFixed(4)],
                ['Effective Positions', risk.concentration_index.toFixed(1)],
              ].map(([label, value]) => (
                <div key={label} className="flex justify-between items-center text-sm">
                  <span className="text-muted-foreground">{label}</span>
                  <span className="font-mono font-medium">{value}</span>
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}

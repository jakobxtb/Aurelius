'use client';

import React, { useState, useEffect } from 'react';
import { Card, LoadingCard, ErrorCard } from '@/components/Card';
import { EquityCurveChart, DrawdownChart } from '@/components/Charts';
import { api, type BacktestData } from '@/lib/api';

export default function BacktestsPage() {
  const [result, setResult] = useState<BacktestData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [strategy, setStrategy] = useState('sma-cross');
  const [symbol, setSymbol] = useState('AAPL');
  const [running, setRunning] = useState(false);

  useEffect(() => {
    runBacktest();
  }, []);

  async function runBacktest() {
    try {
      setRunning(true);
      setLoading(true);
      setError(null);
      const res = await api.runBacktest({
        symbol,
        strategy,
        start_date: '2022-01-01',
        end_date: '2024-01-01',
        initial_capital: 100_000,
      });
      setResult(res);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Backtest failed');
    } finally {
      setLoading(false);
      setRunning(false);
    }
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Backtests</h1>
        <p className="text-sm text-muted-foreground mt-1">Run and analyze strategy backtests</p>
      </div>

      {/* Controls */}
      <Card title="Configure Backtest">
        <div className="flex flex-wrap items-end gap-4">
          <div>
            <label className="text-xs font-medium text-muted-foreground block mb-1">Strategy</label>
            <select
              value={strategy}
              onChange={(e) => setStrategy(e.target.value)}
              className="bg-background border border-border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50"
            >
              <option value="buy-and-hold">Buy & Hold</option>
              <option value="sma-cross">SMA Crossover</option>
              <option value="rsi-reversion">RSI Mean Reversion</option>
              <option value="volatility-sizing">Volatility Sizing</option>
            </select>
          </div>
          <div>
            <label className="text-xs font-medium text-muted-foreground block mb-1">Symbol</label>
            <select
              value={symbol}
              onChange={(e) => setSymbol(e.target.value)}
              className="bg-background border border-border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50"
            >
              {['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'JPM', 'JNJ', 'GLD', 'BTC-USD'].map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
          <button
            onClick={runBacktest}
            disabled={running}
            className="bg-primary text-primary-foreground px-4 py-2 rounded-lg text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
          >
            {running ? 'Running...' : 'Run Backtest'}
          </button>
        </div>
      </Card>

      {loading && <LoadingCard />}

      {error && <ErrorCard message={error} />}

      {result && !loading && (
        <>
          {/* Metrics */}
          <div className="grid grid-cols-2 md:grid-cols-4 lg:grid-cols-6 gap-4">
            {[
              ['Final Equity', `$${result.final_equity.toLocaleString()}`],
              ['Total Return', `${(result.total_return * 100).toFixed(2)}%`],
              ['Sharpe Ratio', result.sharpe_ratio.toFixed(3)],
              ['Sortino Ratio', result.sortino_ratio.toFixed(3)],
              ['Max Drawdown', `${(result.max_drawdown * 100).toFixed(2)}%`],
              ['Calmar Ratio', result.calmar_ratio.toFixed(3)],
              ['Total Trades', `${result.total_trades}`],
              ['Win Rate', `${(result.win_rate * 100).toFixed(1)}%`],
              ['Profit Factor', result.profit_factor.toFixed(2)],
              ['Volatility', `${(result.annualized_volatility * 100).toFixed(2)}%`],
              ['Alpha', result.alpha.toFixed(4)],
              ['Beta', result.beta.toFixed(3)],
            ].map(([label, value]) => (
              <div key={label} className="rounded-xl border border-border bg-card p-4">
                <p className="text-xs text-muted-foreground">{label}</p>
                <p className="text-lg font-bold font-mono mt-1">{value}</p>
              </div>
            ))}
          </div>

          {/* Charts */}
          <Card title="Equity Curve" subtitle={`${result.strategy} on ${result.symbol}`}>
            <EquityCurveChart
              data={result.equity_curve.map((ep) => ({
                date: ep.date,
                equity: ep.equity,
              }))}
              height={350}
            />
          </Card>

          <Card title="Drawdown" subtitle="Portfolio drawdown over time">
            <DrawdownChart
              data={result.equity_curve.map((ep) => ({
                date: ep.date,
                drawdown: ep.drawdown,
              }))}
              height={250}
            />
          </Card>

          {/* Trade Log */}
          {result.trades.length > 0 && (
            <Card title="Trade Log" subtitle={`${result.trades.length} trades`}>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead>
                    <tr className="text-left text-muted-foreground border-b border-border">
                      <th className="pb-3 font-medium">Date</th>
                      <th className="pb-3 font-medium">Side</th>
                      <th className="pb-3 font-medium text-right">Qty</th>
                      <th className="pb-3 font-medium text-right">Price</th>
                      <th className="pb-3 font-medium text-right">Value</th>
                      <th className="pb-3 font-medium text-right">P&L</th>
                      <th className="pb-3 font-medium">Reason</th>
                    </tr>
                  </thead>
                  <tbody>
                    {result.trades.map((trade, i) => (
                      <tr key={i} className="border-b border-border/50 hover:bg-muted/50">
                        <td className="py-2.5 font-mono text-xs">{trade.timestamp}</td>
                        <td className={`py-2.5 font-medium ${trade.side === 'buy' ? 'text-positive' : 'text-negative'}`}>
                          {trade.side.toUpperCase()}
                        </td>
                        <td className="py-2.5 text-right font-mono">{trade.quantity.toFixed(4)}</td>
                        <td className="py-2.5 text-right font-mono">${trade.price.toLocaleString()}</td>
                        <td className="py-2.5 text-right font-mono">${trade.value.toLocaleString()}</td>
                        <td className={`py-2.5 text-right font-mono ${trade.pnl >= 0 ? 'text-positive' : 'text-negative'}`}>
                          ${trade.pnl.toLocaleString()}
                        </td>
                        <td className="py-2.5 text-xs text-muted-foreground max-w-[200px] truncate">{trade.reason}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </Card>
          )}
        </>
      )}
    </div>
  );
}

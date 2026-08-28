'use client';

import React, { useState, useEffect } from 'react';
import { Card, LoadingCard, ErrorCard } from '@/components/Card';
import { api, type BacktestData, type TradeData } from '@/lib/api';

export default function TradesPage() {
  const [trades, setTrades] = useState<TradeData[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [strategy, setStrategy] = useState('sma-cross');
  const [symbol, setSymbol] = useState('AAPL');

  useEffect(() => {
    loadTrades();
  }, []);

  async function loadTrades() {
    try {
      setLoading(true);
      const res = await api.runBacktest({
        symbol,
        strategy,
        start_date: '2022-01-01',
        end_date: '2024-01-01',
        initial_capital: 100_000,
      });
      setTrades(res.trades);
    } catch (e) {
      setError(e instanceof Error ? e.message : 'Failed to load trades');
    } finally {
      setLoading(false);
    }
  }

  const totalPnl = trades.reduce((sum, t) => sum + t.pnl, 0);
  const totalCommission = trades.reduce((sum, t) => sum + t.commission, 0);
  const totalSlippage = trades.reduce((sum, t) => sum + t.slippage, 0);
  const buyTrades = trades.filter((t) => t.side === 'buy').length;
  const sellTrades = trades.filter((t) => t.side === 'sell').length;

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Trade Log</h1>
        <p className="text-sm text-muted-foreground mt-1">Detailed trade history and execution log</p>
      </div>

      {/* Controls */}
      <Card>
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
              {['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'JPM', 'JNJ', 'GLD'].map((s) => (
                <option key={s} value={s}>{s}</option>
              ))}
            </select>
          </div>
          <button
            onClick={loadTrades}
            disabled={loading}
            className="bg-primary text-primary-foreground px-4 py-2 rounded-lg text-sm font-medium hover:opacity-90 transition-opacity disabled:opacity-50"
          >
            Load Trades
          </button>
        </div>
      </Card>

      {loading && <LoadingCard />}
      {error && <ErrorCard message={error} />}

      {!loading && !error && (
        <>
          {/* Summary */}
          <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
            {[
              ['Total Trades', `${trades.length}`],
              ['Buy Trades', `${buyTrades}`],
              ['Sell Trades', `${sellTrades}`],
              ['Total P&L', `$${totalPnl.toLocaleString()}`],
              ['Total Costs', `$${(totalCommission + totalSlippage).toFixed(2)}`],
            ].map(([label, value]) => (
              <div key={label} className="rounded-xl border border-border bg-card p-4">
                <p className="text-xs text-muted-foreground">{label}</p>
                <p className="text-lg font-bold font-mono mt-1">{value}</p>
              </div>
            ))}
          </div>

          {/* Trade Table */}
          <Card title="Trade History" subtitle={`${trades.length} total trades`}>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-muted-foreground border-b border-border">
                    <th className="pb-3 font-medium">Date</th>
                    <th className="pb-3 font-medium">Side</th>
                    <th className="pb-3 font-medium">Symbol</th>
                    <th className="pb-3 font-medium text-right">Quantity</th>
                    <th className="pb-3 font-medium text-right">Price</th>
                    <th className="pb-3 font-medium text-right">Value</th>
                    <th className="pb-3 font-medium text-right">Commission</th>
                    <th className="pb-3 font-medium text-right">Slippage</th>
                    <th className="pb-3 font-medium text-right">P&L</th>
                    <th className="pb-3 font-medium">Reason</th>
                  </tr>
                </thead>
                <tbody>
                  {trades.map((trade, i) => (
                    <tr key={i} className="border-b border-border/50 hover:bg-muted/50 transition-colors">
                      <td className="py-3 font-mono text-xs">{trade.timestamp}</td>
                      <td className={`py-3 font-medium ${trade.side === 'buy' ? 'text-positive' : 'text-negative'}`}>
                        {trade.side.toUpperCase()}
                      </td>
                      <td className="py-3">{trade.symbol}</td>
                      <td className="py-3 text-right font-mono">{trade.quantity.toFixed(4)}</td>
                      <td className="py-3 text-right font-mono">${trade.price.toLocaleString()}</td>
                      <td className="py-3 text-right font-mono">${trade.value.toLocaleString()}</td>
                      <td className="py-3 text-right font-mono text-muted-foreground">${trade.commission.toFixed(2)}</td>
                      <td className="py-3 text-right font-mono text-muted-foreground">${trade.slippage.toFixed(2)}</td>
                      <td className={`py-3 text-right font-mono ${trade.pnl >= 0 ? 'text-positive' : 'text-negative'}`}>
                        {trade.pnl !== 0 ? `$${trade.pnl.toLocaleString()}` : '—'}
                      </td>
                      <td className="py-3 text-xs text-muted-foreground max-w-[200px] truncate">{trade.reason}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </Card>
        </>
      )}
    </div>
  );
}

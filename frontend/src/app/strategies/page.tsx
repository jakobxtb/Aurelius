'use client';

import React, { useState, useEffect } from 'react';
import { Card, LoadingCard, ErrorCard } from '@/components/Card';
import { api, type StrategyInfo } from '@/lib/api';

export default function StrategiesPage() {
  const [strategies, setStrategies] = useState<StrategyInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const res = await api.getStrategies();
        setStrategies(res);
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Failed to load strategies');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) return <div className="space-y-6"><h1 className="text-2xl font-bold tracking-tight">Strategies</h1><LoadingCard /></div>;
  if (error) return <><h1 className="text-2xl font-bold tracking-tight">Strategies</h1><ErrorCard message={error} /></>;

  const descriptions: Record<string, { details: string; params: string[] }> = {
    'buy-and-hold': {
      details: 'The simplest passive strategy. Invests the entire portfolio on day one and holds until the end of the backtest period. Serves as a baseline benchmark for active strategies.',
      params: ['No configurable parameters'],
    },
    'sma-cross': {
      details: 'Trend-following strategy based on Simple Moving Average crossovers. Generates a BUY signal when the fast SMA crosses above the slow SMA (golden cross), and a SELL signal on the reverse (death cross).',
      params: ['fast_period (default: 20)', 'slow_period (default: 50)'],
    },
    'rsi-reversion': {
      details: 'Mean reversion strategy using the Relative Strength Index. Buys when RSI crosses above the oversold level and sells when it reaches overbought. Works best in range-bound markets.',
      params: ['rsi_period (default: 14)', 'oversold (default: 30)', 'overbought (default: 70)'],
    },
    'volatility-sizing': {
      details: 'Risk-parity approach that adjusts position size inversely proportional to recent realized volatility. Higher volatility → smaller position, lower volatility → larger position, targeting a constant risk exposure.',
      params: ['lookback (default: 20)', 'target_vol (default: 0.15)', 'max_leverage (default: 1.0)'],
    },
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Strategies</h1>
        <p className="text-sm text-muted-foreground mt-1">Available backtesting strategies</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {strategies.map((strat) => (
          <Card key={strat.name}>
            <div className="space-y-3">
              <div className="flex items-center gap-2">
                <span className="text-lg">
                  {strat.name === 'buy-and-hold' ? '🏦' :
                   strat.name === 'sma-cross' ? '📈' :
                   strat.name === 'rsi-reversion' ? '🔄' : '⚖️'}
                </span>
                <h3 className="font-semibold">{strat.name}</h3>
              </div>
              <p className="text-sm text-muted-foreground">{descriptions[strat.name]?.details ?? strat.description}</p>
              <div className="border-t border-border pt-3">
                <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider mb-2">Parameters</p>
                <ul className="space-y-1">
                  {(descriptions[strat.name]?.params ?? []).map((p) => (
                    <li key={p} className="text-sm font-mono text-muted-foreground">• {p}</li>
                  ))}
                </ul>
              </div>
            </div>
          </Card>
        ))}
      </div>

      <Card title="Writing Custom Strategies" subtitle="Extend Aurelius with your own strategies">
        <div className="text-sm text-muted-foreground space-y-3">
          <p>Create a new strategy by subclassing <code className="bg-muted px-1.5 py-0.5 rounded text-xs font-mono">BacktestStrategy</code>:</p>
          <pre className="bg-background border border-border rounded-lg p-4 overflow-x-auto text-xs font-mono">
{`from aurelius.backtesting.engine import BacktestStrategy, Order
from aurelius.models.backtest import SignalType

class MyStrategy(BacktestStrategy):
    name = "my-strategy"
    description = "My custom strategy"

    def initialize(self, data):
        # Pre-compute indicators
        self.sma = data["Close"].rolling(20).mean()

    def generate_signals(self, data, idx, position, equity):
        if idx < 1:
            return None
        if data["Close"].iloc[idx] > self.sma.iloc[idx] and position.is_flat:
            qty = self.position_size(data["Close"].iloc[idx], equity)
            return Order(
                signal=SignalType.BUY,
                symbol="",
                quantity=qty,
                price=data["Close"].iloc[idx],
                reason="Price above SMA",
            )
        return None`}
          </pre>
          <p>Register it in <code className="bg-muted px-1.5 py-0.5 rounded text-xs font-mono">aurelius/backtesting/strategies/__init__.py</code> to make it available via the API and CLI.</p>
        </div>
      </Card>
    </div>
  );
}

'use client';

import React, { useState, useEffect } from 'react';
import { Card, MetricCard, LoadingCard, ErrorCard } from '@/components/Card';
import { CorrelationHeatmap } from '@/components/Charts';
import { api, type RiskData } from '@/lib/api';

const SAMPLE_SYMBOLS = ['AAPL', 'MSFT', 'GOOGL', 'AMZN', 'NVDA', 'JPM', 'JNJ', 'GLD'];

export default function RiskPage() {
  const [risk, setRisk] = useState<RiskData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const weights = [0.2, 0.15, 0.15, 0.1, 0.1, 0.1, 0.1, 0.1];
        const res = await api.getRiskReport(SAMPLE_SYMBOLS, weights);
        setRisk(res);
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Failed to load risk data');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <h1 className="text-2xl font-bold tracking-tight">Risk Analysis</h1>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">{[...Array(8)].map((_, i) => <LoadingCard key={i} />)}</div>
      </div>
    );
  }

  if (error) return <><h1 className="text-2xl font-bold tracking-tight">Risk Analysis</h1><ErrorCard message={error} /></>;

  const corrAssets = Object.keys(risk?.correlation_matrix ?? {});
  const corrMatrix = corrAssets.map((a) => {
    const row = risk!.correlation_matrix[a];
    return corrAssets.map((b) => row?.[b] ?? 0);
  });

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Risk Analysis</h1>
        <p className="text-sm text-muted-foreground mt-1">Comprehensive risk metrics and analysis</p>
      </div>

      {/* VaR Metrics */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <MetricCard label="VaR Historical (95%)" value={`$${(risk?.historical_var_95 ?? 0).toLocaleString()}`} />
        <MetricCard label="VaR Historical (99%)" value={`$${(risk?.historical_var_99 ?? 0).toLocaleString()}`} />
        <MetricCard label="VaR Parametric (95%)" value={`$${(risk?.parametric_var_95 ?? 0).toLocaleString()}`} />
        <MetricCard label="CVaR / ES (95%)" value={`$${(risk?.conditional_var_95 ?? 0).toLocaleString()}`} />
        <MetricCard label="Volatility (Annual)" value={`${((risk?.volatility ?? 0) * 100).toFixed(2)}%`} />
        <MetricCard label="Downside Deviation" value={`${((risk?.downside_deviation ?? 0) * 100).toFixed(2)}%`} />
        <MetricCard label="Beta" value={`${(risk?.beta ?? 0).toFixed(3)}`} />
        <MetricCard label="HHI Concentration" value={`${(risk?.herfindahl_index ?? 0).toFixed(4)}`} />
      </div>

      {/* Risk Details */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card title="Value at Risk Details" subtitle="95% and 99% confidence levels">
          <div className="space-y-4">
            <div>
              <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-3">Historical VaR</h4>
              <div className="space-y-2">
                {[
                  ['95% (1-day)', `$${(risk?.historical_var_95 ?? 0).toLocaleString()}`],
                  ['99% (1-day)', `$${(risk?.historical_var_99 ?? 0).toLocaleString()}`],
                  ['CVaR 95%', `$${(risk?.conditional_var_95 ?? 0).toLocaleString()}`],
                  ['CVaR 99%', `$${(risk?.conditional_var_99 ?? 0).toLocaleString()}`],
                ].map(([label, value]) => (
                  <div key={label} className="flex justify-between text-sm">
                    <span className="text-muted-foreground">{label}</span>
                    <span className="font-mono">{value}</span>
                  </div>
                ))}
              </div>
            </div>
            <div className="border-t border-border pt-4">
              <h4 className="text-xs font-semibold text-muted-foreground uppercase tracking-wider mb-3">Parametric VaR</h4>
              <div className="space-y-2">
                {[
                  ['95% (1-day)', `$${(risk?.parametric_var_95 ?? 0).toLocaleString()}`],
                  ['99% (1-day)', `$${(risk?.parametric_var_99 ?? 0).toLocaleString()}`],
                ].map(([label, value]) => (
                  <div key={label} className="flex justify-between text-sm">
                    <span className="text-muted-foreground">{label}</span>
                    <span className="font-mono">{value}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </Card>

        <Card title="Concentration Analysis" subtitle="Portfolio concentration metrics">
          <div className="space-y-4">
            {[
              ['Number of Positions', `${risk?.num_positions ?? 0}`],
              ['HHI Index', `${(risk?.herfindahl_index ?? 0).toFixed(4)}`],
              ['Effective Positions', `${(risk?.concentration_index ?? 0).toFixed(1)}`],
              ['Max Position Weight', `${((risk?.max_position_weight ?? 0) * 100).toFixed(1)}%`],
            ].map(([label, value]) => (
              <div key={label} className="flex justify-between items-center text-sm py-2 border-b border-border/50">
                <span className="text-muted-foreground">{label}</span>
                <span className="font-mono font-medium">{value}</span>
              </div>
            ))}
          </div>
        </Card>
      </div>

      {/* Correlation Matrix */}
      {corrAssets.length > 0 && (
        <Card title="Correlation Matrix" subtitle="Cross-asset correlation analysis">
          <CorrelationHeatmap assets={corrAssets} matrix={corrMatrix} />
        </Card>
      )}
    </div>
  );
}

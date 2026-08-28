'use client';

import React, { useState, useEffect } from 'react';
import { Card, LoadingCard, ErrorCard } from '@/components/Card';
import { AllocationPieChart, CorrelationHeatmap } from '@/components/Charts';
import { api, type PortfolioData, type AllocationData, type RiskData } from '@/lib/api';

const SAMPLE_POSITIONS = [
  { symbol: 'AAPL', name: 'Apple Inc.', quantity: 150, avg_cost_basis: 165.50, current_price: 192.50, asset_class: 'equity', sector: 'Technology' },
  { symbol: 'MSFT', name: 'Microsoft', quantity: 80, avg_cost_basis: 310.00, current_price: 375.00, asset_class: 'equity', sector: 'Technology' },
  { symbol: 'GOOGL', name: 'Alphabet', quantity: 200, avg_cost_basis: 125.00, current_price: 140.00, asset_class: 'equity', sector: 'Technology' },
  { symbol: 'AMZN', name: 'Amazon', quantity: 100, avg_cost_basis: 128.00, current_price: 155.00, asset_class: 'equity', sector: 'Consumer Disc.' },
  { symbol: 'NVDA', name: 'NVIDIA', quantity: 50, avg_cost_basis: 450.00, current_price: 720.00, asset_class: 'equity', sector: 'Technology' },
  { symbol: 'JPM', name: 'JPMorgan', quantity: 120, avg_cost_basis: 145.00, current_price: 180.00, asset_class: 'equity', sector: 'Financials' },
  { symbol: 'JNJ', name: 'Johnson & Johnson', quantity: 75, avg_cost_basis: 162.00, current_price: 158.00, asset_class: 'equity', sector: 'Healthcare' },
  { symbol: 'GLD', name: 'Gold ETF', quantity: 60, avg_cost_basis: 175.00, current_price: 195.00, asset_class: 'commodity', sector: 'Commodities' },
];

export default function PortfolioPage() {
  const [portfolio, setPortfolio] = useState<PortfolioData | null>(null);
  const [risk, setRisk] = useState<RiskData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        const [portfolioRes, riskRes] = await Promise.all([
          api.analyzePortfolio(SAMPLE_POSITIONS),
          api.getRiskReport(
            SAMPLE_POSITIONS.map((p) => p.symbol),
            undefined,
          ),
        ]);
        setPortfolio(portfolioRes);
        setRisk(riskRes);
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Failed to load portfolio');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, []);

  if (loading) {
    return (
      <div className="space-y-6">
        <h1 className="text-2xl font-bold tracking-tight">Portfolio</h1>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">{[...Array(4)].map((_, i) => <LoadingCard key={i} />)}</div>
      </div>
    );
  }

  if (error) return <><h1 className="text-2xl font-bold tracking-tight">Portfolio</h1><ErrorCard message={error} /></>;

  const symbols = portfolio?.positions.map((p) => p.symbol) ?? [];
  const corrAssets = Object.keys(risk?.correlation_matrix ?? {});
  const corrMatrix = corrAssets.map((a) => {
    const row = risk!.correlation_matrix[a];
    return corrAssets.map((b) => row?.[b] ?? 0);
  });

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Portfolio</h1>
        <p className="text-sm text-muted-foreground mt-1">
          {portfolio?.num_positions ?? 0} positions • Total value: ${(portfolio?.total_value ?? 0).toLocaleString()}
        </p>
      </div>

      {/* Positions Table */}
      <Card title="Holdings" subtitle="Current positions and P&L">
        <div className="overflow-x-auto">
          <table className="w-full text-sm">
            <thead>
              <tr className="text-left text-muted-foreground border-b border-border">
                <th className="pb-3 font-medium">Symbol</th>
                <th className="pb-3 font-medium text-right">Qty</th>
                <th className="pb-3 font-medium text-right">Avg Cost</th>
                <th className="pb-3 font-medium text-right">Price</th>
                <th className="pb-3 font-medium text-right">Market Value</th>
                <th className="pb-3 font-medium text-right">P&L</th>
                <th className="pb-3 font-medium text-right">Weight</th>
              </tr>
            </thead>
            <tbody>
              {portfolio?.positions.map((pos) => (
                <tr key={pos.symbol} className="border-b border-border/50 hover:bg-muted/50 transition-colors">
                  <td className="py-3">
                    <div className="font-medium">{pos.symbol}</div>
                    <div className="text-xs text-muted-foreground">{pos.name}</div>
                  </td>
                  <td className="py-3 text-right font-mono">{pos.quantity}</td>
                  <td className="py-3 text-right font-mono">${pos.avg_cost_basis.toLocaleString()}</td>
                  <td className="py-3 text-right font-mono">${pos.current_price.toLocaleString()}</td>
                  <td className="py-3 text-right font-mono">${pos.market_value.toLocaleString()}</td>
                  <td className={`py-3 text-right font-mono ${pos.unrealized_pnl >= 0 ? 'text-positive' : 'text-negative'}`}>
                    ${pos.unrealized_pnl.toLocaleString()}
                  </td>
                  <td className="py-3 text-right font-mono">{(pos.weight * 100).toFixed(1)}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </Card>

      {/* Allocation and Correlation */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <Card title="Asset Allocation" subtitle="Portfolio distribution">
          <AllocationPieChart
            data={portfolio?.positions.map((p) => ({
              name: p.symbol,
              value: p.market_value,
              weight: p.weight,
            })) ?? []}
          />
        </Card>

        <Card title="Correlation Matrix" subtitle="Cross-asset correlations">
          {corrAssets.length > 0 ? (
            <CorrelationHeatmap assets={corrAssets} matrix={corrMatrix} />
          ) : (
            <p className="text-sm text-muted-foreground text-center py-8">No correlation data</p>
          )}
        </Card>
      </div>
    </div>
  );
}

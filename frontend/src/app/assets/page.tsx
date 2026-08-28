'use client';

import React, { useState, useEffect } from 'react';
import { Card, MetricCard, LoadingCard, ErrorCard } from '@/components/Card';
import { EquityCurveChart } from '@/components/Charts';
import { api, type OHLCVData } from '@/lib/api';

const AVAILABLE_ASSETS = [
  { symbol: 'AAPL', name: 'Apple Inc.', sector: 'Technology' },
  { symbol: 'MSFT', name: 'Microsoft Corporation', sector: 'Technology' },
  { symbol: 'GOOGL', name: 'Alphabet Inc.', sector: 'Technology' },
  { symbol: 'AMZN', name: 'Amazon.com Inc.', sector: 'Consumer Disc.' },
  { symbol: 'NVDA', name: 'NVIDIA Corporation', sector: 'Technology' },
  { symbol: 'JPM', name: 'JPMorgan Chase & Co.', sector: 'Financials' },
  { symbol: 'JNJ', name: 'Johnson & Johnson', sector: 'Healthcare' },
  { symbol: 'GLD', name: 'SPDR Gold Shares', sector: 'Commodities' },
  { symbol: 'BTC-USD', name: 'Bitcoin USD', sector: 'Crypto' },
];

export default function AssetsPage() {
  const [selected, setSelected] = useState('AAPL');
  const [prices, setPrices] = useState<OHLCVData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    async function load() {
      try {
        setLoading(true);
        setError(null);
        const res = await api.getPrices(selected, '2022-01-01');
        setPrices(res);
      } catch (e) {
        setError(e instanceof Error ? e.message : 'Failed to load asset data');
      } finally {
        setLoading(false);
      }
    }
    load();
  }, [selected]);

  const currentPrice = prices?.data[prices.data.length - 1]?.Close ?? 0;
  const startPrice = prices?.data[0]?.Close ?? 0;
  const totalReturn = startPrice > 0 ? ((currentPrice - startPrice) / startPrice) * 100 : 0;

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Assets</h1>
        <p className="text-sm text-muted-foreground mt-1">Browse and analyze individual assets</p>
      </div>

      {/* Asset Selector */}
      <div className="flex flex-wrap gap-2">
        {AVAILABLE_ASSETS.map((asset) => (
          <button
            key={asset.symbol}
            onClick={() => setSelected(asset.symbol)}
            className={`px-3 py-1.5 rounded-lg text-sm font-medium transition-all ${
              selected === asset.symbol
                ? 'bg-primary text-primary-foreground'
                : 'bg-muted text-muted-foreground hover:text-foreground'
            }`}
          >
            {asset.symbol}
          </button>
        ))}
      </div>

      {loading && <LoadingCard />}
      {error && <ErrorCard message={error} />}

      {prices && !loading && (
        <>
          {/* Asset Info */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
            <MetricCard label="Current Price" value={`$${currentPrice.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`} />
            <MetricCard label="Total Return" value={`${totalReturn.toFixed(2)}%`} change={totalReturn} />
            <MetricCard label="Data Points" value={`${prices.count}`} />
            <MetricCard label="Sector" value={AVAILABLE_ASSETS.find((a) => a.symbol === selected)?.sector ?? ''} />
          </div>

          {/* Price Chart */}
          <Card title={`${selected} Price History`} subtitle="OHLCV data">
            <EquityCurveChart
              data={prices.data.map((d) => ({
                date: d.Date,
                equity: d.Close,
              }))}
              height={400}
            />
          </Card>

          {/* Price Table */}
          <Card title="Recent Prices" subtitle={`Last 20 data points for ${selected}`}>
            <div className="overflow-x-auto">
              <table className="w-full text-sm">
                <thead>
                  <tr className="text-left text-muted-foreground border-b border-border">
                    <th className="pb-3 font-medium">Date</th>
                    <th className="pb-3 font-medium text-right">Open</th>
                    <th className="pb-3 font-medium text-right">High</th>
                    <th className="pb-3 font-medium text-right">Low</th>
                    <th className="pb-3 font-medium text-right">Close</th>
                    <th className="pb-3 font-medium text-right">Volume</th>
                  </tr>
                </thead>
                <tbody>
                  {prices.data.slice(-20).reverse().map((d) => (
                    <tr key={d.Date} className="border-b border-border/50 hover:bg-muted/50">
                      <td className="py-2 font-mono text-xs">{d.Date}</td>
                      <td className="py-2 text-right font-mono">${d.Open.toFixed(2)}</td>
                      <td className="py-2 text-right font-mono">${d.High.toFixed(2)}</td>
                      <td className="py-2 text-right font-mono">${d.Low.toFixed(2)}</td>
                      <td className="py-2 text-right font-mono">${d.Close.toFixed(2)}</td>
                      <td className="py-2 text-right font-mono">{d.Volume.toLocaleString()}</td>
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

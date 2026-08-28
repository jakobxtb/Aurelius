'use client';

import React, { useState } from 'react';
import { Card } from '@/components/Card';

export default function SettingsPage() {
  const [apiUrl, setApiUrl] = useState('http://localhost:8000');
  const [theme, setTheme] = useState('dark');
  const [riskFreeRate, setRiskFreeRate] = useState('5.0');
  const [defaultCommission, setDefaultCommission] = useState('0.1');
  const [defaultSlippage, setDefaultSlippage] = useState('0.05');
  const [saved, setSaved] = useState(false);

  function handleSave() {
    localStorage.setItem('aurelius-api-url', apiUrl);
    localStorage.setItem('aurelius-risk-free-rate', riskFreeRate);
    localStorage.setItem('aurelius-commission', defaultCommission);
    localStorage.setItem('aurelius-slippage', defaultSlippage);
    setSaved(true);
    setTimeout(() => setSaved(false), 2000);
  }

  return (
    <div className="space-y-6 animate-fade-in">
      <div>
        <h1 className="text-2xl font-bold tracking-tight">Settings</h1>
        <p className="text-sm text-muted-foreground mt-1">Configure application defaults</p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <Card title="API Configuration">
          <div className="space-y-4">
            <div>
              <label className="text-xs font-medium text-muted-foreground block mb-1.5">Backend API URL</label>
              <input
                type="text"
                value={apiUrl}
                onChange={(e) => setApiUrl(e.target.value)}
                className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm font-mono focus:outline-none focus:ring-2 focus:ring-primary/50"
                placeholder="http://localhost:8000"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-muted-foreground block mb-1.5">Theme</label>
              <select
                value={theme}
                onChange={(e) => setTheme(e.target.value)}
                className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50"
              >
                <option value="dark">Dark</option>
                <option value="light">Light</option>
                <option value="system">System</option>
              </select>
            </div>
          </div>
        </Card>

        <Card title="Backtest Defaults">
          <div className="space-y-4">
            <div>
              <label className="text-xs font-medium text-muted-foreground block mb-1.5">Risk-Free Rate (%)</label>
              <input
                type="number"
                value={riskFreeRate}
                onChange={(e) => setRiskFreeRate(e.target.value)}
                className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50"
                step="0.1"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-muted-foreground block mb-1.5">Default Commission (%)</label>
              <input
                type="number"
                value={defaultCommission}
                onChange={(e) => setDefaultCommission(e.target.value)}
                className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50"
                step="0.01"
              />
            </div>
            <div>
              <label className="text-xs font-medium text-muted-foreground block mb-1.5">Default Slippage (%)</label>
              <input
                type="number"
                value={defaultSlippage}
                onChange={(e) => setDefaultSlippage(e.target.value)}
                className="w-full bg-background border border-border rounded-lg px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary/50"
                step="0.01"
              />
            </div>
          </div>
        </Card>
      </div>

      {/* System Info */}
      <Card title="System Information">
        <div className="space-y-3">
          {[
            ['Application', 'Aurelius v1.0.0'],
            ['License', 'MIT'],
            ['Python Backend', 'FastAPI + Pandas + NumPy'],
            ['Frontend', 'Next.js 14 + TypeScript + Tailwind CSS'],
            ['Data Provider', 'Sample Data (synthetic)'],
            ['Database', 'PostgreSQL (optional)'],
          ].map(([label, value]) => (
            <div key={label} className="flex justify-between items-center text-sm py-2 border-b border-border/50 last:border-0">
              <span className="text-muted-foreground">{label}</span>
              <span className="font-mono text-xs">{value}</span>
            </div>
          ))}
        </div>
      </Card>

      {/* Save */}
      <div className="flex justify-end">
        <button
          onClick={handleSave}
          className={`px-6 py-2.5 rounded-lg text-sm font-medium transition-all ${
            saved
              ? 'bg-positive text-white'
              : 'bg-primary text-primary-foreground hover:opacity-90'
          }`}
        >
          {saved ? '✓ Saved' : 'Save Settings'}
        </button>
      </div>
    </div>
  );
}

'use client';

import React from 'react';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';

const COLORS = [
  '#3b82f6', '#8b5cf6', '#06b6d4', '#10b981', '#f59e0b',
  '#ef4444', '#ec4899', '#6366f1', '#14b8a6', '#f97316',
];

interface EquityCurveChartProps {
  data: Array<{ date: string; equity: number; benchmark?: number }>;
  height?: number;
}

export function EquityCurveChart({ data, height = 350 }: EquityCurveChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data} margin={{ top: 5, right: 5, left: 5, bottom: 5 }}>
        <defs>
          <linearGradient id="equityGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#3b82f6" stopOpacity={0.3} />
            <stop offset="95%" stopColor="#3b82f6" stopOpacity={0} />
          </linearGradient>
          <linearGradient id="benchmarkGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#6366f1" stopOpacity={0.2} />
            <stop offset="95%" stopColor="#6366f1" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
        <XAxis
          dataKey="date"
          stroke="hsl(var(--muted-foreground))"
          tick={{ fontSize: 11 }}
          tickFormatter={(v) => v.slice(5)}
        />
        <YAxis
          stroke="hsl(var(--muted-foreground))"
          tick={{ fontSize: 11 }}
          tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`}
        />
        <Tooltip
          contentStyle={{
            backgroundColor: 'hsl(var(--card))',
            border: '1px solid hsl(var(--border))',
            borderRadius: '8px',
            fontSize: '12px',
          }}
          formatter={(value: number) => [`$${value.toLocaleString()}`, undefined]}
        />
        <Area
          type="monotone"
          dataKey="equity"
          stroke="#3b82f6"
          strokeWidth={2}
          fill="url(#equityGrad)"
          name="Portfolio"
        />
        {data[0]?.benchmark !== undefined && (
          <Area
            type="monotone"
            dataKey="benchmark"
            stroke="#6366f1"
            strokeWidth={1.5}
            fill="url(#benchmarkGrad)"
            strokeDasharray="5 5"
            name="Benchmark"
          />
        )}
        <Legend />
      </AreaChart>
    </ResponsiveContainer>
  );
}

interface DrawdownChartProps {
  data: Array<{ date: string; drawdown: number }>;
  height?: number;
}

export function DrawdownChart({ data, height = 200 }: DrawdownChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart data={data} margin={{ top: 5, right: 5, left: 5, bottom: 5 }}>
        <defs>
          <linearGradient id="ddGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#ef4444" stopOpacity={0.4} />
            <stop offset="95%" stopColor="#ef4444" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
        <XAxis
          dataKey="date"
          stroke="hsl(var(--muted-foreground))"
          tick={{ fontSize: 11 }}
          tickFormatter={(v) => v.slice(5)}
        />
        <YAxis
          stroke="hsl(var(--muted-foreground))"
          tick={{ fontSize: 11 }}
          tickFormatter={(v) => `${(v * 100).toFixed(0)}%`}
        />
        <Tooltip
          contentStyle={{
            backgroundColor: 'hsl(var(--card))',
            border: '1px solid hsl(var(--border))',
            borderRadius: '8px',
            fontSize: '12px',
          }}
          formatter={(value: number) => [`${(value * 100).toFixed(2)}%`, 'Drawdown']}
        />
        <Area
          type="monotone"
          dataKey="drawdown"
          stroke="#ef4444"
          strokeWidth={1.5}
          fill="url(#ddGrad)"
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}

interface AllocationPieChartProps {
  data: Array<{ name: string; value: number; weight: number }>;
  height?: number;
}

export function AllocationPieChart({ data, height = 300 }: AllocationPieChartProps) {
  return (
    <ResponsiveContainer width="100%" height={height}>
      <PieChart>
        <Pie
          data={data}
          cx="50%"
          cy="50%"
          innerRadius={60}
          outerRadius={100}
          paddingAngle={2}
          dataKey="weight"
          nameKey="name"
          label={({ name, weight }) => `${name} ${(weight * 100).toFixed(1)}%`}
          labelLine={false}
        >
          {data.map((_, index) => (
            <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
          ))}
        </Pie>
        <Tooltip
          contentStyle={{
            backgroundColor: 'hsl(var(--card))',
            border: '1px solid hsl(var(--border))',
            borderRadius: '8px',
            fontSize: '12px',
          }}
          formatter={(value: number) => [`${(value * 100).toFixed(1)}%`, 'Weight']}
        />
      </PieChart>
    </ResponsiveContainer>
  );
}

interface CorrelationHeatmapProps {
  assets: string[];
  matrix: number[][];
}

export function CorrelationHeatmap({ assets, matrix }: CorrelationHeatmapProps) {
  const getColor = (value: number) => {
    if (value >= 0.7) return 'bg-primary/30';
    if (value >= 0.3) return 'bg-primary/15';
    if (value >= -0.3) return 'bg-muted';
    if (value >= -0.7) return 'bg-negative/15';
    return 'bg-negative/30';
  };

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-xs">
        <thead>
          <tr>
            <th className="p-2"></th>
            {assets.map((a) => (
              <th key={a} className="p-2 text-muted-foreground font-medium text-center">{a}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {assets.map((row, i) => (
            <tr key={row}>
              <td className="p-2 text-muted-foreground font-medium">{row}</td>
              {matrix[i]?.map((val, j) => (
                <td key={j} className={`p-2 text-center font-mono ${getColor(val)} rounded`}>
                  {val.toFixed(2)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

'use client';

import React from 'react';
import { clsx } from 'clsx';

interface CardProps {
  children: React.ReactNode;
  className?: string;
  title?: string;
  subtitle?: string;
}

export function Card({ children, className, title, subtitle }: CardProps) {
  return (
    <div className={clsx(
      'rounded-xl border border-border bg-card p-5 animate-fade-in',
      className
    )}>
      {(title || subtitle) && (
        <div className="mb-4">
          {title && <h3 className="text-sm font-semibold text-foreground">{title}</h3>}
          {subtitle && <p className="text-xs text-muted-foreground mt-0.5">{subtitle}</p>}
        </div>
      )}
      {children}
    </div>
  );
}

interface MetricCardProps {
  label: string;
  value: string;
  change?: number;
  prefix?: string;
  suffix?: string;
  className?: string;
}

export function MetricCard({ label, value, change, prefix, suffix, className }: MetricCardProps) {
  return (
    <Card className={className}>
      <p className="text-xs font-medium text-muted-foreground uppercase tracking-wider">{label}</p>
      <p className="text-2xl font-bold mt-1.5 font-mono">
        {prefix}{value}{suffix}
      </p>
      {change !== undefined && (
        <p className={clsx(
          'text-xs font-medium mt-1',
          change >= 0 ? 'text-positive' : 'text-negative'
        )}>
          {change >= 0 ? '↑' : '↓'} {Math.abs(change).toFixed(2)}%
        </p>
      )}
    </Card>
  );
}

interface LoadingCardProps {
  className?: string;
}

export function LoadingCard({ className }: LoadingCardProps) {
  return (
    <Card className={className}>
      <div className="space-y-3">
        <div className="h-3 bg-muted rounded animate-pulse w-1/3" />
        <div className="h-7 bg-muted rounded animate-pulse w-1/2" />
        <div className="h-2 bg-muted rounded animate-pulse w-1/4" />
      </div>
    </Card>
  );
}

interface EmptyCardProps {
  message: string;
  className?: string;
}

export function EmptyCard({ message, className }: EmptyCardProps) {
  return (
    <Card className={className}>
      <div className="flex items-center justify-center py-8 text-muted-foreground text-sm">
        {message}
      </div>
    </Card>
  );
}

interface ErrorCardProps {
  message: string;
  className?: string;
}

export function ErrorCard({ message, className }: ErrorCardProps) {
  return (
    <Card className={className}>
      <div className="flex items-center justify-center py-8 text-negative text-sm">
        <span className="mr-2">⚠️</span> {message}
      </div>
    </Card>
  );
}

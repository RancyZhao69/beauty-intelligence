import type { KPIData } from '@/lib/types';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface KPICardProps {
  data: KPIData;
  index?: number;
}

export default function KPICard({ data, index = 0 }: KPICardProps) {
  const { label, value, unit, change, changeDirection, description } = data;

  const changeIcon = {
    up: <TrendingUp className="w-3.5 h-3.5" />,
    down: <TrendingDown className="w-3.5 h-3.5" />,
    flat: <Minus className="w-3.5 h-3.5" />,
  };

  const changeColor = {
    up: 'text-emerald-500',
    down: 'text-red-400',
    flat: 'text-warm-400',
  };

  return (
    <div
      className="card p-6 flex flex-col gap-3 animate-fade-up"
      style={{ animationDelay: `${index * 100}ms` }}
    >
      {/* Label */}
      <span className="text-[13px] font-medium text-warm-500 dark:text-warm-400 tracking-wide">
        {label}
      </span>

      {/* Value */}
      <div className="flex items-baseline gap-1">
        <span className="stat-number gradient-text">
          {typeof value === 'number' ? value.toLocaleString() : value}
        </span>
        {unit && (
          <span className="text-[14px] text-warm-500 dark:text-warm-400 font-medium">
            {unit}
          </span>
        )}
      </div>

      {/* Change */}
      <div className="flex items-center gap-2">
        <span className={`flex items-center gap-1 text-[12px] font-medium ${changeColor[changeDirection]}`}>
          {changeIcon[changeDirection]}
          {Math.abs(change)}%
        </span>
        {description && (
          <span className="text-[12px] text-warm-400 dark:text-warm-500">
            {description}
          </span>
        )}
      </div>
    </div>
  );
}

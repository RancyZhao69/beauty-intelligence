'use client';

import type { TrendDataPoint } from '@/lib/types';
import { AreaChart, Area, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';

interface TrendChartProps {
  data: TrendDataPoint[];
  height?: number;
  minimal?: boolean;
  isDark?: boolean;
  showAxis?: boolean;
  showTooltip?: boolean;
}

interface CustomTooltipProps {
  active?: boolean;
  payload?: Array<{ value: number }>;
  label?: string;
}

function CustomTooltip({ active, payload, label }: CustomTooltipProps) {
  if (!active || !payload || !payload.length) return null;

  return (
    <div className="bg-white dark:bg-warm-800 rounded-apple px-3 py-2 shadow-apple-md border border-warm-200/50 dark:border-warm-700/50">
      <p className="text-[11px] text-warm-400 mb-0.5">{label}</p>
      <p className="text-[14px] font-semibold gradient-text">
        {payload[0].value}
      </p>
    </div>
  );
}

export default function TrendChart({
  data,
  height = 200,
  minimal = false,
  isDark = false,
  showAxis = false,
  showTooltip = true,
}: TrendChartProps) {
  const gradientId = `gradient-${Math.random().toString(36).substr(2, 9)}`;

  return (
    <ResponsiveContainer width="100%" height={height}>
      <AreaChart
        data={data}
        margin={minimal
          ? { top: 4, right: 4, left: 4, bottom: 4 }
          : { top: 10, right: 10, left: 0, bottom: 0 }
        }
      >
        <defs>
          <linearGradient id={gradientId} x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#c77dba" stopOpacity={0.3} />
            <stop offset="95%" stopColor="#b8956a" stopOpacity={0.02} />
          </linearGradient>
        </defs>

        {showAxis && (
          <>
            <XAxis
              dataKey="date"
              axisLine={false}
              tickLine={false}
              tick={{ fontSize: 11, fill: isDark ? '#7a6b62' : '#9e8e84' }}
              dy={8}
            />
            <YAxis
              axisLine={false}
              tickLine={false}
              tick={{ fontSize: 11, fill: isDark ? '#7a6b62' : '#9e8e84' }}
              dx={-4}
              domain={['dataMin - 5', 'dataMax + 5']}
            />
          </>
        )}

        {showTooltip && <Tooltip content={<CustomTooltip />} />}

        <Area
          type="monotone"
          dataKey="value"
          stroke="#c77dba"
          strokeWidth={minimal ? 2 : 2.5}
          fill={`url(#${gradientId})`}
          dot={false}
          activeDot={
            !minimal
              ? {
                  r: 4,
                  fill: '#c77dba',
                  stroke: '#fff',
                  strokeWidth: 2,
                }
              : false
          }
        />
      </AreaChart>
    </ResponsiveContainer>
  );
}

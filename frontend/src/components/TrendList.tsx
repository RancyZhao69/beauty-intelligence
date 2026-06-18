'use client';

import { useState } from 'react';
import type { SocialTrend, SocialPlatform } from '@/lib/types';
import { Flame, TrendingUp } from 'lucide-react';

interface TrendListProps {
  trends: SocialTrend[];
}

const platforms: SocialPlatform[] = ['小红书', '微博', '抖音'];

const platformEmoji: Record<SocialPlatform, string> = {
  '小红书': '📕',
  '微博': '🔥',
  '抖音': '🎵',
};

function formatHeat(heat: number): string {
  if (heat >= 10000) {
    return `${(heat / 10000).toFixed(1)}万`;
  }
  return heat.toLocaleString();
}

export default function TrendList({ trends }: TrendListProps) {
  const [activePlatform, setActivePlatform] = useState<SocialPlatform | 'all'>('all');

  const filteredTrends = activePlatform === 'all'
    ? trends
    : trends.filter((t) => t.platform === activePlatform);

  return (
    <div className="card p-5">
      {/* Header */}
      <div className="flex items-center gap-2 mb-4">
        <Flame className="w-4 h-4 text-rose-gold" />
        <h3 className="font-display font-semibold text-[15px] text-warm-black dark:text-warm-100">
          热门话题
        </h3>
      </div>

      {/* Platform Tabs */}
      <div className="flex gap-1 mb-4 p-1 bg-warm-100 dark:bg-warm-800 rounded-full">
        <button
          onClick={() => setActivePlatform('all')}
          className={`px-3 py-1 rounded-full text-[12px] font-medium transition-all duration-200
            ${activePlatform === 'all'
              ? 'bg-white dark:bg-warm-700 text-warm-black dark:text-warm-100 shadow-sm'
              : 'text-warm-500 dark:text-warm-400 hover:text-warm-700 dark:hover:text-warm-200'
            }
          `}
        >
          全部
        </button>
        {platforms.map((platform) => (
          <button
            key={platform}
            onClick={() => setActivePlatform(platform)}
            className={`px-3 py-1 rounded-full text-[12px] font-medium transition-all duration-200
              ${activePlatform === platform
                ? 'bg-white dark:bg-warm-700 text-warm-black dark:text-warm-100 shadow-sm'
                : 'text-warm-500 dark:text-warm-400 hover:text-warm-700 dark:hover:text-warm-200'
              }
            `}
          >
            {platformEmoji[platform]} {platform}
          </button>
        ))}
      </div>

      {/* Trend Items */}
      <div className="space-y-1">
        {filteredTrends.map((trend, i) => (
          <div
            key={trend.id}
            className="flex items-center gap-3 px-3 py-2.5 rounded-xl hover:bg-warm-50 dark:hover:bg-warm-800 transition-colors duration-150 cursor-pointer group"
          >
            {/* Rank */}
            <span
              className={`w-5 h-5 flex items-center justify-center rounded-md text-[11px] font-bold
                ${i < 3
                  ? 'bg-gradient-to-br from-rose-gold to-beauty-amber text-white'
                  : 'bg-warm-100 dark:bg-warm-700 text-warm-500 dark:text-warm-400'
                }
              `}
            >
              {i + 1}
            </span>

            {/* Topic */}
            <div className="flex-1 min-w-0">
              <p className="text-[13px] font-medium text-warm-black dark:text-warm-100 truncate group-hover:text-rose-gold transition-colors duration-200">
                {trend.topic}
              </p>
              <p className="text-[11px] text-warm-400 dark:text-warm-500">
                {platformEmoji[trend.platform]} {trend.platform}
              </p>
            </div>

            {/* Heat */}
            <div className="text-right flex-shrink-0">
              <p className="text-[12px] font-semibold text-warm-600 dark:text-warm-300">
                {formatHeat(trend.heat)}
              </p>
              <p className="flex items-center gap-0.5 text-[10px] text-emerald-500">
                <TrendingUp className="w-2.5 h-2.5" />
                +{trend.heatChange}%
              </p>
            </div>
          </div>
        ))}
      </div>

      {/* Empty State */}
      {filteredTrends.length === 0 && (
        <div className="text-center py-8">
          <p className="text-[13px] text-warm-400">暂无该平台热门话题</p>
        </div>
      )}
    </div>
  );
}

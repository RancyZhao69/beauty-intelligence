'use client';

import type { Brand } from '@/lib/types';
import { TrendingUp, TrendingDown, Award, BarChart3, Heart } from 'lucide-react';
import TrendChart from './TrendChart';

interface BrandCardProps {
  brand: Brand;
  variant?: 'default' | 'dark' | 'featured';
  index?: number;
}

export default function BrandCard({ brand, variant = 'default', index = 0 }: BrandCardProps) {
  const { name, nameEn, category, score, growthRate, description, highlights, trendData } = brand;

  const isGrowing = growthRate > 0;
  const isDark = variant === 'dark' || variant === 'featured';

  return (
    <div
      className={`
        rounded-apple-lg p-6 transition-all duration-300 animate-fade-up
        ${isDark
          ? 'bg-warm-800 dark:bg-warm-900 text-warm-100'
          : 'card'
        }
        ${variant === 'featured' ? 'lg:col-span-2 lg:p-8' : ''}
      `}
      style={{ animationDelay: `${index * 100}ms` }}
    >
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <h3 className={`font-display font-bold text-[20px] ${isDark ? 'text-white' : 'text-warm-black dark:text-warm-100'}`}>
              {name}
            </h3>
            <span className={`text-[12px] font-medium ${isDark ? 'text-warm-400' : 'text-warm-400'}`}>
              {nameEn}
            </span>
          </div>
          <span className={`badge ${isDark ? 'bg-white/10 text-warm-300' : 'bg-warm-100 dark:bg-warm-700 text-warm-500 dark:text-warm-300'}`}>
            {category}
          </span>
        </div>

        {/* Score */}
        <div className="text-right">
          <div className={`stat-number text-[32px] ${isDark ? '' : 'gradient-text'}`}
            style={isDark ? { background: 'var(--gradient-rose-gold)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' } : {}}
          >
            {score.overall}
          </div>
          <span className={`text-[11px] font-medium ${isDark ? 'text-warm-400' : 'text-warm-400'}`}>
            综合评分
          </span>
        </div>
      </div>

      {/* Mini Chart */}
      {trendData && trendData.length > 0 && (
        <div className="h-16 mb-4 -mx-2">
          <TrendChart data={trendData} height={64} minimal isDark={isDark} />
        </div>
      )}

      {/* Growth Rate */}
      <div className="flex items-center gap-2 mb-3">
        <span className={`flex items-center gap-1 text-[13px] font-semibold ${isGrowing ? 'text-emerald-400' : 'text-red-400'}`}>
          {isGrowing ? <TrendingUp className="w-4 h-4" /> : <TrendingDown className="w-4 h-4" />}
          {isGrowing ? '+' : ''}{growthRate}%
        </span>
        <span className={`text-[12px] ${isDark ? 'text-warm-400' : 'text-warm-400'}`}>
          周环比增长
        </span>
      </div>

      {/* Score Breakdown */}
      <div className="grid grid-cols-3 gap-3 mb-4">
        <div className="flex items-center gap-1.5">
          <BarChart3 className={`w-3.5 h-3.5 ${isDark ? 'text-beauty-blush' : 'text-rose-gold'}`} />
          <div>
            <div className={`text-[12px] font-semibold ${isDark ? 'text-warm-200' : 'text-warm-700 dark:text-warm-200'}`}>
              {score.social}
            </div>
            <div className={`text-[10px] ${isDark ? 'text-warm-400' : 'text-warm-400'}`}>社媒</div>
          </div>
        </div>
        <div className="flex items-center gap-1.5">
          <Award className={`w-3.5 h-3.5 ${isDark ? 'text-beauty-amber' : 'text-beauty-amber'}`} />
          <div>
            <div className={`text-[12px] font-semibold ${isDark ? 'text-warm-200' : 'text-warm-700 dark:text-warm-200'}`}>
              {score.ecommerce}
            </div>
            <div className={`text-[10px] ${isDark ? 'text-warm-400' : 'text-warm-400'}`}>电商</div>
          </div>
        </div>
        <div className="flex items-center gap-1.5">
          <Heart className={`w-3.5 h-3.5 ${isDark ? 'text-beauty-lavender' : 'text-beauty-lavender'}`} />
          <div>
            <div className={`text-[12px] font-semibold ${isDark ? 'text-warm-200' : 'text-warm-700 dark:text-warm-200'}`}>
              {score.sentiment}
            </div>
            <div className={`text-[10px] ${isDark ? 'text-warm-400' : 'text-warm-400'}`}>口碑</div>
          </div>
        </div>
      </div>

      {/* Description */}
      {description && (
        <p className={`text-[13px] leading-relaxed mb-3 line-clamp-2 ${isDark ? 'text-warm-300' : 'text-warm-500 dark:text-warm-400'}`}>
          {description}
        </p>
      )}

      {/* Highlights */}
      {highlights && highlights.length > 0 && (
        <div className="flex flex-wrap gap-1.5">
          {highlights.map((highlight, i) => (
            <span
              key={i}
              className={`text-[11px] px-2 py-0.5 rounded-full font-medium
                ${isDark
                  ? 'bg-white/8 text-warm-300'
                  : 'bg-warm-100 dark:bg-warm-700 text-warm-600 dark:text-warm-300'
                }
              `}
            >
              {highlight}
            </span>
          ))}
        </div>
      )}
    </div>
  );
}

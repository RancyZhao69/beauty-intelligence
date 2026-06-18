'use client';

import { useState, useEffect } from 'react';
import { getTrendingBrands } from '@/lib/api';
import type { Brand, BrandCategory } from '@/lib/types';
import BrandCard from '@/components/BrandCard';
import { Search, SlidersHorizontal, LayoutGrid } from 'lucide-react';

const categories: (BrandCategory | '全部')[] = ['全部', '护肤', '彩妆', '香水', '个护', '医美', '母婴'];
const sortOptions = [
  { value: 'score', label: '综合评分' },
  { value: 'growth', label: '增长最快' },
  { value: 'social', label: '社媒热度' },
] as const;

export default function BrandsPage() {
  const [brands, setBrands] = useState<Brand[]>([]);
  const [loading, setLoading] = useState(true);
  const [activeCategory, setActiveCategory] = useState<BrandCategory | '全部'>('全部');
  const [sortBy, setSortBy] = useState<'score' | 'growth' | 'social'>('score');
  const [searchQuery, setSearchQuery] = useState('');

  useEffect(() => {
    async function loadBrands() {
      setLoading(true);
      try {
        const data = await getTrendingBrands(
          sortBy,
          activeCategory === '全部' ? undefined : activeCategory
        );
        setBrands(data);
      } catch (err) {
        console.error('Failed to load brands:', err);
      } finally {
        setLoading(false);
      }
    }
    loadBrands();
  }, [sortBy, activeCategory]);

  // Client-side search filter
  const filteredBrands = brands.filter((brand) => {
    if (!searchQuery) return true;
    const query = searchQuery.toLowerCase();
    return (
      brand.name.toLowerCase().includes(query) ||
      (brand.nameEn && brand.nameEn.toLowerCase().includes(query))
    );
  });

  // Client-side sort
  const sortedBrands = [...filteredBrands].sort((a, b) => {
    switch (sortBy) {
      case 'growth':
        return b.growthRate - a.growthRate;
      case 'social':
        return b.score.social - a.score.social;
      default:
        return b.score.overall - a.score.overall;
    }
  });

  return (
    <div className="min-h-screen max-w-7xl mx-auto px-6 pt-12 pb-20">
      {/* Header */}
      <div className="mb-8">
        <div className="flex items-center gap-2 mb-2">
          <LayoutGrid className="w-5 h-5 text-rose-gold" />
          <h1 className="font-display font-bold text-[clamp(1.5rem,3vw,2rem)] text-warm-black dark:text-warm-100 tracking-tight">
            品牌发现
          </h1>
        </div>
        <p className="text-[14px] text-warm-500 dark:text-warm-400">
          追踪美妆品牌热度评分与增长趋势
        </p>
      </div>

      {/* Filters Bar */}
      <div className="flex flex-col sm:flex-row gap-4 mb-8">
        {/* Search */}
        <div className="relative flex-1 max-w-sm">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 w-4 h-4 text-warm-400" />
          <input
            type="text"
            placeholder="搜索品牌名称..."
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 rounded-full bg-warm-100 dark:bg-warm-800 text-[13px] text-warm-black dark:text-warm-100 placeholder:text-warm-400 dark:placeholder:text-warm-500 focus:outline-none focus:ring-2 focus:ring-rose-gold/30 transition-all"
          />
        </div>

        {/* Sort */}
        <div className="flex items-center gap-2">
          <SlidersHorizontal className="w-4 h-4 text-warm-400" />
          <div className="flex gap-1 p-1 bg-warm-100 dark:bg-warm-800 rounded-full">
            {sortOptions.map((option) => (
              <button
                key={option.value}
                onClick={() => setSortBy(option.value)}
                className={`px-3 py-1 rounded-full text-[12px] font-medium transition-all duration-200
                  ${sortBy === option.value
                    ? 'bg-white dark:bg-warm-700 text-warm-black dark:text-warm-100 shadow-sm'
                    : 'text-warm-500 dark:text-warm-400 hover:text-warm-700 dark:hover:text-warm-200'
                  }
                `}
              >
                {option.label}
              </button>
            ))}
          </div>
        </div>
      </div>

      {/* Category Tabs */}
      <div className="flex gap-2 mb-8 overflow-x-auto hide-scrollbar pb-2">
        {categories.map((cat) => (
          <button
            key={cat}
            onClick={() => setActiveCategory(cat)}
            className={`btn-pill whitespace-nowrap transition-all duration-200
              ${activeCategory === cat
                ? 'btn-pill-primary'
                : 'btn-pill-secondary'
              }
            `}
          >
            {cat}
          </button>
        ))}
      </div>

      {/* Brands Grid */}
      {loading ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {Array.from({ length: 6 }).map((_, i) => (
            <div key={i} className="skeleton h-72 rounded-apple-lg" />
          ))}
        </div>
      ) : sortedBrands.length > 0 ? (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
          {sortedBrands.map((brand, index) => (
            <BrandCard key={brand.id} brand={brand} index={index} />
          ))}
        </div>
      ) : (
        <div className="card p-16 text-center">
          <Search className="w-10 h-10 text-warm-300 dark:text-warm-600 mx-auto mb-4" />
          <h3 className="font-display font-semibold text-[16px] text-warm-black dark:text-warm-100 mb-2">
            未找到匹配品牌
          </h3>
          <p className="text-[13px] text-warm-400 dark:text-warm-500">
            尝试调整筛选条件或搜索关键词
          </p>
        </div>
      )}

      {/* Results Count */}
      {!loading && sortedBrands.length > 0 && (
        <div className="text-center mt-8">
          <p className="text-[12px] text-warm-400 dark:text-warm-500">
            共发现 {sortedBrands.length} 个品牌
          </p>
        </div>
      )}
    </div>
  );
}

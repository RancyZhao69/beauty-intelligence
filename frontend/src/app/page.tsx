import { getDailyReport } from '@/lib/api';
import KPICard from '@/components/KPICard';
import NewsCard from '@/components/NewsCard';
import TrendList from '@/components/TrendList';
import BrandCard from '@/components/BrandCard';
import { format } from 'date-fns';
import { zhCN } from 'date-fns/locale';
import { Newspaper, Sparkles } from 'lucide-react';

export const revalidate = 300; // ISR: revalidate every 5 minutes

export default async function HomePage() {
  const report = await getDailyReport();

  const today = format(new Date(), 'M月d日 EEEE', { locale: zhCN });

  return (
    <div className="min-h-screen">
      {/* ===== Hero Section ===== */}
      <section className="max-w-7xl mx-auto px-6 pt-12 pb-8">
        {/* Greeting */}
        <div className="mb-8">
          <p className="text-[14px] text-warm-400 dark:text-warm-500 mb-2 font-medium">
            {today}
          </p>
          <h1 className="font-display font-bold text-[clamp(1.75rem,4vw,2.5rem)] text-warm-black dark:text-warm-100 tracking-tight mb-3">
            美妆行业智能简报
          </h1>
          <p className="text-[15px] text-warm-500 dark:text-warm-400 max-w-2xl leading-relaxed">
            {report.summary}
          </p>
        </div>

        {/* KPI Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          {report.kpis.map((kpi, index) => (
            <KPICard key={kpi.label} data={kpi} index={index} />
          ))}
        </div>
      </section>

      {/* ===== Main Content: News + Trends ===== */}
      <section className="max-w-7xl mx-auto px-6 py-8">
        <div className="grid grid-cols-1 lg:grid-cols-5 gap-8">
          {/* Left: News Feed (3/5) */}
          <div className="lg:col-span-3">
            {/* Section Header */}
            <div className="flex items-center gap-2 mb-6">
              <Newspaper className="w-4 h-4 text-rose-gold" />
              <h2 className="font-display font-semibold text-[17px] text-warm-black dark:text-warm-100">
                今日要闻
              </h2>
              <span className="ml-2 badge bg-warm-100 dark:bg-warm-800 text-warm-500 dark:text-warm-400">
                {report.news.length} 条
              </span>
            </div>

            {/* News Grid */}
            <div className="space-y-4">
              {report.news.map((article, index) => (
                <NewsCard key={article.id} article={article} index={index} />
              ))}
            </div>

            {/* Empty State */}
            {report.news.length === 0 && (
              <div className="card p-12 text-center">
                <Newspaper className="w-8 h-8 text-warm-300 dark:text-warm-600 mx-auto mb-3" />
                <p className="text-[14px] text-warm-400 dark:text-warm-500">
                  今日暂无重大新闻，请稍后查看
                </p>
              </div>
            )}
          </div>

          {/* Right: Trending Sidebar (2/5) */}
          <div className="lg:col-span-2">
            <TrendList trends={report.trends} />
          </div>
        </div>
      </section>

      {/* ===== Brand Spotlight (Dark Section) ===== */}
      <section className="section-dark section-gap mt-12">
        <div className="max-w-7xl mx-auto px-6">
          {/* Section Header */}
          <div className="flex items-center gap-2 mb-2">
            <Sparkles className="w-4 h-4 text-rose-gold" />
            <h2 className="font-display font-semibold text-[17px] text-warm-100">
              品牌聚焦
            </h2>
          </div>
          <p className="text-[14px] text-warm-400 mb-8">
            本周热度变化最显著的品牌
          </p>

          {/* Brand Cards Grid */}
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {report.featuredBrands.map((brand, index) => (
              <BrandCard
                key={brand.id}
                brand={brand}
                variant="dark"
                index={index}
              />
            ))}
          </div>
        </div>
      </section>

      {/* ===== Loading placeholder for client hydration ===== */}
      <div id="hydration-marker" className="hidden" />
    </div>
  );
}

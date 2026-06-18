import { getArchive } from '@/lib/api';
import { Calendar, FileText, ChevronLeft, ChevronRight } from 'lucide-react';
import Link from 'next/link';

export const revalidate = 600;

interface ArchivePageProps {
  searchParams: { page?: string };
}

export default async function ArchivePage({ searchParams }: ArchivePageProps) {
  const page = parseInt(searchParams.page || '1', 10);
  const archive = await getArchive(page, 12);

  return (
    <div className="min-h-screen max-w-7xl mx-auto px-6 pt-12 pb-20">
      {/* Header */}
      <div className="mb-10">
        <div className="flex items-center gap-2 mb-2">
          <Calendar className="w-5 h-5 text-rose-gold" />
          <h1 className="font-display font-bold text-[clamp(1.5rem,3vw,2rem)] text-warm-black dark:text-warm-100 tracking-tight">
            历史存档
          </h1>
        </div>
        <p className="text-[14px] text-warm-500 dark:text-warm-400">
          浏览过往的美妆行业每日智能简报
        </p>
      </div>

      {/* Archive Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-5 mb-12">
        {archive.data.map((item, index) => {
          const dateObj = new Date(item.date);
          const month = dateObj.getMonth() + 1;
          const day = dateObj.getDate();
          const weekday = ['日', '一', '二', '三', '四', '五', '六'][dateObj.getDay()];

          return (
            <Link
              key={item.id}
              href={`/?date=${item.date}`}
              className="card group p-6 animate-fade-up cursor-pointer"
              style={{ animationDelay: `${index * 60}ms` }}
            >
              {/* Date */}
              <div className="flex items-start justify-between mb-4">
                <div>
                  <div className="flex items-baseline gap-1">
                    <span className="font-display font-bold text-[28px] gradient-text leading-none">
                      {day}
                    </span>
                    <span className="text-[13px] text-warm-400 dark:text-warm-500 font-medium">
                      {month}月 · 周{weekday}
                    </span>
                  </div>
                </div>
                <FileText className="w-4 h-4 text-warm-300 dark:text-warm-600 group-hover:text-rose-gold transition-colors" />
              </div>

              {/* Content */}
              <h3 className="font-semibold text-[14px] text-warm-black dark:text-warm-100 mb-2 line-clamp-1 group-hover:text-rose-gold transition-colors">
                {item.title}
              </h3>
              <p className="text-[13px] text-warm-500 dark:text-warm-400 line-clamp-2 mb-4 leading-relaxed">
                {item.summary}
              </p>

              {/* Meta */}
              <div className="flex items-center justify-between text-[12px] text-warm-400 dark:text-warm-500">
                <span className="flex items-center gap-1">
                  <FileText className="w-3 h-3" />
                  {item.newsCount} 条资讯
                </span>
                {item.topBrand && (
                  <span className="badge bg-warm-100 dark:bg-warm-700 text-warm-500 dark:text-warm-400 text-[11px]">
                    🏆 {item.topBrand}
                  </span>
                )}
              </div>
            </Link>
          );
        })}
      </div>

      {/* Empty State */}
      {archive.data.length === 0 && (
        <div className="card p-16 text-center">
          <Calendar className="w-10 h-10 text-warm-300 dark:text-warm-600 mx-auto mb-4" />
          <h3 className="font-display font-semibold text-[16px] text-warm-black dark:text-warm-100 mb-2">
            暂无历史数据
          </h3>
          <p className="text-[13px] text-warm-400 dark:text-warm-500">
            系统正在生成每日简报，请稍后再来查看
          </p>
        </div>
      )}

      {/* Pagination */}
      {archive.total > 0 && (
        <div className="flex items-center justify-center gap-3">
          {/* Previous Page */}
          <Link
            href={page > 1 ? `/archive?page=${page - 1}` : '#'}
            className={`btn-pill btn-pill-secondary flex items-center gap-1 ${page <= 1 ? 'opacity-40 pointer-events-none' : ''}`}
          >
            <ChevronLeft className="w-4 h-4" />
            上一页
          </Link>

          {/* Page Info */}
          <span className="text-[13px] text-warm-400 dark:text-warm-500 font-medium px-4">
            第 {page} / {Math.ceil(archive.total / 12)} 页
          </span>

          {/* Next Page */}
          <Link
            href={archive.hasMore ? `/archive?page=${page + 1}` : '#'}
            className={`btn-pill btn-pill-secondary flex items-center gap-1 ${!archive.hasMore ? 'opacity-40 pointer-events-none' : ''}`}
          >
            下一页
            <ChevronRight className="w-4 h-4" />
          </Link>
        </div>
      )}
    </div>
  );
}

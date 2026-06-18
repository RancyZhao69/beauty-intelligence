import type { NewsArticle } from '@/lib/types';
import { Clock, ExternalLink } from 'lucide-react';
import { formatDistanceToNow } from 'date-fns';
import { zhCN } from 'date-fns/locale';

interface NewsCardProps {
  article: NewsArticle;
  index?: number;
}

const categoryColors: Record<string, string> = {
  '新品发布': 'bg-beauty-blush/15 text-beauty-blushDark',
  '行业动态': 'bg-blue-50 text-blue-600 dark:bg-blue-900/20 dark:text-blue-400',
  '品牌营销': 'bg-purple-50 text-purple-600 dark:bg-purple-900/20 dark:text-purple-400',
  '消费趋势': 'bg-amber-50 text-amber-600 dark:bg-amber-900/20 dark:text-amber-400',
  '技术创新': 'bg-emerald-50 text-emerald-600 dark:bg-emerald-900/20 dark:text-emerald-400',
  '投融资': 'bg-rose-50 text-rose-600 dark:bg-rose-900/20 dark:text-rose-400',
  '政策法规': 'bg-gray-50 text-gray-600 dark:bg-gray-900/20 dark:text-gray-400',
  '人事变动': 'bg-indigo-50 text-indigo-600 dark:bg-indigo-900/20 dark:text-indigo-400',
};

export default function NewsCard({ article, index = 0 }: NewsCardProps) {
  const { title, summary, source, category, publishedAt, imageUrl } = article;

  const timeAgo = formatDistanceToNow(new Date(publishedAt), {
    addSuffix: true,
    locale: zhCN,
  });

  return (
    <article
      className="card group cursor-pointer overflow-hidden animate-fade-up"
      style={{ animationDelay: `${index * 80}ms` }}
    >
      {/* Image section (if available) */}
      {imageUrl && (
        <div className="relative h-44 overflow-hidden">
          <img
            src={imageUrl}
            alt={title}
            className="w-full h-full object-cover transition-transform duration-500 group-hover:scale-105"
          />
          <div className="absolute inset-0 bg-gradient-to-t from-black/40 to-transparent" />
        </div>
      )}

      {/* Content */}
      <div className="p-5">
        {/* Category Badge */}
        <span className={`badge mb-3 ${categoryColors[category] || 'bg-warm-100 text-warm-600'}`}>
          {category}
        </span>

        {/* Title */}
        <h3 className="font-display font-semibold text-[17px] leading-snug text-warm-black dark:text-warm-100 mb-2 line-clamp-2 group-hover:text-rose-gold transition-colors duration-200">
          {title}
        </h3>

        {/* Summary */}
        <p className="text-[14px] leading-relaxed text-warm-500 dark:text-warm-400 line-clamp-2 mb-4">
          {summary}
        </p>

        {/* Footer */}
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3 text-[12px] text-warm-400 dark:text-warm-500">
            <span className="font-medium">{source}</span>
            <span className="flex items-center gap-1">
              <Clock className="w-3 h-3" />
              {timeAgo}
            </span>
          </div>
          <ExternalLink className="w-3.5 h-3.5 text-warm-300 dark:text-warm-600 opacity-0 group-hover:opacity-100 transition-opacity duration-200" />
        </div>
      </div>
    </article>
  );
}

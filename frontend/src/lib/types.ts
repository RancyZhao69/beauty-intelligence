// ===== Core Data Types =====

export interface NewsArticle {
  id: string;
  title: string;
  summary: string;
  source: string;
  sourceUrl?: string;
  imageUrl?: string;
  category: NewsCategory;
  publishedAt: string;
  relevanceScore?: number;
}

export type NewsCategory =
  | '新品发布'
  | '行业动态'
  | '品牌营销'
  | '消费趋势'
  | '技术创新'
  | '投融资'
  | '政策法规'
  | '人事变动';

export interface Brand {
  id: string;
  name: string;
  nameEn?: string;
  logoUrl?: string;
  category: BrandCategory;
  score: BrandScore;
  growthRate: number;
  description?: string;
  highlights?: string[];
  trendData?: TrendDataPoint[];
}

export type BrandCategory =
  | '护肤'
  | '彩妆'
  | '香水'
  | '个护'
  | '医美'
  | '母婴';

export interface BrandScore {
  overall: number;
  social: number;
  search: number;
  ecommerce: number;
  sentiment: number;
}

export interface TrendDataPoint {
  date: string;
  value: number;
}

export interface SocialTrend {
  id: string;
  rank: number;
  topic: string;
  heat: number;
  heatChange: number;
  platform: SocialPlatform;
  url?: string;
}

export type SocialPlatform = '微博' | '小红书' | '抖音';

export interface DailyReport {
  id: string;
  date: string;
  summary: string;
  kpis: KPIData[];
  news: NewsArticle[];
  trends: SocialTrend[];
  featuredBrands: Brand[];
  generatedAt: string;
}

export interface KPIData {
  label: string;
  value: number;
  unit?: string;
  change: number;
  changeDirection: 'up' | 'down' | 'flat';
  description?: string;
}

export interface ArchiveItem {
  id: string;
  date: string;
  title: string;
  summary: string;
  newsCount: number;
  topBrand?: string;
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  limit: number;
  hasMore: boolean;
}

// ===== API Response Types =====

export interface ApiResponse<T> {
  success: boolean;
  data: T;
  message?: string;
}

export interface DailyReportResponse extends ApiResponse<DailyReport> {}

export interface ArchiveResponse extends ApiResponse<PaginatedResponse<ArchiveItem>> {}

export interface BrandsResponse extends ApiResponse<Brand[]> {}

export interface BrandDetailResponse extends ApiResponse<Brand> {}

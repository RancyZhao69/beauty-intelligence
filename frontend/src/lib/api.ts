import type {
  DailyReport,
  ArchiveItem,
  Brand,
  PaginatedResponse,
  NewsArticle,
  SocialTrend,
  KPIData,
} from './types';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || '';

// ===== Helper Functions =====

async function fetchApi<T>(endpoint: string, options?: RequestInit): Promise<T> {
  const url = `${API_BASE}${endpoint}`;

  try {
    const res = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
        ...options?.headers,
      },
      ...options,
    });

    if (!res.ok) {
      throw new Error(`API Error: ${res.status} ${res.statusText}`);
    }

    const json = await res.json();
    return json.data ?? json;
  } catch (error) {
    console.error(`Failed to fetch ${endpoint}:`, error);
    throw error;
  }
}

// ===== API Client Functions =====

/**
 * Get the latest daily report, or a report for a specific date
 */
export async function getDailyReport(date?: string): Promise<DailyReport> {
  const endpoint = date
    ? `/api/daily/${date}`
    : '/api/daily/latest';

  try {
    return await fetchApi<DailyReport>(endpoint, {
      next: { revalidate: 300 }, // ISR: revalidate every 5 minutes
    });
  } catch {
    // Return mock data for development / fallback
    return getMockDailyReport();
  }
}

/**
 * Get archived reports with pagination
 */
export async function getArchive(
  page: number = 1,
  limit: number = 12
): Promise<PaginatedResponse<ArchiveItem>> {
  try {
    return await fetchApi<PaginatedResponse<ArchiveItem>>(
      `/api/archive?page=${page}&limit=${limit}`,
      { next: { revalidate: 600 } }
    );
  } catch {
    return getMockArchive(page, limit);
  }
}

/**
 * Get trending brands sorted by score
 */
export async function getTrendingBrands(
  sort: 'score' | 'growth' | 'social' = 'score',
  category?: string
): Promise<Brand[]> {
  const params = new URLSearchParams({ sort });
  if (category) params.set('category', category);

  try {
    return await fetchApi<Brand[]>(
      `/api/brands?${params.toString()}`,
      { next: { revalidate: 600 } }
    );
  } catch {
    return getMockBrands();
  }
}

/**
 * Get details for a specific brand
 */
export async function getBrandDetail(id: string): Promise<Brand> {
  try {
    return await fetchApi<Brand>(`/api/brands/${id}`, {
      next: { revalidate: 600 },
    });
  } catch {
    const brands = getMockBrands();
    return brands[0];
  }
}

// ===== Mock Data for Development =====

function getMockDailyReport(): DailyReport {
  const today = new Date().toISOString().split('T')[0];

  const kpis: KPIData[] = [
    {
      label: '今日热点事件',
      value: 24,
      unit: '条',
      change: 12.5,
      changeDirection: 'up',
      description: '较昨日增加3条',
    },
    {
      label: '品牌声量指数',
      value: 8742,
      change: 5.3,
      changeDirection: 'up',
      description: '全网品牌提及量',
    },
    {
      label: '消费者情绪',
      value: 78,
      unit: '%',
      change: -2.1,
      changeDirection: 'down',
      description: '正面情绪占比',
    },
  ];

  const news: NewsArticle[] = [
    {
      id: '1',
      title: '欧莱雅集团发布2024年第一季度财报：中国市场高端美妆增长强劲',
      summary: '欧莱雅集团最新财报显示，亚太地区营收增长15.2%，其中中国市场高端美妆产品线表现尤为亮眼，兰蔻、YSL等品牌贡献主要增量。',
      source: '界面新闻',
      category: '行业动态',
      publishedAt: new Date().toISOString(),
      imageUrl: '',
      relevanceScore: 95,
    },
    {
      id: '2',
      title: '珀莱雅新品"双抗精华3.0"首日预售破亿，国货美妆势头强劲',
      summary: '珀莱雅旗下明星产品双抗精华迭代升级版本3.0正式开启预售，首日即突破1亿销售额，创下品牌单品预售记录。',
      source: '36氪',
      category: '新品发布',
      publishedAt: new Date(Date.now() - 3600000).toISOString(),
      imageUrl: '',
      relevanceScore: 92,
    },
    {
      id: '3',
      title: '小红书美妆赛道流量格局变化：成分党内容增长200%',
      summary: '据小红书商业数据报告，2024年Q1护肤成分科普类内容互动量同比增长200%，消费者决策更趋理性化。',
      source: '亿邦动力',
      category: '消费趋势',
      publishedAt: new Date(Date.now() - 7200000).toISOString(),
      imageUrl: '',
      relevanceScore: 88,
    },
    {
      id: '4',
      title: '华熙生物玻尿酸原料再次降价，美妆供应链成本持续优化',
      summary: '华熙生物宣布旗下医药级透明质酸钠原料价格下调8%，这是今年第二次降价，将进一步降低下游护肤品牌的生产成本。',
      source: '化妆品报',
      category: '行业动态',
      publishedAt: new Date(Date.now() - 10800000).toISOString(),
      imageUrl: '',
      relevanceScore: 85,
    },
    {
      id: '5',
      title: '完美日记母公司逸仙电商宣布收购高端护肤品牌Eve Lom',
      summary: '逸仙电商正式完成对英国高端护肤品牌Eve Lom的收购，将借助其品牌力进一步布局高端护肤市场。',
      source: '新浪财经',
      category: '投融资',
      publishedAt: new Date(Date.now() - 14400000).toISOString(),
      imageUrl: '',
      relevanceScore: 82,
    },
  ];

  const trends: SocialTrend[] = [
    { id: '1', rank: 1, topic: '#早C晚A护肤法', heat: 98420, heatChange: 45.2, platform: '小红书' },
    { id: '2', rank: 2, topic: '#油橄榄精华测评', heat: 76300, heatChange: 32.1, platform: '小红书' },
    { id: '3', rank: 3, topic: '#夏日防晒红黑榜', heat: 65100, heatChange: 28.7, platform: '小红书' },
    { id: '4', rank: 4, topic: '#珀莱雅双抗3.0', heat: 52000, heatChange: 120.5, platform: '微博' },
    { id: '5', rank: 5, topic: '#纯净美妆趋势', heat: 48700, heatChange: 18.3, platform: '抖音' },
    { id: '6', rank: 6, topic: '#玻色因抗老真相', heat: 43200, heatChange: 22.4, platform: '小红书' },
    { id: '7', rank: 7, topic: '#国货彩妆平替', heat: 38900, heatChange: 15.6, platform: '抖音' },
    { id: '8', rank: 8, topic: '#敏感肌屏障修护', heat: 34500, heatChange: 12.8, platform: '微博' },
  ];

  const featuredBrands: Brand[] = [
    {
      id: '1',
      name: '珀莱雅',
      nameEn: 'PROYA',
      category: '护肤',
      score: { overall: 94, social: 96, search: 91, ecommerce: 95, sentiment: 88 },
      growthRate: 32.5,
      description: '凭借双抗精华3.0新品预售破亿，本周热度飙升，社交声量位居国货护肤品牌第一',
      highlights: ['双抗3.0预售破亿', '抖音直播GMV增长45%', '品牌搜索量周涨32%'],
      trendData: [
        { date: '06-12', value: 72 },
        { date: '06-13', value: 75 },
        { date: '06-14', value: 78 },
        { date: '06-15', value: 82 },
        { date: '06-16', value: 88 },
        { date: '06-17', value: 91 },
        { date: '06-18', value: 94 },
      ],
    },
    {
      id: '2',
      name: '薇诺娜',
      nameEn: 'WINONA',
      category: '护肤',
      score: { overall: 87, social: 84, search: 89, ecommerce: 88, sentiment: 91 },
      growthRate: 18.2,
      description: '敏感肌赛道持续领跑，新品特护霜2.0口碑发酵，小红书种草内容增长显著',
      highlights: ['敏感肌赛道TOP1', '小红书笔记增长67%', '复购率行业最高'],
      trendData: [
        { date: '06-12', value: 78 },
        { date: '06-13', value: 80 },
        { date: '06-14', value: 79 },
        { date: '06-15', value: 82 },
        { date: '06-16', value: 84 },
        { date: '06-17', value: 86 },
        { date: '06-18', value: 87 },
      ],
    },
    {
      id: '3',
      name: '花西子',
      nameEn: 'Florasis',
      category: '彩妆',
      score: { overall: 82, social: 88, search: 76, ecommerce: 80, sentiment: 79 },
      growthRate: -5.3,
      description: '海外市场拓展加速，日本线下渠道合作落地，但国内社交声量有所回落',
      highlights: ['日本松本清上架', '海外GMV增长120%', 'TikTok粉丝破200万'],
      trendData: [
        { date: '06-12', value: 86 },
        { date: '06-13', value: 85 },
        { date: '06-14', value: 84 },
        { date: '06-15', value: 83 },
        { date: '06-16', value: 82 },
        { date: '06-17', value: 82 },
        { date: '06-18', value: 82 },
      ],
    },
  ];

  return {
    id: 'daily-' + today,
    date: today,
    summary: '今日美妆行业重点关注：珀莱雅双抗3.0预售破亿引爆社交话题，欧莱雅Q1财报中国市场亮眼，成分党内容在小红书持续爆发。',
    kpis,
    news,
    trends,
    featuredBrands,
    generatedAt: new Date().toISOString(),
  };
}

function getMockArchive(page: number, limit: number): PaginatedResponse<ArchiveItem> {
  const items: ArchiveItem[] = Array.from({ length: limit }, (_, i) => {
    const daysAgo = (page - 1) * limit + i + 1;
    const date = new Date(Date.now() - daysAgo * 86400000);
    return {
      id: `archive-${daysAgo}`,
      date: date.toISOString().split('T')[0],
      title: `${date.getMonth() + 1}月${date.getDate()}日美妆行业智能简报`,
      summary: '覆盖行业动态、品牌营销、消费趋势等维度的每日智能分析报告。',
      newsCount: Math.floor(Math.random() * 15) + 10,
      topBrand: ['珀莱雅', '薇诺娜', '花西子', '欧莱雅', '雅诗兰黛'][Math.floor(Math.random() * 5)],
    };
  });

  return {
    data: items,
    total: 90,
    page,
    limit,
    hasMore: page * limit < 90,
  };
}

function getMockBrands(): Brand[] {
  return [
    {
      id: '1',
      name: '珀莱雅',
      nameEn: 'PROYA',
      category: '护肤',
      score: { overall: 94, social: 96, search: 91, ecommerce: 95, sentiment: 88 },
      growthRate: 32.5,
      description: '国货护肤领军品牌，大单品策略成效显著',
      trendData: [
        { date: '06-12', value: 72 }, { date: '06-13', value: 75 },
        { date: '06-14', value: 78 }, { date: '06-15', value: 82 },
        { date: '06-16', value: 88 }, { date: '06-17', value: 91 },
        { date: '06-18', value: 94 },
      ],
    },
    {
      id: '2',
      name: '薇诺娜',
      nameEn: 'WINONA',
      category: '护肤',
      score: { overall: 87, social: 84, search: 89, ecommerce: 88, sentiment: 91 },
      growthRate: 18.2,
      description: '敏感肌专业护理品牌，医研共创模式领先',
      trendData: [
        { date: '06-12', value: 78 }, { date: '06-13', value: 80 },
        { date: '06-14', value: 79 }, { date: '06-15', value: 82 },
        { date: '06-16', value: 84 }, { date: '06-17', value: 86 },
        { date: '06-18', value: 87 },
      ],
    },
    {
      id: '3',
      name: '花西子',
      nameEn: 'Florasis',
      category: '彩妆',
      score: { overall: 82, social: 88, search: 76, ecommerce: 80, sentiment: 79 },
      growthRate: -5.3,
      description: '东方彩妆品牌，海外拓展中',
      trendData: [
        { date: '06-12', value: 86 }, { date: '06-13', value: 85 },
        { date: '06-14', value: 84 }, { date: '06-15', value: 83 },
        { date: '06-16', value: 82 }, { date: '06-17', value: 82 },
        { date: '06-18', value: 82 },
      ],
    },
    {
      id: '4',
      name: '兰蔻',
      nameEn: 'Lancome',
      category: '护肤',
      score: { overall: 89, social: 85, search: 92, ecommerce: 90, sentiment: 86 },
      growthRate: 8.7,
      description: '高端护肤标杆，小黑瓶系列持续领跑',
      trendData: [
        { date: '06-12', value: 85 }, { date: '06-13', value: 86 },
        { date: '06-14', value: 87 }, { date: '06-15', value: 87 },
        { date: '06-16', value: 88 }, { date: '06-17', value: 89 },
        { date: '06-18', value: 89 },
      ],
    },
    {
      id: '5',
      name: 'colorkey',
      nameEn: 'Colorkey',
      category: '彩妆',
      score: { overall: 79, social: 92, search: 72, ecommerce: 78, sentiment: 75 },
      growthRate: 25.4,
      description: '新锐彩妆品牌，唇泥品类开创者',
      trendData: [
        { date: '06-12', value: 65 }, { date: '06-13', value: 68 },
        { date: '06-14', value: 70 }, { date: '06-15', value: 72 },
        { date: '06-16', value: 74 }, { date: '06-17', value: 77 },
        { date: '06-18', value: 79 },
      ],
    },
    {
      id: '6',
      name: '雅诗兰黛',
      nameEn: 'Estee Lauder',
      category: '护肤',
      score: { overall: 86, social: 80, search: 90, ecommerce: 87, sentiment: 84 },
      growthRate: -2.1,
      description: '国际高端美妆集团，小棕瓶经典系列',
      trendData: [
        { date: '06-12', value: 88 }, { date: '06-13', value: 87 },
        { date: '06-14', value: 87 }, { date: '06-15', value: 86 },
        { date: '06-16', value: 86 }, { date: '06-17', value: 86 },
        { date: '06-18', value: 86 },
      ],
    },
  ];
}

# 美妆行业智能简报平台 — 完整工作流文档

> 最后更新：2026年6月18日
> 项目位置：`C:\Users\zhaorunxi.rancy\beauty-intelligence\`

---

## 📦 项目交付清单

### 已完成文件（55个文件）

#### 后端（34个文件）
| 模块 | 文件 | 功能 |
|------|------|------|
| 入口 | `backend/app/main.py` | FastAPI应用工厂、CORS、生命周期管理 |
| 配置 | `backend/app/config.py` | Pydantic Settings环境变量管理 |
| 数据库 | `backend/app/database.py` | SQLAlchemy异步引擎+会话工厂 |
| 模型 | `backend/app/models/news.py` | 新闻文章数据模型 |
| 模型 | `backend/app/models/brand.py` | 品牌+品牌评分数据模型 |
| 模型 | `backend/app/models/trend.py` | 社媒趋势数据模型 |
| 采集器 | `backend/app/collectors/base.py` | 采集器基类(重试/限速/错误处理) |
| 采集器 | `backend/app/collectors/rss_collector.py` | 全球美妆媒体RSS聚合 |
| 采集器 | `backend/app/collectors/chinese_news.py` | 中国美妆媒体爬虫(CBO/品观/第一财经) |
| 采集器 | `backend/app/collectors/weibo_trends.py` | 微博美妆热搜抓取 |
| 采集器 | `backend/app/collectors/search_trends.py` | 搜索趋势(Google Trends) |
| 处理器 | `backend/app/processors/dedup.py` | NLP去重(jieba+余弦相似度) |
| 处理器 | `backend/app/processors/classifier.py` | 新闻分类(融资/政策/新品等) |
| 评分 | `backend/app/scoring/engine.py` | 品牌5维度加权评分算法 |
| 报告 | `backend/app/reports/generator.py` | 日报数据组装 |
| 报告 | `backend/app/reports/email_renderer.py` | Jinja2邮件渲染+自定义过滤器 |
| 模板 | `backend/app/reports/templates/email_daily.html` | Apple风格HTML邮件模板(312行) |
| 服务 | `backend/app/services/email_service.py` | SMTP SSL邮件发送(重试机制) |
| API | `backend/app/api/daily.py` | 今日报告API |
| API | `backend/app/api/archive.py` | 历史存档API(分页) |
| API | `backend/app/api/brands.py` | 品牌数据API |
| 调度 | `backend/app/scheduler/jobs.py` | APScheduler定时任务(7:30采集/8:30邮件) |
| 配置 | `backend/requirements.txt` | Python依赖列表 |
| 配置 | `backend/.env.example` | 环境变量模板 |
| Docker | `backend/Dockerfile` | 后端容器化 |

#### 前端（21个文件）
| 模块 | 文件 | 功能 |
|------|------|------|
| 配置 | `frontend/package.json` | 依赖(Next.js 14, Recharts, Tailwind) |
| 配置 | `frontend/next.config.js` | API代理+图片域名 |
| 配置 | `frontend/tailwind.config.ts` | Apple+美妆设计Token系统 |
| 配置 | `frontend/tsconfig.json` | TypeScript路径别名 |
| 配置 | `frontend/postcss.config.js` | Tailwind + Autoprefixer |
| 样式 | `frontend/src/styles/globals.css` | CSS变量+毛玻璃+渐变工具类 |
| 类型 | `frontend/src/lib/types.ts` | TypeScript接口定义 |
| API | `frontend/src/lib/api.ts` | 后端API客户端+Mock数据 |
| 页面 | `frontend/src/app/layout.tsx` | 根布局+导航+页脚 |
| 页面 | `frontend/src/app/page.tsx` | 主Dashboard(SSR+ISR) |
| 页面 | `frontend/src/app/archive/page.tsx` | 历史存档 |
| 页面 | `frontend/src/app/brands/page.tsx` | 品牌发现(Client Component) |
| 组件 | `frontend/src/components/NavBar.tsx` | 毛玻璃导航 |
| 组件 | `frontend/src/components/KPICard.tsx` | KPI数字卡片+渐变 |
| 组件 | `frontend/src/components/NewsCard.tsx` | 新闻卡片+分类标签 |
| 组件 | `frontend/src/components/BrandCard.tsx` | 品牌聚焦卡片+迷你图表 |
| 组件 | `frontend/src/components/TrendChart.tsx` | Recharts趋势图(玫瑰金渐变) |
| 组件 | `frontend/src/components/TrendList.tsx` | 平台Tab趋势列表 |
| 加载 | `frontend/src/app/loading.tsx` | 骨架屏加载态 |
| Docker | `frontend/Dockerfile` | 前端容器化 |

#### 部署&运维
| 文件 | 功能 |
|------|------|
| `nginx.conf` | Nginx反向代理(API+前端) |
| `docker-compose.yml` | Docker一键部署(可选) |
| `scripts/setup.sh` | 裸机环境安装(Python/Node/PG/Redis/Nginx) |
| `scripts/start.sh` | 启动所有服务 |
| `scripts/stop.sh` | 停止所有服务 |
| `scripts/beauty-backend.service` | systemd后端服务 |
| `scripts/beauty-frontend.service` | systemd前端服务 |
| `scripts/test_email.py` | 测试邮件发送脚本 |
| `README.md` | 项目文档 |
| `.gitignore` | Git忽略规则 |

---

## 🔄 每日自动化工作流

```
┌─────────────────────────────────────────────────────────┐
│              每日自动化管线 (Asia/Shanghai)                │
├─────────────────────────────────────────────────────────┤
│                                                         │
│  07:30  ┌──────────────────────────────────────────┐   │
│         │ APScheduler 触发 daily_collection_job()   │   │
│         └──────────────────────────────────────────┘   │
│              │                                          │
│              ▼                                          │
│  07:30  ┌──────────────────────────────────────────┐   │
│  -      │ Phase 1: 并行数据采集                      │   │
│  07:50  │  ├─ RSS (4个全球美妆媒体)                  │   │
│         │  ├─ 中国新闻 (CBO/品观/第一财经)           │   │
│         │  ├─ 微博热搜 (美妆关键词过滤)              │   │
│         │  └─ 搜索趋势 (Google Trends)              │   │
│         └──────────────────────────────────────────┘   │
│              │                                          │
│              ▼                                          │
│  07:50  ┌──────────────────────────────────────────┐   │
│  -      │ Phase 2: 数据处理                          │   │
│  08:00  │  ├─ NLP去重 (jieba分词+余弦相似度>0.75)    │   │
│         │  ├─ 自动分类 (融资/政策/新品/人事/并购)     │   │
│         │  └─ 标记精选文章 (Top 5)                    │   │
│         └──────────────────────────────────────────┘   │
│              │                                          │
│              ▼                                          │
│  08:00  ┌──────────────────────────────────────────┐   │
│  -      │ Phase 3: 存储入库                          │   │
│  08:05  │  ├─ 新闻 → news_articles 表               │   │
│         │  └─ 趋势 → social_trends 表               │   │
│         └──────────────────────────────────────────┘   │
│              │                                          │
│              ▼                                          │
│  08:05  ┌──────────────────────────────────────────┐   │
│  -      │ Phase 4: 品牌评分                          │   │
│  08:15  │  ├─ 社媒声量增速 × 0.25                    │   │
│         │  ├─ 电商销售增速 × 0.20                    │   │
│         │  ├─ 搜索热度趋势 × 0.20                    │   │
│         │  ├─ 融资信号 × 0.20                        │   │
│         │  ├─ 新品活跃度 × 0.15                      │   │
│         │  └─ → Top 3 品牌 + AI分析文案              │   │
│         └──────────────────────────────────────────┘   │
│                                                         │
│  08:30  ┌──────────────────────────────────────────┐   │
│         │ APScheduler 触发 daily_email_job()         │   │
│         └──────────────────────────────────────────┘   │
│              │                                          │
│              ▼                                          │
│  08:30  ┌──────────────────────────────────────────┐   │
│         │ Phase 5: 生成报告                          │   │
│         │  ├─ 组装日报数据 (新闻+品牌+趋势)          │   │
│         │  ├─ 渲染HTML邮件 (Jinja2模板)              │   │
│         │  └─ 发送到团队邮箱 (SMTP SSL)              │   │
│         │     → zhaorunxi.rancy@jd.com              │   │
│         │     → 其他团队成员...                       │   │
│         └──────────────────────────────────────────┘   │
│              │                                          │
│              ▼                                          │
│  08:30  ┌──────────────────────────────────────────┐   │
│  +      │ Phase 6: 网站更新                          │   │
│         │  └─ ISR缓存刷新 → 网站显示最新数据         │   │
│         └──────────────────────────────────────────┘   │
│                                                         │
└─────────────────────────────────────────────────────────┘
```

---

## 🚀 部署工作流

### 首次部署（裸机Linux服务器）

```bash
# 1. 克隆代码到服务器
git clone <repo> ~/beauty-intelligence
cd ~/beauty-intelligence

# 2. 运行环境安装脚本（自动安装Python/Node/PG/Redis/Nginx）
chmod +x scripts/setup.sh
./scripts/setup.sh

# 3. 配置环境变量
cp backend/.env.example backend/.env
vi backend/.env
# 必填项：
#   SMTP_USER=your-email@jd.com
#   SMTP_PASS=your-smtp-password
#   DATABASE_URL=postgresql+asyncpg://beauty_admin:beauty_2024_secure@localhost:5432/beauty_intelligence

# 4. 初始化数据库
cd backend && source venv/bin/activate
python ../scripts/init_db.py

# 5. 发送测试邮件验证SMTP
python ../scripts/test_email.py

# 6. 设置systemd服务（开机自启）
sudo cp scripts/beauty-backend.service /etc/systemd/system/
sudo cp scripts/beauty-frontend.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable beauty-backend beauty-frontend
sudo systemctl start beauty-backend beauty-frontend

# 7. 配置Nginx
sudo cp nginx.conf /etc/nginx/conf.d/beauty-intelligence.conf
sudo nginx -t && sudo systemctl reload nginx

# 8. 验证
curl http://localhost:8000/health
curl http://localhost:3000
```

### 日常运维

```bash
# 查看服务状态
sudo systemctl status beauty-backend
sudo systemctl status beauty-frontend

# 查看日志
tail -f ~/beauty-intelligence/logs/backend.log

# 重启服务
sudo systemctl restart beauty-backend

# 手动触发一次采集（调试用）
cd ~/beauty-intelligence/backend
source venv/bin/activate
python -c "import asyncio; from app.scheduler.jobs import daily_collection_job; asyncio.run(daily_collection_job())"

# 手动触发一次邮件发送
python -c "import asyncio; from app.scheduler.jobs import daily_email_job; asyncio.run(daily_email_job())"
```

---

## 📐 系统架构图

```
              ┌─────────────────────────────────┐
              │         用户浏览器               │
              │  (http://beauty.internal.jd.com) │
              └──────────────┬──────────────────┘
                             │
              ┌──────────────▼──────────────────┐
              │           Nginx (:80)            │
              │    反向代理 + 静态缓存 + Gzip     │
              └──────┬──────────────────┬───────┘
                     │                  │
           /api/*    │                  │  /*
                     ▼                  ▼
  ┌────────────────────────┐  ┌────────────────────────┐
  │   FastAPI Backend      │  │   Next.js Frontend     │
  │   (:8000)              │  │   (:3000)              │
  │                        │  │                        │
  │  ┌─── API Routes ───┐ │  │  ┌── Pages ──────────┐│
  │  │ /api/daily/latest │ │  │  │ / (Dashboard)     ││
  │  │ /api/archive      │ │  │  │ /archive          ││
  │  │ /api/brands       │ │  │  │ /brands           ││
  │  └──────────────────┘ │  │  └────────────────────┘│
  │                        │  │                        │
  │  ┌─── Services ─────┐ │  │  ┌── Components ────┐ │
  │  │ Collectors (4)    │ │  │  │ NavBar (glass)   │ │
  │  │ Processors (2)    │ │  │  │ NewsCard         │ │
  │  │ Scoring Engine    │ │  │  │ BrandCard        │ │
  │  │ Email Service     │ │  │  │ TrendChart       │ │
  │  │ Report Generator  │ │  │  │ KPICard          │ │
  │  └──────────────────┘ │  │  └──────────────────┘ │
  │                        │  │                        │
  │  ┌─── Scheduler ────┐ │  └────────────────────────┘
  │  │ 7:30 采集         │ │
  │  │ 8:30 发邮件       │ │
  │  └──────────────────┘ │
  └──────────┬─────────────┘
             │
    ┌────────▼─────────┐   ┌──────────────┐
    │  PostgreSQL (:5432)│   │  Redis (:6379)│
    │  (数据持久化)      │   │  (缓存加速)   │
    └──────────────────┘   └──────────────┘
             │
             │  每天 8:30
             ▼
    ┌──────────────────┐
    │  smtp.jd.com:465  │
    │  → 团队邮箱       │
    └──────────────────┘
```

---

## 📊 品牌评分算法详解

```
品牌总分 = Σ (各维度得分 × 权重)

┌─────────────────────────────────────────────────────────┐
│  维度              │ 权重  │ 数据来源              │ 算法   │
├───────────────────────────────────────────────────────── ┤
│  社媒声量增速      │ 25%   │ 微博/小红书/抖音趋势  │ 本周vs上周增长率 │
│  电商销售增速      │ 20%   │ 销售新闻/JD排名       │ 关键词命中次数   │
│  搜索热度趋势      │ 20%   │ 百度/Google搜索      │ 趋势出现频次     │
│  融资信号          │ 20%   │ 融资新闻             │ 月内融资新闻数   │
│  新品活跃度        │ 15%   │ 新品新闻/NMPA        │ 2周内新品提及    │
└─────────────────────────────────────────────────────────┘

评分区间：
  90-100: 🔥 爆发式增长 — 强烈关注
  70-89:  📈 高速增长 — 建议跟踪
  50-69:  📊 稳步增长 — 值得关注
  30-49:  ➡️ 平稳 — 常规观察
  0-29:   📉 低迷 — 暂时搁置
```

---

## 🔐 配置说明

### 环境变量 (`backend/.env`)

```env
# 数据库
DATABASE_URL=postgresql+asyncpg://beauty_admin:beauty_2024_secure@localhost:5432/beauty_intelligence
REDIS_URL=redis://localhost:6379/0

# 邮件
SMTP_HOST=smtp.jd.com
SMTP_PORT=465
SMTP_USER=your-sender@jd.com
SMTP_PASS=your-password-here

# 收件人（逗号分隔多人）
RECIPIENTS=zhaorunxi.rancy@jd.com

# 调度时间
COLLECTION_HOUR=7
COLLECTION_MINUTE=30
EMAIL_HOUR=8
EMAIL_MINUTE=30

# 应用
DEBUG=false
FRONTEND_URL=http://localhost:3000
```

---

## 📋 后续迭代路线图

### Phase 2（2-4周）
- [ ] 接入新榜API — 小红书/微博/抖音官方数据
- [ ] 接入蝉妈妈API — 抖音电商真实销售数据
- [ ] 接入巨量算数 — 抖音搜索趋势
- [ ] 品牌评分算法校准（基于真实数据反馈）

### Phase 3（1-2月）
- [ ] JD内部数据仓库对接（京东万象/数坊）
- [ ] 添加邮件退订管理
- [ ] 移动端适配优化
- [ ] 品牌对比功能
- [ ] 周报/月报总结邮件

### Phase 4（3月+）
- [ ] AI驱动的品牌潜力预测（基于历史数据训练）
- [ ] 个性化推送（根据团队成员关注领域）
- [ ] API开放给其他团队接入
- [ ] 魔镜市场情报集成（跨平台销售数据）

---

## ✅ 使用指南

### 测试邮件发送
```bash
cd ~/beauty-intelligence/backend
source venv/bin/activate
python ../scripts/test_email.py zhaorunxi.rancy@jd.com
```

### 查看邮件预览（无需SMTP）
运行测试脚本后，打开 `logs/email_preview.html` 即可在浏览器中预览邮件效果。

### 添加/修改收件人
编辑 `backend/.env` 中的 `RECIPIENTS` 字段，多人用逗号分隔：
```env
RECIPIENTS=zhaorunxi.rancy@jd.com,colleague1@jd.com,colleague2@jd.com
```

### 调整发送时间
编辑 `backend/.env`：
```env
COLLECTION_HOUR=7     # 采集开始时间（小时）
COLLECTION_MINUTE=30  # 采集开始时间（分钟）
EMAIL_HOUR=8          # 邮件发送时间（小时）
EMAIL_MINUTE=30       # 邮件发送时间（分钟）
```

---

*本文档随项目迭代持续更新。*

# 美妆行业每日智能简报平台
# Beauty Intelligence Daily Briefing Platform

每天早上8:30自动推送美妆行业热点新闻、高增长品牌分析和社媒趋势追踪。

## 功能

- 📰 **每日热点新闻** — 自动聚合中国+全球美妆行业新闻 (5-8条/天)
- 🚀 **高增长品牌挖掘** — 基于多维数据评分发现潜力品牌 (2-3个/天)
- 📊 **社媒趋势追踪** — 微博/小红书/抖音美妆热门话题实时跟踪
- 📧 **邮件自动推送** — 每天8:30发送精美HTML邮件报告
- 🌐 **在线查阅** — Apple风格网站，支持历史存档浏览

## 技术栈

- **前端**: Next.js 14 + TypeScript + Tailwind CSS
- **后端**: Python FastAPI + SQLAlchemy + APScheduler
- **数据库**: PostgreSQL 16 + Redis 7
- **部署**: Nginx + systemd (裸机Linux)

## 快速开始

### 1. 环境安装
```bash
chmod +x scripts/setup.sh
./scripts/setup.sh
```

### 2. 配置环境变量
```bash
cp backend/.env.example backend/.env
# 编辑 .env 填入SMTP密码等信息
```

### 3. 初始化数据库
```bash
cd backend
source venv/bin/activate
python ../scripts/init_db.py
```

### 4. 启动服务
```bash
chmod +x scripts/start.sh
./scripts/start.sh
```

### 5. 发送测试邮件
```bash
cd backend
source venv/bin/activate
python ../scripts/test_email.py
```

## 使用 systemd 管理（生产环境）

```bash
sudo cp scripts/beauty-backend.service /etc/systemd/system/
sudo cp scripts/beauty-frontend.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable beauty-backend beauty-frontend
sudo systemctl start beauty-backend beauty-frontend
```

## 每日数据管线

```
07:30  定时触发 → 启动数据采集器（并行）
07:30-08:00  数据采集 → NLP处理 → 去重分类
08:00-08:15  品牌评分算法运行
08:15-08:25  组装日报 → 渲染HTML邮件
08:25-08:30  发送邮件 → 更新网站
```

## 项目结构

```
beauty-intelligence/
├── backend/          # Python FastAPI 后端
├── frontend/         # Next.js 前端
├── scripts/          # 部署和运维脚本
├── nginx.conf        # Nginx 反向代理配置
└── README.md
```

## 数据来源

### Phase 1 (免费)
- RSS: Beauty Independent, GCI, Premium Beauty News
- 爬虫: CBO化妆品财经在线, 品观, 第一财经
- API: 微博热搜, Google Trends, IT桔子

### Phase 2 (付费扩展)
- 新榜 API (跨平台社媒监控)
- 蝉妈妈 API (抖音电商数据)
- 巨量算数 (搜索趋势)

## 联系

- 邮件: zhaorunxi.rancy@jd.com

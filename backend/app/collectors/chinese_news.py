import logging
import re
from datetime import datetime
from typing import List, Dict, Any

from bs4 import BeautifulSoup

from app.collectors.base import BaseCollector
from app.models.news import NewsCategory

logger = logging.getLogger(__name__)

# Chinese beauty news sources
CHINESE_SOURCES = [
    {
        "name": "CBO化妆品财经在线",
        "url": "https://www.cbo.cn/article/list/0",
        "base_url": "https://www.cbo.cn",
        "encoding": "utf-8",
        "article_selector": ".article-list .article-item, .news-list li, .list-item",
        "title_selector": "a h3, a .title, .news-title a",
        "link_selector": "a",
        "summary_selector": ".desc, .summary, .article-desc",
        "time_selector": ".time, .date, .pub-time",
    },
    {
        "name": "品观网",
        "url": "https://www.pinguan.com/news",
        "base_url": "https://www.pinguan.com",
        "encoding": "utf-8",
        "article_selector": ".news-item, .article-item, .list-item",
        "title_selector": ".title a, h3 a, .news-title",
        "link_selector": "a",
        "summary_selector": ".desc, .intro, .summary",
        "time_selector": ".time, .date, span.pub-date",
    },
    {
        "name": "第一财经",
        "url": "https://www.yicai.com/news/",
        "base_url": "https://www.yicai.com",
        "encoding": "utf-8",
        "article_selector": ".f-main-list .m-item, .news-item",
        "title_selector": "h2 a, .f-ff0 a, .title a",
        "link_selector": "a",
        "summary_selector": ".f-fs1, .desc, .m-item-text",
        "time_selector": ".f-time, .m-item-time, .date",
        "beauty_filter": True,  # Only include beauty-related articles
    },
]

# Keywords to identify beauty-related content in Chinese
BEAUTY_KEYWORDS_CN = [
    "美妆", "化妆品", "护肤", "彩妆", "口红", "面膜", "精华",
    "美容", "防晒", "卸妆", "洗面奶", "眼霜", "乳液", "面霜",
    "香水", "唇膏", "粉底", "眉笔", "睫毛膏", "腮红",
    "欧莱雅", "雅诗兰黛", "兰蔻", "SK-II", "资生堂",
    "完美日记", "花西子", "珀莱雅", "薇诺娜", "润百颜",
    "功效护肤", "成分党", "医美", "玻尿酸", "烟酰胺",
    "国货美妆", "新锐品牌", "日化", "个护", "洗护",
]


class ChineseNewsCollector(BaseCollector):
    """
    Collects beauty industry news from Chinese language sources.
    Uses BeautifulSoup for HTML parsing with proper encoding handling.
    """

    def __init__(self):
        super().__init__(max_retries=3, rate_limit_delay=3.0, timeout=30.0)

    async def collect(self) -> List[Dict[str, Any]]:
        """Collect articles from all Chinese news sources."""
        all_articles = []

        for source_config in CHINESE_SOURCES:
            try:
                articles = await self._fetch_source(source_config)
                all_articles.extend(articles)
                logger.info(
                    f"[ChineseNews] Fetched {len(articles)} articles from {source_config['name']}"
                )
            except Exception as e:
                logger.error(
                    f"[ChineseNews] Error fetching {source_config['name']}: {e}"
                )

        return all_articles

    async def _fetch_source(self, config: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Fetch and parse articles from a single Chinese news source."""
        response = await self.fetch_with_retry(config["url"])
        if not response:
            return []

        # Handle encoding
        content = response.content
        encoding = config.get("encoding", "utf-8")

        # Try to detect encoding from response headers
        if response.encoding:
            encoding = response.encoding

        try:
            html_text = content.decode(encoding, errors="replace")
        except (UnicodeDecodeError, LookupError):
            html_text = content.decode("utf-8", errors="replace")

        # Parse HTML
        soup = BeautifulSoup(html_text, "lxml")
        articles = []

        # Try multiple selectors to find articles
        article_elements = self._find_articles(soup, config)

        for element in article_elements[:15]:  # Limit to 15 articles per source
            article = self._parse_article(element, config)
            if article:
                # Apply beauty filter if needed
                if config.get("beauty_filter"):
                    if not self._is_beauty_related(article["title"] + (article.get("summary") or "")):
                        continue
                articles.append(article)

        return articles

    def _find_articles(self, soup: BeautifulSoup, config: Dict[str, Any]) -> list:
        """Find article elements using configured selectors."""
        selectors = config["article_selector"].split(", ")
        elements = []
        for selector in selectors:
            found = soup.select(selector)
            if found:
                elements.extend(found)
                break
        # Fallback: try common patterns
        if not elements:
            for fallback_selector in [
                ".news-list li", ".article-list li",
                ".list-wrap .item", "article", ".post-item"
            ]:
                found = soup.select(fallback_selector)
                if found:
                    elements = found
                    break
        return elements

    def _parse_article(self, element: Any, config: Dict[str, Any]) -> Dict[str, Any] | None:
        """Parse a single article element."""
        try:
            # Extract title
            title = ""
            title_selectors = config["title_selector"].split(", ")
            for sel in title_selectors:
                title_elem = element.select_one(sel)
                if title_elem:
                    title = title_elem.get_text(strip=True)
                    break
            if not title:
                # Try getting text from first link
                link_elem = element.select_one("a")
                if link_elem:
                    title = link_elem.get_text(strip=True)
            if not title or len(title) < 4:
                return None

            # Extract URL
            url = ""
            link_elem = element.select_one(config["link_selector"])
            if link_elem and link_elem.get("href"):
                url = link_elem["href"]
                if url.startswith("/"):
                    url = config["base_url"] + url
                elif not url.startswith("http"):
                    url = config["base_url"] + "/" + url

            if not url:
                return None

            # Extract summary
            summary = ""
            summary_selectors = config["summary_selector"].split(", ")
            for sel in summary_selectors:
                summary_elem = element.select_one(sel)
                if summary_elem:
                    summary = summary_elem.get_text(strip=True)
                    break

            # Extract time
            published_at = None
            time_selectors = config["time_selector"].split(", ")
            for sel in time_selectors:
                time_elem = element.select_one(sel)
                if time_elem:
                    time_text = time_elem.get_text(strip=True)
                    published_at = self._parse_chinese_date(time_text)
                    break

            # Extract image
            image_url = None
            img_elem = element.select_one("img")
            if img_elem:
                image_url = img_elem.get("src") or img_elem.get("data-src")
                if image_url and image_url.startswith("//"):
                    image_url = "https:" + image_url
                elif image_url and image_url.startswith("/"):
                    image_url = config["base_url"] + image_url

            return {
                "title": title,
                "summary": summary[:500] if summary else None,
                "source": config["name"],
                "url": url,
                "image_url": image_url,
                "category": NewsCategory.OTHER,
                "published_at": published_at,
                "collected_at": datetime.utcnow(),
                "is_featured": False,
            }

        except Exception as e:
            logger.warning(f"[ChineseNews] Parse error: {e}")
            return None

    def _parse_chinese_date(self, date_str: str) -> datetime | None:
        """Parse various Chinese date formats."""
        if not date_str:
            return None

        date_str = date_str.strip()

        # Common patterns
        patterns = [
            (r"(\d{4})-(\d{1,2})-(\d{1,2})\s*(\d{1,2}):(\d{1,2})", "%Y-%m-%d %H:%M"),
            (r"(\d{4})-(\d{1,2})-(\d{1,2})", "%Y-%m-%d"),
            (r"(\d{4})年(\d{1,2})月(\d{1,2})日", None),
            (r"(\d{1,2})月(\d{1,2})日", None),
            (r"(\d+)分钟前", None),
            (r"(\d+)小时前", None),
            (r"今天\s*(\d{1,2}):(\d{1,2})", None),
        ]

        try:
            # Try YYYY-MM-DD HH:MM
            match = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})\s+(\d{1,2}):(\d{1,2})", date_str)
            if match:
                return datetime(
                    int(match.group(1)), int(match.group(2)), int(match.group(3)),
                    int(match.group(4)), int(match.group(5))
                )

            # Try YYYY-MM-DD
            match = re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", date_str)
            if match:
                return datetime(int(match.group(1)), int(match.group(2)), int(match.group(3)))

            # Try YYYY年MM月DD日
            match = re.search(r"(\d{4})年(\d{1,2})月(\d{1,2})日", date_str)
            if match:
                return datetime(int(match.group(1)), int(match.group(2)), int(match.group(3)))

            # Try MM月DD日 (current year)
            match = re.search(r"(\d{1,2})月(\d{1,2})日", date_str)
            if match:
                now = datetime.utcnow()
                return datetime(now.year, int(match.group(1)), int(match.group(2)))

        except (ValueError, TypeError):
            pass

        return None

    def _is_beauty_related(self, text: str) -> bool:
        """Check if text contains beauty-related keywords."""
        text_lower = text.lower()
        return any(keyword in text_lower for keyword in BEAUTY_KEYWORDS_CN)

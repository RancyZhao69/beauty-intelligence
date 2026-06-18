import logging
from datetime import date, datetime
from typing import List, Dict, Any

from app.collectors.base import BaseCollector
from app.models.trend import Platform

logger = logging.getLogger(__name__)

# Beauty-related keywords for filtering Weibo hot searches
BEAUTY_KEYWORDS = [
    "美妆", "护肤", "化妆品", "口红", "面膜", "精华", "防晒",
    "彩妆", "眼影", "粉底", "唇膏", "腮红", "眉笔", "睫毛膏",
    "卸妆", "洗面奶", "乳液", "面霜", "眼霜", "水乳",
    "香水", "身体乳", "发膜", "洗发水", "沐浴露",
    "医美", "玻尿酸", "烟酰胺", "视黄醇", "水杨酸",
    "欧莱雅", "雅诗兰黛", "兰蔻", "SK-II", "资生堂", "迪奥",
    "完美日记", "花西子", "珀莱雅", "薇诺娜", "华熙生物",
    "colorkey", "橘朵", "毛戈平", "INTO YOU",
    "颜值", "素颜", "妆容", "种草", "测评",
    "成分", "敏感肌", "油皮", "干皮", "混油",
]

# Weibo hot search API endpoint
WEIBO_HOT_SEARCH_URL = "https://weibo.com/ajax/side/hotSearch"

# Backup endpoint for Weibo trending
WEIBO_REALTIME_HOT_URL = "https://weibo.com/ajax/statuses/hot_band"


class WeiboTrendCollector(BaseCollector):
    """
    Collects beauty-related trending topics from Weibo.
    Fetches the hot search list and filters for beauty/cosmetics topics.
    """

    def __init__(self):
        super().__init__(max_retries=3, rate_limit_delay=2.0, timeout=20.0)

    async def collect(self) -> List[Dict[str, Any]]:
        """Collect beauty-related trends from Weibo hot search."""
        trends = []

        # Try primary endpoint
        primary_trends = await self._fetch_hot_search()
        if primary_trends:
            trends.extend(primary_trends)
        else:
            # Fallback to realtime hot endpoint
            fallback_trends = await self._fetch_realtime_hot()
            if fallback_trends:
                trends.extend(fallback_trends)

        logger.info(f"[WeiboTrend] Found {len(trends)} beauty-related trends")
        return trends

    async def _fetch_hot_search(self) -> List[Dict[str, Any]]:
        """Fetch from Weibo hot search API."""
        response = await self.fetch_with_retry(WEIBO_HOT_SEARCH_URL)
        if not response:
            return []

        try:
            data = response.json()
            if data.get("ok") != 1:
                logger.warning("[WeiboTrend] Hot search API returned non-ok status")
                return []

            realtime = data.get("data", {}).get("realtime", [])
            return self._filter_beauty_topics(realtime, source="hot_search")

        except Exception as e:
            logger.error(f"[WeiboTrend] Error parsing hot search response: {e}")
            return []

    async def _fetch_realtime_hot(self) -> List[Dict[str, Any]]:
        """Fetch from Weibo realtime hot band API (fallback)."""
        response = await self.fetch_with_retry(WEIBO_REALTIME_HOT_URL)
        if not response:
            return []

        try:
            data = response.json()
            if data.get("ok") != 1:
                return []

            band_list = data.get("data", {}).get("band_list", [])
            return self._filter_beauty_topics(band_list, source="realtime")

        except Exception as e:
            logger.error(f"[WeiboTrend] Error parsing realtime hot response: {e}")
            return []

    def _filter_beauty_topics(
        self, topics: List[Dict], source: str
    ) -> List[Dict[str, Any]]:
        """Filter topics for beauty-related content."""
        beauty_trends = []
        today = date.today()

        for idx, topic in enumerate(topics):
            # Extract topic text based on source format
            if source == "hot_search":
                word = topic.get("word", "") or topic.get("note", "")
                heat = topic.get("num", 0) or topic.get("raw_hot", 0)
                rank = topic.get("rank", idx + 1)
            else:  # realtime
                word = topic.get("word", "") or topic.get("note", "")
                heat = topic.get("num", 0) or topic.get("raw_hot", 0)
                rank = idx + 1

            if not word:
                continue

            # Check if topic is beauty-related
            if not self._is_beauty_related(word):
                continue

            # Categorize the topic
            category = self._categorize_trend(word)

            beauty_trends.append({
                "platform": Platform.WEIBO,
                "topic": word,
                "heat_value": float(heat) if heat else 0.0,
                "category": category,
                "date": today,
                "rank": rank,
                "collected_at": datetime.utcnow(),
            })

        return beauty_trends

    def _is_beauty_related(self, text: str) -> bool:
        """Check if a topic contains beauty-related keywords."""
        text_lower = text.lower()
        return any(keyword.lower() in text_lower for keyword in BEAUTY_KEYWORDS)

    def _categorize_trend(self, text: str) -> str:
        """Categorize a beauty trend topic."""
        skincare_keywords = ["护肤", "精华", "面霜", "乳液", "防晒", "面膜", "眼霜", "敏感肌", "成分"]
        makeup_keywords = ["彩妆", "口红", "眼影", "粉底", "腮红", "眉笔", "睫毛膏", "妆容"]
        brand_keywords = ["欧莱雅", "雅诗兰黛", "兰蔻", "花西子", "完美日记", "珀莱雅"]

        if any(kw in text for kw in skincare_keywords):
            return "skincare"
        elif any(kw in text for kw in makeup_keywords):
            return "makeup"
        elif any(kw in text for kw in brand_keywords):
            return "brand"
        else:
            return "general"

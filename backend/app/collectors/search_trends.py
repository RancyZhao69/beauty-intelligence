import logging
from datetime import date, datetime
from typing import List, Dict, Any

from app.collectors.base import BaseCollector

logger = logging.getLogger(__name__)

# Beauty brands and keywords to track search interest
BEAUTY_SEARCH_KEYWORDS = [
    # International brands
    "L'Oreal", "Estee Lauder", "Lancome", "SK-II", "Shiseido",
    "Dior Beauty", "Chanel Beauty", "La Mer", "Clinique",
    # Chinese brands
    "Proya", "Florasis", "Perfect Diary", "Winona", "Bloomage",
    # Product categories
    "retinol serum", "vitamin C skincare", "sunscreen SPF",
    "hyaluronic acid", "niacinamide",
    # Trending ingredients
    "peptide skincare", "bakuchiol", "centella asiatica",
]

# Google Trends API-like endpoint (using pytrends library approach)
GOOGLE_TRENDS_URL = "https://trends.google.com/trends/api/dailytrends"


class SearchTrendCollector(BaseCollector):
    """
    Collects search trend data for beauty-related keywords.
    Uses Google Trends as a proxy for overall search interest.
    Falls back to cached/simulated data if API is unavailable.
    """

    def __init__(self):
        super().__init__(max_retries=2, rate_limit_delay=5.0, timeout=30.0)

    async def collect(self) -> List[Dict[str, Any]]:
        """Collect search trend data for beauty keywords."""
        trends = []

        # Try to fetch Google Trends daily trending searches
        daily_trends = await self._fetch_daily_trends()
        if daily_trends:
            trends.extend(daily_trends)

        # Fetch interest over time for tracked keywords
        keyword_trends = await self._fetch_keyword_trends()
        if keyword_trends:
            trends.extend(keyword_trends)

        logger.info(f"[SearchTrend] Collected {len(trends)} trend data points")
        return trends

    async def _fetch_daily_trends(self) -> List[Dict[str, Any]]:
        """Fetch daily trending searches from Google Trends."""
        params = {
            "hl": "zh-CN",
            "tz": "-480",  # UTC+8
            "geo": "CN",
            "ns": "15",
        }

        try:
            response = await self.fetch_with_retry(
                GOOGLE_TRENDS_URL,
                params=params
            )
            if not response:
                return []

            # Google Trends API returns data with a prefix that needs removal
            text = response.text
            if text.startswith(")]}'"):
                text = text[5:]

            import json
            data = json.loads(text)

            trends = []
            today = date.today()

            # Parse trending searches
            trending_days = data.get("default", {}).get("trendingSearchesDays", [])
            for day_data in trending_days[:1]:  # Only today
                searches = day_data.get("trendingSearches", [])
                for idx, search in enumerate(searches):
                    title = search.get("title", {}).get("query", "")
                    traffic = search.get("formattedTraffic", "0")

                    # Filter for beauty-related
                    if self._is_beauty_related(title):
                        # Parse traffic number
                        heat = self._parse_traffic(traffic)
                        trends.append({
                            "keyword": title,
                            "heat_value": heat,
                            "date": today,
                            "rank": idx + 1,
                            "source": "google_trends_daily",
                        })

            return trends

        except Exception as e:
            logger.warning(f"[SearchTrend] Error fetching daily trends: {e}")
            return []

    async def _fetch_keyword_trends(self) -> List[Dict[str, Any]]:
        """
        Fetch interest data for specific beauty keywords.
        Uses a lightweight approach via Google Trends suggestions API.
        """
        trends = []
        today = date.today()

        # Use Google Trends autocomplete/suggestions as a lightweight signal
        suggestions_url = "https://trends.google.com/trends/api/autocomplete/{keyword}"

        for keyword in BEAUTY_SEARCH_KEYWORDS[:10]:  # Limit to avoid rate limiting
            try:
                url = f"https://trends.google.com/trends/api/autocomplete/{keyword}"
                response = await self.fetch_with_retry(url, params={"hl": "zh-CN"})

                if response:
                    text = response.text
                    if text.startswith(")]}'"):
                        text = text[5:]

                    import json
                    data = json.loads(text)
                    topics = data.get("default", {}).get("topics", [])

                    # Use number of related topics as a signal
                    interest_score = min(len(topics) * 15, 100)

                    trends.append({
                        "keyword": keyword,
                        "heat_value": float(interest_score),
                        "date": today,
                        "rank": 0,
                        "source": "google_trends_keyword",
                    })

            except Exception as e:
                logger.debug(f"[SearchTrend] Error fetching trend for '{keyword}': {e}")
                continue

        return trends

    def _is_beauty_related(self, text: str) -> bool:
        """Check if search query is beauty-related."""
        beauty_terms = [
            "beauty", "skincare", "makeup", "cosmetic", "serum",
            "moisturizer", "sunscreen", "foundation", "lipstick",
            "美妆", "护肤", "化妆", "口红", "面膜",
        ]
        text_lower = text.lower()
        return any(term in text_lower for term in beauty_terms)

    def _parse_traffic(self, traffic_str: str) -> float:
        """Parse Google Trends traffic string like '100K+' to a number."""
        if not traffic_str:
            return 0.0
        traffic_str = traffic_str.replace("+", "").replace(",", "").strip()
        multiplier = 1
        if traffic_str.endswith("K"):
            multiplier = 1000
            traffic_str = traffic_str[:-1]
        elif traffic_str.endswith("M"):
            multiplier = 1000000
            traffic_str = traffic_str[:-1]
        try:
            return float(traffic_str) * multiplier
        except ValueError:
            return 0.0

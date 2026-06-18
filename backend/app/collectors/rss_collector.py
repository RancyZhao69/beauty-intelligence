import logging
from datetime import datetime
from typing import List, Dict, Any

import feedparser

from app.collectors.base import BaseCollector
from app.models.news import NewsCategory

logger = logging.getLogger(__name__)

# Beauty industry RSS feed sources
RSS_FEEDS = [
    {
        "name": "Beauty Independent",
        "url": "https://www.beautyindependent.com/feed/",
        "language": "en",
    },
    {
        "name": "Global Cosmetic Industry",
        "url": "https://www.gcimagazine.com/feed",
        "language": "en",
    },
    {
        "name": "Premium Beauty News",
        "url": "https://www.premiumbeautynews.com/en/?format=feed&type=rss",
        "language": "en",
    },
    {
        "name": "CosmeticsDesign",
        "url": "https://www.cosmeticsdesign.com/var/wrbm_gb_food_pharma/storage/original/application/rss.xml",
        "language": "en",
    },
    {
        "name": "Cosmetics Business",
        "url": "https://www.cosmeticsbusiness.com/rss",
        "language": "en",
    },
]


class RSSCollector(BaseCollector):
    """
    Collects news from beauty industry RSS feeds.
    Parses feed entries and returns structured news article data.
    """

    def __init__(self):
        super().__init__(max_retries=3, rate_limit_delay=2.0, timeout=30.0)

    async def collect(self) -> List[Dict[str, Any]]:
        """Collect articles from all configured RSS feeds."""
        all_articles = []

        for feed_config in RSS_FEEDS:
            try:
                articles = await self._fetch_feed(feed_config)
                all_articles.extend(articles)
                logger.info(
                    f"[RSSCollector] Fetched {len(articles)} articles from {feed_config['name']}"
                )
            except Exception as e:
                logger.error(
                    f"[RSSCollector] Error fetching feed {feed_config['name']}: {e}"
                )

        return all_articles

    async def _fetch_feed(self, feed_config: Dict[str, str]) -> List[Dict[str, Any]]:
        """Fetch and parse a single RSS feed."""
        response = await self.fetch_with_retry(feed_config["url"])
        if not response:
            return []

        # Parse the RSS feed
        feed = feedparser.parse(response.text)
        articles = []

        for entry in feed.entries[:20]:  # Limit to 20 most recent per feed
            article = self._parse_entry(entry, feed_config)
            if article:
                articles.append(article)

        return articles

    def _parse_entry(self, entry: Any, feed_config: Dict[str, str]) -> Dict[str, Any] | None:
        """Parse a single feed entry into article data."""
        try:
            # Extract title
            title = entry.get("title", "").strip()
            if not title:
                return None

            # Extract URL
            url = entry.get("link", "").strip()
            if not url:
                return None

            # Extract summary/description
            summary = ""
            if hasattr(entry, "summary"):
                summary = entry.summary
            elif hasattr(entry, "description"):
                summary = entry.description
            # Clean HTML from summary
            summary = self._clean_html(summary)
            # Truncate if too long
            if len(summary) > 500:
                summary = summary[:497] + "..."

            # Extract publication date
            published_at = None
            if hasattr(entry, "published_parsed") and entry.published_parsed:
                try:
                    published_at = datetime(*entry.published_parsed[:6])
                except (TypeError, ValueError):
                    pass
            elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
                try:
                    published_at = datetime(*entry.updated_parsed[:6])
                except (TypeError, ValueError):
                    pass

            # Extract image URL
            image_url = self._extract_image(entry)

            return {
                "title": title,
                "summary": summary,
                "source": feed_config["name"],
                "url": url,
                "image_url": image_url,
                "category": NewsCategory.OTHER,
                "published_at": published_at,
                "collected_at": datetime.utcnow(),
                "is_featured": False,
            }

        except Exception as e:
            logger.warning(f"[RSSCollector] Failed to parse entry: {e}")
            return None

    def _extract_image(self, entry: Any) -> str | None:
        """Try to extract an image URL from the feed entry."""
        # Check media:content
        if hasattr(entry, "media_content") and entry.media_content:
            for media in entry.media_content:
                if media.get("medium") == "image" or media.get("type", "").startswith("image"):
                    return media.get("url")

        # Check media:thumbnail
        if hasattr(entry, "media_thumbnail") and entry.media_thumbnail:
            return entry.media_thumbnail[0].get("url")

        # Check enclosures
        if hasattr(entry, "enclosures") and entry.enclosures:
            for enc in entry.enclosures:
                if enc.get("type", "").startswith("image"):
                    return enc.get("href") or enc.get("url")

        return None

    def _clean_html(self, text: str) -> str:
        """Remove HTML tags from text."""
        if not text:
            return ""
        import re
        # Remove HTML tags
        clean = re.sub(r"<[^>]+>", "", text)
        # Remove extra whitespace
        clean = re.sub(r"\s+", " ", clean).strip()
        # Decode HTML entities
        import html
        clean = html.unescape(clean)
        return clean

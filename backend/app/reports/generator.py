import logging
from datetime import date, datetime, timedelta
from typing import Dict, Any, List, Optional

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.news import NewsArticle, NewsCategory
from app.models.brand import Brand, BrandScore
from app.models.trend import SocialTrend, Platform

logger = logging.getLogger(__name__)


class DailyReportGenerator:
    """
    Generates the daily intelligence report by assembling
    all collected and processed data for a given date.
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    async def compile_report(self, target_date: date = None) -> Dict[str, Any]:
        """
        Compile the full daily report for a given date.

        Args:
            target_date: Date to compile report for (defaults to today)

        Returns:
            Structured report dictionary containing all sections.
        """
        if target_date is None:
            target_date = date.today()

        logger.info(f"[ReportGen] Compiling report for {target_date}")

        # Gather all report sections
        news = await self._get_news(target_date)
        featured_news = await self._get_featured_news(target_date)
        brand_spotlight = await self._get_brand_spotlight(target_date)
        social_trends = await self._get_social_trends(target_date)
        category_summary = await self._get_category_summary(target_date)
        stats = await self._get_daily_stats(target_date)

        report = {
            "date": target_date.isoformat(),
            "generated_at": datetime.utcnow().isoformat(),
            "stats": stats,
            "featured_news": featured_news,
            "news_by_category": news,
            "category_summary": category_summary,
            "brand_spotlight": brand_spotlight,
            "social_trends": social_trends,
        }

        logger.info(
            f"[ReportGen] Report compiled: {stats.get('total_news', 0)} news, "
            f"{len(brand_spotlight)} brands, {len(social_trends)} trends"
        )

        return report

    async def _get_news(self, target_date: date) -> Dict[str, List[Dict]]:
        """Get news articles grouped by category."""
        start_time = datetime.combine(target_date, datetime.min.time())
        end_time = datetime.combine(target_date + timedelta(days=1), datetime.min.time())

        query = select(NewsArticle).where(
            and_(
                NewsArticle.collected_at >= start_time,
                NewsArticle.collected_at < end_time,
            )
        ).order_by(NewsArticle.published_at.desc().nulls_last())

        result = await self.session.execute(query)
        articles = result.scalars().all()

        # Group by category
        news_by_category: Dict[str, List[Dict]] = {}
        for article in articles:
            cat = article.category.value if article.category else "OTHER"
            if cat not in news_by_category:
                news_by_category[cat] = []
            news_by_category[cat].append(article.to_dict())

        return news_by_category

    async def _get_featured_news(self, target_date: date) -> List[Dict]:
        """Get featured/highlighted news articles."""
        start_time = datetime.combine(target_date, datetime.min.time())
        end_time = datetime.combine(target_date + timedelta(days=1), datetime.min.time())

        query = (
            select(NewsArticle)
            .where(
                and_(
                    NewsArticle.collected_at >= start_time,
                    NewsArticle.collected_at < end_time,
                    NewsArticle.is_featured == True,
                )
            )
            .order_by(NewsArticle.published_at.desc().nulls_last())
            .limit(5)
        )

        result = await self.session.execute(query)
        articles = result.scalars().all()
        return [a.to_dict() for a in articles]

    async def _get_brand_spotlight(self, target_date: date) -> List[Dict]:
        """Get top growing brands for the spotlight section."""
        query = (
            select(BrandScore, Brand)
            .join(Brand, BrandScore.brand_id == Brand.id)
            .where(BrandScore.date == target_date)
            .order_by(BrandScore.total_score.desc())
            .limit(3)
        )

        result = await self.session.execute(query)
        rows = result.all()

        spotlight = []
        for score, brand in rows:
            spotlight.append({
                "brand": brand.to_dict(),
                "score": score.to_dict(),
                "rank": len(spotlight) + 1,
            })

        return spotlight

    async def _get_social_trends(self, target_date: date) -> List[Dict]:
        """Get top social media trends for the day."""
        query = (
            select(SocialTrend)
            .where(SocialTrend.date == target_date)
            .order_by(SocialTrend.heat_value.desc())
            .limit(10)
        )

        result = await self.session.execute(query)
        trends = result.scalars().all()
        return [t.to_dict() for t in trends]

    async def _get_category_summary(self, target_date: date) -> Dict[str, int]:
        """Get count of articles per category."""
        start_time = datetime.combine(target_date, datetime.min.time())
        end_time = datetime.combine(target_date + timedelta(days=1), datetime.min.time())

        query = (
            select(NewsArticle.category, func.count(NewsArticle.id))
            .where(
                and_(
                    NewsArticle.collected_at >= start_time,
                    NewsArticle.collected_at < end_time,
                )
            )
            .group_by(NewsArticle.category)
        )

        result = await self.session.execute(query)
        rows = result.all()

        summary = {}
        for category, count in rows:
            cat_name = category.value if category else "OTHER"
            summary[cat_name] = count

        return summary

    async def _get_daily_stats(self, target_date: date) -> Dict[str, Any]:
        """Calculate summary statistics for the day."""
        start_time = datetime.combine(target_date, datetime.min.time())
        end_time = datetime.combine(target_date + timedelta(days=1), datetime.min.time())

        # Total news count
        news_count_query = select(func.count(NewsArticle.id)).where(
            and_(
                NewsArticle.collected_at >= start_time,
                NewsArticle.collected_at < end_time,
            )
        )
        result = await self.session.execute(news_count_query)
        total_news = result.scalar() or 0

        # Trends count
        trends_count_query = select(func.count(SocialTrend.id)).where(
            SocialTrend.date == target_date
        )
        result = await self.session.execute(trends_count_query)
        total_trends = result.scalar() or 0

        # Brands scored
        brands_query = select(func.count(BrandScore.id)).where(
            BrandScore.date == target_date
        )
        result = await self.session.execute(brands_query)
        brands_scored = result.scalar() or 0

        # Source count
        sources_query = (
            select(func.count(func.distinct(NewsArticle.source)))
            .where(
                and_(
                    NewsArticle.collected_at >= start_time,
                    NewsArticle.collected_at < end_time,
                )
            )
        )
        result = await self.session.execute(sources_query)
        source_count = result.scalar() or 0

        return {
            "total_news": total_news,
            "total_trends": total_trends,
            "brands_scored": brands_scored,
            "source_count": source_count,
            "report_date": target_date.isoformat(),
        }

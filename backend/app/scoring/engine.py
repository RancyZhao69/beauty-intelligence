import logging
from datetime import date, datetime, timedelta
from typing import List, Dict, Any, Optional

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.brand import Brand, BrandScore
from app.models.news import NewsArticle, NewsCategory
from app.models.trend import SocialTrend

logger = logging.getLogger(__name__)

# Scoring weights (must sum to 1.0)
SCORE_WEIGHTS = {
    "social_growth_rate": 0.25,
    "sales_growth_rate": 0.20,
    "search_trend_score": 0.20,
    "funding_signal": 0.20,
    "new_product_activity": 0.15,
}

# Analysis templates (Chinese)
ANALYSIS_TEMPLATES = {
    "high_social": "社交媒体热度大幅增长，{brand}在{platform}平台的讨论度显著提升，表明品牌认知度正在快速扩大。",
    "high_funding": "{brand}近期获得资本关注，融资信号强烈，资金注入将助力品牌加速扩张和研发投入。",
    "high_product": "{brand}新品发布活跃，产品创新节奏加快，展现出强劲的研发实力和市场拓展意愿。",
    "high_search": "{brand}的搜索热度持续攀升，消费者主动搜索意愿增强，品牌心智占有率提升明显。",
    "high_sales": "{brand}销售增长强劲，市场份额持续扩大，产品力得到消费者验证。",
    "balanced": "{brand}在多个维度均表现出色，社交声量、产品力和市场表现协同增长，综合竞争力突出。",
}


class BrandScoringEngine:
    """
    Engine for calculating brand growth potential scores.
    Uses a weighted multi-factor model combining social, sales,
    search, funding, and product signals.
    """

    def __init__(self, session: AsyncSession):
        self.session = session

    async def calculate_score(self, brand: Brand, target_date: date = None) -> BrandScore:
        """
        Calculate comprehensive growth score for a brand on a given date.

        Args:
            brand: Brand model instance
            target_date: Date to calculate score for (defaults to today)

        Returns:
            BrandScore instance with all components calculated
        """
        if target_date is None:
            target_date = date.today()

        # Calculate individual score components
        social_score = await self._calculate_social_growth(brand, target_date)
        sales_score = await self._calculate_sales_growth(brand, target_date)
        search_score = await self._calculate_search_trend(brand, target_date)
        funding_score = await self._calculate_funding_signal(brand, target_date)
        product_score = await self._calculate_product_activity(brand, target_date)

        # Weighted total score
        total_score = (
            social_score * SCORE_WEIGHTS["social_growth_rate"]
            + sales_score * SCORE_WEIGHTS["sales_growth_rate"]
            + search_score * SCORE_WEIGHTS["search_trend_score"]
            + funding_score * SCORE_WEIGHTS["funding_signal"]
            + product_score * SCORE_WEIGHTS["new_product_activity"]
        )

        # Generate analysis text
        analysis = self._generate_analysis(
            brand, social_score, sales_score, search_score, funding_score, product_score
        )

        # Create score record
        brand_score = BrandScore(
            brand_id=brand.id,
            date=target_date,
            social_growth_rate=social_score,
            sales_growth_rate=sales_score,
            search_trend_score=search_score,
            funding_signal=funding_score,
            new_product_activity=product_score,
            total_score=round(total_score, 2),
            analysis_text=analysis,
            supporting_data={
                "weights": SCORE_WEIGHTS,
                "calculated_at": datetime.utcnow().isoformat(),
                "components": {
                    "social": social_score,
                    "sales": sales_score,
                    "search": search_score,
                    "funding": funding_score,
                    "product": product_score,
                }
            },
        )

        return brand_score

    async def _calculate_social_growth(self, brand: Brand, target_date: date) -> float:
        """
        Calculate social media growth score based on trend mentions.
        Compares current period vs previous period.
        """
        # Look at trends mentioning this brand in the last 7 days vs previous 7 days
        current_start = target_date - timedelta(days=7)
        prev_start = target_date - timedelta(days=14)

        brand_name = brand.name
        brand_name_en = brand.name_en or ""

        # Query current period trends
        current_query = select(func.sum(SocialTrend.heat_value)).where(
            and_(
                SocialTrend.date >= current_start,
                SocialTrend.date <= target_date,
                SocialTrend.topic.contains(brand_name)
            )
        )
        result = await self.session.execute(current_query)
        current_heat = result.scalar() or 0

        # Query previous period
        prev_query = select(func.sum(SocialTrend.heat_value)).where(
            and_(
                SocialTrend.date >= prev_start,
                SocialTrend.date < current_start,
                SocialTrend.topic.contains(brand_name)
            )
        )
        result = await self.session.execute(prev_query)
        prev_heat = result.scalar() or 0

        # Calculate growth rate and normalize to 0-100
        if prev_heat > 0:
            growth_rate = (current_heat - prev_heat) / prev_heat
            score = min(max((growth_rate + 0.5) * 50, 0), 100)  # Normalize
        elif current_heat > 0:
            score = 75.0  # New activity is positive
        else:
            score = 30.0  # Baseline for no data

        return round(score, 2)

    async def _calculate_sales_growth(self, brand: Brand, target_date: date) -> float:
        """
        Calculate sales growth score.
        Uses news mentions about sales/revenue as proxy.
        """
        # Look for sales-related news mentions
        sales_keywords = ["销售", "营收", "增长", "sales", "revenue", "growth"]
        week_ago = target_date - timedelta(days=7)

        count = 0
        for keyword in sales_keywords:
            query = select(func.count(NewsArticle.id)).where(
                and_(
                    NewsArticle.collected_at >= datetime.combine(week_ago, datetime.min.time()),
                    NewsArticle.title.contains(brand.name),
                    NewsArticle.title.contains(keyword)
                )
            )
            result = await self.session.execute(query)
            count += result.scalar() or 0

        # Normalize: each mention adds points, cap at 100
        score = min(count * 20, 100)

        # Add baseline score if brand exists
        return max(round(float(score), 2), 25.0)

    async def _calculate_search_trend(self, brand: Brand, target_date: date) -> float:
        """
        Calculate search interest score based on collected search trend data.
        """
        week_ago = target_date - timedelta(days=7)

        # Check if brand appears in search trends
        query = select(func.count(SocialTrend.id)).where(
            and_(
                SocialTrend.date >= week_ago,
                SocialTrend.date <= target_date,
                SocialTrend.topic.contains(brand.name)
            )
        )
        result = await self.session.execute(query)
        mention_count = result.scalar() or 0

        # Normalize
        score = min(mention_count * 15, 100)
        return max(round(float(score), 2), 20.0)

    async def _calculate_funding_signal(self, brand: Brand, target_date: date) -> float:
        """
        Calculate funding signal based on funding-related news.
        """
        month_ago = target_date - timedelta(days=30)

        query = select(func.count(NewsArticle.id)).where(
            and_(
                NewsArticle.collected_at >= datetime.combine(month_ago, datetime.min.time()),
                NewsArticle.category == NewsCategory.FUNDING,
                NewsArticle.title.contains(brand.name)
            )
        )
        result = await self.session.execute(query)
        funding_mentions = result.scalar() or 0

        # Funding mentions are strong signals
        if funding_mentions >= 3:
            return 95.0
        elif funding_mentions >= 2:
            return 80.0
        elif funding_mentions >= 1:
            return 60.0
        else:
            return 15.0

    async def _calculate_product_activity(self, brand: Brand, target_date: date) -> float:
        """
        Calculate new product activity score.
        """
        two_weeks_ago = target_date - timedelta(days=14)

        query = select(func.count(NewsArticle.id)).where(
            and_(
                NewsArticle.collected_at >= datetime.combine(two_weeks_ago, datetime.min.time()),
                NewsArticle.category == NewsCategory.NEW_PRODUCT,
                NewsArticle.title.contains(brand.name)
            )
        )
        result = await self.session.execute(query)
        product_mentions = result.scalar() or 0

        # Product launches are moderate signals
        score = min(product_mentions * 25, 100)
        return max(round(float(score), 2), 10.0)

    def _generate_analysis(
        self,
        brand: Brand,
        social: float,
        sales: float,
        search: float,
        funding: float,
        product: float,
    ) -> str:
        """Generate human-readable analysis text explaining the brand's score."""
        analyses = []
        brand_name = brand.name

        # Find the top performing dimension
        dimensions = {
            "social": social,
            "sales": sales,
            "search": search,
            "funding": funding,
            "product": product,
        }

        max_dim = max(dimensions, key=dimensions.get)
        max_score = dimensions[max_dim]

        if max_score >= 70:
            if max_dim == "social":
                analyses.append(
                    ANALYSIS_TEMPLATES["high_social"].format(
                        brand=brand_name, platform="微博/小红书"
                    )
                )
            elif max_dim == "funding":
                analyses.append(
                    ANALYSIS_TEMPLATES["high_funding"].format(brand=brand_name)
                )
            elif max_dim == "product":
                analyses.append(
                    ANALYSIS_TEMPLATES["high_product"].format(brand=brand_name)
                )
            elif max_dim == "search":
                analyses.append(
                    ANALYSIS_TEMPLATES["high_search"].format(brand=brand_name)
                )
            elif max_dim == "sales":
                analyses.append(
                    ANALYSIS_TEMPLATES["high_sales"].format(brand=brand_name)
                )

        # Check if multiple dimensions are strong
        strong_dims = [k for k, v in dimensions.items() if v >= 60]
        if len(strong_dims) >= 3:
            analyses.append(
                ANALYSIS_TEMPLATES["balanced"].format(brand=brand_name)
            )

        if not analyses:
            analyses.append(f"{brand_name}当前各维度表现平稳，建议持续关注后续发展动态。")

        return " ".join(analyses)

    async def get_top_brands(self, n: int = 3, target_date: date = None) -> List[Dict[str, Any]]:
        """
        Get top N brands by total score for a given date.

        Returns list of dicts with brand info and scores.
        """
        if target_date is None:
            target_date = date.today()

        query = (
            select(BrandScore, Brand)
            .join(Brand, BrandScore.brand_id == Brand.id)
            .where(BrandScore.date == target_date)
            .order_by(BrandScore.total_score.desc())
            .limit(n)
        )

        result = await self.session.execute(query)
        rows = result.all()

        top_brands = []
        for score, brand in rows:
            top_brands.append({
                "brand": brand.to_dict(),
                "score": score.to_dict(),
            })

        return top_brands

    async def score_all_brands(self, target_date: date = None) -> List[BrandScore]:
        """Calculate scores for all tracked brands."""
        if target_date is None:
            target_date = date.today()

        # Get all brands
        query = select(Brand)
        result = await self.session.execute(query)
        brands = result.scalars().all()

        scores = []
        for brand in brands:
            try:
                score = await self.calculate_score(brand, target_date)
                self.session.add(score)
                scores.append(score)
                logger.info(
                    f"[Scoring] {brand.name}: total={score.total_score}"
                )
            except Exception as e:
                logger.error(f"[Scoring] Error scoring {brand.name}: {e}")

        await self.session.commit()
        return scores

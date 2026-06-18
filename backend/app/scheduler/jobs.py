import logging
from datetime import date, datetime

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

from app.config import settings
from app.database import async_session_factory
from app.collectors.rss_collector import RSSCollector
from app.collectors.chinese_news import ChineseNewsCollector
from app.collectors.weibo_trends import WeiboTrendCollector
from app.collectors.search_trends import SearchTrendCollector
from app.processors.dedup import Deduplicator
from app.processors.classifier import NewsClassifier
from app.scoring.engine import BrandScoringEngine
from app.reports.generator import DailyReportGenerator
from app.reports.email_renderer import EmailRenderer
from app.services.email_service import EmailService
from app.models.news import NewsArticle
from app.models.trend import SocialTrend

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler = AsyncIOScheduler()


async def daily_collection_job():
    """
    Daily data collection pipeline.
    Runs at 7:30 AM (configurable):
      1. Collect data from all sources (RSS, Chinese news, Weibo, search trends)
      2. Deduplicate collected articles
      3. Classify articles by category
      4. Mark featured articles
      5. Score all tracked brands
      6. Store everything to database
    """
    logger.info("=" * 60)
    logger.info("[SCHEDULER] Starting daily collection pipeline...")
    logger.info("=" * 60)

    today = date.today()

    try:
        # --- Phase 1: Data Collection ---
        logger.info("[SCHEDULER] Phase 1: Collecting data from sources...")

        # Run all collectors
        rss_collector = RSSCollector()
        chinese_collector = ChineseNewsCollector()
        weibo_collector = WeiboTrendCollector()
        search_collector = SearchTrendCollector()

        # Collect from all sources
        rss_articles = await rss_collector.run()
        chinese_articles = await chinese_collector.run()
        weibo_trends = await weibo_collector.run()
        search_trends = await search_collector.run()

        logger.info(
            f"[SCHEDULER] Collection results: "
            f"RSS={len(rss_articles)}, Chinese={len(chinese_articles)}, "
            f"Weibo={len(weibo_trends)}, Search={len(search_trends)}"
        )

        # Combine all news articles
        all_articles = rss_articles + chinese_articles

        # --- Phase 2: Processing ---
        logger.info("[SCHEDULER] Phase 2: Processing collected data...")

        # Deduplicate
        deduplicator = Deduplicator(similarity_threshold=0.75)
        unique_articles = deduplicator.full_dedup(all_articles)
        logger.info(f"[SCHEDULER] After dedup: {len(unique_articles)} unique articles")

        # Classify
        classifier = NewsClassifier()
        classified_articles = classifier.classify_batch(unique_articles)

        # Mark featured
        classifier.get_featured_articles(classified_articles, max_featured=5)

        # --- Phase 3: Store to Database ---
        logger.info("[SCHEDULER] Phase 3: Storing data to database...")

        async with async_session_factory() as session:
            # Store news articles
            stored_news = 0
            for article_data in classified_articles:
                try:
                    article = NewsArticle(
                        title=article_data["title"],
                        summary=article_data.get("summary"),
                        source=article_data["source"],
                        url=article_data["url"],
                        image_url=article_data.get("image_url"),
                        category=article_data.get("category"),
                        published_at=article_data.get("published_at"),
                        collected_at=article_data.get("collected_at", datetime.utcnow()),
                        is_featured=article_data.get("is_featured", False),
                    )
                    session.add(article)
                    stored_news += 1
                except Exception as e:
                    logger.warning(f"[SCHEDULER] Failed to store article: {e}")

            # Store social trends
            stored_trends = 0
            for trend_data in weibo_trends:
                try:
                    trend = SocialTrend(
                        platform=trend_data["platform"],
                        topic=trend_data["topic"],
                        heat_value=trend_data.get("heat_value", 0),
                        category=trend_data.get("category"),
                        date=trend_data.get("date", today),
                        rank=trend_data.get("rank"),
                    )
                    session.add(trend)
                    stored_trends += 1
                except Exception as e:
                    logger.warning(f"[SCHEDULER] Failed to store trend: {e}")

            await session.commit()
            logger.info(
                f"[SCHEDULER] Stored {stored_news} articles, {stored_trends} trends"
            )

            # --- Phase 4: Brand Scoring ---
            logger.info("[SCHEDULER] Phase 4: Scoring brands...")

            scoring_engine = BrandScoringEngine(session)
            scores = await scoring_engine.score_all_brands(today)
            logger.info(f"[SCHEDULER] Scored {len(scores)} brands")

        logger.info("=" * 60)
        logger.info("[SCHEDULER] Daily collection pipeline COMPLETE")
        logger.info("=" * 60)

    except Exception as e:
        logger.error(f"[SCHEDULER] Collection pipeline FAILED: {e}", exc_info=True)


async def daily_email_job():
    """
    Daily email report job.
    Runs at 8:30 AM (configurable):
      1. Generate the daily report
      2. Render as HTML email
      3. Send to configured recipients
    """
    logger.info("=" * 60)
    logger.info("[SCHEDULER] Starting daily email job...")
    logger.info("=" * 60)

    today = date.today()

    try:
        # Generate report
        async with async_session_factory() as session:
            generator = DailyReportGenerator(session)
            report_data = await generator.compile_report(today)

        # Render email
        renderer = EmailRenderer()
        html_content = renderer.render_daily_email(report_data)

        # Send email
        email_service = EmailService()
        success = email_service.send_daily_report(
            html_content=html_content,
            report_date=today,
        )

        if success:
            logger.info("[SCHEDULER] Daily email sent successfully!")
        else:
            logger.error("[SCHEDULER] Failed to send daily email")

    except Exception as e:
        logger.error(f"[SCHEDULER] Email job FAILED: {e}", exc_info=True)


def setup_scheduler():
    """Configure and start the APScheduler with daily jobs."""

    # Daily collection job - runs at configured time (default 7:30 AM)
    scheduler.add_job(
        daily_collection_job,
        trigger=CronTrigger(
            hour=settings.COLLECTION_HOUR,
            minute=settings.COLLECTION_MINUTE,
            timezone="Asia/Shanghai",
        ),
        id="daily_collection",
        name="Daily Data Collection",
        replace_existing=True,
        misfire_grace_time=3600,  # Allow 1 hour grace for misfired jobs
    )

    # Daily email job - runs at configured time (default 8:30 AM)
    scheduler.add_job(
        daily_email_job,
        trigger=CronTrigger(
            hour=settings.EMAIL_HOUR,
            minute=settings.EMAIL_MINUTE,
            timezone="Asia/Shanghai",
        ),
        id="daily_email",
        name="Daily Email Report",
        replace_existing=True,
        misfire_grace_time=3600,
    )

    scheduler.start()
    logger.info(
        f"[SCHEDULER] Started. Collection at {settings.COLLECTION_HOUR:02d}:{settings.COLLECTION_MINUTE:02d}, "
        f"Email at {settings.EMAIL_HOUR:02d}:{settings.EMAIL_MINUTE:02d} (Asia/Shanghai)"
    )


def shutdown_scheduler():
    """Gracefully shutdown the scheduler."""
    if scheduler.running:
        scheduler.shutdown(wait=False)
        logger.info("[SCHEDULER] Shutdown complete")

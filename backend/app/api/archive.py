import logging
from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models.news import NewsArticle
from app.reports.generator import DailyReportGenerator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/archive", tags=["archive"])


@router.get("")
async def get_archive(
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(10, ge=1, le=50, description="Items per page"),
    session: AsyncSession = Depends(get_session),
):
    """
    Get paginated archive of daily reports.

    Returns list of dates that have collected data, with summary stats.
    """
    try:
        # Get distinct dates with news data
        offset = (page - 1) * limit

        # Count total dates with data
        count_query = select(
            func.count(func.distinct(func.date(NewsArticle.collected_at)))
        )
        result = await session.execute(count_query)
        total_dates = result.scalar() or 0

        # Get date list with counts
        dates_query = (
            select(
                func.date(NewsArticle.collected_at).label("report_date"),
                func.count(NewsArticle.id).label("article_count"),
                func.count(func.distinct(NewsArticle.source)).label("source_count"),
            )
            .group_by(func.date(NewsArticle.collected_at))
            .order_by(func.date(NewsArticle.collected_at).desc())
            .offset(offset)
            .limit(limit)
        )

        result = await session.execute(dates_query)
        rows = result.all()

        archive_entries = []
        for row in rows:
            archive_entries.append({
                "date": row.report_date.isoformat() if row.report_date else None,
                "article_count": row.article_count,
                "source_count": row.source_count,
            })

        return {
            "page": page,
            "limit": limit,
            "total": total_dates,
            "total_pages": (total_dates + limit - 1) // limit,
            "entries": archive_entries,
        }

    except Exception as e:
        logger.error(f"Error fetching archive: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch archive")


@router.get("/{report_date}")
async def get_archive_report(
    report_date: str,
    session: AsyncSession = Depends(get_session),
):
    """
    Get a specific archived daily report.

    Args:
        report_date: Date in YYYY-MM-DD format.
    """
    try:
        target_date = date.fromisoformat(report_date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")

    try:
        generator = DailyReportGenerator(session)
        report = await generator.compile_report(target_date)

        if report.get("stats", {}).get("total_news", 0) == 0:
            raise HTTPException(
                status_code=404,
                detail=f"No report data found for {report_date}"
            )

        return report

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching archive for {report_date}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch archived report")

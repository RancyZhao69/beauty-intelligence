import logging
from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.reports.generator import DailyReportGenerator

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/daily", tags=["daily"])


@router.get("/latest")
async def get_latest_report(session: AsyncSession = Depends(get_session)):
    """Get the most recent daily report."""
    try:
        generator = DailyReportGenerator(session)
        # Try today first, then yesterday
        report = await generator.compile_report(date.today())
        if report.get("stats", {}).get("total_news", 0) == 0:
            # Try yesterday if today has no data
            from datetime import timedelta
            yesterday = date.today() - timedelta(days=1)
            report = await generator.compile_report(yesterday)
        return report
    except Exception as e:
        logger.error(f"Error generating latest report: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate report")


@router.get("/{report_date}")
async def get_report_by_date(
    report_date: str,
    session: AsyncSession = Depends(get_session),
):
    """
    Get the daily report for a specific date.

    Args:
        report_date: Date string in YYYY-MM-DD format.
    """
    try:
        target_date = date.fromisoformat(report_date)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.")

    try:
        generator = DailyReportGenerator(session)
        report = await generator.compile_report(target_date)
        return report
    except Exception as e:
        logger.error(f"Error generating report for {report_date}: {e}")
        raise HTTPException(status_code=500, detail="Failed to generate report")

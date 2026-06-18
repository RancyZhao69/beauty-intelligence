import logging
from datetime import date, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_session
from app.models.brand import Brand, BrandScore

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/brands", tags=["brands"])


@router.get("/trending")
async def get_trending_brands(
    n: int = Query(3, ge=1, le=20, description="Number of top brands to return"),
    target_date: Optional[str] = Query(None, description="Date in YYYY-MM-DD format"),
    session: AsyncSession = Depends(get_session),
):
    """
    Get top growing/trending brands by their composite score.
    """
    try:
        if target_date:
            try:
                score_date = date.fromisoformat(target_date)
            except ValueError:
                raise HTTPException(status_code=400, detail="Invalid date format.")
        else:
            score_date = date.today()

        # Query top brands by score
        query = (
            select(BrandScore, Brand)
            .join(Brand, BrandScore.brand_id == Brand.id)
            .where(BrandScore.date == score_date)
            .order_by(BrandScore.total_score.desc())
            .limit(n)
        )

        result = await session.execute(query)
        rows = result.all()

        # If no data for today, try yesterday
        if not rows:
            score_date = score_date - timedelta(days=1)
            query = (
                select(BrandScore, Brand)
                .join(Brand, BrandScore.brand_id == Brand.id)
                .where(BrandScore.date == score_date)
                .order_by(BrandScore.total_score.desc())
                .limit(n)
            )
            result = await session.execute(query)
            rows = result.all()

        brands = []
        for rank, (score, brand) in enumerate(rows, 1):
            brands.append({
                "rank": rank,
                "brand": brand.to_dict(),
                "score": score.to_dict(),
                "score_date": score_date.isoformat(),
            })

        return {
            "date": score_date.isoformat(),
            "brands": brands,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching trending brands: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch trending brands")


@router.get("/{brand_id}")
async def get_brand_detail(
    brand_id: int,
    days: int = Query(30, ge=1, le=365, description="Number of days of history"),
    session: AsyncSession = Depends(get_session),
):
    """
    Get brand detail with score history.

    Args:
        brand_id: The brand's database ID.
        days: Number of days of score history to return.
    """
    try:
        # Get brand info
        query = select(Brand).where(Brand.id == brand_id)
        result = await session.execute(query)
        brand = result.scalar_one_or_none()

        if not brand:
            raise HTTPException(status_code=404, detail="Brand not found")

        # Get score history
        since_date = date.today() - timedelta(days=days)
        scores_query = (
            select(BrandScore)
            .where(
                and_(
                    BrandScore.brand_id == brand_id,
                    BrandScore.date >= since_date,
                )
            )
            .order_by(BrandScore.date.desc())
        )

        result = await session.execute(scores_query)
        scores = result.scalars().all()

        # Calculate trend (comparing latest vs earliest in period)
        trend = None
        if len(scores) >= 2:
            latest_score = scores[0].total_score
            earliest_score = scores[-1].total_score
            if earliest_score > 0:
                trend = round((latest_score - earliest_score) / earliest_score * 100, 2)

        return {
            "brand": brand.to_dict(),
            "score_history": [s.to_dict() for s in scores],
            "trend_pct": trend,
            "history_days": days,
            "latest_score": scores[0].to_dict() if scores else None,
        }

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error fetching brand {brand_id}: {e}")
        raise HTTPException(status_code=500, detail="Failed to fetch brand detail")

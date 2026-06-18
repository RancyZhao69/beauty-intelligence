import enum
from datetime import date, datetime
from sqlalchemy import (
    Column, Integer, String, Float, Date, DateTime, Enum as SAEnum
)
from app.database import Base


class Platform(str, enum.Enum):
    """Social media platforms for trend tracking."""
    WEIBO = "WEIBO"
    XIAOHONGSHU = "XIAOHONGSHU"
    DOUYIN = "DOUYIN"


class SocialTrend(Base):
    """Social media trend tracking model."""

    __tablename__ = "social_trends"

    id = Column(Integer, primary_key=True, autoincrement=True)
    platform = Column(
        SAEnum(Platform, name="platform_type"),
        nullable=False,
        index=True
    )
    topic = Column(String(500), nullable=False)
    heat_value = Column(Float, default=0.0)
    category = Column(String(100), nullable=True)  # skincare, makeup, etc.
    date = Column(Date, nullable=False, index=True)
    rank = Column(Integer, nullable=True)
    collected_at = Column(DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f"<SocialTrend(platform={self.platform}, topic='{self.topic[:30]}', heat={self.heat_value})>"

    def to_dict(self):
        return {
            "id": self.id,
            "platform": self.platform.value if self.platform else None,
            "topic": self.topic,
            "heat_value": self.heat_value,
            "category": self.category,
            "date": self.date.isoformat() if self.date else None,
            "rank": self.rank,
        }

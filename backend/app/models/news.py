import enum
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, Enum as SAEnum
)
from app.database import Base


class NewsCategory(str, enum.Enum):
    """Categories for news classification."""
    FUNDING = "FUNDING"
    POLICY = "POLICY"
    NEW_PRODUCT = "NEW_PRODUCT"
    PERSONNEL = "PERSONNEL"
    M_AND_A = "M_AND_A"
    OTHER = "OTHER"


class NewsArticle(Base):
    """News article model for beauty industry news."""

    __tablename__ = "news_articles"

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(500), nullable=False, index=True)
    summary = Column(Text, nullable=True)
    source = Column(String(200), nullable=False)
    url = Column(String(1000), nullable=False, unique=True)
    image_url = Column(String(1000), nullable=True)
    category = Column(
        SAEnum(NewsCategory, name="news_category"),
        default=NewsCategory.OTHER,
        nullable=False
    )
    published_at = Column(DateTime, nullable=True)
    collected_at = Column(DateTime, default=datetime.utcnow, nullable=False)
    is_featured = Column(Boolean, default=False, nullable=False)

    def __repr__(self):
        return f"<NewsArticle(id={self.id}, title='{self.title[:30]}...', source='{self.source}')>"

    def to_dict(self):
        return {
            "id": self.id,
            "title": self.title,
            "summary": self.summary,
            "source": self.source,
            "url": self.url,
            "image_url": self.image_url,
            "category": self.category.value if self.category else None,
            "published_at": self.published_at.isoformat() if self.published_at else None,
            "collected_at": self.collected_at.isoformat() if self.collected_at else None,
            "is_featured": self.is_featured,
        }

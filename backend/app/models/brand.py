from datetime import date, datetime
from sqlalchemy import (
    Column, Integer, String, Text, Float, Date, DateTime, ForeignKey, JSON
)
from sqlalchemy.orm import relationship
from app.database import Base


class Brand(Base):
    """Brand model for tracking beauty brands."""

    __tablename__ = "brands"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, unique=True, index=True)
    name_en = Column(String(200), nullable=True)
    logo_url = Column(String(1000), nullable=True)
    category = Column(String(100), nullable=True)  # skincare, makeup, haircare, etc.
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    scores = relationship("BrandScore", back_populates="brand", lazy="selectin")

    def __repr__(self):
        return f"<Brand(id={self.id}, name='{self.name}')>"

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "name_en": self.name_en,
            "logo_url": self.logo_url,
            "category": self.category,
            "description": self.description,
        }


class BrandScore(Base):
    """Daily scoring for brand growth potential."""

    __tablename__ = "brand_scores"

    id = Column(Integer, primary_key=True, autoincrement=True)
    brand_id = Column(Integer, ForeignKey("brands.id"), nullable=False, index=True)
    date = Column(Date, nullable=False, index=True)

    # Individual score components (0-100 scale)
    social_growth_rate = Column(Float, default=0.0)
    sales_growth_rate = Column(Float, default=0.0)
    search_trend_score = Column(Float, default=0.0)
    funding_signal = Column(Float, default=0.0)
    new_product_activity = Column(Float, default=0.0)

    # Composite score
    total_score = Column(Float, default=0.0)

    # Analysis
    analysis_text = Column(Text, nullable=True)
    supporting_data = Column(JSON, nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    brand = relationship("Brand", back_populates="scores")

    def __repr__(self):
        return f"<BrandScore(brand_id={self.brand_id}, date={self.date}, score={self.total_score})>"

    def to_dict(self):
        return {
            "id": self.id,
            "brand_id": self.brand_id,
            "date": self.date.isoformat() if self.date else None,
            "social_growth_rate": self.social_growth_rate,
            "sales_growth_rate": self.sales_growth_rate,
            "search_trend_score": self.search_trend_score,
            "funding_signal": self.funding_signal,
            "new_product_activity": self.new_product_activity,
            "total_score": self.total_score,
            "analysis_text": self.analysis_text,
            "supporting_data": self.supporting_data,
        }

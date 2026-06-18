"""
Database initialization script.
Creates all tables and optionally seeds with initial brand data.

Usage:
    python scripts/init_db.py [--seed]
"""

import asyncio
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from dotenv import load_dotenv
load_dotenv()


async def init_database(seed: bool = False):
    """Initialize database tables and optionally seed with data."""
    from app.database import engine, Base, async_session_factory
    from app.models.news import NewsArticle
    from app.models.brand import Brand, BrandScore
    from app.models.trend import SocialTrend

    print("=" * 50)
    print("Beauty Intelligence Platform - Database Init")
    print("=" * 50)

    # Create all tables
    print("\n[1/3] Creating database tables...")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("      Tables created successfully!")

    # List tables
    print("\n      Tables:")
    for table_name in Base.metadata.tables.keys():
        print(f"        - {table_name}")

    if seed:
        print("\n[2/3] Seeding initial brand data...")
        await seed_brands()
    else:
        print("\n[2/3] Skipping seed (use --seed flag to seed data)")

    print("\n[3/3] Verifying connection...")
    async with async_session_factory() as session:
        from sqlalchemy import text
        result = await session.execute(text("SELECT 1"))
        assert result.scalar() == 1
        print("      Database connection verified!")

    await engine.dispose()

    print("\n" + "=" * 50)
    print("Database initialization COMPLETE!")
    print("=" * 50)


async def seed_brands():
    """Seed the database with initial beauty brand data."""
    from app.database import async_session_factory
    from app.models.brand import Brand
    from sqlalchemy import select

    # Initial brands to track
    brands_data = [
        # International brands
        {"name": "欧莱雅", "name_en": "L'Oreal", "category": "综合", "description": "全球最大美妆集团，旗下拥有兰蔻、YSL等多个品牌"},
        {"name": "雅诗兰黛", "name_en": "Estee Lauder", "category": "高端护肤", "description": "全球高端美妆集团，旗下品牌包括海蓝之谜、MAC等"},
        {"name": "资生堂", "name_en": "Shiseido", "category": "高端护肤", "description": "日本顶级美妆集团，拥有NARS、CPB等品牌"},
        {"name": "兰蔻", "name_en": "Lancome", "category": "高端护肤", "description": "欧莱雅集团旗下高端护肤品牌"},
        {"name": "SK-II", "name_en": "SK-II", "category": "高端护肤", "description": "宝洁旗下高端护肤品牌，以PITERA精华著称"},
        # Chinese brands
        {"name": "珀莱雅", "name_en": "Proya", "category": "护肤", "description": "中国头部护肤品牌，主打科技护肤"},
        {"name": "花西子", "name_en": "Florasis", "category": "彩妆", "description": "东方彩妆品牌，融合中国传统美学"},
        {"name": "完美日记", "name_en": "Perfect Diary", "category": "彩妆", "description": "逸仙电商旗下国货彩妆品牌"},
        {"name": "薇诺娜", "name_en": "Winona", "category": "敏感肌护肤", "description": "贝泰妮旗下敏感肌护肤品牌"},
        {"name": "华熙生物", "name_en": "Bloomage Bio", "category": "功效护肤", "description": "玻尿酸龙头企业，旗下拥有润百颜、夸迪等品牌"},
        {"name": "毛戈平", "name_en": "MAOGEPING", "category": "彩妆", "description": "国货高端彩妆品牌，以底妆产品著称"},
        {"name": "逐本", "name_en": "ZHUBEN", "category": "清洁护肤", "description": "新锐护肤品牌，主打芳疗卸妆"},
        {"name": "可复美", "name_en": "COMFY", "category": "功效护肤", "description": "巨子生物旗下重组胶原蛋白护肤品牌"},
        # Emerging brands
        {"name": "观夏", "name_en": "To Summer", "category": "香氛", "description": "东方香氛生活品牌"},
        {"name": "闻献", "name_en": "DOCUMENTS", "category": "香氛", "description": "中国高端香水品牌"},
    ]

    async with async_session_factory() as session:
        inserted = 0
        for brand_data in brands_data:
            # Check if brand already exists
            query = select(Brand).where(Brand.name == brand_data["name"])
            result = await session.execute(query)
            existing = result.scalar_one_or_none()

            if not existing:
                brand = Brand(**brand_data)
                session.add(brand)
                inserted += 1

        await session.commit()
        print(f"      Seeded {inserted} brands (skipped {len(brands_data) - inserted} existing)")


if __name__ == "__main__":
    seed = "--seed" in sys.argv
    asyncio.run(init_database(seed=seed))

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db, close_db
from app.api.daily import router as daily_router
from app.api.archive import router as archive_router
from app.api.brands import router as brands_router
from app.scheduler.jobs import setup_scheduler, shutdown_scheduler

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if settings.DEBUG else logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager for startup and shutdown events."""
    # Startup
    logger.info("=" * 60)
    logger.info(f"Starting {settings.APP_NAME}...")
    logger.info("=" * 60)

    # Initialize database
    logger.info("Initializing database...")
    await init_db()
    logger.info("Database initialized.")

    # Start scheduler
    logger.info("Starting scheduler...")
    setup_scheduler()
    logger.info("Scheduler started.")

    logger.info(f"{settings.APP_NAME} is ready!")
    logger.info("=" * 60)

    yield

    # Shutdown
    logger.info("Shutting down...")
    shutdown_scheduler()
    await close_db()
    logger.info("Shutdown complete.")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title=settings.APP_NAME,
        description="美妆行业智能情报平台 - 每日自动采集、分析、推送行业动态",
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            settings.FRONTEND_URL,
            "http://localhost:3000",
            "http://localhost:5173",
            "http://127.0.0.1:3000",
        ],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Include routers
    app.include_router(daily_router)
    app.include_router(archive_router)
    app.include_router(brands_router)

    # Health check
    @app.get("/health")
    async def health_check():
        return {
            "status": "healthy",
            "service": settings.APP_NAME,
            "version": "1.0.0",
        }

    # Root endpoint
    @app.get("/")
    async def root():
        return {
            "name": settings.APP_NAME,
            "description": "美妆行业智能情报平台",
            "docs": "/docs",
            "endpoints": {
                "daily_latest": "/api/daily/latest",
                "daily_by_date": "/api/daily/{date}",
                "archive": "/api/archive",
                "trending_brands": "/api/brands/trending",
                "brand_detail": "/api/brands/{id}",
            },
        }

    return app


# Create app instance
app = create_app()

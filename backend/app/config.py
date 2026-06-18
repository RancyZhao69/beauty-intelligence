from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/beauty_intelligence"
    REDIS_URL: str = "redis://localhost:6379/0"

    # SMTP Email
    SMTP_HOST: str = "smtp.jd.com"
    SMTP_PORT: int = 465
    SMTP_USER: str = ""
    SMTP_PASS: str = ""

    # Recipients (comma-separated string in .env)
    RECIPIENTS: str = "zhaorunxi.rancy@jd.com"

    # Scheduler
    COLLECTION_HOUR: int = 7
    COLLECTION_MINUTE: int = 30
    EMAIL_HOUR: int = 8
    EMAIL_MINUTE: int = 30

    # App
    APP_NAME: str = "Beauty Intelligence Platform"
    DEBUG: bool = False
    FRONTEND_URL: str = "http://localhost:3000"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"

    @property
    def recipients_list(self) -> List[str]:
        """Return recipients as list, handling comma-separated string from env."""
        if isinstance(self.RECIPIENTS, str):
            return [r.strip() for r in self.RECIPIENTS.split(",") if r.strip()]
        return self.RECIPIENTS


settings = Settings()

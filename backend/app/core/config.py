from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    # Application
    APP_NAME: str = "hermes-social-manager"
    APP_ENV: str = "development"
    APP_DEBUG: bool = True
    APP_SECRET: str = "change-this-in-production"

    # Server
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8100

    # Database
    DATABASE_URL: str = "postgresql+psycopg2://social_manager:social_manager_dev@127.0.0.1:5432/social_manager"

    # Redis / Celery
    REDIS_URL: str = "redis://127.0.0.1:6379/5"
    CELERY_BROKER_URL: str = "redis://127.0.0.1:6379/5"
    CELERY_RESULT_BACKEND: str = "redis://127.0.0.1:6379/5"

    # Security
    SECRET_KEY: str = "change-this-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ENCRYPTION_KEY: str = "change-this-32-char-key-1234567890"

    # CORS
    CORS_ORIGINS: List[str] = ["https://social.nurseicon.com.np", "http://localhost:8101"]

    # Timezone
    TZ: str = "Asia/Kathmandu"

    # Hermes / OmniRoute AI
    HERMES_API_BASE: str = "http://127.0.0.1:20128/v1"
    HERMES_API_KEY: Optional[str] = None
    OMNIROUTE_MODEL: str = "auto/best-coding"

    # Telegram
    TELEGRAM_BOT_TOKEN: Optional[str] = None
    TELEGRAM_ALLOWED_USERS: List[int] = [6858201167]
    TELEGRAM_HOME_CHANNEL: int = 6858201167

    # Social Media OAuth
    FACEBOOK_APP_ID: Optional[str] = None
    FACEBOOK_APP_SECRET: Optional[str] = None
    LINKEDIN_CLIENT_ID: Optional[str] = None
    LINKEDIN_CLIENT_SECRET: Optional[str] = None
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None

    # Media
    MEDIA_STORAGE_PATH: str = "/opt/hermes-social-manager/data/media"
    MEDIA_MAX_UPLOAD_SIZE_MB: int = 50
    MEDIA_QUOTA_PER_PROJECT_GB: int = 5

    # Domain
    SOCIAL_DOMAIN: str = "social.nurseicon.com.np"

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8", "extra": "ignore"}


settings = Settings()

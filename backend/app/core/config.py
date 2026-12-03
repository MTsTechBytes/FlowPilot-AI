"""Application configuration using python-dotenv (Pydantic Settings v2)."""

from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


# Determine the backend directory (parent of app/)
BACKEND_DIR = Path(__file__).resolve().parent.parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Database
    DATABASE_URL: str

    # Application
    APP_NAME: str = "FlowPilot AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    model_config = SettingsConfigDict(
        env_file=BACKEND_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


# Load settings from .env file
settings = Settings()
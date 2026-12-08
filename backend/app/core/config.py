"""App settings, read from environment variables (and backend/.env if it exists).

Every variable starts with HIRESENSE_, e.g. HIRESENSE_LOG_LEVEL=DEBUG.
See backend/.env.example. Never commit a real .env (it is gitignored).
"""

from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="HIRESENSE_", env_file=".env", extra="ignore")

    app_name: str = "HireSense AI"
    environment: Literal["development", "test", "production"] = "development"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"


@lru_cache  # build Settings once, then reuse the same object (like a module-level singleton)
def get_settings() -> Settings:
    return Settings()

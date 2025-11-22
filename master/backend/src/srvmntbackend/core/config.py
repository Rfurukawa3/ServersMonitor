"""Configuration module."""

import json
import os
from pathlib import Path

from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class WorkerConfig(BaseModel):
    """Worker configuration."""

    name: str
    url: str


class AppConfig(BaseModel):
    """Application configuration from config.json."""

    workers: list[WorkerConfig]
    interval: int
    save_num: int


class Settings(BaseSettings):
    """Application settings."""

    SRVMNT_BACKEND_PORT: int = 8025
    CONFIG_FILE: Path = Path(os.getenv("SRVMNT_CONFIG_FILE", "../../config.json"))

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    def load_config(self) -> AppConfig:
        """Load configuration from JSON file."""
        if not self.CONFIG_FILE.exists():
            # Fallback for development/testing if file not found relative to src
            # Try absolute path or different relative path if needed
            # For now, assume it exists or raise error
            msg = f"Config file not found: {self.CONFIG_FILE}"
            raise FileNotFoundError(msg)

        with self.CONFIG_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        return AppConfig(**data)


settings = Settings()

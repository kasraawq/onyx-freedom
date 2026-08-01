"""Central application configuration.

Loads all runtime configuration from environment variables (.env file).
"""
from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Strongly typed application settings, loaded from environment."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # --- Telegram ---
    bot_token: str = Field(alias="BOT_TOKEN")
    admin_ids: List[int] = Field(alias="ADMIN_IDS")
    required_channel: str = Field(alias="REQUIRED_CHANNEL")
    support_username: str = Field(alias="SUPPORT_USERNAME")
    channel_link: str = Field(alias="CHANNEL_LINK")
    bot_username: str = Field(alias="BOT_USERNAME")

    # --- Database ---
    postgres_user: str = Field(alias="POSTGRES_USER")
    postgres_password: str = Field(alias="POSTGRES_PASSWORD")
    postgres_db: str = Field(alias="POSTGRES_DB")
    postgres_host: str = Field(alias="POSTGRES_HOST", default="")
    postgres_port: int = Field(alias="POSTGRES_PORT", default=5432)
    # Set this when running on Cloud Run + Cloud SQL, e.g. "project:region:instance".
    # When set, the app connects over the Cloud SQL unix socket instead of TCP.
    cloud_sql_instance: str = Field(alias="CLOUD_SQL_INSTANCE_CONNECTION_NAME", default="")

    # --- Redis ---
    redis_host: str = Field(alias="REDIS_HOST", default="")
    redis_port: int = Field(alias="REDIS_PORT", default=6379)
    redis_db: int = Field(alias="REDIS_DB", default=0)
    # Optional: full redis:// or rediss:// URL (e.g. from Upstash). Overrides host/port if set.
    redis_url_override: str = Field(alias="REDIS_URL", default="")

    # --- Business rules ---
    claim_interval_days: int = Field(alias="CLAIM_INTERVAL_DAYS", default=7)
    referrals_for_bonus: int = Field(alias="REFERRALS_FOR_BONUS", default=5)

    # --- Run mode ---
    run_mode: str = Field(alias="RUN_MODE", default="polling")
    webhook_host: str = Field(alias="WEBHOOK_HOST", default="")
    webhook_path: str = Field(alias="WEBHOOK_PATH", default="/webhook")
    webhook_secret: str = Field(alias="WEBHOOK_SECRET", default="")
    webapp_host: str = Field(alias="WEBAPP_HOST", default="0.0.0.0")
    webapp_port: int = Field(alias="WEBAPP_PORT", default=8080)

    # --- Logging ---
    log_level: str = Field(alias="LOG_LEVEL", default="INFO")

    @field_validator("admin_ids", mode="before")
    @classmethod
    def _parse_admin_ids(cls, value: str | int | List[int | str]) -> List[int]:
        # A single numeric env value (e.g. ADMIN_IDS=123456789) is valid JSON,
        # so pydantic-settings may hand it to us already parsed as int.
        if isinstance(value, int):
            return [value]
        if isinstance(value, list):
            return [int(x) for x in value]
        if isinstance(value, str):
            return [int(x.strip()) for x in value.split(",") if x.strip()]
        raise ValueError(f"Invalid ADMIN_IDS value: {value!r}")

    @property
    def database_url(self) -> str:
        if self.cloud_sql_instance:
            # Cloud Run mounts the Cloud SQL Auth Proxy socket under /cloudsql/<INSTANCE>
            socket_path = f"/cloudsql/{self.cloud_sql_instance}"
            return (
                f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
                f"@/{self.postgres_db}?host={socket_path}"
            )
        return (
            f"postgresql+asyncpg://{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @property
    def redis_url(self) -> str:
        if self.redis_url_override:
            return self.redis_url_override
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def webhook_url(self) -> str:
        return f"{self.webhook_host}{self.webhook_path}"

    @property
    def effective_port(self) -> int:
        """Cloud Run injects the PORT env var; it always takes priority."""
        import os

        return int(os.environ.get("PORT", self.webapp_port))


@lru_cache
def get_settings() -> Settings:
    """Return a cached Settings instance (singleton)."""
    return Settings()  # type: ignore[call-arg]

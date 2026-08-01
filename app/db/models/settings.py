"""Editable bot settings stored as key/value pairs."""
from __future__ import annotations

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class BotSetting(Base):
    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(128), primary_key=True)
    value: Mapped[str] = mapped_column(Text, nullable=False)

    def __repr__(self) -> str:  # pragma: no cover
        return f"<BotSetting {self.key}={self.value!r}>"


# Well-known setting keys used across the application.
class SettingKeys:
    WEEKLY_INTERVAL_DAYS = "weekly_interval_days"
    BOT_TITLE = "bot_title"
    SUPPORT_USERNAME = "support_username"
    CHANNEL_USERNAME = "channel_username"
    ABOUT_TEXT = "about_text"

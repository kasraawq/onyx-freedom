"""Claim history model - tracks each config delivery to a user."""
from __future__ import annotations

import datetime as dt

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


class Claim(Base):
    __tablename__ = "claims"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_telegram_id: Mapped[int] = mapped_column(
        BigInteger, ForeignKey("users.telegram_id"), nullable=False, index=True
    )
    config_id: Mapped[int] = mapped_column(Integer, ForeignKey("configs.id"), nullable=False)
    is_bonus: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    claimed_at: Mapped[dt.datetime] = mapped_column(
        DateTime(timezone=True), default=dt.datetime.utcnow, nullable=False
    )

    user: Mapped["User"] = relationship(back_populates="claims")  # noqa: F821

    def __repr__(self) -> str:  # pragma: no cover
        return f"<Claim user={self.user_telegram_id} config={self.config_id}>"

"""Repository for BroadcastLog persistence operations."""
from __future__ import annotations

import datetime as dt

from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models.broadcast_log import BroadcastLog


class BroadcastRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, admin_telegram_id: int, message_preview: str, total: int) -> BroadcastLog:
        log = BroadcastLog(
            admin_telegram_id=admin_telegram_id,
            message_preview=message_preview[:500],
            total_recipients=total,
        )
        self._session.add(log)
        await self._session.flush()
        return log

    async def finish(self, log_id: int, success: int, failure: int) -> None:
        log = await self._session.get(BroadcastLog, log_id)
        if log is None:
            return
        log.success_count = success
        log.failure_count = failure
        log.finished_at = dt.datetime.utcnow()
        await self._session.flush()

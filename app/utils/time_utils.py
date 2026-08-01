"""Time-related helper functions."""
from __future__ import annotations

import datetime as dt


def next_eligible_at(last_claim_at: dt.datetime, interval_days: int) -> dt.datetime:
    """Return the datetime at which the user becomes eligible again."""
    return last_claim_at + dt.timedelta(days=interval_days)


def remaining_delta(last_claim_at: dt.datetime, interval_days: int) -> dt.timedelta:
    """Return remaining time until next eligible claim (can be negative/zero)."""
    target = next_eligible_at(last_claim_at, interval_days)
    now = dt.datetime.utcnow()
    return target - now


def format_remaining_fa(delta: dt.timedelta) -> str:
    """Format a timedelta into a Persian-friendly 'X روز Y ساعت Z دقیقه' string."""
    total_seconds = max(int(delta.total_seconds()), 0)
    days, remainder = divmod(total_seconds, 86400)
    hours, remainder = divmod(remainder, 3600)
    minutes, _ = divmod(remainder, 60)

    parts = []
    if days > 0:
        parts.append(f"{days} روز")
    if hours > 0 or days > 0:
        parts.append(f"{hours} ساعت")
    parts.append(f"{minutes} دقیقه")
    return "\n".join(parts)

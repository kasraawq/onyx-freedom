"""Centralized logging configuration using loguru."""
from __future__ import annotations

import sys

from loguru import logger

from app.config import get_settings

settings = get_settings()

logger.remove()
logger.add(
    sys.stdout,
    level=settings.log_level,
    format=(
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
        "<level>{message}</level>"
    ),
)
logger.add(
    "logs/onyx_freedom.log",
    level=settings.log_level,
    rotation="10 MB",
    retention="14 days",
    compression="zip",
    enqueue=True,
)

__all__ = ["logger"]

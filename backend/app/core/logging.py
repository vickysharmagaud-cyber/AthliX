"""
Structured logging (section 91). Never log passwords, JWT secrets, or tokens.
"""
import sys

from loguru import logger

logger.remove()
logger.add(
    sys.stdout,
    format="{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {message}",
    level="INFO",
    backtrace=False,
    diagnose=False,
)
logger.add(
    "logs/athlix.log",
    rotation="10 MB",
    retention="14 days",
    level="INFO",
    backtrace=False,
    diagnose=False,
)

__all__ = ["logger"]

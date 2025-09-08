"""Celery MCP - A connector for using Celery over MCP."""

__version__ = "0.1.0"

from .celery_mcp import CeleryMCP
from .server import initialize_celery_connection

__all__ = ["CeleryMCP", "initialize_celery_connection"]

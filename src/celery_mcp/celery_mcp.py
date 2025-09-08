"""Main Celery MCP connector module."""

from typing import Any, Callable, Dict, Optional

from celery import Celery


class CeleryMCP:
    """A connector to use Celery over MCP."""

    def __init__(self, broker_url: str, backend_url: Optional[str] = None):
        """Initialize the Celery MCP connector.

        Args:
            broker_url: URL of the message broker (e.g., 'redis://localhost:6379/0')
            backend_url: URL of the result backend (optional)
        """
        self.app = Celery("celery_mcp", broker=broker_url, backend=backend_url)

    def send_task(
        self,
        name: str,
        args: Optional[list] = None,
        kwargs: Optional[Dict[str, Any]] = None,
    ) -> Any:
        """Send a task to Celery.

        Args:
            name: Name of the task
            args: Positional arguments for the task
            kwargs: Keyword arguments for the task

        Returns:
            The result of the task
        """
        args = args or []
        kwargs = kwargs or {}
        return self.app.send_task(name, args=args, kwargs=kwargs)

    def register_task(self, name: str, func: Callable) -> None:
        """Register a task with Celery.

        Args:
            name: Name of the task
            func: The function to register as a task
        """
        self.app.task(name=name)(func)

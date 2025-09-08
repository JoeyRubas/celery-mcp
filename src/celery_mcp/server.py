"""Celery MCP Server - MCP server for Celery task management."""

import asyncio
from typing import Any, Dict, List, Optional

from celery import Celery
from celery.result import AsyncResult
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("celery-mcp")

# Global Celery app instance
celery_app: Optional[Celery] = None


def initialize_celery(broker_url: str, backend_url: Optional[str] = None) -> None:
    """Initialize the global Celery app."""
    global celery_app
    celery_app = Celery("celery_mcp", broker=broker_url, backend=backend_url)


def get_celery_app() -> Celery:
    """Get the global Celery app instance."""
    if celery_app is None:
        raise ValueError("Celery app not initialized. Call initialize_celery() first.")
    return celery_app


@mcp.tool()
async def initialize_celery_connection(
    broker_url: str, backend_url: Optional[str] = None
) -> str:
    """Initialize connection to Celery broker and backend.

    Args:
        broker_url: URL of the message broker (e.g., 'redis://localhost:6379/0')
        backend_url: URL of the result backend (optional)

    Returns:
        Success message
    """
    try:
        initialize_celery(broker_url, backend_url)
        return f"Successfully connected to Celery with broker: {broker_url}"
    except Exception as e:
        return f"Failed to connect to Celery: {str(e)}"


@mcp.tool()
async def list_registered_tasks() -> str:
    """List all registered task names in the Celery app.

    Returns:
        List of registered task names
    """
    try:
        app = get_celery_app()
        tasks = list(app.tasks.keys())
        if not tasks:
            return "No tasks registered in the Celery app."

        return "Registered tasks:\n" + "\n".join(f"- {task}" for task in sorted(tasks))
    except Exception as e:
        return f"Failed to list tasks: {str(e)}"


@mcp.tool()
async def send_task(
    task_name: str,
    args: Optional[List[Any]] = None,
    kwargs: Optional[Dict[str, Any]] = None,
) -> str:
    """Send a task to the Celery queue.

    Args:
        task_name: Name of the task to execute
        args: Positional arguments for the task
        kwargs: Keyword arguments for the task

    Returns:
        Task ID and status
    """
    try:
        app = get_celery_app()
        args = args or []
        kwargs = kwargs or {}

        result = app.send_task(task_name, args=args, kwargs=kwargs)
        return f"Task '{task_name}' sent successfully. Task ID: {result.id}"
    except Exception as e:
        return f"Failed to send task: {str(e)}"


@mcp.tool()
async def get_task_status(task_id: str) -> str:
    """Get the status of a Celery task.

    Args:
        task_id: The task ID to check

    Returns:
        Task status and result if available
    """
    try:
        app = get_celery_app()
        result = AsyncResult(task_id, app=app)

        status = result.status
        response = f"Task {task_id} status: {status}"

        if result.ready():
            if result.successful():
                response += f"\nResult: {result.result}"
            else:
                response += f"\nError: {result.result}"

        return response
    except Exception as e:
        return f"Failed to get task status: {str(e)}"


@mcp.tool()
async def get_active_tasks() -> str:
    """Get information about active (running) tasks.

    Returns:
        List of active tasks with their details
    """
    try:
        app = get_celery_app()
        inspect = app.control.inspect()

        active_tasks = inspect.active()
        if not active_tasks:
            return "No active tasks found."

        response = "Active tasks:\n"
        for worker, tasks in active_tasks.items():
            response += f"\nWorker {worker}:\n"
            for task in tasks:
                response += f"  - Task: {task.get('name', 'Unknown')}\n"
                response += f"    ID: {task.get('id', 'Unknown')}\n"
                response += f"    Args: {task.get('args', 'Unknown')}\n"
                response += f"    Time: {task.get('time_start', 'Unknown')}\n"

        return response
    except Exception as e:
        return f"Failed to get active tasks: {str(e)}"


@mcp.tool()
async def get_scheduled_tasks() -> str:
    """Get information about scheduled tasks in the queue.

    Returns:
        List of scheduled tasks
    """
    try:
        app = get_celery_app()
        inspect = app.control.inspect()

        scheduled_tasks = inspect.scheduled()
        if not scheduled_tasks:
            return "No scheduled tasks found."

        response = "Scheduled tasks:\n"
        for worker, tasks in scheduled_tasks.items():
            response += f"\nWorker {worker}:\n"
            for task in tasks:
                response += (
                    f"  - Task: {task.get('request', {}).get('name', 'Unknown')}\n"
                )
                response += f"    ID: {task.get('request', {}).get('id', 'Unknown')}\n"
                response += f"    ETA: {task.get('eta', 'Unknown')}\n"

        return response
    except Exception as e:
        return f"Failed to get scheduled tasks: {str(e)}"


@mcp.tool()
async def revoke_task(task_id: str, terminate: bool = False) -> str:
    """Revoke (cancel) a task.

    Args:
        task_id: The task ID to revoke
        terminate: Whether to terminate the task if it's currently running

    Returns:
        Success message
    """
    try:
        app = get_celery_app()
        app.control.revoke(task_id, terminate=terminate)
        action = "terminated" if terminate else "revoked"
        return f"Task {task_id} has been {action}."
    except Exception as e:
        return f"Failed to revoke task: {str(e)}"


@mcp.tool()
async def get_worker_stats() -> str:
    """Get statistics about Celery workers.

    Returns:
        Worker statistics
    """
    try:
        app = get_celery_app()
        inspect = app.control.inspect()

        stats = inspect.stats()
        if not stats:
            return "No worker statistics available."

        response = "Worker Statistics:\n"
        for worker, worker_stats in stats.items():
            response += f"\nWorker {worker}:\n"
            response += f"  - Total tasks: {worker_stats.get('total', 'Unknown')}\n"
            response += f"  - Active tasks: {len(worker_stats.get('active', []))}\n"
            response += f"  - Pool processes: {worker_stats.get('pool', {}).get('processes', 'Unknown')}\n"

        return response
    except Exception as e:
        return f"Failed to get worker stats: {str(e)}"


if __name__ == "__main__":
    # Run the MCP server
    mcp.run(transport="stdio")


def main():
    """Entry point for the celery-mcp-server command."""
    mcp.run(transport="stdio")

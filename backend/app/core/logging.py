"""
Structured logging configuration for the application.
"""
import logging
import sys
from typing import Any, Dict
import json
from datetime import datetime
from app.core.config import settings


class JSONFormatter(logging.Formatter):
    """Custom JSON formatter for structured logging."""

    def format(self, record: logging.LogRecord) -> str:
        """Format log record as JSON."""
        log_data: Dict[str, Any] = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": record.levelname,
            "logger": record.name,
            "message": record.getMessage(),
        }

        # Add exception info if present
        if record.exc_info:
            log_data["exception"] = self.formatException(record.exc_info)

        # Add extra fields from record
        if hasattr(record, "extra"):
            log_data.update(record.extra)

        return json.dumps(log_data)


def setup_logging() -> logging.Logger:
    """
    Set up application logging with JSON formatting.

    Returns:
        logging.Logger: Configured logger instance
    """
    # Create logger
    logger = logging.getLogger("flywheel")
    logger.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))

    # Remove existing handlers
    logger.handlers.clear()

    # Create console handler
    handler = logging.StreamHandler(sys.stdout)
    handler.setLevel(getattr(logging, settings.LOG_LEVEL.upper()))

    # Set formatter based on environment
    if settings.ENVIRONMENT == "development":
        # Use simple format for development
        formatter = logging.Formatter(
            "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
        )
    else:
        # Use JSON format for production
        formatter = JSONFormatter()

    handler.setFormatter(formatter)
    logger.addHandler(handler)

    # Prevent propagation to root logger
    logger.propagate = False

    return logger


# Global logger instance
logger = setup_logging()


def log_api_call(
    endpoint: str,
    method: str,
    status_code: int,
    duration_ms: float,
    **kwargs: Any
) -> None:
    """
    Log API call with structured data.

    Args:
        endpoint: API endpoint called
        method: HTTP method
        status_code: Response status code
        duration_ms: Request duration in milliseconds
        **kwargs: Additional fields to log
    """
    extra_data = {
        "endpoint": endpoint,
        "method": method,
        "status_code": status_code,
        "duration_ms": duration_ms,
        **kwargs
    }
    logger.info(f"API call: {method} {endpoint}", extra={"extra": extra_data})


def log_agent_call(
    agent_name: str,
    operation: str,
    tokens_used: int,
    cost_usd: float,
    **kwargs: Any
) -> None:
    """
    Log agent/LLM call with cost tracking.

    Args:
        agent_name: Name of the agent
        operation: Operation performed
        tokens_used: Number of tokens used
        cost_usd: Cost in USD
        **kwargs: Additional fields to log
    """
    extra_data = {
        "agent_name": agent_name,
        "operation": operation,
        "tokens_used": tokens_used,
        "cost_usd": cost_usd,
        **kwargs
    }
    logger.info(
        f"Agent call: {agent_name} - {operation}",
        extra={"extra": extra_data}
    )

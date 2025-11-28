"""Retry decorator with exponential backoff for Gemini API calls.

Provides @retry_with_backoff to wrap functions that may raise transient errors such as quota exhaustion.
It will attempt to switch API keys using the module's _switch_api_key function and retry.
"""
import time
import logging
from functools import wraps
from typing import Callable, Any, Tuple

# Import the key switching function from the sibling module
# from .gemini_api import _switch_api_key


def _is_quota_error(exc: Exception) -> bool:
    msg = str(exc).lower()
    return any(keyword in msg for keyword in ["resource_exhausted", "quota", "exceeded"])


def retry_with_backoff(
    max_retries: int = 3,
    backoff_factor: float = 2.0,
    exceptions: Tuple[Exception, ...] = (Exception,),
) -> Callable[[Callable[..., Any]], Callable[..., Any]]:
    """Decorator to retry a function with exponential backoff.

    Args:
        max_retries: Maximum number of retry attempts.
        backoff_factor: Multiplier for the sleep time between attempts.
        exceptions: Tuple of exception types that trigger a retry.
    """

    def decorator(func: Callable[..., Any]) -> Callable[..., Any]:
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempt = 0
            while True:
                try:
                    return func(*args, **kwargs)
                except exceptions as e:
                    attempt += 1
                    if attempt > max_retries:
                        logging.error(f"Retry limit reached for {func.__name__}: {e}")
                        raise
                    # If it's a quota error, try switching API key before waiting
                    if _is_quota_error(e):
                        logging.warning(
                            f"Quota error detected in {func.__name__}: {e}. Attempting key switch."
                        )
                        # Lazy import to avoid circular dependency
                        from .gemini_api import _switch_api_key

                        if not _switch_api_key():
                            logging.error("Failed to switch API key during retry.")
                    sleep_time = backoff_factor ** (attempt - 1)
                    logging.info(
                        f"Retrying {func.__name__} in {sleep_time}s (attempt {attempt}/{max_retries})"
                    )
                    time.sleep(sleep_time)

        return wrapper

    return decorator

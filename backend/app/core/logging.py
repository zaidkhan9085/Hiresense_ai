"""Logging setup (Python's built-in `logging`, not print).

Usage in any module:
    logger = logging.getLogger(__name__)
    logger.info("Job created: %s", job.id)   # IDs are fine; never log resume text, emails, phones
"""

import logging
import time
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response

LOG_FORMAT = "%(asctime)s %(levelname)-7s %(name)s: %(message)s"

request_logger = logging.getLogger("app.requests")


def configure_logging(level: str) -> None:
    logging.basicConfig(level=level, format=LOG_FORMAT, force=True)


def add_request_logging(app: FastAPI) -> None:
    """Middleware: runs around every request, like Express's app.use((req, res, next) => ...)."""

    @app.middleware("http")
    async def log_request(
        request: Request, call_next: Callable[[Request], Awaitable[Response]]
    ) -> Response:
        start = time.perf_counter()
        response = await call_next(request)  # = next() in Express: run the endpoint
        duration_ms = (time.perf_counter() - start) * 1000
        # Path only, no query string or body: those can contain personal data.
        request_logger.info(
            "%s %s -> %s (%.1f ms)",
            request.method,
            request.url.path,
            response.status_code,
            duration_ms,
        )
        return response

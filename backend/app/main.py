"""FastAPI application entry point.

Run the dev server (from backend/):  uv run uvicorn app.main:app --reload
Then open:                           http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI

from app import __version__
from app.core.config import get_settings
from app.core.errors import register_exception_handlers
from app.core.logging import add_request_logging, configure_logging
from app.modules.auth.router import router as auth_router
from app.modules.health.router import router as health_router
from app.modules.jobs.router import router as jobs_router
from app.modules.users.router import router as users_router

API_PREFIX = "/api/v1"

settings = get_settings()
configure_logging(settings.log_level)

app = FastAPI(title=settings.app_name, version=__version__)  # like `const app = express()`

register_exception_handlers(app)
add_request_logging(app)

app.include_router(health_router, prefix=API_PREFIX)  # like `app.use("/api/v1", healthRouter)`
app.include_router(auth_router, prefix=API_PREFIX)
app.include_router(jobs_router, prefix=API_PREFIX)
app.include_router(users_router, prefix=API_PREFIX)

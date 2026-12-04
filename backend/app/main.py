"""FastAPI application entry point.

Run the dev server (from backend/):  uv run uvicorn app.main:app --reload
Then open:                           http://127.0.0.1:8000/docs
"""

from fastapi import FastAPI

from app import __version__
from app.modules.health.router import router as health_router
from app.modules.jobs.router import router as jobs_router

API_PREFIX = "/api/v1"

app = FastAPI(title="HireSense AI", version=__version__)  # like `const app = express()`

app.include_router(health_router, prefix=API_PREFIX)  # like `app.use("/api/v1", healthRouter)`
app.include_router(jobs_router, prefix=API_PREFIX)

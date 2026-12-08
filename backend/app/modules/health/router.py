"""Health check: lets you (and later Docker / the load balancer) confirm the API is up."""

import logging
from typing import Literal

from fastapi import APIRouter, Response
from pydantic import BaseModel
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app import __version__
from app.db.session import DbSession

router = APIRouter(tags=["health"])  # like `const router = express.Router()`
logger = logging.getLogger(__name__)


class HealthResponse(BaseModel):
    """The response shape. FastAPI validates it and documents it at /docs."""

    status: Literal["ok", "degraded"]
    version: str
    database: Literal["ok", "unavailable"]


@router.get("/health")
async def get_health(session: DbSession, response: Response) -> HealthResponse:
    # async def + await: waiting for PostgreSQL doesn't block other requests.
    try:
        await session.execute(text("SELECT 1"))
        database = "ok"
    except (SQLAlchemyError, OSError):  # OSError: e.g. connection refused (server down)
        logger.warning("Health check: database unavailable", exc_info=True)
        database = "unavailable"
        response.status_code = 503  # Service Unavailable: tells load balancers "not ready"

    return HealthResponse(
        status="ok" if database == "ok" else "degraded",
        version=__version__,
        database=database,
    )

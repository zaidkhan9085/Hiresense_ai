"""Health check: lets you (and later Docker / the load balancer) confirm the API is up."""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

from app import __version__

router = APIRouter(tags=["health"])  # like `const router = express.Router()`


class HealthResponse(BaseModel):
    """The response shape. FastAPI validates it and documents it at /docs."""

    status: Literal["ok"]
    version: str


@router.get("/health")  # like `router.get("/health", (req, res) => ...)`
async def get_health() -> HealthResponse:
    # Return a Python object; FastAPI turns it into JSON (no res.json() needed).
    return HealthResponse(status="ok", version=__version__)

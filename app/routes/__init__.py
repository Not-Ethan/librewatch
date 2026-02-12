"""Routes package for LibreWatch API."""

from app.routes.api import router as api_router
from app.routes.websocket import router as websocket_router

__all__ = ["api_router", "websocket_router"]

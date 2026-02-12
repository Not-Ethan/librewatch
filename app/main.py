"""FastAPI application entry point for LibreWatch."""

import asyncio
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncGenerator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from app.config import get_settings
from app.database import init_db
from app.routes.api import router as api_router
from app.routes.websocket import router as ws_router
from app.routes.websocket import start_sensor_broadcast, stop_sensor_broadcast

# Paths
BASE_DIR = Path(__file__).parent.parent
STATIC_DIR = BASE_DIR / "static"
TEMPLATES_DIR = BASE_DIR / "templates"


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """
    Application lifespan context manager.

    Handles startup and shutdown events:
    - Initialize database
    - Start sensor broadcast
    - Stop sensor broadcast on shutdown
    """
    # Startup
    init_db()
    asyncio.create_task(start_sensor_broadcast())
    yield
    # Shutdown
    await stop_sensor_broadcast()


# Create application
app: FastAPI = FastAPI(
    title="LibreWatch API",
    description="Real-time manufacturing line monitoring dashboard",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(api_router)
app.include_router(ws_router)

# Static files
if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")

# Templates
templates: Jinja2Templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """Handle unexpected exceptions with proper logging."""
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )


@app.exception_handler(ValueError)
async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
    """Handle validation errors."""
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)}
    )


@app.get("/health")
async def health_check() -> dict:
    """
    Health check endpoint for monitoring.

    Returns:
        {"status": "healthy", "version": "0.1.0"}
    """
    return {"status": "healthy", "version": "0.1.0"}


@app.get("/")
async def dashboard(request: Request):
    """
    Render the main dashboard page.

    Returns:
        HTML template response
    """
    settings = get_settings()
    return templates.TemplateResponse(
        "index.html",
        {
            "request": request,
            "sensors": settings.sensor_types,
            "thresholds": settings.default_thresholds
        }
    )


@app.get("/reports")
async def reports_page(request: Request):
    """
    Render the reports page.

    Returns:
        HTML template response
    """
    return templates.TemplateResponse(
        "report.html",
        {"request": request}
    )

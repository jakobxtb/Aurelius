"""FastAPI application factory."""

from __future__ import annotations

import time
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from aurelius.config import get_settings
from aurelius.api.routes import portfolio, analytics, backtest, data, health

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown."""
    logger.info("Starting Aurelius API v%s", get_settings().APP_VERSION)
    yield
    logger.info("Shutting down Aurelius API")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version=settings.APP_VERSION,
        description="Portfolio intelligence, risk analytics and backtesting API",
        default_response_class=JSONResponse,
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc",
    )

    # CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Request timing middleware
    @app.middleware("http")
    async def timing_middleware(request: Request, call_next) -> Response:
        start = time.perf_counter()
        response = await call_next(request)
        duration = time.perf_counter() - start
        response.headers["X-Process-Time"] = f"{duration:.4f}"
        return response

    # Register routes
    api_prefix = settings.API_PREFIX
    app.include_router(health.router, tags=["health"])
    app.include_router(data.router, prefix=f"{api_prefix}/data", tags=["data"])
    app.include_router(portfolio.router, prefix=api_prefix, tags=["portfolio"])
    app.include_router(analytics.router, prefix=api_prefix, tags=["analytics"])
    app.include_router(backtest.router, prefix=api_prefix, tags=["backtest"])

    return app

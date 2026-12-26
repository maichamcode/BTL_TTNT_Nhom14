"""FastAPI application entry point."""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api import dataset as dataset_api
from app.api import evaluation as evaluation_api
from app.api import prediction as prediction_api
from app.api import training as training_api
from app.core.config import settings
from app.core.logging import setup_logging
from app.dependencies import store
from app.utils.errors import AppError


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    store.ensure_directories()
    yield


def create_app() -> FastAPI:
    """Khởi tạo FastAPI app với middleware, routers và exception handlers."""
    setup_logging()
    application = FastAPI(
        title=settings.app_name,
        version=settings.app_version,
        lifespan=lifespan,
    )

    application.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @application.exception_handler(AppError)
    async def app_error_handler(_: Request, exc: AppError) -> JSONResponse:
        # Không trả stack trace nội bộ cho người dùng (AGENTS.md #23)
        return JSONResponse(
            status_code=exc.status_code, content={"detail": exc.message}
        )

    application.include_router(dataset_api.router)
    application.include_router(training_api.router)
    application.include_router(evaluation_api.router)
    application.include_router(prediction_api.router)

    @application.get(f"{settings.api_prefix}/health", tags=["health"])
    def health() -> dict[str, str]:
        return {
            "status": "ok",
            "app": settings.app_name,
            "version": settings.app_version,
        }

    return application


app = create_app()
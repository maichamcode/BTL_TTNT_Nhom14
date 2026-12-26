"""API routes — Training."""
from __future__ import annotations

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException

from app.dependencies import get_training_service
from app.schemas.training import (
    ModelInfo,
    TrainingStartRequest,
    TrainingStartResponse,
    TrainingStatus,
)
from app.services.training_service import TrainingService

router = APIRouter(prefix="/api/training", tags=["training"])


@router.get("/models", response_model=list[ModelInfo])
def list_models(
    service: TrainingService = Depends(get_training_service),
) -> list[dict]:
    """Danh sách 10 model registry kèm trạng thái đã train."""
    return service.list_models()


@router.post("/start", response_model=TrainingStartResponse)
def start_training(
    request: TrainingStartRequest,
    background_tasks: BackgroundTasks,
    service: TrainingService = Depends(get_training_service),
) -> dict:
    """Bắt đầu training nền; trả run_id ngay lập tức."""
    return service.start_run(request.models, background_tasks)


@router.get("/status/{run_id}", response_model=TrainingStatus)
def training_status(
    run_id: str,
    service: TrainingService = Depends(get_training_service),
) -> TrainingStatus:
    """Trạng thái training run (frontend poll endpoint này)."""
    state = service.get_status(run_id)
    if state is None:
        raise HTTPException(status_code=404, detail="Không tìm thấy training run")
    return TrainingStatus(
        run_id=state.run_id,
        status=state.status,
        total_models=state.total_models,
        completed_models=state.completed_models,
        current_model=state.current_model,
        progress=state.progress,
        started_at=state.started_at,
        finished_at=state.finished_at,
        error=state.error,
    )
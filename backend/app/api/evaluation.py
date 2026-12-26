"""API routes — Evaluation."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.dependencies import get_evaluation_service
from app.schemas.evaluation import EvaluationResults, ModelMetrics
from app.services.evaluation_service import EvaluationService

router = APIRouter(prefix="/api/evaluation", tags=["evaluation"])


@router.get("/results", response_model=EvaluationResults)
def evaluation_results(
    service: EvaluationService = Depends(get_evaluation_service),
) -> dict:
    """Bảng so sánh toàn bộ model đã train + best model."""
    return service.all_results()


@router.get("/model/{model_name}", response_model=ModelMetrics)
def model_result(
    model_name: str,
    service: EvaluationService = Depends(get_evaluation_service),
) -> dict:
    """Metrics chi tiết của một model."""
    return service.model_result(model_name)
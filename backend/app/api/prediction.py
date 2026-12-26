"""API routes — Prediction."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from app.dependencies import get_prediction_service
from app.schemas.prediction import PredictionRequest, PredictionResponse
from app.services.prediction_service import PredictionService

router = APIRouter(prefix="/api/prediction", tags=["prediction"])


@router.post("/predict", response_model=PredictionResponse)
def predict_email(
    request: PredictionRequest,
    service: PredictionService = Depends(get_prediction_service),
) -> dict:
    """Phân loại email bằng model đã train (không train lại)."""
    return service.predict(request.email, request.models)
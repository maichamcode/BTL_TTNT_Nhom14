"""Prediction service — giao diện giữa API và ml.predictor."""
from __future__ import annotations

from typing import Any

from app.ml.predictor import predict_email
from app.services.model_store import ModelStore


class PredictionService:
    """Dự đoán spam/ham bằng model đã train (không train lại)."""

    def __init__(self, store: ModelStore) -> None:
        self.store = store

    def predict(self, email: str, models: list[str]) -> dict[str, Any]:
        result = predict_email(self.store, email, models)
        return {
            "predictions": [
                {
                    "model_name": item.model_name,
                    "display_name": item.display_name,
                    "prediction": item.prediction,
                    "score": item.score,
                    "score_type": item.score_type,
                }
                for item in result.predictions
            ],
            "consensus": result.consensus,
            "total_models": len(result.predictions),
        }
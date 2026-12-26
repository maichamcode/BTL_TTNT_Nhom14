"""Schemas cho Prediction API."""
from __future__ import annotations

from pydantic import BaseModel, Field


class PredictionRequest(BaseModel):
    email: str
    models: list[str] = Field(default_factory=lambda: ["all"])


class ModelPrediction(BaseModel):
    model_name: str
    display_name: str
    prediction: str
    score: float
    score_type: str  # "probability" | "decision"


class PredictionResponse(BaseModel):
    predictions: list[ModelPrediction]
    consensus: dict[str, int]
    total_models: int
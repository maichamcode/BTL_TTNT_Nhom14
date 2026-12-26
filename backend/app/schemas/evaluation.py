"""Schemas cho Evaluation API."""
from __future__ import annotations

from pydantic import BaseModel


class ModelMetrics(BaseModel):
    model_name: str
    display_name: str
    accuracy: float | None
    precision: float | None
    recall: float | None
    f1: float | None
    roc_auc: float | None
    training_time: float | None
    prediction_time: float | None
    prediction_time_per_sample_ms: float | None
    tn: int | None
    fp: int | None
    fn: int | None
    tp: int | None
    n_train_samples: int | None
    n_test_samples: int | None
    supports_roc_auc: bool = True
    trained_at: str | None = None


class BestModel(BaseModel):
    model_name: str
    display_name: str
    f1: float
    roc_auc: float | None = None


class EvaluationResults(BaseModel):
    models: list[ModelMetrics]
    best_model: BestModel | None
    total_training_time: float
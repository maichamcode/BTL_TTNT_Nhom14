"""Composition root — singleton services cho API layer.

Tests có thể dùng FastAPI dependency_overrides để thay thế.
"""
from __future__ import annotations

from app.core.config import settings
from app.services.dataset_service import DatasetService
from app.services.evaluation_service import EvaluationService
from app.services.model_store import ModelStore
from app.services.prediction_service import PredictionService
from app.services.training_service import TrainingService

store = ModelStore(settings)

dataset_service = DatasetService(store)
training_service = TrainingService(store, dataset_service)
evaluation_service = EvaluationService(store)
prediction_service = PredictionService(store)


def get_store() -> ModelStore:
    return store


def get_dataset_service() -> DatasetService:
    return dataset_service


def get_training_service() -> TrainingService:
    return training_service


def get_evaluation_service() -> EvaluationService:
    return evaluation_service


def get_prediction_service() -> PredictionService:
    return prediction_service
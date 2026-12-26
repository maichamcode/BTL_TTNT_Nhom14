"""Fixtures dùng chung cho backend tests."""
from __future__ import annotations

import pandas as pd
import pytest

from app.core.config import Settings
from app.services.dataset_service import DatasetService
from app.services.evaluation_service import EvaluationService
from app.services.model_store import ModelStore
from app.services.prediction_service import PredictionService
from app.services.training_service import TrainingService


@pytest.fixture
def tmp_settings(tmp_path) -> Settings:
    """Settings trỏ về thư mục tạm để không đụng artifacts thật."""
    base = tmp_path / "project"
    return Settings(
        project_root=base,
        uploads_dir=base / "data" / "uploads",
        processed_dir=base / "data" / "processed",
        artifacts_dir=base / "artifacts",
        models_dir=base / "artifacts" / "models",
        results_dir=base / "artifacts" / "results",
    )


@pytest.fixture
def store(tmp_settings) -> ModelStore:
    model_store = ModelStore(tmp_settings)
    model_store.ensure_directories()
    return model_store


@pytest.fixture
def dataset_service(store) -> DatasetService:
    return DatasetService(store)


@pytest.fixture
def training_service(store, dataset_service) -> TrainingService:
    return TrainingService(store, dataset_service)


@pytest.fixture
def evaluation_service(store) -> EvaluationService:
    return EvaluationService(store)


@pytest.fixture
def prediction_service(store) -> PredictionService:
    return PredictionService(store)


@pytest.fixture
def client(
    store,
    dataset_service,
    training_service,
    evaluation_service,
    prediction_service,
) -> "TestClient":
    """TestClient với dependency_overrides trỏ về services dùng thư mục tạm."""
    from fastapi.testclient import TestClient

    from app.dependencies import (
        get_dataset_service,
        get_evaluation_service,
        get_prediction_service,
        get_training_service,
    )
    from app.main import app

    app.dependency_overrides[get_dataset_service] = lambda: dataset_service
    app.dependency_overrides[get_training_service] = lambda: training_service
    app.dependency_overrides[get_evaluation_service] = lambda: evaluation_service
    app.dependency_overrides[get_prediction_service] = lambda: prediction_service
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def make_small_dataset(n_spam: int = 15, n_ham: int = 15) -> pd.DataFrame:
    """Dataset nhỏ, rõ ràng để test nhanh."""
    spam_texts = [
        f"Congratulations! You have won a free prize number {i} click here now"
        for i in range(n_spam)
    ]
    ham_texts = [
        f"Meeting notes for project {i} please review the agenda attached"
        for i in range(n_ham)
    ]
    return pd.DataFrame(
        {
            "text": spam_texts + ham_texts,
            "label": ["spam"] * n_spam + ["ham"] * n_ham,
        }
    )


def csv_bytes(frame: pd.DataFrame) -> bytes:
    return frame.to_csv(index=False).encode("utf-8")
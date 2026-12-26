"""Test 9 — Missing artifacts không crash (AGENTS.md #17, #22)."""
from __future__ import annotations

import pytest

from app.services.model_store import ModelStore
from app.utils.errors import AppError


def test_load_model_returns_none_when_missing(store) -> None:
    assert store.load_model("random_forest") is None
    assert store.model_exists("random_forest") is False


def test_load_vectorizer_returns_none_when_missing(store) -> None:
    assert store.load_vectorizer() is None


def test_load_metrics_returns_empty_frame(store) -> None:
    frame = store.load_metrics()
    assert frame.empty
    assert "model_name" in frame.columns


def test_load_training_run_returns_none(store) -> None:
    assert store.load_training_run() is None


def test_load_dataset_record_returns_none(store) -> None:
    assert store.load_dataset_record() is None


def test_predict_without_training_fails_clearly(prediction_service, store) -> None:
    with pytest.raises(AppError, match="Chưa có model"):
        prediction_service.predict("hello world", ["all"])


def test_evaluation_without_training_returns_empty(evaluation_service, store) -> None:
    result = evaluation_service.all_results()
    assert result["models"] == []
    assert result["best_model"] is None


def test_store_refuses_nonexistent_evaluation(evaluation_service, store) -> None:
    with pytest.raises(AppError):
        evaluation_service.model_result("knn")
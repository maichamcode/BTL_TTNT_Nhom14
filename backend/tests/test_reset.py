"""Test Reset toàn bộ: xóa dataset + artifacts để demo lại từ đầu."""
from __future__ import annotations

from app.api.dataset import reset_all_data
from app.ml.registry import MODEL_ORDER
from app.services.training_service import TrainingRunState
from tests.conftest import csv_bytes, make_small_dataset


def _seed_trained_state(store, training_service) -> None:
    store.save_vectorizer(object())
    for name in MODEL_ORDER:
        store.save_model(name, object())
    store.save_metrics(
        [
            {
                "model_name": name,
                "display_name": name,
                "accuracy": 1.0,
                "precision": 1.0,
                "recall": 1.0,
                "f1": 1.0,
                "roc_auc": 1.0,
                "training_time": 0.1,
                "prediction_time": 0.01,
                "prediction_time_per_sample_ms": 0.1,
                "tn": 1,
                "fp": 0,
                "fn": 0,
                "tp": 1,
                "n_train_samples": 10,
                "n_test_samples": 5,
                "supports_roc_auc": True,
                "trained_at": store.now_iso(),
            }
            for name in MODEL_ORDER
        ]
    )
    store.save_training_run({"run_id": "abc", "status": "completed"})
    training_service._runs["abc"] = TrainingRunState(run_id="abc")


def test_reset_clears_dataset_models_and_results(
    dataset_service, store, training_service
) -> None:
    dataset_service.upload("emails.csv", csv_bytes(make_small_dataset()))
    assert store.load_dataset_record() is not None
    _seed_trained_state(store, training_service)

    response = reset_all_data(dataset_service, training_service)

    assert response["status"] == "reset"
    assert store.load_dataset_record() is None
    assert store.load_processed_dataset() is None
    assert store.load_vectorizer() is None
    for name in MODEL_ORDER:
        assert store.model_exists(name) is False
    assert store.load_metrics().empty
    assert store.load_training_run() is None
    assert training_service.get_status("abc") is None

    # Sau reset vẫn upload + train lại bình thường (demo lại từ đầu).
    summary = dataset_service.upload("emails.csv", csv_bytes(make_small_dataset()))
    assert summary["total_rows"] == 30


def test_reset_is_idempotent_when_nothing_exists(
    dataset_service, store, training_service
) -> None:
    first = reset_all_data(dataset_service, training_service)
    second = reset_all_data(dataset_service, training_service)
    assert first["status"] == "reset"
    assert second["status"] == "reset"
    assert store.load_dataset_record() is None

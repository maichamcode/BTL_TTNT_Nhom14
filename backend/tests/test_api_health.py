"""Test 10 — API health + API behaviors (AGENTS.md #18, #22)."""
from __future__ import annotations

import pytest

from tests.conftest import csv_bytes, make_small_dataset


def test_health_ok(client) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["app"] == "Email Spam Classifier"


def test_dataset_summary_404_without_upload(client) -> None:
    response = client.get("/api/dataset/summary")
    assert response.status_code == 404
    assert "detail" in response.json()


def test_upload_endpoint_roundtrip(client) -> None:
    content = csv_bytes(make_small_dataset())
    response = client.post(
        "/api/dataset/upload",
        files={"file": ("emails.csv", content, "text/csv")},
    )
    assert response.status_code == 200
    summary = response.json()
    assert summary["total_rows"] == 30
    assert summary["spam_count"] == 15

    summary_again = client.get("/api/dataset/summary").json()
    assert summary_again["total_rows"] == 30


def test_upload_rejects_non_csv_via_api(client) -> None:
    response = client.post(
        "/api/dataset/upload",
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )
    assert response.status_code == 400
    assert "CSV" in response.json()["detail"]


def test_upload_with_combine_subject_via_api(client) -> None:
    import pandas as pd

    frame = pd.DataFrame(
        {
            "Subject": ["Win free", "Meeting", "Free prize", "Report"],
            "Message": ["you won", "at 9 am", "claim now", "doc"],
            "Spam/Ham": ["spam", "ham", "spam", "ham"],
        }
    )
    response = client.post(
        "/api/dataset/upload",
        files={"file": ("emails.csv", csv_bytes(frame), "text/csv")},
        data={"combine_subject": "true"},
    )
    assert response.status_code == 200
    summary = response.json()
    assert summary["text_column"] == "combined_text"
    assert summary["subject_column"] == "Subject"


def test_training_start_without_dataset_fails(client) -> None:
    response = client.post("/api/training/start", json={"models": ["knn"]})
    assert response.status_code == 400


def test_training_models_list(client) -> None:
    response = client.get("/api/training/models")
    assert response.status_code == 200
    models = response.json()
    assert len(models) == 10
    assert all(item["is_trained"] is False for item in models)


def test_unknown_run_status_404(client) -> None:
    response = client.get("/api/training/status/doesnotexist")
    assert response.status_code == 404


def test_prediction_without_trained_model(client) -> None:
    response = client.post(
        "/api/prediction/predict",
        json={"email": "hello", "models": ["all"]},
    )
    assert response.status_code == 400


def test_prediction_empty_email(client, tmp_path) -> None:
    # upload + train nhanh rồi thử predict email rỗng
    from app.core.config import Settings
    from app.ml.trainer import train_models
    from app.services.model_store import ModelStore

    settings = Settings(
        project_root=tmp_path,
        uploads_dir=tmp_path / "data" / "uploads",
        processed_dir=tmp_path / "data" / "processed",
        artifacts_dir=tmp_path / "artifacts",
        models_dir=tmp_path / "artifacts" / "models",
        results_dir=tmp_path / "artifacts" / "results",
    )
    store = ModelStore(settings)
    store.ensure_directories()
    train_models(
        dataset=make_small_dataset(),
        text_column="text",
        label_column="label",
        selected_models=["multinomial_nb"],
        store=store,
    )
    # Đổi store của app qua dependency cho endpoint prediction
    from app.dependencies import get_prediction_service
    from app.services.prediction_service import PredictionService

    original = client.app.dependency_overrides.get(get_prediction_service)
    client.app.dependency_overrides[get_prediction_service] = lambda: PredictionService(store)
    try:
        response = client.post(
            "/api/prediction/predict",
            json={"email": "   ", "models": ["all"]},
        )
        assert response.status_code == 400
    finally:
        if original is not None:
            client.app.dependency_overrides[get_prediction_service] = original
        else:
            del client.app.dependency_overrides[get_prediction_service]
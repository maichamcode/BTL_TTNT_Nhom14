"""Test full pipeline E2E: upload -> train -> evaluate -> predict -> artifacts."""
from __future__ import annotations

from fastapi import BackgroundTasks

from tests.conftest import csv_bytes, make_small_dataset


def test_full_flow(
    dataset_service, training_service, evaluation_service, prediction_service
) -> None:
    # 1) Upload CSV
    summary = dataset_service.upload("emails.csv", csv_bytes(make_small_dataset()))
    assert summary["total_rows"] == 30

    # 2) Train 3 model thông qua training_service
    background_tasks = BackgroundTasks()
    started = training_service.start_run(
        ["multinomial_nb", "logistic_regression", "knn"], background_tasks
    )
    run_id = started["run_id"]
    assert started["total_models"] == 3
    training_service._execute_run(run_id, ["multinomial_nb", "logistic_regression", "knn"])

    # 3) Status đầy đủ
    state = training_service.get_status(run_id)
    assert state is not None
    assert state.status == "completed"
    assert state.completed_models == 3
    assert state.progress == 100.0
    assert state.error is None
    assert state.started_at is not None
    assert state.finished_at is not None

    # 4) Evaluation
    results = evaluation_service.all_results()
    assert len(results["models"]) == 3
    assert results["best_model"] is not None
    assert results["total_training_time"] > 0.0
    assert results["models"][0]["n_test_samples"] > 0

    # 5) Prediction không train lại
    pred = prediction_service.predict(
        "Congratulations you have won a free prize now", ["all"]
    )
    assert pred["total_models"] == 3
    assert pred["consensus"]["spam"] + pred["consensus"]["ham"] == 3

    # 6) Artifacts được lưu đầy đủ
    assert training_service.store.model_exists("multinomial_nb")
    assert training_service.store.model_exists("logistic_regression")
    assert training_service.store.model_exists("knn")
    assert training_service.store.load_vectorizer() is not None
    assert not training_service.store.load_metrics().empty
"""Test 8 — Prediction KHÔNG train lại (AGENTS.md #15, #22)."""
from __future__ import annotations

from app.ml.trainer import train_models
from app.utils.errors import AppError
from tests.conftest import make_small_dataset


def _train_three_models(store) -> None:
    dataset = make_small_dataset(n_spam=20, n_ham=20)
    train_models(
        dataset=dataset,
        text_column="text",
        label_column="label",
        selected_models=["multinomial_nb", "linear_svm", "knn"],
        store=store,
    )


def test_predict_all_models(prediction_service, store) -> None:
    _train_three_models(store)
    result = prediction_service.predict(
        "Congratulations! You have won a free prize click here now", ["all"]
    )
    assert result["total_models"] == 3
    assert len(result["predictions"]) == 3
    for item in result["predictions"]:
        assert item["prediction"] in {"spam", "ham"}
        assert item["display_name"]
    consensus = result["consensus"]
    assert consensus["spam"] + consensus["ham"] == result["total_models"]


def test_predict_single_model(prediction_service, store) -> None:
    _train_three_models(store)
    result = prediction_service.predict(
        "meeting notes for project review", ["knn"]
    )
    assert result["total_models"] == 1
    assert result["predictions"][0]["model_name"] == "knn"


def test_predict_does_not_retrain(prediction_service, store) -> None:
    """Sau khi train, xóa dataset => prediction vẫn chạy (không đụng dataset)."""
    _train_three_models(store)
    store.settings.processed_dir.joinpath("dataset.csv").unlink(missing_ok=True)
    store.settings.processed_dir.joinpath("dataset.json").unlink(missing_ok=True)

    result = prediction_service.predict("win free money now", ["multinomial_nb"])
    assert result["total_models"] == 1


def test_predict_rejects_empty_email(prediction_service, store) -> None:
    _train_three_models(store)
    try:
        prediction_service.predict("   ", ["all"])
        raise AssertionError("Phải ném AppError cho email rỗng")
    except AppError as exc:
        assert "trống" in exc.message


def test_predict_rejects_unrequested_nonexistent_model(prediction_service, store) -> None:
    _train_three_models(store)
    try:
        prediction_service.predict("abc", ["random_forest"])
        raise AssertionError("Phải ném AppError khi model chưa train")
    except AppError as exc:
        assert "chưa được train" in exc.message


def test_linear_svm_decision_function_direction(prediction_service, store) -> None:
    """Linear SVM không có predict_proba; score = |decision_function|,
    prediction phải theo classes_[1] (sklearn: ham < spam)."""
    _train_three_models(store)
    spam_result = prediction_service.predict(
        "congratulations you won free iphone claim prize now click here", ["linear_svm"]
    )
    spam_item = spam_result["predictions"][0]
    assert spam_item["model_name"] == "linear_svm"
    assert spam_item["prediction"] == "spam"
    assert spam_item["score_type"] == "decision"
    assert spam_item["score"] >= 0.0  # |decision|

    ham_result = prediction_service.predict(
        "please find attached the quarterly report thanks team", ["linear_svm"]
    )
    ham_item = ham_result["predictions"][0]
    assert ham_item["prediction"] == "ham"
    assert ham_item["score_type"] == "decision"
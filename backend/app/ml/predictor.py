"""Prediction — KHÔNG train lại (AGENTS.md #15).

Flow: email -> preprocess -> saved TF-IDF -> saved model -> predict -> result.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from app.ml.preprocessing import preprocess_text
from app.ml.registry import MODEL_ORDER, get_model_spec
from app.services.model_store import ModelStore
from app.utils.errors import AppError

SPAM_CLASS = "spam"
HAM_CLASS = "ham"


@dataclass
class ModelPrediction:
    model_name: str
    display_name: str
    prediction: str
    score: float
    score_type: str  # "probability" | "decision"


@dataclass
class PredictionResult:
    predictions: list[ModelPrediction]
    consensus: dict[str, int]


def _score_for_model(model: object, spec: object, X_vec: object) -> tuple[str, float]:
    """Trả (prediction, score) cho một email đã vectorize."""
    classes = list(model.classes_)  # type: ignore[attr-defined]

    if spec.score_method == "predict_proba":  # type: ignore[attr-defined]
        probabilities = np.asarray(model.predict_proba(X_vec))[0]  # type: ignore[attr-defined]
        best_index = int(np.argmax(probabilities))
        score = float(probabilities[best_index])
        return str(classes[best_index]), score

    decision = float(model.decision_function(X_vec)[0])  # type: ignore[attr-defined]
    # sklearn convention: decision > 0 -> classes_[1] (labels được sort: ham < spam)
    prediction = str(classes[1]) if decision > 0 else str(classes[0])
    return prediction, abs(decision)


def predict_email(
    store: ModelStore,
    email: str,
    model_names: list[str],
) -> PredictionResult:
    """Phân loại một email bằng các model đã train sẵn (không train lại)."""
    cleaned = email.strip()
    if not cleaned:
        raise AppError("Email trống — không thể dự đoán")

    if not store.load_vectorizer():
        raise AppError("Chưa có model nào được train. Hãy train trước khi dự đoán.")

    # Phân giải "all" -> tất cả model đã train
    if "all" in model_names:
        model_names = [name for name in MODEL_ORDER if store.model_exists(name)]
    else:
        unknown = [name for name in model_names if get_model_spec(name) is None]
        if unknown:
            raise AppError(f"Model không tồn tại: {', '.join(unknown)}")
        untrained = [name for name in model_names if not store.model_exists(name)]
        if untrained:
            display = [get_model_spec(name).display_name for name in untrained]
            raise AppError(f"Model chưa được train: {', '.join(display)}")

    if not model_names:
        raise AppError("Chưa có model nào được train. Hãy train trước khi dự đoán.")

    vectorizer = store.load_vectorizer()
    text = preprocess_text(email)
    X_vec = vectorizer.transform([text])  # type: ignore[union-attr]

    predictions: list[ModelPrediction] = []
    for name in model_names:
        spec = get_model_spec(name)
        model = store.load_model(name)
        if model is None:  # artifact thiếu giữa chừng -> bỏ qua an toàn
            continue
        prediction, score = _score_for_model(model, spec, X_vec)  # type: ignore[arg-type]
        score_type = "probability" if spec.score_method == "predict_proba" else "decision"  # type: ignore[union-attr]
        predictions.append(
            ModelPrediction(
                model_name=name,
                display_name=spec.display_name,  # type: ignore[union-attr]
                prediction=prediction,
                score=round(score, 4),
                score_type=score_type,
            )
        )

    spam_count = sum(1 for p in predictions if p.prediction == SPAM_CLASS)
    ham_count = len(predictions) - spam_count

    return PredictionResult(
        predictions=predictions,
        consensus={SPAM_CLASS: spam_count, HAM_CLASS: ham_count},
    )
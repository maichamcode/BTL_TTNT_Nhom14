"""Evaluator — tính 5 metric bắt buộc + confusion matrix + thời gian."""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
import time
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

SPAM_CLASS = "spam"
HAM_CLASS = "ham"


@dataclass
class EvaluationResult:
    """Kết quả đánh giá một model trên cùng X_test/y_test."""

    model_name: str
    display_name: str
    accuracy: float
    precision: float
    recall: float
    f1: float
    roc_auc: float | None
    training_time: float
    prediction_time: float
    prediction_time_per_sample_ms: float
    tn: int
    fp: int
    fn: int
    tp: int
    n_train_samples: int
    n_test_samples: int
    supports_roc_auc: bool
    trained_at: str = field(default="")

    def to_row(self) -> dict[str, object]:
        return {
            "model_name": self.model_name,
            "display_name": self.display_name,
            "accuracy": round(self.accuracy, 4),
            "precision": round(self.precision, 4),
            "recall": round(self.recall, 4),
            "f1": round(self.f1, 4),
            "roc_auc": round(self.roc_auc, 4) if self.roc_auc is not None else None,
            "training_time": round(self.training_time, 4),
            "prediction_time": round(self.prediction_time, 4),
            "prediction_time_per_sample_ms": round(self.prediction_time_per_sample_ms, 4),
            "tn": self.tn,
            "fp": self.fp,
            "fn": self.fn,
            "tp": self.tp,
            "n_train_samples": self.n_train_samples,
            "n_test_samples": self.n_test_samples,
            "supports_roc_auc": self.supports_roc_auc,
            "trained_at": self.trained_at,
        }


def _extract_scores(model: object, X: object, score_method: str, classes: list[str]) -> np.ndarray:
    """Lấy score 'spam' từ predict_proba hoặc decision_function."""
    if score_method == "predict_proba":
        probabilities = model.predict_proba(X)  # type: ignore[attr-defined]
        spam_index = classes.index(SPAM_CLASS)
        return np.asarray(probabilities)[:, spam_index]
    decision = model.decision_function(X)  # type: ignore[attr-defined]
    return np.asarray(decision)


def _to_string_list(values: object) -> list[str]:
    """Chuyển Series hoặc list thành list[str] (tương thích cả hai)."""
    if hasattr(values, "astype"):
        return values.astype(str).tolist()  # type: ignore[union-attr]
    return [str(value) for value in values]


def evaluate_model(
    model: object,
    X_test_vec: object,
    y_test: object,
    score_method: str,
    display_name: str,
    model_name: str,
    training_time: float,
    n_train_samples: int,
    score_supported: bool,
    trained_at: str,
) -> EvaluationResult:
    """Đánh giá một model đã fit trên X_test/y_test (đo cả prediction time)."""
    y_true = _to_string_list(y_test)
    classes = list(model.classes_)  # type: ignore[attr-defined]

    start = time.perf_counter()
    y_pred = model.predict(X_test_vec)  # type: ignore[attr-defined]
    prediction_time = time.perf_counter() - start

    labels = [HAM_CLASS, SPAM_CLASS]
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=labels).ravel()

    accuracy = float(accuracy_score(y_true, y_pred))
    precision = float(precision_score(y_true, y_pred, labels=labels, pos_label=SPAM_CLASS, zero_division=0))
    recall = float(recall_score(y_true, y_pred, labels=labels, pos_label=SPAM_CLASS, zero_division=0))
    f1 = float(f1_score(y_true, y_pred, labels=labels, pos_label=SPAM_CLASS, zero_division=0))

    roc_auc: float | None = None
    supports_roc_auc = score_supported and len(set(y_true)) == 2
    if supports_roc_auc:
        try:
            scores = _extract_scores(model, X_test_vec, score_method, classes)
            roc_auc = float(roc_auc_score(y_true, scores, labels=labels))
        except Exception:  # model không cung cấp score phù hợp -> ghi rõ limitation
            supports_roc_auc = False

    n_test_samples = int(len(y_test))
    per_sample_ms = (prediction_time / n_test_samples) * 1000 if n_test_samples else 0.0

    return EvaluationResult(
        model_name=model_name,
        display_name=display_name,
        accuracy=accuracy,
        precision=precision,
        recall=recall,
        f1=f1,
        roc_auc=roc_auc,
        training_time=training_time,
        prediction_time=prediction_time,
        prediction_time_per_sample_ms=per_sample_ms,
        tn=int(tn),
        fp=int(fp),
        fn=int(fn),
        tp=int(tp),
        n_train_samples=n_train_samples,
        n_test_samples=n_test_samples,
        supports_roc_auc=supports_roc_auc,
        trained_at=trained_at,
    )
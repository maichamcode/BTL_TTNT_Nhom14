"""Training pipeline.

Luồng (chống data leakage — AGENTS.md #5):
    processed dataset
        -> split train/test (stratify, random_state=42)
        -> preprocessing deterministic (missing handling -> ... -> normalize)
        -> fit TF-IDF trên X_train
        -> transform X_train / X_test
        -> train từng model trên X_train_vec
        -> evaluate trên X_test_vec
        -> lưu artifact từng model + vectorizer + metrics

Không bao giờ fit TF-IDF trên toàn bộ dataset.
Preprocessing (stateless/deterministic) áp dụng GIỐNG HỆT lúc prediction.
Không bao giờ chuyển sparse thành dense một cách tùy tiện
(tiêu chí `supports_sparse=True` với mọi model trong registry).
"""
from __future__ import annotations

import time
from typing import Protocol

import pandas as pd

from app.core.logging import get_logger
from app.ml.evaluator import EvaluationResult, evaluate_model
from app.ml.preprocessing import preprocess_series
from app.ml.registry import MODEL_REGISTRY, get_model_spec
from app.ml.split import split_dataset
from app.ml.vectorizer import build_vectorizer
from app.services.model_store import ModelStore
from app.utils.errors import AppError

logger = get_logger(__name__)


class ProgressListener(Protocol):
    """Interface nhận thông báo tiến trình từ trainer."""

    def on_model_start(self, model_name: str) -> None: ...

    def on_model_complete(self, model: str, result: EvaluationResult) -> None: ...


def train_models(
    dataset: pd.DataFrame,
    text_column: str,
    label_column: str,
    selected_models: list[str],
    store: ModelStore,
    listener: ProgressListener | None = None,
) -> list[EvaluationResult]:
    """Train các model được chọn trên dataset đã validate.

    Args:
        dataset: CSV đã xử lý (đã có cột label chuẩn hóa).
        selected_models: danh sách tên internal model hợp lệ.

    Returns:
        Danh sách EvaluationResult theo thứ tự selected_models.
    """
    if dataset is None or dataset.empty:
        raise AppError("Không có dataset nào. Hãy upload CSV trước.")

    # 1) Split TRƯỚC — chống data leakage
    X_train, X_test, y_train, y_test = split_dataset(
        dataset, text_column, label_column
    )

    # 2) Preprocessing deterministic (missing handling -> ... -> normalize),
    #    áp dụng GIỐNG HỆT lúc prediction để tránh train/predict mismatch.
    X_train = preprocess_series(X_train)
    X_test = preprocess_series(X_test)

    # 3) Fit TF-IDF chỉ trên X_train
    vectorizer = build_vectorizer()
    X_train_vec = vectorizer.fit_transform(X_train)
    X_test_vec = vectorizer.transform(X_test)

    # 4) Huấn luyện từng model
    results: list[EvaluationResult] = []
    for name in selected_models:
        spec = get_model_spec(name)
        if spec is None:
            raise AppError(f"Model không tồn tại: {name}")

        if listener is not None:
            listener.on_model_start(name)

        logger.info("Training started | run=%s model=%s", "", name)
        model = spec.factory()
        start = time.perf_counter()
        try:
            model.fit(X_train_vec, y_train)
        except Exception as exc:
            logger.error("Training failed | model=%s error=%s", name, type(exc).__name__)
            raise AppError(
                f"Training model '{spec.display_name}' thất bại: {type(exc).__name__}: {exc}"
            ) from exc
        training_time = time.perf_counter() - start

        result = evaluate_model(
            model=model,
            X_test_vec=X_test_vec,
            y_test=y_test,
            score_method=spec.score_method,
            display_name=spec.display_name,
            model_name=name,
            training_time=training_time,
            n_train_samples=int(len(X_train)),
            score_supported=spec.supports_probability or spec.score_method == "decision_function",
            trained_at=store.now_iso(),
        )

        store.save_model(name, model)
        results.append(result)

        if listener is not None:
            listener.on_model_complete(name, result)

        logger.info(
            "Training completed | model=%s elapsed=%.3fs f1=%.4f",
            name,
            result.training_time,
            result.f1,
        )

    # 5) Lưu vectorizer + metrics sau khi hoàn tất
    store.save_vectorizer(vectorizer)
    rows = [result.to_row() for result in results]
    store.save_metrics(rows)

    return results
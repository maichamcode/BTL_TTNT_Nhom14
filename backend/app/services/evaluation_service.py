"""Evaluation service — đọc metrics đã lưu, chọn best model.

Best model xác định theo F1 (ưu tiên), hòa thì theo ROC-AUC.
Không bao giờ bịa giá trị: model không có score -> roc_auc=None -> UI hiện N/A.
"""
from __future__ import annotations

import math
from typing import Any

import pandas as pd

from app.ml.registry import MODEL_ORDER
from app.services.model_store import ModelStore
from app.utils.errors import AppError

_FLOAT_COLUMNS = (
    "accuracy",
    "precision",
    "recall",
    "f1",
    "roc_auc",
    "training_time",
    "prediction_time",
    "prediction_time_per_sample_ms",
)


class EvaluationService:
    """Tổng hợp kết quả đánh giá từ persistence layer."""

    def __init__(self, store: ModelStore) -> None:
        self.store = store

    def all_results(self) -> dict[str, Any]:
        """Trả toàn bộ metrics theo thứ tự MODEL_ORDER + best model."""
        frame = self.store.load_metrics()
        ordered: list[dict[str, Any]] = []
        records = frame.to_dict(orient="records")
        for name in MODEL_ORDER:
            for record in records:
                if record.get("model_name") == name:
                    ordered.append(self._normalize_row(record))
                    break

        best: dict[str, Any] | None = None
        scored = [row for row in ordered if row.get("f1") is not None]
        if scored:
            best_row = max(
                scored,
                key=lambda row: (
                    row["f1"] or 0.0,
                    row.get("roc_auc") if row.get("roc_auc") is not None else -1.0,
                ),
            )
            best = {
                "model_name": best_row["model_name"],
                "display_name": best_row["display_name"],
                "f1": best_row["f1"],
                "roc_auc": best_row.get("roc_auc"),
            }

        total_training_time = round(
            sum(float(row.get("training_time") or 0.0) for row in ordered), 4
        )
        return {
            "models": ordered,
            "best_model": best,
            "total_training_time": total_training_time,
        }

    def model_result(self, model_name: str) -> dict[str, Any]:
        """Trả metrics của một model cụ thể."""
        frame = self.store.load_metrics()
        match = frame[frame["model_name"] == model_name]
        if match.empty:
            raise AppError(f"Chưa có kết quả đánh giá cho model '{model_name}'", status_code=404)
        return self._normalize_row(match.iloc[0].to_dict())

    @staticmethod
    def _normalize_row(row: dict[str, Any]) -> dict[str, Any]:
        """Chuẩn hóa NaN về None (JSON-safe) và làm tròn số."""
        output: dict[str, Any] = {}
        for key, value in row.items():
            if isinstance(value, float):
                if math.isnan(value):
                    output[key] = None
                elif key in _FLOAT_COLUMNS:
                    output[key] = round(float(value), 4)
                else:
                    output[key] = value
            else:
                output[key] = value
        return output
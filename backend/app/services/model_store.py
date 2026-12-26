"""Persistence layer — lưu/đọc model, vectorizer, metrics, training run.

Tất cả đường dẫn đều nằm trong settings, không nhận đường dẫn từ frontend.
Load phải kiểm tra artifact tồn tại; trả None thay vì crash nếu thiếu.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from app.core.config import Settings, settings

METRIC_COLUMNS: list[str] = [
    "model_name",
    "display_name",
    "accuracy",
    "precision",
    "recall",
    "f1",
    "roc_auc",
    "training_time",
    "prediction_time",
    "prediction_time_per_sample_ms",
    "tn",
    "fp",
    "fn",
    "tp",
    "n_train_samples",
    "n_test_samples",
    "supports_roc_auc",
    "trained_at",
]


class ModelStore:
    """Quản lý thư mục artifacts và toàn bộ việc đọc/ghi file model.

    Artifacts được tổ chức theo AGENTS.md #17:
        artifacts/vectorizer.joblib
        artifacts/models/<model_name>.joblib
        artifacts/results/metrics.csv
        artifacts/results/training_run.json
    """

    def __init__(self, app_settings: Settings = settings) -> None:
        self.settings = app_settings

    # --- Đường dẫn ---
    @property
    def vectorizer_path(self) -> Path:
        return self.settings.artifacts_dir / self.settings.vectorizer_filename

    def model_path(self, name: str) -> Path:
        return self.settings.models_dir / f"{name}.joblib"

    @property
    def metrics_path(self) -> Path:
        return self.settings.results_dir / self.settings.metrics_filename

    @property
    def training_run_path(self) -> Path:
        return self.settings.results_dir / self.settings.training_run_filename

    @property
    def processed_dataset_path(self) -> Path:
        return self.settings.processed_dir / self.settings.processed_dataset_filename

    @property
    def dataset_record_path(self) -> Path:
        return self.settings.processed_dir / self.settings.dataset_record_filename

    # --- Tiện ích ---
    def ensure_directories(self) -> None:
        for directory in (
            self.settings.uploads_dir,
            self.settings.processed_dir,
            self.settings.artifacts_dir,
            self.settings.models_dir,
            self.settings.results_dir,
        ):
            directory.mkdir(parents=True, exist_ok=True)

    def now_iso(self) -> str:
        return datetime.now(timezone.utc).isoformat(timespec="seconds")

    # --- Vectorizer ---
    def save_vectorizer(self, vectorizer: Any) -> None:
        self.ensure_directories()
        joblib.dump(vectorizer, self.vectorizer_path)

    def load_vectorizer(self) -> Any | None:
        if not self.vectorizer_path.exists():
            return None
        return joblib.load(self.vectorizer_path)

    # --- Model ---
    def save_model(self, name: str, model: Any) -> None:
        self.ensure_directories()
        joblib.dump(model, self.model_path(name))

    def load_model(self, name: str) -> Any | None:
        path = self.model_path(name)
        if not path.exists():
            return None
        return joblib.load(path)

    def model_exists(self, name: str) -> bool:
        return self.model_path(name).exists()

    # --- Metrics ---
    def save_metrics(self, rows: list[dict[str, object]]) -> None:
        self.ensure_directories()
        frame = pd.DataFrame(rows, columns=METRIC_COLUMNS)
        frame.to_csv(self.metrics_path, index=False)

    def load_metrics(self) -> pd.DataFrame:
        if not self.metrics_path.exists():
            return pd.DataFrame(columns=METRIC_COLUMNS)
        frame = pd.read_csv(self.metrics_path)
        for column in METRIC_COLUMNS:
            if column not in frame.columns:
                frame[column] = None
        return frame[METRIC_COLUMNS]

    # --- Training run metadata ---
    def save_training_run(self, data: dict[str, Any]) -> None:
        self.ensure_directories()
        with self.training_run_path.open("w", encoding="utf-8") as handle:
            json.dump(data, handle, ensure_ascii=False, indent=2)

    def load_training_run(self) -> dict[str, Any] | None:
        if not self.training_run_path.exists():
            return None
        with self.training_run_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    # --- Dataset metadata ---
    def save_dataset_record(self, record: dict[str, Any]) -> None:
        self.ensure_directories()
        with self.dataset_record_path.open("w", encoding="utf-8") as handle:
            json.dump(record, handle, ensure_ascii=False, indent=2)

    def load_dataset_record(self) -> dict[str, Any] | None:
        if not self.dataset_record_path.exists():
            return None
        with self.dataset_record_path.open("r", encoding="utf-8") as handle:
            return json.load(handle)

    def save_processed_dataset(self, frame: pd.DataFrame) -> None:
        self.ensure_directories()
        frame.to_csv(self.processed_dataset_path, index=False)

    def load_processed_dataset(self) -> pd.DataFrame | None:
        if not self.processed_dataset_path.exists():
            return None
        return pd.read_csv(self.processed_dataset_path)

    def reset_all(self) -> dict[str, int]:
        """Xóa toàn bộ data người dùng đã upload + artifacts training.

        Xóa: dataset đã chuẩn hóa, dataset record, vectorizer,
        toàn bộ model joblib, metrics.csv, training_run.json.
        Không crash khi file chưa tồn tại; trả số file đã xóa.
        """
        removed = 0
        targets: list[Path] = [
            self.processed_dataset_path,
            self.dataset_record_path,
            self.vectorizer_path,
            self.metrics_path,
            self.training_run_path,
        ]
        if self.settings.models_dir.exists():
            targets.extend(sorted(self.settings.models_dir.glob("*.joblib")))
        for path in targets:
            try:
                if path.exists():
                    path.unlink()
                    removed += 1
            except OSError:
                continue
        self.ensure_directories()
        return {"removed_files": removed}
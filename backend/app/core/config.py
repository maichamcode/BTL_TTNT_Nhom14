"""Tập trung toàn bộ cấu hình của ứng dụng.

Không rải hyperparameter hay đường dẫn trong code;
mọi thứ có thể điều chỉnh đều nằm tại đây.
"""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[3]


@dataclass
class Settings:
    """Centralized configuration cho backend."""

    # --- Ứng dụng ---
    app_name: str = "Email Spam Classifier"
    app_version: str = "1.0.0"
    api_prefix: str = "/api"

    # --- Đường dẫn ---
    project_root: Path = PROJECT_ROOT
    uploads_dir: Path = PROJECT_ROOT / "data" / "uploads"
    processed_dir: Path = PROJECT_ROOT / "data" / "processed"
    artifacts_dir: Path = PROJECT_ROOT / "artifacts"
    models_dir: Path = PROJECT_ROOT / "artifacts" / "models"
    results_dir: Path = PROJECT_ROOT / "artifacts" / "results"

    # --- Upload ---
    max_upload_bytes: int = 50 * 1024 * 1024  # 50 MB
    allowed_upload_extensions: tuple[str, ...] = (".csv",)

    # --- Tên file persistence ---
    processed_dataset_filename: str = "dataset.csv"
    dataset_record_filename: str = "dataset.json"
    vectorizer_filename: str = "vectorizer.joblib"
    metrics_filename: str = "metrics.csv"
    training_run_filename: str = "training_run.json"

    # --- Train/test split ---
    test_size: float = 0.2
    random_state: int = 42

    # --- TF-IDF ---
    tfidf_max_features: int = 50000
    tfidf_ngram_range: tuple[int, int] = (1, 2)
    tfidf_min_df: int = 2
    tfidf_sublinear_tf: bool = True

    # --- Text preprocessing ---
    lowercase: bool = True
    remove_html: bool = True
    normalize_url: bool = True
    normalize_email: bool = True
    missing_text_fill: str = ""

    # --- Label ---
    spam_label_values: tuple[str, ...] = ("spam", "1", "true", "yes", "positive")
    ham_label_values: tuple[str, ...] = ("ham", "0", "false", "no", "negative")

    # --- Auto-detect cột ---
    text_column_candidates: tuple[str, ...] = (
        "text",
        "email",
        "content",
        "message",
        "body",
        "sentence",
        "mail",
        "comment",
    )
    label_column_candidates: tuple[str, ...] = (
        "label",
        "class",
        "target",
        "spam",
        "category",
        "type",
        "is_spam",
        "class_label",
    )
    subject_column_candidates: tuple[str, ...] = (
        "subject",
        "title",
        "subject_line",
        "email_subject",
    )

    # --- Ghép subject vào nội dung (tùy chọn) ---
    combined_text_column_name: str = "combined_text"
    combined_text_separator: str = " "

    # --- Preview ---
    preview_rows: int = 5
    preview_text_max_chars: int = 120

    # --- CORS ---
    cors_origins: tuple[str, ...] = (
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
    )


settings = Settings()
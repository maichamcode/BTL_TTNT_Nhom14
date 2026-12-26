"""Xây dựng TF-IDF vectorizer từ cấu hình tập trung."""
from __future__ import annotations

from typing import Any

from sklearn.feature_extraction.text import TfidfVectorizer

from app.core.config import settings


def build_vectorizer() -> TfidfVectorizer:
    """Tạo TfidfVectorizer theo các hyperparameter trong settings."""
    return TfidfVectorizer(
        max_features=settings.tfidf_max_features,
        ngram_range=settings.tfidf_ngram_range,
        min_df=settings.tfidf_min_df,
        sublinear_tf=settings.tfidf_sublinear_tf,
    )


def vectorizer_params() -> dict[str, Any]:
    """Trả tham số vectorizer (cho UI/meta nếu cần)."""
    return {
        "max_features": settings.tfidf_max_features,
        "ngram_range": list(settings.tfidf_ngram_range),
        "min_df": settings.tfidf_min_df,
        "sublinear_tf": settings.tfidf_sublinear_tf,
    }
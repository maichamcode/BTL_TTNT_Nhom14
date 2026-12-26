"""Regression — preprocessing trong training + xử lý missing text (NaN).

Bug gốc: `train_models` fit TF-IDF trên text THÔ (chưa preprocessing) nên
- gặp `np.nan` -> sklearn báo "np.nan is an invalid document ...";
- train/predict mismatch (predict có preprocessing, train thì không).
"""
from __future__ import annotations

import pandas as pd

from app.ml.preprocessing import count_non_empty, preprocess_text
from app.ml.trainer import train_models


def test_nan_treated_as_missing() -> None:
    assert preprocess_text(float("nan")) == ""
    assert preprocess_text(pd.NA) == ""
    assert preprocess_text(None) == ""


def test_count_non_empty_ignores_nan_and_blank() -> None:
    series = pd.Series(["a", None, float("nan"), "   ", "b"])
    assert count_non_empty(series) == 2


def test_training_with_missing_text_does_not_crash(store) -> None:
    texts: list[object] = [
        None if i % 3 == 0 else f"win free prize number {i} click now"
        for i in range(20)
    ] + [f"meeting notes for project {i} please review" for i in range(20)]
    frame = pd.DataFrame({"text": texts, "label": ["spam"] * 20 + ["ham"] * 20})

    results = train_models(frame, "text", "label", ["multinomial_nb"], store)

    assert len(results) == 1
    assert results[0].f1 is not None


def test_training_applies_preprocessing_to_vocabulary(store) -> None:
    """Cột text thô có URL/HTML phải được preprocessing trước khi vào TF-IDF."""
    texts = [
        f"<b>visit</b> http://spam.example/{i} WIN FREE prize" for i in range(15)
    ] + [f"meeting notes {i} see http://wiki.internal/{i} report" for i in range(15)]
    frame = pd.DataFrame({"text": texts, "label": ["spam"] * 15 + ["ham"] * 15})

    train_models(frame, "text", "label", ["multinomial_nb"], store)

    vocabulary = set(store.load_vectorizer().get_feature_names_out())  # type: ignore[union-attr]
    # URL được thay bằng marker <url>; tokenizer tách thành token "url" (bỏ < >),
    # và KHÔNG còn phần thô của URL gốc.
    assert "url" in vocabulary
    assert not any("http" in token for token in vocabulary)
    assert not any("example" in token or "internal" in token for token in vocabulary)
    assert all(token == token.lower() for token in vocabulary)

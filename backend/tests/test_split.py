"""Test 4 — Train/test split (AGENTS.md #5, #22)."""
from __future__ import annotations

import pandas as pd

from app.core.config import settings
from app.ml.split import split_dataset
from tests.conftest import make_small_dataset


def test_split_sizes_and_shapes() -> None:
    df = make_small_dataset(n_spam=20, n_ham=80)
    X_train, X_test, y_train, y_test = split_dataset(df, "text", "label")
    assert len(X_train) == round(len(df) * (1 - settings.test_size))
    assert len(X_test) == round(len(df) * settings.test_size)
    assert len(X_train) == len(y_train)
    assert len(X_test) == len(y_test)


def test_split_is_stratified() -> None:
    df = make_small_dataset(n_spam=20, n_ham=80)
    _, _, y_train, y_test = split_dataset(df, "text", "label")
    train_spam_ratio = (y_train == "spam").mean()
    test_spam_ratio = (y_test == "spam").mean()
    # stratify=y giữ tỷ lệ lớp giữa train/test (sai số nhỏ do làm tròn)
    assert abs(train_spam_ratio - test_spam_ratio) < 0.05


def test_split_reproducible_with_random_state_42() -> None:
    df = make_small_dataset(n_spam=20, n_ham=20)
    split_a = split_dataset(df, "text", "label", random_state=42)
    split_b = split_dataset(df, "text", "label", random_state=42)
    for series_a, series_b in zip(split_a, split_b):
        assert series_a.tolist() == series_b.tolist()


def test_split_returns_original_indices() -> None:
    df = make_small_dataset()
    df = df.reset_index()
    _, X_test, _, _ = split_dataset(df, "text", "label")
    assert isinstance(X_test, pd.Series)
    assert list(X_test.index) == X_test.index.tolist()
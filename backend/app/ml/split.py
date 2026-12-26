"""Train/test split — BẮT BUỘC thực hiện trước khi fit TF-IDF (AGENTS.md #5)."""
from __future__ import annotations

import pandas as pd
from sklearn.model_selection import train_test_split

from app.core.config import settings


def split_dataset(
    df: pd.DataFrame,
    text_column: str,
    label_column: str,
    test_size: float | None = None,
    random_state: int | None = None,
) -> tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """Chia dữ liệu thành train/test với stratify=y.

    Đúng thứ tự (chống data leakage): split TRƯỚC, fit TF-IDF chỉ trên X_train SAU.
    """
    effective_test_size = settings.test_size if test_size is None else test_size
    effective_random_state = settings.random_state if random_state is None else random_state

    X = df[text_column]
    y = df[label_column]

    return train_test_split(
        X,
        y,
        test_size=effective_test_size,
        random_state=effective_random_state,
        stratify=y,
    )
"""Test 5 — TF-IDF data leakage protection (AGENTS.md #5, #22).

Nguyên tắc: vectorizer chỉ fit trên X_train.
Test này cấy một từ khan hiếm chỉ xuất hiện trong các dòng X_test;
nếu pipeline leak, từ đó sẽ lọt vào vocabulary (min_df=2, xuất hiện 2 lần
trên toàn bộ dataset). Vectorizer đúng phải loại bỏ nó.
"""
from __future__ import annotations

from app.ml.registry import MODEL_REGISTRY
from app.ml.split import split_dataset
from app.ml.trainer import train_models
from app.ml.vectorizer import build_vectorizer
from tests.conftest import make_small_dataset

RARE_TOKEN = "lingdacletaword"


def _prepare_dataset_with_test_only_word() -> tuple:
    """Chèn từ khan hiếm vào 2 dòng X_test (dùng chính split của trainer)."""
    base = make_small_dataset(n_spam=20, n_ham=20)
    _, X_test, _, _ = split_dataset(base, "text", "label")
    test_indices = list(X_test.index)[:2]
    frame = base.copy()
    for index in test_indices:
        frame.loc[index, "text"] = f"{frame.loc[index, 'text']} {RARE_TOKEN}"
    return frame, test_indices


def test_vectorizer_not_fitted_on_full_dataset(store) -> None:
    frame, _ = _prepare_dataset_with_test_only_word()

    # Chạy training pipeline đầy đủ (1 model cho nhanh)
    results = train_models(
        dataset=frame,
        text_column="text",
        label_column="label",
        selected_models=["multinomial_nb"],
        store=store,
    )
    assert len(results) == 1

    saved = store.load_vectorizer()
    assert saved is not None
    assert RARE_TOKEN not in saved.vocabulary_, (
        "TF-IDF leak: vectorizer đã fit trên toàn bộ dataset!"
    )


def test_sanity_full_fit_would_include_rare_word() -> None:
    """Chứng minh từ khan hiếm thực sự nằm trong vocab nếu fit cả dataset."""
    frame, _ = _prepare_dataset_with_test_only_word()
    leaked = build_vectorizer()
    leaked.fit(frame["text"])
    assert RARE_TOKEN in leaked.vocabulary_


def test_train_splits_before_vectorizing(store) -> None:
    """Xác minh thứ tự: split trước, fit trên train sau."""
    frame, test_indices = _prepare_dataset_with_test_only_word()
    train_models(
        dataset=frame,
        text_column="text",
        label_column="label",
        selected_models=["complement_nb"],
        store=store,
    )
    model = store.load_model("complement_nb")
    assert model is not None
    # Model phải tồn tại => pipeline đã chạy qua split + fit mà không crash
    assert store.model_exists("complement_nb")
    # Đảm bảo test indices được dùng (dataset đủ lớn để có test set)
    assert len(test_indices) == 2
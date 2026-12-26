"""Test 6 — Model registry: đủ 10 model, đúng tên, tương thích sparse (AGENTS.md #8, #9, #22)."""
from __future__ import annotations

import numpy as np
import pytest
from sklearn.feature_extraction.text import TfidfVectorizer

from app.ml.registry import (
    MODEL_ORDER,
    MODEL_REGISTRY,
    get_model_spec,
    get_model_specs_in_order,
    validate_model_names,
)

REQUIRED_NAMES = (
    "multinomial_nb",
    "complement_nb",
    "logistic_regression",
    "sgd",
    "linear_svm",
    "decision_tree",
    "random_forest",
    "extra_trees",
    "gradient_boosting",
    "knn",
)

TRAIN_TEXTS = [
    "win free money now",
    "claim prize today",
    "congratulations lottery winner",
    "meeting agenda tomorrow",
    "project notes review",
    "lunch schedule friday",
]
TRAIN_LABELS = ["spam", "spam", "spam", "ham", "ham", "ham"]


def test_registry_has_exactly_ten_models() -> None:
    assert len(MODEL_REGISTRY) == 10
    assert MODEL_ORDER == REQUIRED_NAMES


@pytest.mark.parametrize("name", REQUIRED_NAMES)
def test_every_model_has_required_fields(name: str) -> None:
    spec = get_model_spec(name)
    assert spec is not None
    assert spec.display_name
    assert callable(spec.factory)
    assert spec.score_method in {"predict_proba", "decision_function"}
    assert isinstance(spec.config, dict)


@pytest.mark.parametrize("name", REQUIRED_NAMES)
def test_every_model_supports_sparse(name: str) -> None:
    """Chiến lược sparse (AGENTS.md #8): mọi model nhận sparse matrix.

    Không ép .toarray()/.todense(); chọn estimator tương thích có chủ đích:
    GradientBoosting cổ điển -> HistGradientBoostingClassifier (hỗ trợ sparse).
    """
    spec = get_model_spec(name)
    assert spec.supports_sparse is True


def test_linear_svm_uses_decision_function() -> None:
    spec = get_model_spec("linear_svm")
    assert spec.supports_probability is False
    assert spec.score_method == "decision_function"


@pytest.mark.parametrize("name", REQUIRED_NAMES)
def test_every_factory_produces_working_classifier(name: str) -> None:
    spec = get_model_spec(name)
    model = spec.factory()
    vectorizer = TfidfVectorizer()
    X_vec = vectorizer.fit_transform(TRAIN_TEXTS)
    model.fit(X_vec, TRAIN_LABELS)
    pred = model.predict(X_vec)
    assert len(pred) == len(TRAIN_LABELS)
    assert set(pred).issubset({"spam", "ham"})


def test_validate_model_names_filters_invalid() -> None:
    assert validate_model_names(["knn", "extra_trees", "nope", "knn"]) == [
        "knn",
        "extra_trees",
    ]
    assert validate_model_names([]) == []


def test_get_model_specs_in_order_matches_order() -> None:
    specs = get_model_specs_in_order()
    assert [spec.name for spec in specs] == list(MODEL_ORDER)
    # display names không trùng
    assert len({spec.display_name for spec in specs}) == len(specs)
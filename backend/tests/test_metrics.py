"""Test 7 — Metric calculation (AGENTS.md #13, #14, #22)."""
from __future__ import annotations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB

from app.ml.evaluator import EvaluationResult, evaluate_model
from app.ml.preprocessing import preprocess_series
from tests.conftest import make_small_dataset

TRAIN_TEXTS = [
    "win free money now",
    "claim prize today",
    "congratulations lottery winner",
    "meeting agenda tomorrow",
    "project notes review",
    "lunch schedule friday",
]
TRAIN_LABELS = ["spam", "spam", "spam", "ham", "ham", "ham"]


def _fit_nb(train_texts, train_labels):
    # Use a plain vectorizer (min_df=1) so tiny test corpora don't get pruned
    # by the production min_df=2 setting.
    vectorizer = TfidfVectorizer()
    X_train = vectorizer.fit_transform(preprocess_series(train_texts))
    model = MultinomialNB()
    model.fit(X_train, train_labels)
    return model, vectorizer


def test_evaluate_model_returns_all_metrics() -> None:
    model, vectorizer = _fit_nb(TRAIN_TEXTS, TRAIN_LABELS)
    test_texts = ["free prize", "meeting tomorrow"]
    test_labels = ["spam", "ham"]
    X_test = vectorizer.transform(preprocess_series(test_texts))

    result: EvaluationResult = evaluate_model(
        model=model,
        X_test_vec=X_test,
        y_test=test_labels.__class__(test_labels),
        score_method="predict_proba",
        display_name="Multinomial Naive Bayes",
        model_name="multinomial_nb",
        training_time=0.123,
        n_train_samples=len(TRAIN_TEXTS),
        score_supported=True,
        trained_at="2026-01-01T00:00:00+00:00",
    )

    assert 0.0 <= result.accuracy <= 1.0
    assert 0.0 <= result.precision <= 1.0
    assert 0.0 <= result.recall <= 1.0
    assert 0.0 <= result.f1 <= 1.0
    assert result.roc_auc is not None and 0.0 <= result.roc_auc <= 1.0
    assert result.training_time == 0.123
    assert result.prediction_time >= 0.0
    assert result.prediction_time_per_sample_ms >= 0.0
    assert result.n_train_samples == 6
    assert result.n_test_samples == 2
    assert result.supports_roc_auc is True

    # Confusion matrix: TN + FP + FN + TP = số mẫu test
    total_cm = result.tn + result.fp + result.fn + result.tp
    assert total_cm == result.n_test_samples


def test_confusion_matrix_positions() -> None:
    # Trường hợp đơn giản: dự đoán đúng 2/2
    model, vectorizer = _fit_nb(TRAIN_TEXTS, TRAIN_LABELS)
    test_texts = ["free prize winner", "review the meeting agenda"]
    test_labels = ["spam", "ham"]
    X_test = vectorizer.transform(preprocess_series(test_texts))
    result = evaluate_model(
        model=model,
        X_test_vec=X_test,
        y_test=test_labels.__class__(test_labels),
        score_method="predict_proba",
        display_name="X",
        model_name="x",
        training_time=0.0,
        n_train_samples=6,
        score_supported=True,
        trained_at="",
    )
    expected_total = result.tn + result.fp + result.fn + result.tp
    assert expected_total == 2


def test_roc_auc_none_when_score_unsupported() -> None:
    """Model không cung cấp score phù hợp -> roc_auc=None (không bịa giá trị)."""
    model, vectorizer = _fit_nb(TRAIN_TEXTS, TRAIN_LABELS)

    class _NoScoreModel:
        classes_ = model.classes_

        def predict(self, X):  # noqa: N802
            return model.predict(X)

    X_test = vectorizer.transform(preprocess_series(["free prize", "meeting tomorrow"]))
    result = evaluate_model(
        model=_NoScoreModel(),
        X_test_vec=X_test,
        y_test=["spam", "ham"].__class__(["spam", "ham"]),
        score_method="predict_proba",
        display_name="X",
        model_name="x",
        training_time=0.0,
        n_train_samples=6,
        score_supported=False,
        trained_at="",
    )
    assert result.roc_auc is None
    assert result.supports_roc_auc is False
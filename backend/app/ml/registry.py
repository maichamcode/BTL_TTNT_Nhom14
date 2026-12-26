"""Model registry — nguồn duy nhất khai báo 10 thuật toán.

Mỗi model có:
- name: tên internal ổn định (dùng cho artifact/API)
- display_name: tên hiển thị cho UI
- factory: hàm tạo estimator (lazy import, không nạp sklearn khi import module)
- supports_probability: có predict_proba hay không
- supports_sparse: có nhận sparse matrix hay không
- score_method: "predict_proba" | "decision_function" (dùng cho ROC-AUC)
- config: hyperparameter minh bạch
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable

# --- Tên internal cố định (AGENTS.md #8) ---
MODEL_ORDER: tuple[str, ...] = (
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

_RANDOM_STATE = 42


# --- Factories (lazy import để giữ import-time nhẹ) ---

def _multinomial_nb_factory() -> Any:
    from sklearn.naive_bayes import MultinomialNB

    return MultinomialNB(alpha=1.0)


def _complement_nb_factory() -> Any:
    from sklearn.naive_bayes import ComplementNB

    return ComplementNB(alpha=1.0)


def _logistic_regression_factory() -> Any:
    from sklearn.linear_model import LogisticRegression

    return LogisticRegression(max_iter=2000, random_state=_RANDOM_STATE)


def _sgd_factory() -> Any:
    from sklearn.linear_model import SGDClassifier

    return SGDClassifier(loss="log_loss", max_iter=2000, random_state=_RANDOM_STATE)


def _linear_svm_factory() -> Any:
    from sklearn.svm import LinearSVC

    return LinearSVC(random_state=_RANDOM_STATE, max_iter=5000)


def _decision_tree_factory() -> Any:
    from sklearn.tree import DecisionTreeClassifier

    return DecisionTreeClassifier(random_state=_RANDOM_STATE)


def _random_forest_factory() -> Any:
    from sklearn.ensemble import RandomForestClassifier

    return RandomForestClassifier(n_estimators=100, n_jobs=-1, random_state=_RANDOM_STATE)


def _extra_trees_factory() -> Any:
    from sklearn.ensemble import ExtraTreesClassifier

    return ExtraTreesClassifier(n_estimators=100, n_jobs=-1, random_state=_RANDOM_STATE)


def _gradient_boosting_factory() -> Any:
    """Gradient Boosting với giảm chiều có kiểm soát.

    HistGradientBoostingClassifier (sklearn >=1.6) yêu cầu input DENSE.
    Để giữ pipeline sparse (AGENTS.md #8), ta giảm chiều bằng TruncatedSVD
    (nhận sparse) xuống tối đa 300 thành phần rồi mới đưa vào HistGB.
    Không bao giờ gọi .toarray() trên toàn bộ sparse matrix.

    early_stopping=False: ta đã tự chia train/test riêng; HistGB tự tách thêm
    validation bên trong sẽ làm split nội bộ dễ fail trên dataset nhỏ và lãng
    phí dữ liệu train. Việc đánh giá vẫn dựa trên X_test giữ nguyên.
    """
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.pipeline import Pipeline

    return Pipeline(
        [
            ("svd", _AdaptiveTruncatedSVD(max_components=300)),
            (
                "clf",
                HistGradientBoostingClassifier(
                    max_iter=200,
                    early_stopping=False,
                    min_samples_leaf=5,
                    random_state=_RANDOM_STATE,
                ),
            ),
        ]
    )


class _AdaptiveTruncatedSVD:
    """TruncatedSVD với n_components tự co theo số feature thực tế.

    TruncatedSVD(n_components=k) lỗi khi k > n_features; adapter này chọn
    n_components = min(max_components, n_features - 1) tại thời điểm fit,
    nên pipeline chạy được với cả dataset rất nhỏ lẫn dataset lớn.
    Tuân thủ sklearn transformer API để dùng trong Pipeline.
    """

    def __init__(self, max_components: int = 300, random_state: int = 42) -> None:
        self.max_components = max_components
        self.random_state = random_state
        self._svd: Any = None

    def fit(self, X: Any, y: Any = None) -> "_AdaptiveTruncatedSVD":
        from sklearn.decomposition import TruncatedSVD

        n_components = min(self.max_components, max(1, X.shape[1] - 1))
        self._svd = TruncatedSVD(
            n_components=n_components, random_state=self.random_state
        )
        self._svd.fit(X, y)
        return self

    def transform(self, X: Any) -> Any:
        return self._svd.transform(X)

    def fit_transform(self, X: Any, y: Any = None) -> Any:
        self.fit(X, y)
        return self._svd.transform(X)


def _knn_factory() -> Any:
    from sklearn.neighbors import KNeighborsClassifier

    return KNeighborsClassifier(n_neighbors=5, n_jobs=-1)


@dataclass(frozen=True)
class ModelSpec:
    """Khai báo một model trong registry."""

    name: str
    display_name: str
    factory: Callable[[], Any]
    supports_probability: bool
    supports_sparse: bool
    score_method: str = "predict_proba"
    config: dict[str, Any] = None  # type: ignore[assignment]


def _build_registry() -> dict[str, ModelSpec]:
    specs: list[ModelSpec] = [
        ModelSpec(
            name="multinomial_nb",
            display_name="Multinomial Naive Bayes",
            factory=_multinomial_nb_factory,
            supports_probability=True,
            supports_sparse=True,
            config={"alpha": 1.0},
        ),
        ModelSpec(
            name="complement_nb",
            display_name="Complement Naive Bayes",
            factory=_complement_nb_factory,
            supports_probability=True,
            supports_sparse=True,
            config={"alpha": 1.0},
        ),
        ModelSpec(
            name="logistic_regression",
            display_name="Logistic Regression",
            factory=_logistic_regression_factory,
            supports_probability=True,
            supports_sparse=True,
            config={"max_iter": 2000},
        ),
        ModelSpec(
            name="sgd",
            display_name="SGD Classifier (log loss)",
            factory=_sgd_factory,
            supports_probability=True,
            supports_sparse=True,
            config={"loss": "log_loss", "max_iter": 2000},
        ),
        ModelSpec(
            name="linear_svm",
            display_name="Linear SVM",
            factory=_linear_svm_factory,
            supports_probability=False,
            supports_sparse=True,
            score_method="decision_function",
            config={"max_iter": 5000},
        ),
        ModelSpec(
            name="decision_tree",
            display_name="Decision Tree",
            factory=_decision_tree_factory,
            supports_probability=True,
            supports_sparse=True,
            config={"random_state": _RANDOM_STATE},
        ),
        ModelSpec(
            name="random_forest",
            display_name="Random Forest",
            factory=_random_forest_factory,
            supports_probability=True,
            supports_sparse=True,
            config={"n_estimators": 100, "n_jobs": -1},
        ),
        ModelSpec(
            name="extra_trees",
            display_name="Extra Trees",
            factory=_extra_trees_factory,
            supports_probability=True,
            supports_sparse=True,
            config={"n_estimators": 100, "n_jobs": -1},
        ),
        ModelSpec(
            name="gradient_boosting",
            display_name="Gradient Boosting (Hist)",
            factory=_gradient_boosting_factory,
            supports_probability=True,
            supports_sparse=True,
            config={
                "svd_max_components": 300,
                "max_iter": 200,
                "early_stopping": False,
                "min_samples_leaf": 5,
            },
        ),
        ModelSpec(
            name="knn",
            display_name="K-Nearest Neighbors",
            factory=_knn_factory,
            supports_probability=True,
            supports_sparse=True,
            config={"n_neighbors": 5, "n_jobs": -1},
        ),
    ]
    return {spec.name: spec for spec in specs}


MODEL_REGISTRY: dict[str, ModelSpec] = _build_registry()


def get_model_specs_in_order() -> list[ModelSpec]:
    """Trả spec của 10 model theo MODEL_ORDER."""
    return [MODEL_REGISTRY[name] for name in MODEL_ORDER]


def get_model_spec(name: str) -> ModelSpec | None:
    """Trả spec theo tên internal, None nếu không tồn tại."""
    return MODEL_REGISTRY.get(name)


def validate_model_names(names: list[str]) -> list[str]:
    """Lọc các tên model hợp lệ (giữ thứ tự, bỏ trùng)."""
    seen: set[str] = set()
    valid: list[str] = []
    for name in names:
        if name in MODEL_REGISTRY and name not in seen:
            seen.add(name)
            valid.append(name)
    return valid
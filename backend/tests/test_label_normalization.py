"""Test 2 — Label normalization (AGENTS.md #22)."""
from __future__ import annotations

import pytest

from app.utils.label_utils import normalize_label, normalize_label_series


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        ("spam", "spam"),
        ("SPAM", "spam"),
        (" Spam ", "spam"),
        ("1", "spam"),
        ("1.0", "spam"),
        ("true", "spam"),
        ("True", "spam"),
        ("yes", "spam"),
        ("positive", "spam"),
        ("ham", "ham"),
        ("HAM", "ham"),
        ("0", "ham"),
        ("0.0", "ham"),
        ("false", "ham"),
        ("no", "ham"),
        ("negative", "ham"),
    ],
)
def test_normalize_label_accepts_variants(value: object, expected: str) -> None:
    assert normalize_label(value) == expected


@pytest.mark.parametrize("bad", ["banana", "spammy", "", "2", "-1"])
def test_normalize_label_rejects_invalid(bad: object) -> None:
    with pytest.raises(ValueError):
        normalize_label(bad)


def test_normalize_label_series_reports_invalid() -> None:
    normalized, invalid = normalize_label_series(["spam", "ham", "oops"])
    assert normalized == ["spam", "ham"]
    assert invalid == ["oops"]
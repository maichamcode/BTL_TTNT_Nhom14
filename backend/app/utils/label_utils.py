"""Chuẩn hóa nhãn spam/ham.

Chấp nhận nhiều dạng giá trị (text lẫn số) nhưng luôn quy về hai nhãn:
- "spam"
- "ham"
"""
from __future__ import annotations

from app.core.config import settings


def normalize_label(value: object) -> str:
    """Chuẩn hóa một giá trị nhãn về "spam" hoặc "ham".

    Raises:
        ValueError: nếu giá trị không khớp bất kỳ nhãn hợp lệ nào.
    """
    raw = str(value).strip().lower()

    # Nhãn dạng số: 1 / 0 (hoặc 1.0 / 0.0 từ pandas)
    try:
        numeric = float(raw)
    except ValueError:
        numeric = None
    if numeric == 1.0:
        return "spam"
    if numeric == 0.0:
        return "ham"

    if raw in settings.spam_label_values:
        return "spam"
    if raw in settings.ham_label_values:
        return "ham"

    raise ValueError(f"Nhãn không hợp lệ: {value!r}")


def normalize_label_series(values: "object") -> "object":
    """Chuẩn hóa cả cột nhãn; trả (series đã chuẩn hóa, các giá trị lỗi).

    Returns:
        (normalized_series, invalid_values_list)
    """
    invalid: list[str] = []
    normalized: list[str] = []
    for value in values:
        try:
            normalized.append(normalize_label(value))
        except ValueError as exc:
            invalid.append(str(value))
    return normalized, invalid
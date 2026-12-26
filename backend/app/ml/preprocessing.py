"""Text preprocessing deterministic cho email.

Pipeline (AGENTS.md #6):
    missing handling -> string conversion -> lowercase -> remove HTML
    -> normalize URL -> normalize email -> normalize whitespace

Lưu ý: URL / số / ký hiệu tiền tệ / email address KHÔNG bị xóa bừa bãi
vì chúng có thể là tín hiệu spam. URL/email được thay bằng token chuẩn
(<url>, <email>) để giữ tín hiệu "có URL / có địa chỉ email" mà giảm
độ thưa của từ vựng.
"""
from __future__ import annotations

import re

import pandas as pd

from app.core.config import settings

_HTML_TAG_RE = re.compile(r"<[^>]+>")
_URL_RE = re.compile(r"(?:https?://|www\.)\S+", re.IGNORECASE)
_EMAIL_RE = re.compile(r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}", re.IGNORECASE)
_WHITESPACE_RE = re.compile(r"\s+")

URL_TOKEN = "<url>"
EMAIL_TOKEN = "<email>"


def _is_missing(value: object) -> bool:
    """True nếu value là None/NaN/NA (an toàn với mọi kiểu dữ liệu)."""
    if value is None:
        return True
    try:
        return bool(pd.isna(value))
    except (TypeError, ValueError):
        return False


def preprocess_text(text: object) -> str:
    """Tiền xử lý deterministic cho một chuỗi text duy nhất.

    None / NaN / NA đều được coi là missing → trả về `missing_text_fill`.
    """
    if _is_missing(text):
        return settings.missing_text_fill

    value = str(text)

    if settings.lowercase:
        value = value.lower()

    if settings.remove_html:
        value = _HTML_TAG_RE.sub(" ", value)

    if settings.normalize_url:
        value = _URL_RE.sub(URL_TOKEN, value)

    if settings.normalize_email:
        value = _EMAIL_RE.sub(EMAIL_TOKEN, value)

    value = _WHITESPACE_RE.sub(" ", value).strip()
    return value


def preprocess_series(series: object) -> pd.Series:
    """Áp dụng preprocessing lên một collection text (Series hoặc list)."""
    values = series if isinstance(series, pd.Series) else pd.Series(series)
    return values.map(preprocess_text)


def count_non_empty(series: pd.Series) -> int:
    """Đếm số ô text không rỗng/không missing (sau strip)."""
    values = pd.Series(series)
    stripped = values.astype(str).str.strip()
    return int((stripped.ne("") & ~values.isna()).sum())
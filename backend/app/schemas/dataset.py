"""Schemas cho Dataset API."""
from __future__ import annotations

from pydantic import BaseModel


class DatasetSummary(BaseModel):
    filename: str
    text_column: str
    label_column: str
    subject_column: str | None = None
    total_rows: int
    spam_count: int
    ham_count: int
    columns: list[str]
    preview: list[dict[str, str]]
    processed_at: str
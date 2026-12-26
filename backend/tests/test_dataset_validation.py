"""Test 1 — CSV validation (AGENTS.md #22)."""
from __future__ import annotations

import pandas as pd
import pytest

from app.utils.errors import AppError
from tests.conftest import csv_bytes, make_small_dataset


def test_upload_valid_csv(dataset_service) -> None:
    summary = dataset_service.upload("emails.csv", csv_bytes(make_small_dataset()))
    assert summary["total_rows"] == 30
    assert summary["spam_count"] == 15
    assert summary["ham_count"] == 15
    assert summary["text_column"] == "text"
    assert summary["label_column"] == "label"
    assert len(summary["preview"]) > 0


def test_upload_detects_arbitrary_columns(dataset_service) -> None:
    frame = pd.DataFrame(
        {
            "subject": ["win free money", "meeting tomorrow", "prize now", "notes"],
            "is_spam": ["yes", "no", "true", "false"],
        }
    )
    summary = dataset_service.upload("other.csv", csv_bytes(frame))
    assert summary["text_column"] == "subject"
    assert summary["label_column"] == "is_spam"


def test_upload_rejects_non_csv(dataset_service) -> None:
    with pytest.raises(AppError, match="CSV"):
        dataset_service.upload("data.txt", b"a,b\n1,2")


def test_upload_rejects_empty_csv(dataset_service) -> None:
    with pytest.raises(AppError, match="rỗng"):
        dataset_service.upload("empty.csv", b"")


def test_upload_rejects_missing_text_column(dataset_service) -> None:
    frame = pd.DataFrame({"label": ["spam", "ham"]})
    with pytest.raises(AppError, match="cột text"):
        dataset_service.upload("bad.csv", csv_bytes(frame))


def test_upload_rejects_invalid_labels(dataset_service) -> None:
    frame = pd.DataFrame({"text": ["a", "b", "c"], "label": ["spam", "ham", "mystery"]})
    with pytest.raises(AppError, match="Label không hợp lệ"):
        dataset_service.upload("lab.csv", csv_bytes(frame))


def test_upload_rejects_single_class(dataset_service) -> None:
    frame = pd.DataFrame({"text": ["a", "b", "c"], "label": ["spam", "spam", "spam"]})
    with pytest.raises(AppError, match="cả hai nhãn"):
        dataset_service.upload("single.csv", csv_bytes(frame))


def test_upload_rejects_all_empty_text(dataset_service) -> None:
    frame = pd.DataFrame({"text": ["", "   ", None], "label": ["spam", "ham", "spam"]})
    with pytest.raises(AppError, match="rỗng"):
        dataset_service.upload("emptytext.csv", csv_bytes(frame))


def test_summary_requires_upload(dataset_service, store) -> None:
    with pytest.raises(AppError) as excinfo:
        dataset_service.summary()
    assert excinfo.value.status_code == 404


def test_upload_handles_missing_text_without_nan(dataset_service, store) -> None:
    frame = pd.DataFrame(
        {
            "text": ["win free", None, "meeting notes", float("nan"), "click prize", "report"],
            "label": ["spam", "ham", "ham", "spam", "spam", "ham"],
        }
    )
    summary = dataset_service.upload("missing.csv", csv_bytes(frame))
    assert summary["total_rows"] == 6
    all_values = [value.lower() for row in summary["preview"] for value in row.values()]
    assert "nan" not in all_values


def test_upload_preview_renders_missing_as_empty_string(dataset_service) -> None:
    frame = pd.DataFrame(
        {
            "Subject": ["Win free", "Meeting", "Free prize", "Report"],
            "Message": ["click now", None, float("nan"), "doc attached"],
            "Spam/Ham": ["spam", "ham", "spam", "ham"],
        }
    )
    summary = dataset_service.upload(
        "mixed.csv", csv_bytes(frame), combine_subject=True
    )
    all_values = [value.lower() for row in summary["preview"] for value in row.values()]
    assert "nan" not in all_values
    # Ô thiếu ở cột gốc phải hiển thị rỗng, không phải "nan".
    assert summary["preview"][1]["Message"] == ""


def _subject_frame() -> pd.DataFrame:
    """Dataset có cột Subject riêng (giống header thực tế)."""
    return pd.DataFrame(
        {
            "Message ID": [101, 102, 103, 104],
            "Subject": ["Win free money", "Meeting notes", "Free prize", "Quarterly report"],
            "Message": ["you won iphone click now", "at 9 am room 3", "claim now", "attached doc"],
            "Spam/Ham": ["spam", "ham", "spam", "ham"],
            "Date": ["2024-01-01", "2024-01-02", "2024-01-03", "2024-01-04"],
        }
    )


def test_detects_message_and_spam_ham_columns(dataset_service) -> None:
    summary = dataset_service.upload("emails.csv", csv_bytes(_subject_frame()))
    assert summary["text_column"] == "Message"
    assert summary["label_column"] == "Spam/Ham"
    assert summary["subject_column"] is None


def test_combine_subject_merges_into_text_column(dataset_service, store) -> None:
    summary = dataset_service.upload(
        "emails.csv", csv_bytes(_subject_frame()), combine_subject=True
    )
    assert summary["text_column"] == "combined_text"
    assert summary["subject_column"] == "Subject"
    assert summary["label_column"] == "Spam/Ham"

    frame = store.load_processed_dataset()
    combined = frame["combined_text"].tolist()
    assert combined[0] == "Win free money you won iphone click now"
    assert combined[1].startswith("Meeting notes")


def test_combine_subject_without_subject_column_falls_back(dataset_service) -> None:
    frame = pd.DataFrame(
        {"text": ["a", "b", "c", "d"], "label": ["spam", "ham", "spam", "ham"]}
    )
    summary = dataset_service.upload("plain.csv", csv_bytes(frame), combine_subject=True)
    assert summary["text_column"] == "text"
    assert summary["subject_column"] is None


def test_combine_subject_explicit_missing_column_raises(dataset_service) -> None:
    frame = pd.DataFrame(
        {"text": ["a", "b", "c", "d"], "label": ["spam", "ham", "spam", "ham"]}
    )
    with pytest.raises(AppError, match="cột subject"):
        dataset_service.upload(
            "plain.csv",
            csv_bytes(frame),
            subject_column="Khong_Ton_Tai",
            combine_subject=True,
        )
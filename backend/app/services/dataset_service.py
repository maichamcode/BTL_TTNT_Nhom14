"""Service quản lý upload / validate / thống kê dataset.

- Phát hiện cột text/label tự động (hoặc theo yêu cầu người dùng).
- Xử lý missing text, kiểm tra label hợp lệ (spam/ham).
- Báo lỗi rõ ràng nếu dataset không hợp lệ.
- Lưu CSV đã chuẩn hóa một lần; các lần train sau không cần upload lại.
"""
from __future__ import annotations

import io
from typing import Any

import pandas as pd

from app.core.config import settings
from app.ml.preprocessing import count_non_empty
from app.services.model_store import ModelStore
from app.utils.errors import AppError
from app.utils.file_utils import validate_upload
from app.utils.label_utils import normalize_label_series


class DatasetService:
    """Validate, chuẩn hóa, lưu dataset và sinh summary."""

    def __init__(self, store: ModelStore) -> None:
        self.store = store

    # --- Public API ---

    def upload(
        self,
        filename: str,
        file_bytes: bytes,
        text_column: str | None = None,
        label_column: str | None = None,
        subject_column: str | None = None,
        combine_subject: bool = False,
    ) -> dict[str, Any]:
        """Nhận file CSV, validate, chuẩn hóa và lưu.

        Args:
            subject_column: Cột subject để gộp (nếu None thì tự phát hiện).
            combine_subject: Nếu True, ghép subject + nội dung thành một cột text
                (email subject là tín hiệu spam mạnh). Không có cột subject thì
                tự động dùng text-only (không lỗi).

        Returns:
            Dataset summary (dict) chứa cả preview.
        """
        validate_upload(filename, len(file_bytes))
        frame = self._read_csv(file_bytes)
        self._validate_shape(frame)

        text_col = self._resolve_text_column(frame, text_column)
        label_col = self._resolve_label_column(frame, label_column, text_col)

        used_subject_col: str | None = None
        if combine_subject:
            text_col, used_subject_col = self._apply_subject_combination(
                frame, text_col, subject_column
            )

        text_series = frame[text_col].fillna(settings.missing_text_fill).astype(str)
        if count_non_empty(text_series) == 0:
            raise AppError("Tất cả text đều rỗng — dataset không thể dùng để train")

        normalized_labels, invalid_labels = normalize_label_series(frame[label_col])
        if invalid_labels:
            shown = ", ".join(sorted(set(invalid_labels))[:5])
            raise AppError(
                f"Label không hợp lệ: {shown}. "
                "Chỉ chấp nhận spam/ham (hoặc 1/0, true/false, yes/no)"
            )

        spam_count = sum(1 for value in normalized_labels if value == "spam")
        ham_count = sum(1 for value in normalized_labels if value == "ham")
        if spam_count == 0 or ham_count == 0:
            raise AppError("Dataset phải chứa cả hai nhãn spam và ham")

        processed = frame.copy()
        # missing handling + string conversion cho cột text (tránh NaN về sau)
        processed[text_col] = text_series
        processed[label_col] = normalized_labels

        self.store.save_processed_dataset(processed)
        record: dict[str, Any] = {
            "filename": filename,
            "text_column": text_col,
            "label_column": label_col,
            "subject_column": used_subject_col,
            "total_rows": int(len(processed)),
            "spam_count": spam_count,
            "ham_count": ham_count,
            "columns": [str(column) for column in processed.columns],
            "processed_at": self.store.now_iso(),
        }
        self.store.save_dataset_record(record)
        record["preview"] = self._build_preview(processed, text_col, label_col)
        return record

    def reset(self) -> dict[str, int]:
        """Xóa dataset đã upload + toàn bộ artifacts training.

        Dùng cho nút Reset để demo lại từ đầu: sau reset, user có thể
        upload CSV mới và train lại 10 model mà không còn data cũ.
        """
        return self.store.reset_all()

    def summary(self) -> dict[str, Any]:
        """Trả summary của dataset đã upload (nếu có)."""
        record = self.store.load_dataset_record()
        if record is None:
            raise AppError("Chưa có dataset nào được upload", status_code=404)
        frame = self.store.load_processed_dataset()
        if frame is None:
            raise AppError("Dữ liệu dataset bị thiếu", status_code=404)
        return record | {
            "preview": self._build_preview(
                frame, record["text_column"], record["label_column"]
            )
        }

    # --- Private helpers ---

    def _read_csv(self, file_bytes: bytes) -> pd.DataFrame:
        for encoding in ("utf-8-sig", "latin-1"):
            try:
                return pd.read_csv(io.BytesIO(file_bytes), encoding=encoding)
            except UnicodeDecodeError:
                continue
            except pd.errors.ParserError as exc:
                raise AppError(f"Không thể đọc CSV: {exc}") from exc
            except pd.errors.EmptyDataError:
                raise AppError("CSV rỗng — không có dữ liệu") from None
        raise AppError("Không thể đọc file CSV với encoding hỗ trợ")

    def _validate_shape(self, frame: pd.DataFrame) -> None:
        if frame.empty or frame.shape[1] == 0:
            raise AppError("CSV rỗng hoặc không có cột nào")
        if len(frame) < 2:
            raise AppError("CSV cần ít nhất 2 dòng dữ liệu")

    def _resolve_text_column(
        self, frame: pd.DataFrame, requested: str | None
    ) -> str:
        lowered = {str(column).strip().lower(): column for column in frame.columns}
        if requested:
            match = lowered.get(requested.strip().lower())
            if match is None:
                raise AppError(f"Không tìm thấy cột text '{requested}' trong dataset")
            return match
        for candidate in settings.text_column_candidates:
            if candidate in lowered:
                return lowered[candidate]
        # Fallback: cột object/string đầu tiên, nhưng KHÔNG chọn nhầm cột nhãn
        label_names = set(settings.label_column_candidates)
        for column in frame.columns:
            if str(column).strip().lower() in label_names:
                continue
            if (
                pd.api.types.is_object_dtype(frame[column])
                or pd.api.types.is_string_dtype(frame[column])
            ):
                return column
        raise AppError(
            "Không thể phát hiện cột text. Hãy chỉ định cột text thủ công"
        )

    def _resolve_label_column(
        self, frame: pd.DataFrame, requested: str | None, text_column: str
    ) -> str:
        lowered = {str(column).strip().lower(): column for column in frame.columns}
        if requested:
            match = lowered.get(requested.strip().lower())
            if match is None:
                raise AppError(f"Không tìm thấy cột label '{requested}' trong dataset")
            if match == text_column:
                raise AppError("Cột text và cột label không thể là cùng một cột")
            return match
        for candidate in settings.label_column_candidates:
            if candidate in lowered and lowered[candidate] != text_column:
                return lowered[candidate]
        for column in frame.columns:
            if column == text_column:
                continue
            normalized, invalid = normalize_label_series(frame[column])
            if not invalid and len(set(normalized)) == 2:
                return column
        raise AppError(
            "Không thể phát hiện cột label. Hãy chỉ định cột label thủ công"
        )

    def _resolve_subject_column(
        self, frame: pd.DataFrame, requested: str | None, text_column: str
    ) -> str | None:
        """Tìm cột subject để gộp.

        - Nếu user chỉ định: phải tồn tại (nếu không → lỗi rõ ràng).
        - Nếu tự phát hiện: trả None khi không có cột subject (để dùng text-only).
        """
        lowered = {str(column).strip().lower(): column for column in frame.columns}
        if requested:
            match = lowered.get(requested.strip().lower())
            if match is None:
                raise AppError(f"Không tìm thấy cột subject '{requested}' trong dataset")
            if match == text_column:
                raise AppError("Cột subject và cột text không thể là cùng một cột")
            return match
        for candidate in settings.subject_column_candidates:
            if candidate in lowered and lowered[candidate] != text_column:
                return lowered[candidate]
        return None

    def _apply_subject_combination(
        self, frame: pd.DataFrame, text_column: str, requested_subject: str | None
    ) -> tuple[str, str | None]:
        """Ghép subject + nội dung vào một cột text mới.

        Returns:
            (tên cột text để train, tên cột subject đã dùng hoặc None nếu bỏ qua).
        """
        subject_col = self._resolve_subject_column(frame, requested_subject, text_column)
        if subject_col is None:
            # Không có cột subject: vẫn hợp lệ → dùng text-only.
            return text_column, None

        subject = (
            frame[subject_col].fillna(settings.missing_text_fill).astype(str).str.strip()
        )
        body = (
            frame[text_column].fillna(settings.missing_text_fill).astype(str).str.strip()
        )
        combined_name = settings.combined_text_column_name
        frame[combined_name] = (
            subject + settings.combined_text_separator + body
        ).str.strip()
        return combined_name, subject_col

    def _build_preview(
        self, frame: pd.DataFrame, text_column: str, label_column: str
    ) -> list[dict[str, str]]:
        preview: list[dict[str, str]] = []
        for _, row in frame.head(settings.preview_rows).iterrows():
            entry: dict[str, str] = {}
            for column in frame.columns:
                raw = row[column]
                value = "" if pd.isna(raw) else str(raw)
                if column == text_column and len(value) > settings.preview_text_max_chars:
                    value = value[: settings.preview_text_max_chars] + "…"
                entry[str(column)] = value
            preview.append(entry)
        return preview
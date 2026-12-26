"""Tiện ích xử lý file upload an toàn."""
from __future__ import annotations

from pathlib import Path

from app.core.config import settings
from app.utils.errors import AppError


def validate_upload(filename: str, content_length: int) -> str:
    """Kiểm tra extension và kích thước file upload.

    Args:
        filename: tên file người dùng gửi lên.
        content_length: số byte của nội dung file.

    Returns:
        Extension (thường hóa, có dấu chấm) nếu hợp lệ.

    Raises:
        AppError: nếu file không phải CSV hoặc quá lớn.
    """
    extension = Path(filename or "").suffix.lower()
    if extension not in settings.allowed_upload_extensions:
        raise AppError(
            f"Chỉ chấp nhận file CSV, nhận được: {extension or 'không có đuôi mở rộng'}"
        )
    if content_length > settings.max_upload_bytes:
        max_mb = settings.max_upload_bytes // (1024 * 1024)
        raise AppError(f"File quá lớn (giới hạn {max_mb} MB)")
    return extension
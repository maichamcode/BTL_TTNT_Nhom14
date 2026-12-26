"""Lỗi nghiệp vụ dùng chung.

Mọi lỗi từ tầng service/ml được bọc trong AppError;
FastAPI exception handler chuyển thành JSON {detail} mà không lộ stack trace.
"""
from __future__ import annotations


class AppError(Exception):
    """Lỗi nghiệp vụ có thể hiển thị an toàn cho người dùng."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
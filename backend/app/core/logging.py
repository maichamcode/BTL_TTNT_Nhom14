"""Cấu hình logging tập trung.

Quy tắc (AGENTS.md #24):
- Log: run_id, model name, training started/completed, elapsed time, error type.
- Không log: toàn bộ nội dung email, raw dataset, dữ liệu nhạy cảm.
"""
from __future__ import annotations

import logging
import sys

_LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"


def setup_logging(level: int = logging.INFO) -> None:
    """Thiết lập root logger với một handler duy nhất ra stdout."""
    root = logging.getLogger()
    root.setLevel(level)

    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(_LOG_FORMAT))
    root.handlers = [handler]

    # Giữ log của thư viện ở mức vừa phải
    logging.getLogger("uvicorn.access").setLevel(logging.WARNING)


def get_logger(name: str) -> logging.Logger:
    """Trả logger đã cấu hình cho module gọi."""
    return logging.getLogger(name)
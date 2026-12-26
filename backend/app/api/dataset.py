"""API routes — Dataset."""
from __future__ import annotations

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.dependencies import get_dataset_service, get_training_service
from app.schemas.dataset import DatasetSummary
from app.services.dataset_service import DatasetService
from app.services.training_service import TrainingService

router = APIRouter(prefix="/api/dataset", tags=["dataset"])


@router.post("/upload", response_model=DatasetSummary)
async def upload_dataset(
    file: UploadFile = File(...),
    text_column: str | None = Form(default=None),
    label_column: str | None = Form(default=None),
    subject_column: str | None = Form(default=None),
    combine_subject: bool = Form(default=False),
    service: DatasetService = Depends(get_dataset_service),
) -> dict:
    """Upload CSV, validate, chuẩn hóa nhãn và trả summary.

    Nếu `combine_subject=true`, ghép cột subject với nội dung email
    (tự phát hiện cột subject nếu không truyền `subject_column`).
    """
    content = await file.read()
    return service.upload(
        filename=file.filename or "upload.csv",
        file_bytes=content,
        text_column=text_column,
        label_column=label_column,
        subject_column=subject_column,
        combine_subject=combine_subject,
    )


@router.get("/summary", response_model=DatasetSummary)
def dataset_summary(
    service: DatasetService = Depends(get_dataset_service),
) -> dict:
    """Trả summary dataset đã upload (không cần upload lại)."""
    return service.summary()


@router.delete("/reset")
def reset_all_data(
    service: DatasetService = Depends(get_dataset_service),
    training_service: TrainingService = Depends(get_training_service),
) -> dict:
    """Reset toàn bộ: xóa dataset đã upload + vectorizer + 10 model + metrics.

    Dùng cho nút Reset để demo lại từ đầu. Không nhận đường dẫn từ
    frontend; chỉ xóa các file do backend quản lý. Idempotent: gọi nhiều
    lần liên tiếp vẫn thành công.
    """
    result = service.reset()
    training_service.clear_runs()
    return {"status": "reset", "removed_files": result["removed_files"]}
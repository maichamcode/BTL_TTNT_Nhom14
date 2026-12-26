"""Training service — quản lý run state + chạy training nền.

- POST /training/start trả ngay run_id; training chạy background.
- Frontend poll GET /training/status/{run_id}.
"""
from __future__ import annotations

import uuid
from dataclasses import dataclass
from typing import Any

from fastapi import BackgroundTasks

from app.core.logging import get_logger
from app.ml.evaluator import EvaluationResult
from app.ml.registry import MODEL_ORDER, get_model_specs_in_order, validate_model_names
from app.ml.trainer import train_models
from app.services.dataset_service import DatasetService
from app.services.model_store import ModelStore
from app.utils.errors import AppError

logger = get_logger(__name__)

STATUS_QUEUED = "queued"
STATUS_RUNNING = "running"
STATUS_COMPLETED = "completed"
STATUS_FAILED = "failed"


@dataclass
class TrainingRunState:
    """Trạng thái tối thiểu của một training run (AGENTS.md #12)."""

    run_id: str
    status: str = STATUS_QUEUED
    total_models: int = 0
    completed_models: int = 0
    current_model: str | None = None
    progress: float = 0.0
    started_at: str | None = None
    finished_at: str | None = None
    error: str | None = None


class _RunListener:
    """Cập nhật TrainingRunState theo callback từ trainer."""

    def __init__(self, state: TrainingRunState) -> None:
        self.state = state

    def on_model_start(self, model_name: str) -> None:
        self.state.current_model = model_name

    def on_model_complete(self, model_name: str, result: EvaluationResult) -> None:
        self.state.completed_models += 1
        if self.state.total_models:
            self.state.progress = round(
                self.state.completed_models / self.state.total_models * 100.0, 1
            )


class TrainingService:
    """Orchestrate training runs; listener chính cho trainer."""

    def __init__(self, store: ModelStore, dataset_service: DatasetService) -> None:
        self.store = store
        self.dataset_service = dataset_service
        self._runs: dict[str, TrainingRunState] = {}

    def list_models(self) -> list[dict[str, Any]]:
        """Danh sách 10 model kèm trạng thái đã train hay chưa."""
        return [
            {
                "name": spec.name,
                "display_name": spec.display_name,
                "supports_probability": spec.supports_probability,
                "supports_sparse": spec.supports_sparse,
                "score_method": spec.score_method,
                "config": spec.config,
                "is_trained": self.store.model_exists(spec.name),
            }
            for spec in get_model_specs_in_order()
        ]

    def start_run(
        self, models: list[str], background_tasks: BackgroundTasks
    ) -> dict[str, Any]:
        """Bắt đầu training nền; trả ngay run_id (không giữ request mở)."""
        if self.store.load_dataset_record() is None:
            raise AppError("Chưa có dataset nào. Hãy upload CSV trước")

        if len(models) == 1 and "all" in models:
            selected = list(MODEL_ORDER)
        else:
            selected = validate_model_names(models)
        if not selected:
            raise AppError("Chọn ít nhất một model hợp lệ")

        run_id = uuid.uuid4().hex[:12]
        state = TrainingRunState(run_id=run_id, total_models=len(selected))
        self._runs[run_id] = state

        logger.info("Training run queued | run_id=%s models=%d", run_id, len(selected))
        background_tasks.add_task(self._execute_run, run_id, selected)
        return {"run_id": run_id, "status": state.status, "total_models": state.total_models}

    def get_status(self, run_id: str) -> TrainingRunState | None:
        """Trả trạng thái run hoặc None nếu không tồn tại."""
        return self._runs.get(run_id)

    def clear_runs(self) -> None:
        """Xóa trạng thái các run trong bộ nhớ (dùng khi Reset toàn bộ)."""
        self._runs.clear()

    # --- Background execution ---

    def _execute_run(self, run_id: str, selected_models: list[str]) -> None:
        state = self._runs[run_id]
        state.status = STATUS_RUNNING
        state.started_at = self.store.now_iso()

        try:
            frame = self.store.load_processed_dataset()
            record = self.store.load_dataset_record()
            if frame is None or record is None:
                raise AppError("Dataset bị thiếu — hãy upload lại CSV")

            results = train_models(
                dataset=frame,
                text_column=record["text_column"],
                label_column=record["label_column"],
                selected_models=selected_models,
                store=self.store,
                listener=_RunListener(state),
            )
            state.status = STATUS_COMPLETED
            state.progress = 100.0
            state.finished_at = self.store.now_iso()
            self._persist_run(state, selected_models, results)
            logger.info("Training run completed | run_id=%s", run_id)
        except Exception as exc:
            logger.error(
                "Training run failed | run_id=%s error=%s",
                run_id,
                type(exc).__name__,
            )
            state.status = STATUS_FAILED
            state.error = str(exc)
            state.finished_at = self.store.now_iso()
            self._persist_run(state, selected_models, [])

    def _persist_run(
        self,
        state: TrainingRunState,
        selected_models: list[str],
        results: list[EvaluationResult],
    ) -> None:
        best: EvaluationResult | None = None
        if results:
            best = max(
                results,
                key=lambda result: (result.f1, result.roc_auc if result.roc_auc is not None else -1.0),
            )
        self.store.save_training_run(
            {
                "run_id": state.run_id,
                "status": state.status,
                "total_models": state.total_models,
                "completed_models": state.completed_models,
                "current_model": state.current_model,
                "progress": state.progress,
                "started_at": state.started_at,
                "finished_at": state.finished_at,
                "error": state.error,
                "selected_models": selected_models,
                "best_model": (
                    {
                        "model_name": best.model_name,
                        "display_name": best.display_name,
                        "f1": best.f1,
                        "roc_auc": best.roc_auc,
                    }
                    if best is not None
                    else None
                ),
            }
        )
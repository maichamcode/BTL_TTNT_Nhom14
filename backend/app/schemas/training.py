"""Schemas cho Training API."""
from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field


class TrainingStartRequest(BaseModel):
    models: list[str] = Field(default_factory=lambda: ["all"])


class TrainingStartResponse(BaseModel):
    run_id: str
    status: str
    total_models: int


class TrainingStatus(BaseModel):
    run_id: str
    status: str
    total_models: int
    completed_models: int
    current_model: str | None
    progress: float
    started_at: str | None
    finished_at: str | None
    error: str | None


class ModelInfo(BaseModel):
    name: str
    display_name: str
    supports_probability: bool
    supports_sparse: bool
    score_method: str
    config: dict[str, Any] = Field(default_factory=dict)
    is_trained: bool
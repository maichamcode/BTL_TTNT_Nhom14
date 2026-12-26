import axios from "axios";

import type {
  DatasetSummary,
  EvaluationResults,
  HealthResponse,
  ModelInfo,
  ModelMetrics,
  PredictionResponse,
  TrainingStatus,
} from "../types";

const API_BASE_URL =
  (import.meta.env.VITE_API_BASE_URL as string | undefined) ??
  "http://localhost:8000/api";

const http = axios.create({
  baseURL: API_BASE_URL,
  timeout: 60_000,
});

http.interceptors.response.use(
  (response) => response,
  (error) => {
    const detail: unknown = error.response?.data?.detail;
    const message = typeof detail === "string" ? detail : error.message;
    return Promise.reject(new Error(message ?? "Lỗi kết nối backend"));
  }
);

export function fetchHealth(): Promise<HealthResponse> {
  return http.get<HealthResponse>("/health").then((response) => response.data);
}

export function fetchDatasetSummary(): Promise<DatasetSummary> {
  return http.get<DatasetSummary>("/dataset/summary").then((response) => response.data);
}

export function resetAllData(): Promise<{ status: string; removed_files: number }> {
  return http.delete("/dataset/reset").then((response) => response.data);
}

export function uploadDataset(
  file: File,
  textColumn?: string,
  labelColumn?: string,
  subjectColumn?: string,
  combineSubject?: boolean
): Promise<DatasetSummary> {
  const form = new FormData();
  form.append("file", file);
  if (textColumn) form.append("text_column", textColumn);
  if (labelColumn) form.append("label_column", labelColumn);
  if (subjectColumn) form.append("subject_column", subjectColumn);
  if (combineSubject) form.append("combine_subject", "true");
  return http
    .post<DatasetSummary>("/dataset/upload", form, { timeout: 120_000 })
    .then((response) => response.data);
}

export function fetchTrainingModels(): Promise<ModelInfo[]> {
  return http.get<ModelInfo[]>("/training/models").then((response) => response.data);
}

export function startTraining(
  models: string[]
): Promise<{ run_id: string; status: string; total_models: number }> {
  return http
    .post("/training/start", { models })
    .then((response) => response.data);
}

export function fetchTrainingStatus(runId: string): Promise<TrainingStatus> {
  return http
    .get<TrainingStatus>(`/training/status/${runId}`)
    .then((response) => response.data);
}

export function fetchEvaluationResults(): Promise<EvaluationResults> {
  return http
    .get<EvaluationResults>("/evaluation/results")
    .then((response) => response.data);
}

export function fetchEvaluationModel(modelName: string): Promise<ModelMetrics> {
  return http
    .get<ModelMetrics>(`/evaluation/model/${modelName}`)
    .then((response) => response.data);
}

export function predictEmail(
  email: string,
  models: string[]
): Promise<PredictionResponse> {
  return http
    .post<PredictionResponse>("/prediction/predict", { email, models })
    .then((response) => response.data);
}

export function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : "Đã xảy ra lỗi không xác định";
}
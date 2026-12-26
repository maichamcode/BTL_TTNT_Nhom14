export type DatasetSummary = {
  filename: string;
  text_column: string;
  label_column: string;
  subject_column?: string | null;
  total_rows: number;
  spam_count: number;
  ham_count: number;
  columns: string[];
  preview: Record<string, string>[];
  processed_at: string;
};

export type TrainingStatusType = "queued" | "running" | "completed" | "failed";

export type TrainingStatus = {
  run_id: string;
  status: TrainingStatusType;
  total_models: number;
  completed_models: number;
  current_model: string | null;
  progress: number;
  started_at: string | null;
  finished_at: string | null;
  error: string | null;
};

export type ModelInfo = {
  name: string;
  display_name: string;
  supports_probability: boolean;
  supports_sparse: boolean;
  score_method: "predict_proba" | "decision_function";
  config: Record<string, unknown>;
  is_trained: boolean;
};

export type ModelMetrics = {
  model_name: string;
  display_name: string;
  accuracy: number | null;
  precision: number | null;
  recall: number | null;
  f1: number | null;
  roc_auc: number | null;
  training_time: number | null;
  prediction_time: number | null;
  prediction_time_per_sample_ms: number | null;
  tn: number | null;
  fp: number | null;
  fn: number | null;
  tp: number | null;
  n_train_samples: number | null;
  n_test_samples: number | null;
  supports_roc_auc: boolean;
  trained_at: string | null;
};

export type BestModel = {
  model_name: string;
  display_name: string;
  f1: number;
  roc_auc: number | null;
};

export type EvaluationResults = {
  models: ModelMetrics[];
  best_model: BestModel | null;
  total_training_time: number;
};

export type ModelPrediction = {
  model_name: string;
  display_name: string;
  prediction: "spam" | "ham";
  score: number;
  score_type: "probability" | "decision";
};

export type PredictionResponse = {
  predictions: ModelPrediction[];
  consensus: { spam: number; ham: number };
  total_models: number;
};

export type HealthResponse = {
  status: string;
  app: string;
  version: string;
};
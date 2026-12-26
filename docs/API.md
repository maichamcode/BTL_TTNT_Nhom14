# REST API

Base URL: `http://localhost:8000/api`
Interactive docs (Swagger): `http://localhost:8000/docs`

## Health

### `GET /api/health`

```json
{ "status": "ok", "app": "Email Spam Classifier", "version": "1.0.0" }
```

## Dataset

### `POST /api/dataset/upload`

Multipart form:

| Field | Type | Bắt buộc | Mô tả |
|---|---|---|---|
| `file` | file | ✔ | File CSV (≤ 50 MB) |
| `text_column` | string | – | Ghi đè cột text (nếu không, tự phát hiện) |
| `label_column` | string | – | Ghi đè cột nhãn |
| `subject_column` | string | – | Cột subject để gộp (tự phát hiện nếu bỏ trống) |
| `combine_subject` | bool | – | `true` để ghép subject + nội dung thành cột `combined_text` |

> Khi `combine_subject=true` và dataset **không** có cột subject, upload vẫn thành công
> với text-only (trường `subject_column` trả về `null`).

Response `200`:

```json
{
  "filename": "emails.csv",
  "text_column": "combined_text",
  "label_column": "Spam/Ham",
  "subject_column": "Subject",
  "total_rows": 37282,
  "spam_count": 18641,
  "ham_count": 18641,
  "columns": ["Message ID", "Subject", "Message", "Spam/Ham", "Date", "combined_text"],
  "preview": [ { "Message": "...", "Spam/Ham": "spam", "combined_text": "..." } ],
  "processed_at": "2026-10-11T08:00:00+00:00"
}
```

### `GET /api/dataset/summary`

Trả summary dataset đã upload (không cần upload lại).

## Training

### `GET /api/training/models`

Danh sách 10 model registry kèm flag `is_trained`.

### `POST /api/training/start`

```json
{ "models": ["multinomial_nb", "knn"] }
```

`"models": ["all"]` tương đương train toàn bộ 10 model.
Response ngay lập tức:

```json
{ "run_id": "abc123...", "status": "queued", "total_models": 2 }
```

### `GET /api/training/status/{run_id}`

```json
{
  "run_id": "...",
  "status": "running",
  "total_models": 10,
  "completed_models": 4,
  "current_model": "random_forest",
  "progress": 40.0,
  "started_at": "...",
  "finished_at": null,
  "error": null
}
```

Frontend poll endpoint này mỗi ~1.5s cho tới khi `completed`/`failed`.

## Evaluation

### `GET /api/evaluation/results`

```json
{
  "models": [
    {
      "model_name": "knn",
      "display_name": "K-Nearest Neighbors",
      "accuracy": 0.972,
      "precision": 0.968,
      "recall": 0.975,
      "f1": 0.971,
      "roc_auc": 0.994,
      "training_time": 1.234,
      "prediction_time": 0.012,
      "prediction_time_per_sample_ms": 0.6,
      "tn": 1000, "fp": 30, "fn": 20, "tp": 1000,
      "n_train_samples": 29825, "n_test_samples": 7457,
      "supports_roc_auc": true,
      "trained_at": "..."
    }
  ],
  "best_model": { "model_name": "knn", "display_name": "...", "f1": 0.971, "roc_auc": 0.994 },
  "total_training_time": 42.5
}
```

`roc_auc = null` khi model không cung cấp score phù hợp (UI hiển thị N/A).

### `GET /api/evaluation/model/{model_name}`

Metrics chi tiết của một model.

## Prediction

### `POST /api/prediction/predict`

```json
{ "email": "Congratulations...", "models": ["all"] }
```

Không train lại — chỉ dùng artifact đã lưu. Response:

```json
{
  "predictions": [
    {
      "model_name": "linear_svm",
      "display_name": "Linear SVM",
      "prediction": "spam",
      "score": 0.98,
      "score_type": "decision"
    }
  ],
  "consensus": { "spam": 9, "ham": 1 },
  "total_models": 10
}
```

`score_type`: `probability` (xác suất 0–1) hoặc `decision` (decision function).

## Lỗi

Mọi lỗi trả về dạng:

```json
{ "detail": "Thông báo lỗi an toàn, không kèm stack trace" }
```

Mã lỗi thường gặp: `400` (dữ liệu không hợp lệ), `404` (chưa có dataset / run / model).
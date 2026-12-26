# Kiến trúc hệ thống

## Tổng quan

```text
React (Vite + TS + Tailwind + Recharts)
    ↓ REST API (axios)
FastAPI (backend/app)
    ├── api/      — routers, schemas (Pydantic)
    ├── services/ — orchestration, run state, persistence
    ├── ml/       — registry, preprocessing, vectorizer, trainer, evaluator, predictor
    └── core/     — config tập trung, logging
    ↓
Artifacts (joblib / csv / json)
```

Các tầng tách rõ: **API layer → service layer → ML layer → persistence layer**.
Không có logic ML trong `main.py` hay trong React.

## Luồng dữ liệu

```text
Upload CSV
  → validate (extension, kích thước, encoding, cột, nhãn)
  → chuẩn hóa nhãn về đúng 2 giá trị: spam / ham
  → lưu dataset đã chuẩn hóa 1 lần vào data/processed/dataset.csv
  → user chọn model → POST /api/training/start → run_id + background task
  → frontend poll GET /api/training/status/{run_id}
  → trainer: split → preprocessing → fit TF-IDF trên X_train → train → evaluate → save artifacts
  → GET /api/evaluation/results → bảng so sánh + best model
  → POST /api/prediction/predict → dự đoán bằng artifact có sẵn (KHÔNG train lại)
```

## Chống data leakage (bắt buộc)

- `split_dataset()` luôn chạy TRƯỚC khi fit TF-IDF.
- `TfidfVectorizer.fit()` chỉ nhận `X_train`; `X_test` chỉ được `transform()`.
- `random_state=42`, `test_size=0.2`, `stratify=y` (mặc định trong config).
- Có test tự động (`tests/test_no_leakage.py`) cấy một từ chỉ xuất hiện trong
  X_test và kiểm tra từ này KHÔNG có trong vocabulary đã lưu.

## Preprocessing (deterministic, dùng chung train & predict)

Pipeline (AGENTS.md #6): missing handling → string conversion → lowercase →
remove HTML → normalize URL → normalize email → normalize whitespace.

- Được áp dụng **trong `train_models`** (sau split, trước khi fit TF-IDF) và
  **`predict`** bằng đúng một hàm `preprocess_text`/`preprocess_series` →
  tránh **train/predict mismatch** (trước đây train dùng text thô còn predict
  đã tiền xử lý).
- Missing/`None`/`NaN`/`NA` đều quy về `missing_text_fill` (rỗng) →
  không để `np.nan` lọt vào `TfidfVectorizer` (gây lỗi
  `np.nan is an invalid document`).
- Không xóa URL/số/ký hiệu tiền tệ/email: URL → `<url>`, email → `<email>`
  để giữ tín hiệu spam.

## Sparse matrix strategy

TF-IDF tạo sparse matrix; mọi model trong registry đều khai báo
`supports_sparse=True` và được chọn có chủ đích:

| Model | Estimator | Ghi chú |
|---|---|---|
| gradient_boosting | Pipeline(TruncatedSVD → HistGradientBoostingClassifier) | HistGB (sklearn ≥1.6) cần dense; dùng SVD nhận sparse để giảm chiều có kiểm soát (≤300) trước khi vào HistGB — không ép .toarray() trên toàn bộ matrix |
| knn | KNeighborsClassifier | nhận sparse |
| random_forest / extra_trees | RandomForest/ExtraTrees | nhận sparse, n_jobs=-1 |

Không gọi `.toarray()`/`.todense()` một cách tùy tiện trong pipeline.

## ROC-AUC

- Model có `predict_proba` → lấy cột xác suất của lớp "spam".
- Linear SVM / decision-function → dùng `decision_function` (độ tin cậy).
  Nhãn được chuẩn hóa nên sklearn sort `classes_ = ["ham", "spam"]`; theo quy ước
  sklearn, `decision > 0` → `classes_[1]` = "spam" (predictor dùng đúng chỉ số này,
  không hard-code). Trong API, `score` của model decision trả về `|decision|`
  (`score_type = "decision"`), không gọi là "probability".
- Nếu model không cung cấp score phù hợp → `roc_auc=None` (không bịa),
  UI hiển thị "N/A".

## Persistence (AGENTS.md #17)

```text
artifacts/
├── vectorizer.joblib
├── models/<model_name>.joblib
└── results/
    ├── metrics.csv
    └── training_run.json
```

Mọi đường dẫn xuất phát từ `backend/app/core/config.py`; frontend không bao giờ
chỉ định đường dẫn file. `ModelStore.load_*` trả `None` nếu artifact thiếu → không crash.

## Trạng thái training (AGENTS.md #12)

`TrainingService` giữ `TrainingRunState` trong bộ nhớ (single-process local):

```text
run_id, status (queued|running|completed|failed),
total_models, completed_models, current_model,
progress, started_at, finished_at, error
```

Training chạy trong FastAPI `BackgroundTasks` (sync) → không giữ HTTP request mở,
event loop vẫn phục vụ polling.

## Màu sắc UI

- Spam → đỏ (`#dc2626`) · Ham → xanh (`#16a34a`) · Neutral → xám/xanh.
- Không hard-code kết quả ML trong frontend; mọi con số đều từ API.

## Không over-engineer

Không microservices, Redis, Celery, PostgreSQL. Hệ thống local hoàn chỉnh:
FastAPI + React, background task đơn giản đủ dùng.
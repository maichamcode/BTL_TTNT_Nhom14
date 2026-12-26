# 📧 Email Spam Classifier — So sánh 10 thuật toán ML

Hệ thống phân loại email **Spam / Ham** hoàn chỉnh: upload CSV → chọn model →
training nền → evaluation với 5 metric → so sánh 10 thuật toán → dự đoán email mới.

**Backend:** Python 3.11+ · FastAPI · scikit-learn
**Frontend:** React + TypeScript + Vite + Tailwind CSS + Recharts

---

## ✨ Tính năng

- Upload CSV (drag & drop), tự động phát hiện cột text/label, thống kê Spam/Ham.
- Tùy chọn **gộp cột Subject vào nội dung** (tín hiệu spam mạnh hơn, bật sẵn).
- 10 thuật toán: Multinomial NB, Complement NB, Logistic Regression, SGD,
  Linear SVM, Decision Tree, Random Forest, Extra Trees, Gradient Boosting (Hist), KNN.
- Training nền: chọn 1 / nhiều / tất cả model, theo dõi tiến trình bằng polling.
- Đánh giá: **Accuracy, Precision, Recall, F1, ROC-AUC** + Training/Prediction time
  + confusion matrix (TN/FP/FN/TP).
- Bảng so sánh, sắp xếp, lọc, biểu đồ F1/ROC-AUC, confusion matrix.
- Dự đoán email mới bằng 1 hoặc tất cả model đã train + consensus.
- Lưu/load model + TF-IDF vectorizer (`joblib`), **không train lại khi dự đoán**.
- **Không data leakage**: split train/test trước khi fit TF-IDF
  (`random_state=42`, `test_size=0.2`, `stratify`), có test tự động kiểm tra.

---

## 🚀 Chạy local

### Yêu cầu

- Python 3.11+ (khuyến nghị 3.12)
- Node.js 18+ và npm

### Bước 1 — Cài đặt

```powershell
# Backend
.\scripts\setup_backend.ps1

# Frontend
.\scripts\setup_frontend.ps1
```

Hoặc thủ công:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\pip install -r requirements.txt

cd ..\frontend
npm install
```

### Bước 2 — Chạy

Mở **2 terminal**:

```powershell
# Terminal 1 — Backend (http://localhost:8000, docs tại /docs)
.\scripts\run_backend.ps1

# Terminal 2 — Frontend (http://localhost:5173)
.\scripts\run_frontend.ps1
```

### Bước 3 — Demo

1. Mở `http://localhost:5173`.
2. Vào **Dataset** → kéo thả file CSV (cột text + cột nhãn spam/ham).
3. Vào **Training** → chọn model (hoặc *Chọn tất cả*) → *Bắt đầu training*.
4. Xem tiến trình; hoàn tất thì vào **Evaluation** để so sánh.
5. Vào **Prediction** → dán email mới → *Dự đoán*.

---

## 📁 Cấu trúc thư mục

```text
backend/
├── app/
│   ├── main.py            # FastAPI app
│   ├── api/               # routers: dataset, training, evaluation, prediction
│   ├── services/          # orchestration + persistence (model_store)
│   ├── ml/                # registry, preprocessing, vectorizer, trainer, evaluator, predictor
│   ├── schemas/           # Pydantic models
│   ├── core/              # config tập trung, logging
│   └── utils/
└── tests/                 # 10 nhóm test bắt buộc
frontend/
├── src/
│   ├── pages/             # Dashboard, Dataset, Training, Evaluation, Prediction
│   ├── components/
│   ├── hooks/             # polling training status, data fetching
│   ├── api/client.ts      # axios client
│   └── types/
└── tests/                 # vitest + testing-library
data/                      # uploads (raw) + processed (dataset chuẩn hóa)
artifacts/                 # vectorizer.joblib, models/*.joblib, results/
docs/                      # ARCHITECTURE.md, API.md
scripts/                   # setup / run / test
```

## ✅ Định dạng dataset

CSV với ít nhất 2 cột:
- **Text column:** nội dung email (tên cột bất kỳ — tự phát hiện: `text`, `email`,
  `content`, `message`, `body`, `sentence`, `mail`, `comment`)
- **Label column:** nhãn — tự phát hiện: `label`, `class`, `target`, `spam`,
  `category`, `type`, `is_spam`, `class_label`

Nhãn hợp lệ (chuẩn hóa tự động): `spam`/`ham` · `1`/`0` · `true`/`false` · `yes`/`no`.

> Code **không hard-code** 37.000 dòng — hoạt động với dataset bất kỳ (chỉ cần đủ 2 lớp).

### Dataset mẫu để demo nhanh (không cần dataset thật)

```powershell
# Tạo 5.000 email mẫu (50% spam / 50% ham) vào data/sample_emails.csv
.\.venv\Scripts\python.exe scripts\generate_sample_dataset.py --rows 5000
```

> Dataset mẫu CHỈ dùng để chạy thử giao diện/pipeline. Trong bài toán thật, hãy dùng
> dataset email thật của bạn (quy trình upload không thay đổi).

## 🧪 Tests

```powershell
.\scripts\run_tests.ps1
```

**Backend (pytest):** CSV validation, label normalization, preprocessing,
train/test split, TF-IDF leakage protection, model registry, metric calculation,
prediction (không train lại), missing artifact, API health + full pipeline E2E.

**Frontend (vitest):** dataset upload state, training state, evaluation table,
prediction result.

## 📚 Tài liệu thêm

- `docs/ARCHITECTURE.md` — kiến trúc, chống leakage, sparse strategy, ROC-AUC.
- `docs/API.md` — toàn bộ REST API.
- `AGENTS.md` — đặc tả bài tập lớn (nguồn yêu cầu).

## 🛡️ Lưu ý bảo mật

- Chỉ nhận CSV, giới hạn 50 MB, validate nội dung.
- Không render raw HTML email; text được escape bởi React.
- Không log nội dung email; không expose đường dẫn filesystem.
- Frontend không được chỉ định đường dẫn model tùy ý.

# Cách chạy sau khi đã setup
trỏ đến folder backend
1. source .venv/Scripts/activate
2. python -m uvicorn app.main:app --reload

frontend: tôi chạy theo bash
1. npm i
2. npm run dev
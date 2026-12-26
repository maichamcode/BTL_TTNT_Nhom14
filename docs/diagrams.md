# Sơ đồ hệ thống Email Spam Classifier

4 sơ đồ bắt buộc cho báo cáo và demo.
Vẽ bằng Mermaid nên GitHub render trực tiếp khi mở file này.

---

## 1. Kiến trúc hệ thống

Mục đích: cho thấy các lớp tách rời React → FastAPI → Services → ML → Artifacts.

```mermaid
flowchart TB
    U["Nguoi dung"]
    FE["React + TypeScript + Vite\nDashboard / Dataset / Training / Evaluation / Prediction"]
    API["FastAPI\napi: dataset, training, evaluation, prediction, health"]
    SVC["Services\ntraining_service, evaluation_service, model_store"]
    ML["ML pipeline\npreprocessing, TF-IDF, registry 10 models\ntrainer, evaluator, predictor"]
    ART[("artifacts\nvectorizer.joblib, models, results")]
    U <--> FE
    FE <-->|"REST JSON"| API
    API <--> SVC
    SVC <--> ML
    ML <--> ART
```

Đọc sơ đồ: UI chỉ gọi REST, không chứa ML logic.
Mọi xử lý học máy nằm ở lớp ML, mọi file lưu ở `artifacts/`.

---

## 2. Luồng training

Mục đích: cho thấy request HTTP trả về ngay, training chạy nền,
frontend polling trạng thái.

```mermaid
flowchart TB
    A["Upload CSV 1 lan"] --> B["Validate + Dataset summary"]
    B --> C["Chon 1 / nhieu / 10 models"]
    C --> D["POST /api/training/start"]
    D --> E["Tra run_id ngay, khong giu request"]
    E --> F["Background training tung model"]
    F --> G["Frontend polling GET /api/training/status/{run_id}"]
    G --> H{"Xong het chua?"}
    H -->|"Chua"| F
    H -->|"Roi"| I["completed + metrics + artifacts"]
```

Đọc sơ đồ: CSV chỉ upload một lần, đổi model không cần upload lại.
Trạng thái mỗi run gồm `status`, `total_models`, `completed_models`,
`current_model`, `progress` (`queued / running / completed / failed`).

---

## 3. Chống data leakage

Mục đích: chứng minh TF-IDF không nhìn thấy tập test.
Đây là sơ đồ thầy hay hỏi nhất.

```mermaid
flowchart TB
    subgraph SAI ["SAI - gay leakage"]
        direction TB
        W1["Raw dataset"] --> W2["fit TF-IDF tren TOAN BO dataset"]
        W2 --> W3["Split train / test"]
        W3 --> W4["Metric bi thoi phong, khong trung thuc"]
    end
    subgraph DUNG ["DUNG - project nay"]
        direction TB
        R1["Raw dataset"] --> R2["Split train / test truoc\ntest_size=0.2, stratify, random_state=42"]
        R2 --> R3["fit TF-IDF CHI tren X_train"]
        R3 --> R4["transform X_train, transform X_test"]
        R4 --> R5["Train + evaluate, metric trung thuc"]
    end
```

Đọc sơ đồ: nhánh sai fit trước split sau là leakage.
Project này luôn split trước, fit sau, đúng thứ tự ở nhánh đúng.

---

## 4. Use case

Mục đích: liệt kê các ca sử dụng cho phần phân tích yêu cầu.

```mermaid
flowchart LR
    U(("Nguoi dung"))
    subgraph SYS ["Email Spam Classifier"]
        UC1(["Upload CSV dataset"])
        UC2(["Xem dataset summary"])
        UC3(["Chon models + Start training"])
        UC4(["Theo doi tien trinh training"])
        UC5(["Xem bang va bieu do so sanh"])
        UC6(["Nhap email va predict"])
    end
    U --> UC1
    U --> UC2
    U --> UC3
    U --> UC4
    U --> UC5
    U --> UC6
    UC2 -. "can" .-> UC1
    UC4 -. "can" .-> UC3
    UC5 -. "can" .-> UC3
    UC6 -. "can model da train" .-> UC3
```

Đọc sơ đồ: upload là gốc của mọi thứ.
Predict (UC6) phụ thuộc model đã train (UC3), không train lại khi predict.

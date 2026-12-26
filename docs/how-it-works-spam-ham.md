# Hệ thống xác định Spam / Ham như thế nào? Vì sao 10 models làm được?

Tài liệu này giải thích nguyên lý phân loại email của dự án:
từ email thô → con số → nhãn `spam` / `ham`,
và vì sao 10 thuật toán trong model registry đều làm được việc đó
mỗi model theo một cách khác nhau.

Mã nguồn liên quan:

- `backend/app/ml/preprocessing.py` — làm sạch text
- `backend/app/ml/vectorizer.py` — TF-IDF
- `backend/app/ml/registry.py` — 10 models
- `backend/app/ml/trainer.py` — pipeline train (chống data leakage)
- `backend/app/ml/evaluator.py` — 5 metric + confusion matrix
- `backend/app/ml/predictor.py` — predict, không train lại

---

## 1. Ý tưởng cốt lõi

Hệ thống không "đọc hiểu" email như con người.
Nó chuyển email thành một vector số, rồi so mẫu số đó
với những gì đã học từ tập CSV train.

Giả định nền tảng: phân bố từ vựng của spam và ham khác nhau.
Spam hay chứa `prize`, `claim`, `FREE`, `$$$`, URL rút gọn,
lời hối thúc (`24 HOURS`, `act now`).
Ham hay chứa `meeting`, `report`, `deadline`, `order`,
câu văn tự nhiên, không kêu gọi chuyển tiền.

## 2. Luồng xử lý một email

```text
Email thô
  ↓  preprocess_text (deterministic)
Text sạch (giữ URL/số/ký hiệu tiền dưới dạng token)
  ↓  vectorizer.transform (TF-IDF đã fit lúc train)
Vector số thưa (sparse)
  ↓  model.predict
Nhãn spam/ham + score
```

### Bước 1 — Preprocessing

`preprocess_text` làm các việc theo đúng thứ tự:

1. missing handling (None/NaN → chuỗi lấp đầy trong config),
2. chuyển thành chuỗi,
3. lowercase,
4. xóa thẻ HTML (`<a ...>` → khoảng trắng, không render raw HTML),
5. gom mọi URL thành token `<url>`,
6. gom mọi địa chỉ email thành token `<email>`,
7. chuẩn hóa khoảng trắng.

Điểm quan trọng: URL, số, ký hiệu tiền tệ **không bị xóa**.
Chúng được giữ dưới dạng token để model vẫn thấy tín hiệu
"cái email này có link lạ / có số tiền lớn".
Ví dụ `http://bit.ly/claim-prize` → `<url>`,
nhưng sự có mặt của `<url>` đi cùng `prize` vẫn là dấu hiệu mạnh.

### Bước 2 — TF-IDF vectorization

`TfidfVectorizer` (cấu hình tập trung: `max_features=50000`,
`ngram_range=(1, 2)`, `min_df=2`, `sublinear_tf=True`)
biến mỗi email thành một vector ~hàng chục nghìn chiều,
mỗi chiều là một từ hoặc cụm 2 từ.

Trọng số TF-IDF cao khi một từ xuất hiện nhiều trong email này
nhưng hiếm trong toàn tập train.
Nhờ đó `vietlott`, `claim-prize`, `password` có trọng số lớn,
còn `the`, `and`, `xin chào` có trọng số nhỏ.

Kết quả là ma trận **thưa (sparse)**: mỗi email chỉ khác 0
ở vài trăm vị trí. Code không bao giờ gọi `.toarray()` bừa bãi
trên ma trận lớn. Model duy nhất cần dense là Gradient Boosting
(HistGradientBoosting) nên được bọc sau một lớp TruncatedSVD
giảm chiều có kiểm soát — xem `_AdaptiveTruncatedSVD`
trong `registry.py`.

### Bước 3 — Train (chỉ làm một lần)

```text
Dataset
  ↓  split train/test trước (test_size=0.2, stratify, random_state=42)
X_train / X_test
  ↓  fit TF-IDF CHỈ trên X_train (không leakage)
X_train_vec / X_test_vec
  ↓  model.fit(X_train_vec, y_train)
Model + vectorizer được lưu bằng joblib
```

Thứ tự split-trước-fit-sau là bắt buộc.
Nếu fit TF-IDF trên toàn bộ dataset rồi mới split,
vectorizer đã "nhìn thấy" từ vựng của tập test — đó là data leakage.

### Bước 4 — Predict (không train lại)

`predict_email` nạp vectorizer và model đã lưu,
`transform` đúng một email rồi gọi `predict`.
Không có `fit` nào ở bước này.

9 model có `predict_proba` nên score là xác suất (0–1).
Riêng Linear SVM (`LinearSVC`) không có xác suất,
dùng `decision_function`: score là khoảng cách tới siêu phẳng,
càng dương càng giống spam. Vì thế UI gọi chung là **score**,
không gọi là probability.

---

## 3. Vì sao 10 models xác định được spam/ham?

Cả 10 model cùng nhìn một vector TF-IDF,
nhưng mỗi họ thuật toán "suy luận" theo một cách khác.

### Nhóm xác suất — Naive Bayes (2 model)

- **Multinomial Naive Bayes**: đếm xác suất mỗi từ xuất hiện
  trong spam so với ham, rồi nhân các xác suất theo công thức Bayes.
  Hợp với dữ liệu text thưa, train rất nhanh.
- **Complement Naive Bayes**: biến thể chỉnh cho tập mất cân bằng
  (ví dụ ham nhiều hơn spam), ước lượng theo lớp "đối lập"
  để lớp thiểu số không bị lấn át.

### Nhóm tuyến tính (3 model)

- **Logistic Regression**: học một trọng số cho mỗi từ,
  cộng lại rồi bóp qua hàm sigmoid thành xác suất spam.
  Từ như `free`, `prize` có trọng số dương lớn;
  `meeting`, `report` có trọng số âm.
- **SGD Classifier (log loss)**: cũng là hồi quy logistic
  nhưng tối ưu bằng gradient ngẫu nhiên từng mẩu dữ liệu,
  phù hợp tập lớn (~37.000 email).
- **Linear SVM**: tìm siêu phẳng tách spam/ham với lề lớn nhất.
  Không cho xác suất nên predict dùng `decision_function`,
  ROC-AUC tính từ score này thay vì `predict_proba`.

### Nhóm cây quyết định (4 model)

- **Decision Tree**: học các luật dạng
  "nếu có `<url>` và có `prize` thì spam".
  Dễ hiểu nhưng dễ overfit khi cây quá sâu.
- **Random Forest**: huấn luyện 100 cây trên các mẫu bootstrap
  và thuộc tính ngẫu nhiên, rồi bỏ phiếu đa số.
  Giảm overfit của một cây đơn.
- **Extra Trees**: giống Random Forest nhưng chia nhánh
  ngẫu nhiên hơn nữa, train nhanh và ít phương sai hơn.
- **Gradient Boosting (Hist)**: xây cây nối tiếp nhau,
  cây sau sửa lỗi của cây trước. Mạnh với mẫu khó
  (ví dụ ham có link như email xác nhận đơn hàng),
  nhưng cần input dense nên pipeline chèn TruncatedSVD
  (tối đa 300 thành phần) trước classifier.

### Nhóm lân cận (1 model)

- **K-Nearest Neighbors (k=5)**: không học trọng số tường minh.
  Nó ghi nhớ toàn bộ vector train; email mới được so khoảng cách
  với 5 email gần nhất — gần toàn spam thì đoán spam.
  Trực quan nhưng predict chậm trên tập lớn
  (thấy rõ ở cột prediction time).

---

## 4. Làm sao biết kết quả có đáng tin?

### Consensus của 10 model

Trang Prediction hiển thị `9/10 models → SPAM`.
Đây là thông tin tham khảo, **không phải ground truth**.
Consensus chỉ cho biết các họ thuật toán có đồng thuận không.

### Metric trên cùng tập test

Mọi model đánh giá trên cùng `X_test / y_test`
(`evaluator.py`): Accuracy, Precision, Recall, F1, ROC-AUC,
cộng training time, prediction time và confusion matrix
(TN, FP, FN, TP).

- **Precision** thấp → model hay gắn nhầm ham thành spam.
- **Recall** thấp → model bỏ lọt nhiều spam.
- **F1** cân bằng hai cái trên — dùng để chọn model tốt nhất.
- **ROC-AUC** đo khả năng xếp hạng (spam đứng trước ham),
  tính từ `predict_proba` hoặc `decision_function`,
  không tính từ nhãn cứng.

### Hai cặp kiểm chứng gợi ý

1. **H2 (đơn hàng ham, có `$` + link) vs S5 (sale spam)**:
   model tốt không được kết luận spam chỉ vì thấy tiền/link.
2. **H7 (offer thật, công ty cụ thể) vs S6 (job scam lương vô lý)**:
   model tốt phải phân biệt ngữ cảnh, không chỉ bắt từ "job".
   (Mã mẫu S/H xem `docs/email-test-samples.md`.)

---

## 5. Câu hỏi thường gặp

**Model có hiểu tiếng Việt không?**
Không theo nghĩa ngôn ngữ. Nó chỉ thống kê cụm từ
(`trúng thưởng`, `500.000.000 VND`, `<url>`) đi cùng nhãn nào nhiều hơn.
Đó là lý do tập train cần đủ mẫu tiếng Việt nếu muốn bắt spam Việt.

**Email rỗng thì sao?**
`predict_email` từ chối ngay với lỗi "Email trống",
BE trả lỗi rõ ràng, không stack trace.

**Thêm dữ liệu mới có phải train lại không?**
Có. Vectorizer và model đã lưu là "ảnh chụp" của lần train cũ.
Muốn học từ vựng mới phải upload CSV và train lại,
predict không bao giờ tự cập nhật model.

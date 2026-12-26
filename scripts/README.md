# Scripts tiện ích cho Email Spam Classifier (Windows PowerShell)

## Cài đặt lần đầu

```powershell
.\scripts\setup_backend.ps1
.\scripts\setup_frontend.ps1
```

## Chạy

```powershell
.\scripts\run_backend.ps1    # backend tại http://localhost:8000
.\scripts\run_frontend.ps1   # frontend tại http://localhost:5173
```

## Test

```powershell
.\scripts\run_tests.ps1
```

## Dataset mẫu (chỉ để demo)

```powershell
# Tạo 5.000 email mẫu spam/ham (không thay thế dataset thật)
backend\.venv\Scripts\python.exe scripts\generate_sample_dataset.py --rows 5000
# -> data\sample_emails.csv
```

## Lưu ý

- Backend dùng virtualenv tại `backend\.venv` (tạo tự động bởi setup script).
- Frontend dùng npm; cần Node.js 18+.
- Sản phẩm chính dùng dataset email THẬT qua giao diện upload; script sinh dữ liệu
  chỉ phục vụ chạy thử giao diện/pipeline.
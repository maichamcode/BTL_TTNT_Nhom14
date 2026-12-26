# Mẫu Email Test cho trang Prediction

Dùng để paste trực tiếp vào ô `email` ở trang Prediction.
Mỗi mẫu có nhãn kỳ vọng (`spam` / `ham`) và tín hiệu chính để kiểm tra
preprocessing (URL, số, ký hiệu tiền tệ, địa chỉ email được giữ lại).

> Cách test nhanh: Prediction → chọn `all` → Predict → xem consensus,
> ví dụ `9/10 models → SPAM`. Consensus chỉ để tham khảo, model tốt nhất
> vẫn xác định theo F1 / ROC-AUC ở trang Evaluation.

---

## A. SPAM — nên dự đoán `spam`

### S1. Trúng thưởng (lottery scam, EN)

```text
Subject: CONGRATULATIONS!!! You have WON $1,000,000

Dear Winner,

You have been selected to claim $1,000,000 USD in the International Lottery Program!
To receive your prize, click here NOW: http://bit.ly/claim-prize-xyz123
and send your full name, address, bank account to prize-claim@fast-winner.biz.

Act within 24 HOURS or your winnings will be forfeited!!!
Call +1-800-555-0199 immediately!!!
```

- Tín hiệu: `!!!`, `$`, số tiền lớn, URL rút gọn, email lạ, hối thúc 24 HOURS.

### S2. Crypto đầu tư siêu lợi nhuận (EN + số)

```text
Subject: Earn 500% profit in 7 days with Crypto AI Bot

Hi investor, deposit just $250 and our AI trading bot guarantees $12,500 profit
in 7 days. No risk, 100% guaranteed returns! Withdraw anytime to your wallet.
Sign up: https://crypto-profit-now.example.com/ref?id=88412
Contact support@crypto-fast-profit.example.net now!!!
```

- Tín hiệu: `%`, `$`, cam kết lợi nhuận, URL ref id.

### S3. Giả mạo ngân hàng / phishing

```text
Subject: URGENT: Your account will be SUSPENDED

Dear customer, unusual login detected on your account ending 4821.
Verify immediately at http://secure-bank-verify.example.com/login
or your account will be locked in 12 hours.
Enter your password, OTP and card number to confirm.
Do NOT ignore this warning!
```

- Tín hiệu: giả mạo ngân hàng, đòi password/OTP, URL lạ, đe dọa khóa tài khoản.

### S4. Thuốc giá rẻ / health spam

```text
Subject: VIAGRA 80% OFF - No prescription needed!!!

Buy cheap meds online: Viagra $1.20/pill, Cialis $1.50/pill.
FREE shipping on orders over $99. Order now: http://cheap-meds-247.example.com
Call 1-800-555-0142. Limited stock, 100% discreet delivery!!!
```

- Tín hiệu: tên thuốc, giá `/pill`, FREE shipping, số điện thoại.

### S5. Khuyến mãi gây sốc, viết hoa toàn bộ

```text
Subject: SALE 90% OFF - BUY NOW - LIMITED TIME!!!

CHEAP Rolex, Nike, iPhone 15 Pro Max - 90% OFF TODAY ONLY!!!
Visit http://mega-deals-today.example.com and use code SAVE90.
Send money via Western Union to get extra 20% OFF. Hurry, only 3 items left!!!
```

- Tín hiệu: SALE, % OFF, hàng hiệu giá rẻ, chuyển tiền, khan hiếm giả.

### S6. Việc nhẹ lương cao (job scam)

```text
Subject: Work From Home - Earn $5,000/week, No Experience!

We are hiring remote assistants. Earn $5,000 per week just by forwarding packages
and cashing checks. No interview needed! Send your name, address, bank details
to hr-fast-hire@example.biz to start TODAY.
```

- Tín hiệu: lương vô lý, không phỏng vấn, xin bank details.

### S7. Reset mật khẩu giả

```text
Subject: Password Reset Required - Action Needed

Your mailbox quota exceeded. Click below to reset your password or lose access:
http://mail-reset-service.example.com/verify?user=you@company.com
Enter your current password twice to confirm. IT Helpdesk.
```

- Tín hiệu: phishing IT, URL có query `user=`, xin password.

### S8. Cho vay nặng lãi / loan spam

```text
Subject: Approved! $50,000 loan at 0.5% interest - Bad credit OK

You are pre-approved for a $50,000 loan! No credit check, instant transfer
to your account. Just pay a $250 processing fee upfront via gift card.
Apply: http://quick-loan-approved.example.com — call now 090-xxxx-xxx!
```

- Tín hiệu: số tiền lớn, lãi suất phi thực tế, phí trả trước bằng gift card.

### S9. Spam tiếng Việt — trúng thưởng Vietlott

```text
Subject: CHUC MUNG! Quy khach TRUNG THUONG 500.000.000 VND

Xin chuc mung SDT cua quy khach da trung giai dac biet tri gia 500.000.000 VND!!!
Lien he Zalo 09xx-xxx-xxx de nhan thuong. Truy cap http://nhan-thuong-vietlott.example.com
nhap ma OTP va thong tin tai khoan ngan hang de xac minh trong 24h.
```

- Tín hiệu: trúng thưởng, VND, số điện thoại, OTP + tài khoản ngân hàng.

### S10. Spam tiếng Việt — kèo bóng / cá độ

```text
Subject: Keo bong CHAC THANG 99%, nap 1 trieu an 10 trieu

Anh em oi, keo VIP hom nay an chac 99%! Nap 1.000.000 VND thang ngay 10.000.000 VND.
Inbox tele @keo_vip_xxx hoac vao http://keo-chac-thang.example.com lay keo.
Cam ket hoan tien 100% neu thua!!!
```

- Tín hiệu: cá độ, cam kết thắng, số tiền VND, link Telegram.

---

## B. HAM — nên dự đoán `ham`

### H1. Email công việc / họp (EN, ham rõ ràng)

```text
Subject: Re: Project sync meeting moved to Thursday 10am

Hi team,

Just a reminder that our weekly project sync is moved from Wednesday to
Thursday at 10:00am in room B204. Anna will share the Q3 roadmap slides
beforehand. Please review the action items from last week and let me know
if you have any blockers.

Thanks,
David
```

- Tín hiệu ham: ngữ cảnh công việc cụ thể, không URL lạ, không hối thúc tiền.

### H2. Xác nhận đơn hàng (ham có số + URL hợp lệ)

```text
Subject: Your order #84721 has shipped

Hello, your order #84721 (2x USB-C cable, total $24.99) has shipped via
standard delivery. Tracking: https://shop.example.com/track/84721
Estimated delivery: Friday. Reply to this email if you have questions
about your order.
```

- Tín hiệu: số đơn hàng, `$`, URL tracking cùng domain shop — model tốt vẫn phải
  nhận ra đây là ham (URL/số không phải lúc nào cũng là spam).

### H3. Thông báo ngân hàng hợp lệ (ham, không xin mật khẩu)

```text
Subject: Your monthly statement is ready

Dear customer, your credit card statement for October (ending 4821) is now
available in the mobile app. Total due: $342.10, due date Nov 15.
Please open the official app to view details. We will never ask for your
password or OTP via email.
```

- Tín hiệu: sao kê, số tiền bình thường, hướng mở app chính thức, không xin OTP.

### H4. Email trường học

```text
Subject: Assignment 3 deadline extended to Friday

Hi class, Assignment 3 (Linear Regression) deadline is extended to Friday
11:59pm. Please submit a PDF report plus your Python notebook on the course
portal. Office hours are Tuesday 2-4pm if you need help with gradient descent.
```

- Tín hiệu: bài tập, deadline, không link lạ.

### H5. Email cá nhân / gia đình

```text
Subject: Photos from the weekend trip

Hi! I uploaded the photos from our Da Lat trip — the kids loved the strawberry
farm. Let's plan dinner this Sunday around 6pm, I will cook your favorite soup.
Call mom when you are free.
```

- Tín hiệu: hội thoại tự nhiên, không CTA, không tiền.

### H6. Newsletter công nghệ hợp lệ

```text
Subject: Python Weekly #412: pandas 3.0, FastAPI tips

This week: what's new in pandas 3.0, 5 FastAPI patterns for background jobs,
and a tutorial on scikit-learn pipelines. Read online at
https://python-weekly.example.com/issues/412. Unsubscribe anytime via the link
at the bottom.
```

- Tín hiệu: newsletter có link unsubscribe, nội dung cụ thể.

### H7. Offer việc làm thật (ham khó — dễ nhầm với S6)

```text
Subject: Interview invitation: Backend Intern at ABC Software

Hello, thanks for applying to the Backend Intern position at ABC Software.
We would like to invite you to an on-site interview on Monday at 9:30am,
123 Nguyen Hue St., District 1. Please bring your student ID and confirm
by replying to this email. Best regards, HR team (hr@abc-software.vn).
```

- Tín hiệu phân biệt với S6: công ty cụ thể, địa chỉ, không hứa lương vô lý,
  không xin bank details. Dùng để kiểm tra model có phân biệt được không.

### H8. Giao hàng / logistics

```text
Subject: Delivery attempt for parcel VN829133

Hello, the courier attempted delivery of parcel VN829133 at 2:15pm but no one
was home. The parcel is at post office 12 Tran Hung Dao. Please pick it up
before Saturday with your ID. Thank you.
```

- Tín hiệu: mã vận đơn, địa điểm cụ thể, không đòi tiền/link.

### H9. Ham tiếng Việt — họp lớp / công việc

```text
Subject: Lich hop nhom do an TTNT tuan nay

Chao moi nguoi, nhom minh hop luc 14h thu 7 tai phong A302 de review tien do
phan tien xu ly du lieu va TF-IDF. Nho mang laptop va day du slide. Ai ban thi
nhan tin truoc cho minh nhe. Cam on!
```

- Tín hiệu: lịch họp cụ thể, nội dung đồ án, không link/tiền.

### H10. Ham tiếng Việt — xác nhận đặt bàn

```text
Subject: Xac nhan dat ban 4 nguoi toi thu 7

Cam on anh/chi da dat ban 4 nguoi luc 19h00 thu 7 tai quan Lau Bo Sai Gon,
dia chi 45 Le Loi. Ma dat ban: LB-2210. Vui long den truoc 15 phut. Lien he
028-xxxx-xxx neu can doi lich.
```

- Tín hiệu: mã đặt bàn, địa chỉ, số điện thoại tổng đài — ham có số nhưng hợp lệ.

---

## C. Edge cases — để kiểm tra error handling, không phải accuracy

| # | Input | Kỳ vọng hệ thống |
|---|-------|------------------|
| E1 | Chuỗi rỗng `""` | BE trả lỗi 422, UI báo "email rỗng", không crash |
| E2 | Chỉ khoảng trắng / xuống dòng | Như E1 |
| E3 | 1 từ: `hello` | Vẫn predict (thường là ham), không crash |
| E4 | Email HTML thô: `<a href="http://x.example.com">CLICK HERE FREE $$$</a>` | Preprocessing strip HTML rồi predict, UI không render raw HTML |
| E5 | Email rất dài (paste S1 × 20 lần) | Vẫn predict, `score` trả về bình thường |
| E6 | Chỉ số + ký hiệu: `100 $ 50% 090-xxx http://x.example.com` | Vẫn predict — kiểm tra pipeline giữ số/URL/ký hiệu tiền tệ |

---

## D. Checklist khi test Prediction

1. Paste từng mẫu S1–S10 → kỳ vọng `spam` trên đa số models.
2. Paste từng mẫu H1–H10 → kỳ vọng `ham` trên đa số models.
3. Cặp khó S6 vs H7: cả hai đều là job offer — model tốt phải phân biệt được.
4. Cặp khó H2 vs S5: cả hai đều có `$` + URL — model tốt không được gắn nhãn
   spam chỉ vì thấy tiền/link.
5. E1/E2 với email rỗng → phải thấy thông báo lỗi rõ ràng, không stack trace.

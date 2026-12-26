"""Tạo dataset mẫu Spam/Ham để chạy thử hệ thống khi chưa có dataset thật.

CHÚ Ý (AGENTS.md #30.5): dataset này CHỈ dùng cho demo/test nhanh,
KHÔNG thay thế dataset thật trong production flow.

Output: CSV 2 cột `text,label` tại đường dẫn chỉ định.

Usage:
    python scripts/generate_sample_dataset.py --rows 5000 --output data/sample_emails.csv
    python scripts/generate_sample_dataset.py --rows 200 --output $env:TEMP/sample.csv
"""
from __future__ import annotations

import argparse
import csv
import random
from pathlib import Path

SPAM_TEMPLATES = [
    "Congratulations! You have been selected to win a free {prize}. Claim now!",
    "URGENT: Your account requires verification. Click {link} to verify.",
    "Buy cheap {product} online - up to {pct}% discount today only!",
    "You have won a {gift} in our lucky draw. Provide your bank details.",
    "{pct}% OFF on {product}! Limited time offer, order immediately.",
    "Dear customer, your prize of ${amount} is waiting. Confirm at {link}.",
    "Make money from home fast! Earn ${amount} weekly with no effort.",
    "Exclusive deal: {product} for just ${amount}. Act now before it expires.",
    "Your account has been suspended. Restore access via {link}.",
    "Single? Meet hot singles in your area at {link} tonight!",
    "Get {pct}% returns on investment in 24 hours - guaranteed profit!",
    "Free trial of {product} - no credit card required. Sign up at {link}.",
    "You are the lucky winner of our monthly {gift} giveaway!",
    "Payday loan approved! Cash ${amount} deposited to your account.",
    "Your package is delayed. Track your order at {link} immediately.",
    "Tonight only: {product} at {pct}% off. Don't miss this opportunity!",
    "Verify your identity to unlock ${amount} bonus credits at {link}.",
    "Hot deals on {product}! Everything must go - {pct}% off everything!",
    "Congratulations! You won a free trip to {place}, claim your tickets!",
    "Your subscription is about to expire. Renew at {link} for {pct}% off.",
]

HAM_TEMPLATES = [
    "Hi team, the meeting is moved to {time} tomorrow. Please update your calendar.",
    "Please find attached the quarterly report for your review. Thanks!",
    "Reminder: the project deadline is {date}. Let me know if you have questions.",
    "Lunch tomorrow? I booked a table at {place} at {time}.",
    "The invoice for {month} has been paid. Receipt attached.",
    "Can you review the attached document and send feedback by {date}?",
    "Standup at {time} - join the usual call link when ready.",
    "The build passed all tests. Great job everyone!",
    "Plan for the week: focus on the {product} milestone before {date}.",
    "Reminder about the team off-site on {date}. Please confirm attendance.",
    "The updated schedule is in the shared document. Check it out.",
    "Thanks for your help with the {product} issue yesterday, much appreciated.",
    "Please submit your timesheet by {time} today. Thanks!",
    "The client approved the proposal. We can start next week.",
    "Coffee machine is broken, maintenance is scheduled for {date}.",
    "Meeting notes from today's sync are shared internally. Any questions?",
    "Your access request to the repo has been granted. Welcome aboard!",
    "Q{quarter} goals are now published on the wiki. Please review.",
    "The {product} release is planned for {date}; code freeze next Friday.",
    "Good morning! Don't forget the security training before {date}.",
]

WORDS_FOR_VARIETY = [
    "iphone", "giftcard", "watches", "jewelry", "software", "courses",
    "gym membership", "streaming service", "smartwatch", "headphones",
]

PLACES = ["Hawaii", "Paris", "Bali", "Tokyo", "New York", "Rome", "Dubai"]


def _fill(template: str, spam: bool) -> str:
    """Điền biến ngẫu nhiên vào template email."""
    values = {
        "prize": random.choice(["iPhone 15", "gift card", "vacation package", "tablet"]),
        "link": random.choice(["http://bit.ly/3xY", "http://tinyurl.com/win", "http://claim-now.example"]),
        "product": random.choice(WORDS_FOR_VARIETY),
        "pct": str(random.randint(10, 90)),
        "gift": random.choice(["$100 voucher", "free cruise", "smartphone", "laptop"]),
        "amount": str(random.randint(100, 99999)),
        "place": random.choice(PLACES),
        "time": random.choice(["9:00", "10:30", "14:00", "15:45", "17:00"]),
        "date": random.choice(["Friday", "Monday next week", "Jan 15", "next month"]),
        "month": random.choice(["January", "February", "March", "July", "October"]),
        "quarter": str(random.randint(1, 4)),
    }
    return template.format(**values)


def generate_sample_dataset(rows: int, seed: int = 42) -> list[tuple[str, str]]:
    """Sinh `rows` email mẫu: ~50% spam, ~50% ham (seed cố định để tái lập)."""
    rng = random.Random(seed)
    records: list[tuple[str, str]] = []
    for index in range(rows):
        spam = index % 2 == 0
        templates = SPAM_TEMPLATES if spam else HAM_TEMPLATES
        rng.shuffle(templates)
        text = _fill(templates[0], spam)
        # Nhiễu nhỏ: thêm vài từ chung cho cả 2 lớp để TF-IDF có cơ hội học
        if rng.random() < 0.3:
            text += f" {rng.choice(['please', 'today', 'thanks', 'time', 'team'])}"
        if rng.random() < 0.05:  # 5% lẫn từ spam vào ham để model không đạt 100% giả tạo
            if not spam and rng.random() < 0.5:
                text += " win free prize now"
        records.append((text, "spam" if spam else "ham"))
    return records


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rows", type=int, default=5000, help="Số email mẫu (mặc định 5000)")
    parser.add_argument("--output", type=Path, default=Path("data/sample_emails.csv"), help="Đường dẫn CSV output")
    args = parser.parse_args()

    if args.rows < 10:
        raise SystemExit("rows phải >= 10 để có đủ 2 lớp cho train/test")

    records = generate_sample_dataset(args.rows)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(["text", "label"])
        writer.writerows(records)

    spam_count = sum(1 for _, label in records if label == "spam")
    print(f"Đã tạo {len(records)} dòng -> {args.output}")
    print(f"Spam: {spam_count}, Ham: {len(records) - spam_count}")


if __name__ == "__main__":
    main()
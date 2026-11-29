"""Hằng số tập trung cho bộ phân tích chỉ số và gợi ý ôn tập.

Nguồn sự thật duy nhất: `docs/03-api/metrics-definition.md` (mục 3).
Mọi phép so sánh ngưỡng và tính toán điểm ưu tiên đều dùng `Decimal` để đảm bảo
khớp tuyệt đối với bản tham chiếu `tests/reference_metrics.py` (NFR03).
"""

from datetime import timedelta, timezone
from decimal import Decimal

# ---- Phân loại chủ đề (metrics-definition.md mục 3, 4.3) ----
STRONG_MIN_PCT = Decimal("75")
MEDIUM_MIN_PCT = Decimal("50")
MIN_ASSESSMENTS_FOR_LABEL = 2

# ---- Xu hướng (metrics-definition.md mục 3, 4.6, 4.7) ----
WEEK_TREND_THRESHOLD = Decimal("5")
TOPIC_TREND_THRESHOLD = Decimal("10")

# ---- Điều kiện & trọng số gợi ý ôn tập (metrics-definition.md mục 3, 5.1–5.3) ----
WRONG_RATE_TRIGGER = Decimal("40")
W_LOW_AVERAGE = Decimal("0.5")
W_WRONG = Decimal("0.3")
W_DECLINE = Decimal("0.2")
DECLINE_CAP = Decimal("30")
MAX_RECOMMENDATIONS = 5

# ---- Quy ước làm tròn và múi giờ (metrics-definition.md mục 2) ----
ROUNDING_QUANTUM = Decimal("0.1")
VN_TZ = timezone(timedelta(hours=7))

__all__ = [
    "DECLINE_CAP",
    "MAX_RECOMMENDATIONS",
    "MEDIUM_MIN_PCT",
    "MIN_ASSESSMENTS_FOR_LABEL",
    "ROUNDING_QUANTUM",
    "STRONG_MIN_PCT",
    "TOPIC_TREND_THRESHOLD",
    "VN_TZ",
    "WEEK_TREND_THRESHOLD",
    "WRONG_RATE_TRIGGER",
    "W_DECLINE",
    "W_LOW_AVERAGE",
    "W_WRONG",
]

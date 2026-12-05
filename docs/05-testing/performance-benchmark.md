# Kết quả Đo Hiệu năng API (`NFR02`) – StudyLens

> Công việc W4-B3 & W5-B4 · Mục tiêu `NFR02`: mọi endpoint `GET` phản hồi **dưới 2 giây (2000 ms)** trên dữ liệu mô phỏng.
> Script tái lập: [`backend/scripts/benchmark_get_endpoints.py`](../../backend/scripts/benchmark_get_endpoints.py)

---

## 1. Môi trường kiểm thử

| Thông số | Giá trị |
|---|---|
| Hệ điều hành | Windows 11 (AMD64) |
| Python | 3.12.10 |
| SQLite | 3.49.1 |
| Số luồng CPU | 12 |
| Số lượt đo mỗi endpoint | 20 lượt (sau 1 lượt làm ấm; riêng `GET /recommendations` cold đo lần gọi tạo lười đầu tiên) |
| Bộ dữ liệu đo | Dữ liệu mô phỏng chuẩn (`seed_demo_data`, tài khoản `sv02`: 1 môn, 6 chủ đề, 18 bài đánh giá, 5 sinh viên) |
| Lệnh tái lập | `python scripts/benchmark_get_endpoints.py` (chạy từ thư mục `backend/`) |

---

## 2. Kết quả đo mới nhất (W5-B4 — Bản đóng băng M4, ngày 2026-12-06)

| Endpoint | Min (ms) | Avg (ms) | P95 (ms) | Max (ms) | Đánh giá `NFR02` (< 2000 ms) |
|---|---:|---:|---:|---:|---|
| `GET /recommendations` (cold / tạo lười lần đầu) | 44.34 | 44.34 | 44.34 | 44.34 | **ĐẠT** |
| `GET /health` | 3.02 | 3.33 | 3.55 | 3.57 | **ĐẠT** |
| `GET /auth/me` | 4.33 | 4.59 | 5.00 | 5.02 | **ĐẠT** |
| `GET /dashboard/summary` | 8.29 | 9.13 | 9.92 | 10.95 | **ĐẠT** |
| `GET /topics` | 8.59 | 8.98 | 9.38 | 9.41 | **ĐẠT** |
| `GET /topics/4/results` | 7.87 | 8.96 | 9.44 | 9.73 | **ĐẠT** |
| `GET /analysis/strengths-weaknesses` | 7.99 | 9.08 | 9.71 | 9.71 | **ĐẠT** |
| `GET /recommendations` (cached / đã lưu DB) | 4.98 | 5.90 | 6.34 | 6.41 | **ĐẠT** |
| `GET /progress/weekly` | 8.55 | 9.13 | 9.55 | 9.87 | **ĐẠT** |

### Đối chiếu với lượt đo nền W4-B3 (ngày 2026-12-05)
- Mức trung bình lượt W4-B3 dao động `3.67–10.55 ms` (`34.82 ms` cold). Sau các cập nhật hoàn thiện tuần 4–5 (đồng bộ hợp đồng, xử lý lỗi, bảo mật `jti`), mức trung bình lượt W5-B4 là `3.33–9.13 ms` (`44.34 ms` cold) — không có suy giảm hiệu năng.

---

## 3. Nhận xét tối ưu truy vấn & chỉ mục

- Toàn bộ 8 endpoint `GET` (cả bản cold lẫn cached của `/recommendations`) có thời gian phản hồi tối đa `44.34 ms` (và `< 11 ms` ở trạng thái vận hành thường), thấp hơn ngưỡng mục tiêu `2000 ms` trên **45 lần**.
- Tầng dịch vụ `load_student_course_data()` sử dụng 5 truy vấn đọc hàng loạt (không có lỗi N+1 query), tận dụng các chỉ mục đã thiết kế sẵn trong `schema.sql` (`idx_assessments_topic_week`, `idx_results_user_completed`, `idx_results_assessment`, `idx_recs_user_current_rank`, `uq_recs_current`).
- Không cần bổ sung chỉ mục mới hay sửa migration ở quy mô MVP.

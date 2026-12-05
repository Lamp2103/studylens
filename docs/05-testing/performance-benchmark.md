# Kết quả Đo Hiệu năng API (`NFR02`) – StudyLens

> Công việc W4-B3 · Mục tiêu `NFR02`: mọi endpoint `GET` phản hồi **dưới 2 giây (2000 ms)** trên dữ liệu mô phỏng.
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

## 2. Kết quả đo thực tế

| Endpoint | Min (ms) | Avg (ms) | P95 (ms) | Max (ms) | Đánh giá `NFR02` (< 2000 ms) |
|---|---:|---:|---:|---:|---|
| `GET /recommendations` (cold / tạo lười lần đầu) | 34.82 | 34.82 | 34.82 | 34.82 | **ĐẠT** |
| `GET /health` | 2.90 | 3.67 | 4.19 | 4.24 | **ĐẠT** |
| `GET /auth/me` | 4.46 | 5.22 | 5.99 | 6.20 | **ĐẠT** |
| `GET /dashboard/summary` | 9.15 | 10.32 | 11.29 | 11.69 | **ĐẠT** |
| `GET /topics` | 9.53 | 10.55 | 11.05 | 11.13 | **ĐẠT** |
| `GET /topics/4/results` | 8.90 | 10.32 | 10.63 | 11.27 | **ĐẠT** |
| `GET /analysis/strengths-weaknesses` | 8.25 | 10.41 | 11.14 | 11.21 | **ĐẠT** |
| `GET /recommendations` (cached / đã lưu DB) | 6.35 | 6.87 | 7.28 | 7.32 | **ĐẠT** |
| `GET /progress/weekly` | 9.69 | 10.44 | 10.98 | 11.18 | **ĐẠT** |

---

## 3. Nhận xét tối ưu truy vấn & chỉ mục

- Toàn bộ 8 endpoint `GET` (cả bản cold lẫn cached của `/recommendations`) có thời gian phản hồi tối đa `34.82 ms`, thấp hơn ngưỡng mục tiêu `2000 ms` trên **57 lần**.
- Tầng dịch vụ `load_student_course_data()` sử dụng 5 truy vấn đọc hàng loạt (không có lỗi N+1 query), tận dụng các chỉ mục đã thiết kế sẵn trong `schema.sql` (`idx_assessments_topic_week`, `idx_results_user_completed`, `idx_results_assessment`, `idx_recs_user_current_rank`, `uq_recs_current`).
- Không cần bổ sung chỉ mục mới hay sửa migration ở quy mô MVP.

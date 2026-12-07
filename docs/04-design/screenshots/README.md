# Bộ ảnh chụp màn hình StudyLens cho Báo cáo Cuối kỳ (W5-A6)

Thư mục này lưu bộ **5 ảnh chụp màn hình ứng dụng thực tế** (chụp từ tài khoản mô phỏng `sv02` / `Demo@123` sau khi chạy `python -m app.seed.seed_data --reset` ở độ phân giải desktop `1440×900`, zoom `100%`).

## Danh mục file ảnh chuẩn

| File ảnh | Màn hình | Đường dẫn | Mục báo cáo dự kiến |
|---|---|---|---|
| `01-login.png` | Đăng nhập | `http://127.0.0.1:5173/login` | Chương Thiết kế & Triển khai – Xác thực (`FR01`, `NFR07`) |
| `02-dashboard.png` | Dashboard tổng quan | `http://127.0.0.1:5173/` | Chương Thiết kế & Triển khai – Tổng quan & Phân tích (`FR02`, `FR04`) |
| `03-topic-detail.png` | Chi tiết chủ đề (*Cây nhị phân*) | `http://127.0.0.1:5173/topics/4` | Chương Thiết kế & Triển khai – Lịch sử & Nhập kết quả (`FR03`, `FR08`) |
| `04-weekly-progress.png` | Tiến bộ theo tuần | `http://127.0.0.1:5173/progress/weekly` | Chương Thiết kế & Triển khai – Xu hướng theo tuần (`FR07`) |
| `05-recommendations.png` | Gợi ý ôn tập cá nhân hóa | `http://127.0.0.1:5173/recommendations` | Chương Thiết kế & Triển khai – Gợi ý có giải thích (`FR05`, `FR06`, `NFR05`) |

> Xem hướng dẫn đầy đủ cách khởi chạy, reset dữ liệu và quy chuẩn chụp ảnh tại [`docs/05-testing/demo-and-usability-setup.md`](../../05-testing/demo-and-usability-setup.md).

# ⚡ SETUP 1 CHẠM — KTCS Hub 6 Tinh Hoa Toàn Cầu V02 — Trọn Bộ 1 Chạm

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ mở lẻ từng công cụ rời rạc sang 1 bảng điều khiển quản lý trọn bộ 6 ứng dụng toàn cầu
- **Tiết kiệm ước tính:** ~10 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `core/run_all_daemons.py` | **Địa chỉ:** http://127.0.0.1:8100/
- **Yêu cầu hệ thống:** python, ffmpeg
- **Gói Python (`python -m pip`):** PyMuPDF, Pillow, qrcode, PyYAML
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Bảng điều khiển trung tâm cổng 8100 khởi động & giám sát đồng thời cả 6 Tinh Hoa Toàn Cầu V02 (Stirling-PDF 8101, Actual Budget 8102, Memos 8103, Excalidraw 8104, LosslessCut 8105, OpenHabitTracker 8106) với 1 file chạy duy nhất.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `python "core\run_all_daemons.py"`
- Tự kiểm chứng: `Kiem tra 7/7 cong 8100-8106 tra /api/health HTTP 200 OK.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

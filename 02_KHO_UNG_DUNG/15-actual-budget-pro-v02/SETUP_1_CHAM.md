# ⚡ SETUP 1 CHẠM — Actual Budget Pro V02 — 5 Hũ Tài Chính Gia Đình

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ chi tiêu rối ren cuối tháng hết tiền sang an tâm quản lý 5 Hũ tài chính tại máy
- **Tiết kiệm ước tính:** ~5 giờ/tuần | **Trụ cột:** Tâm
- **Điểm chạy chính:** `core/actual_budget_server.py` | **Địa chỉ:** http://127.0.0.1:8102/
- **Yêu cầu hệ thống:** python
- **Gói Python (`python -m pip`):** Không cần cài thêm gói Python ngoài
- **Nguồn gốc mã nguồn mở:** https://github.com/actualbudget/actual
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Local-First Envelope Budgeting bằng Python + SQLite (không cần Node.js): 5 Hũ KTCS, đa tài khoản, Split giao dịch, đối chiếu Reconcile, lịch định kỳ Schedules, quy tắc Rules, biểu đồ 6 tháng, Net Worth, xuất/nhập CSV UTF-8 BOM & Backup JSON. Kế thừa actualbudget/actual.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `python "core\actual_budget_server.py"`
- Tự kiểm chứng: `Kiem tra http://127.0.0.1:8102/api/health tra 200 OK & SQLite tao dung trong KTCS_BI_MAT_CA_NHAN/actual_data/.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

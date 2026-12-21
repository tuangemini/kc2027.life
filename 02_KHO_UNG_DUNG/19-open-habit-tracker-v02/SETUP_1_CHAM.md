# ⚡ SETUP 1 CHẠM — OpenHabitTracker Pro V02 — Kỷ Luật Thân – Tâm – Trí

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ quyết tâm đầu tuần rồi bỏ dở sang giữ vững chuỗi thói quen sáng Vrace & đọc sách
- **Tiết kiệm ước tính:** ~4 giờ/tuần | **Trụ cột:** Thân
- **Điểm chạy chính:** `core/open_habit_tracker_server.py` | **Địa chỉ:** http://127.0.0.1:8106/
- **Yêu cầu hệ thống:** python
- **Gói Python (`python -m pip`):** PyYAML
- **Nguồn gốc mã nguồn mở:** https://github.com/Jinjinov/OpenHabitTracker
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Đủ 3 thực thể Habits + Tasks + Markdown Notes: tỷ lệ Overdue %, 11 kiểu sắp xếp, biểu đồ theo thứ & Top 10 chuỗi ngày, Thùng rác khôi phục, Pomodoro 25 phút, xuất JSON/YAML/TSV/Markdown, 5 thói quen mẫu KTCS. Kế thừa Jinjinov/OpenHabitTracker.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `python "core\open_habit_tracker_server.py"`
- Tự kiểm chứng: `Kiem tra http://127.0.0.1:8106/api/health tra 200 OK & du 3 thuc the Habits + Tasks + Notes.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

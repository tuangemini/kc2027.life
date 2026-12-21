# ⚡ SETUP 1 CHẠM — Memos Pro V02 — Sổ Tay Nhật Ký Biết Ơn & Ô 2

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ ý tưởng rơi rụng khắp Zalo sang sổ tay tri thức & biết ơn riêng tư tìm lại 1 giây
- **Tiết kiệm ước tính:** ~5 giờ/tuần | **Trụ cột:** Tâm
- **Điểm chạy chính:** `core/memos_local_server.py` | **Địa chỉ:** http://127.0.0.1:8103/
- **Yêu cầu hệ thống:** python
- **Gói Python (`python -m pip`):** Không cần cài thêm gói Python ngoài
- **Nguồn gốc mã nguồn mở:** https://github.com/usememos/memos
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Timeline cá nhân SQLite chống chặn WinError 4551: Heatmap 91 ngày, Markdown & Checklist bấm tick trực tiếp, Visibility, Comments, Relations/Backlinks, Resources, REST API /api/v1/memos, 5 Preset (Biết Ơn, Ô 2, Sách hay, Reels 60s, Đúc kết). Kế thừa usememos/memos.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `python "core\memos_local_server.py"`
- Tự kiểm chứng: `Kiem tra http://127.0.0.1:8103/api/health va /api/v1/memos tra 200 OK.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

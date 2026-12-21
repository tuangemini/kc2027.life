# ⚡ SETUP 1 CHẠM — Excalidraw Studio V02 — Bảng Vẽ Sơ Đồ & Demo Zoom

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ slide chữ dày khó hiểu sang vẽ sơ đồ tư duy trực quan ký tên Từ Tâm trong 60 giây
- **Tiết kiệm ước tính:** ~6 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `core/excalidraw_studio_server.py` | **Địa chỉ:** http://127.0.0.1:8104/
- **Yêu cầu hệ thống:** python
- **Gói Python (`python -m pip`):** Không cần cài thêm gói Python ngoài
- **Nguồn gốc mã nguồn mở:** https://github.com/excalidraw/excalidraw
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Nạp sẵn 5 mẫu sơ đồ KTCSxAI, 8 icon SVG offline (Zalo, Messenger, Facebook, YouTube, Gemini, AI, Drive, Kim cương), đủ công cụ vẽ gốc + Frame + Eraser + Mermaid + Biểu đồ CSV + Minimap + Ctrl+K + Xuất SVG/PNG ký tên + Con trỏ Laser Zoom đỏ. Kế thừa excalidraw/excalidraw.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `python "core\excalidraw_studio_server.py"`
- Tự kiểm chứng: `Kiem tra http://127.0.0.1:8104/api/health tra 200 OK, nap du 5 mau & 8 icon SVG offline.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

# ⚡ SETUP 1 CHẠM — NeonClipping Cắt Clip & Phụ Đề Thông Minh

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ cắt video thủ công tốn sức sang trích xuất clip dọc kèm phụ đề chuẩn xác
- **Tiết kiệm ước tính:** ~10 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `app.py` | **Địa chỉ:** http://127.0.0.1:8770/
- **Yêu cầu hệ thống:** python, ffmpeg
- **Gói Python (`python -m pip`):** fastapi, uvicorn, python-multipart, yt-dlp, numpy, Pillow, faster-whisper, opencv-python-headless, streamlink, pytchat, av, static-ffmpeg
- **Kho lưu trữ:** Tầng **Diamond xAI 2027**: file mẫu mở tại `tuangemini/kc2027.life`; mã nguồn chuyên sâu nằm tại kho Private `tuangemini/diamond-xai-2027-vault` (liên hệ Zalo `+8493333369` / Telegram `@TuanTuTe_AI_bot`). Ứng dụng Public thay thế nếu chưa có quyền: `18-lossless-cut-studio-v02`.

## 1. Công dụng ngắn gọn
Bộ công cụ cắt ghép video ngắn, tự động bắt khoảnh khắc đắt giá và đóng gói xuất bản đa kênh dành riêng cho máy CPU-only.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `python "app.py"`
- Tự kiểm chứng: `Kiem tra http://127.0.0.1:8770/ tra HTTP 200.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

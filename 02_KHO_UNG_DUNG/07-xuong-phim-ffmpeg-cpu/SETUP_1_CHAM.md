# ⚡ SETUP 1 CHẠM — Xưởng Phim FFmpeg Tách Lớp CPU-Only

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ chờ máy treo hàng giờ sang dựng phim H.264 48kHz mượt mà không cần GPU rời
- **Tiết kiệm ước tính:** ~12 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `1130_Xuong_Phim_Tu_Hoc_CPU_V01.py` | **Địa chỉ:** Không cần mở cổng cục bộ
- **Yêu cầu hệ thống:** python, ffmpeg
- **Gói Python (`python -m pip`):** edge-tts, python-dotenv, google-genai, gTTS, requests
- **Kho lưu trữ:** Tầng **Diamond xAI 2027**: file mẫu mở tại `tuangemini/kc2027.life`; mã nguồn chuyên sâu nằm tại kho Private `tuangemini/diamond-xai-2027-vault` (liên hệ Zalo `+8493333369` / Telegram `@TuanTuTe_AI_bot`). Ứng dụng Public thay thế nếu chưa có quyền: `13-xuong-phim-ai-tron-goi-v700-pro`.

## 1. Công dụng ngắn gọn
Đóng gói chuẩn tách lớp cache FFmpeg (libx264 High@L4.1 + AAC 48kHz) kèm Edge-TTS và phím dừng khẩn cấp Ctrl+Shift+Q.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `python "1130_Xuong_Phim_Tu_Hoc_CPU_V01.py" --probe-cdp`
- Tự kiểm chứng: `python "1130_Xuong_Phim_Tu_Hoc_CPU_V01.py" --probe-cdp`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

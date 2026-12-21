# ⚡ SETUP 1 CHẠM — Xưởng Phim AI Trọn Gói V700 Pro (1 Lệnh Ra Phim Hoàn Chỉnh)

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ loay hoay dựng phim nhiều phần mềm sang ra đúng 1 lệnh có phim trọn vẹn kịch bản, cảnh quay, nhạc, thuyết minh và phụ đề
- **Tiết kiệm ước tính:** ~14 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `core/studio_app.py` | **Địa chỉ:** http://127.0.0.1:7904/
- **Yêu cầu hệ thống:** python-3.12, ffmpeg
- **Gói Python (`python -m pip`):** customtkinter, python-dotenv, edge-tts, requests, Pillow, websocket-client, google-genai, gTTS
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Kết hợp lõi KTCS_AI_Film_Studio_V700 và dây chuyền điện ảnh mới nhất (tốc độ động theo bối cảnh, chống lặp cảnh MD5, Edge-TTS song thoại, nhạc nền Auto-Ducking, phụ đề Kem Ấm 200% và phòng chiếu web 1 chạm trên Windows CPU-only).

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `python "core\studio_app.py"`
- Tự kiểm chứng: `python -c "import sys; sys.path.insert(0, 'core'); import config, psychology_engine, video_engine, audio_post_engine, ktcs_unified_tts; print('OK')"`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

---
name: lam-phim-ai-tron-goi-ktcs
description: Tự động hóa trọn gói 5 bước làm phim tiếng Việt từ 1 câu lệnh trên Google Antigravity (Windows CPU-only) dựa trên bộ nâng cấp V700 Pro (13-xuong-phim-ai-tron-goi-v700-pro): Viết kịch bản -> Tạo video từng phân cảnh -> Thuyết minh tiếng Việt song thoại -> Ghép nhạc nền Auto-Ducking -> Phụ đề 200% hoàn chỉnh & mở Phòng Chiếu.
---

# KỸ NĂNG LÀM PHIM AI TRỌN GÓI V700 PRO (1 LỆNH RA PHIM HOÀN CHỈNH)

Khi học viên ra lệnh *"Hãy làm cho tôi một bộ phim/video về chủ đề [CHỦ ĐỀ]"* hoặc gọi `/lam-phim-ai-tron-goi-ktcs`, thực hiện tự động trọn gói 5 bước từ `02_KHO_UNG_DUNG/13-xuong-phim-ai-tron-goi-v700-pro/`:

1. **Bước 1 — Viết kịch bản JSON trường tồn (Evergreen):**
   - Dựa trên mẫu `core/kich_ban_mau_v700_pro.json`, sinh kịch bản mới lưu tại `custom/kich_ban_cua_toi.json` (tuyệt đối không ghi đè `core/`).
   - Không ghi ngày/tháng/năm cụ thể trong lời thoại hay phụ đề; giữ văn phong ấm áp cho tuổi 38–58; phát âm chuẩn `KTCS` thành `Kiến Tạo Cuộc Sống`, `xAI` thành `ích ây ai`.
2. **Bước 2 — Tạo video từng phân cảnh 16:9 (Chuyển động thật, chống lặp cảnh):**
   - Dùng cổng Chrome sạch `9230+` (`Mo_Chrome_Cong_9230.bat`) kết nối Google Flow hoặc kho clip 16:9 độc lập MD5 (`0` lặp cảnh, cấm `-stream_loop -1`).
   - Áp dụng tốc độ động chuẩn điện ảnh theo bối cảnh (`0.50x–0.65x` tĩnh tại, `0.65x–0.80x` truyền cảm hứng, `0.85x–1.00x` đời thực, `0.95x–1.15x` năng lượng) và ghép thêm B-roll bằng `xfade=fade:duration=0.6` nếu cần khớp thời lượng.
3. **Bước 3 — Thuyết minh tiếng Việt song thoại:**
   - Dùng `core/ktcs_unified_tts.py` với `edge-tts` (`vi-VN-NamMinhNeural` & `vi-VN-HoaiMyNeural`, truyền `rate="+0%"` và chỉnh nhịp bằng FFmpeg `atempo`).
4. **Bước 4 — Hòa âm nhạc nền & Phụ đề 200% Kem Ấm:**
   - Dùng `core/audio_post_engine.py` hòa âm nhạc nền cảm xúc có Auto-Ducking, chuẩn hóa `aformat=48000Hz stereo` + `AAC 192k`.
   - Gắn phụ đề cỡ lớn 200% màu Kem Ấm (`#FFF3D6`), cân 2 dòng không rớt từ mồ côi.
5. **Bước 5 — Xuất phim hoàn chỉnh CPU-only & Mở Phòng Chiếu:**
   - Mã hóa `H.264 High@L4.1`, `yuv420p`, `CRF 18`, `-maxrate 8M -bufsize 16M`, `+faststart`, xuất thẳng sang `D:\Video\YYYY-MM-DD\<Ten_Phim>\`.
   - Khởi chạy phòng chiếu `core/server_xem_phim_7904.py` để học viên bấm xem toàn màn hình và mở thư mục chứa file ngay bằng 1 chạm.
   - Mọi bước đều hỗ trợ phím dừng khẩn cấp **`Ctrl + Shift + Q`**.

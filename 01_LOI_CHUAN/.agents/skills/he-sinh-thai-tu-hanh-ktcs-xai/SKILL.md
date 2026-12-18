---
name: he-sinh-thai-tu-hanh-ktcs-xai
description: Điều phối hệ sinh thái tự hành KTCS xAI (Tuấn Tử Tế) trên CPU-only: kho tri thức tự học SQLite, xưởng phim chuyển động Google Flow CDP 9230+, cầu nối Facebook/Zalo OA (+8493333369)/Website/Workspace MCP (8765), và Phòng Chiếu 7897.
---

# Hệ Sinh Thái Tự Hành KTCS xAI (`1130_*_V01`)

## Khi nào sử dụng
Khi Ông chủ Tuấn Tử Tế cần vận hành, kiểm thử hoặc mở rộng toàn bộ hệ sinh thái phục vụ học viên 38–58 tuổi (khỏe Thân Vrace 05:30, an Tâm, sáng Trí AI nhàn thân, gieo di sản).

## Cụm công cụ chuẩn tại `C:\Users\PC\Downloads\REMOTE CHROME\`
1. **`1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01.py`** & **`1130_Kho_Tri_Thuc_Tu_Hoc_V01.db`**:
   - Kho SQLite WAL lưu bài học, nhật ký render, cache FFmpeg (`ffmpeg_layer_cache`), khóa ngân sách `$300 Google Cloud` (`spent_usd = $0` mặc định, ưu tiên Rule/SQLite -> Ollama `qwen2.5:1.5b` CPU-only -> MCP cục bộ).
   - Bộ kiểm duyệt tiếng Việt (`validate_ktcs_copy`): cấm `"Thầy"` (dùng `Tuấn Tử Tế`), cấm `>` / `->` / `"dấu lớn"`, `to_tts_speech` đổi `KTCSxAI` thành `Kiến Tạo Cuộc Sống ích ây ai` (không dấu phẩy), khóa từ mồ côi `\u00a0`.
   - Hỗ trợ luồng Cá nhân hóa (`mode="personalized"`) và luồng Tạm thời (`mode="ephemeral"`, `0` dòng ghi SQLite).
2. **`1130_Xuong_Phim_Tu_Hoc_CPU_V01.py`**:
   - Quét Google Flow CDP `9230+` (loại trừ `RotateCookiesPage`, tự dừng nếu gặp `AUTH_REQUIRED`), xuất phim 3 lớp có cache (`bg_layer` + `audio_layer` Edge-TTS `rate="+0%"` + `sub_layer` `Segoe UI 50px #FFF3D6`).
   - Chuẩn Quadro M4000: `H.264 High@L4.1`, `yuv420p`, `CRF 18`, `maxrate 8M`, `AAC 48000 Hz Stereo 192k`, `+faststart`, song song `WebM (VP8 + Opus)` và Poster, 100% clip nguồn MD5 độc lập (không `-stream_loop -1`), tự đồng bộ shortcut `Video_Da_Xuat_O_D\YYYYMMDD\`.
3. **`1130_Ket_Noi_Da_Kenh_KTCS_V01.py`**:
   - Đối soát an toàn (`--dry-run`) hàng đợi Facebook Reels (`D:\Video\KTCS_xAI_Moi_San_Xuat\`) chống trùng lặp, Zalo OA `+8493333369` (`http://127.0.0.1:7893/`), Website & Giáo án phổ thông (`http://127.0.0.1:7895/`), và Workspace MCP (`http://127.0.0.1:8765/`).
4. **`1130_Trung_Tam_Dieu_Phoi_Web_V01.py`** (`http://127.0.0.1:7897/`):
   - Máy chủ `ThreadingHTTPServer` (`HEAD`, `CORS`, `Range 206`, `Cache-Control: no-store`) phục vụ Phòng Chiếu 2-luồng WebM/MP4 và bảng điều phối 1 chạm.
5. **An toàn:** Luôn nạp biến `OLLAMA_LLM_LIBRARY=cpu`, `OLLAMA_VULKAN=false`, `CUDA_VISIBLE_DEVICES=-1`, `OLLAMA_NUM_GPU=0` và hỗ trợ `Ctrl + Shift + Q` / `STOP_NOW.flag`.

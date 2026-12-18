---
name: phim-trung-nien-ktcs-xai
description: Quy trình sản xuất & dựng phim CPU-only (libx264) cho người trung niên (38–58 tuổi) của Tuấn Tử Tế (KTCSxAI) với SQLite KB, Ollama CPU-only, phụ đề 200% Vàng Kem Ấm chống từ mồ côi và phím dừng Ctrl+Shift+Q.
---

# KỸ NĂNG DỰNG PHIM NGƯỜI TRUNG NIÊN (38–58 TUỔI) — KTCSxAI

## 1. Tài nguyên chuẩn
- Script chính (tăng tiến V02/V03 khi nâng cấp, không ghi đè bản đang chạy): `C:\Users\PC\Downloads\REMOTE CHROME\1125_Phim_Trung_Nien_V01.py`
- Khởi chạy 1 chạm CPU-only: `C:\Users\PC\Downloads\REMOTE CHROME\1125_CHAY_PHIM_TRUNG_NIEN_V01.bat`
- Kho tri thức SQLite UTF-8 (WAL): `C:\Users\PC\Downloads\REMOTE CHROME\1125_Phim_Trung_Nien_V01.db`
- Thành phẩm xuất chuẩn ổ `D:\` + shortcut `Videos` & `Video_Da_Xuat_O_D\`: `D:\Video\KTCS_xAI_Moi_San_Xuat\<YYYYMMDD>\Video_Ngan\KTCSxAI\`

## 2. Bài học thực tế đã kiểm chứng
1. **Tiết kiệm hạn mức 100% & CPU-only mượt mà:** Tái sử dụng trực tiếp các clip trung niên 38–58 tuổi & chân dung Master **Tuấn Tử Tế** đã có trên ổ `D:\`, render qua FFmpeg `-c:v libx264 -preset veryfast -crf 19..20` không cần GPU rời NVIDIA.
2. **Ollama `qwen2.5:1.5b` CPU-only & lọc an toàn:** Luôn đặt `OLLAMA_LLM_LIBRARY=cpu`, `OLLAMA_VULKAN=false`, `CUDA_VISIBLE_DEVICES=-1`, `OLLAMA_NUM_GPU=0`; cấm CJK và tên dấu thô (`dấu lớn`, `>`, `->`, `==>`), ưu tiên vần điệu & phép đối (`Từ... sang...`).
3. **Phát âm & Phụ đề chuẩn thương hiệu:** TTS tự đổi `KTCS` -> `Kiến Tạo Cuộc Sống`, `xAI` -> `ích, ây ai` (có dự phòng `gTTS` khi Edge-TTS giới hạn); phụ đề **200% Vàng Kem Ấm (`#FFF3D6` / `&H00D6F3FF`)** cân 2 dòng + `NBSP` (`\u00a0`) chống rớt từ mồ côi.
4. **An toàn vận hành:** Phím dừng khẩn cấp `Ctrl + Shift + Q` + `STOP_NOW.flag`; dò soát CDP `9230+` thuần DOM/API, tự dừng nếu gặp xác thực; tránh `SyntaxWarning` chuỗi `\V` trong docstring bằng raw docstring `r"""..."""`.

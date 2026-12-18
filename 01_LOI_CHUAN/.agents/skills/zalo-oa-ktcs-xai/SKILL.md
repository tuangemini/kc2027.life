---
name: zalo-oa-ktcs-xai
description: Kịch bản phản hồi từ khóa, lịch nhắc chống trùng lặp SQLite, Ollama CPU-only và đối soát CDP 9230+ cho Zalo OA +8493333369 (kết nối 0935836868) của Kiến Tạo Cuộc Sống xAI.
---

# KỸ NĂNG ZALO OA (+8493333369) — KIẾN TẠO CUỘC SỐNG xAI

## 1. Tài nguyên chuẩn
- Script chính (không ghi đè bản đang chạy, tăng V02/V03 khi nâng cấp): `C:\Users\PC\Downloads\REMOTE CHROME\1125_Zalo_OA_Kich_Ban_V01.py`
- Cấu hình: `C:\Users\PC\Downloads\REMOTE CHROME\1125_Zalo_OA_Kich_Ban_V01_config.json`
- SQLite UTF-8 & Nhật ký JSON: `1125_Zalo_OA_Kich_Ban_V01.db`, `1125_Zalo_OA_Kich_Ban_V01_journal.json`
- Khởi chạy 1 chạm: `C:\Users\PC\Downloads\REMOTE CHROME\1125_CHAY_ZALO_OA_KICH_BAN_V01.bat`
- Thư mục đồng bộ: `C:\Users\PC\Downloads\00_ANTIGRAVITY\Zalo OA\` và `D:\Google Antigravity\Zalo_OA\`

## 2. Bài học thực tế đã kiểm chứng (Chạy chuẩn ngay từ đầu)
1. **Tăng tốc Ollama `qwen2.5:1.5b` trên máy không có GPU NVIDIA:** Luôn đặt `OLLAMA_LLM_LIBRARY=cpu`, `OLLAMA_VULKAN=false`, `CUDA_VISIBLE_DEVICES=-1`, `OLLAMA_NUM_GPU=0` trước khi chạy `ollama serve`. Thời gian sẵn sàng giảm từ `~10.4s` xuống `~1s` và tránh treo dò GPU.
2. **Chống bắt nhầm từ khóa tiếng Việt:** Dùng regex ranh giới từ (`(?<!\w)...(?!\w)`) ưu tiên khớp có dấu trước. Không ghép thô `"tam"` khi câu có dấu `"tạm biệt"`, không ghép `"ai"` khi câu là `"có ai ở đây không"`.
3. **Bảo vệ đầu ra `qwen2.5:1.5b`:** Luôn lọc ký tự CJK (`[\u4e00-\u9fff]`), cấm tên dấu suy luận (`dấu lớn`, `>`, `->`, `**`), bắt buộc có phép đối `từ... sang...`; nếu không đạt thì hạ tầng tự chuyển về mẫu ấm áp chuẩn.
4. **Chống rớt từ mồ côi trên màn hình điện thoại (36–44 ký tự):** Dùng `NBSP` (`\u00a0`) nối cặp từ cuối mỗi đoạn và nối `OA\u00a0+8493333369` / `Zalo\u00a00935836868` để số điện thoại không bị rớt đứng một mình ở đầu dòng mới.
5. **An toàn vận hành & CDP:** Chống trùng lịch nhắc bằng khóa `UNIQUE(dedup_key)` trong SQLite; đối soát CDP `9230+` thuần DOM/Selector (tự dừng ngay `AUTH_REQUIRED` khi gặp QR/đăng nhập); hỗ trợ `Ctrl + Shift + Q` và `STOP_NOW.flag`. Tuyệt đối không chạy vòng lặp `agy -p`.

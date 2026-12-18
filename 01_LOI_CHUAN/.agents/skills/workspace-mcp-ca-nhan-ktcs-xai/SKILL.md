---
name: workspace-mcp-ca-nhan-ktcs-xai
description: Điều phối Google Workspace MCP (7 dịch vụ) & Trí tuệ Cá nhân hóa cho Tuấn Tử Tế (KTCS xAI), tách biệt luồng Cá nhân hóa và luồng Tạm thời/Riêng tư trên CPU-only.
---

# Kỹ năng Google Workspace MCP & Trí tuệ Cá nhân hóa (KTCS xAI)

## 1. Tệp vận hành chuẩn (`C:\Users\PC\Downloads\REMOTE CHROME`)
- **Bộ điều phối chính:** `1129_Workspace_MCP_Ca_Nhan_V01.py` (cổng `8765`, MCP JSON-RPC 2.0 `/mcp`, `/sse`, `/tools`, `/api/health`, dashboard `/`, và `--stdio`).
- **Cấu hình:** `1129_Workspace_MCP_Ca_Nhan_V01_config.json` (không chứa bí mật cứng).
- **Kho tri thức & cache SQLite:** `1129_Workspace_MCP_Ca_Nhan_V01.db` (WAL mode).
- **Chạy 1 chạm CPU-only:** `1129_CHAY_WORKSPACE_MCP_CA_NHAN_V01.bat`.

## 2. Phân quyền 7 dịch vụ Google Workspace & Tiết kiệm Token
- `drive`: `READ_ONLY` (đọc chỉ đọc `VIDEO REELS CMH\token.json` vào RAM, không ghi đè file gốc; cache SQLite TTL 300s).
- `gmail`: `DRAFT_ONLY` (chỉ đọc hoặc lưu nháp, tuyệt đối không tự gửi thư).
- `docs`, `sheets`, `slides`, `calendar`, `tasks`: `READ_AND_LOCAL_CACHE` (ưu tiên cache cục bộ SQLite; tự báo `scope_upgrade_needed` an toàn nếu chưa cấp scope OAuth mở rộng).

## 3. Phân tách Luồng Cá nhân hóa vs Luồng Tạm thời (Ephemeral)
- **Cá nhân hóa (`personal_intelligence_reply`):** Nạp hồ sơ Tuấn Tử Tế, nhịp Vrace `05:30`, lớp tối Thứ Tư & Thứ Bảy `20:00`, học viên 38–58 tuổi, tài liệu SQLite KB và ghi `interaction_logs`.
- **Tạm thời / Riêng tư (`ephemeral_private_reply` hoặc `--ephemeral`):** Tách biệt 100% trong RAM; không nạp hồ sơ, không truy vấn Drive/Gmail, không ghi SQLite hay log đĩa.

## 4. Chuẩn văn phong & An toàn bắt buộc
- Phép đối **`từ... sang...`**, ấm áp, giàu vần điệu; **cấm dùng chữ `"Thầy"`** (chỉ dùng `Tuấn Tử Tế`); **cấm ký hiệu/tên dấu suy luận thô** (`>`, `->`, `"dấu lớn"`).
- Khóa từ mồ côi bằng `\u00a0` ở cuối câu/tiêu đề.
- Ollama `qwen2.5:1.5b` (`127.0.0.1:11434`) ép CPU-only (`OLLAMA_LLM_LIBRARY=cpu`, `OLLAMA_VULKAN=false`, `CUDA_VISIBLE_DEVICES=-1`); phím dừng khẩn cấp **`Ctrl + Shift + Q`**.

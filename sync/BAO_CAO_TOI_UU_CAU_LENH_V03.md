# BÁO CÁO TỐI ƯU SÂU CÂU LỆNH KÉO & TẠO ỨNG DỤNG `kc2027.life` (CHUẨN V3 — 20 ỨNG DỤNG)

> **Ngày hoàn tất:** 2026-12-21  
> **Người khởi xướng:** Tuấn Tử Tế Từ Tâm — Kiến Tạo Cuộc Sống xAI (`Diamond xAI 2027`)  
> **Kết quả kiểm định 4 lớp:** **ĐẠT 4/4 (100%)** • **Cổng Soi Đèn Bảo Mật 3 Lớp (`--strict-portable`):** `PUB 427/427 XANH` (0 L1, 0 L2, 0 L3) • `PRIV 747/747 XANH` (0 L1, 0 L2, 0 L3)

---

## 1. Các lỗi gốc rễ đã phát hiện & xử lý triệt để

1. **Loại bỏ toàn bộ đường dẫn cứng máy chủ sở hữu (`D:\Google Antigravity` / `C:\Users\PC`):**
   - Sửa `02-bai-giang-html-4d-ktcs` (`audit_lecture.py`, `template_index.html`, `ktcs_engine.js`), `11-tro-ly-zalo-oa-tu-te` (`1125_Zalo_OA_Kich_Ban_V01.py`), `12-xuong-reels-ai-v42-va-workspace-mcp` (`1129_Workspace_MCP_Ca_Nhan_V01.py`) sang cơ chế di động `_ktcs_portable_root()` (tự chọn `D:\KTCS_Diamond_2027` nếu có ổ `D:\`, ngược lại `%USERPROFILE%\KTCS_Diamond_2027`).
   - Mở rộng Lớp 3 của `1218_Soi_Den_Bao_Mat_V01.py` quét cả `.html` và chuỗi `D:\Google Antigravity`.
2. **Sửa triệt để App `04-website-ca-nhan-di-san` (trước đây gọi repo chết 404 & đòi `gh` CLI):**
   - Dựng mới `website_di_san_mau.html` độc lập theo chuẩn **Tảng Băng Trôi 2 Chế Độ (`Nhàn Thân ↔ Mở Rộng Chuyên Sâu`)**, `Be Vietnam Pro`, `>=18px`, `A-/A+`, `❓ Hướng Dẫn 60s vi-VN`, `↩️ Mặc Định`, xuất `index.html` sạch không cần `git`/`gh`.
   - Nâng cấp `Create-WebFromTemplate.ps1` hỗ trợ `-DryRun` và chạy mượt khi không có `gh`.
3. **Sửa `core/requirements.txt` & `chay_ung_dung.bat` cho toàn bộ 20 ứng dụng:**
   - Đồng bộ đúng 100% thư viện thật theo AST `import` (sửa lỗi thiếu `customtkinter`, `python-dotenv`, `google-genai`, `gTTS` ở V700 Pro `13` và thiếu `fastapi`/`uvicorn`/`edge-tts`/`Pillow` ở `02`).
   - Nâng cấp mọi `chay_ung_dung.bat` từ chỉ chạy `--help` sang kiểm tra Python, tự cài gói thiếu bằng `python -m pip install --user -r core\requirements.txt` (cấm `pip.exe`), đặt biến CPU-only, tự mở trình duyệt tới đúng cổng và nhắc `Ctrl + Shift + Q`.
4. **Dọn sạch `__pycache__` & chặn vĩnh viễn trong `1218_Tong_Kho_GitHub_kc2027_AllInOne_V01.py`.**
5. **Đóng gói di động trọn bộ 6 Tinh Hoa Toàn Cầu V02 + KTCS Hub V02 (Apps `14`–`20`, nâng kho lên 20 ứng dụng Public+Diamond):**
   - `14-stirling-pdf-pro-v02` (`8101`), `15-actual-budget-pro-v02` (`8102`), `16-memos-pro-v02` (`8103`), `17-excalidraw-studio-v02` (`8104`), `18-lossless-cut-studio-v02` (`8105`), `19-open-habit-tracker-v02` (`8106`), `20-ktcs-hub-6-tinh-hoa-v02` (`8100`).
   - `0` binary nặng `.exe`/`.7z`/`.db` trong Git; hỗ trợ `KTCS_PORT` / `KTCS_SECRET_DIR` / `KTCS_VIDEO_DIR` di động trên mọi máy Windows.
6. **Nâng cấp Động Cơ Câu Lệnh V3 (7 Lớp Tự Chữa Lỗi) trong `1218_GPS_Github_kc2027_V01.py` & bảo toàn vĩnh viễn `iceberg_standard` trong `1218_DanhMuc_3Cua_V01.py`:**
   - Sinh đủ `web_prompt`, `pc_prompt` (7 lớp tự chữa lỗi + dự phòng không treo `GIT_TERMINAL_PROMPT=0` cho app Diamond), `quick_prompt`, `install_prompt` thông minh theo `runtime_mode`, và `bootstrap_pc_prompt`.
7. **Nâng cấp giao diện `kc2027.life` (`index.html`, `yeu-cau.html`, `cam-nang-bat-dau.html`, `nap-skill-gemini.html`):**
   - Nút **`🧰 Lệnh Chuẩn Bị Máy Windows Lần Đầu`**, chip **`🌍 6 Tinh Hoa Toàn Cầu V02`**, sắp xếp nút Copy khuyên dùng theo `runtime_mode`, **Modal `👁️ Xem Trước Lệnh & Yêu Cầu Máy` (3 tab + copy 1 chạm)**, và inline SVG favicon (`0` lỗi 404).

---

## 2. Kết quả Kiểm định 4 Lớp Độc lập (`verify_student_prompts_v03.py`)

| Lớp kiểm định | Trạng thái | Chi tiết thực tế |
| :--- | :---: | :--- |
| **Lớp 1 — Tĩnh & Câu lệnh** | **PASS** | 20/20 ứng dụng khớp 4 tệp Danh Mục 3 Cửa; `0` bad prompts; `0` missing `raw_files`; `0` lỗi `py_compile` trên cả 2 repo; `iceberg_standard` + `bootstrap_pc_prompt` + `SKILL.md V3` đầy đủ. |
| **Lớp 2 — Mô phỏng PC sạch** | **PASS** | App 04 PS1 `-DryRun` OK; App 03 sinh HTML mẫu OK; App 13 import đủ module OK; **7/7 server di động `18100–18106` trả `HTTP 200 OK`**, Hub thấy 6/6 sống, DB tạo đúng ngoài app tại `KTCS_BI_MAT_CA_NHAN/`. |
| **Lớp 3 — Playwright Chrome** | **PASS** | `0` console/page errors, `0` local HTTP 404; hiển thị 20 thẻ, lọc Tinh Hoa V02 ra 7 thẻ, tìm `"pdf"` ra 2 thẻ, modal 3 tab + copy feedback OK, nút Bootstrap & Skill OK, Website Di Sản preset OK. |
| **Lớp 4 — Soi Đèn Bảo Mật 3 Lớp** | **PASS** | Public: **427 tệp — 0 L1, 0 L2, 0 L3**. Private: **747 tệp — 0 L1, 0 L2, 0 L3**. |

---

## 3. Trạng thái Git
- Cả 2 kho đã được commit sạch cục bộ trên nhánh `main`.
- **Chưa `git push`** theo quy tắc an toàn (Tuấn Tử Tế kiểm duyệt rồi bấm `Day_Len_GitHub_An_Toan.bat` hoặc `git push` tương tác để đẩy lên GitHub Pages).

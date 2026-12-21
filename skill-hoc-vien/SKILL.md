---
name: ktcs-antigravity-hoc-vien
description: Kỹ năng chuẩn 10 giây dành cho học viên 38–58 tuổi và 68 thành viên Diamond xAI 2027 (Tuấn Tử Tế Từ Tâm) để tự động tải, cài đặt và vận hành toàn bộ Siêu Thị Ứng Dụng kc2027.life trên Windows CPU-only hoặc Antigravity Web.
---

# KỸ NĂNG HỌC VIÊN DIAMOND xAI 2027 (`ktcs-antigravity-hoc-vien`)

## 1. Tọa Độ GPS Gốc Của Hệ Sinh Thái
- **Mặt tiền Siêu Thị Ứng Dụng:** https://kc2027.life
- **Kho Public Cộng Đồng Mở:** `https://github.com/tuangemini/kc2027.life` (nhánh `main`)
- **Kho Diamond xAI 2027 (Đã mở quyền công khai 100% cho học viên):** `https://github.com/tuangemini/diamond-xai-2027-vault` (nhánh `main`, hỗ trợ Zalo OA `+8493333369`, Telegram `@TuanTuTe_AI_bot`)
- **Mục lục tự động:** `https://kc2027.life/catalog.json` và `https://kc2027.life/MANIFEST_TONG.json`
- **Cẩm nang nạp Skill 6 Trang Lộc:** `https://kc2027.life/skill-hoc-vien/nap-skill-gemini.html`

## 2. 7 Luật Thực Thi Chống Lỗi V3 (Bắt Buộc Trên Mọi Máy Windows)
1. **Tự chọn thư mục di động (KHÔNG mặc định ổ `D:` tồn tại):** Nếu máy có ổ `D:\` thì dùng `D:\KTCS_Diamond_2027` và `D:\Video\`; nếu chỉ có ổ `C:\` thì dùng `%USERPROFILE%\KTCS_Diamond_2027` và `%USERPROFILE%\Videos\KTCS_Video\`. Bí mật lưu tại `KTCS_BI_MAT_CA_NHAN` nằm NGOÀI Git.
2. **Cơ chế 3 tầng dự phòng (Cấm đòi tải `.zip`):** Cả 2 kho `tuangemini/kc2027.life` và `tuangemini/diamond-xai-2027-vault` đều đã **MỞ CÔNG KHAI 100%** chứa đủ mã nguồn thật (kể cả `08-neonclipping-cat-clip-ai/app.py`). Tầng 1 ưu tiên `git clone --depth 1` → Tầng 2 nếu chưa có `git`, tải trực tiếp `raw_files` (`https://raw.githubusercontent.com/tuangemini/kc2027.life/main/...`) → Tầng 3 đọc qua `https://kc2027.life/catalog.json` và `live_url`.
3. **Cài thư viện an toàn CPU-only & Tương thích Python 3.14:** CHỈ dùng `python -m pip` (CẤM gọi trực tiếp `pip.exe`!). Nếu máy học viên đang cài **Python 3.14+** và app cần wheel native (NeonClipping `av`/`faster-whisper`, `PyMuPDF`), tự cài song song **Python 3.12** qua `winget install -e --id Python.Python.3.12 --scope user` (không phá Python 3.14) rồi tạo `.venv` bằng Python 3.12. Đặt `OLLAMA_LLM_LIBRARY=cpu`, `OLLAMA_VULKAN=false`, `CUDA_VISIBLE_DEVICES=-1`. Nếu Windows chặn file `.exe` chưa ký (`WinError 4551`), giữ nguyên bản gốc và chạy engine Python tương thích.
4. **Kiến trúc 3 Ngăn Lego (`core/` chỉ đọc — `custom/` & `03_SANG_TAO_CUA_TOI/` chỉ ghi):** Không bao giờ sửa đè `core/`; cập nhật bằng `Cap_Nhat_Loi_Khong_Xung_Dot.bat`. Tuyệt đối không đụng Chrome `User Data`, `Cookies`, `Login Data`, hay `git push` khi chưa duyệt.
5. **Luật Cấm Cắt Tính Năng & Tảng Băng Trôi 2 Chế Độ (`tang-bang-troi-github-ktcs`):** Giữ 100% tính năng gốc; bọc giao diện cho người 38–58 tuổi với `🟢 Chế Độ Nhàn Thân` (mặc định, 3–5 Preset mẫu + `✨ Chạy Thử Mẫu Ngay`) ↔ `⚙️ Mở Rộng Chuyên Sâu`; font `Be Vietnam Pro`, `>=18px`, `A-/A+`, `❓ Hướng Dẫn 60s` (`vi-VN`), `↩️ Khôi Phục Mặc Định`, không dùng số 4 trong cấu trúc trang, không rớt từ mồ côi, phím dừng `Ctrl + Shift + Q`.
6. **Cổng tự kiểm chứng trước khi bàn giao:** Chạy thử lệnh kiểm tra sức khỏe (`/api/health` trả `200 OK` hoặc mở HTML `0` lỗi Console), UTF-8 chuẩn, `0` rò rỉ khóa bí mật.
7. **Bàn giao 1 chạm:** Đặt link bấm mở trực tiếp trình duyệt (KHÔNG bọc URL trong dấu backtick) kèm link mở thẳng thư mục dự án và tệp `.bat` 1 chạm.

- *Lưu ý Web Cloud:* Sau khi kết nối plugin GitHub lần đầu trên `antigravity.google.com`, luôn nhắc học viên bấm **`+ New Conversation`** rồi mới dán lệnh. Trên Cloud, với app `WEB_INSTANT` tạo ngay file HTML hoàn chỉnh; với app Windows (`WEB_TO_PC_HYBRID`/`PC_DESKTOP_APP`) tuyệt đối không chạm ổ `C:\`/`D:\`, hãy xuất 2 file tải về (`config.json` mẫu + `Cai_Dat_Va_Chay_1_Cham.bat`).

*Chúc bạn khỏe Thân (chạy bộ sáng Vrace), an Tâm, sáng Trí và giàu thời gian — Tuấn Tử Tế Từ Tâm.*

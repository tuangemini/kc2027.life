# ⚡ SETUP 1 CHẠM — Xưởng Reels AI V42 & Google Workspace MCP

- **Chế độ chạy:** 🟡 Web → Windows 1 Chạm (`WEB_TO_PC_HYBRID`)
- **Chuyển hóa:** Từ ngập trong việc vặt văn phòng sang giải phóng thời gian sống khỏe mỗi ngày
- **Tiết kiệm ước tính:** ~11 giờ/tuần | **Trụ cột:** Thân
- **Điểm chạy chính:** `1129_Workspace_MCP_Ca_Nhan_V01.py` | **Địa chỉ:** http://127.0.0.1:8765/
- **Yêu cầu hệ thống:** python-3.12, ffmpeg
- **Gói Python (`python -m pip`):** requests, Pillow, customtkinter, numpy, psutil, pyperclip, pyautogui, keyboard, google-api-python-client, google-auth-oauthlib
- **Kho lưu trữ:** Tầng **Diamond xAI 2027 (Đã mở quyền công khai 100% cho học viên)**: toàn bộ mã nguồn thật đã có sẵn tại CẢ HAI kho `https://github.com/tuangemini/kc2027.life` và `https://github.com/tuangemini/diamond-xai-2027-vault` — không cần xin quyền, không còn lỗi 404!

## 1. Công dụng ngắn gọn
Kết hợp dây chuyền sản xuất Reels AI V42 và trợ lý 7 dịch vụ Google Workspace (Drive, Gmail, Docs, Sheets, Slides, Calendar, Tasks).

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Trên Web Cloud, AI tạo sẵn `config.json` mẫu và `Cai_Dat_Va_Chay_1_Cham.bat`. Trên PC Windows, nhấp đúp `chay_ung_dung.bat` để chạy cục bộ.
- Lệnh khởi chạy: `python "1129_Workspace_MCP_Ca_Nhan_V01.py" --serve`
- Tự kiểm chứng: `python "1129_Workspace_MCP_Ca_Nhan_V01.py" --self-test`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

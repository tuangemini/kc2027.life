# ⚡ SETUP 1 CHẠM — Kho Tri Thức Tự Học SQLite & Ollama CPU

- **Chế độ chạy:** 🟡 Web → Windows 1 Chạm (`WEB_TO_PC_HYBRID`)
- **Chuyển hóa:** Từ ghi chép rời rạc sang bộ não tri thức cá nhân chạy hoàn toàn trên máy
- **Tiết kiệm ước tính:** ~7 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `1130_Trung_Tam_Dieu_Phoi_Web_V01.py` | **Địa chỉ:** http://127.0.0.1:7897/
- **Yêu cầu hệ thống:** python, ollama-optional
- **Gói Python (`python -m pip`):** Không cần cài thêm gói Python ngoài
- **Kho lưu trữ:** Tầng **Diamond xAI 2027**: file mẫu mở tại `tuangemini/kc2027.life`; mã nguồn chuyên sâu nằm tại kho Private `tuangemini/diamond-xai-2027-vault` (liên hệ Zalo `+8493333369` / Telegram `@TuanTuTe_AI_bot`). Ứng dụng Public thay thế nếu chưa có quyền: `16-memos-pro-v02`.

## 1. Công dụng ngắn gọn
Trung tâm điều phối tri thức SQLite kết hợp mô hình Ollama qwen2.5:1.5b CPU-only, tách bạch luồng ghi nhớ cá nhân và luồng tạm thời.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Trên Web Cloud, AI tạo sẵn `config.json` mẫu và `Cai_Dat_Va_Chay_1_Cham.bat`. Trên PC Windows, nhấp đúp `chay_ung_dung.bat` để chạy cục bộ.
- Lệnh khởi chạy: `python "1130_Trung_Tam_Dieu_Phoi_Web_V01.py"`
- Tự kiểm chứng: `Kiem tra http://127.0.0.1:7897/ tra HTTP 200.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

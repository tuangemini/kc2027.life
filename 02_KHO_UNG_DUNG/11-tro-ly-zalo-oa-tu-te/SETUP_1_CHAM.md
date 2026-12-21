# ⚡ SETUP 1 CHẠM — Trợ Lý Kịch Bản Zalo OA (+8493333369)

- **Chế độ chạy:** 🟡 Web → Windows 1 Chạm (`WEB_TO_PC_HYBRID`)
- **Chuyển hóa:** Từ bỏ sót tin nhắn học viên sang phản hồi từ tâm đúng lúc mỗi ngày
- **Tiết kiệm ước tính:** ~9 giờ/tuần | **Trụ cột:** Tâm
- **Điểm chạy chính:** `1125_Zalo_OA_Kich_Ban_V01.py` | **Địa chỉ:** http://127.0.0.1:7893/
- **Yêu cầu hệ thống:** python, ollama-optional
- **Gói Python (`python -m pip`):** requests, websocket-client
- **Kho lưu trữ:** Tầng **Diamond xAI 2027**: file mẫu mở tại `tuangemini/kc2027.life`; mã nguồn chuyên sâu nằm tại kho Private `tuangemini/diamond-xai-2027-vault` (liên hệ Zalo `+8493333369` / Telegram `@TuanTuTe_AI_bot`). Ứng dụng Public thay thế nếu chưa có quyền: `06-mo-chrome-cdp-9230-sach`.

## 1. Công dụng ngắn gọn
Kịch bản phản hồi từ khóa Vrace, Lịch học, Thân–Tâm–Trí và lịch nhắc tự động trên cổng 7893, tách sạch bí mật vào KTCS_BI_MAT_CA_NHAN.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Trên Web Cloud, AI tạo sẵn `config.json` mẫu và `Cai_Dat_Va_Chay_1_Cham.bat`. Trên PC Windows, nhấp đúp `chay_ung_dung.bat` để chạy cục bộ.
- Lệnh khởi chạy: `python "1125_Zalo_OA_Kich_Ban_V01.py" --serve`
- Tự kiểm chứng: `python "1125_Zalo_OA_Kich_Ban_V01.py" --self-test`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

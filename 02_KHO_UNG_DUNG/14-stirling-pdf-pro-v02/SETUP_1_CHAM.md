# ⚡ SETUP 1 CHẠM — Stirling-PDF Pro V02 — 36 Công Cụ PDF Cục Bộ

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ phải tải PDF mật lên web lạ sang xử lý 36 công cụ PDF ngay tại máy 100%
- **Tiết kiệm ước tính:** ~6 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `core/stirling_pdf_server.py` | **Địa chỉ:** http://127.0.0.1:8101/
- **Yêu cầu hệ thống:** python-3.12
- **Gói Python (`python -m pip`):** PyMuPDF, Pillow, qrcode
- **Nguồn gốc mã nguồn mở:** https://github.com/Stirling-Tools/Stirling-PDF
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Đủ 6 nhóm & 36 công cụ PDF cục bộ bằng PyMuPDF + Pillow + qrcode (ghép, tách, ký tay, che đen vĩnh viễn True Redaction, khóa AES-256, QR, Pipeline, 5 Preset) theo kiến trúc Tảng Băng Trôi 2 chế độ (Nhàn Thân / Chuyên Sâu). Kế thừa Stirling-Tools/Stirling-PDF.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `python "core\stirling_pdf_server.py"`
- Tự kiểm chứng: `Kiem tra http://127.0.0.1:8101/api/health tra 200 OK & chay thu 1 Preset PDF mau.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

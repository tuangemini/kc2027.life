# ⚡ SETUP 1 CHẠM — Bộ Soạn Bài Giảng Phổ Thông 1 Chạm

- **Chế độ chạy:** 🟡 Web → Windows 1 Chạm (`WEB_TO_PC_HYBRID`)
- **Chuyển hóa:** Từ thức khuya soạn giáo án sang xuất bài giảng HTML chỉ trong 3 phút
- **Tiết kiệm ước tính:** ~6 giờ/tuần | **Trụ cột:** Tâm
- **Điểm chạy chính:** `1125_Giao_An_Pho_Thong_V01.py` | **Địa chỉ:** http://127.0.0.1:7895/
- **Yêu cầu hệ thống:** python, ollama-optional
- **Gói Python (`python -m pip`):** Không cần cài thêm gói Python ngoài
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Trợ lý sư phạm phổ thông Việt Nam chạy cổng 7895 kết hợp Ollama cục bộ CPU-only, xuất bài giảng 1 tệp HTML chữ lớn rõ ràng.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Trên Web Cloud, AI tạo sẵn `config.json` mẫu và `Cai_Dat_Va_Chay_1_Cham.bat`. Trên PC Windows, nhấp đúp `chay_ung_dung.bat` để chạy cục bộ.
- Lệnh khởi chạy: `python "1125_Giao_An_Pho_Thong_V01.py"`
- Tự kiểm chứng: `Kiem tra http://127.0.0.1:7895/ tra HTTP 200 va da tao tep Bai_Giang_Da_Xuat/Bai_Giang_Mau_Pho_Thong_VN.html.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

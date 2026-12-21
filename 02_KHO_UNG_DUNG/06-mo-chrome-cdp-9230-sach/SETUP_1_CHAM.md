# ⚡ SETUP 1 CHẠM — Bộ Mở Cổng Chrome CDP 9230 Sạch & An Toàn

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ nỗi lo lộ mật khẩu trình duyệt sang cổng tự động sạch tách biệt hoàn toàn
- **Tiết kiệm ước tính:** ~3 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `Mo_Chrome_Cong_9230.bat` | **Địa chỉ:** http://127.0.0.1:9230/
- **Yêu cầu hệ thống:** chrome, python
- **Gói Python (`python -m pip`):** Không cần cài thêm gói Python ngoài
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Tạo hồ sơ Chrome độc lập trên máy học viên tại cổng 9230 để kết nối trợ lý AI mà tuyệt đối không chạm vào dữ liệu cá nhân.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `call "Mo_Chrome_Cong_9230.bat"`
- Tự kiểm chứng: `python "kiem_tra_cdp_9230.py"`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

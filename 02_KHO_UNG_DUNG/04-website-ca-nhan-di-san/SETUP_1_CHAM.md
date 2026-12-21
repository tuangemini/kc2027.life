# ⚡ SETUP 1 CHẠM — Bộ Khởi Tạo Website Cá Nhân & Di Sản

- **Chế độ chạy:** 🟢 Chạy Ngay Trên Web (`WEB_INSTANT`)
- **Chuyển hóa:** Từ chưa có hiện diện số sang sở hữu website HTTPS xanh mang tên mình
- **Tiết kiệm ước tính:** ~5 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `website_di_san_mau.html` | **Địa chỉ:** Không cần mở cổng cục bộ
- **Yêu cầu hệ thống:** Chỉ cần trình duyệt web hiện đại
- **Gói Python (`python -m pip`):** Không cần cài thêm gói Python ngoài
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Khuôn mẫu và kịch bản PowerShell tự nhân bản website cá nhân/doanh nghiệp đưa lên GitHub Pages an toàn kèm CNAME chuẩn.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trực tiếp trên trình duyệt hoặc nhờ Antigravity Web xuất ngay file HTML mới hoàn chỉnh cho riêng bạn mà không cần cài đặt phần mềm.
- Lệnh khởi chạy: `start "" "website_di_san_mau.html"`
- Tự kiểm chứng: `Chay Create-WebFromTemplate.ps1 -DryRun -OutputDir <tam> va xac nhan sinh ra index.html UTF-8 > 5KB, khong can gh CLI.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

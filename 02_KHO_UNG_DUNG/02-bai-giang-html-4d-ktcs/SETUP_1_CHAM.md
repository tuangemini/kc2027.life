# ⚡ SETUP 1 CHẠM — Khuôn Bài Giảng HTML 4D & Tương Phản Studio

- **Chế độ chạy:** 🟢 Chạy Ngay Trên Web (`WEB_INSTANT`)
- **Chuyển hóa:** Từ soạn slide khô khan sang sân khấu giảng dạy 4D sống động
- **Tiết kiệm ước tính:** ~8 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `KTCS_Tuong_Phan_Studio/studio_server.py` | **Địa chỉ:** http://127.0.0.1:7895/
- **Yêu cầu hệ thống:** python
- **Gói Python (`python -m pip`):** fastapi, uvicorn, edge-tts, Pillow, numpy, requests, websocket-client, gTTS
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Khuôn chuẩn KTCS_ENGINE_V10_LOCKED và Bộ tạo bài giảng tương phản thị giác cho phép đóng gói bài giảng HTML offline đẹp mắt.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trực tiếp trên trình duyệt hoặc nhờ Antigravity Web xuất ngay file HTML mới hoàn chỉnh cho riêng bạn mà không cần cài đặt phần mềm.
- Lệnh khởi chạy: `python "KTCS_Tuong_Phan_Studio\studio_server.py"`
- Tự kiểm chứng: `Kiem tra template_index.html mo duoc, hoac studio_server.py cong 7895 / server_7892.py cong 7892 tra HTTP 200.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

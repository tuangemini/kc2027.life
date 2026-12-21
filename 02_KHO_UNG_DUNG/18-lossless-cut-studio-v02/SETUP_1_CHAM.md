# ⚡ SETUP 1 CHẠM — LosslessCut Studio V02 — Cắt Ghép Video Không Giảm Nét

- **Chế độ chạy:** 🔵 PC Tự Động Hóa (`PC_DESKTOP_APP`)
- **Chuyển hóa:** Từ chờ render video hàng giờ sang cắt ghép giữ nét 100% trong 3 giây (CPU-only)
- **Tiết kiệm ước tính:** ~6 giờ/tuần | **Trụ cột:** Trí
- **Điểm chạy chính:** `core/losslesscut_companion.py` | **Địa chỉ:** http://127.0.0.1:8105/
- **Yêu cầu hệ thống:** python, ffmpeg
- **Gói Python (`python -m pip`):** Không cần cài thêm gói Python ngoài
- **Nguồn gốc mã nguồn mở:** https://github.com/mifi/lossless-cut
- **Kho lưu trữ:** Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`.

## 1. Công dụng ngắn gọn
Vỏ điều khiển Web V02 gồm 5 Preset FFmpeg Lossless, ffprobe soi codec, xuất mặc định sang ổ D:\Video (hoặc Videos\KTCS_Video), kèm script tự tải bản chính hãng LosslessCut-win-x64.7z từ GitHub Releases về máy học viên. Kế thừa mifi/lossless-cut.

## 2. File cấu hình & Bảo mật 3 lớp
- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).
- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.
- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.

## 3. Cách chạy & Kiểm chứng 1 chạm
- Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.
- Lệnh khởi chạy: `python "core\losslesscut_companion.py"`
- Tự kiểm chứng: `Kiem tra http://127.0.0.1:8105/api/health tra 200 OK; tuy chon chay core/tai_losslesscut_portable.py de tai ban chinh hang.`
- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.

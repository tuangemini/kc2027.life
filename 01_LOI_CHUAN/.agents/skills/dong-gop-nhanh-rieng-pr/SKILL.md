---
name: dong-gop-nhanh-rieng-pr
description: Hướng dẫn học viên Diamond xAI 2027 đóng góp cải tiến từ ngăn custom/ hoặc 03_SANG_TAO_CUA_TOI bằng nhánh riêng và Pull Request sạch chỉ với 1 câu nói, bảo vệ tuyệt đối thư mục gốc core/.
---

# KỸ NĂNG ĐÓNG GÓP NHÁNH RIÊNG & PULL REQUEST (1 CÂU NÓI)

Khi học viên nói *"hãy tạo nhánh riêng để tôi đóng góp cải tiến lên cộng đồng kc2027.life"*, thực hiện đúng 5 bước an toàn:

1. **Không sửa trực tiếp nhánh `main` hay ghi đè `core/` của người khác:**
   - Tạo nhánh riêng theo tên học viên: `git checkout -b dong-gop/<ten-hoc-vien>-<ten-tinh-nang>`.
2. **Đóng gói đúng cấu trúc `core/` + `custom/`:**
   - Giữ mọi tùy biến cá nhân trong `02_KHO_UNG_DUNG/<slug>/custom/` (hoặc đóng gói ứng dụng mới tại `02_KHO_UNG_DUNG/<slug-moi>/core/` kèm `MANIFEST.json`, `app.json`, `AGENTS.md`, `config.example.json`, `SETUP_1_CHAM.md`).
   - Ghi rõ tên tác giả vào trường `author` trong `app.json`.
3. **Chạy Cổng Soi Đèn Bảo Mật 3 Lớp (BẮT BUỘC):**
   - `python "01_LOI_CHUAN/scripts/1218_Soi_Den_Bao_Mat_V01.py" --target . --strict-portable`
   - Phải đạt **0 rò rỉ mật khẩu Chrome, 0 API key/token, 0 tệp >25MB**.
4. **Cập nhật `catalog.json` & `MANIFEST_TONG.json`:**
   - Chạy `python "01_LOI_CHUAN/scripts/1218_GPS_Github_kc2027_V01.py" --build`.
5. **Tạo Pull Request (PR) sạch:**
   - Commit trên nhánh riêng, đẩy lên fork/nhánh của học viên và mở Pull Request về `tuangemini/kc2027.life` kèm mô tả chuyển hóa `Từ ... sang ...`.

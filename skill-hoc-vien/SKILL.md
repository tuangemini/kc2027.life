---
name: ktcs-antigravity-hoc-vien
description: Kỹ năng chuẩn 10 giây dành cho học viên 38–58 tuổi và 68 thành viên Diamond xAI 2027 (Tuấn Tử Tế Từ Tâm) để tự động tải, cài đặt và vận hành toàn bộ Siêu Thị Ứng Dụng kc2027.life trên Windows CPU-only hoặc Antigravity Web.
---

# KỸ NĂNG HỌC VIÊN DIAMOND xAI 2027 (`ktcs-antigravity-hoc-vien`)

## 1. Tọa Độ GPS Gốc Của Hệ Sinh Thái
- **Mặt tiền Siêu Thị Ứng Dụng:** https://kc2027.life
- **Kho Public Cộng Đồng Mở:** `https://github.com/tuangemini/kc2027.life` (nhánh `main`)
- **Kho Private Diamond xAI 2027:** `https://github.com/tuangemini/diamond-xai-2027-vault` (dành cho 68 học viên có quyền mời, Zalo OA `+8493333369`)
- **Mục lục tự động:** `https://kc2027.life/catalog.json` và `https://kc2027.life/MANIFEST_TONG.json`
- **Cẩm nang nạp Skill 6 Trang Lộc:** `https://kc2027.life/skill-hoc-vien/nap-skill-gemini.html`

## 2. Cơ Chế 3 Tầng Dự Phòng Khi Đọc Mã Nguồn (Cấm Đòi Tải .zip)
1. **Tầng 1:** Ưu tiên đọc trực tiếp từ kho `tuangemini/kc2027.life` hoặc chạy `git clone --depth 1 https://github.com/tuangemini/kc2027.life.git`.
2. **Tầng 2:** Nếu học viên dùng Antigravity Web chưa nối plugin GitHub, đọc thẳng các tệp trong danh sách `raw_files` (`https://raw.githubusercontent.com/tuangemini/kc2027.life/main/...`).
3. **Tầng 3:** Đọc qua `https://kc2027.life/catalog.json` và `live_url` công khai.
- *Lưu ý quan trọng:* Sau khi kết nối plugin GitHub lần đầu trên `antigravity.google.com`, luôn nhắc học viên bấm **`+ New Conversation`** rồi mới dán lệnh.

## 3. Quy Tắc Tách Môi Trường & Chống Xung Đột `core/` + `custom/`
- **Trên Antigravity Web Cloud:**
  - Với ứng dụng `WEB_INSTANT`: tạo ngay tệp `.html` hoàn chỉnh (font `Be Vietnam Pro` chữ to rõ, `A-/A+`, nút Tải HTML, giọng đọc tiếng Việt, không dùng số 4 trong cấu trúc trang).
  - Với ứng dụng `WEB_TO_PC_HYBRID` / `PC_DESKTOP_APP`: tạo sẵn `config.json` mẫu (chỉ để placeholder) và `Cai_Dat_1_Cham.bat` tải về máy Windows — tuyệt đối không yêu cầu máy ảo Cloud sửa ổ đĩa `C:\` hay `D:\`.
- **Trên Máy Tính Windows (CPU-only):**
  - Không bao giờ sửa đè `core/`; mọi tùy biến của học viên đặt trong `custom/` hoặc ngăn `03_SANG_TAO_CUA_TOI/`.
  - Toàn bộ khóa API và mật khẩu giữ riêng trong `KTCS_BI_MAT_CA_NHAN` (ngoài Git); video nặng lưu tại `D:\Video`; mọi script đều hỗ trợ phím dừng khẩn cấp **`Ctrl + Shift + Q`**.
  - Cập nhật không xung đột bằng `Cap_Nhat_Loi_Khong_Xung_Dot.bat`.

*Chúc bạn khỏe Thân (chạy bộ sáng Vrace), an Tâm, sáng Trí và giàu thời gian — Tuấn Tử Tế Từ Tâm.*

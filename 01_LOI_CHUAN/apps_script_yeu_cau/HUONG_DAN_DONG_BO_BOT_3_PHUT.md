# ⚡ HƯỚNG DẪN ĐỒNG BỘ BOT TELEGRAM `@TuanTuTe_AI_bot` + GOOGLE SHEETS TRONG 3 PHÚT

> Dành cho Chủ hệ thống Tuấn Tử Tế Từ Tâm — kết nối `https://kc2027.life/yeu-cau.html` và khung Hỏi Đáp Nhanh trên `index.html` mà **tuyệt đối không để lộ bất kỳ token nào trên GitHub Public**.

---

## Bước 1: Dán mã nguồn Google Apps Script (1 phút)
1. Mở Google Sheet quản lý yêu cầu của bạn (hoặc tạo 1 Google Sheet mới tên `KC2027_Yeu_Cau_Hoc_Vien`).
2. Trên thanh menu, chọn **Tiện ích mở rộng (Extensions) → Apps Script**.
3. Xóa mã mặc định và dán toàn bộ nội dung tệp **`Code_AppsScript_kc2027_Telegram.gs`** vào trình soạn thảo, sau đó bấm **Lưu (Ctrl + S)**.

## Bước 2: Cất khóa bí mật vào Script Properties (1 phút)
> **TUYỆT ĐỐI KHÔNG** dán `TG_TOKEN`, `TG_CHAT_ID` hay `GH_PAT` vào tệp `.html`, `.js` hay trực tiếp trong mã `.gs`.

1. Trong Apps Script, bấm biểu tượng bánh răng **Project Settings (Cài đặt dự án)** ở cột trái.
2. Kéo xuống mục **Script Properties (Thuộc tính tập lệnh)** → bấm **Add script property** và thêm:
   - `TG_TOKEN` = Bot Token của `@TuanTuTe_AI_bot`
   - `TG_CHAT_ID` = Chat ID nhận thông báo Telegram của Tuấn Tử Tế
   - `GH_PAT` *(tùy chọn, để tự tạo Issue ẩn danh)* = Fine-grained Personal Access Token của GitHub, **chỉ cấp duy nhất quyền `Issues: Read and write` trên 1 kho Private `tuangemini/diamond-xai-2027-vault`**, có đặt ngày hết hạn (30–90 ngày).
   - `GH_REPO` *(tùy chọn)* = `tuangemini/diamond-xai-2027-vault`
3. Bấm **Save script properties**.

## Bước 3: Deploy Web App & Dán URL 1 Chỗ Duy Nhất (1 phút)
1. Bấm nút xanh **Deploy (Triển khai) → New deployment (Triển khai mới)**.
2. Chọn loại **Web app (Ứng dụng web)**:
   - **Execute as (Thực thi dưới tên):** **`Me (Tôi)`**
   - **Who has access (Ai có quyền truy cập):** **`Anyone (Bất kỳ ai)`**
3. Bấm **Deploy**, cấp quyền cho chính tài khoản Google của bạn, rồi sao chép đường dẫn **Web app URL** (`https://script.google.com/macros/s/.../exec`).
4. Dán đường dẫn đó vào đúng 1 hằng số **`KC2027_APPS_SCRIPT_URL`** trong:
   - `kc2027.life/yeu-cau.html`
   - `kc2027.life/index.html`
5. Chạy **`Day_Len_GitHub_An_Toan.bat`** để Cổng Soi Đèn Bảo Mật xác nhận **`0` token rò rỉ** rồi đẩy lên `https://kc2027.life`.

> **⚠️ LƯU Ý QUAN TRỌNG KHI SỬA CODE APPS SCRIPT:**
> Mỗi lần bạn chỉnh sửa tệp `.gs`, bắt buộc vào **Deploy → Manage deployments → biểu tượng bút chì (Edit) → Version: `New version` → Deploy** thì bản mới mới có hiệu lực!

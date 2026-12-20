---
name: tang-bang-troi-github-ktcs
description: >-
  Luật Tảng Băng Trôi 5 Chặng khi nhập bất kỳ mã nguồn mở GitHub nào vào hệ sinh thái
  KTCS xAI & Diamond xAI 2027 (kc2027.life): cấm cắt tính năng gốc, bảo toàn 100% sức mạnh trong
  core/, bọc áo giao diện 2 chế độ (Nhàn Thân <-> Chuyên Sâu) trong custom/, nạp 3–5 mẫu thực chiến,
  gắn đủ A-/A+ (>=18px), Hướng Dẫn 60s giọng đọc vi-VN, Khôi Phục Mặc Định và phím dừng Ctrl+Shift+Q.
---

# 🧊 LUẬT TẢNG BĂNG TRÔI 5 CHẶNG KHI NHẬP MÃ NGUỒN MỞ GITHUB (`kc2027.life`)

> **Nguyên tắc bất biến:** *"Không lược bỏ tính năng — Chỉ xếp tầng Nhàn Thân / Chuyên Sâu + Nạp sẵn mẫu thực chiến cho học viên 38–58 tuổi."*

## Chặng 1 — Đối Chiếu Trước Khi Bọc (Zero Feature Loss Audit)
- Quét README/tài liệu gốc của repo GitHub, lập bảng `BAO_CAO_DOI_CHIEU_TINH_NANG.md` liệt kê đầy đủ 100% tính năng gốc.
- **LUẬT CẤM CẮT TÍNH NĂNG:** Tuyệt đối không xóa bỏ hoặc thay thế thô sơ tính năng gốc chỉ để làm giao diện "gọn hơn". Nếu môi trường Windows CPU-only thiếu runtime đặc thù (Java/Node/.NET) hoặc bị Windows chặn binary chưa ký (`WinError 4551`), phải ghi rõ minh bạch và triển khai engine cục bộ bảo toàn tương đương tối đa chức năng.

## Chặng 2 — Tách 3 Ngăn Lego & Giữ Bản Cũ An Toàn
- `01_LOI_CHUAN/core/`: Lõi gốc (không sửa đè; khi nâng cấp luôn sao lưu `backups_V01...` hoặc tăng `V02`/`V03`).
- `02_TUY_BIEN_KTCS/custom/`: Vỏ Việt hóa, Hub điều khiển, Preset mẫu, CSS/JS dùng chung.
- `KTCS_BI_MAT_CA_NHAN/`: DB/cấu hình cá nhân, **khóa ngoài `.gitignore`**. Video/tệp nặng `>25MB` chuyển sang `D:\Video\`.

## Chặng 3 — Bọc Áo Tảng Băng Trôi 2 Chế Độ (Progressive Disclosure)
- **🟢 Chế Độ Nhàn Thân (Mặc định):** Giao diện sáng mắt (`Be Vietnam Pro`, cỡ chữ tối thiểu `18px`, không từ mồ côi trên tiêu đề chính, không dùng số `4` trong cấu trúc trang), hiển thị 3–5 thẻ Preset **"Món Ăn Nấu Sẵn"** (Thân – Tâm – Trí, đào tạo, kinh doanh, gia đình) kèm nút **`✨ Chạy Thử Mẫu Ngay`**.
- **⚙️ Chế Độ Chuyên Sâu (1 chạm mở toàn bộ):** Hiển thị 100% thông số, tùy chọn nâng cao, định dạng xuất/nhập và API gốc; Việt hóa nhãn sang ngôn ngữ kết quả + tooltip `title` giải thích khi rê chuột.

## Chặng 4 — Gắn 3 Tiện Ích Đồng Bộ & An Toàn 3 Lớp
1. Nút **`A- / A+`** đổi cỡ chữ (tối thiểu `18px`, lưu `localStorage`).
2. Nút **`❓ Hướng Dẫn 60 Giây`** kèm **giọng đọc tiếng Việt (`vi-VN`)**.
3. Nút **`↩️ Khôi Phục Mặc Định`** (không xóa dữ liệu cá nhân thật).
- Kèm nút đổi **`☀️ Sáng Dịu / 🌙 Sapphire Đêm`** và phím dừng khẩn cấp **`Ctrl + Shift + Q`** cả trên giao diện web lẫn daemon Python.

## Chặng 5 — Cổng Kiểm Chứng & Đồng Bộ Hệ Sinh Thái
- Kiểm tra tỷ lệ bảo toàn tính năng so với `BAO_CAO_DOI_CHIEU_TINH_NANG.md`, bấm thử `✨ Chạy Thử Mẫu Ngay`, chuyển qua lại **Nhàn Thân ↔ Chuyên Sâu**, kiểm thử Playwright `0` lỗi Console, UTF-8 sạch, CPU-only, chạy `1218_Soi_Den_Bao_Mat_V01.py` (`0` rò rỉ).
- Cập nhật `catalog.json`, `CATALOG_AI_INDEX.md`, `sync/GEMINI_SYNC_REPORT.md` — **không `git push` khi chưa được Tuấn Tử Tế duyệt.**

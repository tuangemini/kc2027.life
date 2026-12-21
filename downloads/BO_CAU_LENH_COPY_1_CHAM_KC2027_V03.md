# 📋 BỘ SIÊU CÂU LỆNH HỌC VIÊN COPY 1 CHẠM — 6 TINH HOA TOÀN CẦU V02

> **Dành cho học viên tuổi 38–58 của Tuấn Tử Tế (KTCSxAI & Diamond xAI 2027)**
> Học viên chỉ cần **Copy nguyên khung** bên dưới → **Dán thẳng vào Google Antigravity** trên máy tính Windows của họ là tự động tải, cài đặt chuẩn 3 Ngăn Lego + Tảng Băng Trôi 2 Chế Độ, kiểm chứng và chạy được ngay!

---
## ⚡ TẦNG 1 ƯU TIÊN V3 (CÀI TRONG 60 GIÂY TỪ KHO KC2027.LIFE)

> **Mới V3 (2026-12-21):** Trọn bộ mã nguồn Python V02 di động đã kiểm chứng **100%** hiện được đóng gói sẵn ngay trong kho công khai `https://github.com/tuangemini/kc2027.life` (các mục `14`–`20`):
> - `14-stirling-pdf-pro-v02` (`8101`) • `15-actual-budget-pro-v02` (`8102`) • `16-memos-pro-v02` (`8103`)
> - `17-excalidraw-studio-v02` (`8104`) • `18-lossless-cut-studio-v02` (`8105`) • `19-open-habit-tracker-v02` (`8106`)
> - `20-ktcs-hub-6-tinh-hoa-v02` (**Hub trọn bộ 1 chạm `8100–8106`**)
> Khi dán lệnh vào Google Antigravity, ưu tiên kéo thẳng từ `tuangemini/kc2027.life` trước (chạy ngay <60 giây), dự phòng tham chiếu kho GitHub gốc upstream.

---


## 🌟 0. SIÊU LỆNH CÀI TRỌN BỘ CẢ 6 ỨNG DỤNG + HUB (1 LẦN DÁN DUY NHẤT)

```text
Bạn là Tổng Chỉ Huy Triển Khai Tự Hành trên Windows PC cho học viên 38–58 tuổi (chương trình **Kiến Tạo Cuộc Sống xAI — https://kc2027.life**).
Hãy cài đặt **TRỌN GÓI BỘ 6 ỨNG DỤNG MÃ NGUỒN MỞ TOÀN CẦU (V02 — KIẾN TRÚC TẢNG BĂNG TRÔI 2 CHẾ ĐỘ)** + **KTCS Hub điều khiển (`8100`)** trong 1 lần duy nhất:
1. **Stirling-PDF Pro V02 (`8101`)** — https://github.com/Stirling-Tools/Stirling-PDF *(6 nhóm, 36 công cụ PDF cục bộ + Pipeline + 5 Preset)*
2. **Actual Budget Pro V02 (`8102`)** — https://github.com/actualbudget/actual *(5 Hũ KTCS, đa tài khoản, Split, Reconcile, Schedules, Rules, Báo cáo 6 tháng, CSV/JSON)*
3. **Memos Pro V02 (`8103`)** — https://github.com/usememos/memos *(Timeline, Heatmap 91 ngày, Markdown/Checklist, Visibility, Comments, Relations, REST `/api/v1/memos`, fallback Python nếu Windows chặn `WinError 4551`)*
4. **Excalidraw Studio V02 (`8104`)** — https://github.com/excalidraw/excalidraw *(5 mẫu KTCSxAI, 8 icon offline, đủ công cụ vẽ gốc + Frame + Eraser + Mermaid + Chart CSV + Minimap + `Ctrl+K` + SVG/PNG ký tên Từ Tâm + Laser Zoom)*
5. **LosslessCut Studio V02 (`8105` + Desktop Portable)** — https://github.com/mifi/lossless-cut *(Giải nén `LosslessCut-win-x64.7z` giữ nguyên `app.asar` + Vỏ Web 5 Preset FFmpeg Lossless, `ffprobe`, xuất `D:\Video\`)*
6. **OpenHabitTracker Pro V02 (`8106`)** — https://github.com/Jinjinov/OpenHabitTracker *(Đủ 3 thực thể Habits + Tasks + Notes, Overdue %, 11 Sort, Top 10 chuỗi, Thùng rác, Pomodoro, Export JSON/YAML/TSV/MD)*

QUY TẮC BẮT BUỘC TRƯỚC KHI LÀM (TUÂN THỦ 100%):
1. Môi trường Windows PC CPU-only — KHÔNG ép cài Docker nặng. Tự kiểm tra git, python, node, java, ffmpeg; chỉ cài gói Python bằng `python -m pip` (CẤM gọi trực tiếp pip.exe). Nếu thiếu runtime (Java/Node/.NET) hoặc Windows chặn file .exe chưa ký (WinError 4551), tự chọn phương án cục bộ bảo toàn đầy đủ tính năng và ghi rõ lưu ý.
2. Tự chọn thư mục gốc an toàn: nếu máy có ổ D:\ thì đặt tại `D:\KTCS_6_Tinh_Hoa_Toan_Cau\`, nếu không thì đặt tại `%USERPROFILE%\KTCS_6_Tinh_Hoa_Toan_Cau\`. Video/tệp nặng (>25MB) xuất sang `D:\Video\` (hoặc `%USERPROFILE%\Videos\KTCS_Video\`). Tuyệt đối không ghi đè dữ liệu cũ (tự sao lưu nếu đã tồn tại).
3. Kiến trúc 3 Ngăn Lego & Bảo mật 3 lớp:
   - `01_LOI_CHUAN/core/`: Mã nguồn / bản thực thi gốc (KHÔNG sửa đè trực tiếp).
   - `02_TUY_BIEN_KTCS/custom/`: Vỏ Việt hóa, Preset mẫu, script khởi động 1 chạm.
   - `KTCS_BI_MAT_CA_NHAN/`: DB/cấu hình cá nhân, BẮT BUỘC khóa ngoài `.gitignore`.
   - TUYỆT ĐỐI KHÔNG đụng/sao chép mật khẩu Chrome, `User Data`, `Cookies`, `Login Data`, hay API key. KHÔNG `git push` lên GitHub khi tôi chưa duyệt.
4. LUẬT CẤM CẮT TÍNH NĂNG & Kiến Trúc Tảng Băng Trôi 2 Chế Độ:
   - Không lược bỏ tính năng gốc của repo GitHub để làm giao diện "gọn hơn".
   - `🟢 Chế Độ Nhàn Thân (Mặc định)`: Giao diện sáng dịu dễ nhìn cho tuổi 38–58, font `Be Vietnam Pro`, cỡ chữ tối thiểu `18px`, không rớt từ mồ côi trên tiêu đề chính, không dùng số 4 trong cấu trúc trang, kèm 3–5 Preset "Món Ăn Nấu Sẵn" + nút `✨ Chạy Thử Mẫu Ngay`.
   - `⚙️ Chế Độ Chuyên Sâu (1 chạm mở toàn bộ)`: Giữ 100% tính năng & thông số gốc, Việt hóa nhãn kèm chú thích tooltip khi rê chuột.
   - Gắn sẵn 3 tiện ích đồng bộ: `A- / A+` đổi cỡ chữ (>=18px), `❓ Hướng Dẫn 60 Giây` (kèm giọng đọc tiếng Việt `vi-VN`), `↩️ Khôi Phục Mặc Định` (không xóa DB thật), công tắc `☀️ Sáng / 🌙 Tối` và phím dừng khẩn cấp `Ctrl + Shift + Q`.
5. Cổng kiểm chứng & Bàn giao 1 chạm:
   - Tạo file `.bat` khởi động 1 chạm & file `.bat` dừng an toàn theo cổng.
   - Tự kiểm chứng `/api/health` trả `200 OK`, `0` lỗi Console trình duyệt, tiếng Việt UTF-8 sạch, bấm thử 1 Preset, chuyển qua lại Nhàn Thân ↔ Chuyên Sâu, `0` rò rỉ khóa bảo mật.
   - Bàn giao cuối cùng đặt sẵn link bấm mở trực tiếp trình duyệt (KHÔNG bọc URL trong dấu backtick) kèm link mở thẳng thư mục trên máy tính.

ĐÓNG GÓI & BÀN GIAO TRỌN GÓI:
- Dựng **KTCS Hub V02 (`http://127.0.0.1:8100/KTCS_Hub_6_Ung_Dung.html`)** tông sáng dịu ngọc trai – xanh sapphire – vàng kim, gắn nút `🚀 Mở Dùng Ngay`, `📋 Copy Lệnh Cài Về Máy` (chứa đủ Siêu Lệnh độc lập từng app), `📂 Mở Thư Mục`, kiểm tra trạng thái sống 6 app và `Ctrl + Shift + Q` dừng an toàn.
- Tạo 2 tệp 1 chạm ngoài thư mục gốc: `01_MO_6_UNG_DUNG_KTCS_1_CHAM.bat` và `02_DUNG_TOAN_BO_AN_TOAN.bat`.
- Chạy script kiểm chứng `verify_6_apps_v02.py` kiểm tra đủ 7 cổng (`8100`–`8106`) `200 OK`, Preset chạy thật, chuyển chế độ `Nhàn Thân ↔ Chuyên Sâu`, `A+`, `Hướng Dẫn 60s`, Playwright `0` lỗi Console, UTF-8 sạch và `0` rò rỉ khóa bảo mật.
- Lưu tóm tắt cấu trúc cổng vào `AGENTS.md` và bàn giao link bấm mở trực tiếp Hub + từng ứng dụng + đường dẫn thư mục máy tính.
```

---

## 1. 🎨 Excalidraw Studio V02 (`excalidraw/excalidraw (137k ⭐)` • Cổng 8104)

```text
Bạn là Trợ Lý Triển Khai Tự Hành trên Windows PC cho học viên 38–58 tuổi (chương trình Kiến Tạo Cuộc Sống xAI — https://kc2027.life).
Hãy kéo và cài đặt hoàn chỉnh **KTCS Excalidraw Studio V02** từ kho mã nguồn mở chính hãng:
- Repo gốc: https://github.com/excalidraw/excalidraw
- Cổng cục bộ: `http://127.0.0.1:8104/`
- Lưu nháp & ảnh xuất: `KTCS_BI_MAT_CA_NHAN/excalidraw_saves/`

QUY TẮC BẮT BUỘC TRƯỚC KHI LÀM (TUÂN THỦ 100%):
1. Môi trường Windows PC CPU-only — KHÔNG ép cài Docker nặng. Tự kiểm tra git, python, node, java, ffmpeg; chỉ cài gói Python bằng `python -m pip` (CẤM gọi trực tiếp pip.exe). Nếu thiếu runtime (Java/Node/.NET) hoặc Windows chặn file .exe chưa ký (WinError 4551), tự chọn phương án cục bộ bảo toàn đầy đủ tính năng và ghi rõ lưu ý.
2. Tự chọn thư mục gốc an toàn: nếu máy có ổ D:\ thì đặt tại `D:\KTCS_6_Tinh_Hoa_Toan_Cau\`, nếu không thì đặt tại `%USERPROFILE%\KTCS_6_Tinh_Hoa_Toan_Cau\`. Video/tệp nặng (>25MB) xuất sang `D:\Video\` (hoặc `%USERPROFILE%\Videos\KTCS_Video\`). Tuyệt đối không ghi đè dữ liệu cũ (tự sao lưu nếu đã tồn tại).
3. Kiến trúc 3 Ngăn Lego & Bảo mật 3 lớp:
   - `01_LOI_CHUAN/core/`: Mã nguồn / bản thực thi gốc (KHÔNG sửa đè trực tiếp).
   - `02_TUY_BIEN_KTCS/custom/`: Vỏ Việt hóa, Preset mẫu, script khởi động 1 chạm.
   - `KTCS_BI_MAT_CA_NHAN/`: DB/cấu hình cá nhân, BẮT BUỘC khóa ngoài `.gitignore`.
   - TUYỆT ĐỐI KHÔNG đụng/sao chép mật khẩu Chrome, `User Data`, `Cookies`, `Login Data`, hay API key. KHÔNG `git push` lên GitHub khi tôi chưa duyệt.
4. LUẬT CẤM CẮT TÍNH NĂNG & Kiến Trúc Tảng Băng Trôi 2 Chế Độ:
   - Không lược bỏ tính năng gốc của repo GitHub để làm giao diện "gọn hơn".
   - `🟢 Chế Độ Nhàn Thân (Mặc định)`: Giao diện sáng dịu dễ nhìn cho tuổi 38–58, font `Be Vietnam Pro`, cỡ chữ tối thiểu `18px`, không rớt từ mồ côi trên tiêu đề chính, không dùng số 4 trong cấu trúc trang, kèm 3–5 Preset "Món Ăn Nấu Sẵn" + nút `✨ Chạy Thử Mẫu Ngay`.
   - `⚙️ Chế Độ Chuyên Sâu (1 chạm mở toàn bộ)`: Giữ 100% tính năng & thông số gốc, Việt hóa nhãn kèm chú thích tooltip khi rê chuột.
   - Gắn sẵn 3 tiện ích đồng bộ: `A- / A+` đổi cỡ chữ (>=18px), `❓ Hướng Dẫn 60 Giây` (kèm giọng đọc tiếng Việt `vi-VN`), `↩️ Khôi Phục Mặc Định` (không xóa DB thật), công tắc `☀️ Sáng / 🌙 Tối` và phím dừng khẩn cấp `Ctrl + Shift + Q`.
5. Cổng kiểm chứng & Bàn giao 1 chạm:
   - Tạo file `.bat` khởi động 1 chạm & file `.bat` dừng an toàn theo cổng.
   - Tự kiểm chứng `/api/health` trả `200 OK`, `0` lỗi Console trình duyệt, tiếng Việt UTF-8 sạch, bấm thử 1 Preset, chuyển qua lại Nhàn Thân ↔ Chuyên Sâu, `0` rò rỉ khóa bảo mật.
   - Bàn giao cuối cùng đặt sẵn link bấm mở trực tiếp trình duyệt (KHÔNG bọc URL trong dấu backtick) kèm link mở thẳng thư mục trên máy tính.

YÊU CẦU TÍNH NĂNG ĐẦY ĐỦ CHO EXCALIDRAW STUDIO V02:
- Nạp sẵn **5 mẫu sơ đồ KTCSxAI** mở 1 chạm: (1) Ma trận Diamond xAI, (2) Kiến trúc 3 Ngăn Lego, (3) Dòng chảy nội dung 1 chạm, (5) Bản đồ SMART 90 ngày, (6) Bản đồ Thân – Tâm – Trí + AI.
- Kho **8 icon offline SVG** bấm thả: Zalo, Messenger, Facebook, YouTube, Gemini, AI, Drive, Kim cương.
- Giữ đầy đủ công cụ gốc Excalidraw v2: Chọn/Kéo/Resize góc, Double-click sửa chữ trực tiếp, Pan/Zoom vô tận, Khung chữ nhật, Hình thoi, Elip, Đường thẳng, Mũi tên gắn nhãn, Bút vẽ tay (Roughness), Tẩy (Eraser), Giấy nhớ Sticky Note, Frame trình chiếu, Chèn ảnh từ máy, Tô Nổi Bật & **Con trỏ Laser Zoom đỏ tự tan**.
- Bảng mở rộng Chuyên Sâu: Bảng màu Viền/Nền, nét liền/đứt/chấm, độ mờ Opacity, Lưới Snap, Layers (Lên trên/Xuống dưới), Lock/Unlock, Nhân bản (Ctrl+D), Hoàn tác/Làm lại (Ctrl+Z/Y), Minimap, Tìm nhanh chữ (`Ctrl+K`), Sinh sơ đồ từ Mermaid, Sinh biểu đồ cột từ CSV.
- Đủ định dạng xuất/nhập: mở & tải `.excalidraw` JSON, xuất **SVG vector**, Copy Clipboard, **Xuất PNG kèm chữ ký cá nhân** (mặc định: "Kiến Tạo Cuộc Sống xAI — Từ Tâm").
- Sau khi xong, khởi động server tại `http://127.0.0.1:8104/`, kiểm tra mở đủ 5 mẫu + 8 icon + `0` lỗi Console rồi đưa link bấm mở ngay.
```

---

## 2. 📄 Stirling-PDF Pro V02 (`Stirling-Tools/Stirling-PDF (99k ⭐)` • Cổng 8101)

```text
Bạn là Trợ Lý Triển Khai Tự Hành trên Windows PC cho học viên 38–58 tuổi (chương trình Kiến Tạo Cuộc Sống xAI — https://kc2027.life).
Hãy kéo và cài đặt hoàn chỉnh **KTCS Stirling-PDF Pro V02** từ kho mã nguồn mở chính hãng:
- Repo gốc: https://github.com/Stirling-Tools/Stirling-PDF
- Cổng cục bộ: `http://127.0.0.1:8101/`
- Thư mục làm việc PDF: `KTCS_BI_MAT_CA_NHAN/pdf_workspace/`

QUY TẮC BẮT BUỘC TRƯỚC KHI LÀM (TUÂN THỦ 100%):
1. Môi trường Windows PC CPU-only — KHÔNG ép cài Docker nặng. Tự kiểm tra git, python, node, java, ffmpeg; chỉ cài gói Python bằng `python -m pip` (CẤM gọi trực tiếp pip.exe). Nếu thiếu runtime (Java/Node/.NET) hoặc Windows chặn file .exe chưa ký (WinError 4551), tự chọn phương án cục bộ bảo toàn đầy đủ tính năng và ghi rõ lưu ý.
2. Tự chọn thư mục gốc an toàn: nếu máy có ổ D:\ thì đặt tại `D:\KTCS_6_Tinh_Hoa_Toan_Cau\`, nếu không thì đặt tại `%USERPROFILE%\KTCS_6_Tinh_Hoa_Toan_Cau\`. Video/tệp nặng (>25MB) xuất sang `D:\Video\` (hoặc `%USERPROFILE%\Videos\KTCS_Video\`). Tuyệt đối không ghi đè dữ liệu cũ (tự sao lưu nếu đã tồn tại).
3. Kiến trúc 3 Ngăn Lego & Bảo mật 3 lớp:
   - `01_LOI_CHUAN/core/`: Mã nguồn / bản thực thi gốc (KHÔNG sửa đè trực tiếp).
   - `02_TUY_BIEN_KTCS/custom/`: Vỏ Việt hóa, Preset mẫu, script khởi động 1 chạm.
   - `KTCS_BI_MAT_CA_NHAN/`: DB/cấu hình cá nhân, BẮT BUỘC khóa ngoài `.gitignore`.
   - TUYỆT ĐỐI KHÔNG đụng/sao chép mật khẩu Chrome, `User Data`, `Cookies`, `Login Data`, hay API key. KHÔNG `git push` lên GitHub khi tôi chưa duyệt.
4. LUẬT CẤM CẮT TÍNH NĂNG & Kiến Trúc Tảng Băng Trôi 2 Chế Độ:
   - Không lược bỏ tính năng gốc của repo GitHub để làm giao diện "gọn hơn".
   - `🟢 Chế Độ Nhàn Thân (Mặc định)`: Giao diện sáng dịu dễ nhìn cho tuổi 38–58, font `Be Vietnam Pro`, cỡ chữ tối thiểu `18px`, không rớt từ mồ côi trên tiêu đề chính, không dùng số 4 trong cấu trúc trang, kèm 3–5 Preset "Món Ăn Nấu Sẵn" + nút `✨ Chạy Thử Mẫu Ngay`.
   - `⚙️ Chế Độ Chuyên Sâu (1 chạm mở toàn bộ)`: Giữ 100% tính năng & thông số gốc, Việt hóa nhãn kèm chú thích tooltip khi rê chuột.
   - Gắn sẵn 3 tiện ích đồng bộ: `A- / A+` đổi cỡ chữ (>=18px), `❓ Hướng Dẫn 60 Giây` (kèm giọng đọc tiếng Việt `vi-VN`), `↩️ Khôi Phục Mặc Định` (không xóa DB thật), công tắc `☀️ Sáng / 🌙 Tối` và phím dừng khẩn cấp `Ctrl + Shift + Q`.
5. Cổng kiểm chứng & Bàn giao 1 chạm:
   - Tạo file `.bat` khởi động 1 chạm & file `.bat` dừng an toàn theo cổng.
   - Tự kiểm chứng `/api/health` trả `200 OK`, `0` lỗi Console trình duyệt, tiếng Việt UTF-8 sạch, bấm thử 1 Preset, chuyển qua lại Nhàn Thân ↔ Chuyên Sâu, `0` rò rỉ khóa bảo mật.
   - Bàn giao cuối cùng đặt sẵn link bấm mở trực tiếp trình duyệt (KHÔNG bọc URL trong dấu backtick) kèm link mở thẳng thư mục trên máy tính.

YÊU CẦU TÍNH NĂNG ĐẦY ĐỦ CHO STIRLING-PDF PRO V02:
- Nếu máy có Java & muốn chạy `Stirling-PDF.jar` gốc thì giữ nguyên trong `core/stirling-pdf/`. Nếu máy CHƯA có Java (mặc định Windows văn phòng CPU-only), triển khai engine Python cục bộ bằng `PyMuPDF (fitz)` + `Pillow` + `qrcode` cài qua `python -m pip`.
- Nạp sẵn **5 Preset "Món Ăn Nấu Sẵn"** (có nút `✨ Chạy Thử Mẫu Ngay` tự tạo PDF mẫu 3 trang & chạy thật): (1) Hồ sơ nhẹ gửi Zalo, (2) Ký mộc & bản quyền KTCS, (3) Che đen vĩnh viễn SĐT/mật (True Redaction), (5) Gắn mã QR liên hệ, (6) Ghép 2 trang lên 1 tờ in tiết kiệm.
- Đầy đủ **6 nhóm — 36 công cụ PDF cục bộ** trong chế độ Chuyên Sâu:
  1. Tổ chức trang: Ghép (sắp xếp ▲▼), Tách khoảng/ZIP, Xóa, Đổi thứ tự, Xoay, Cắt lề, Đổi khổ giấy, Nhân bản, Chèn trang trắng, Chia đôi A3→A4, Ghép N-up (2/6/9).
  2. Chuyển đổi: PDF→PNG/JPG/WebP ZIP, Nhiều ảnh→PDF, Văn bản/MD→PDF, PDF→TXT/HTML/JSON, Chèn mã QR.
  3. Ký & Đóng dấu: Ký tay bằng chuột (Signature Pad PNG), Watermark chữ/lưới, Đóng dấu ảnh/Logo, Tô sáng từ khóa, Đánh số trang, Header/Footer.
  4. Bảo mật & Làm sạch: Khóa AES-256 (tùy chọn cấm in/copy/sửa), Mở khóa, Che đen vĩnh viễn (True Redaction), Xóa Metadata ẩn, Xóa annotations, Làm phẳng form, Đen trắng (Grayscale).
  5. Tối ưu & Kiểm tra: Nén 3 cấp chuẩn Zalo, So sánh 2 PDF (Diff), Xem/Sửa Metadata, Soi thông tin kỹ thuật, Trích toàn bộ ảnh gốc ZIP, Sửa lỗi cấu trúc (Repair).
  6. Tự động hóa: Pipeline đa bước không cần code.
- Sau khi xong, khởi động server tại `http://127.0.0.1:8101/`, chạy thử 5 Preset tải PDF thật, xác nhận `0` lỗi Console rồi đưa link bấm mở ngay.
```

---

## 3. 💰 Actual Budget Pro V02 (`actualbudget/actual (30.9k ⭐)` • Cổng 8102)

```text
Bạn là Trợ Lý Triển Khai Tự Hành trên Windows PC cho học viên 38–58 tuổi (chương trình Kiến Tạo Cuộc Sống xAI — https://kc2027.life).
Hãy kéo và cài đặt hoàn chỉnh **KTCS Actual Budget Pro V02** từ kho mã nguồn mở chính hãng:
- Repo gốc: https://github.com/actualbudget/actual
- Cổng cục bộ: `http://127.0.0.1:8102/`
- Dữ liệu SQLite riêng tư: `KTCS_BI_MAT_CA_NHAN/actual_data/actual_ktcs.db`

QUY TẮC BẮT BUỘC TRƯỚC KHI LÀM (TUÂN THỦ 100%):
1. Môi trường Windows PC CPU-only — KHÔNG ép cài Docker nặng. Tự kiểm tra git, python, node, java, ffmpeg; chỉ cài gói Python bằng `python -m pip` (CẤM gọi trực tiếp pip.exe). Nếu thiếu runtime (Java/Node/.NET) hoặc Windows chặn file .exe chưa ký (WinError 4551), tự chọn phương án cục bộ bảo toàn đầy đủ tính năng và ghi rõ lưu ý.
2. Tự chọn thư mục gốc an toàn: nếu máy có ổ D:\ thì đặt tại `D:\KTCS_6_Tinh_Hoa_Toan_Cau\`, nếu không thì đặt tại `%USERPROFILE%\KTCS_6_Tinh_Hoa_Toan_Cau\`. Video/tệp nặng (>25MB) xuất sang `D:\Video\` (hoặc `%USERPROFILE%\Videos\KTCS_Video\`). Tuyệt đối không ghi đè dữ liệu cũ (tự sao lưu nếu đã tồn tại).
3. Kiến trúc 3 Ngăn Lego & Bảo mật 3 lớp:
   - `01_LOI_CHUAN/core/`: Mã nguồn / bản thực thi gốc (KHÔNG sửa đè trực tiếp).
   - `02_TUY_BIEN_KTCS/custom/`: Vỏ Việt hóa, Preset mẫu, script khởi động 1 chạm.
   - `KTCS_BI_MAT_CA_NHAN/`: DB/cấu hình cá nhân, BẮT BUỘC khóa ngoài `.gitignore`.
   - TUYỆT ĐỐI KHÔNG đụng/sao chép mật khẩu Chrome, `User Data`, `Cookies`, `Login Data`, hay API key. KHÔNG `git push` lên GitHub khi tôi chưa duyệt.
4. LUẬT CẤM CẮT TÍNH NĂNG & Kiến Trúc Tảng Băng Trôi 2 Chế Độ:
   - Không lược bỏ tính năng gốc của repo GitHub để làm giao diện "gọn hơn".
   - `🟢 Chế Độ Nhàn Thân (Mặc định)`: Giao diện sáng dịu dễ nhìn cho tuổi 38–58, font `Be Vietnam Pro`, cỡ chữ tối thiểu `18px`, không rớt từ mồ côi trên tiêu đề chính, không dùng số 4 trong cấu trúc trang, kèm 3–5 Preset "Món Ăn Nấu Sẵn" + nút `✨ Chạy Thử Mẫu Ngay`.
   - `⚙️ Chế Độ Chuyên Sâu (1 chạm mở toàn bộ)`: Giữ 100% tính năng & thông số gốc, Việt hóa nhãn kèm chú thích tooltip khi rê chuột.
   - Gắn sẵn 3 tiện ích đồng bộ: `A- / A+` đổi cỡ chữ (>=18px), `❓ Hướng Dẫn 60 Giây` (kèm giọng đọc tiếng Việt `vi-VN`), `↩️ Khôi Phục Mặc Định` (không xóa DB thật), công tắc `☀️ Sáng / 🌙 Tối` và phím dừng khẩn cấp `Ctrl + Shift + Q`.
5. Cổng kiểm chứng & Bàn giao 1 chạm:
   - Tạo file `.bat` khởi động 1 chạm & file `.bat` dừng an toàn theo cổng.
   - Tự kiểm chứng `/api/health` trả `200 OK`, `0` lỗi Console trình duyệt, tiếng Việt UTF-8 sạch, bấm thử 1 Preset, chuyển qua lại Nhàn Thân ↔ Chuyên Sâu, `0` rò rỉ khóa bảo mật.
   - Bàn giao cuối cùng đặt sẵn link bấm mở trực tiếp trình duyệt (KHÔNG bọc URL trong dấu backtick) kèm link mở thẳng thư mục trên máy tính.

YÊU CẦU TÍNH NĂNG ĐẦY ĐỦ CHO ACTUAL BUDGET PRO V02:
- Ghi nhận nguồn gốc `actualbudget/actual`. Nếu máy chưa có Node.js, dựng engine Web Local-First bằng Python + SQLite bảo toàn đầy đủ nghiệp vụ Envelope Budgeting (và ghi rõ hướng dẫn tùy chọn tải thêm `Actual-windows-x64.exe` từ GitHub Releases nếu muốn).
- Nạp sẵn **5 Hũ Tài Chính gia đình** (không dùng số 4): (1) Gia đình & Sinh hoạt, (2) Dưỡng Thân & Sức khỏe, (3) Học Tập Diamond xAI, (5) Quỹ Từ Tâm & Báo hiếu, (6) Dự Phòng & An Toàn.
- Chế độ Chuyên Sâu đầy đủ: Đa tài khoản (Tiền mặt, Ngân hàng, Ví điện tử, Tài sản ngoài ngân sách), chuyển tháng `◀ ▶`, Thu / Chi / Chuyển Hũ / **Chia nhỏ giao dịch (Split)**, trạng thái Cleared/Reconciled & nút Đối chiếu số dư, **Giao dịch định kỳ (Schedules)**, **Quy tắc tự gán Hũ theo từ khóa (Rules)**, thêm Hũ/sửa hạn mức, cảnh báo chạm 85%/100%, Biểu đồ Donut + Cột Thu–Chi 6 tháng + Tài sản ròng (Net Worth), tìm kiếm & lọc, **Xuất Excel CSV UTF-8 BOM**, **Nhập CSV**, **Sao lưu toàn bộ JSON**.
- Nạp sẵn 5 Preset (Ghi thu nhập mẫu, Chi đi chợ hữu cơ, Chia đều 5 Hũ tỷ lệ vàng, Áp dụng lịch định kỳ, Tải Backup JSON).
- Sau khi xong, khởi động server tại `http://127.0.0.1:8102/`, kiểm tra API + Backup JSON + `0` lỗi Console rồi đưa link bấm mở ngay.
```

---

## 4. 📝 Memos Pro V02 (`usememos/memos (65.1k ⭐)` • Cổng 8103)

```text
Bạn là Trợ Lý Triển Khai Tự Hành trên Windows PC cho học viên 38–58 tuổi (chương trình Kiến Tạo Cuộc Sống xAI — https://kc2027.life).
Hãy kéo và cài đặt hoàn chỉnh **KTCS Memos Pro V02** từ kho mã nguồn mở chính hãng:
- Repo gốc: https://github.com/usememos/memos
- Cổng cục bộ: `http://127.0.0.1:8103/`
- Cơ sở dữ liệu & ảnh đính kèm: `KTCS_BI_MAT_CA_NHAN/memos_data/`

QUY TẮC BẮT BUỘC TRƯỚC KHI LÀM (TUÂN THỦ 100%):
1. Môi trường Windows PC CPU-only — KHÔNG ép cài Docker nặng. Tự kiểm tra git, python, node, java, ffmpeg; chỉ cài gói Python bằng `python -m pip` (CẤM gọi trực tiếp pip.exe). Nếu thiếu runtime (Java/Node/.NET) hoặc Windows chặn file .exe chưa ký (WinError 4551), tự chọn phương án cục bộ bảo toàn đầy đủ tính năng và ghi rõ lưu ý.
2. Tự chọn thư mục gốc an toàn: nếu máy có ổ D:\ thì đặt tại `D:\KTCS_6_Tinh_Hoa_Toan_Cau\`, nếu không thì đặt tại `%USERPROFILE%\KTCS_6_Tinh_Hoa_Toan_Cau\`. Video/tệp nặng (>25MB) xuất sang `D:\Video\` (hoặc `%USERPROFILE%\Videos\KTCS_Video\`). Tuyệt đối không ghi đè dữ liệu cũ (tự sao lưu nếu đã tồn tại).
3. Kiến trúc 3 Ngăn Lego & Bảo mật 3 lớp:
   - `01_LOI_CHUAN/core/`: Mã nguồn / bản thực thi gốc (KHÔNG sửa đè trực tiếp).
   - `02_TUY_BIEN_KTCS/custom/`: Vỏ Việt hóa, Preset mẫu, script khởi động 1 chạm.
   - `KTCS_BI_MAT_CA_NHAN/`: DB/cấu hình cá nhân, BẮT BUỘC khóa ngoài `.gitignore`.
   - TUYỆT ĐỐI KHÔNG đụng/sao chép mật khẩu Chrome, `User Data`, `Cookies`, `Login Data`, hay API key. KHÔNG `git push` lên GitHub khi tôi chưa duyệt.
4. LUẬT CẤM CẮT TÍNH NĂNG & Kiến Trúc Tảng Băng Trôi 2 Chế Độ:
   - Không lược bỏ tính năng gốc của repo GitHub để làm giao diện "gọn hơn".
   - `🟢 Chế Độ Nhàn Thân (Mặc định)`: Giao diện sáng dịu dễ nhìn cho tuổi 38–58, font `Be Vietnam Pro`, cỡ chữ tối thiểu `18px`, không rớt từ mồ côi trên tiêu đề chính, không dùng số 4 trong cấu trúc trang, kèm 3–5 Preset "Món Ăn Nấu Sẵn" + nút `✨ Chạy Thử Mẫu Ngay`.
   - `⚙️ Chế Độ Chuyên Sâu (1 chạm mở toàn bộ)`: Giữ 100% tính năng & thông số gốc, Việt hóa nhãn kèm chú thích tooltip khi rê chuột.
   - Gắn sẵn 3 tiện ích đồng bộ: `A- / A+` đổi cỡ chữ (>=18px), `❓ Hướng Dẫn 60 Giây` (kèm giọng đọc tiếng Việt `vi-VN`), `↩️ Khôi Phục Mặc Định` (không xóa DB thật), công tắc `☀️ Sáng / 🌙 Tối` và phím dừng khẩn cấp `Ctrl + Shift + Q`.
5. Cổng kiểm chứng & Bàn giao 1 chạm:
   - Tạo file `.bat` khởi động 1 chạm & file `.bat` dừng an toàn theo cổng.
   - Tự kiểm chứng `/api/health` trả `200 OK`, `0` lỗi Console trình duyệt, tiếng Việt UTF-8 sạch, bấm thử 1 Preset, chuyển qua lại Nhàn Thân ↔ Chuyên Sâu, `0` rò rỉ khóa bảo mật.
   - Bàn giao cuối cùng đặt sẵn link bấm mở trực tiếp trình duyệt (KHÔNG bọc URL trong dấu backtick) kèm link mở thẳng thư mục trên máy tính.

YÊU CẦU TÍNH NĂNG ĐẦY ĐỦ CHO MEMOS PRO V02:
- Ưu tiên tải bản binary chính hãng Windows amd64 từ GitHub Releases (`memos.exe`) lưu vào `01_LOI_CHUAN/core/memos/` và chạy với `--addr 127.0.0.1 --port 8103 --data <memos_data>`. Nếu chính sách Windows Application Control chặn file .exe chưa ký (`WinError 4551`), giữ nguyên bản gốc không xóa và tự động chạy engine Python + SQLite tương thích đầy đủ tại cổng `8103`.
- Nạp sẵn **5 Preset mẫu** (Nhật ký Biết Ơn `#BietOn`, Kế hoạch Ô 2 `#O2`, Tóm tắt sách hay, Kịch bản Reels 60s, Đúc kết sau buổi học).
- Đầy đủ tính năng Memos gốc: Timeline theo ngày, **Lịch nhiệt 91 ngày (Heatmap)** bấm lọc theo ngày, Markdown đầy đủ (H1–H3, đậm, nghiêng, quote, code block, link, **Checklist `- [ ]` bấm tick trực tiếp**), Ghim (Pin), Sửa tại chỗ, Lưu trữ (Archive), **Quyền riêng tư (Private/Protected/Public)**, **Bình luận nối tiếp (Comments)**, **Liên kết chéo giữa ghi chú (Relations/Backlinks)**, Thư viện ảnh đính kèm (Resources), bộ lọc nhanh (`has:task`, `has:image`, `has:link`), tìm toàn văn, REST API `/api/v1/memos`, Xuất/Nhập Markdown & JSON.
- Sau khi xong, khởi động server tại `http://127.0.0.1:8103/`, kiểm tra `/api/v1/memos` + `0` lỗi Console rồi đưa link bấm mở ngay.
```

---

## 5. 🎬 LosslessCut Studio V02 (`mifi/lossless-cut (47.2k ⭐)` • Desktop + Cổng 8105)

```text
Bạn là Trợ Lý Triển Khai Tự Hành trên Windows PC cho học viên 38–58 tuổi (chương trình Kiến Tạo Cuộc Sống xAI — https://kc2027.life).
Hãy kéo và cài đặt hoàn chỉnh **KTCS LosslessCut Studio V02** từ kho mã nguồn mở chính hãng:
- Repo gốc: https://github.com/mifi/lossless-cut
- Bản Desktop Portable: `01_LOI_CHUAN/core/lossless-cut/LosslessCut.exe`
- Bảng điều khiển Web V02: `http://127.0.0.1:8105/`
- Thư mục xuất video mặc định: `D:\Video\` (hoặc `%USERPROFILE%\Videos\KTCS_Video\` nếu không có ổ D:)

QUY TẮC BẮT BUỘC TRƯỚC KHI LÀM (TUÂN THỦ 100%):
1. Môi trường Windows PC CPU-only — KHÔNG ép cài Docker nặng. Tự kiểm tra git, python, node, java, ffmpeg; chỉ cài gói Python bằng `python -m pip` (CẤM gọi trực tiếp pip.exe). Nếu thiếu runtime (Java/Node/.NET) hoặc Windows chặn file .exe chưa ký (WinError 4551), tự chọn phương án cục bộ bảo toàn đầy đủ tính năng và ghi rõ lưu ý.
2. Tự chọn thư mục gốc an toàn: nếu máy có ổ D:\ thì đặt tại `D:\KTCS_6_Tinh_Hoa_Toan_Cau\`, nếu không thì đặt tại `%USERPROFILE%\KTCS_6_Tinh_Hoa_Toan_Cau\`. Video/tệp nặng (>25MB) xuất sang `D:\Video\` (hoặc `%USERPROFILE%\Videos\KTCS_Video\`). Tuyệt đối không ghi đè dữ liệu cũ (tự sao lưu nếu đã tồn tại).
3. Kiến trúc 3 Ngăn Lego & Bảo mật 3 lớp:
   - `01_LOI_CHUAN/core/`: Mã nguồn / bản thực thi gốc (KHÔNG sửa đè trực tiếp).
   - `02_TUY_BIEN_KTCS/custom/`: Vỏ Việt hóa, Preset mẫu, script khởi động 1 chạm.
   - `KTCS_BI_MAT_CA_NHAN/`: DB/cấu hình cá nhân, BẮT BUỘC khóa ngoài `.gitignore`.
   - TUYỆT ĐỐI KHÔNG đụng/sao chép mật khẩu Chrome, `User Data`, `Cookies`, `Login Data`, hay API key. KHÔNG `git push` lên GitHub khi tôi chưa duyệt.
4. LUẬT CẤM CẮT TÍNH NĂNG & Kiến Trúc Tảng Băng Trôi 2 Chế Độ:
   - Không lược bỏ tính năng gốc của repo GitHub để làm giao diện "gọn hơn".
   - `🟢 Chế Độ Nhàn Thân (Mặc định)`: Giao diện sáng dịu dễ nhìn cho tuổi 38–58, font `Be Vietnam Pro`, cỡ chữ tối thiểu `18px`, không rớt từ mồ côi trên tiêu đề chính, không dùng số 4 trong cấu trúc trang, kèm 3–5 Preset "Món Ăn Nấu Sẵn" + nút `✨ Chạy Thử Mẫu Ngay`.
   - `⚙️ Chế Độ Chuyên Sâu (1 chạm mở toàn bộ)`: Giữ 100% tính năng & thông số gốc, Việt hóa nhãn kèm chú thích tooltip khi rê chuột.
   - Gắn sẵn 3 tiện ích đồng bộ: `A- / A+` đổi cỡ chữ (>=18px), `❓ Hướng Dẫn 60 Giây` (kèm giọng đọc tiếng Việt `vi-VN`), `↩️ Khôi Phục Mặc Định` (không xóa DB thật), công tắc `☀️ Sáng / 🌙 Tối` và phím dừng khẩn cấp `Ctrl + Shift + Q`.
5. Cổng kiểm chứng & Bàn giao 1 chạm:
   - Tạo file `.bat` khởi động 1 chạm & file `.bat` dừng an toàn theo cổng.
   - Tự kiểm chứng `/api/health` trả `200 OK`, `0` lỗi Console trình duyệt, tiếng Việt UTF-8 sạch, bấm thử 1 Preset, chuyển qua lại Nhàn Thân ↔ Chuyên Sâu, `0` rò rỉ khóa bảo mật.
   - Bàn giao cuối cùng đặt sẵn link bấm mở trực tiếp trình duyệt (KHÔNG bọc URL trong dấu backtick) kèm link mở thẳng thư mục trên máy tính.

YÊU CẦU TÍNH NĂNG ĐẦY ĐỦ CHO LOSSLESSCUT STUDIO V02:
- Tải bản chính hãng `LosslessCut-win-x64.7z` từ GitHub Releases mới nhất, giải nén vào `01_LOI_CHUAN/core/lossless-cut/` (dùng `tar -xf` hoặc cài `py7zr` qua `python -m pip`). **TUYỆT ĐỐI KHÔNG sửa đổi `app.asar` hay lõi gốc.**
- Dựng thêm **Vỏ Web Tảng Băng Trôi (cổng `8105`)** dùng chính `ffmpeg.exe` & `ffprobe.exe` tích hợp trong LosslessCut để hỗ trợ học viên:
  - Nút lớn mở thẳng **LosslessCut Desktop chính hãng** + nút mở thư mục `D:\Video\`.
  - **5 Preset Lossless 1 chạm** (cắt đoạn `-c copy` không render lại, đổi vỏ MKV/MOV→MP4, tách riêng audio MP3, chụp ảnh bìa JPG, phát hiện khoảng lặng để cắt bài giảng Zoom).
  - Chế độ Chuyên Sâu: soi thông số codec/track bằng `ffprobe`, tắt âm thanh (`-an`), xoay metadata 90°, cắt chính xác theo `-ss`/`-to`, hiện & copy câu lệnh FFmpeg thật.
- Sau khi xong, xác nhận `LosslessCut.exe` sẵn sàng + cổng `8105` trả `200 OK` + `0` lỗi Console rồi đưa link bấm mở ngay.
```

---

## 6. 🌱 OpenHabitTracker Pro V02 (`Jinjinov/OpenHabitTracker (317 ⭐)` • Cổng 8106)

```text
Bạn là Trợ Lý Triển Khai Tự Hành trên Windows PC cho học viên 38–58 tuổi (chương trình Kiến Tạo Cuộc Sống xAI — https://kc2027.life).
Hãy kéo và cài đặt hoàn chỉnh **KTCS OpenHabitTracker Pro V02** từ kho mã nguồn mở chính hãng:
- Repo gốc: https://github.com/Jinjinov/OpenHabitTracker
- Cổng cục bộ: `http://127.0.0.1:8106/`
- Dữ liệu SQLite riêng tư: `KTCS_BI_MAT_CA_NHAN/habit_data/habits_ktcs.db`

QUY TẮC BẮT BUỘC TRƯỚC KHI LÀM (TUÂN THỦ 100%):
1. Môi trường Windows PC CPU-only — KHÔNG ép cài Docker nặng. Tự kiểm tra git, python, node, java, ffmpeg; chỉ cài gói Python bằng `python -m pip` (CẤM gọi trực tiếp pip.exe). Nếu thiếu runtime (Java/Node/.NET) hoặc Windows chặn file .exe chưa ký (WinError 4551), tự chọn phương án cục bộ bảo toàn đầy đủ tính năng và ghi rõ lưu ý.
2. Tự chọn thư mục gốc an toàn: nếu máy có ổ D:\ thì đặt tại `D:\KTCS_6_Tinh_Hoa_Toan_Cau\`, nếu không thì đặt tại `%USERPROFILE%\KTCS_6_Tinh_Hoa_Toan_Cau\`. Video/tệp nặng (>25MB) xuất sang `D:\Video\` (hoặc `%USERPROFILE%\Videos\KTCS_Video\`). Tuyệt đối không ghi đè dữ liệu cũ (tự sao lưu nếu đã tồn tại).
3. Kiến trúc 3 Ngăn Lego & Bảo mật 3 lớp:
   - `01_LOI_CHUAN/core/`: Mã nguồn / bản thực thi gốc (KHÔNG sửa đè trực tiếp).
   - `02_TUY_BIEN_KTCS/custom/`: Vỏ Việt hóa, Preset mẫu, script khởi động 1 chạm.
   - `KTCS_BI_MAT_CA_NHAN/`: DB/cấu hình cá nhân, BẮT BUỘC khóa ngoài `.gitignore`.
   - TUYỆT ĐỐI KHÔNG đụng/sao chép mật khẩu Chrome, `User Data`, `Cookies`, `Login Data`, hay API key. KHÔNG `git push` lên GitHub khi tôi chưa duyệt.
4. LUẬT CẤM CẮT TÍNH NĂNG & Kiến Trúc Tảng Băng Trôi 2 Chế Độ:
   - Không lược bỏ tính năng gốc của repo GitHub để làm giao diện "gọn hơn".
   - `🟢 Chế Độ Nhàn Thân (Mặc định)`: Giao diện sáng dịu dễ nhìn cho tuổi 38–58, font `Be Vietnam Pro`, cỡ chữ tối thiểu `18px`, không rớt từ mồ côi trên tiêu đề chính, không dùng số 4 trong cấu trúc trang, kèm 3–5 Preset "Món Ăn Nấu Sẵn" + nút `✨ Chạy Thử Mẫu Ngay`.
   - `⚙️ Chế Độ Chuyên Sâu (1 chạm mở toàn bộ)`: Giữ 100% tính năng & thông số gốc, Việt hóa nhãn kèm chú thích tooltip khi rê chuột.
   - Gắn sẵn 3 tiện ích đồng bộ: `A- / A+` đổi cỡ chữ (>=18px), `❓ Hướng Dẫn 60 Giây` (kèm giọng đọc tiếng Việt `vi-VN`), `↩️ Khôi Phục Mặc Định` (không xóa DB thật), công tắc `☀️ Sáng / 🌙 Tối` và phím dừng khẩn cấp `Ctrl + Shift + Q`.
5. Cổng kiểm chứng & Bàn giao 1 chạm:
   - Tạo file `.bat` khởi động 1 chạm & file `.bat` dừng an toàn theo cổng.
   - Tự kiểm chứng `/api/health` trả `200 OK`, `0` lỗi Console trình duyệt, tiếng Việt UTF-8 sạch, bấm thử 1 Preset, chuyển qua lại Nhàn Thân ↔ Chuyên Sâu, `0` rò rỉ khóa bảo mật.
   - Bàn giao cuối cùng đặt sẵn link bấm mở trực tiếp trình duyệt (KHÔNG bọc URL trong dấu backtick) kèm link mở thẳng thư mục trên máy tính.

YÊU CẦU TÍNH NĂNG ĐẦY ĐỦ CHO OPENHABITTRACKER PRO V02:
- Ghi nhận nguồn gốc `Jinjinov/OpenHabitTracker`. Vì máy Windows phổ thông chưa cài .NET/Docker, triển khai engine Web Local-First bằng Python + SQLite + PyYAML (`python -m pip install pyyaml`) bảo toàn đầy đủ **3 thực thể gốc**: **Thói quen (Habits) + Công việc (Tasks kèm hạn, thời lượng, checklist) + Ghi chú Markdown (Notes)**.
- Nạp sẵn **5 thói quen mẫu Thân – Tâm – Trí**: Chạy bộ sáng, Đọc sách, AI Ô 2, Uống nước, Biết ơn; kèm **5 Preset** `✨ Chạy Thử Mẫu Ngay`.
- Chế độ Chuyên Sâu đầy đủ: **3 chế độ xem** (7 ngày / 30 ngày / Hôm nay), chỉ số % cân bằng Thân – Tâm – Trí, **tỷ lệ quá hạn % (Overdue Ratio)**, lặp tùy chỉnh theo chu kỳ N ngày, đo theo Lần/Phút/Số lượng, độ ưu tiên, **11 kiểu sắp xếp**, tìm kiếm & lọc, **Biểu đồ cột theo thứ + Top 10 chuỗi dài nhất**, **Thùng rác khôi phục an toàn (Trash)**, **Đồng hồ Pomodoro Ô 2 (25p/45p/5p)** có chuông báo, Nhật ký hôm nay, nút Copy báo cáo tuần gửi Zalo, **Xuất/Nhập đủ 4 định dạng: JSON, YAML, TSV, Markdown**.
- Sau khi xong, khởi động server tại `http://127.0.0.1:8106/`, kiểm tra 3 thực thể + đủ API export + `0` lỗi Console rồi đưa link bấm mở ngay.
```

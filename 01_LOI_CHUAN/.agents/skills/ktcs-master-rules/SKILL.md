---
name: ktcs-master-rules
description: >-
  Bộ quy tắc chuẩn mực tối thượng cho mọi bài giảng HTML 4D 22 trang của Tuấn Tử Tế (KTCSxAI — Kiến Tạo Cuộc Sống ích Ây ai)
  dành cho học viên trung niên 38–58 tuổi: kế thừa bộ khung V08.7/V18 Cinema Master, cấu trúc thư mục 6 nhóm đồng bộ,
  cỡ chữ 200% Be Vietnam Pro khóa từ mồ côi, 5 hiệu ứng chuyển thẻ, nút Đảo Trái/Phải, KTCSAudioLock ưu tiên giọng thật,
  sản xuất 66 file media 16:9 ẩn danh 100% qua Google Flow CDP đa cổng và kỷ luật không đẩy GitHub khi chưa duyệt.
---

# QUY TẮC CHUẨN MỰC BÀI GIẢNG HTML 4D — KTCSxAI (TUẤN TỬ TẾ)

Áp dụng tự động cho mọi dự án bài giảng tương tác mới trong hệ sinh thái **Kiến Tạo Cuộc Sống ích Ây ai (`KTCSxAI`)** dành cho học viên trung niên **38–58 tuổi**.

---

## 1. Kế Thừa Bộ Khung & Cấu Trúc Thư Mục Đồng Bộ

1. **Kế thừa bộ khung kỹ thuật hoàn chỉnh (`V08.7 / V18 Cinema Master`)**:
   - Xóa sạch toàn bộ nội dung bài cũ khi sang dự án mới (không giữ bài cũ, không nhân bản lên 30 trang).
   - Nạp đúng số trang nội dung mới kèm `<script id="bot-data-v17" type="application/json">`.
2. **Môi trường Python an toàn**:
   - Luôn cài đặt thư viện qua `python -m pip` / `.venv` (tuyệt đối không gọi trực tiếp `pip.exe`).
3. **Cấu trúc thư mục chuẩn 6 nhóm**:
   - `01_Bai_Giang_HTML_4D/`: File HTML 4D nâng cấp + `server_7892.py` + `yt-bridge.html` + `CHAY_BAI_GIANG_LOCAL.bat` (chạy cổng `http://127.0.0.1:7892`).
   - `02_Anh_Ve_Tay_16_9/`: `slide_01.png` .. `slide_NN.png` (+ `.webp`) — Tranh vẽ tay tươi đẹp 16:9.
   - `03_Anh_AI_Dien_Anh_16_9/`: `slide_01.png` .. `slide_NN.png` (+ `.webp`) — Ảnh điện ảnh chân thực 16:9.
   - `04_Video_Flow_16_9/`: Directory Junction trỏ sang `D:\Video\KTCS_xAI_Moi_San_Xuat\<YYYYMMDD>\KTCSxAI\<Ten_Du_An>\` chứa `[Cảnh 01 - Tiêu đề VN] English Keyframe.mp4` .. `[Cảnh NN - ...]`. Đồng thời tạo `Video_Da_Xuat_O_D\<YYYYMMDD>\` theo quy tắc lưu trữ ổ `D:\`.
   - `05_Thuyet_Minh_Audio/`: `slide_01.mp3` .. `slide_NN.mp3` (giọng chuẩn mặc định + `slide_XX_female.mp3`) và **tự động ưu tiên phát file ghi âm giọng thật của Tuấn Tử Tế** (`slide_XX_tuan.mp3` hoặc ghi đè `slide_XX.mp3`).
   - `06_Bao_Cao_Kiem_Dinh/`: Báo cáo kiểm định tự động + kết quả QA.

---

## 2. Xưng Hô, Ngôn Từ & Phát Âm TTS

- **Xưng hô tuyệt đối**: Luôn xưng là **Tuấn Tử Tế** khi giao tiếp với học viên và khán giả (**tuyệt đối KHÔNG bao giờ xưng "Thầy"**).
- **Chuẩn chính tả & ký hiệu**:
  - Giữ chuẩn **`KTCSxAI`** và **`xAI`** trên giao diện (cấm `KXDMxAI`).
  - Cấm ký hiệu mũi tên đôi (`==>`); thay bằng **`trở thành`**, **`tạo nên`**, **`trở nên`**, **`tạo ra`**.
- **Hàm chuẩn hóa phát âm TTS (chỉ ánh xạ đúng 1 lần duy nhất)**:
  1. `\bKTCS[\s\-]*xAI\b` → `"Kiến Tạo Cuộc Sống ích Ây ai"`
  2. `(?<![A-Za-z0-9])xAI(?![A-Za-z0-9])` → `"ích ây ai"`

---

## 3. Giao Diện 200%, Tương Tác 4D & Âm Thanh (`KTCSAudioLock`)

- Phông **`Be Vietnam Pro`**, cỡ chữ mặc định **`200%`** (`--font-scale: 2`), khóa từ mồ côi tuyệt đối bằng `&nbsp;`, không tràn lề trên khung `99vw`.
- **Hệ Thống Hiệu Ứng Thẻ Mặc Định `🎲 Ngẫu Nhiên (Random)` + Khóa Thủ Công (`localStorage`)**:
  - Mở bài giảng luôn mặc định chế độ **`🎲 Ngẫu Nhiên (Random)`**, mỗi lần lật thẻ hoặc chuyển trang tự chọn ngẫu nhiên **không lặp 2 lần liên tiếp** từ kho **7 hiệu ứng cao cấp**: (1) **Lật 3D Không Gian (`3D Flip`)** kèm hạt ánh sáng vàng, (2) **Trượt Ngang Điện Ảnh (`Horizontal Slide`)**, (3) **Trượt Dọc Cuộn Trang (`Vertical Glide`)**, (4) **Thu Phóng Sâu (`Cinema Zoom`)**, (5) **Xoay Mở Rèm Ánh Sáng (`Curtain Reveal`)**, (6) **Nở Cánh Sen Mềm Mại (`Lotus Bloom Fade`)**, (7) **Lật Trang Sách Cổ Điển (`Book Page Turn`)**.
  - Cho phép Tuấn Tử Tế / học viên bấm khóa thủ công vào bất kỳ hiệu ứng riêng lẻ nào và lưu trạng thái vào `localStorage`.
- **Nguyên Tắc Thiết Kế Cốt Lõi — Tập Trung 100% Vào Nội Dung Trình Chiếu (Chuẩn V21.3)**:
  - **Giấu toàn bộ nút chức năng vào Menu ẩn (`#hudTopbar`):** Mọi nút công cụ phụ (`Copy Trang`, `Sửa Chữ`, `KTCSAudioLock`, hiệu ứng, pháo hoa, giọng đọc, phong cách, bố cục, Whiteboard, Trợ lý AI, Nhật ký, Đổi Media, Thêm Trang, Canvas...) đều gom gọn vào thanh Menu ẩn phía trên (`F11` Auto-Hide / Hover `16px` / `☰ Menu` / phím `M`) — chỉ gọi ra khi cần để người học 38–58 tuổi tập trung tuyệt đối vào nội dung bài giảng.
  - **Tiêu đề chính dàn trải 100% trái–phải:** Bỏ hoàn toàn `.slide-tag` và `.slide-era-pill` thừa phía trên bên trái; `.slide-header` chỉ giữ duy nhất `<h1 class="slide-title">` gọn gàng toàn chiều ngang.
  - **Chữ trong Thẻ 4D luôn Auto-Fit mọi kích thước:** Dùng `grid-template-columns: minmax(0, 1fr)`, `container-type: inline-size`, `font-size: clamp(...cqi...)` và `lockCardOrphanWords()` để tuyệt đối không cắt ngang hay cắt dọc chữ thẻ ở cỡ mặc định `200%`.
  - **Nút `⇅ Đổi Vị Trí Thẻ` (`toggleCardsAboveText`, lưu `ktcs_cards_above_text`):** Đổi vị trí **toàn bộ khối 3 Thẻ 4D lên PHÍA TRÊN ↔ xuống PHÍA DƯỚI** so với khối nội dung Text trước đó.
  - **Bộ 3 Vị Trí Khu Vực Thẻ (`⬅️ Trái` – `➡️ Phải` – `⬇️ Dưới`, phím `S`) & Chuyển Độc Lập Từng Khối Dưới Media (mặc định `cards`, phím `U`):**
    - Tách độc lập `#textContentBlock` và `#cardsContentBlock` kèm vùng đón `#underMediaSlot` ngay dưới Media 16:9 (`--left-col-w: 48%`).
    - **`🃏 Thẻ Dưới Media` (`underMediaMode = 'cards'`, mặc định):** Chỉ chuyển duy nhất **Khối Thẻ 4D** xuống ngay dưới Media 16:9, giữ nguyên **Khối Chữ Text** ở cột bên (hiển thị đầy đủ 100% nội dung chính ngay trên 1 màn hình, triệt tiêu khoảng trống thừa).
    - **`📝 Chữ Dưới Media` (`underMediaMode = 'text'`):** Chỉ chuyển duy nhất **Khối Chữ Text** xuống ngay dưới Media, giữ nguyên **Khối Thẻ 4D** rộng rãi ở cột bên.
    - **`◫ Gộp Cột Bên` (`underMediaMode = 'none'`):** Đưa cả Khối Chữ và Khối Thẻ về cùng cột nội dung (phối hợp với `⇅ Đổi Vị Trí Thẻ` Trên/Dưới).
  1. **Bố Cục 1 — Song Hành Kéo Giãn (`Split 2 Cột`)**: Media 16:9 & Thẻ Nội Dung trên `99vw`, có thanh chia cột kéo thả và bộ 3 vị trí thẻ **`⬅️ Trái` / `➡️ Phải` / `⬇️ Dưới`**.
  2. **Bố Cục 2 — Rạp Chiếu Phim (`Cinema Stage`)**: Phóng lớn khung Media phía trên, thẻ chữ kính mờ đặt gọn phía dưới.
  3. **Bố Cục 3 — Sân Khấu Trích Dẫn (`Spotlight Card`)**: Phóng đại thẻ nội dung & câu nói đinh `200%` vào trung tâm trên nền media làm mờ nghệ thuật.
  4. **Bố Cục 4 — Tương Tác Kính Nổi (`Zen Floating`)**: Toàn màn hình media sống động kèm thẻ kính mờ có thể thu gọn / kéo nhẹ sang góc để kết hợp bảng vẽ Whiteboard.
- **Tự Động Ẩn Khối Menu & Công Cụ Phía Trên Khi Trình Chiếu Toàn Màn Hình (`F11` Auto-Hide Top Menu — Hover + Toggle Button + Phím `M`)**:
  - **Nhận diện Toàn Màn Hình Kép (`syncFullscreenState()`):** Kiểm tra đồng thời cả **3 điều kiện**: (1) `!!document.fullscreenElement`, (2) `window.matchMedia('(display-mode: fullscreen)').matches`, (3) `(window.innerHeight >= screen.height - 6 && window.innerWidth >= screen.width - 6)`. Lắng nghe liên tục trên `fullscreenchange`, `resize`, `DOMContentLoaded` và `keydown` (`F11`, kiểm tra lại sau `150ms`) để gắn/gỡ `body.is-fullscreen-mode`. Lưu ý: hàm đổi phong cách màu (`changeStyle`) bắt buộc chỉ thêm/gỡ class `style-*`, tuyệt đối không ghi đè `document.body.className`.
  - **Hiệu ứng Ẩn / Thả & Mở Rộng Sân Khấu `100dvh`:** Khi `body.is-fullscreen-mode` (hoặc `body.menu-manual-collapsed`) kích hoạt, khối `.hud-topbar` chuyển sang `position: fixed; top: 0; left: 0; right: 0; z-index: 9999; transform: translateY(-105%); transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.25s ease;`, còn `.deck-viewport` tự động mở rộng trọn **`100dvh`** (`margin-top: 0`), triệt tiêu hoàn toàn khoảng trống phía trên ở cả 3 vị trí thẻ (`⬅️ Trái` – `➡️ Phải` – `⬇️ Dưới`).
  - **2 Cách Gọi Menu Cực Tiện Lợi + Phím Tắt `M`:**
    1. **Di chuột lên mép trên cùng (`Hover Drop-down`):** Dải cảm biến tàng hình `#fsTopHoverSensor` (`height: 16px; position: fixed; top: 0; left: 0; right: 0; z-index: 9998`) kích hoạt `menu-hover-open` trượt mượt menu xuống (`translateY(0)`); rời chuột khỏi menu (khi không đang khóa mở) đợi **`350ms`** chống rung rồi tự động thu gọn lên.
    2. **Nút bấm `☰ Menu` nổi siêu gọn (`Click Toggle`):** Nút kính mờ `#fsMenuToggleBtn` ở mép trên màn hình (`z-index: 10000; opacity: 0.42`, hover sáng `opacity: 1`). Bấm lần 1 bật `menu-pinned-open` thả & giữ mở ổn định (đổi nhãn `▲ Thu gọn` và hạ dưới mép topbar tránh che nút); bấm lần 2 gỡ `menu-pinned-open` thu gọn ngay lập tức.
    3. **Phím tắt `M`:** Bật/tắt nhanh khối menu trên cùng ngay cả lúc đang giảng trên Zoom (tự bỏ qua khi con trỏ đang nhập liệu trong `INPUT`/`TEXTAREA`/`SELECT`/`contentEditable`).
- **4 Phong Cách Thị Giác Khác Biệt Rõ Nét**: *Điện Ảnh Đêm Sao*, *Sáng Ấm Bình Minh*, *Xanh Biển Nha Trang*, *Vàng Sen Thiền Định*.
- **Thẻ Thực Hành AI Copy 1-Click**: Hỗ trợ khu vực thẻ câu lệnh thực hành AI với nút **`📋 Sao Chép 1-Click`** ngay trong trang bài giảng.
- **KTCSAudioLock**:
  - Click vùng trống trên trang **không làm dừng giọng đọc**.
  - Chuyển trang lập tức ngắt giọng cũ và cập nhật toàn bộ phụ đề sang trang mới.
  - Có công tắc **"Tự Đọc Trang Mới Khi Chuyển Trang"**.
  - Nút **Play - Tiếp tục thuyết minh** đọc tiếp ngay lập tức; hỗ trợ chọn Nam/Nữ hoặc nạp trực tiếp giọng thật Tuấn Tử Tế.
- Trang cuối tích hợp **Bàn Cờ Canvas 4 cột** lưu vĩnh viễn qua API cục bộ.
- Mỗi trang có đủ 4 nút chuyển media: **(1) Tranh Vẽ Tay**, **(2) Ảnh Điện Ảnh**, **(3) Video Google Flow MP4**, **(4) Video YouTube 16:9** (qua `yt-bridge.html` cổng `7892`).

---

## 4. Sản Xuất Media Google Flow 16:9 & Đối Soát Khớp Trang

- Kết nối song song các cổng Chrome CDP Google Flow PRO đang đăng nhập sẵn (`9224, 9225, 9226, 9230, 9232, 9235, 9236`).
- **Quy tắc nội dung & prompt Flow:**
  - Nếu bài giảng yêu cầu chiều sâu lịch sử thực tế (`> 2.500 năm`), phần chữ/thuyết minh dùng sự kiện & nhân vật lịch sử xác thực (kèm link YouTube đã kiểm tra `oEmbed`); khi tạo prompt ảnh/video Flow, ưu tiên mô tả bối cảnh/khung cảnh điện ảnh sạch sẽ, tuyệt đối không gắn thương hiệu, từ nhạy cảm, `television`, `broadcast`, `documentary` (chế độ ẩn danh mặc định vẫn cấm tên riêng khi dự án yêu cầu ẩn danh).
  - Prompt tranh vẽ tay: `hand-drawn watercolor & storybook illustration 16:9, vibrant warm colors, ... , clean frame, no text, no watermark`.
  - Prompt ảnh điện ảnh & video Google Flow luôn kết thúc bằng: `, 35mm cinema film look, clean footage, no logo, no watermark, no text, no subtitles, no channel branding, pristine cinematic frame, 8k`.
- Chống trùng/lấy nhầm thẻ Flow: cuộn lưới lên đầu trước khi chụp `before_bases`, dừng leo DOM ở `imgsN >= 2`, lọc `!oldSet.has(s)` / `[role="dialog"] video`, kiểm chứng MD5 độc lập, `ffprobe`, và dựng lưới khung hình 4×6 kiểm duyệt trực quan trước khi đóng gói.

---

## 5. Cổng Kiểm Chứng, Chạy Tĩnh GitHub & Kỷ Luật Phát Hành

1. Kiểm định đủ 100% số trang HTML 4D, 100% file âm thanh (`edge-tts` `timeout >= 65s`, `Semaphore(4)`, `gTTS fallback = 0`), 100% tranh vẽ, 100% ảnh điện ảnh, 100% video Google Flow và 100% link YouTube trên cổng local (`7892`–`7896`).
2. Tách `IS_LOCAL_API` khỏi `IS_HTTP` cho mọi endpoint `/api/*` để chạy tĩnh trên GitHub Pages đạt `0` lỗi 404.
3. **Bàn giao 1-click & Luôn để sẵn đường dẫn nơi chứa file bài giảng trên máy tính của Tuấn Tử Tế:** Luôn đặt ngay đầu báo cáo cả **link mở trực tiếp trên trình duyệt** (`http://127.0.0.1:7892/...` — không bọc backtick, đã kiểm `/api/health` `200 OK`) LẪN **đường dẫn 1-click tới thư mục dự án, thư mục `01_Bai_Giang_HTML_4D`, tệp HTML chính, file `.bat` và thư mục video ổ `D:\`** (`file:///...` kèm đường dẫn Windows gốc).
4. **Tuyệt đối KHÔNG `git push` / deploy lên GitHub** khi chưa báo cáo và chưa được **Tuấn Tử Tế** yêu cầu hoặc xác nhận đồng ý. Khi được lệnh đẩy lên `tuantute.life`, phải loại trừ tệp `> 100 MB` (như PDF nặng) và áp dụng đầy đủ quy trình trong skill `ktcs-4d-flow-va-xuat-ban-web`.

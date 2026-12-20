# BẢN ĐỒ NHỚ DỰ ÁN & QUY TẮC VẬN HÀNH GOOGLE ANTIGRAVITY (KTCS xAI)

- **Chủ sở hữu:** Ông chủ Tuấn Tử Tế — Sứ mệnh **Kiến Tạo Cuộc Sống xAI (KTCS xAI)** (Học viên 39–58 tuổi, Thân – Tâm – Trí + AI).
- **Cập nhật lần cuối:** `2026-11-23`
- **Nguyên tắc vàng hiệu năng:**
  - **Làm việc, viết code, quản trị Website & đẩy GitHub ngay trên ổ `C:\`** tại **`C:\Users\PC\Downloads\00_ANTIGRAVITY\`** để tốc độ xử lý của Google Antigravity nhanh và thuận tiện nhất.
  - **Không giữ video nặng hay phiên bản cũ/trùng lặp trên ổ `C:\`**: toàn bộ video sản xuất ra phải đưa sang **`D:\Video\KTCS_xAI_Moi_San_Xuat\<YYYYMMDD>\<Ten_Du_An>\`**, toàn bộ bản cũ/trùng lặp cất tại **`D:\_Kho_Du_Lieu_Nang\Phien_Ban_Cu_Va_Trung_Lap\`**.

---

## 1. Kiến trúc trung tâm làm việc & kho lưu trữ chuẩn

| Vai trò | Đường dẫn chuẩn | Ghi chú vận hành |
| :--- | :--- | :--- |
| **Trung tâm làm việc chính (Google Antigravity)** | `C:\Users\PC\Downloads\00_ANTIGRAVITY\` | Đầu mối làm việc hằng ngày trên ổ `C:\` |
| **Quản trị Website & đẩy GitHub** | `C:\Users\PC\Downloads\00_ANTIGRAVITY\WEBSITE\` | Repo chính (`dienmaytuthuy.shop`) + 11 sub-repos, kèm `server_7890.py` |
| **Xưởng Phim Studio** | `C:\Users\PC\Downloads\00_ANTIGRAVITY\PHIM STUDIO\` | Chỉ giữ bản mới nhất `KTCS_AI_Film_Studio_V700` |
| **Đào tạo Train The Trainers** | `C:\Users\PC\Downloads\00_ANTIGRAVITY\TRAIN THE TRAINERS\` | Bản mới nhất `1123 - Hop Co Truong...` + `server_7891.py` |
| **Xưởng Video Reels CMH** | `C:\Users\PC\Downloads\00_ANTIGRAVITY\VIDEO REELS CMH\` | Chỉ giữ công cụ mới nhất V23 + `auto_drive_deepseek.py` + token/sổ cái |
| **Điều khiển Chrome & MCP** | `C:\Users\PC\Downloads\00_ANTIGRAVITY\REMOTE CHROME\` | Directory Junction liên kết trực tiếp tới `C:\Users\PC\Downloads\REMOTE CHROME` |
| **Quy tắc lọc index** | `C:\Users\PC\Downloads\00_ANTIGRAVITY\.antigravityignore` | Loại trừ `.mp4`, `.zip`, `.pdf`, `Chrome_Muse_Profiles`, `node_modules`, `.git/objects/` |
| **Quy tắc & Bản đồ dự án** | `C:\Users\PC\Downloads\00_ANTIGRAVITY\_Hub_Rules\PROJECT_INDEX.json` | Đọc trước khi thao tác hàng loạt (bản đồng bộ tại `D:\Google Antigravity\_Hub_Rules\`) |
| **Kho Video mới sản xuất (theo Ngày + Dự án)** | `D:\Video\KTCS_xAI_Moi_San_Xuat\<YYYYMMDD>\<Ten_Du_An>\` | Chứa `Video_Reels`, `Video_Ngan`, `KTCSxAI` |
| **Kho Bản cũ, Trùng lặp & Dữ liệu nặng** | `D:\_Kho_Du_Lieu_Nang\Phien_Ban_Cu_Va_Trung_Lap\` | Lưu bản V05–V22, V158–V600, ảnh/video nguồn thô (tuyệt đối không xóa vĩnh viễn) |

> **Liên kết tương thích ngược (Directory Junctions — KHÔNG xóa):**
> Các đường dẫn cũ `C:\Users\PC\Downloads\TRAIN THE TRAINERS`, `PHIM STUDIO`, `VIDEO REELS CMH`, `D:\Users\Downloads\WEBSITE`, và `D:\Google Antigravity\WEBSITE` đều là Junction trỏ thẳng về `C:\Users\PC\Downloads\00_ANTIGRAVITY\...` để các tác vụ cũ tìm thấy file ngay lập tức (như `http://localhost:7891/chuong-01.html`). Không tốn dung lượng và không phải thư mục trùng lặp.

---

## 2. Quy tắc chuẩn hóa đặt tên Folder & File Video sang `D:\Video`

### 2.1. Quy tắc đặt tên Folder theo Ngày & Tên Dự án
- Cấu trúc bắt buộc: **`D:\Video\KTCS_xAI_Moi_San_Xuat\<YYYYMMDD>\<Ten_Du_An>\`**
  - `<YYYYMMDD>`: Ngày sản xuất (ví dụ `20261123`).
  - `<Ten_Du_An>`: Phân loại chuẩn theo 3 nhóm dự án lớn để dễ tìm:
    1. `Video_Reels` — Video từ `VIDEO REELS CMH` và các lô Reels đa kênh
    2. `Video_Ngan` — Video ngắn từ `PHIM STUDIO`, `REMOTE CHROME` (Muse, Xưởng Phim Tự Động)
    3. `KTCSxAI` — Video đào tạo, khóa học, tư liệu từ `TRAIN THE TRAINERS` và dự án KTCS xAI

### 2.2. Quy tắc đặt tên File Video thành phẩm
- Định dạng chuẩn: **`YYYYMMDD_<DuAn>_<ChuDeNganGon>_V<xx>.<ext>`**
  - Không dấu tiếng Việt, không khoảng trắng thừa, nối từ bằng `_`, tự động tăng `_V02`, `_V03` nếu trùng tên (tuyệt đối không ghi đè).

---

## 3. Quy tắc an toàn tuyệt đối & Cơ chế dừng khẩn cấp

1. **Không xóa vĩnh viễn video thành phẩm hay bản dự phòng:** Mọi file từ `C:\` sang `D:\` đều phải kiểm chứng kích thước và **SHA-256** (hoặc `robocopy /MOVE` xác thực) trước khi gỡ bản nguồn; các phiên bản cũ đưa vào `D:\_Kho_Du_Lieu_Nang\Phien_Ban_Cu_Va_Trung_Lap\`.
2. **Phím dừng khẩn cấp:** Hỗ trợ **`Ctrl + Shift + Q`**, **`Ctrl + C`**, và file cờ `C:\Users\PC\Downloads\00_ANTIGRAVITY\_Scripts\STOP_NOW.flag`.
3. **Bảo vệ file đang chạy/render:** Bỏ qua file vừa ghi trong vòng 60 giây gần nhất hoặc đang bị khóa; không động vào `Chrome_Muse_Profiles` khi Chrome đang mở.
4. **Truy vết 100%:** Sổ cái nối tiếp lưu tại `C:\Users\PC\Downloads\00_ANTIGRAVITY\_Logs_Va_Ban_Luu\`.

---

## 4. Lệnh chạy nhanh
- Self-test: `python "C:\Users\PC\Downloads\00_ANTIGRAVITY\_Scripts\20261123_Auto_Sap_Xep_Video_Theo_Ngay_V01.py" --self-test`
- Dry-run: `--dry-run` | Chạy gom video sang `D:\Video\`: bỏ cờ hoặc bấm [CHAY_SAP_XEP_VIDEO_THEO_NGAY.bat](file:///C:/Users/PC/Downloads/00_ANTIGRAVITY/_Scripts/CHAY_SAP_XEP_VIDEO_THEO_NGAY.bat)

## 5. Nguyên tắc tối thượng khi bàn giao cho Ông chủ Tuấn Tử Tế (1-Click, Link Cố Định Vĩnh Viễn & Đường Dẫn Máy Tính)
- **KHÔNG BAO GIỜ bắt người dùng bôi đen, copy hay dán link; cấm bọc URL web vào dấu backtick.**
- **Máy Chủ Hub Cổng `7892` (`TRAIN THE TRAINERS\server_hub_7892.py` + `CHAY_KHO_BAI_GIANG_7892.bat`):** Luôn phục vụ song song toàn bộ các bài giảng qua **link cố định vĩnh viễn** `http://127.0.0.1:7892/<Ten_Thu_Muc_Du_An>/01_Bai_Giang_HTML_4D/<Ten_Bai_Giang>.html` (tách riêng API từng bài theo `Referer` và tự động giữ tương thích ngược link ngắn cũ `/01_Bai_Giang_HTML_4D/<file>.html`).
- **LUÔN đặt sẵn ngay đầu báo cáo:** (1) link mở trực tiếp trình duyệt (`http://127.0.0.1:7892/<Ten_Du_An>/01_Bai_Giang_HTML_4D/<Ten_Bai_Giang>.html`, đã kiểm `/api/health` `200 OK`), (2) **đường dẫn 1-click mở thẳng thư mục dự án, thư mục `01_Bai_Giang_HTML_4D`, tệp HTML chính, file `.bat` và thư mục video ổ `D:\` trên máy tính của Tuấn Tử Tế** (`file:///...` kèm đường dẫn Windows gốc).

## 6. Mô-đun Zalo OA (+8493333369 • 0935836868) & CPU-Only (2026-11-25)
- `REMOTE CHROME\1125_Zalo_OA_Kich_Ban_V01.py` (SQLite `.db`, cổng `7893`, `1125_CHAY_ZALO_OA_KICH_BAN_V01.bat`, kỹ năng `.agents\skills\zalo-oa-ktcs-xai\SKILL.md`).
- Ollama CPU-only (`OLLAMA_LLM_LIBRARY=cpu`, `OLLAMA_VULKAN=false`, `CUDA_VISIBLE_DEVICES=-1`, `qwen2.5:1.5b`); cấm `>`, `->`, khóa từ mồ côi `\u00a0`.

## 7. Quy tắc Shortcut Folder theo ngày cho Video Dài (2026-11-25)
- Áp dụng cho `THUYET MINH PHIM`, `PHIM STUDIO`, `KTCS_AI_Film_Studio_V700`, `TRAIN THE TRAINERS`, `REMOTE CHROME\xuong_phim_tu_dong` (không áp dụng `VIDEO REELS CMH`).
- Sau khi xuất video sang `D:\Video\` / `D:\_Kho_Du_Lieu_Nang\`, bắt buộc giữ `<project_dir>\Video_Da_Xuat_O_D\<YYYYMMDD>[_<Nhan>]\` (Junction + `.lnk`) và nhật ký `_NHAT_KY_VIDEO_DA_CHUYEN_O_D.md/.json`; đồng bộ bằng `20261125_Dong_Bo_Shortcut_Video_Dai_V01.py --sync-all`.

## 8. Soạn Bài Giảng Phổ Thông & Dựng Phim Trung Niên CPU-Only (2026-11-25)
- **Giáo án phổ thông (`REMOTE CHROME`, cổng `7895`):** `1125_Giao_An_Pho_Thong_V01.py` / `1125_Khoi_Dong_Soan_Bai_Giang_1_Cham.bat` (HTML offline 1 file, `Be Vietnam Pro`, `Ctrl + Shift + Q`).
- **Phim Trung Niên & Lòng Biết Ơn:** `1125_Phim_Trung_Nien_V01.py` (`REMOTE CHROME`) & `1125_Phim_Long_Biet_On_V01.py` (`PHIM STUDIO\DuAn_Phim_Long_Biet_On`), FFmpeg `libx264` CPU-only, phụ đề 200% `#FFF3D6` + `\u00a0`.

## 9. Dây Chuyền Video Chuyển Động Google Flow CDP 9230+ (2026-11-26)
- `REMOTE CHROME\1126_Phim_Flow_Tuan_Tu_Te_V01.py` (CDP `9226, 9230, 9235, 9236`, tải MP4 bằng cookie).
- **Quy tắc bất biến:** (1) `KTCSxAI` đọc liền mạch `Kiến Tạo Cuộc Sống ích ây ai`; (2) Cảnh có Tuấn Tử Tế bắt buộc dùng video chuyển động thật; (3) `edge-tts` truyền `rate="+0%"` (chỉnh tốc độ bằng FFmpeg `atempo`); (4) Cấm xưng "Thầy" — chỉ dùng **Tuấn Tử Tế**.

## 10. Google Workspace MCP & Hệ Sinh Thái Tự Hành 7897 (2026-11-29..30)
- **Workspace MCP (`REMOTE CHROME`, cổng `8765`):** `1129_Workspace_MCP_Ca_Nhan_V01.py` (7 dịch vụ `drive`/`gmail`/`docs`/`sheets`/`slides`/`calendar`/`tasks`, tách bạch luồng cá nhân hóa vs. riêng tư).
- **Hệ sinh thái CPU-only (`REMOTE CHROME`, cổng `7897`):** `1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01.py`, `1130_Xuong_Phim_Tu_Hoc_CPU_V01.py` (`H.264 High@L4.1`, `AAC 48kHz Stereo`, MD5 độc lập), `1130_Ket_Noi_Da_Kenh_KTCS_V01.py`, `1130_Trung_Tam_Dieu_Phoi_Web_V01.py`.

---

## 12. Bộ Quy Tắc Chuẩn Mực Bài Giảng HTML 4D KTCSxAI (Cập Nhật 2026-12-07 — Chuẩn V21.3)
- **Kỹ năng khóa chuẩn:** `.agents\skills\ktcs-master-rules\SKILL.md` (đồng bộ tại `00_ANTIGRAVITY\.agents\skills\ktcs-master-rules\SKILL.md` và `TRAIN THE TRAINERS\.agents\skills\ktcs-master-rules\SKILL.md`).
- **Các dự án chuẩn V21.3 mới nhất:**
  - `C:\Users\PC\Downloads\00_ANTIGRAVITY\TRAIN THE TRAINERS\KTCS_Hop_Co_Truong_Co_Pho_Diamond_xAI_6Trang_4D\` *(Junction tương thích: `D:\Google Antigravity\KTCS_Hop_Co_Truong_Co_Pho_Diamond_xAI_6Trang_4D`)* — **6 Trang Lộc Họp Cơ Trưởng, Cơ Phó Diamond xAI (19:30–20:00)**, `01_Bai_Giang_HTML_4D\index.html`, cổng `7892` (đủ 18 media 16:9 Google Flow độc lập MD5, 12 MP3 Edge-TTS `gTTS=0`, Phao Giảng Viên phím `P`, đồng hồ 30p, Hide Slide, `ytStart`/`ytEnd`, 4 nhạc nền, 3 ô Cam Kết 72h ở Trang 06).
  - `C:\Users\PC\Downloads\00_ANTIGRAVITY\TRAIN THE TRAINERS\KTCSxAI_Hop_Co_Truong_Co_Pho_6_Trang_Loc\` — **6 Trang Lộc 9 Chuyên Cơ**.
  - `C:\Users\PC\Downloads\00_ANTIGRAVITY\TRAIN THE TRAINERS\KTCSxAI_Hooponopono_Tu_Te_Va_xAI_22_Trang\` — **22 Trang Ho'oponopono & Sự Tử Tế**.
- **Cấu trúc thư mục bắt buộc cho mọi bài giảng mới:**
  - `01_Bai_Giang_HTML_4D/` (HTML 4D nâng cấp + `server_7892.py` + `yt-bridge.html` + `CHAY_BAI_GIANG_LOCAL.bat`)
  - `02_Anh_Ve_Tay_16_9/` (`slide_01.png`..`slide_22.png` + `.webp` — 22 tranh vẽ tay tươi đẹp 16:9)
  - `03_Anh_AI_Dien_Anh_16_9/` (`slide_01.png`..`slide_22.png` + `.webp` — 22 ảnh điện ảnh chân thực 16:9)
  - `04_Video_Flow_16_9/` (Junction tới `D:\Video\KTCS_xAI_Moi_San_Xuat\<YYYYMMDD>\KTCSxAI\<Ten_Du_An>\` — 22 video `[Cảnh XX - Tiêu đề VN] English Keyframe.mp4`)
  - `05_Thuyet_Minh_Audio/` (`slide_01.mp3`..`slide_22.mp3` + `_female.mp3` — tự động ưu tiên phát bản ghi âm giọng thật của Tuấn Tử Tế nếu đặt `slide_XX_tuan.mp3` hoặc ghi đè `slide_XX.mp3`)
  - `06_Bao_Cao_Kiem_Dinh/`
- **Quy tắc bất biến cho bài giảng HTML 4D (Khóa từ 2026-12-05, nâng cấp 2026-12-07):**
  1. **Xưng hô & Ngôn từ:** Luôn xưng **Tuấn Tử Tế** (cấm tuyệt đối xưng "Thầy"), giữ chuẩn `KTCSxAI` & `xAI` (cấm `KXDMxAI`, cấm mũi tên đôi `==>` — thay bằng `trở thành`, `tạo nên`, `trở nên`, `tạo ra`).
  2. **Phát âm TTS 1 lần duy nhất:** `KTCSxAI` → `"Kiến Tạo Cuộc Sống ích Ây ai"`, `xAI` → `"ích ây ai"` đúng 1 lần, không lặp lần hai, ngắt câu tự nhiên không tạo âm `"ờ"`.
  3. **Hệ Thống Hiệu Ứng Thẻ Mặc Định `🎲 Ngẫu Nhiên (Random)` + Khóa Thủ Công (`localStorage`):** Mở bài giảng mặc định khóa `cardTransitionMode = 'random'`; mỗi lần lật thẻ hoặc chuyển trang chọn ngẫu nhiên **không lặp 2 lần liên tiếp** từ kho **7 hiệu ứng cao cấp**: (1) `Lật 3D Không Gian` kèm hạt sáng vàng, (2) `Trượt Ngang Điện Ảnh`, (3) `Trượt Dọc Cuộn Trang`, (4) `Thu Phóng Sâu`, (5) `Xoay Mở Rèm Ánh Sáng`, (6) `Nở Cánh Sen Mềm Mại (Lotus Bloom)`, (7) `Lật Trang Sách Cổ Điển (Book Page Turn)`; cho phép khóa thủ công vào bất kỳ hiệu ứng nào.
  4. **Sân Khấu Tối Giản Không Khoảng Trống Thừa, Thẻ Auto-Fit, Bộ 3 Vị Trí (`⬅️ Trái` – `➡️ Phải` – `⬇️ Dưới`), Chuyển Độc Lập Dưới Media (`U`) & Đảo Toàn Bộ 3 Khối Thẻ Trên/Dưới (`⇅ Đổi Vị Trí Thẻ`):**
     - **Tiêu đề sạch 100% trải đều trái–phải:** Bỏ dòng `.slide-tag` và `.slide-era-pill` thừa phía trên bên trái; gom toàn bộ `📋 Copy Trang`, `✏️ Sửa Chữ`, `🔒 KTCSAudioLock` vào hẳn thanh Menu ẩn `#hudTopbar` để `.slide-header` chỉ hiển thị duy nhất tiêu đề chính dàn trải toàn chiều ngang.
     - **Chữ trong 3 Thẻ 4D luôn Auto-Fit không bao giờ cắt chữ:** Dùng `grid-template-columns: minmax(0, 1fr)`, `container-type: inline-size`, cỡ chữ linh hoạt `clamp(...cqi...)` và khóa từ mồ côi gọn 2 từ cuối (`lockCardOrphanWords`) để chữ luôn vừa khít ở mọi kích thước màn hình và mọi mức zoom.
     - **Mặc định Zero-Waste (`underMediaMode = 'cards'`, tỷ lệ `48%/52%`):** Khối 3 Thẻ 4D nằm gọn ngay dưới Media 16:9, Khối Chữ Text hiển thị đầy đủ ở cột bên, triệt tiêu hoàn toàn khoảng trống thừa.
     - **Nút `⇅ Đổi Vị Trí Thẻ`:** Đổi vị trí **toàn bộ 3 khối thẻ lên PHÍA TRÊN ↔ xuống PHÍA DƯỚI** so với khối nội dung Text (`ktcs_cards_above_text`), song hành cùng **`🃏 Thẻ Dưới Media`**, **`📝 Chữ Dưới Media`**, **`◫ Gộp Cột Bên`** (phím `U`), bộ 3 vị trí (`⬅️ Trái` – `➡️ Phải` – `⬇️ Dưới`, phím `S`), 4 chế độ bố cục (`1/2/3/4/L`) và 4 phong cách thị giác.
  5. **Tự Động Ẩn Khối Menu & Công Cụ Phía Trên Khi Toàn Màn Hình (`F11` Auto-Hide Top Menu — Hover + Toggle Button + Phím `M`):**
     - Hàm `syncFullscreenState()` kiểm tra đồng thời **3 điều kiện kép**: (1) `!!document.fullscreenElement`, (2) `window.matchMedia('(display-mode: fullscreen)').matches`, (3) `(window.innerHeight >= screen.height - 6 && window.innerWidth >= screen.width - 6)`; lắng nghe liên tục `fullscreenchange`, `resize`, `DOMContentLoaded` và `keydown` (`F11` kiểm tra lại sau `150ms`) để gắn class `is-fullscreen-mode` vào `<body>` (khi đổi phong cách màu tuyệt đối không ghi đè mất các class trạng thái trên `<body>`).
     - Khi `body.is-fullscreen-mode` (hoặc `body.menu-manual-collapsed`) kích hoạt: `.hud-topbar` chuyển sang `position: fixed; top: 0; left: 0; right: 0; z-index: 9999; transform: translateY(-105%); transition: transform 0.32s cubic-bezier(0.22, 1, 0.36, 1), opacity 0.25s ease;`, còn `.deck-viewport` mở rộng trọn **`100dvh`** (`margin-top: 0`, triệt tiêu 100% khoảng trống phía trên ở cả 3 vị trí thẻ `⬅️ Trái` – `➡️ Phải` – `⬇️ Dưới`).
     - **2 cách gọi Menu tức thì + Phím tắt `M`:** (a) Dải cảm biến tàng hình `#fsTopHoverSensor` sát cạnh trên (`height: 16px; position: fixed; top: 0; left: 0; right: 0; z-index: 9998`) trượt menu xuống (`menu-hover-open`) và tự thu sau `350ms` chống rung khi rời chuột; (b) Nút kính mờ nổi `#fsMenuToggleBtn` (`☰ Menu`, `z-index: 10000; opacity: 0.42`, sáng `1` khi hover) bấm lần 1 bật `menu-pinned-open` (đổi nhãn `▲ Thu gọn`, hạ gọn dưới mép topbar không che nút), bấm lần 2 thu gọn ngay lập tức; hỗ trợ phím tắt **`M`** (khi không gõ trong ô nhập liệu) để bật/tắt nhanh lúc giảng Zoom.
  6. **Giao diện 200%, 3 Thẻ Thực Hành AI Copy 1-Click & Canvas 4 Cột:** Font `Be Vietnam Pro`, cỡ chữ mặc định `200%` (`--font-scale: 2`), khóa từ mồ côi `&nbsp;`, `<script id="bot-data-v17">`, nút `📋 Sao Chép 1-Click` cho thẻ câu lệnh thực hành AI, và Bàn cờ Canvas 4 cột kéo thả luôn neo ở trang cuối.
  7. **Âm thanh `KTCSAudioLock`:** Click vùng trống không dừng đọc; chuyển trang ngắt giọng cũ & cập nhật phụ đề ngay; có công tắc "Tự Đọc Trang Mới Khi Chuyển Trang"; nút Play đọc tiếp ngay lập tức; ưu tiên giọng thật `slide_XX_tuan.mp3`.
  8. **Prompt Media ẩn danh 100% & Tối ưu Veo 3.1 - Lite:** Cấm tên người nổi tiếng/nhân vật lịch sử/thương hiệu/từ nhạy cảm/`television`/`broadcast`/`documentary`; luôn kết thúc video bằng `, 35mm cinema film look, clean footage, no logo, no watermark, no text, no subtitles, no channel branding, pristine cinematic frame, 8k`; khi render video Google Flow ưu tiên chọn mô hình `Veo 3.1 - Lite` (10 tín dụng/video 720p HD) kết hợp quét đủ cả hai kho profile `REMOTE CHROME\Chrome_Muse_Profiles` và `Muse.Ai\Chrome_Muse_Profiles`.
  9. **Môi trường Python & GitHub:** Luôn cài gói bằng `python -m pip` / `.venv` (cấm gọi trực tiếp `pip.exe`); **tuyệt đối KHÔNG `git push` / deploy GitHub** khi chưa báo cáo kèm ảnh chụp kiểm chứng và chưa được Tuấn Tử Tế duyệt.


## Nguyên Tắc Tối Thượng Kế Thừa Phiên Bản Cuối Cùng & Sân Khấu Sạch (Cập nhật 2026-12-09)
- **Luôn kế thừa từ phiên bản cuối cùng mới nhất** (chuẩn V21.3 ngày 07/12/2026 trở đi, tuyệt đối không lấy bản cũ).
- **Sân khấu giảng dạy sạch 100%**: Tiêu đề chính dàn trải đều 100% từ trái qua phải; ẩn toàn bộ cụm nút `Copy Trang`, `Sửa Chữ`, `KTCSAudioLock` và các giải thích thừa vào Menu ẩn (`#hudTopbar`), chỉ thả xuống khi cần (`Hover 16px` mép trên, nút `☰ Menu`, hoặc phím `M`).
- **Luôn để sẵn link mở trực tiếp 1-click** từng bài giảng `.html` và thư mục dự án ngay trong câu trả lời.


## Quy Chuẩn Auto-Cycle Loop 4 Lớp Media Khép Kín & Ẩn Menu Bền Vững (Cập nhật 2026-12-09)
- **Thứ tự vòng lặp vô tận ngay khi mở trang / sang trang (`goToSlide`):** Hủy sạch timer & `AbortController` cũ, tự động chạy ngay từ Lớp 1:
  1. **`1. 🎬 Video` (`video`):** Thẻ `<video controls playsinline muted preload="auto">` (KHÔNG gắn `loop`), ép `muted = true; currentTime = 0; defaultPlaybackRate = 0.25; playbackRate = 0.25;` trước `video.play()`. Chờ `ended` (`{ once: true, signal }`) + mốc dự phòng `65s` (lỗi/thiếu file bỏ qua sau `300ms`) → chuyển Lớp 2.
  2. **`2. 📸 Điện ảnh` (`flow_image`):** Hiển thị `5.5 giây` → chuyển Lớp 3.
  3. **`3. 🎨 Vẽ tay` (`image`):** Hiển thị `5.5 giây` → chuyển Lớp 4.
  4. **`4. ▶️ YouTube` (`youtube`):** Hiển thị khung **Preview tĩnh** (`autoplay=0`, không tự phát tiếng) trong `5.5 giây` → nếu không bấm Play thì **tự động loop quay lại Lớp 1 (`video`)**; nếu bấm `▶ Play` thì lập tức dừng hẳn vòng lặp (`ktcsStopMediaCycle('youtube-play')`) để phát trọn video YouTube ở tốc độ mặc định `0.25x` (`ytStart`/`ytEnd`).
- **Đồng bộ nút điều khiển:** Có đủ `▶ Play Luân Phiên`, `⏹ Stop Dừng` và 4 nút chỉ báo `1. 🎬 Video` · `2. 📸 Điện ảnh` · `3. 🎨 Vẽ tay` · `4. ▶️ YouTube`. Bấm tay chọn bất kỳ lớp nào lập tức dừng bộ đếm tự động.
- **Ẩn Menu mặc định bền vững:** Dùng attribute `html[data-menu-hidden="1"]` (trên thẻ `<html>`, không bao giờ bị `changeStyle()` ghi đè `body.className`), kết hợp nút `☰ Menu` góc phải, cảm biến mép trên `16px` và phím `M`.


## Quy Tắc Khóa Ánh Xạ Media 1-1, Audio 44 File Nam/Nữ & Sân Khấu Full-Width 1 Thanh Video (Cập nhật 2026-12-09)
- **Cấm gán Media theo thứ tự duyệt thư mục (`files[index]`):** Bắt buộc ánh xạ đích danh theo mã số trang `01`..`22` (`slide_XX.png/.webp`, `[Cảnh XX - ...].mp4`), chạy `audit_media_mapping.py` + kiểm tra lưới ảnh trực quan (`grid_art_22.jpg`, `grid_cinema_22.jpg`, `grid_video_22.jpg`) xác nhận 22/22 khớp 100% và MD5 độc lập.
- **Audio 44 File Riêng Biệt (22 Nam + 22 Nữ):** Bắt buộc có đủ `slide_XX_nam.mp3` (`vi-VN-NamMinhNeural`) và `slide_XX_nu.mp3` (`vi-VN-HoaiMyNeural`) khác nhau về MD5/dung lượng; đồng bộ 1 nguồn trạng thái duy nhất `window.ktcsVoiceGender = 'nam' | 'nu'`, khi chuyển giọng lập tức `pause() + speechSynthesis.cancel()`, gán thẳng `?v=Date.now()` + `audio.load()`, hiển thị rõ nhãn `👨 Giọng Nam` / `👩 Giọng Nữ` ngay cạnh nút `▶ Nghe Thuyết Minh`.
- **Full-Width Sát 2 Mép & Tận Dụng Tối Đa Vùng Dưới Video:**
  - `.deck-viewport, #slideContainer, .slide-card-full`: `width: 100vw; max-width: 100% !important; margin: 0; padding: 4px 10px;` — xóa sạch 2 khoảng đen thừa trái/phải.
  - Dưới video gom thành **DUY NHẤT 1 thanh công cụ mảnh (`height: 36px`)**, bỏ khung tóm tắt trùng lặp `.visual-caption-bar`, tận dụng vùng dưới video làm vị trí mặc định cho **3 Thẻ Chuyển Hóa** (Auto-Fit `clamp(13.5px, 6.4cqi, 16px)` trên `.flip-card-text`, ẩn `.flip-card-hint`).
  - Xóa nút thừa `"Chuyển Tất Cả Thẻ"` và chú thích thừa `"(CHẠM LẬT • KÉO...)"`, chỉ giữ đúng 1 nút gọn `⇄ Đổi Vị Trí Thẻ` (`Dưới Video -> Phải -> Trái`).


## Quy Tắc Tối Thượng Tách Rời 2 Đường Ray `renderMediaLayerOnly()` vs `renderSlide()` & Chặn Tự Nói (Cập nhật 2026-12-09)
- **Cấm tuyệt đối** vòng lặp 4 lớp Media (hay thao tác bấm chọn 1 trong 4 lớp Media) gọi lại `renderSlide()`, `renderContent()` hoặc ghi đè `innerHTML` của khu vực chữ và 3 Thẻ Chuyển Hóa.
- **Đường ray độc lập `renderMediaLayerOnly(layerOrMode)`:** Chỉ cập nhật duy nhất 2 vùng DOM: (1) `#leftVisualBox` (khung media) và (2) trạng thái sáng/tối của 4 nút chỉ báo lớp (`1. 🎬 Video · 2. 📸 Điện ảnh · 3. 🎨 Vẽ tay · 4. ▶️ YouTube`). Bảo toàn 100% vị trí cuộn chữ (`scrollTop`), các dòng đã đánh dấu xong (`.line-completed`), trạng thái lật/thứ tự của cả 3 Thẻ 4D, tiến độ giọng thuyết minh (`KTCSAudioLock`), nét vẽ Whiteboard và Hội Đồng Trí Tuệ AI PiP.
- Chỉ gọi `renderSlide()` khi người dùng **thực sự chuyển sang trang slide khác** (`targetIdx !== cur`).
- **Chặn tuyệt đối giọng thuyết minh tự nói ngoài ý muốn:** `autoReadOnSlideChange` mặc định luôn là `false` khi mở trang; `setVoiceGender()` và `seekNarrationTrack()` tuyệt đối không tự gọi `startNarration()` khi `KTCSAudioLock.speaking === false`; khi bấm `▶ Nghe Thuyết Minh`, giữ `muteAndPauseAllVideos(null, true)` để video nền tắt tiếng vẫn chạy mượt song song giọng đọc.


## Quy Tắc Tinh Gọn Khung Media Sạch 100% & Thanh Đơn 36px Có Thanh Kéo Tốc Độ (Cập nhật 2026-12-09)
- **Khung Media 16:9 sạch 100%:** Xóa hoàn toàn thanh nổi `.media-mode-switch` và cụm chuyển trang nổi bên trong đỉnh khung hình; chỉ giữ 2 mũi tên `<` `>` siêu mờ hiện nhẹ khi hover.
- **Duy nhất 1 thanh mảnh bên dưới khung Media (`height: 36px`, 1 hàng không tràn ngang):**
  1. **Cụm Trái:** Thanh kéo tốc độ mảnh (`<input type="range" min="0.25" max="1.5" step="0.05" value="0.25">`, rộng `78px`, lưu `localStorage`, mặc định `0.25x`) + nhãn số `0.25x` đồng bộ Video & YouTube + 1 nút toggle `▶/⏹` luân phiên.
  2. **Cụm Giữa:** Đúng 4 nút ngắn gọn `🎬 Video · 🖼️ Điện ảnh · 🎨 Vẽ tay · ▶️ YouTube` (không đánh số thừa `1. 2. 3. 4.`) + 2 icon nhỏ `🔗` (Link ngoài) và `🔄` (Đổi Media).
  3. **Cụm Phải:** Cụm chuyển trang gọn `◀ XX/22 ▶` + nút phóng lớn `⛶`.
- Mọi thao tác kéo tốc độ hoặc đổi lớp Media đi qua đường ray độc lập `renderMediaLayerOnly()`, tuyệt đối không gọi `renderSlide()`.


# LUẬT THÉP BẤT BIẾN — KHUÔN CHUẨN `KTCS_ENGINE_V10_LOCKED` & VIDEO CHUYỂN ĐỘNG THẬT (Cập nhật 2026-12-09)

1. **Kế thừa khuôn chuẩn bất biến (`D:\Google Antigravity\KTCS_ENGINE_V10_LOCKED\`):**
   - Từ nay khi tạo bài giảng mới cho **Tuấn Tử Tế**, **CHỈ nhân bản từ `D:\Google Antigravity\KTCS_ENGINE_V10_LOCKED\`** (`template_index.html`, `ktcs_engine.css`, `ktcs_engine.js`, `server_7892.py`), **CHỈ tạo mới `slides_data.json` + media + audio**.
   - **TUYỆT ĐỐI KHÔNG** viết lại CSS/JS lõi trừ khi được Ông chủ Tuấn Tử Tế yêu cầu nâng cấp Engine.
2. **Cấm tuyệt đối Video Ảnh Tĩnh Giả Mạo:**
   - **Cấm tuyệt đối** mọi đoạn code FFmpeg/Python biến ảnh tĩnh (`.png`/`.jpg`) thành `.mp4` (kể cả Ken Burns / zoompan).
   - 100% file trong `04_Video_Flow_16_9/` phải là **video AI chuyển động thật** sinh từ Google Flow (chế độ Video, `360p`, tối đa `15s`), Gemini Chat (Veo) hoặc Google Vids.
3. **Cổng Kiểm Định Thép Bắt Buộc 5/5 (`audit_lecture.py`):**
   - Trước khi báo cáo hoàn thành bất kỳ bài giảng nào, **BẮT BUỘC chạy**:
     `python "D:\Google Antigravity\KTCS_ENGINE_V10_LOCKED\audit_lecture.py" "<thu_muc_bai_giang>"`
   - Chỉ được báo cáo hoàn thành khi đạt đủ **5/5 PASS**: `1. REAL_MOTION`, `2. MAP_1_TO_1`, `3. DUAL_VOICE`, `4. ENGINE_LOCKED`, `5. ZERO_CONSOLE_ERR`.
4. **Khóa duyệt GitHub:** Tuyệt đối không `git push` khi chưa được Ông chủ Tuấn Tử Tế duyệt.

## 10. Quản Trị Tên Miền & Xuất Bản GitHub Pages (`kc2027.life` — Cập nhật 2026-12-18)
- **Kho Public chuẩn:** `tuangemini/kc2027.life` tại `C:\Users\PC\Downloads\00_ANTIGRAVITY\WEBSITE\kc2027.life\`, tệp `CNAME` duy nhất 1 dòng `kc2027.life` (UTF-8 không BOM, không `https://`), kèm `.nojekyll`, `index.html`, `cam-nang-bat-dau-tu-so-0.html`, `404.html`.
- **Bộ công cụ tự động (`C:\Users\PC\Downloads\REMOTE CHROME\`):** `1218_Ket_Noi_GitHub_kc2027_V01.py` (tích hợp dừng khẩn cấp `Ctrl + Shift + Q`, quét bảo mật `0` rò rỉ khóa/mật khẩu, gọi GitHub REST API bật Pages + Custom Domain + `Enforce HTTPS`), `DNS_kc2027_life.txt`, và `Kiem_Tra_Ket_Noi_kc2027.bat` (1 chạm).
- **Bài học thực tế DNS & SSL:** (1) Khi không có `gh.exe` trong PATH, dùng trực tiếp GitHub REST API qua Python `urllib` (truyền token qua header trong RAM, giữ `.git/config` sạch không lưu token); (2) Khi DNS đã trỏ đủ 4 bản ghi `A` (`185.199.108-111.153`) và `CNAME www -> tuangemini.github.io`, chờ ~20 giây để `https_certificate.state` chuyển từ `authorization_created` → `authorized` → `approved` rồi gọi `PUT /pages` bật `https_enforced: true`; (3) Luôn kiểm tra cả `1.1.1.1`, `8.8.8.8` và các nameserver gốc (`ns-a1..a3.tenten.vn`) khi DNS đang đồng bộ giữa các máy chủ.

## 11. Kiến Trúc GitHub 2 Tầng, 3 Ngăn Lego & Siêu Thị Ứng Dụng `kc2027.life` (Cập nhật 2026-12-18)
- **Kho 2 tầng tại `C:\Users\PC\Downloads\00_ANTIGRAVITY\GitHub\`:**
  - **Tầng 1 Public (`tuangemini/kc2027.life`, HTTPS xanh `https://kc2027.life`):** Chứa `index.html` (Siêu Thị Ứng Dụng đọc `catalog.json`), `cam-nang-bat-dau.html` (Cẩm Nang 6 Trang Lộc `1,2,3,5,6,8` không số 4, nút Tải HTML góc trái, giọng đọc `vi-VN`), `01_LOI_CHUAN`, 6 ứng dụng mở + 6 hộp giới thiệu Diamond.
  - **Tầng 2 Private (`tuangemini/diamond-xai-2027-vault`):** Lưu trọn bộ 12 ứng dụng chuyên sâu đã di động hóa CPU-only cho Ông chủ & 68 học viên Diamond xAI 2027.
- **Kiến trúc 3 Ngăn Lego:** `01_LOI_CHUAN` (lõi dùng chung + kỹ năng `dong-gop-cong-dong` + `ktcs_portable_core.py`), `02_KHO_UNG_DUNG` (hộp ứng dụng độc lập kèm `app.json` sinh `catalog.json` qua `1218_Sinh_Catalog_Json_V01.py`), `03_SANG_TAO_CUA_TOI` (bảo toàn vĩnh viễn bởi `.gitignore`).
- **Lá chắn Bảo mật 3 lớp & Video `D:\Video`:**
  - `1218_Soi_Den_Bao_Mat_V01.py` gắn `pre-push` hook: chặn 100% hồ sơ Chrome, `.env`, `.db`, khóa API/token, file `>25MB` & đường dẫn cứng. Bí mật cá nhân cất ngoài Git tại `KTCS_BI_MAT_CA_NHAN\`; học viên dùng `Mo_Chrome_Cong_9230.bat` sạch.
  - Video nặng chuyển về `D:\Video\YYYY-MM-DD\<Ten_Du_An>` + Junction + `media_paths.json` (`1218_Di_Chuyen_Video_Va_Di_Dong_Hoa_V01.py`).
- **Công cụ 1 chạm:** `Day_Len_GitHub_An_Toan.bat`, `Menu_KTCS_1_Cham.bat`, `Cap_Nhat_Moi_Nhat.bat`, `Mo_Chrome_Cong_9230.bat` (mọi script Python tích hợp `Ctrl + Shift + Q`).
- **Quy chuẩn Tọa Độ GPS GitHub 3 Tầng Dự Phòng (`1218_GPS_Github_kc2027_V01.py`):**
  - Mọi `app.json` & `catalog.json` bắt buộc có đủ `repo` (`tuangemini/kc2027.life` Public / `tuangemini/diamond-xai-2027-vault` Private), `branch: "main"`, `folder_path`, `github_tree_url`, `raw_files` (`raw.githubusercontent.com`), `live_url`, `runtime_mode` (`WEB_INSTANT` | `WEB_TO_PC_HYBRID` | `PC_DESKTOP_APP`) và `SETUP_1_CHAM.md`.
  - Mọi thẻ trên `kc2027.life` tách rõ 2 nút Copy: **Bản Web (`antigravity.google.com`)** kẹp sẵn 3 tầng dự phòng (GitHub -> `raw.githubusercontent.com` -> `live_url`, cấm đòi tải `.zip`, cấm sửa ổ đĩa PC trên Cloud, nhắc bấm `+ New Conversation` sau khi nối plugin GitHub) và **Bản PC Windows** (auto clone/pull vào `KTCS_Diamond_2027`, tạo `KTCS_BI_MAT_CA_NHAN` + `D:\Video`, CPU-only, `Ctrl + Shift + Q`).
  - Trước và sau mỗi lần đẩy qua `Day_Len_GitHub_An_Toan.bat`, tự động kiểm tra **100% `HTTP 200`** và xuất báo cáo `sync/GEMINI_SYNC_REPORT.md`.
- **Chuẩn Đóng Gói `core/` + `custom/` & Cổng Nạp Skill 10 Giây (`1218_Tong_Kho_GitHub_kc2027_AllInOne_V01.py`):**
  - Mọi ứng dụng trong `02_KHO_UNG_DUNG/<slug>/` tách lớp `core/` (mã gốc + `requirements.txt` + `ktcs_custom_override.py`) và `custom/` (bảo vệ vĩnh viễn bởi `.gitignore`, ưu tiên đọc trước `core/`), kèm `MANIFEST.json`, `AGENTS.md`, `config.example.json`; gốc kho có `MANIFEST_TONG.json` và kỹ năng `dong-gop-nhanh-rieng-pr`.
  - Học viên nạp Skill 10 giây qua `skill-hoc-vien/SKILL.md`, `skill-hoc-vien/nap-skill-gemini.html` (6 Trang Lộc không số 4) và `downloads/KTCS_Skill_ktcs-antigravity-hoc-vien_kc2027_V02.zip`; cập nhật an toàn không xung đột bằng `Cap_Nhat_Loi_Khong_Xung_Dot.bat`.
- **Hệ Thống Danh Mục 3 Cửa & Cổng Tiếp Nhận Yêu Cầu Mở Telegram (`1218_DanhMuc_3Cua_V01.py` & `1218_HangDoi_YeuCau_AI_V01.py`):**
  - Từ 1 nguồn `app.json` chuẩn hóa (`nhom`, `muc_do`, `tang`, `che_do_chay`, `tu_khoa_tim_kiem` có dấu/không dấu), tự động sinh đồng bộ 4 tệp: `catalog.json` (Web `kc2027.life` + `Tim_Ung_Dung_KTCS.bat`), `CATALOG.md` (+ `README.md`), `CATALOG_AI_INDEX.md` (nạp Gemini Chat) và `MANIFEST_TONG.json` (Antigravity + skill `tim-va-trien-khai-app`).
  - Cổng `yeu-cau.html` & khung hỏi đáp nhanh trên `index.html` chỉ dùng 1 hằng số `KC2027_APPS_SCRIPT_URL` (`GET`, `mode: 'no-cors'`), kết nối **Google Sheets (`Yeu_Cau_kc2027`) + Telegram `@TuanTuTe_AI_bot`** (`Code_AppsScript_kc2027_Telegram.gs`, đọc `TG_TOKEN`, `TG_CHAT_ID`, `GH_PAT` từ `PropertiesService`, tuyệt đối 0 token trong HTML/JS; bản cấu hình cục bộ ngoài Git lưu tại `KTCS_BI_MAT_CA_NHAN\telegram_kc2027_config.json`).
  - PII (họ tên, SĐT, Email) chỉ lưu Sheets/Telegram; GitHub Issue tại `tuangemini/diamond-xai-2027-vault` đã lọc sạch PII. Sau khi Tuấn Tử Tế gắn nhãn `da-duyet-ai`, chạy `Xu_Ly_Yeu_Cau_Hoc_Vien.bat` xuất `hang-doi-ai/YC-XXXX.md` phân luồng `custom/` vs mở Pull Request (cấm push thẳng `main` Public).
  - **Bộ Não Tự Đối Chiếu Kho Chống Trùng Lặp (`1218_Phan_Tich_Va_Dieu_Phoi_YeuCau_V01.py` + Radar thời gian thực trên `yeu-cau.html`):** Mọi yêu cầu mới đều tự quét 100% `catalog.json` trước khi làm: `>=55%` → **`NANG_CAP_APP_CU`** (tối ưu/mở rộng app có sẵn, không tạo trùng), `35–54%` → **`KE_THUA_MO_RONG`**, `<35%` → **`TAO_MOI_HOAN_TOAN`** (tự gợi ý slug kế tiếp `14-...` + khung 3 ngăn Lego).


## 13. Luật Tảng Băng Trôi 5 Chặng Khi Nhập Mã Nguồn Mở GitHub (Cập nhật 2026-12-19)
- **Nguyên tắc cốt lõi:** *"Không lược bỏ tính năng — Chỉ xếp tầng Nhàn Thân / Chuyên Sâu + Nạp sẵn mẫu thực chiến cho học viên 38–58 tuổi."*
- **Kỹ năng khóa chuẩn:** `kc2027.life\01_LOI_CHUAN\.agents\skills\tang-bang-troi-github-ktcs\SKILL.md`
- **5 chặng bắt buộc cho mọi dự án GitHub nhập mới:**
  1. **Đối chiếu 100% (`BAO_CAO_DOI_CHIEU_TINH_NANG.md`):** Quét README/docs gốc trước khi làm; **cấm tuyệt đối cắt bỏ tính năng gốc** để làm giao diện gọn hơn. Thiếu runtime CPU-only (Java/Node/.NET) hoặc bị Windows chặn binary (`WinError 4551`) phải ghi rõ minh bạch và dựng engine cục bộ tương đương đầy đủ.
  2. **Tách 3 Ngăn Lego & Giữ bản cũ:** `01_LOI_CHUAN/core/` (gốc, không sửa đè) – `02_TUY_BIEN_KTCS/custom/` (vỏ Việt hóa & mẫu) – `KTCS_BI_MAT_CA_NHAN/` (ngoài `.gitignore`); luôn sao lưu bản V01/tăng V02–V03.
  3. **Bọc áo 2 Chế Độ (Progressive Disclosure):** `🟢 Nhàn Thân` (mặc định, sáng mắt, `Be Vietnam Pro`, tối thiểu `18px`, không từ mồ côi tiêu đề chính, không dùng số 4 trong cấu trúc trang, 3–5 Preset *Món Ăn Nấu Sẵn* kèm `✨ Chạy Thử Mẫu Ngay`) ↔ `⚙️ Chuyên Sâu` (1 chạm mở 100% tính năng & thông số gốc, Việt hóa kèm tooltip).
  4. **3 Tiện ích đồng bộ & An toàn:** Nút `A- / A+` (`>=18px`), `❓ Hướng Dẫn 60s` (có giọng đọc `vi-VN`), `↩️ Khôi Phục Mặc Định` (bảo toàn DB thật), công tắc Sáng/Tối và phím dừng khẩn cấp `Ctrl + Shift + Q`.
  5. **Cổng kiểm chứng & Báo cáo:** Đối chiếu 100% tính năng, Playwright `0` lỗi Console, UTF-8 sạch, `1218_Soi_Den_Bao_Mat_V01.py` `0` rò rỉ, cập nhật `catalog.json`, `CATALOG_AI_INDEX.md`, `sync/GEMINI_SYNC_REPORT.md` (cấm `git push` khi chưa duyệt).
- **Dự án áp dụng chuẩn V02:** `D:\Google Antigravity\KTCS_6_Tinh_Hoa_Toan_Cau\` — Hub `8100`, Stirling-PDF (`8101`, 36 công cụ + Pipeline), Actual Budget (`8102`, 5 Hũ + đa tài khoản/Split/Reconcile/Schedules/Rules/Reports), Memos (`8103`, Visibility/Comments/Relations/Markdown/REST API), Excalidraw Studio (`8104`, 5 mẫu + Mermaid/Chart/SVG/Minimap/`Ctrl+K`/Laser), LosslessCut (`8105` + Portable v3.70.2 xuất `D:\Video`), OpenHabitTracker (`8106`, Habits+Tasks+Notes, Overdue %, 11 Sort, Trash, JSON/YAML/TSV/MD).

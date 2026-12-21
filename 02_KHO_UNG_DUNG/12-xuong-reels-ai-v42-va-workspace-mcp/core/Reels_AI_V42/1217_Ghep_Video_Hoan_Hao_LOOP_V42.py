"""
06_Ghep_Video_Hoan_Hao  —  PHIÊN BẢN V18  (18 GIÂY + HỘP NHẢY THÔNG MINH)
=====================================================================
MỤC TIÊU V13: LUÔN GHÉP HẾT số ảnh overlay .png. Thiếu video thì tự chọn video phù hợp nhất
với tiêu đề, nội dung và tên kênh — rồi dùng lại có kiểm soát (mỗi lần dùng lại tự đổi biến thể).

THAY ĐỔI V18 (so với V16): THỜI LƯỢNG 18 GIÂY + HIỆU ỨNG HỘP CHỮ NHẬT NHẢY TỪNG DÒNG
 A. THỜI LƯỢNG CHUẨN 18 GIÂY: TARGET_DURATION = 18.0 (seamless loop liền mạch hình + tiếng).
 B. HIỆU ỨNG HỘP NHẢY THÔNG MINH (JUMPING BOX):
    - Hộp bo góc amber gold (viền 2px rgba(245, 185, 25, 0.85), nền ấm trong suốt rgba(245, 180, 20, 0.16)).
    - Cột vạch chỉ báo dọc màu vàng kim (width 8px) bên trái hộp chữ nhật.
    - Làm mờ (dimming) các dòng chữ chưa đọc phía dưới về ~35% độ sáng hòa quyện màu kính,
      bảo toàn độ trong suốt tự nhiên của kính phủ và video bokeh phía sau.
    - Chuyển động nhảy mượt mà (smooth cubic ease-in-out 0.25s) giữa các dòng.
    - Outro: sau khi đọc xong dòng cuối (14.8s), hộp mờ dần và toàn bộ chữ + outro + chữ ký sáng 100% trong ~3.2 giây cuối.
 C. TỰ ĐỘNG PHÁT HIỆN DÒNG CHỮ (AI LINE DETECTION): Bóc tách số dòng (5, 6, 7, 8...) từ JSON hoặc thị giác máy tính với độ chính xác tuyệt đối.

THAY ĐỔI V16 (so với V15): VIDEO THÀNH PHẨM DÀI 16 GIÂY (seamless loop)
 A. TARGET_DURATION 15 -> 16 giây. Toàn bộ logic loop khép kín (đuôi hoà về đầu, hình + tiếng), dò pha bắt đầu,
    kiểm tra sau render, biến thể khi dùng lại video dài... đều tính theo TARGET_DURATION nên tự co giãn theo 16s.
 B. Video gốc cần dài >= 16s + CROSSFADE_SEC (+ 2 khung) mới được "cắt nguyên bản + khép vòng";
    ngắn hơn (vd clip Flow 8s) vẫn được dựng loop nhiều đoạn nối nhau đủ 16s như cũ.
 C. Thời lượng được ghi vào nhãn metadata => video 15s đã xuất bằng V15 sẽ tự được render lại thành 16s
    (không bị "giữ nguyên" nhầm).

THAY ĐỔI V15 (so với V14): VÒNG LẶP KHÉP KÍN (hình + tiếng)
 A. ĐUÔI NỐI LIỀN VỀ ĐẦU: video 15 giây có X giây (CROSSFADE_SEC) hoà từ "đoạn tiếp theo ngay sau điểm cắt"
    vào đầu video => khung cuối nối liền khung đầu khi phát lặp. Tiếng cũng hoà (acrossfade),
    không còn bị dừng đột ngột ở giây thứ 15.
 B. TỰ CHỌN ĐIỂM BẮT ĐẦU (pha) sao cho đoạn đuôi và đoạn đầu GIỐNG nhau nhất => ít thấy mờ bóng.
 C. Video gốc dài 14,95s-16,6s trước đây chỉ bị cắt (không loop) => nay cũng được dựng loop khép kín.
 D. Báo "độ lệch khép vòng" (khung cuối so với khung đầu) trong dòng kết quả.

THAY ĐỔI V14 (so với V13):
 A. Ghép BÌNH THƯỜNG mặc định (OUTPUT_SCALE = 1) -> video luôn ra tối đa 1080x1920 (MAX_OUTPUT).
 B. PNG overlay lớn hơn (vd 2160x3840 xuất từ công cụ HTML) được THU NHỎ về 1080x1920 theo kiểu
    alpha nhân sẵn + lanczos => chữ nét hơn, mịn viền hơn so với PNG render thẳng ở 1080x1920.
 C. Chế độ siêu nét 2x vẫn còn (gõ Y khi được hỏi).

THAY ĐỔI SO VỚI V12:
 1. KHÔNG BỎ SÓT ẢNH: mọi PNG trong thư mục đều được ghép.
      - PNG có trong JSON  -> ghép như cũ.
      - PNG đặt tên lệch nhẹ so với JSON -> tự nối (tên gần giống / cùng số thứ tự).
      - PNG hoàn toàn không có trong JSON -> vẫn ghép, tự đọc chủ đề từ chính tên file ảnh.
 2. THIẾU VIDEO KHÔNG CÒN LÀ "KHÔNG TÌM THẤY": gán tối ưu toàn cục có dùng lại video
    (mỗi video dùng tối đa ceil(số ảnh / số video) lần, phạt nhẹ khi dùng lại để chia đều).
 3. CHẤM ĐIỂM THEO NHIỀU TIÊU CHÍ, không chỉ video_prompt:
      video_prompt (tiếng Anh) + TIÊU ĐỀ + NỘI DUNG (lines/outro/caption/description/chủ đề) + TÊN KÊNH.
    Các trường tiếng Việt được "dịch" sang từ khoá hình ảnh bằng từ điển LEXICON (sửa/bổ sung được).
 4. DÙNG LẠI VIDEO MÀ KHÔNG BỊ TRÙNG HÌNH: lần 2, 3, 4... của cùng 1 video tự đổi BIẾN THỂ
    (lật ngang / phóng to + đổi vùng cắt / đổi đoạn dài TARGET_DURATION nếu video gốc dài).
 5. NHANH HƠN KHI DÙNG LẠI: phân tích điểm nối loop và dựng tiếng chỉ làm 1 lần cho mỗi video.
 6. CHẠY LẠI KHÔNG RENDER LẠI TỪ ĐẦU: video đã xuất đúng cặp (ảnh + video + biến thể + khung) được giữ nguyên.
 7. VIDEO HỎNG KHÔNG LÀM DỪNG: kiểm tra trước, và nếu render lỗi sẽ tự thử video thay thế kế tiếp.
 8. Báo cáo CSV/JSON có thêm: nguồn dữ liệu, lần dùng video, biến thể, từ khoá khớp, điểm từng phần.
 Giữ nguyên toàn bộ phần chất lượng chữ/loop/mã hoá của V12.
=====================================================================
"""
import os
import re
import json
import base64
import traceback
import sys
import subprocess
import shutil
import unicodedata
import random
import html
import math
import csv
import difflib
import hashlib
from collections import Counter
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")


def to_safe_win_path(p):
    """Đảm bảo đường dẫn Windows an toàn tuyệt đối, không bao giờ bị lỗi MAX_PATH (260 ký tự)."""
    if sys.platform != "win32":
        return Path(p)
    s = str(Path(p).resolve())
    if s.startswith("\\\\?\\"):
        return Path(s)
    if s.startswith("\\\\"):
        return Path("\\\\?\\UNC\\" + s[2:])
    return Path("\\\\?\\" + s) if len(s) >= 230 else Path(s)


# ============== CẤU HÌNH ENGINE GHÉP =================
TARGET_DURATION = 18.0       # V18+: thời lượng chuẩn 18 giây (seamless loop + hộp nhảy từng dòng)
ENABLE_JUMPING_BOX = True    # V18+: Bật/tắt hiệu ứng Hộp Chữ Nhật Nhảy Từng Dòng
TARGET_FPS = 0               # 0 = giữ FPS gốc của video | 30 = khóa chuẩn 30fps mượt | 60 = siêu mượt 60fps
VIBRANCE_POLISH = True       # Tăng nhẹ độ tươi & chiều sâu màu nền (saturation=1.05, contrast=1.02) thu hút ánh nhìn
AUTO_CONFIRM = False         # True khi chạy kèm --auto từ giao diện Studio Pro (không dừng hỏi input)
COLLECT_DOWNLOADS = True     # Tự động gom ảnh .png / video Google Flow .mp4 mới tải từ Downloads về thư mục lô
SCALE_ALGORITHM = "bicubic"  # phóng NỀN VIDEO (nền mờ -> bicubic là đủ)
OUTPUT_SUBDIR = "Video_Hoan_Thien"

# --- Chất lượng xuất chuẩn phổ quát (sắc nét 1080x1920, không vượt trần decoder Windows/Zalo/Reels) ---
VIDEO_CRF = 18
VIDEO_PRESET = "veryfast"    # muốn nét tối đa: "slow"
X264_PARAMS = "aq-mode=3"
VIDEO_MAXRATE = "8M"
VIDEO_BUFSIZE = "16M"

# --- Mã hoá bằng card NVIDIA (như V12) ---
ENCODER = "cpu"              # "cpu" | "gpu" | "auto"
GPU_ARGS = ["-c:v", "h264_nvenc", "-preset", "p7", "-tune", "hq", "-rc", "vbr", "-cq", "17", "-b:v", "0", "-profile:v", "high"]

# --- Loop liên tục (như V12) ---
CROSSFADE_SEC = 1.5
START_SEARCH_MAX = 0.30
END_SEARCH_MIN = 0.55
MIN_LOOP_RATIO = 0.40
WRAP_LOOP = True              # V15: khép kín vòng lặp (đuôi 16s nối liền về đầu, cả hình lẫn tiếng)
LENGTH_PENALTY = 4.0
ANALYSIS_SIZE = 24

# --- V13: LUÔN GHÉP HẾT ẢNH ---
MATCH_MODE = "auto"          # "auto" = tự chọn video tốt nhất cho MỌI ảnh, không hỏi | "ask" = hỏi bạn với ảnh chưa chắc chắn
REUSE_PENALTY = 0.12         # điểm trừ cho mỗi lần dùng lại 1 video (lớn = chia đều video hơn; nhỏ = ưu tiên video hợp nhất)
VARIANT_ON_REUSE = True      # dùng lại video thì tự đổi biến thể (lật / phóng / đổi đoạn) để các clip không giống hệt
SKIP_EXISTING = True         # video đã xuất đúng cặp + đúng biến thể + đúng khung thì giữ nguyên, không render lại
RETRY_ALTERNATIVES = 3       # render lỗi với video đã chọn -> tự thử tối đa N video thay thế kế tiếp

# --- Ngưỡng tin cậy (như V10; chỉ để NHÃN độ chắc chắn, V13 vẫn ghép hết) ---
MATCH_MIN_SCORE = 0.50       # >= mức này (và đủ độ chênh) => 🟢 chắc chắn
MATCH_MIN_MARGIN = 0.10
MATCH_FLOOR = 0.20           # dưới mức này => 🟠 tạm dùng (ít liên quan, nên xem lại)
MATCH_MIN_NAME_TOKENS = 2    # tên video cần >= 2 từ khoá mới được gắn nhãn 🟢

# --- V13: TRỌNG SỐ CHẤM ĐIỂM ---
W_TOPIC = 0.35               # phần cộng thêm từ chủ đề (tiêu đề/nội dung/kênh) khi ảnh đã có video_prompt
W_TITLE, W_CONTENT, W_CHANNEL = 0.45, 0.35, 0.20   # tỉ trọng trong phần chủ đề
GENERIC_DF = 0.5            # từ xuất hiện ở > 50% số ảnh (khi >= 6 ảnh) coi là từ đại trà, không dùng để phân biệt chủ đề
TOPIC_GAIN = 1.5             # khuếch đại điểm chủ đề (vì từ khoá suy ra từ tiếng Việt ít hơn prompt tiếng Anh)

# --- Chất lượng chữ (như V12) ---
OUTPUT_SCALE = 1             # 1 = ghép BÌNH THƯỜNG (đúng chuẩn Facebook, nhanh, nhẹ) | 2 = siêu nét (phóng khung 2x -> 2160x3840, file nặng)
# V13.1: TRẦN KÍCH THƯỚC khi ở chế độ bình thường (OUTPUT_SCALE = 1).
# Dù PNG overlay của bạn lớn hơn (vd 2160x3840), video xuất ra vẫn KHÔNG vượt khung này (giữ đúng tỉ lệ).
# Đặt None nếu muốn xuất đúng bằng kích thước PNG.
MAX_OUTPUT = (1080, 1920)
# =====================================================

def clean_vietnamese(text):
    text = text.replace('Đ', 'D').replace('đ', 'd')
    text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
    text = re.sub(r'[^A-Z0-9]', '_', text.upper())
    text = re.sub(r'_+', '_', text).strip('_')
    return text

def simplify_name(text):
    if not text: return ""
    text = text.replace('Đ', 'D').replace('đ', 'd')
    text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
    return re.sub(r'[^a-z0-9]', '', text.lower())

def slugify_name(text):
    text = text.replace('Đ', 'D').replace('đ', 'd')
    text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('utf-8')
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')

def strip_ext(name):
    return re.sub(r'\.(png|mp4|jpg|jpeg)$', '', str(name).strip(), flags=re.IGNORECASE)

def extract_keywords(text):
    if not text: return set()
    text = re.sub(r'\.mp4|\.png', '', text, flags=re.IGNORECASE)
    text = re.sub(r'\d+', ' ', text)
    text = re.sub(r'[^a-zA-Z\s]', ' ', text)
    words = text.lower().split()
    return set([w for w in words if len(w) > 2])

CLI_TARGET_FILE = ""

IGNORED_TOOL_FILE_SUBSTRINGS = (
    "05_cong-cu-chu-man-hinh",
    "cong-cu-chu-man-hinh",
    "cong_cu_chu_man_hinh",
    "ai_nhat_ky_hoc_tap",
    "ai_reels_learning_diary",
    "ai_studio_config",
    "bao_cao_ghep_cap",
    "bang_dang_bai",
    "01_reels_ai_studio_pro",
    "reels_ai_studio_pro",
    "ai_reels_brain",
    "04_auto_video_flow",
    "auto_video_flow",
    "06_ghep_video_hoan_hao",
    "ghep_video_hoan_hao",
    "00_khoi_tao_lo_reels",
    "khoi_tao_lo_reels",
)


def _is_ignored_tool_or_system_file(fname: str) -> bool:
    low = str(fname or "").lower().strip()
    if not low:
        return True
    return any(sub in low for sub in IGNORED_TOOL_FILE_SUBSTRINGS)


def get_files_to_run():
    """Tự động nhận diện file kịch bản JSON/HTML của lô hiện tại (loại bỏ 100% file công cụ/cấu hình, không dừng hỏi input khi chạy tự động)."""
    current_script = os.path.basename(__file__)
    valid_exts = ('.html', '.txt', '.json', '.md')

    explicit_target = (CLI_TARGET_FILE or os.environ.get("REELS_DATA_FILE", "")).strip()
    if explicit_target and os.path.isfile(explicit_target):
        print(f"   ✅ Sử dụng file dữ liệu chỉ định: {explicit_target}", flush=True)
        return [explicit_target]

    raw_files = [
        f for f in os.listdir('.')
        if os.path.isfile(f)
        and f.lower().endswith(valid_exts)
        and f != current_script
        and not _is_ignored_tool_or_system_file(f)
    ]

    existing_pngs = {
        simplify_name(strip_ext(p))
        for p in os.listdir('.')
        if p.lower().endswith('.png')
    }
    cwd_stem_simple = simplify_name(Path('.').resolve().name)

    valid_files_info = []
    for f in raw_files:
        try:
            with open(f, 'r', encoding='utf-8', errors='ignore') as fp:
                recs = load_records(fp.read())
            if recs:
                sig = tuple(
                    (str(r.get('out') or ''), str(r.get('video_prompt') or r.get('prompt') or ''))
                    for r in recs
                )
                png_hits = sum(
                    1 for r in recs
                    if simplify_name(strip_ext(r.get('out') or '')) in existing_pngs
                )
                f_stem_simple = simplify_name(Path(f).stem)
                folder_match = 1 if (cwd_stem_simple and f_stem_simple == cwd_stem_simple) else 0
                is_json = 1 if f.lower().endswith('.json') else 0
                mtime = os.path.getmtime(f)
                valid_files_info.append((f, len(recs), sig, png_hits, folder_match, is_json, mtime))
        except Exception:
            pass

    if not valid_files_info:
        return []
    if len(valid_files_info) == 1:
        f_only, cnt_only = valid_files_info[0][0], valid_files_info[0][1]
        print(f"   ✅ Tự động chọn file dữ liệu: {f_only} ({cnt_only} mục)", flush=True)
        return [f_only]

    # Sắp xếp ưu tiên: (1) khớp số lượng ảnh PNG trong thư mục -> (2) trùng tên thư mục Lô -> (3) định dạng .json -> (4) mới nhất
    valid_files_info.sort(key=lambda x: (x[3], x[4], x[5], x[6]), reverse=True)

    # Nếu có nhiều file nhưng nội dung bản ghi giống hệt nhau (VD: 1 file .json và 1 file .html xuất từ cùng bộ JSON)
    first_sig = valid_files_info[0][2]
    if all(sig == first_sig for _, _, sig, *_ in valid_files_info):
        chosen = valid_files_info[0][0]
        print(f"   ✅ Các file dữ liệu có cùng bộ {valid_files_info[0][1]} mục -> Tự động chọn: {chosen}", flush=True)
        return [chosen]

    # Nếu chạy tự động (--auto / Studio Pro / stdin đóng) hoặc có file khớp trực tiếp với ảnh PNG / tên Folder Lô -> tự chọn luôn
    is_non_interactive = AUTO_CONFIRM or (not sys.stdin) or (not sys.stdin.isatty())
    best_f, best_cnt, _, best_png_hits, best_folder_match, _, _ = valid_files_info[0]
    if is_non_interactive or best_png_hits > 0 or best_folder_match > 0:
        print(
            f"   ✅ Tự động chọn file kịch bản khớp nhất với Lô ({best_png_hits} ảnh PNG khớp): {best_f} ({best_cnt} mục)",
            flush=True,
        )
        return [best_f]

    all_files = [x[0] for x in valid_files_info]
    print("\n" + "=" * 75, flush=True)
    print("📂 PHÁT HIỆN NHIỀU FILE DỮ LIỆU. BẠN MUỐN DÙNG DỮ LIỆU TỪ FILE NÀO?", flush=True)
    for i, item_info in enumerate(valid_files_info, 1):
        print(f"  {i}. {item_info[0]} ({item_info[1]} mục)", flush=True)

    while True:
        try:
            choice = input(f"\n👉 Mời chọn số (Từ 1 -> {len(all_files)}) [Enter = 1]: ").strip() or "1"
            choice_idx = int(choice)
            if 1 <= choice_idx <= len(all_files):
                print(f"✅ Đã chọn: {all_files[choice_idx-1]}", flush=True)
                return [all_files[choice_idx-1]]
            else:
                print("❌ Lỗi: Số chọn không có trong danh sách.", flush=True)
        except (EOFError, KeyboardInterrupt):
            print(f"   ⚡ Tự động chọn mặc định: {all_files[0]}", flush=True)
            return [all_files[0]]
        except ValueError:
            print("❌ Lỗi: Vui lòng chỉ nhập số.", flush=True)


# ---------- V13: ĐỌC DỮ LIỆU GIÀU THÔNG TIN (tiêu đề / nội dung / tên kênh / prompt) ----------
TITLE_KEYS = ("title", "tieu_de", "tieu_de_bai")
CHANNEL_KEYS = ("kenh", "ten_kenh", "channel", "channel_title", "tieu_de_kenh", "ten_kenh_hien_thi")
CONTENT_KEYS = ("chu_de", "topic", "description", "mo_ta", "lines", "outro", "caption", "noi_dung", "sig")
REC_KEYS = ("video_prompt", "prompt", "out", "ten_file", "filename", "title")

def _flat(v):
    if v is None: return ""
    if isinstance(v, (list, tuple)): return " ".join(_flat(x) for x in v)
    if isinstance(v, dict): return " ".join(_flat(x) for x in v.values())
    return str(v)

def _is_rec(d):
    if not isinstance(d, dict) or not any(k in d for k in REC_KEYS):
        return False
    # Loại bỏ các object mẫu/placeholder trong công cụ HTML (VD: {"out":"01.png","title":["...","..."]})
    if d.get("out") == "01.png" and d.get("outro") == "...":
        return False
    return True

def find_records(data):
    """Tìm mảng các mục dữ liệu ở bất kỳ tầng nào (hỗ trợ cả {"cai_dat":..., "items":[...]} lẫn mảng trần)."""
    if isinstance(data, list):
        recs = [x for x in data if _is_rec(x)]
        if recs: return recs
        for x in data:
            r = find_records(x)
            if r: return r
    elif isinstance(data, dict):
        if any(k in data for k in ("ho_so_42_kenh", "nhat_ky_su_kien", "gemini_api_key", "deepseek_api_key")):
            return []
        for k in ("items", "data", "videos", "danh_sach", "danh_sach_phan_canh", "scenes"):
            if k in data:
                r = find_records(data[k])
                if r: return r
        for v in data.values():
            r = find_records(v)
            if r: return r
    return []

def load_records(content):
    # 1. Ưu tiên đọc thẻ <script id="bot-data-v17" type="application/json"> trong file HTML xuất từ công cụ V50
    m_bot = re.search(r'<script[^>]*id=["\']bot-data-v17["\'][^>]*>([\s\S]*?)</script>', content, re.IGNORECASE)
    if m_bot:
        raw_bot = m_bot.group(1).strip().replace('<\\/', '</')
        if raw_bot:
            try:
                recs = find_records(json.loads(raw_bot))
                if recs:
                    return recs
            except Exception:
                pass

    # 2. Ưu tiên đọc thẻ <script id="ktcs-embed-data" type="application/json"> (Base64) trong file HTML
    m_embed = re.search(r'<script[^>]*id=["\']ktcs-embed-data["\'][^>]*>([\s\S]*?)</script>', content, re.IGNORECASE)
    if m_embed:
        b64_str = m_embed.group(1).strip()
        if b64_str:
            try:
                decoded = base64.b64decode(b64_str).decode('utf-8')
                payload = json.loads(decoded)
                tab2_json = payload.get('tab2_json', '')
                if tab2_json:
                    recs = find_records(json.loads(tab2_json))
                    if recs:
                        return recs
            except Exception:
                pass

    # Nếu đây là file công cụ HTML mẫu hoặc bảng đăng bài (không có bot-data-v17 / ktcs-embed-data hợp lệ), trả về [] ngay
    if any(marker in content for marker in ('id="ktcs-embed-data"', "id='ktcs-embed-data'", 'function xuatTatCaPng', 'id="tenFolderV02"', 'BẢNG COPY CAPTION')):
        return []

    # 3. Đọc trực tiếp nếu là JSON nguyên bản
    try:
        return find_records(json.loads(content))
    except Exception:
        pass
    recs = []
    m = re.search(r'\[\s*\{[\s\S]*\}\s*\]', content)
    if m:
        try:
            recs = find_records(json.loads(m.group(0)))
        except Exception:
            recs = []
    if not recs:
        for obj_str in re.findall(r'\{[^{}]*(?:"video_prompt"|"prompt"|"title")[^{}]*\}', content):
            try:
                obj = json.loads(obj_str)
                if _is_rec(obj):
                    recs.append(obj)
            except Exception:
                pass
    return recs

# ===========================================================================
# [1031 PRO] BỘ MÁY ĐA DẠNG HÓA 100% MÔ TẢ CAPTION & HASHTAG ĐỘC BẢN THEO KÊNH
# Đảm bảo 42 - 200+ kênh trong 1 Lô KHÔNG BAO GIỜ dùng chung 1 mẫu mô tả Caption!
# ===========================================================================
_CAPTION_EMOJI_CLEAN_RE = re.compile(
    "["
    "\U0001F300-\U0001F9FF"
    "\U0001FA00-\U0001FAFF"
    "\u2600-\u26FF"
    "\u2700-\u27BF"
    "\uFE0F"
    "]+",
    flags=re.UNICODE,
)

_CONJ_PREPOSITIONS = (
    "khi ", "lúc ", "của ", "với ", "từ ", "để ", "vì ", "mà ",
    "nhưng ", "kẻo ", "đừng ", "chớ ", "hãy ", "như ", "hơn ", "là ",
    "trong ", "ngoài ", "trước ", "sau ", "bên ", "cho ", "nếu ", "thì ",
)

def _extract_natural_clauses_from_lines(lines_list: list) -> list:
    """Chuyển danh sách lines (VD: '1. Ăn uống đúng giờ 🍚 ⟨dạ dày mới khỏe⟩') thành các mệnh đề văn xuôi mượt mà."""
    clauses = []
    for raw_ln in (lines_list or []):
        s = _CAPTION_EMOJI_CLEAN_RE.sub(" ", str(raw_ln or "")).strip()
        s = re.sub(r"^(?:👉\s*)?\d+[.)]\s*", "", s).strip()
        m = re.match(r"^([^⟨⟩«»]+?)\s*[⟨«]([^⟨⟩«»]+)[⟩»]$", s)
        if m:
            w_p = re.sub(r"\s+", " ", m.group(1)).strip().rstrip(".,;:-")
            c_p = re.sub(r"\s+", " ", m.group(2)).strip().rstrip(".,;:-")
            if w_p and c_p:
                w_low = w_p[0].lower() + w_p[1:] if len(w_p) > 1 else w_p.lower()
                c_low = c_p[0].lower() + c_p[1:] if len(c_p) > 1 else c_p.lower()
                if any(c_low.startswith(prep) for prep in _CONJ_PREPOSITIONS):
                    clauses.append(f"{w_low} {c_low}")
                else:
                    clauses.append(f"{w_low}, {c_low}")
                continue
        s_plain = re.sub(r"[⟨⟩«»]", " ", s)
        s_plain = re.sub(r"\s+", " ", s_plain).strip().rstrip(".,;:-")
        if s_plain:
            s_low = s_plain[0].lower() + s_plain[1:] if len(s_plain) > 1 else s_plain.lower()
            clauses.append(s_low)
    return clauses


def _build_channel_specific_hashtags(title_str: str, clauses: list, ch_idx: int) -> str:
    """Tạo bộ Hashtag đa dạng kết hợp từ khóa riêng của bài + nhóm chủ đề xoay vòng theo từng kênh."""
    import unicodedata as _ud

    def _to_camel_tag(phrase: str) -> str:
        s = str(phrase or "").replace("đ", "d").replace("Đ", "D")
        s = _ud.normalize("NFD", s)
        s = "".join(ch for ch in s if _ud.category(ch) != "Mn")
        words = [w for w in re.split(r"[^a-zA-Z0-9]+", s) if w]
        if not words:
            return ""
        words = words[:4]
        return "#" + "".join(w[0].upper() + w[1:].lower() for w in words)

    custom_tags = []
    t_parts = [p.strip() for p in re.split(r"[\n—|-]+", str(title_str or "")) if p.strip()]
    for tp in t_parts[:2]:
        tg = _to_camel_tag(tp)
        if tg and len(tg) >= 5 and tg not in custom_tags:
            custom_tags.append(tg)
    if clauses:
        c0_words = " ".join(clauses[0].split()[:3])
        tg_c = _to_camel_tag(c0_words)
        if tg_c and len(tg_c) >= 5 and tg_c not in custom_tags:
            custom_tags.append(tg_c)

    low_all = f"{title_str} {' '.join(clauses)}".lower()
    if any(k in low_all for k in ("cha mẹ", "mẹ già", "lòng cha", "báo hiếu", "hiếu đạo", "mẹ dặn", "ông bà", "cội nguồn")):
        theme_pools = [
            ["#ChaMeGia", "#DaoLamCon", "#HieuThao", "#GiaDinhAmEm", "#ThuongChaMe"],
            ["#BaoHieuChaMe", "#TinhMauTu", "#CongChaNghiaMe", "#NhaLaNoiDeVe", "#GiuPhucGiaDao"],
            ["#LoiMeDan", "#ThuongMeCha", "#SuoiNguonYeuThuong", "#GiaDinhLaSo1", "#SongTronChuHieu"],
            ["#ChaMeConCai", "#UongNuocNhoNguon", "#MaiAmGiaDinh", "#BinhAnBenChaMe", "#TrietLyGiaDinh"],
        ]
    elif any(k in low_all for k in ("vợ chồng", "hôn nhân", "bạn đời", "nhường nhịn", "phụ nữ", "đàn ông", "cãi nhau")):
        theme_pools = [
            ["#VoChongThauHieu", "#HonNhanHanhPhuc", "#GiaDinhBinhAn", "#NhuongNhinNhau", "#GiuLuaHonNhan"],
            ["#NghiaVoChong", "#BanDoiTriKy", "#LangNgheVaChiaSe", "#ToAmYeuThuong", "#DaoVoChong"],
            ["#HanhPhucGiaDinh", "#VoChongDongLong", "#BaoDungTrongHonNhan", "#BinhAnMoiNgay", "#GiuGinToAm"],
            ["#TamSuHonNhan", "#ThauHieuBanDoi", "#NhaEmBepAm", "#GiaDaoHungThinh", "#SongCungNhau"],
        ]
    elif any(k in low_all for k in ("trung niên", "tuổi già", "ranh giới", "thị phi", "buông bỏ", "tự chủ", "uy tín")):
        theme_pools = [
            ["#TuoiTrungNien", "#DoiNhanXuThe", "#BietBuongBo", "#SongAnNhien", "#TamAnVanSuAn"],
            ["#RanhGioiSong", "#TrietLyTuoiTrungNien", "#SongThongDong", "#TranhXaThiPhi", "#BinhYenNoiTam"],
            ["#ChiemNghiemCuocSong", "#SongTuChu", "#GiuUyTin", "#TinhTamMoiNgay", "#AnNhienTuTai"],
            ["#BaiHocCuocDoi", "#SongKhonNgoan", "#BuongBoPhienMuon", "#TamTinhBinhAn", "#TriTueCoNhan"],
        ]
    elif any(k in low_all for k in ("sức khỏe", "ăn uống", "giấc ngủ", "dạ dày", "thuốc bổ", "sống thọ", "dưỡng sinh")):
        theme_pools = [
            ["#ChamSocSucKhoe", "#SongKhoeMoiNgay", "#DuongSinhTuNhien", "#SucKhoeLaVang", "#ThoiQuenTot"],
            ["#BiQuyetSongTho", "#AnSachSongKhoe", "#BaoVeSucKhoe", "#TamAnThanKhoe", "#GiaDinhKhoeManh"],
            ["#SucKhoeTuoiTrungNien", "#LoiSongLanhManh", "#YeuBanThan", "#BinhAnVaSucKhoe", "#KhoeTuTam"],
        ]
    else:
        theme_pools = [
            ["#CoNhanDay", "#TrietLyCuocSong", "#GiuPhucGiaDao", "#SongAnNhien", "#TamAnVanSuAn"],
            ["#LoiNguoiXua", "#DaoLamNguoi", "#PhucDucTaiTam", "#BinhAnMoiNgay", "#GiaDinhHanhPhuc"],
            ["#BaiHocCuocSong", "#TrietLyNhanSinh", "#SongChamLai", "#TichPhucGiuLoc", "#TamThienPhucDen"],
            ["#NgamChuyenDoi", "#KhonNgoanXuThe", "#NuoiDuongTamHon", "#HanhPhucGianDi", "#BinhYenMoiSom"],
            ["#CoNhanChiBao", "#SongBietDieu", "#GiaDaoAmEm", "#ThauHieuCuocDoi", "#AnYenTuTam"],
        ]

    chosen_pool = theme_pools[(ch_idx - 1) % len(theme_pools)]
    rotated_pool = [chosen_pool[(i + ch_idx) % len(chosen_pool)] for i in range(len(chosen_pool))]
    final_tags = []
    for t in custom_tags[:2] + rotated_pool:
        if t and t not in final_tags:
            final_tags.append(t)
    return " ".join(final_tags[:6])


def build_unique_rich_channel_caption(item: dict, ch_idx: int, batch_topic: str = "") -> str:
    """
    Sinh mô tả Caption ĐỘC BẢN 100% cho từng kênh dựa trên chính nội dung `title`, `lines`, `outro`, `sig` của kênh đó.
    - Tuyệt đối KHÔNG lấy dòng tiêu đề IN HOA ở đầu.
    - Tuyệt đối KHÔNG chèn '(Kênh 01)' máy móc.
    - Lồng ghép trực tiếp tất cả các ý trong `lines` thành văn xuôi tự nhiên, sâu sắc, ấm áp.
    - Xoay vòng hơn 50 cấu trúc mở bài × 12 cách dẫn dắt thân bài × 36 lời kết để 46 - 200 kênh hoàn toàn khác biệt.
    """
    raw_t = item.get("title") or item.get("block_title") or item.get("title_text") or ""
    if isinstance(raw_t, list):
        t_clean = " ".join(_CAPTION_EMOJI_CLEAN_RE.sub("", str(x)).strip() for x in raw_t if str(x).strip())
    else:
        t_clean = _CAPTION_EMOJI_CLEAN_RE.sub("", str(raw_t)).replace("—", " ").replace("\n", " ").strip()
    t_clean = re.sub(r"\s+", " ", t_clean).strip()
    topic_low = t_clean.lower() if t_clean else "những bài học quý giá trong cuộc sống"

    raw_lines = item.get("lines") or []
    if not raw_lines and item.get("block_body"):
        raw_lines = [ln.strip() for ln in str(item.get("block_body")).splitlines() if ln.strip()]
    clauses = _extract_natural_clauses_from_lines(raw_lines)

    outro_raw = _CAPTION_EMOJI_CLEAN_RE.sub("", str(item.get("outro") or item.get("block_outro") or "")).replace("✦", "").strip().rstrip(".")
    sig_raw = _CAPTION_EMOJI_CLEAN_RE.sub("", str(item.get("sig") or item.get("block_sig") or "")).strip().rstrip(".")

    # Tạo chuỗi tóm tắt các ý trong bài theo 8 phong cách nối câu khác nhau
    if len(clauses) >= 3:
        c_first = clauses[0]
        c_mid = "; ".join(clauses[1:-1])
        c_last = clauses[-1]
        body_weaves = [
            f"Từ chuyện {c_first}, {c_mid}, cho đến việc {c_last} — mỗi ý trong {topic_low} đều là lời nhắc nhở thật thấm thía.",
            f"Xoay quanh {topic_low}, hãy nhớ rằng: {c_first}; {c_mid}; và quan trọng không kém là {c_last}.",
            f"Chỉ cần lưu tâm từ những điều giản dị như {c_first}, biết {c_mid}, rồi giữ trọn {c_last} đúng như tinh thần {topic_low} là lòng đã nhẹ đi rất nhiều.",
            f"Trải qua nhiều chuyện mới thấy giá trị của {topic_low}: {c_first}; bên cạnh đó {c_mid}; và sau cùng là {c_last}.",
            f"Đạo lý của {topic_low} thực ra nằm ngay ở chỗ {c_first}, tiếp đến là {c_mid}, và đừng quên {c_last}.",
            f"Mỗi ngày ngẫm về {topic_low}, tự dặn lòng: một là {c_first}, hai là {c_mid}, và hơn hết là {c_last}.",
            f"Người sống tinh tế luôn thấm thía {topic_low} từ việc {c_first}, {c_mid}, cho tới {c_last} để giữ trọn hòa khí.",
            f"Bình yên từ {topic_low} bắt đầu khi ta hiểu rõ: {c_first}; đồng thời {c_mid}; và luôn nhớ {c_last}.",
            f"Nhìn sâu vào {topic_low}, ta học được cách {c_first}, kiên trì {c_mid}, và trọn vẹn với {c_last}.",
            f"Thực hành {topic_low} mỗi ngày không khó: bắt đầu từ {c_first}, duy trì {c_mid}, và giữ vững {c_last}.",
            f"Cốt lõi của {topic_low} được đúc kết rất rõ: {c_first}, gắn liền với {c_mid}, để rồi {c_last}.",
        ]
        woven_points = body_weaves[(ch_idx - 1) % len(body_weaves)]
    elif len(clauses) == 2:
        woven_points = f"Khắc ghi bài học {topic_low} qua hai điều: {clauses[0]}, đồng thời {clauses[1]} để mọi việc luôn êm xuôi."
    elif len(clauses) == 1:
        woven_points = f"Điều cốt lõi nhất trong {topic_low} cần ghi nhớ chính là {clauses[0]}."
    else:
        woven_points = f"Từng cử chỉ, lời nói nhẹ nhàng và sự thấu hiểu trong {topic_low} mỗi ngày chính là gốc rễ tạo nên sự ấm êm bền vững."

    seed_offset = sum(ord(ch) for ch in (topic_low + str(batch_topic or ""))) % 47
    style_idx = (ch_idx - 1 + seed_offset) % 48
    refl_idx = (ch_idx * 7 + (ch_idx // 8) * 13 + seed_offset * 3 + len(clauses)) % 48

    openings_and_reflections = [
        (
            f"Có những điều tưởng chừng rất nhỏ nhưng lại quyết định cả sự bình yên lâu dài, nhất là câu chuyện về {topic_low}.",
            "Khi mình biết sống chậm lại một nhịp, đặt sự chân thành và thấu cảm lên trước, mọi khoảng cách đều có thể hóa giải.",
        ),
        (
            f"Đêm về tĩnh lặng, ngồi ngẫm lại {topic_low} mới thấy người xưa dạy chẳng sai một lời nào.",
            "Cuộc đời vốn không cần quá nhiều lời hoa mỹ, chỉ cần sự tử tế và đúng mực trong từng việc nhỏ hằng ngày.",
        ),
        (
            f"Nhiều khi đi qua nửa đời người, va vấp đủ nhiều ta mới thực sự thấm thía ý nghĩa của {topic_low}.",
            "Giữ được sự điềm tĩnh trong tâm và sự ấm áp trong lời nói chính là cách giữ phúc bền lâu nhất cho mái nhà.",
        ),
        (
            f"Bình an không phải là thứ tìm kiếm ở đâu xa, mà bắt đầu ngay từ lúc ta hiểu và thực hành {topic_low}.",
            "Một chút nhẫn nại, một chút quan tâm đúng lúc luôn có sức mạnh gắn kết tình thân hơn vạn lời trách móc.",
        ),
        (
            f"Người có trí tuệ và chiều sâu nội tâm thường rất coi trọng {topic_low} trong cách sống mỗi ngày.",
            "Bởi họ hiểu rằng mọi phước phần hay phiền muộn đều khởi sinh từ chính thái độ và cách cư xử của bản thân.",
        ),
        (
            f"Đừng đợi đến khi thời gian trôi qua đầy tiếc nuối mới chợt nhớ đến {topic_low}.",
            "Hãy trân trọng từng khoảnh khắc hiện tại, bởi sự ấm áp trao đi hôm nay chính là điểm tựa bình yên cho ngày mai.",
        ),
        (
            f"Mỗi gia đình có một hoàn cảnh riêng, nhưng muốn trong ấm ngoài êm thì không thể bỏ qua {topic_low}.",
            "Sự hòa thuận không tự nhiên mà có, đó là kết quả của những lần biết lắng nghe và đặt mình vào vị trí của nhau.",
        ),
        (
            f"Càng trưởng thành, con người ta càng bớt thích những nơi ồn ào để quay về chiêm nghiệm {topic_low}.",
            "Sống đơn giản, giữ lòng thanh sạch và đối đãi tử tế với người thương yêu là đủ đầy một kiếp nhân sinh.",
        ),
        (
            f"Có bao giờ bạn tự hỏi vì sao có những mái nhà luôn rộn tiếng cười? Bí quyết đôi khi nằm trọn ở {topic_low}.",
            "Khi mỗi người biết hạ bớt cái tôi và thêm vào một phần bao dung, sóng gió lớn đến mấy cũng dừng sau cánh cửa.",
        ),
        (
            f"Lời nhắc nhở về {topic_low} nghe qua thật mộc mạc nhưng càng sống lâu lại càng thấy quý hơn vàng.",
            "Giữa cuộc sống bộn bề lo toan, giữ cho mình một nguyên tắc sống thiện lương chính là lá bùa hộ mệnh tốt nhất.",
        ),
        (
            f"Chẳng cần tìm kiếm những triết lý cao siêu, chỉ cần nhìn sâu vào {topic_low} là đã thấy rõ con đường dẫn tới an vui.",
            "Người biết đủ thì tâm luôn giàu, người biết nhường thì đường đời tự khắc rộng thênh thang.",
        ),
        (
            f"Ai rồi cũng sẽ đến lúc nhận ra giá trị đích thực của cuộc sống nằm ở {topic_low}.",
            "Tiền tài danh vọng có thể đến rồi đi, nhưng tình nghĩa và phúc đức mình vun đắp mỗi ngày sẽ ở lại mãi.",
        ),
        (
            f"Một buổi sáng thong dong bên tách trà ấm, đọc lại đôi dòng về {topic_low} thấy lòng nhẹ nhõm lạ thường.",
            "Mỗi ngày sửa mình một chút, bớt đi một câu nói nặng lời là thêm vào cho gia đình một phần nắng ấm.",
        ),
        (
            f"Người xưa thường lấy {topic_low} làm thước đo cho sự chín chắn và phúc hậu của một con người.",
            "Sống sao để khi nhìn lại không phải thở dài giá như, đó đã là một thành tựu lớn lao trong đời.",
        ),
        (
            f"Giữa bao nhiêu mối bận tâm ngoài xã hội, điều đáng để ta dành trọn tâm sức nhất vẫn là {topic_low}.",
            "Bởi sau tất cả những cuộc chạy đua ngoài kia, một tâm hồn an yên và một mái ấm trọn vẹn mới là bến đỗ cuối cùng.",
        ),
        (
            f"Thước đo của sự khôn ngoan không nằm ở lời nói sắc sảo, mà thể hiện rõ nhất qua {topic_low}.",
            "Biết dừng đúng lúc, biết giữ giới hạn và biết trân quý người bên cạnh sẽ giúp cuộc đời bớt đi chín phần ưu phiền.",
        ),
        (
            f"Đôi khi chỉ một thay đổi nhỏ xoay quanh {topic_low} cũng đủ làm ấm lại cả một mối quan hệ đang dần nguội lạnh.",
            "Đừng tiếc một lời hỏi han hay một cử chỉ dịu dàng, vì yêu thương chỉ thực sự sống khi được sẻ chia.",
        ),
        (
            f"Nhìn cách một người ứng xử trước {topic_low}, ta có thể cảm nhận ngay được chiều sâu phúc khí của họ.",
            "Tâm có sáng thì việc mới thông, lòng có êm thì nhà mới vững trước mọi biến thiên của歲 nguyệt.",
        ),
        (
            f"Những bài học từ thực tế cuộc sống về {topic_low} luôn mang lại cho ta nhiều khoảng lặng đáng suy ngẫm.",
            "Không ai hoàn hảo ngay từ đầu, quan trọng là ta biết nhận ra điều gì thực sự xứng đáng để gìn giữ.",
        ),
        (
            f"Nếu hôm nay lòng bạn đang có chút bộn bề, hãy thử lắng lại cùng {topic_low}.",
            "Mọi nút thắt trong lòng đều sẽ dần mở ra khi ta chọn cách nhìn nhận mọi việc bằng sự điềm đạm và biết ơn.",
        ),
        (
            f"Câu chuyện về {topic_low} không chỉ là lời khuyên, mà còn là tấm gương phản chiếu cách chúng ta đang sống mỗi ngày.",
            "Hãy để sự tử tế và kiên nhẫn dẫn đường, bạn sẽ thấy bình yên luôn ở rất gần.",
        ),
        (
            f"Phúc lộc của một đời người thường được tích góp âm thầm qua những việc làm gắn liền với {topic_low}.",
            "Gieo hạt giống lành trong từng lời ăn tiếng nói thì sớm muộn cũng gặt hái trái ngọt của sự thanh thản.",
        ),
        (
            f"Thời gian trôi nhanh như bóng câu qua cửa, hiểu sớm về {topic_low} ngày nào là bớt đi muộn phiền ngày ấy.",
            "Sống trọn vẹn với người trước mắt, làm tròn bổn phận bằng cả tấm lòng chính là đạo lý đẹp nhất.",
        ),
        (
            f"Không phải ngẫu nhiên mà bao thế hệ đều dặn dò nhau ghi nhớ {topic_low}.",
            "Những giá trị thuộc về đạo nghĩa, tình thân và sự tự trọng thì dù ở thời đại nào cũng vẹn nguyên sức sống.",
        ),
        (
            f"Một tâm hồn biết lắng nghe sẽ luôn tìm thấy sự đồng điệu sâu sắc khi chạm tới {topic_low}.",
            "Chăm sóc tâm mình cũng giống như chăm một khu vườn, bớt cỏ dại hơn thua thì hoa bình an mới nở.",
        ),
        (
            f"Nhiều người mải miết đi tìm công thức của hạnh phúc mà quên mất nó hiển hiện ngay trong {topic_low}.",
            "Chỉ cần giữ cho bữa cơm nhà luôn ấm, lời nói với nhau luôn dịu là đã nắm giữ kho báu lớn nhất đời.",
        ),
        (
            f"Ở mỗi chặng đường đời, khi đọc lại {topic_low} ta lại phát hiện thêm một tầng ý nghĩa mới mẻ và sâu sắc hơn.",
            "Sự từng trải dạy ta biết mềm mỏng như nước nhưng cũng vững vàng trước những điều cốt lõi của đạo làm người.",
        ),
        (
            f"Bản lĩnh thực sự của một người trưởng thành được khắc họa rõ nét nhất qua {topic_low}.",
            "Không ồn ào phô trương, chỉ lặng lẽ làm tốt phần việc của mình và bảo vệ sự bình yên cho những người thân yêu.",
        ),
        (
            f"Có những lời dặn mộc mạc về {topic_low} nhưng lại theo ta suốt cả hành trình dài rộng của cuộc đời.",
            "Mỗi khi mỏi mệt hay chông chênh, nhớ về những điều giản dị ấy là lòng lại có thêm điểm tựa vững chắc.",
        ),
        (
            f"Hạnh phúc bền lâu được xây bằng những viên gạch nhỏ, và một trong số đó chính là {topic_low}.",
            "Đừng xem nhẹ những thói quen tốt mỗi ngày, vì chính chúng đang âm thầm định hình vận mệnh và phúc phần của bạn.",
        ),
        (
            f"Khi đặt cái tâm trong sáng vào {topic_low}, ta sẽ thấy mọi ứng xử trong đời trở nên nhẹ nhàng biết bao.",
            "Sống chân thành có thể thiệt thòi đôi chút lúc đầu, nhưng về đường dài lại luôn được trời đất và lòng người nâng đỡ.",
        ),
        (
            f"Góc nhìn sâu sắc từ {topic_low} giúp chúng ta nhận diện rõ điều gì nên giữ chặt và điều gì nên nhẹ nhàng buông tay.",
            "Tâm không vướng bận chuyện hơn thua thì bước chân đi tới đâu cũng thấy cảnh đẹp người hiền.",
        ),
        (
            f"Mỗi lần ngẫm về {topic_low} là một lần tự nhắc mình sống chậm hơn, thương nhiều hơn và bao dung hơn.",
            "Bởi suy cho cùng, điều đọng lại sâu nhất trong ký ức mỗi người vẫn là hơi ấm của tình thân.",
        ),
        (
            f"Sức mạnh gắn kết một gia đình qua năm tháng bão giông thường bắt nguồn từ những điều bình dị như {topic_low}.",
            "Cùng nhau vượt qua khó khăn bằng sự tôn trọng và sẻ chia sẽ biến mái nhà thành tổ ấm thực sự.",
        ),
        (
            f"Đọc chậm từng dòng về {topic_low}, chắc hẳn mỗi chúng ta đều bắt gặp hình ảnh của chính mình ở đâu đó.",
            "Nhận ra để điều chỉnh, thấu hiểu để yêu thương đúng cách — không bao giờ là quá muộn để bắt đầu.",
        ),
        (
            f"Người sống có trước có sau, trọng tình trọng nghĩa luôn lấy {topic_low} làm kim chỉ nam trong đối nhân xử thế.",
            "Chữ tín và chữ tâm khi được đặt đúng chỗ sẽ tỏa ra hương thơm bền bỉ hơn mọi thứ hào nhoáng bên ngoài.",
        ),
        (
            f"Giữ cho tâm mình không xao động trước hoàn cảnh và luôn khắc cốt ghi tâm {topic_low} là một nghệ thuật sống.",
            "Khi bên trong đã thông suốt và bình hòa, mọi việc bên ngoài tự nhiên cũng thuận lý thành chương.",
        ),
        (
            f"Đằng sau câu chuyện {topic_low} là cả một bầu trời kinh nghiệm sống được đúc kết từ biết bao vui buồn thực tế.",
            "Lắng nghe lời hay ý đẹp mỗi ngày giúp ta tránh được những vết xe đổ và giữ trọn niềm vui sống.",
        ),
        (
            f"Dù cuộc sống hiện đại có thay đổi nhanh đến đâu, giá trị cốt lõi của {topic_low} vẫn luôn chạm đến trái tim.",
            "Hãy dành thời gian chất lượng cho những người quan trọng nhất khi còn có thể ngồi bên nhau.",
        ),
        (
            f"Tự thưởng cho mình vài phút tĩnh lặng để suy tư về {topic_low} là cách nạp lại năng lượng tích cực rất hiệu quả.",
            "Lòng người khi được tưới tẩm bằng sự thấu hiểu sẽ luôn xanh tươi và dịu mát.",
        ),
        (
            f"Mọi sự tốt đẹp trên đời đều cần sự vun bồi bền bỉ, giống như cách chúng ta thực hành {topic_low} vậy.",
            "Kiên trì với những điều tử tế mỗi ngày, bạn sẽ mỉm cười khi nhìn lại chặng đường mình đã đi qua.",
        ),
        (
            f"Chìa khóa để mở cánh cửa bình an tuổi trưởng thành nhiều khi gói gọn ngay trong {topic_low}.",
            "Bớt phàn nàn, thêm lắng nghe và giữ trọn đạo nghĩa sẽ mang lại sự thanh thản sâu sắc từ bên trong.",
        ),
        (
            f"Thấu tỏ được {topic_low} giúp ta biết cách bảo vệ năng lượng của mình và trân trọng những mối nhân duyên lành.",
            "Sống vừa vặn với hiện tại, không quá cầu toàn nhưng luôn hết lòng là trạng thái đẹp nhất của đời người.",
        ),
        (
            f"Một lời nhắc chân tình về {topic_low} đôi khi có giá trị nâng đỡ tinh thần hơn ngàn lời khuyên sáo rỗng.",
            "Mong rằng mỗi ngày trôi qua, chúng ta đều chọn cách sống ấm áp và dịu dàng với nhau hơn.",
        ),
        (
            f"Nhìn từ lăng kính của sự bao dung, {topic_low} mở ra cho ta cách giải quyết êm đẹp cho nhiều nỗi niềm khó nói.",
            "Không có nút thắt nào không thể tháo gỡ khi cả hai phía đều hướng về sự bình yên chung.",
        ),
        (
            f"Sự giàu có thực sự của một con người được đong đếm bằng sự bình an trong tâm và sự thấm thía về {topic_low}.",
            "Giữ sức khỏe, giữ hòa khí và giữ tấm lòng lương thiện — ba thứ ấy chính là gia tài quý nhất.",
        ),
        (
            f"Trải qua bao mùa nắng mưa mới hiểu rằng {topic_low} chính là nền tảng giữ cho nhịp sống không bị chệch hướng.",
            "Càng giản dị lại càng bền lâu, càng chân thật lại càng dễ chạm tới trái tim người khác.",
        ),
        (
            f"Hãy cùng lắng lòng qua từng ý nhỏ trong {topic_low} để tìm lại sự cân bằng và ấm áp cho tâm hồn mình.",
            "Mỗi ngày trôi qua trong sự thấu hiểu và sẻ chia đều là một ngày đáng sống trọn vẹn.",
        ),
    ]

    opening_line = openings_and_reflections[style_idx][0]
    reflection_line = openings_and_reflections[refl_idx][1]

    # Ghép thêm câu chốt outro và chữ ký sig một cách tự nhiên
    closing_parts = []
    if outro_raw:
        outro_connectors = [
            f"Nhớ nhé: {outro_raw.lower()}.",
            f"Suy cho cùng, {outro_raw.lower()}.",
            f"Bởi vậy mới nói, {outro_raw.lower()}.",
            f"Đúng như lời nhắn nhủ: {outro_raw.lower()}.",
            f"Hãy luôn tâm niệm: {outro_raw.lower()}.",
            f"Khắc ghi trong lòng: {outro_raw.lower()}.",
        ]
        closing_parts.append(outro_connectors[(ch_idx - 1) % len(outro_connectors)])
    if sig_raw:
        closing_parts.append(f"{sig_raw}.")
    closing_line = " ".join(closing_parts).strip()

    hashtags_str = _build_channel_specific_hashtags(t_clean, clauses, ch_idx)

    # Đa dạng cả bố cục đoạn văn (3 đoạn hoặc 4 đoạn) theo kênh
    paragraphs = [opening_line, f"{woven_points} {reflection_line}".strip(), closing_line, hashtags_str]

    return "\n\n".join(p.strip() for p in paragraphs if p and p.strip())


def ensure_unique_rich_captions_for_batch(items: list, batch_topic: str = "", force_all: bool = False) -> int:
    """
    Quét toàn bộ danh sách `items` trong lô kịch bản (1 file JSON hoặc nhiều file JSON gộp lại):
    - Tự động phát hiện các caption bị trùng lặp câu mở đầu, trùng đoạn thân bài, hoặc dính mẫu rập khuôn cũ.
    - Tái tạo lại bằng `build_unique_rich_channel_caption` để đảm bảo 100% các kênh có Mô tả & Hashtag hoàn toàn độc bản
      (kể cả Mega-Batch 300-500 kênh).
    Trả về số lượng kênh đã được nâng cấp caption.
    """
    if not isinstance(items, list) or not items:
        return 0

    boilerplate_patterns = [
        r"\(kênh\s*\d+\)",
        r"giữa nhịp sống hối hả,\s*đôi khi chỉ cần dừng lại vài giây",
        r"giữa nhịp sống bận rộn,\s*chúng ta cần chậm lại để ngẫm về",
        r"cổ nhân thường nhắc con cháu từ việc",
        r"khi biết trân trọng hiện tại và buông hơn thua,\s*phúc khí tự khắc đong đầy",
        r"mỗi điều nhỏ trong cách ăn nói,\s*cư xử và giữ tâm đều ảnh hưởng trực tiếp",
        r"lời dặn từ việc .* chính là kim chỉ nam giúp mỗi người giữ vững phúc khí",
        r"chỉ cần kiên trì thực hành từ việc .* cuộc sống sẽ ngày càng nhẹ nhàng",
        r"hãy gửi bài viết này cho người thân để cùng giữ bình an mỗi ngày",
        r"hãy bấm lưu lại bài viết này để mỗi khi cần tĩnh tâm mở ra đọc",
        r"bạn tâm đắc nhất với điều thứ mấy,\s*hãy để lại bình luận chia sẻ nhé",
    ]
    bp_re = re.compile("|".join(boilerplate_patterns), re.IGNORECASE)

    def _norm_snippet(txt: str) -> str:
        s = re.sub(r"#\S+", "", str(txt or "")).strip().lower()
        s = re.sub(r"\s+", " ", s)
        return s

    head_counts = {}
    p1_full_counts = {}
    p2_full_counts = {}
    parsed_info = []
    n_total = len(items)

    for it in items:
        if not isinstance(it, dict):
            parsed_info.append(("", "", "", "", True))
            continue
        raw_cap = str(
            it.get("caption")
            or it.get("mo_ta_caption")
            or it.get("noi_dung_caption")
            or it.get("caption_dang_bai")
            or it.get("post_caption")
            or it.get("block_caption_desc")
            or ""
        ).strip()
        paras = [p.strip() for p in raw_cap.split("\n\n") if p.strip()]
        desc_no_tags = _norm_snippet(raw_cap)
        p1_full = _norm_snippet(paras[0]) if paras else ""
        p1_head = p1_full[:28] if p1_full else ""
        p2_full = _norm_snippet(paras[1]) if len(paras) > 1 else ""
        is_bp = bool(bp_re.search(raw_cap)) or len(desc_no_tags) < 48
        if p1_head:
            head_counts[p1_head] = head_counts.get(p1_head, 0) + 1
        if p1_full:
            p1_full_counts[p1_full] = p1_full_counts.get(p1_full, 0) + 1
        if p2_full:
            p2_full_counts[p2_full] = p2_full_counts.get(p2_full, 0) + 1
        parsed_info.append((raw_cap, p1_head, p1_full, p2_full, is_bp))

    updated_count = 0
    seen_p1_full = set()
    seen_p2_full = set()
    recent_p1_heads = []

    for idx, it in enumerate(items):
        if not isinstance(it, dict):
            continue
        raw_cap, p1_head, p1_full, p2_full, is_bp = parsed_info[idx]
        head_dup = (head_counts.get(p1_head, 0) > 1) if n_total <= 48 else (p1_head in recent_p1_heads[-40:])
        needs_rebuild = (
            force_all
            or is_bp
            or head_dup
            or (p1_full and p1_full_counts.get(p1_full, 0) > 1)
            or (p2_full and p2_full_counts.get(p2_full, 0) > 1)
            or (p1_full in seen_p1_full)
            or (p2_full and p2_full in seen_p2_full)
        )
        if needs_rebuild:
            new_cap = ""
            new_head = ""
            new_p1 = ""
            new_p2 = ""
            window_heads = set(recent_p1_heads[-40:]) if n_total > 48 else set(recent_p1_heads)
            for attempt in range(192):
                cand_idx = idx + 1 + attempt * 7
                extra_topic = batch_topic if attempt < 48 else f"{batch_topic} góc nhìn {idx + 1}"
                new_cap = build_unique_rich_channel_caption(it, cand_idx, batch_topic=extra_topic)
                cand_paras = [p.strip() for p in new_cap.split("\n\n") if p.strip()]
                new_p1 = _norm_snippet(cand_paras[0]) if cand_paras else ""
                new_head = new_p1[:28] if new_p1 else ""
                new_p2 = _norm_snippet(cand_paras[1]) if len(cand_paras) > 1 else ""
                if (
                    new_p1 not in seen_p1_full
                    and (not new_p2 or new_p2 not in seen_p2_full)
                    and (new_head not in window_heads or attempt >= 48)
                ):
                    break
            it["caption"] = new_cap
            if "block_caption_desc" in it or "caption_raw" in it:
                tags_found = re.findall(r"#[^\s#.,;!?]+", new_cap)
                desc_only = re.sub(r"(?:^|\s)#[^\s#]+", " ", new_cap).strip()
                desc_only = re.sub(r"\n{3,}", "\n\n", desc_only).strip()
                it["block_caption_desc"] = desc_only
                it["block_hashtags"] = " ".join(tags_found)
                it["caption_raw"] = new_cap
            updated_count += 1
            if new_p1:
                seen_p1_full.add(new_p1)
            if new_p2:
                seen_p2_full.add(new_p2)
            if new_head:
                recent_p1_heads.append(new_head)
        else:
            if p1_full:
                seen_p1_full.add(p1_full)
            if p2_full:
                seen_p2_full.add(p2_full)
            if p1_head:
                recent_p1_heads.append(p1_head)
            if "#" not in raw_cap:
                clauses = _extract_natural_clauses_from_lines(it.get("lines") or [])
                t_raw = it.get("title") or ""
                t_str = " ".join(t_raw) if isinstance(t_raw, list) else str(t_raw)
                it["caption"] = f"{raw_cap}\n\n{_build_channel_specific_hashtags(t_str, clauses, idx + 1)}"
                updated_count += 1

    return updated_count



def ensure_unique_rich_captions_in_json_file(json_path: Path, batch_topic: str = "") -> int:
    """Đọc file .json, kiểm tra và nâng cấp 100% Caption độc bản cho mọi kênh nếu phát hiện trùng mẫu, sau đó lưu lại."""
    p = Path(json_path)
    if not p.exists() or p.suffix.lower() != ".json":
        return 0
    try:
        data = json.loads(p.read_text(encoding="utf-8", errors="ignore"))
        items = data.get("items", data) if isinstance(data, dict) else data
        if not isinstance(items, list) or not items:
            return 0
        changed = ensure_unique_rich_captions_for_batch(items, batch_topic=batch_topic or p.stem)
        if changed > 0:
            p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        return changed
    except Exception:
        return 0


def _extract_caption_and_hashtags(item, block_title="", block_body="", block_outro="", block_sig=""):
    """
    Chuẩn hóa & tách bạch 100%:
    1. block_caption_desc: Đầy đủ nội dung mô tả của Caption kênh (KHÔNG lấy tiêu đề, KHÔNG lẫn hashtag).
    2. block_hashtags: Đầy đủ toàn bộ #hashtag của kênh.
    3. caption_full_no_title: Ghép chuẩn (Mô tả Caption đầy đủ + Hashtag đầy đủ, tuyệt đối không kèm tiêu đề).
    """
    raw_cap = str(
        item.get("caption")
        or item.get("mo_ta_caption")
        or item.get("noi_dung_caption")
        or item.get("caption_dang_bai")
        or item.get("post_caption")
        or ""
    ).strip()

    # Thu thập đầy đủ #hashtag từ cả caption lẫn trường hashtags/tags riêng (nếu có)
    extra_tags_val = item.get("hashtags") or item.get("tags") or ""
    if isinstance(extra_tags_val, list):
        extra_tags_str = " ".join(
            (x.strip() if str(x).strip().startswith("#") else f"#{str(x).strip()}")
            for x in extra_tags_val
            if str(x).strip()
        )
    else:
        extra_tags_str = str(extra_tags_val).strip()

    found_tags = []
    for t in re.findall(r"#[^\s#.,;!?]+", f"{raw_cap} {extra_tags_str}"):
        if t not in found_tags:
            found_tags.append(t)

    if not found_tags:
        found_tags = [
            "#CoNhanDay",
            "#TrietLyCuocSong",
            "#GiaDinhBinhAn",
            "#SongAnNhien",
            "#ReelsVietNam",
            "#BaiHocCuocSong",
        ]
    block_hashtags = " ".join(found_tags)

    # Tách phần mô tả Caption thuần túy (bỏ các #hashtag ở cuối/trong bài để không bị lặp 2 lần)
    desc_text = re.sub(r"(?:^|\s)#[^\s#]+", " ", raw_cap)
    cleaned_lines = []
    title_norm = simplify_name(block_title) if block_title else ""
    for idx_ln, ln in enumerate(desc_text.splitlines()):
        s_ln = re.sub(r"[ \t]+", " ", ln).strip()
        if not s_ln:
            cleaned_lines.append("")
            continue
        # Loại bỏ dòng đầu nếu vô tình chỉ là tên file .mp4/.png hoặc lặp lại nguyên xi tiêu đề 🔥
        if idx_ln == 0:
            if re.search(r"\.(mp4|png)$", s_ln, flags=re.IGNORECASE):
                continue
            s_no_icon = re.sub(r"^[🔥🎯📌💡✨\s]+", "", s_ln).strip()
            if title_norm and simplify_name(s_no_icon) == title_norm:
                continue
        cleaned_lines.append(s_ln)

    block_caption_desc = "\n".join(cleaned_lines).strip()
    block_caption_desc = re.sub(r"\n{3,}", "\n\n", block_caption_desc).strip()

    # Nếu dữ liệu nguồn chưa có trường caption riêng, tổng hợp mô tả từ nội dung bài (KHÔNG lấy tiêu đề)
    if not block_caption_desc:
        fallback_desc_parts = []
        desc_field = str(item.get("description") or "").strip()
        if desc_field and simplify_name(desc_field) != title_norm:
            fallback_desc_parts.append(desc_field)
        if block_body:
            fallback_desc_parts.append(block_body)
        if block_outro:
            fallback_desc_parts.append(f"💡 {block_outro}")
        if block_sig:
            fallback_desc_parts.append(f"📌 {block_sig}")
        block_caption_desc = "\n\n".join(p for p in fallback_desc_parts if p.strip()).strip()

    caption_full_no_title = "\n\n".join(
        p for p in [block_caption_desc, block_hashtags] if p.strip()
    ).strip()
    return block_caption_desc, block_hashtags, caption_full_no_title


def scan_json_data(target_files):
    """Đọc dữ liệu từ file được chỉ định, bóc tách: tên xuất, prompt, tiêu đề, mô tả caption (không tiêu đề), hashtag đầy đủ."""
    mapping_data = []
    seen_channel_keys = set()
    current_idx = 1

    # Ưu tiên đọc file .json trước file .html để lấy dữ liệu gốc chuẩn nhất và tránh nhân đôi khi quét cả 2
    sorted_files = sorted(
        target_files,
        key=lambda p: (0 if str(p).lower().endswith(".json") else 1, str(p).lower()),
    )

    for filename in sorted_files:
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                raw_text = f.read()
            records = load_records(raw_text)
            if not records:
                records = load_records(html.unescape(raw_text))
            if records:
                ensure_unique_rich_captions_for_batch(records, batch_topic=Path(filename).stem)
            for pos_i, item in enumerate(records, 1):
                prompt = item.get('video_prompt') or item.get('prompt') or ""
                out_name = item.get('out') or item.get('ten_file') or item.get('filename')
                title_str = " ".join(_flat(item.get(k)) for k in TITLE_KEYS if item.get(k)).strip()
                channel_text = " ".join(_flat(item.get(k)) for k in CHANNEL_KEYS if item.get(k)).strip()
                content_text = " ".join(_flat(item.get(k)) for k in CONTENT_KEYS if item.get(k)).strip()

                if not (prompt or title_str or out_name):
                    continue

                # Xác định số thứ tự kênh chuẩn từ tên file out (VD: 01_...) hoặc vị trí trong mảng
                m_ch = re.match(r"^(\d+)", os.path.basename(str(out_name or "")))
                ch_idx = int(m_ch.group(1)) if m_ch else pos_i

                if out_name:
                    base_name = strip_ext(os.path.basename(str(out_name)))
                elif title_str:
                    base_name = f"{ch_idx:02d}_{slugify_name(title_str)}"
                else:
                    base_name = f"{ch_idx:02d}_video-auto"

                dedup_key = f"{ch_idx:02d}_{simplify_name(base_name)}"
                if dedup_key in seen_channel_keys:
                    continue
                seen_channel_keys.add(dedup_key)

                # Bóc tách từng khối nội dung riêng biệt để phục vụ Kéo Thả (Drag & Drop) & Copy từng phần
                raw_title_list = item.get('title') if isinstance(item.get('title'), list) else ([title_str] if title_str else [])
                block_title = " — ".join(str(x).strip() for x in raw_title_list if str(x).strip()) or title_str
                raw_lines = item.get('lines') if isinstance(item.get('lines'), list) else []
                block_body = "\n".join(f"👉 {str(x).strip()}" for x in raw_lines if str(x).strip())
                block_outro = str(item.get('outro') or "").strip()
                block_sig = str(item.get('sig') or "").strip()

                block_caption_desc, block_hashtags, caption_raw = _extract_caption_and_hashtags(
                    item,
                    block_title=block_title,
                    block_body=block_body,
                    block_outro=block_outro,
                    block_sig=block_sig,
                )

                mapping_data.append({
                    "index": ch_idx,
                    "base_name": base_name,
                    "out_simple": simplify_name(base_name),
                    "title_simple": simplify_name(f"{ch_idx:02d}{title_str}"),
                    "mp4_target": f"{base_name}.mp4",
                    "prompt_text": str(prompt),
                    "title_text": title_str,
                    "channel_text": channel_text,
                    "content_text": content_text,
                    "description_text": str(item.get("description") or "").strip(),
                    "caption_raw": caption_raw,
                    "block_caption_desc": block_caption_desc,
                    "block_title": block_title,
                    "block_body": block_body,
                    "block_outro": block_outro,
                    "block_sig": block_sig,
                    "block_hashtags": block_hashtags,
                    "title": raw_title_list,
                    "lines": raw_lines,
                    "outro": block_outro,
                    "sig": block_sig,
                })
                current_idx += 1
        except Exception as e:
            print(f"⚠️ Lỗi khi đọc file {filename}: {e}")
    if not mapping_data:
        return None, "Không đọc được cấu trúc chuẩn từ file đã chọn."
    ensure_unique_rich_captions_for_batch(mapping_data, batch_topic=Path(sorted_files[0]).stem)
    return mapping_data, sorted_files[0]

# --- CÁC HÀM XỬ LÝ FFMPEG (CHẠY NGẦM 100% - KHÔNG CHỚP CỬA SỔ, KHÔNG CHIẾM CHUỘT/BÀN PHÍM) ---
_WIN_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if sys.platform == "win32" else 0

def run_cmd_silent(cmd, **kwargs):
    """Chạy ffmpeg / ffprobe hoàn toàn ngầm, không bật cửa sổ CMD/PowerShell chớp nháy và không nhận phím từ bàn phím."""
    cmd_list = list(cmd)
    if cmd_list and os.path.basename(str(cmd_list[0])).lower().startswith("ffmpeg"):
        if "-nostdin" not in cmd_list:
            cmd_list.insert(1, "-nostdin")
    kwargs.setdefault("stdin", subprocess.DEVNULL)
    if sys.platform == "win32":
        kwargs["creationflags"] = kwargs.get("creationflags", 0) | _WIN_NO_WINDOW
    return subprocess.run(cmd_list, **kwargs)

def ffprobe_json(path: Path):
    cmd = ["ffprobe", "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", str(path)]
    last_err = None
    for attempt in range(3):
        result = run_cmd_silent(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        out_txt = (result.stdout or "").strip()
        if out_txt.startswith("{"):
            try:
                return json.loads(out_txt)
            except Exception as ex:
                last_err = ex
        else:
            last_err = RuntimeError(f"ffprobe trả về rỗng (code={result.returncode})")
        import time as _t
        _t.sleep(0.12 * (attempt + 1))
    raise RuntimeError(f"Không đọc được metadata ffprobe cho {path.name}: {last_err}")

def parse_rate(rate_str, default=25.0):
    try:
        if "/" in str(rate_str):
            n, d = str(rate_str).split("/")
            val = float(n) / float(d)
        else:
            val = float(rate_str)
        return val if val > 0 else default
    except Exception:
        return default

def get_video_info(path: Path):
    info = ffprobe_json(path)
    duration = float(info["format"]["duration"])
    v_stream = next(s for s in info["streams"] if s["codec_type"] == "video")
    width = int(v_stream["width"])
    height = int(v_stream["height"])
    has_audio = any(s["codec_type"] == "audio" for s in info["streams"])
    color_space = (v_stream.get("color_space") or "unknown").lower()
    color_range = (v_stream.get("color_range") or "unknown").lower()
    if str(v_stream.get("pix_fmt", "")).startswith("yuvj"):
        color_range = "pc"
    fps_str = v_stream.get("r_frame_rate") or v_stream.get("avg_frame_rate") or "25/1"
    fps = parse_rate(fps_str)
    if fps > 120 or fps < 5:                       # dữ liệu fps bất thường -> dùng avg
        fps_str = v_stream.get("avg_frame_rate") or "25/1"
        fps = parse_rate(fps_str)
    return duration, width, height, has_audio, fps_str, fps, color_space, color_range

def get_image_size(image_path: Path):
    try:
        info = ffprobe_json(image_path)
        v = next(s for s in info["streams"] if s["codec_type"] == "video")
        w, h = int(v["width"]), int(v["height"])
        return w - (w % 2), h - (h % 2)   # yuv420p cần số chẵn
    except Exception:
        return 1080, 1920


def pick_color_params(color_space, color_range, height):
    """
    Chọn hệ màu NGUỒN một cách tường minh. Nếu video không gắn thẻ màu, ffmpeg tự đoán bt601
    (sai với video HD -> lệch màu nền tới ~40/255 ở vùng bão hoà). Video HD không thẻ => bt709.
    """
    if color_space == "bt709":
        matrix = "bt709"
    elif color_space in ("smpte170m", "bt470bg", "bt470m"):
        matrix = "bt601"
    elif color_space == "smpte240m":
        matrix = "smpte240m"
    elif color_space.startswith("bt2020"):
        matrix = "bt2020"
    else:
        matrix = "bt709" if height >= 720 else "bt601"
    rng = "pc" if color_range in ("pc", "jpeg", "full") else "tv"
    return matrix, rng

# ---------- V10: DÒ ĐIỂM NỐI LOOP ĐẸP NHẤT ----------
def extract_gray_frames(video_path: Path, fps_str: str):
    """Trích toàn bộ khung hình thu nhỏ (xám) để so khớp. Trả về list các bytes."""
    n = ANALYSIS_SIZE
    cmd = ["ffmpeg", "-v", "error", "-i", str(video_path), "-an",
           "-vf", f"fps={fps_str},scale={n}:{n}:flags=area,format=gray",
           "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    result = run_cmd_silent(cmd, capture_output=True)
    raw = result.stdout or b""
    fsize = n * n
    count = len(raw) // fsize
    return [raw[i * fsize:(i + 1) * fsize] for i in range(count)]

def frame_diff(a: bytes, b: bytes):
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)

def motion_velocity_diff(frames, idx_a: int, idx_b: int):
    """Đo độ lệch vận tốc/hướng chuyển động giữa 2 thời điểm để điểm nối loop không bị khựng hay đảo chiều."""
    if idx_a <= 0 or idx_b <= 0 or idx_a >= len(frames) or idx_b >= len(frames):
        return 0.0
    fa0, fa1 = frames[idx_a - 1], frames[idx_a]
    fb0, fb1 = frames[idx_b - 1], frames[idx_b]
    return sum(abs((a1 - a0) - (b1 - b0)) for a0, a1, b0, b1 in zip(fa0, fa1, fb0, fb1)) / len(fa0)

def find_best_loop(frames, fps):
    """
    Tìm (s, e, xf): phát 0..e, sau đó nối sang s..e lặp lại.
    Tại điểm nối, xf khung CUỐI của đoạn trước được hoà với xf khung ĐẦU của đoạn lặp.
    Điểm tốt nhất = hai chuỗi khung này GIỐNG nhau nhất cả về HÌNH ẢNH (78%) lẫn VẬN TỐC CHUYỂN ĐỘNG (22%)
    => hoà xong mượt như lụa, không giật cục, không thấy mờ bóng, nghe/nhìn như một dòng chảy vô tận.
    """
    N = len(frames)
    xf = int(round(CROSSFADE_SEC * fps))
    xf = max(2, min(xf, N // 4))

    s_max = int(N * START_SEARCH_MAX)
    e_min = max(int(N * END_SEARCH_MIN), xf + 2)
    e_max = N - 1
    min_loop = max(int(N * MIN_LOOP_RATIO), 2 * xf + 2)

    cache = {}
    def D(i, j):
        key = (i, j)
        v = cache.get(key)
        if v is None:
            pix_d = frame_diff(frames[i], frames[j])
            mot_d = motion_velocity_diff(frames, i, j)
            v = 0.78 * pix_d + 0.22 * mot_d
            cache[key] = v
        return v

    best = None
    for e in range(e_min, e_max + 1):
        for s in range(0, s_max + 1):
            loop_len = e + 1 - s
            if loop_len < min_loop:
                continue
            # chuỗi đuôi: khung (e-xf+1 .. e)   <->   chuỗi đầu lặp: khung (s .. s+xf-1)
            ghost = 0.0
            for k in range(xf):
                ghost += D(e - xf + 1 + k, s + k)
            ghost /= xf
            cost = ghost + LENGTH_PENALTY * (1.0 - loop_len / N)
            if best is None or cost < best[0]:
                best = (cost, s, e, ghost)
    if best is None:                                   # video quá ngắn -> lặp toàn bộ
        return 0, N - 1, max(2, min(xf, N // 3)), 0.0
    return best[1], best[2], xf, best[3]

def plan_loop(s, e, xf, fps, target):
    """Tính số đoạn cần ghép và các mốc offset xfade (đơn vị giây)."""
    X = xf / fps
    first_len = (e + 1) / fps
    loop_len = (e + 1 - s) / fps
    step = loop_len - X                                # mỗi lần nối thêm được bấy nhiêu giây mới
    n = 1
    total = first_len
    offsets = []
    while total < target + 0.05 and n < 60:
        offsets.append(total - X)                      # xfade bắt đầu trước hết đoạn hiện tại X giây
        total += step
        n += 1
    return n, X, offsets, total


# V15/V16+: SỬA TRIỆT ĐỂ LỖI TIẾNG BỊ CẮT CỤT HOẶC RỖNG MẪU KHI ACROSSFADE.
# Với nguồn âm thanh 48kHz (chuẩn của Veo/Flow), chuẩn hoá fltp + stereo + apad bảo vệ trước/sau atrim
# giúp acrossfade qsin luôn đủ mẫu 100%, âm thanh nối liền êm mượt không bao giờ mất tiếng.
AFIX = "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetnsamples=n=1024:p=0"

def build_loop_graph(n, s, e, xf, fps, offsets, X, fps_str, has_audio, want_video=True, f0=0, wrap=None):
    """Dựng graph: cắt đoạn -> crossfade nối tiếp (giữ nguyên tốc độ gốc) -> V15/V16+: KHÉP KÍN VÒNG LẶP.
    f0 = khung (pha) bắt đầu trong chuỗi đã loop. Clip đầu ra = [hoà(đuôi -> đầu)] + [phần giữa],
    dài đúng TARGET_DURATION; khung cuối nối liền khung đầu (cả tiếng) khi phát lặp."""
    parts = []
    if wrap is None:
        wrap = WRAP_LOOP
    Lf = int(round(TARGET_DURATION * fps))
    t0, tL = f0 / fps, (f0 + Lf) / fps
    t_s, t_e = s / fps, (e + 1) / fps
    # ----- VIDEO -----
    if want_video:
        if n == 1:
            parts.append(f"[0:v]fps={fps_str},trim=start_frame=0:end_frame={e + 1},setpts=PTS-STARTPTS[vraw]")
        else:
            labels = "".join(f"[vs{i}]" for i in range(n))
            parts.append(f"[0:v]fps={fps_str},split={n}{labels}")
            for i in range(n):
                a = 0 if i == 0 else s
                parts.append(f"[vs{i}]trim=start_frame={a}:end_frame={e + 1},setpts=PTS-STARTPTS[vc{i}]")
            prev = "[vc0]"
            for i in range(1, n):
                out = "[vraw]" if i == n - 1 else f"[vx{i}]"
                parts.append(f"{prev}[vc{i}]xfade=transition=fade:duration={X:.6f}:offset={offsets[i - 1]:.6f}{out}")
                prev = out
        if wrap:
            parts.append("[vraw]split=3[vw1][vw2][vw3]")
            parts.append(f"[vw1]trim=start_frame={f0}:end_frame={f0 + xf},setpts=PTS-STARTPTS[vh]")
            parts.append(f"[vw2]trim=start_frame={f0 + xf}:end_frame={f0 + Lf},setpts=PTS-STARTPTS[vm]")
            parts.append(f"[vw3]trim=start_frame={f0 + Lf}:end_frame={f0 + Lf + xf},setpts=PTS-STARTPTS[vt]")
            parts.append(f"[vt][vh]xfade=transition=fade:duration={X:.6f}:offset=0[vb]")
            parts.append("[vb][vm]concat=n=2:v=1:a=0[vloop]")
        else:
            parts.append(f"[vraw]trim=start_frame={f0},setpts=PTS-STARTPTS[vloop]")
    # ----- ÂM THANH (CÓ APAD BẢO VỆ + EQUAL-POWER QSIN CROSSFADE MƯỢT MÀ) -----
    if has_audio:
        parts.append("[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,apad=pad_dur=4.0[ain]")
        if n == 1:
            parts.append(f"[ain]atrim=start=0:end={t_e:.6f},asetpts=PTS-STARTPTS,{AFIX}[araw]")
        else:
            labels = "".join(f"[as{i}]" for i in range(n))
            parts.append(f"[ain]asplit={n}{labels}")
            for i in range(n):
                a = 0.0 if i == 0 else t_s
                parts.append(f"[as{i}]atrim=start={a:.6f}:end={t_e:.6f},asetpts=PTS-STARTPTS,{AFIX}[ac{i}]")
            prev = "[ac0]"
            for i in range(1, n):
                out = "[araw]" if i == n - 1 else f"[ax{i}]"
                parts.append(f"{prev}[ac{i}]acrossfade=d={X:.6f}:c1=qsin:c2=qsin{out}")
                prev = out
        if wrap:
            parts.append("[araw]apad=pad_dur=4.0,asplit=3[aw1][aw2][aw3]")
            parts.append(f"[aw1]atrim=start={t0:.6f}:end={t0 + X:.6f},asetpts=PTS-STARTPTS,{AFIX}[ah]")
            parts.append(f"[aw2]atrim=start={t0 + X:.6f}:end={tL:.6f},asetpts=PTS-STARTPTS,{AFIX}[am]")
            parts.append(f"[aw3]atrim=start={tL:.6f}:end={tL + X:.6f},asetpts=PTS-STARTPTS,{AFIX}[at]")
            parts.append(f"[at][ah]acrossfade=d={X:.6f}:c1=qsin:c2=qsin[ab]")
            parts.append(f"[ab][am]concat=n=2:v=0:a=1,{AFIX}[aloop]")
        else:
            parts.append(f"[araw]apad=pad_dur=4.0,atrim=start={t0:.6f}:end={tL:.6f},asetpts=PTS-STARTPTS,{AFIX}[aloop]")
    return ";".join(parts)

# ---------- V13/V16+: BIẾN THỂ KHI DÙNG LẠI VIDEO (KỂ CẢ KHI CHỈ CÓ 1, 2 VIDEO CHO HÀNG CHỤC ẢNH PNG) ----------
# Lần dùng đầu = nguyên bản. Từ lần 2+: lật ngang / phóng + đổi vùng cắt tỉ lệ vàng (nền vốn đã mờ bokeh nên không lộ).
VARIANTS = [
    {"name": "gốc",                        "flip": False, "zoom": 1.00, "fx": 0.50, "fy": 0.50},
    {"name": "lật ngang",                  "flip": True,  "zoom": 1.00, "fx": 0.50, "fy": 0.50},
    {"name": "phóng 115%",                 "flip": False, "zoom": 1.15, "fx": 0.50, "fy": 0.50},
    {"name": "lật + phóng 115% trái",      "flip": True,  "zoom": 1.15, "fx": 0.20, "fy": 0.30},
    {"name": "phóng 130% phải",            "flip": False, "zoom": 1.30, "fx": 0.80, "fy": 0.70},
    {"name": "lật + phóng 130%",           "flip": True,  "zoom": 1.30, "fx": 0.50, "fy": 0.50},
    {"name": "phóng 110% góc trên",        "flip": False, "zoom": 1.10, "fx": 0.35, "fy": 0.25},
    {"name": "lật + phóng 110% góc dưới",  "flip": True,  "zoom": 1.10, "fx": 0.65, "fy": 0.75},
    {"name": "phóng 122% góc vàng trái",   "flip": False, "zoom": 1.22, "fx": 0.28, "fy": 0.62},
    {"name": "lật + phóng 122% phải",      "flip": True,  "zoom": 1.22, "fx": 0.72, "fy": 0.38},
    {"name": "phóng 128% điểm nhấn trên",  "flip": False, "zoom": 1.28, "fx": 0.60, "fy": 0.22},
    {"name": "lật + phóng 128% góc vàng",  "flip": True,  "zoom": 1.28, "fx": 0.40, "fy": 0.78},
]

def get_variant(k):
    return VARIANTS[k % len(VARIANTS)] if VARIANT_ON_REUSE else VARIANTS[0]

def _even(x):
    x = int(round(x))
    return x if x % 2 == 0 else x + 1

def build_filter(out_w, out_h, loop_graph, hq=True, in_matrix="bt709", in_range="tv", img_scale=1, variant=None, img_fit=None):
    """
    V12 (hq=True) - ghép trong YUV 4:4:4 (xem V12). V13: thêm biến thể nền (lật ngang / phóng + đổi vùng cắt).
    V16+: bổ sung eq=saturation=1.05:contrast=1.02 cho nền bokeh thêm chiều sâu cuốn hút và tuỳ chọn khoá TARGET_FPS siêu mượt.
    """
    v = variant or VARIANTS[0]
    pre = "hflip," if v["flip"] else ""
    vib = "eq=saturation=1.14:contrast=1.04:brightness=0.01," if VIBRANCE_POLISH else ""
    fps_lock = f",fps={TARGET_FPS}" if TARGET_FPS and TARGET_FPS > 0 else ""
    zw, zh = (_even(out_w * v["zoom"]), _even(out_h * v["zoom"])) if v["zoom"] > 1.0 else (out_w, out_h)
    crop = (f"crop={out_w}:{out_h}:(iw-ow)*{v['fx']}:(ih-oh)*{v['fy']}" if v["zoom"] > 1.0
            else f"crop={out_w}:{out_h}")
    if hq:
        bg = (f"[vloop]{pre}{vib}scale=in_color_matrix={in_matrix}:in_range={in_range}:out_range=pc:"
              f"flags=bicubic+accurate_rnd+full_chroma_int,format=gbrp,"
              f"scale=out_color_matrix=bt709:out_range=tv:flags=bicubic+accurate_rnd+full_chroma_int,format=yuv444p,"
              f"scale={zw}:{zh}:force_original_aspect_ratio=increase:flags={SCALE_ALGORITHM},"
              f"{crop}[bg]")
        img = "[1:v]format=rgba"
        if img_fit:
            img += (f",format=gbrap,premultiply=inplace=1,scale={img_fit[0]}:{img_fit[1]}:flags=lanczos+accurate_rnd,"
                    "unpremultiply=inplace=1,format=rgba")
        elif img_scale > 1:
            img += f",scale=iw*{img_scale}:ih*{img_scale}:flags=neighbor"
        img += (",scale=in_range=pc:out_color_matrix=bt709:out_range=tv:"
                "flags=lanczos+accurate_rnd+full_chroma_int,format=yuva444p[img]")
        tail = (bg + ";" + img + ";"
                "[bg][img]overlay=0:0:format=yuv444,"
                f"scale=flags=lanczos+accurate_rnd{fps_lock},format=yuv420p[vout]")
    else:
        bg = (f"[vloop]{pre}{vib}scale={zw}:{zh}:force_original_aspect_ratio=increase:flags={SCALE_ALGORITHM},{crop}")
        img = "[1:v]format=rgba"
        if img_fit:
            img += (f",format=gbrap,premultiply=inplace=1,scale={img_fit[0]}:{img_fit[1]}:flags=lanczos,"
                    "unpremultiply=inplace=1,format=rgba")
        elif img_scale > 1:
            img += f",scale=iw*{img_scale}:ih*{img_scale}:flags=neighbor"
        tail = bg + "[v1];" + img + f"[img];[v1][img]overlay=0:0:shortest=1{fps_lock}[vout]"
    return loop_graph + ";" + tail

# ---------- V12: CHỌN BỘ MÃ HOÁ (CPU / GPU) ----------
_GPU_STATE = {"checked": False, "ok": False}

def gpu_available(out_w, out_h):
    """Thử mã hoá 0,2 giây bằng NVENC đúng kích thước thật. Chỉ thử 1 lần cho cả phiên chạy."""
    if _GPU_STATE["checked"]:
        return _GPU_STATE["ok"]
    _GPU_STATE["checked"] = True
    if ENCODER not in ("gpu", "auto"):
        return False
    cmd = ["ffmpeg", "-v", "error", "-f", "lavfi", "-i", f"color=c=black:s={out_w}x{out_h}:r=30:d=0.2",
           "-pix_fmt", "yuv420p"] + GPU_ARGS + ["-f", "null", "-"]
    try:
        ok = run_cmd_silent(cmd, capture_output=True, text=True, timeout=60).returncode == 0
    except Exception:
        ok = False
    _GPU_STATE["ok"] = ok
    print(f"   🎮 Card NVIDIA (NVENC): {'SẴN SÀNG - sẽ mã hoá bằng GPU' if ok else 'không dùng được - chuyển sang CPU'}")
    return ok

def encoder_args(kind):
    if kind == "gpu":
        return list(GPU_ARGS)
    return ["-c:v", "libx264", "-preset", VIDEO_PRESET, "-crf", str(VIDEO_CRF),
            "-maxrate", VIDEO_MAXRATE, "-bufsize", VIDEO_BUFSIZE,
            "-x264-params", X264_PARAMS, "-profile:v", "high", "-level:v", "4.1"]

def verify_output(path: Path, exp_w, exp_h, exp_dur, exp_audio):
    """Kiểm tra lại file đã render: đúng khung, đúng thời lượng, có/không có tiếng."""
    problems = []
    try:
        info = ffprobe_json(path)
        v = next((s for s in info["streams"] if s["codec_type"] == "video"), None)
        if not v:
            return ["không có luồng video"]
        if int(v["width"]) != exp_w or int(v["height"]) != exp_h:
            problems.append(f"sai khung {v['width']}x{v['height']} (cần {exp_w}x{exp_h})")
        dur = float(info["format"]["duration"])
        if abs(dur - exp_dur) > 0.45:
            problems.append(f"sai thời lượng {dur:.2f}s (cần {exp_dur:.0f}s)")
        if exp_audio and not any(s["codec_type"] == "audio" for s in info["streams"]):
            problems.append("mất tiếng")
    except Exception as ex:
        problems.append(f"không đọc được file ({ex})")
    return problems


# ---------- V13: PHÂN TÍCH 1 LẦN / VIDEO, DÙNG LẠI CHO MỌI ẢNH ----------
_ANALYSIS = {}        # str(video_path) -> kết quả phân tích loop + thông tin video
AUDIO_CACHE_DIR = None
_AUDIO_CACHE = {}

def _seq_src_index(t, s, e, xf):
    """V15: khung NGUỒN (gần đúng) tại khung thứ t của chuỗi đã loop (đoạn 0 chạy 0..e, các đoạn sau chạy s..e, hoà xf khung)."""
    first_start = e + 1 - xf
    if t < first_start:
        return t
    step_f = max(1, e + 1 - s - xf)
    i0 = (t - first_start) // step_f
    return s + (t - (first_start + i0 * step_f))

def wrap_ghost(A, f0):
    """V15: độ lệch (0..255) giữa X giây ĐUÔI (sau điểm cắt) và X giây ĐẦU của clip -> càng nhỏ càng ít mờ bóng khi khép vòng."""
    frames, xf, fps = A["frames"], A["xf"], A["fps"]
    Lf = int(round(TARGET_DURATION * fps))
    if not frames or xf <= 0:
        return 0.0
    tot, cnt = 0.0, 0
    for k in range(xf):
        if A["cut"]:
            ti, hi = f0 + Lf + k, f0 + k
        else:
            ti, hi = _seq_src_index(f0 + Lf + k, A["s"], A["e"], xf), _seq_src_index(f0 + k, A["s"], A["e"], xf)
        if 0 <= ti < len(frames) and 0 <= hi < len(frames):
            tot += frame_diff(frames[ti], frames[hi])
            cnt += 1
    return tot / cnt if cnt else 0.0

def find_best_phase(frames, fps, s, e, xf):
    """V15: chọn khung bắt đầu P (trong đoạn đầu, chưa hoà) sao cho đuôi (P+TARGET_DURATION ..) giống đầu (P ..) nhất."""
    Lf = int(round(TARGET_DURATION * fps))
    p_max = max(0, e + 1 - 2 * xf - 1)
    best = None
    for P in range(0, p_max + 1):
        g = 0.0
        for k in range(xf):
            ti = _seq_src_index(P + Lf + k, s, e, xf)
            hi = P + k
            if 0 <= ti < len(frames) and 0 <= hi < len(frames):
                g += frame_diff(frames[ti], frames[hi])
        g /= xf
        cost = g + 0.02 * P                    # chênh nhỏ thì ưu tiên bắt đầu sớm (đỡ dài)
        if best is None or cost < best[0]:
            best = (cost, P, g)
    return (best[1], best[2]) if best else (0, 0.0)

def analyse_video(video_path: Path):
    key = str(video_path)
    if key in _ANALYSIS:
        return _ANALYSIS[key]
    duration, width, height, has_audio, fps_str, fps, c_space, c_range = get_video_info(video_path)
    frames = extract_gray_frames(video_path, fps_str)
    N = len(frames)
    ghost, P = 0.0, 0
    xf_wrap = max(2, int(round(CROSSFADE_SEC * fps)))
    Lf = int(round(TARGET_DURATION * fps))
    wrap = bool(WRAP_LOOP) and N >= 8
    if N < 8:
        cut = True
    elif wrap:
        cut = N >= Lf + xf_wrap + 2                    # đủ dài để lấy TARGET_DURATION + phần đuôi nối về đầu
    else:
        cut = duration >= TARGET_DURATION - 0.05
    if cut:
        s, e, xf = 0, max(N - 1, 0), (xf_wrap if wrap else 2)
        n, X, offsets, total = 1, (xf / fps if wrap else 0.0), [], duration
        mode = "cắt nguyên bản" + (" + khép vòng" if wrap else "")
    else:
        s, e, xf, ghost = find_best_loop(frames, fps)
        if wrap:
            P, wg = find_best_phase(frames, fps, s, e, xf)
            target = (P + Lf + xf) / fps + 0.1
        else:
            target = TARGET_DURATION
        n, X, offsets, total = plan_loop(s, e, xf, fps, target)
        mode = (f"loop {n} đoạn | nối tại {s / fps:.2f}s↔{(e + 1) / fps:.2f}s | "
                f"độ lệch điểm nối {ghost:.1f}/255")
        if wrap:
            mode += f" | bắt đầu từ {P / fps:.2f}s"
    res = dict(duration=duration, height=height, has_audio=has_audio, fps_str=fps_str, fps=fps,
               c_space=c_space, c_range=c_range, N=N, s=s, e=e, xf=xf, n=n, X=X, offsets=offsets,
               total=total, mode=mode, ghost=ghost, cut=cut, wrap=wrap, P=P, frames=frames)
    _ANALYSIS[key] = res
    return res

def _audio_for(video_path, A, f0):
    """Dựng tiếng nền Seamless Loop 1 lần cho mỗi (video, kế hoạch loop, đoạn cắt) rồi dùng lại cho mọi ảnh.
    Có 2 lớp bảo vệ: (1) acrossfade qsin khép vòng + apad, (2) dự phòng acrossfade qsin đa đoạn nếu nguồn lệch mốc."""
    global AUDIO_CACHE_DIR
    key = (str(video_path), A["n"], A["s"], A["e"], A["xf"], f0, A["wrap"], TARGET_DURATION)
    if key in _AUDIO_CACHE and _AUDIO_CACHE[key] is not None and Path(_AUDIO_CACHE[key]).exists():
        return _AUDIO_CACHE[key]
    if AUDIO_CACHE_DIR is None:
        AUDIO_CACHE_DIR = Path(video_path).parent / OUTPUT_SUBDIR / "_tmp_audio"
    AUDIO_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    tag = hashlib.md5(repr(key).encode("utf-8")).hexdigest()[:12]
    audio_tmp = AUDIO_CACHE_DIR / f"a_{tag}.m4a"
    r = None
    if A.get("has_audio"):
        a_graph = build_loop_graph(A["n"], A["s"], A["e"], A["xf"], A["fps"], A["offsets"], A["X"],
                                   A["fps_str"], True, want_video=False, f0=f0, wrap=A["wrap"])
        a_cmd = ["ffmpeg", "-y", "-i", str(video_path), "-filter_complex", a_graph, "-map", "[aloop]",
                 "-t", str(TARGET_DURATION), "-c:a", "aac", "-b:a", "192k", str(audio_tmp)]
        r = run_cmd_silent(a_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if not (r.returncode == 0 and audio_tmp.exists() and audio_tmp.stat().st_size >= 1024):
            # Lớp 2: Dự phòng âm thanh Seamless Loop mượt mà (qsin crossfade giữa các đoạn + soft fade đầu/cuối)
            dur_src = max(1.5, float(A.get("duration") or 8.0) - 0.15)
            xf_fb = min(1.2, max(0.3, dur_src * 0.18))
            n_fb = max(2, int(math.ceil((TARGET_DURATION + xf_fb * 2) / max(1.0, dur_src - xf_fb))) + 1)
            fb_parts = [
                f"[0:a]aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,"
                f"apad=pad_dur=2.0,atrim=0:{dur_src:.4f},asetpts=PTS-STARTPTS,{AFIX}[abase]"
            ]
            labels_fb = "".join(f"[afb{i}]" for i in range(n_fb))
            fb_parts.append(f"[abase]asplit={n_fb}{labels_fb}")
            prev_fb = "[afb0]"
            for i in range(1, n_fb):
                out_fb = "[aloop_raw]" if i == n_fb - 1 else f"[axfb{i}]"
                fb_parts.append(f"{prev_fb}[afb{i}]acrossfade=d={xf_fb:.4f}:c1=qsin:c2=qsin{out_fb}")
                prev_fb = out_fb
            fb_parts.append(
                f"[aloop_raw]apad=pad_dur=2.0,atrim=0:{TARGET_DURATION:.4f},asetpts=PTS-STARTPTS,"
                f"afade=t=in:st=0:d=0.25,afade=t=out:st={max(0.5, TARGET_DURATION - 0.35):.4f}:d=0.35[aloop]"
            )
            fb_cmd = ["ffmpeg", "-y", "-i", str(video_path), "-filter_complex", ";".join(fb_parts), "-map", "[aloop]",
                      "-t", str(TARGET_DURATION), "-c:a", "aac", "-b:a", "192k", str(audio_tmp)]
            r = run_cmd_silent(fb_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

    if not (r is not None and r.returncode == 0 and audio_tmp.exists() and audio_tmp.stat().st_size >= 512):
        # Lớp 3: Tổng hợp âm thanh Zen Ambient Hoà Âm Ấm Áp (dành cho các video Google Flow không có luồng tiếng)
        zen_expr = (
            "0.032*sin(2*PI*174*t)+0.026*sin(2*PI*261.63*t)+"
            "0.020*sin(2*PI*329.63*t)+0.014*sin(2*PI*392.00*t)+0.008*sin(2*PI*523.25*t)"
        )
        zen_filter = (
            f"aevalsrc='{zen_expr}|{zen_expr}':s=48000:d={TARGET_DURATION:.4f},"
            f"lowpass=f=1200,afade=t=in:st=0:d=0.6,afade=t=out:st={max(0.6, TARGET_DURATION - 0.8):.4f}:d=0.8[aloop]"
        )
        zen_cmd = [
            "ffmpeg", "-y", "-f", "lavfi", "-i", f"anullsrc=r=48000:cl=stereo:d={TARGET_DURATION:.4f}",
            "-filter_complex", zen_filter, "-map", "[aloop]",
            "-t", str(TARGET_DURATION), "-c:a", "aac", "-b:a", "192k", str(audio_tmp)
        ]
        r = run_cmd_silent(zen_cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")

    out = audio_tmp if (r is not None and r.returncode == 0 and audio_tmp.exists() and audio_tmp.stat().st_size >= 512) else None
    _AUDIO_CACHE[key] = out
    return out

def read_comment_tag(path: Path):
    try:
        info = ffprobe_json(path)
        return (info.get("format", {}).get("tags", {}) or {}).get("comment", "")
    except Exception:
        return ""


# ---------- V18+: CÔNG NGHỆ TÁCH 3 LỚP V51 + HỘP NHẢY COSINE EASING (V3) ----------
import atexit
import base64
import hashlib
import math
import socket
import struct
import tempfile
import time
import urllib.request


class _MiniCdpClient:
    """Minimal RFC 6455 WebSocket client over stdlib socket for Chrome/Edge CDP."""
    def __init__(self, ws_url: str):
        assert ws_url.startswith("ws://")
        rest = ws_url[5:]
        host_port, path = rest.split("/", 1)
        path = "/" + path
        host, port_s = host_port.split(":")
        self.sock = socket.create_connection((host, int(port_s)), timeout=30)
        key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\n"
            f"Host: {host_port}\r\n"
            f"Upgrade: websocket\r\n"
            f"Connection: Upgrade\r\n"
            f"Sec-WebSocket-Key: {key}\r\n"
            f"Sec-WebSocket-Version: 13\r\n\r\n"
        )
        self.sock.sendall(req.encode("ascii"))
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = self.sock.recv(4096)
            if not chunk:
                raise RuntimeError("CDP handshake failed")
            buf += chunk
        self._extra = buf.split(b"\r\n\r\n", 1)[1]
        self._msg_id = 0

    def _recv_exact(self, n: int) -> bytes:
        out = bytearray()
        if self._extra:
            take = min(n, len(self._extra))
            out.extend(self._extra[:take])
            self._extra = self._extra[take:]
        while len(out) < n:
            chunk = self.sock.recv(n - len(out))
            if not chunk:
                raise RuntimeError("CDP socket closed")
            out.extend(chunk)
        return bytes(out)

    def _send_text(self, text: str):
        payload = text.encode("utf-8")
        mask = os.urandom(4)
        header = bytearray([0x81])
        L = len(payload)
        if L < 126:
            header.append(0x80 | L)
        elif L < 65536:
            header.append(0x80 | 126)
            header.extend(struct.pack("!H", L))
        else:
            header.append(0x80 | 127)
            header.extend(struct.pack("!Q", L))
        header.extend(mask)
        masked = bytes(b ^ mask[i % 4] for i, b in enumerate(payload))
        self.sock.sendall(bytes(header) + masked)

    def _recv_msg(self) -> str:
        chunks = []
        while True:
            b1, b2 = self._recv_exact(2)
            fin = (b1 & 0x80) != 0
            opcode = b1 & 0x0F
            masked = (b2 & 0x80) != 0
            L = b2 & 0x7F
            if L == 126:
                L = struct.unpack("!H", self._recv_exact(2))[0]
            elif L == 127:
                L = struct.unpack("!Q", self._recv_exact(8))[0]
            mask = self._recv_exact(4) if masked else b""
            data = self._recv_exact(L)
            if masked:
                data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
            if opcode == 0x8:
                raise RuntimeError("CDP WebSocket closed")
            if opcode == 0x9:  # ping -> pong
                continue
            if opcode == 0xA:  # pong
                continue
            chunks.append(data)
            if fin:
                return b"".join(chunks).decode("utf-8", errors="replace")

    def call(self, method: str, params: dict = None):
        self._msg_id += 1
        mid = self._msg_id
        self._send_text(json.dumps({"id": mid, "method": method, "params": params or {}}))
        while True:
            raw = self._recv_msg()
            msg = json.loads(raw)
            if msg.get("id") == mid:
                if "error" in msg:
                    raise RuntimeError(f"CDP error: {msg['error']}")
                return msg.get("result", {})

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


class _V51CdpRenderer:
    """Singleton headless Chrome/Edge renderer for V51 2-layer PNG separation."""
    def __init__(self):
        self.proc = None
        self.cdp = None
        self.tmp_dir = None
        self.html_path = None

    def _find_browser(self):
        cands = [
            r"C:\Program Files\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
            r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        ]
        for c in cands:
            if os.path.isfile(c):
                return c
        return None

    def _find_v51_html(self, batch_dir: Path):
        here = Path(__file__).resolve().parent
        cands = [
            here / "05_Cong-cu-chu-man-hinh-V51-SoThuTuDuoiAnh.html",
            here / "1119_Cong_Cu_Chu_Man_Hinh_V51_V20.html",
            here.parent / "05_Cong-cu-chu-man-hinh-V51-SoThuTuDuoiAnh.html",
            batch_dir / "05_Cong-cu-chu-man-hinh-V51-SoThuTuDuoiAnh.html",
        ]
        for p in cands:
            if p.is_file():
                return p
        return None

    def ensure_ready(self, batch_dir: Path) -> bool:
        if self.cdp is not None:
            return True
        browser = self._find_browser()
        html = self._find_v51_html(batch_dir)
        if not browser or not html:
            return False
        self.html_path = html
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()

        self.tmp_dir = tempfile.mkdtemp(prefix="v51_cdp_")
        url = html.resolve().as_uri()
        cmd = [
            browser,
            "--headless=new",
            "--disable-gpu",
            "--no-first-run",
            "--no-default-browser-check",
            f"--remote-debugging-port={port}",
            f"--user-data-dir={self.tmp_dir}",
            url,
        ]
        self.proc = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        deadline = time.time() + 15.0
        ws_url = None
        while time.time() < deadline:
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1.0) as resp:
                    tabs = json.loads(resp.read().decode("utf-8"))
                    for t in tabs:
                        if t.get("type") == "page" and t.get("webSocketDebuggerUrl"):
                            ws_url = t["webSocketDebuggerUrl"]
                            break
                if ws_url:
                    break
            except Exception:
                time.sleep(0.2)
        if not ws_url:
            self.shutdown()
            return False
        self.cdp = _MiniCdpClient(ws_url)
        # Wait for renderV51Layers & fonts
        self.cdp.call("Runtime.evaluate", {
            "expression": "(async () => { while (typeof window.renderV51Layers !== 'function') await new Promise(r => setTimeout(r, 50)); await document.fonts.ready; return true; })()",
            "awaitPromise": True,
            "returnByValue": True,
        })
        return True

    def render_layers(self, item: dict, opts: dict, batch_dir: Path):
        if not self.ensure_ready(batch_dir):
            return None
        js = f"JSON.stringify(window.renderV51Layers({json.dumps(item, ensure_ascii=False)}, {json.dumps(opts, ensure_ascii=False)}))"
        res = self.cdp.call("Runtime.evaluate", {"expression": js, "returnByValue": True})
        val = res.get("result", {}).get("value")
        if not val:
            return None
        return json.loads(val)

    def shutdown(self):
        if self.cdp:
            self.cdp.close()
            self.cdp = None
        if self.proc:
            try:
                self.proc.terminate()
                self.proc.wait(timeout=3)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass
            self.proc = None
        if self.tmp_dir:
            try:
                shutil.rmtree(self.tmp_dir, ignore_errors=True)
            except Exception:
                pass
            self.tmp_dir = None


_CDP_RENDERER = _V51CdpRenderer()
atexit.register(_CDP_RENDERER.shutdown)


def _find_item_and_config_for_png(png_path: Path):
    """Tìm item JSON + cai_dat + bang_mau tương ứng với file PNG trong thư mục lô."""
    folder = png_path.parent
    candidates = sorted(folder.glob("*.json"))
    for jf in candidates:
        if jf.name.startswith(("AI_", "ai_", "credentials", "token", ".")):
            continue
        try:
            with open(jf, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict):
                items = data.get("items", [])
                cai_dat = data.get("cai_dat") or {}
                bang_mau = data.get("bang_mau") or {}
            elif isinstance(data, list):
                items = data
                cai_dat = {}
                bang_mau = {}
            else:
                continue
            for it in items:
                out_name = it.get("out", "")
                if out_name == png_path.name or (out_name and png_path.name in out_name):
                    return it, cai_dat, bang_mau
            m = re.match(r"^(\d+)_", png_path.name)
            if m:
                idx = int(m.group(1)) - 1
                if 0 <= idx < len(items):
                    return items[idx], cai_dat, bang_mau
        except Exception:
            pass
    return None, {}, {}


def get_or_render_v51_layers(png_path: Path):
    """Lấy hoặc render & cache 2 lớp PNG tách rời (glass + body) và tọa độ chính xác từ V51."""
    cache_dir = png_path.parent / "_layers_cache"
    glass_p = cache_dir / f"{png_path.stem}_glass.png"
    body_p = cache_dir / f"{png_path.stem}_body.png"
    meta_p = cache_dir / f"{png_path.stem}_meta.json"
    if glass_p.is_file() and body_p.is_file() and meta_p.is_file():
        try:
            with open(meta_p, "r", encoding="utf-8") as f:
                layout = json.load(f)
            return Image.open(glass_p).convert("RGBA"), Image.open(body_p).convert("RGBA"), layout
        except Exception:
            pass

    item, cai_dat, bang_mau = _find_item_and_config_for_png(png_path)
    if not item:
        return None
    opts = {"xuat_mode": "1080", "cai_dat": cai_dat, "bang_mau": bang_mau}
    res = _CDP_RENDERER.render_layers(item, opts, png_path.parent)
    if not res or "glassPng" not in res or "bodyPng" not in res:
        return None

    cache_dir.mkdir(parents=True, exist_ok=True)
    glass_b = base64.b64decode(res["glassPng"].split(",", 1)[1])
    body_b = base64.b64decode(res["bodyPng"].split(",", 1)[1])
    glass_p.write_bytes(glass_b)
    body_p.write_bytes(body_b)
    meta_p.write_text(json.dumps(res["layout"], ensure_ascii=False, indent=2), encoding="utf-8")
    return Image.open(glass_p).convert("RGBA"), Image.open(body_p).convert("RGBA"), res["layout"]

def detect_lines_segments(png_path: Path):
    """Tự động phát hiện chính xác vùng (y_top, y_bot) của từng dòng chữ số (1, 2, 3...)."""
    exp_n = None
    folder = png_path.parent
    for jf in folder.glob("*.json"):
        if jf.name.startswith(("AI_", "ai_", "credentials", "token", ".")):
            continue
        try:
            with open(jf, "r", encoding="utf-8") as f:
                data = json.load(f)
                items = data.get("items", []) if isinstance(data, dict) else (data if isinstance(data, list) else [])
                for it in items:
                    if it.get("out") == png_path.name or png_path.name in it.get("out", ""):
                        exp_n = len(it.get("lines", []))
                        break
        except Exception:
            pass
        if exp_n:
            break

    if not exp_n:
        m = re.search(r"^\d+_(\d+)-", png_path.name)
        if m:
            exp_n = int(m.group(1))

    img = Image.open(png_path).convert("RGBA")
    w, h = img.size
    sx, sy = w / 1080.0, h / 1920.0
    arr = np.array(img)

    y_min = max(0, int(550 * sy))
    y_max = min(h, int(1450 * sy))
    x0, x1 = max(0, int(80 * sx)), min(w, int(1000 * sx))
    nx1 = min(w, int(200 * sx))

    sub = arr[y_min:y_max, x0:x1]
    bright = (sub[:, :, 3] > 180) & (sub[:, :, :3].max(axis=2) > 130)
    rc = bright.sum(axis=1)

    num_sub = arr[y_min:y_max, x0:nx1]
    num_bright = (num_sub[:, :, 3] > 180) & (num_sub[:, :, :3].max(axis=2) > 130)
    nc = num_bright.sum(axis=1)

    thresh = max(6, int(10 * sx))
    min_h = max(10, int(15 * sy))
    min_num = max(4, int(5 * sx))

    in_seg = False
    y0 = 0
    segs = []
    for i in range(len(rc)):
        if rc[i] > thresh and not in_seg:
            in_seg = True
            y0 = i
        elif rc[i] <= thresh and in_seg:
            in_seg = False
            if (i - y0) >= min_h and nc[y0:i].max() > min_num:
                segs.append((y_min + y0, y_min + i - 1))
    if in_seg and (len(rc) - y0) >= min_h and nc[y0:].max() > min_num:
        segs.append((y_min + y0, y_min + len(rc) - 1))

    if exp_n and len(segs) > exp_n:
        best_sub = None
        best_score = 1e12
        for start_idx in range(len(segs) - exp_n + 1):
            sub_s = segs[start_idx:start_idx + exp_n]
            cs = [(a + b) / 2.0 for a, b in sub_s]
            hs = [b - a + 1 for a, b in sub_s]
            diffs = np.diff(cs)
            score = float(np.var(diffs)) + 2.0 * float(np.var(hs)) + sum(max(0.0, hh - 85.0 * sy) ** 2 for hh in hs)
            if score < best_score:
                best_score = score
                best_sub = sub_s
        if best_sub is not None:
            segs = best_sub
    return segs


def detect_lines_y_perfect(png_path: Path):
    """Tự động phát hiện tọa độ Y tâm các dòng chữ số (1, 2, 3...) theo lưới chữ chuẩn xác."""
    segs = detect_lines_segments(png_path)
    if not segs:
        return []
    raw_centers = np.array([(a + b) / 2.0 for a, b in segs], dtype=np.float64)
    if len(raw_centers) >= 3:
        slope, intercept = np.polyfit(np.arange(len(raw_centers)), raw_centers, 1)
        return [int(round(intercept + slope * k)) for k in range(len(raw_centers))]
    return [int(round(c)) for c in raw_centers]


def _generate_jumping_box_3layer(png_path: Path, out_mov_path: Path, duration: float, fps: int) -> bool:
    """
    Công nghệ Tách 3 lớp (Layer Separation) + Tọa độ chính xác V51 + Cosine Easing:
    - Lớp dưới: Kính & Tiêu đề (title_and_glass.png)
    - Lớp giữa: Thanh chữ nhật vàng Highlight Pill (trượt mượt Cosine Easing 0.32s)
    - Lớp trên: 6 dòng chữ thân bài sắc nét (Dim 40% -> Bright 100% trong 0.35s) + Outro + Chữ ký
    """
    layers = get_or_render_v51_layers(png_path)
    if not layers:
        return False
    glass_img, body_img, layout = layers
    N = int(layout.get("nLines", 0))
    if N < 2:
        return False

    ref_img = Image.open(png_path)
    w, h = ref_img.size
    ref_img.close()
    if glass_img.size != (w, h):
        glass_img = glass_img.resize((w, h), Image.LANCZOS)
    if body_img.size != (w, h):
        body_img = body_img.resize((w, h), Image.LANCZOS)

    sx, sy = w / 1080.0, h / 1920.0
    bf = float(layout["bf"]) * sy
    row_step = float(layout["rowStep"]) * sy
    y_body_start = float(layout["yBodyStart"]) * sy
    y_outro = float(layout["yOutro"]) * sy
    glass_x = float(layout["glassX"]) * sx
    glass_w = float(layout["glassW"]) * sx

    # Cắt body_img thành N dải ngang ứng với N dòng + dải outro/sig
    body_arr = np.array(body_img)
    cuts = [max(0, int(round(y_body_start - bf * 0.4)))]
    for i in range(N - 1):
        yi = y_body_start + i * row_step
        cuts.append(int(round(yi + (bf + row_step) / 2.0)))
    last_y = y_body_start + (N - 1) * row_step
    outro_cut = int(round(min((last_y + bf + y_outro) / 2.0, y_outro - 4.0 * sy)))
    cuts.append(outro_cut)

    line_strips = []
    for i in range(N):
        y0, y1 = cuts[i], cuts[i + 1]
        strip = body_arr[y0:y1, :, :].copy()
        rgb = strip[:, :, :3]
        alpha_f = strip[:, :, 3].astype(np.float32)
        line_strips.append((y0, y1, rgb, alpha_f))
    outro_img = Image.fromarray(body_arr[outro_cut:h, :, :]) if outro_cut < h else None

    # Thiết kế Thanh chữ nhật dẫn mắt (Highlight Pill): mở rộng lên trên để ôm trọn dấu tiếng Việt & emoji
    pill_w = int(round(glass_w * 0.944))
    pill_x = int(round(glass_x + (glass_w - pill_w) / 2.0))
    pill_h = max(32, int(round(min(bf * 1.62, row_step * 0.99))))
    radius = max(8, int(round(18 * sy)))
    border_w = max(2, int(round(2 * sx)))

    pill_img = Image.new("RGBA", (pill_w, pill_h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(pill_img)
    draw.rounded_rectangle(
        (0, 0, pill_w - 1, pill_h - 1),
        radius=radius,
        fill=(255, 210, 0, 42),
        outline=(255, 210, 0, 115),
        width=border_w,
    )
    bar_x0 = max(6, int(round(10 * sx)))
    bar_x1 = bar_x0 + max(4, int(round(8 * sx)))
    bar_pad_y = max(6, int(round(11 * sy)))
    draw.rounded_rectangle(
        (bar_x0, bar_pad_y, bar_x1, pill_h - bar_pad_y),
        radius=max(3, int(round(4 * sx))),
        fill=(255, 210, 0, 235),
    )

    # Mốc thời gian nhảy dòng (line_cues)
    cue_start = 0.5
    cue_end = max(cue_start + 1.5, duration - 3.5)
    step_dur = (cue_end - cue_start) / N
    cues = [cue_start + i * step_dur for i in range(N)]
    TOTAL_FRAMES = int(fps * duration)

    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo",
        "-vcodec", "rawvideo",
        "-s", f"{w}x{h}",
        "-pix_fmt", "rgba",
        "-r", str(fps),
        "-i", "pipe:0",
        "-c:v", "qtrle",
        str(out_mov_path),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    for f in range(TOTAL_FRAMES):
        t = f / fps
        frame = glass_img.copy()

        # 1. Nội suy trượt mượt Cosine Easing (0.32s)
        active_idx = 0.0
        for i in range(1, N):
            if t >= cues[i]:
                p = min(1.0, max(0.0, (t - cues[i]) / 0.32))
                trans = (1.0 - math.cos(math.pi * p)) / 2.0
                active_idx = (i - 1) + trans

        pill_alpha = 1.0
        if t < cues[0]:
            pill_alpha = max(0.0, min(1.0, (t - 0.2) / max(0.1, cues[0] - 0.2)))
        elif t >= cue_end:
            pill_alpha = max(0.0, 1.0 - (t - cue_end) / 0.35)

        if pill_alpha > 0.01:
            y_center = y_body_start + active_idx * row_step + bf * 0.37
            pill_y = int(round(y_center - pill_h / 2.0))
            if pill_alpha >= 0.99:
                frame.alpha_composite(pill_img, (pill_x, pill_y))
            else:
                p_tmp = pill_img.copy()
                r, g, b_ch, a_ch = p_tmp.split()
                a_ch = a_ch.point(lambda p_val: int(p_val * pill_alpha))
                p_tmp.putalpha(a_ch)
                frame.alpha_composite(p_tmp, (pill_x, pill_y))

        # 2. Ghép 6 dòng chữ sắc nét lên trên cùng (Dim 40% -> Bright 100% trong 0.35s)
        for i, (y0, y1, rgb, alpha_f) in enumerate(line_strips):
            if y1 <= y0:
                continue
            a = 0.40
            if t >= cues[i]:
                p = min(1.0, (t - cues[i]) / 0.35)
                a = 0.40 + 0.60 * p
            if a >= 0.999:
                a_u8 = alpha_f.astype(np.uint8)
            else:
                a_u8 = (alpha_f * a).astype(np.uint8)
            strip_rgba = np.dstack([rgb, a_u8])
            frame.alpha_composite(Image.fromarray(strip_rgba, mode="RGBA"), (0, y0))

        # 3. Outro + Chữ ký luôn sáng rõ
        if outro_img is not None:
            frame.alpha_composite(outro_img, (0, outro_cut))

        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    proc.wait()
    return proc.returncode == 0


def generate_jumping_box_overlay(png_path: Path, out_mov_path: Path, duration: float = 18.0, fps: int = 30) -> bool:
    """
    Tạo video trong suốt .mov (codec qtrle) chứa hiệu ứng Hộp Chữ Nhật Nhảy Từng Dòng:
    Ưu tiên dùng công nghệ Tách 3 lớp V51 + Cosine Easing chính xác tuyệt đối;
    chỉ fallback về quét pixel nếu không tìm thấy dữ liệu JSON V51.
    """
    if not PIL_AVAILABLE:
        return False
    try:
        if _generate_jumping_box_3layer(png_path, out_mov_path, duration, fps):
            return True
    except Exception as ex:
        print(f"   ⚠️ Fallback quét pixel (lý do 3-layer: {ex})", flush=True)
    try:
        segs = detect_lines_segments(png_path)
        if not segs or len(segs) < 2:
            return False
        N = len(segs)
        base_img = Image.open(png_path).convert("RGBA")
        w, h = base_img.size
        sx, sy = w / 1080.0, h / 1920.0

        raw_centers = np.array([(a + b) / 2.0 for a, b in segs], dtype=np.float64)
        if N >= 3:
            slope, intercept = np.polyfit(np.arange(N), raw_centers, 1)
            lines_y = [int(round(intercept + slope * k)) for k in range(N)]
            avg_pitch = float(slope)
        else:
            lines_y = [int(round(c)) for c in raw_centers]
            avg_pitch = float(np.mean(np.diff(lines_y))) if N > 1 else 85.0 * sy

        # Chiều cao hộp: phía trên bằng mép dưới dòng trên, phía dưới bằng mép trên dòng dưới
        if N >= 3:
            spans = [segs[k + 1][0] - segs[k - 1][1] for k in range(1, N - 1)]
            box_h = int(round(np.percentile(spans, 25)))
            box_h = max(int(avg_pitch * 0.90), min(int(avg_pitch * 1.40), box_h))
        else:
            box_h = int(round(avg_pitch * 1.05))

        box_w = int(round(960 * sx))
        box_x = int(round(60 * sx))
        radius = max(8, int(round(16 * sy)))
        border_w = max(2, int(round(2 * sx)))

        box = Image.new("RGBA", (box_w, box_h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(box)
        draw.rounded_rectangle((0, 0, box_w - 1, box_h - 1), radius=radius, fill=(245, 180, 20, 42), outline=(245, 185, 25, 220), width=border_w)
        bar_x0 = max(6, int(round(10 * sx)))
        bar_x1 = max(bar_x0 + 4, int(round(18 * sx)))
        bar_pad_y = max(8, int(round(11 * sy)))
        bar_h = max(20, box_h - 2 * bar_pad_y)
        draw.rounded_rectangle((bar_x0, bar_pad_y, bar_x1, bar_pad_y + bar_h), radius=max(3, int(round(4 * sx))), fill=(255, 215, 0, 255))

        glass_x = min(int(round(70 * sx)), w - 1)
        glass_y = max(0, min(h - 1, lines_y[0]))
        glass_col = np.array(base_img.getpixel((glass_x, glass_y)), dtype=np.float32)

        arr = np.array(base_img)
        base_stages = []
        for k in range(N):
            arr_k = arr.copy()
            if k + 1 < N:
                y_start = max(segs[k][1] + 2, segs[k + 1][0] - int(round(4 * sy)))
                y_end = min(h, segs[-1][1] + int(round(4 * sy)))
                sub = arr_k[y_start:y_end, box_x:box_x + box_w].astype(np.float32)
                mask = (sub[:, :, 3] > 180)[:, :, None]
                dimmed = sub * 0.35 + glass_col * 0.65
                sub = np.where(mask, dimmed, sub)
                arr_k[y_start:y_end, box_x:box_x + box_w] = sub.astype(np.uint8)
            base_stages.append(Image.fromarray(arr_k))
        base_stages.append(base_img.copy())

        holding_bytes = []
        for k in range(N):
            img_k = base_stages[k].copy()
            img_k.alpha_composite(box, (box_x, int(lines_y[k] - box_h // 2)))
            holding_bytes.append(img_k.tobytes())
        all_bright_bytes = base_stages[-1].tobytes()
        no_box_stage0_bytes = base_stages[0].tobytes()

        TOTAL_FRAMES = int(fps * duration)
        T_START = 0.8
        T_END = min(duration - 2.5, 14.8)
        if T_END <= T_START + 1.0:
            T_END = duration * 0.82
        T_LINE = (T_END - T_START) / N
        TRANS_DUR = min(0.30, T_LINE * 0.25)

        cmd = [
            "ffmpeg", "-y",
            "-f", "rawvideo",
            "-vcodec", "rawvideo",
            "-s", f"{w}x{h}",
            "-pix_fmt", "rgba",
            "-r", str(fps),
            "-i", "pipe:0",
            "-c:v", "qtrle",
            str(out_mov_path)
        ]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        for f in range(TOTAL_FRAMES):
            t = f / fps
            if t < 0.4:
                proc.stdin.write(no_box_stage0_bytes)
            elif t < T_START:
                alpha_in = min(1.0, (t - 0.4) / (T_START - 0.4))
                b_in = box.copy()
                r, g, b_ch, a_ch = b_in.split()
                a_ch = a_ch.point(lambda p: int(p * alpha_in))
                b_in.putalpha(a_ch)
                frame_img = base_stages[0].copy()
                frame_img.alpha_composite(b_in, (box_x, int(lines_y[0] - box_h // 2)))
                proc.stdin.write(frame_img.tobytes())
            elif t < T_END:
                elapsed = t - T_START
                line_idx = min(int(elapsed // T_LINE), N - 1)
                time_in_line = elapsed - line_idx * T_LINE
                if line_idx < N - 1 and time_in_line > (T_LINE - TRANS_DUR):
                    u = (time_in_line - (T_LINE - TRANS_DUR)) / TRANS_DUR
                    ease = 3 * u**2 - 2 * u**3
                    curr_y = lines_y[line_idx] + (lines_y[line_idx+1] - lines_y[line_idx]) * ease
                    stage_idx = line_idx if u < 0.5 else (line_idx + 1)
                    frame_img = base_stages[stage_idx].copy()
                    frame_img.alpha_composite(box, (box_x, int(curr_y - box_h // 2)))
                    proc.stdin.write(frame_img.tobytes())
                else:
                    proc.stdin.write(holding_bytes[line_idx])
            else:
                fade_t = t - T_END
                if fade_t < 0.35:
                    alpha_out = max(0.0, 1.0 - (fade_t / 0.35))
                    b_out = box.copy()
                    r, g, b_ch, a_ch = b_out.split()
                    a_ch = a_ch.point(lambda p: int(p * alpha_out))
                    b_out.putalpha(a_ch)
                    frame_img = base_stages[-1].copy()
                    frame_img.alpha_composite(b_out, (box_x, int(lines_y[-1] - box_h // 2)))
                    proc.stdin.write(frame_img.tobytes())
                else:
                    proc.stdin.write(all_bright_bytes)

        proc.stdin.close()
        proc.wait()
        return proc.returncode == 0
    except Exception as ex:
        print(f"   ⚠️ Lỗi tạo hoạt ảnh hộp nhảy: {ex}", flush=True)
        return False


def process_pair(image_path: Path, video_path: Path, output_path: Path, variant_idx=0):
    """Render 1 cặp ảnh + video (V13: có biến thể, có bỏ qua file đã đúng). Trả về (ok, trạng_thái)."""
    A = analyse_video(video_path)
    img_w, img_h = get_image_size(image_path)
    img_scale = OUTPUT_SCALE if img_w < 1600 else 1
    out_w, out_h = img_w * img_scale, img_h * img_scale
    img_fit = None
    # V13.1: chế độ bình thường -> không bao giờ vượt MAX_OUTPUT (1080x1920), kể cả khi PNG to hơn
    if OUTPUT_SCALE == 1 and MAX_OUTPUT and (out_w > MAX_OUTPUT[0] or out_h > MAX_OUTPUT[1]):
        f = min(MAX_OUTPUT[0] / out_w, MAX_OUTPUT[1] / out_h)
        out_w, out_h = int(out_w * f) // 2 * 2, int(out_h * f) // 2 * 2
        img_fit = (out_w, out_h)
        img_scale = 1
    in_matrix, in_range = pick_color_params(A["c_space"], A["c_range"], A["height"])
    variant = get_variant(variant_idx)
    meta = f"png={image_path.name}; nen={video_path.name}; bienthe={variant['name']}; khung={out_w}x{out_h}; dai={TARGET_DURATION:g}s; vong={'khep' if A['wrap'] else 'ho'}; box={'nhay_v3' if ENABLE_JUMPING_BOX else 'tinh'}"

    # --- pha bắt đầu: loop -> pha tối ưu đã dò; cắt nguyên bản -> đoạn dài TARGET_DURATION khác nhau khi dùng lại video dài ---
    f0 = A["P"]
    if A["cut"]:
        f0 = 0
        reserve = A["xf"] if A["wrap"] else 0
        Lf = int(round(TARGET_DURATION * A["fps"]))
        if VARIANT_ON_REUSE:
            windows = max(1, (A["N"] - reserve) // Lf) if A["wrap"] else int((A["duration"] - 0.1) // TARGET_DURATION)
            if windows >= 2:
                f0 = int((variant_idx % windows) * TARGET_DURATION * A["fps"])
                f0 = min(f0, max(0, A["N"] - Lf - reserve - 1))
    wg = wrap_ghost(A, f0) if A["wrap"] else None

    use_audio = A["N"] >= 8
    if SKIP_EXISTING and output_path.exists() and read_comment_tag(output_path) == meta \
            and not verify_output(output_path, out_w, out_h, TARGET_DURATION, use_audio):
        print(f"   ⏭️ Đã có (đủ hình + tiếng chuẩn), giữ nguyên -> {output_path.name}", flush=True)
        return True, "GIU_NGUYEN"

    loop_graph = build_loop_graph(A["n"], A["s"], A["e"], A["xf"], A["fps"], A["offsets"], A["X"],
                                  A["fps_str"], False, f0=f0, wrap=A["wrap"])
    audio_tmp = _audio_for(video_path, A, f0) if use_audio else None
    if use_audio and audio_tmp is None:
        use_audio = False

    result = None
    overlay_input_path = image_path
    tmp_overlay = None
    if ENABLE_JUMPING_BOX and PIL_AVAILABLE:
        try:
            tmp_overlay = output_path.parent / f"_tmp_jump_{output_path.stem}.mov"
            eff_fps = TARGET_FPS if TARGET_FPS > 0 else 30
            ok_anim = generate_jumping_box_overlay(image_path, tmp_overlay, duration=TARGET_DURATION, fps=eff_fps)
            if ok_anim and tmp_overlay.exists():
                overlay_input_path = tmp_overlay
            else:
                overlay_input_path = image_path
        except Exception as ex:
            print(f"   ⚠️ Lỗi tạo hoạt ảnh Hộp Nhảy ({ex}) -> chuyển sang ảnh tĩnh...", flush=True)
            overlay_input_path = image_path

    try:
        attempts = []
        if gpu_available(out_w, out_h):
            attempts.append((True, "gpu"))
        attempts += [(True, "cpu"), (False, "cpu")]
        for hq, kind in attempts:
            cmd = ["ffmpeg", "-y", "-i", str(video_path)]
            if hq or (tmp_overlay and overlay_input_path == tmp_overlay):
                cmd += ["-i", str(overlay_input_path)]
            else:
                cmd += ["-loop", "1", "-framerate", A["fps_str"], "-i", str(overlay_input_path)]
            if use_audio:
                cmd += ["-i", str(audio_tmp)]
            cmd += ["-filter_complex", build_filter(out_w, out_h, loop_graph, hq, in_matrix, in_range, img_scale, variant, img_fit),
                    "-map", "[vout]"]
            if use_audio:
                cmd += ["-map", "2:a", "-c:a", "copy"]
            cmd += ["-t", str(TARGET_DURATION), "-shortest"]
            cmd += encoder_args(kind)
            cmd += ["-pix_fmt", "yuv420p",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-color_range", "tv", "-movflags", "+faststart",
                    "-metadata", f"comment={meta}",
                    str(output_path)]
            result = run_cmd_silent(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if result.returncode == 0:
                probs = verify_output(output_path, out_w, out_h, TARGET_DURATION, use_audio)
                box_tag = ", Hộp Nhảy Amber Gold" if (tmp_overlay and overlay_input_path == tmp_overlay) else ""
                tag = (("" if hq else ", chế độ dự phòng") + (", GPU" if kind == "gpu" else "")
                       + (f", biến thể: {variant['name']}" if variant_idx else "") + box_tag)
                snd_tag = "🔊 Có tiếng Seamless Loop mượt mà (AAC 192k)" if use_audio else "🔇 Nguồn không có tiếng"
                print(f"   ✅ HOÀN THÀNH -> {output_path.name}  ({out_w}x{out_h}{tag}) | {snd_tag}", flush=True)
                print(f"      ↳ {A['duration']:.1f}s ➜ {TARGET_DURATION:.0f}s  [{A['mode']}]  nền màu: {in_matrix}/{in_range}", flush=True)
                if wg is not None:
                    tag_w = "✅ liền mạch" if wg < 6 else ("🟡 hơi mờ bóng ở chỗ nối" if wg < 14 else "🟠 mờ bóng rõ — nên dùng video nền khác")
                    print(f"      ↻ Khép vòng (đuôi↔đầu {CROSSFADE_SEC:.1f}s, cả hình + tiếng): độ lệch {wg:.1f}/255  {tag_w}", flush=True)
                if probs:
                    print("      ⚠️ KIỂM TRA SAU RENDER: " + "; ".join(probs), flush=True)
                    return False, "LOI_KIEM_TRA"
                return True, "OK"
            if kind == "gpu":
                _GPU_STATE["ok"] = False
                print("   ⚠️ Mã hoá GPU lỗi, chuyển sang CPU...", flush=True)
            elif hq:
                print("   ⚠️ Bộ lọc chất lượng cao lỗi, thử chế độ dự phòng...", flush=True)
        print(f"   ❌ LỖI Render: {output_path.name}", flush=True)
        print("      " + "\n      ".join((result.stderr or "").strip().splitlines()[-4:]), flush=True)
        return False, "LOI_RENDER"
    finally:
        if tmp_overlay and tmp_overlay.exists():
            try:
                tmp_overlay.unlink()
            except Exception:
                pass

STOPWORDS = set("""
the and with for from that this into onto over under while her his their its are was were has have had been being
who whom whose which what when where why how than then them they you your our out off per via but not nor too very
can will would could should may might must shall also just only each any all both some such own same other another
more most few many much one two three four five six upon about above below between through during before after again
there here once video clip shot scene mp4 png flow veo
""".split())


# ---------- V13: BỘ CẮT GỐC TỪ MỚI (số ít = số nhiều, shining = shine...) ----------
_IRREG = {"leaves": "leaf", "wives": "wife", "lives": "life", "children": "child", "feet": "foot", "men": "man", "women": "woman"}

def _stem(w):
    if w in _IRREG:
        return _IRREG[w]
    if len(w) > 4 and w.endswith("ies"):
        w = w[:-3] + "y"
    elif len(w) > 5 and w.endswith(("sses", "shes", "ches", "xes", "zes")):
        w = w[:-2]
    elif len(w) > 4 and w.endswith("s") and not w.endswith(("ss", "us", "is")):
        w = w[:-1]
    for suf in ("ing", "ed"):
        if len(w) > len(suf) + 3 and w.endswith(suf):
            w = w[:-len(suf)]
            if len(w) > 3 and w[-1] == w[-2]:
                w = w[:-1]                       # running -> runn -> run
            break
    if len(w) > 3 and w.endswith("e"):
        w = w[:-1]                               # shine / shining -> shin ; candle / candles -> candl
    return w

# ---------- V13: TỪ ĐIỂN CẦU NỐI TIẾNG VIỆT -> TỪ KHOÁ HÌNH ẢNH (tên video Flow là tiếng Anh) ----------
# Khoá: tiếng Việt KHÔNG DẤU, chữ thường, cụm từ cách nhau bằng dấu cách (cụm dài được ưu tiên).
# Giá trị: các từ khoá tiếng Anh thường xuất hiện trong tên video / video_prompt của chủ đề đó.
# Muốn ghép chuẩn hơn với chủ đề riêng của bạn: cứ thêm dòng mới vào đây.
LEXICON = {
    # --- tâm linh ---
    "tam linh": ["incense", "smoke", "lantern", "prayer", "bead", "door", "lotus"],
    "khoi huong": ["incense", "smoke"], "nen huong": ["incense", "smoke"], "thap huong": ["incense", "smoke"],
    "trang hat": ["prayer", "bead", "mala"], "chuoi hat": ["prayer", "bead"],
    "den long": ["lantern", "light"], "cua go": ["wooden", "door"], "cua go co": ["ancient", "wooden", "door"],
    "hoa sen": ["lotus", "flower", "pond"], "ngoi chua": ["temple", "pagoda"], "di chua": ["temple", "pagoda"],
    "cau an": ["incense", "prayer", "peace"], "cau binh an": ["incense", "prayer", "peace"],
    "binh an": ["peace", "calm", "serene", "water"], "binh tam": ["calm", "peace", "water", "lotus"],
    "tam an": ["calm", "peace"], "thien": ["meditation", "candle", "lotus", "calm"], "thu gian": ["relax", "calm", "tea"],
    "phong thuy": ["bamboo", "coin", "plant"], "van may": ["fortune", "lucky", "clover"], "may man": ["fortune", "lucky", "clover"],
    "tet": ["lunar", "blossom", "apricot", "peach", "lantern"], "trung thu": ["lantern", "moon", "mid-autumn"],
    # --- tiền / lộc ---
    "tien": ["money", "coin", "gold"], "tien bac": ["money", "coin", "gold"], "dong tien": ["coin", "money"],
    "tai loc": ["fortune", "money", "tree", "coin", "gold"], "cay tai loc": ["money", "tree", "plant"],
    "cay tien": ["money", "tree"], "thinh vuong": ["prosperity", "tree", "gold", "coin"],
    "giau co": ["wealth", "gold", "coin"], "giau": ["wealth", "gold", "coin"], "tai chinh": ["coin", "money", "jar"],
    "tiet kiem": ["coin", "jar", "piggy"], "dong xu": ["coin", "gold"], "vang": ["gold", "golden", "yellow"],
    "ca chep": ["koi", "carp", "fish", "pond"], "lua chin": ["rice", "golden", "field", "harvest"],
    "hat nay mam": ["seed", "sprout", "grow", "seedling"], "gieo hat": ["seed", "sprout", "grow"],
    "thanh cong": ["success", "stair", "sunrise", "mountain"], "su nghiep": ["stair", "sunrise", "success"],
    # --- gia đình / yêu thương ---
    "gia dinh": ["family", "home", "house", "hand", "warm"], "ngoi nha": ["home", "house", "window", "warm"],
    "tinh yeu": ["love", "heart", "flower", "rose"], "yeu thuong": ["love", "heart", "hand", "flower"],
    "hon nhan": ["wedding", "ring", "marriage", "couple", "hand"], "vo chong": ["ring", "wedding", "couple", "hand"],
    "nhan cuoi": ["wedding", "ring"], "hanh phuc": ["happy", "joy", "sunshine", "flower", "bloom"],
    "bo me": ["parent", "hand", "tea", "home"], "me": ["mother", "hand", "flower"], "cha": ["father", "hand"],
    "con cai": ["child", "family", "toy", "hand"], "ban be": ["friend", "hand", "tea"],
    "dan tay": ["hand", "holding"], "nam tay": ["hand", "holding"], "ban tay": ["hand"], "doi tay": ["hand"],
    "ky niem": ["memory", "box", "album", "photo"], "ky vat": ["memory", "box", "keepsake"], "ky uc": ["memory", "album", "photo"],
    "album": ["album", "photo"], "biet on": ["gratitude", "flower", "hand", "thank"], "tha thu": ["forgive", "release", "butterfly", "hand"],
    "mon qua": ["gift", "ribbon", "box"], "buc thu": ["letter", "envelope"],
    # --- sức khoẻ ---
    "suc khoe": ["health", "dew", "sunrise", "water", "herbal", "fruit"], "giot suong": ["dew", "drop", "leaf"],
    "mang non": ["bamboo", "shoot", "sprout"], "binh minh": ["sunrise", "sea", "sun", "morning"],
    "ly nuoc": ["water", "glass"], "nuoc am": ["warm", "water", "tea", "cup"], "tra": ["tea", "cup", "teapot"],
    "ca phe": ["coffee", "cup"], "giac ngu": ["sleep", "pillow", "calm"], "an uong": ["fruit", "vegetable", "food"],
    "rau cu": ["vegetable", "fruit", "fresh"], "trai cay": ["fruit", "fresh"], "di bo": ["walk", "path", "park"],
    "hit tho": ["breath", "calm", "air"], "tinh than": ["calm", "peace", "light"],
    # --- vươn lên / triết lý ---
    "vuon len": ["stair", "butterfly", "sunrise", "sprout"], "vuot qua": ["stair", "sunrise", "mountain", "bridge"],
    "dung day": ["stair", "sunrise", "sprout"], "kien tri": ["bamboo", "stair", "mountain"], "hy vong": ["sunrise", "light", "sprout"],
    "buc thang": ["stair", "step"], "buom": ["butterfly"], "thoat ken": ["butterfly", "cocoon"],
    "thuyen": ["boat", "sail", "sea"], "ra khoi": ["boat", "sail", "sea"], "tre non": ["bamboo", "shoot"],
    "thoi gian": ["hourglass", "clock", "sand"], "dong ho": ["clock", "hourglass"], "dong ho cat": ["hourglass", "sand"],
    "moc tuoi": ["calendar", "clock", "birthday", "candle"], "trung nien": ["calendar", "clock", "tea", "autumn"],
    "tuoi": ["calendar", "birthday", "clock"], "ve huu": ["chair", "tea", "garden"],
    "buong bo": ["release", "leaf", "float", "balloon", "feather"], "bong bong": ["balloon"],
    "chua lanh": ["heal", "flower", "garden", "bloom", "light"], "ngon nen": ["candle", "flame"], "cay nen": ["candle", "flame"],
    "ghe go": ["wooden", "chair", "empty"], "co don": ["empty", "chair", "window"], "sach": ["book", "page", "reading"],
    "ket noi": ["connection", "light", "network", "bridge", "hand"], "cau treo": ["bridge", "hanging", "mist"],
    # --- thiên nhiên / hoa ---
    "hoa": ["flower", "bloom", "blossom"], "hoa hong": ["rose", "flower"], "hoa cuc": ["daisy", "chrysanthemum", "flower"],
    "hoa dao": ["peach", "blossom"], "hoa mai": ["apricot", "blossom", "yellow"], "hoa no": ["flower", "bloom", "blossom"],
    "bien": ["sea", "ocean", "wave"], "dong song": ["river", "water", "stream"], "nui": ["mountain", "hill"],
    "rung": ["forest", "tree", "leaf"], "troi": ["sky", "cloud"], "sao": ["star"],
    "nang": ["sunlight", "sun", "ray", "warm"], "mat troi": ["sun", "sunlight", "sunrise"],
    "hoang hon": ["sunset", "golden", "hour"], "mua xuan": ["spring", "blossom", "flower"],
    "mua thu": ["autumn", "leaf", "golden"], "la vang": ["autumn", "leaf", "golden"], "suong": ["mist", "dew", "fog"],
    "anh sang": ["light", "ray", "glow"], "ngon den": ["lamp", "light"],
    # --- bếp nhà / ẩm thực quê hương / cuối năm / tục ngữ ---
    "bep nha": ["kitchen", "stove", "clay", "pot", "smoke", "home"], "khoi bep": ["kitchen", "stove", "smoke", "fire"],
    "bep cui": ["wood", "fire", "stove", "clay", "pot", "smoke"], "noi com": ["rice", "pot", "bowl", "steam"],
    "mam com": ["rice", "bowl", "table", "soup", "family"], "bua com": ["rice", "bowl", "soup", "warm"],
    "com me": ["rice", "pot", "soup", "herb", "kitchen", "stove"], "bat canh": ["soup", "pot", "bowl", "steam", "herb"],
    "ca kho": ["clay", "pot", "stove", "kitchen"], "nhat rau": ["herb", "vegetable", "kitchen", "kettle", "stove"],
    "banh chung": ["sticky", "rice", "cake", "steaming", "pot", "lunar"], "tet xua": ["sticky", "rice", "cake", "peach", "blossom", "lantern"],
    "li xi": ["red", "envelope", "blossom", "lunar"], "phong bao": ["red", "envelope", "lunar"],
    "tra gung": ["ginger", "tea", "steaming", "cup"], "nuoc gung": ["ginger", "tea", "steaming", "cup"],
    "chom lanh": ["ginger", "tea", "scarf", "wool", "blanket", "mist"], "mac am": ["scarf", "wool", "knitted", "chair"],
    "khan len": ["knitted", "wool", "scarf"], "chan am": ["pillow", "blanket", "bed", "curtain"],
    "nghi ngoi": ["pillow", "blanket", "bed", "rocking", "chair", "tea"], "quang ganh": ["bamboo", "shoulder", "basket", "village"],
    "ganh": ["bamboo", "shoulder", "basket", "village"], "quat nan": ["bamboo", "fan", "wooden", "bed", "mosquito"],
    "hoa su": ["frangipani", "vase", "bloom", "petals"], "hoa nhai": ["jasmine", "flower", "water", "glass"],
    "hoa dai": ["wildflower", "bouquet", "jar", "tea"], "qua hong": ["persimmon", "ripe", "golden", "tray"],
    "canh dieu": ["kite", "paper", "grass"], "uoc mo": ["kite", "paper", "grass", "golden"],
    "mai sat": ["stone", "smooth", "balanced", "water", "ripple"], "nen kim": ["stone", "balanced", "water"],
    "den dau": ["oil", "lamp", "book", "wooden"], "nguoi xua": ["oil", "lamp", "book", "teapot", "scroll", "rice", "stalk"],
    "tuc ngu": ["rice", "stalk", "lamp", "book", "lotus", "stone"], "cha me gia": ["cane", "wooden", "bench", "sandal", "doorstep"],
    "me gia": ["kettle", "stove", "herb", "kitchen", "cane"], "gay go": ["wooden", "cane", "bench", "garden"],
    "doi dep": ["sandal", "worn", "doorstep", "lamp"], "thay co": ["book", "pen", "flower", "desk", "lamp", "notebook"],
    "nha giao": ["book", "pen", "flower", "desk", "lamp"], "tri an": ["flower", "tea", "gift", "book", "thank"],
}
_LEX_MAXN = max(len(k.split()) for k in LEXICON)

def vi_words(text):
    """Chữ thường, bỏ dấu tiếng Việt -> danh sách từ [a-z0-9]."""
    if not text: return []
    text = str(text).replace('Đ', 'D').replace('đ', 'd')
    text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('ascii')
    return re.findall(r'[a-z0-9]+', text.lower())

def concepts_from_vi(text):
    """Tiếng Việt -> danh sách từ khoá hình ảnh (đã cắt gốc). Cụm dài được ưu tiên so với từ đơn."""
    w = vi_words(text)
    out, i = [], 0
    while i < len(w):
        hit = False
        for n in range(min(_LEX_MAXN, len(w) - i), 0, -1):
            key = " ".join(w[i:i + n])
            if key in LEXICON:
                out += LEXICON[key]
                i += n
                hit = True
                break
        if not hit:
            i += 1
    res = []
    for x in out:
        for part in re.findall(r'[a-z]+', x):
            if len(part) > 2 and part not in STOPWORDS:
                res.append(_stem(part))
    return res

COMPOUND_SPLITS = {
    "claypot": ["clay", "pot"],
    "teapot": ["tea", "pot"],
    "teacup": ["tea", "cup"],
    "teacups": ["tea", "cup"],
    "sunlight": ["sun", "light"],
    "sunlit": ["sun", "light"],
    "sunbeam": ["sun", "beam"],
    "sunbeams": ["sun", "beam"],
    "wildflower": ["wild", "flower"],
    "wildflowers": ["wild", "flower"],
    "candlelight": ["candle", "light"],
    "dewdrop": ["dew", "drop"],
    "dewdrops": ["dew", "drop"],
    "raindrop": ["rain", "drop"],
    "raindrops": ["rain", "drop"],
    "hourglass": ["hour", "glass"],
    "chessboard": ["chess", "board"],
    "courtyard": ["court", "yard"],
    "doorstep": ["door", "step"],
    "windowsill": ["window", "sill"],
    "firewood": ["fire", "wood"],
    "birdcage": ["bird", "cage"],
    "bookshelf": ["book", "shelf"],
    "inkstone": ["ink", "stone"],
    "tablecloth": ["table", "cloth"],
    "lampshade": ["lamp", "shade"],
    "oilpaper": ["oil", "paper"],
    "waterwheel": ["water", "wheel"],
    "windchime": ["wind", "chime"],
    "windchimes": ["wind", "chime"],
    "footbridge": ["foot", "bridge"],
    "countryside": ["country", "side"],
    "farmhouse": ["farm", "house"],
    "bamboohat": ["bamboo", "hat"],
}

FLOW_CANONICAL_SYNONYMS = {
    "terracotta": "clay",
    "earthenware": "clay",
    "stoneware": "ceramic",
    "porcelain": "ceramic",
    "kettle": "teapot",
    "cauldron": "pot",
    "casserole": "pot",
    "mug": "cup",
    "simmering": "simmer",
    "braised": "simmer",
    "braising": "simmer",
    "stewing": "simmer",
    "stew": "simmer",
    "boiling": "simmer",
    "broth": "soup",
    "sunny": "sun",
    "sunlit": "sun",
    "blossom": "flower",
    "blossoms": "flower",
    "bloom": "flower",
    "blooming": "flower",
    "petal": "flower",
    "petals": "flower",
    "paddy": "rice",
    "hearth": "stove",
    "brazier": "stove",
    "plough": "plow",
    "spectacles": "glasses",
    "eyeglasses": "glasses",
    "droplet": "drop",
    "droplets": "drop",
    "drizzle": "rain",
}

def tokenize(text):
    """Chuẩn hoá thành danh sách từ khoá: bỏ dấu tiếng Việt, tách camelCase + từ ghép Google Flow, chuẩn hoá đồng nghĩa thị giác."""
    if not text: return []
    text = re.sub(r'\.(mp4|png|jpg|jpeg)$', '', str(text).strip(), flags=re.IGNORECASE)
    # Bỏ chuỗi timestamp 14 chữ số của Google Flow ở cuối tên file (VD: _20261001221908)
    text = re.sub(r'20\d{12}', ' ', text)
    text = text.replace('Đ', 'D').replace('đ', 'd')
    text = unicodedata.normalize('NFKD', text).encode('ASCII', 'ignore').decode('ascii')
    text = re.sub(r'([a-z])([A-Z])', r'\1 \2', text)
    raw_words = re.findall(r'[a-zA-Z]+', text.lower())
    expanded = []
    for w in raw_words:
        if len(w) <= 2 or w in STOPWORDS:
            continue
        if w in COMPOUND_SPLITS:
            for sub in COMPOUND_SPLITS[w]:
                expanded.append(sub)
        expanded.append(w)
        if w in FLOW_CANONICAL_SYNONYMS:
            expanded.append(FLOW_CANONICAL_SYNONYMS[w])
    return [_stem(w) for w in expanded if len(w) > 2 and w not in STOPWORDS]

def _build_idf(corpus):
    n = len(corpus)
    df = Counter()
    for toks in corpus:
        df.update(set(toks))
    return {t: math.log(1.0 + n / c) for t, c in df.items()}

def _weighted_lcs(a, b, w):
    """Độ dài (có trọng số IDF) của dãy con chung dài nhất theo THỨ TỰ từ."""
    prev = [0.0] * (len(b) + 1)
    for x in a:
        cur = [0.0]
        for j, y in enumerate(b, 1):
            if x == y:
                cur.append(prev[j - 1] + w[x])
            else:
                cur.append(max(prev[j], cur[j - 1]))
        prev = cur
    return prev[-1]

def match_score(vtoks, ptoks, idf):
    """
    Điểm khớp 0..1 giữa tên video và 1 prompt:
      - 50%: tỉ lệ từ khoá của tên video xuất hiện trong prompt (trọng số IDF: từ hiếm = nặng, từ chung như 'cinematic' = nhẹ)
      - 50%: tỉ lệ từ khoá khớp ĐÚNG THỨ TỰ (tên file thường là phần đầu prompt)
    """
    total = sum(idf[t] for t in vtoks)
    if total <= 0: return 0.0
    pset = set(ptoks)
    inter = sum(idf[t] for t in vtoks if t in pset)
    lcs = _weighted_lcs(vtoks, ptoks, idf)
    return 0.5 * (inter / total) + 0.5 * (lcs / total)

def _hungarian_min(cost):
    """Gán tối ưu toàn cục (n hàng <= m cột). Trả về cột được gán cho mỗi hàng."""
    n, m = len(cost), len(cost[0])
    INF = float("inf")
    u = [0.0] * (n + 1); v = [0.0] * (m + 1); pm = [0] * (m + 1); way = [0] * (m + 1)
    for i in range(1, n + 1):
        pm[0] = i; j0 = 0
        minv = [INF] * (m + 1); used = [False] * (m + 1)
        while True:
            used[j0] = True; i0 = pm[j0]; delta = INF; j1 = 0
            for j in range(1, m + 1):
                if not used[j]:
                    cur = cost[i0 - 1][j - 1] - u[i0] - v[j]
                    if cur < minv[j]: minv[j] = cur; way[j] = j0
                    if minv[j] < delta: delta = minv[j]; j1 = j
            for j in range(m + 1):
                if used[j]: u[pm[j]] += delta; v[j] -= delta
                else: minv[j] -= delta
            j0 = j1
            if pm[j0] == 0: break
        while True:
            j1 = way[j0]; pm[j0] = pm[j1]; j0 = j1
            if j0 == 0: break
    ans = [-1] * n
    for j in range(1, m + 1):
        if pm[j]: ans[pm[j] - 1] = j - 1
    return ans

def ask(prompt_text, default=""):
    try:
        return input(prompt_text).strip()
    except EOFError:
        return default

# ================= V13: CHẤM ĐIỂM ĐA TIÊU CHÍ + GÁN CÓ DÙNG LẠI =================
def slug_to_text(stem):
    """'01_cay-tai-loc-dau-nam' -> 'cay tai loc dau nam' (bỏ số thứ tự đầu tên)."""
    t = re.sub(r'^\d{1,3}[_\-\s.]+', '', str(stem))
    return re.sub(r'[_\-]+', ' ', t).strip()

def prepare_tokens(it):
    """Gắn các tập từ khoá cho 1 ảnh: ưu tiên câu đầu tiên của video_prompt (bối cảnh chính) + tiêu đề / nội dung / kênh."""
    raw_p = str(it.get("prompt_text") or "")
    first_clause = re.split(r'(?:\.\s+Seamless loop|\.\s+Static camera|\.\s+Soft |\.\s+Gentle )', raw_p, maxsplit=1, flags=re.IGNORECASE)[0]
    scene_toks = tokenize(first_clause)
    full_toks = tokenize(raw_p)
    # Nhân đôi trọng số cho các từ khoá bối cảnh ở câu đầu tiên (nơi Google Flow đặt tên cho file .mp4)
    it["ptoks"] = scene_toks + scene_toks + full_toks
    it["ttoks"] = concepts_from_vi(it.get("title_text") or "")
    it["ctoks"] = concepts_from_vi(it.get("content_text") or "")
    it["htoks"] = concepts_from_vi(it.get("channel_text") or "")
    return it

def topic_score(vset, vtot, it, idf):
    """Độ khớp chủ đề 0..1: cosine có trọng số IDF giữa từ khoá video và từ khoá tiêu đề / nội dung / kênh."""
    parts = []
    for w, toks in ((W_TITLE, it["ttoks"]), (W_CONTENT, it["ctoks"]), (W_CHANNEL, it["htoks"])):
        fs = set(toks)
        if not fs:
            continue
        ftot = sum(idf[t] for t in fs)
        inter = sum(idf[t] for t in vset if t in fs)
        parts.append((w, inter / math.sqrt(vtot * ftot)))
    if not parts:
        return None
    tw = sum(w for w, _ in parts)
    return min(1.0, TOPIC_GAIN * sum(w * s for w, s in parts) / tw)

def combine_score(sp, st):
    """Có prompt: điểm prompt + phần chủ đề cộng thêm (không bao giờ làm giảm điểm). Không prompt: dùng điểm chủ đề."""
    if sp is not None:
        return sp + (1.0 - sp) * W_TOPIC * (st or 0.0)
    return st or 0.0

def compute_score_matrix(video_names, items):
    corpus = [it["ptoks"] + it["ttoks"] + it["ctoks"] + it["htoks"] for it in items]
    idf = _build_idf(corpus)
    # V13: từ "đại trà" (xuất hiện ở > GENERIC_DF số ảnh, vd bright / colorful / bokeh / cinematic) KHÔNG phân biệt được
    # chủ đề nên bị loại khỏi phép chấm điểm — tránh việc video chẳng liên quan vẫn được điểm nhờ khớp mấy từ chung.
    df = Counter()
    for toks in corpus:
        df.update(set(toks))
    n_items = len(items)
    generic = {t for t, c in df.items() if n_items >= 6 and c / n_items > GENERIC_DF}
    S = [[0.0] * len(items) for _ in video_names]
    named_ok, vtoks_all = [], []
    for i, name in enumerate(video_names):
        seen, vt = set(), []
        for t in tokenize(name):
            if t in idf and t not in seen and t not in generic:
                vt.append(t); seen.add(t)
        vtoks_all.append(vt)
        named_ok.append(len(vt) >= MATCH_MIN_NAME_TOKENS)
        if not vt:
            continue
        vset = set(vt)
        vtot = sum(idf[t] for t in vset)
        for j, it in enumerate(items):
            sp = match_score(vt, it["ptoks"], idf) if it["ptoks"] else None
            st = topic_score(vset, vtot, it, idf)
            S[i][j] = combine_score(sp, st)
    return S, named_ok, vtoks_all, idf

def explain_match(vtoks, it, idf, k=5):
    pool = set(it["ptoks"]) | set(it["ttoks"]) | set(it["ctoks"]) | set(it["htoks"])
    shared = sorted((t for t in vtoks if t in pool), key=lambda t: -idf[t])
    return shared[:k]

def assign_all(S, n_items):
    """
    GÁN TỐI ƯU TOÀN CỤC, MỌI ẢNH ĐỀU CÓ VIDEO.
    Mỗi video có `cap = ceil(số ảnh / số video)` "chỗ"; chỗ thứ k bị phạt k * REUSE_PENALTY
    => dùng video mới trước, chỉ dùng lại khi video đó hợp hơn đáng kể -> vừa chuẩn vừa chia đều.
    """
    nv = len(S)
    if nv == 0 or n_items == 0:
        return {}
    cap = max(1, -(-n_items // nv))
    cols = [(v, k) for v in range(nv) for k in range(cap)]
    cost = [[-S[v][j] + REUSE_PENALTY * k for (v, k) in cols] for j in range(n_items)]
    ans = _hungarian_min(cost)
    return {j: cols[c][0] for j, c in enumerate(ans) if c >= 0}

def decide_matches(S, named_ok, items):
    """Mỗi ảnh -> video tốt nhất + nhãn tin cậy: AUTO (chắc chắn) / UNSURE (gợi ý tốt nhất) / WEAK (tạm dùng, ít liên quan).
    Đảm bảo 100% ảnh PNG đều được gán video nền hiện có (kể cả khi chỉ có 1 hoặc 2 video trong thư mục)."""
    assigned = assign_all(S, len(items))
    decisions = []
    for j, it in enumerate(items):
        v = assigned.get(j)
        order = sorted(range(len(S)), key=lambda i: -S[i][j])
        if v is None and order:
            v = order[j % len(order)]
        cands = [(S[i][j], i) for i in order[:3]]
        if v is None:
            decisions.append({"status": "WEAK", "vid": None, "score": 0.0, "margin": 0.0, "cands": cands, "alts": order})
            continue
        s = S[v][j]
        others = [S[i][j] for i in range(len(S)) if i != v]
        margin = s - (max(others) if others else 0.0)
        if s >= MATCH_MIN_SCORE and margin >= MATCH_MIN_MARGIN and named_ok[v]:
            status = "AUTO"
        elif s >= MATCH_FLOOR:
            status = "UNSURE"
        else:
            status = "WEAK"
        decisions.append({"status": status, "vid": v, "score": s, "margin": margin, "cands": cands,
                          "alts": [i for i in order if i != v]})
    return decisions

def resolve_interactively(items, decisions, video_names, S):
    """MATCH_MODE='ask': hỏi bạn với ảnh chưa chắc chắn. MATCH_MODE='auto': tự nhận video tốt nhất cho MỌI ảnh."""
    accept_all = False
    for j, (it, d) in enumerate(zip(items, decisions)):
        if d["status"] == "AUTO":
            d["final"] = "AUTO"; d["final_vid"] = d["vid"]; continue
        auto_label = "GOI_Y" if d["status"] == "UNSURE" else "TAM_DUNG"
        if MATCH_MODE != "ask" or accept_all:
            d["final"] = auto_label; d["final_vid"] = d["vid"]; continue

        label = "CHƯA CHẮC CHẮN" if d["status"] == "UNSURE" else "ÍT LIÊN QUAN (video hiện có chưa hợp)"
        print(f"\n⚠️  [{it['png'].name}]  {label}")
        txt = (it.get("prompt_text") or it.get("title_text") or "").replace("\n", " ")
        print(f"     nội dung: {txt[:110]}{'...' if len(txt) > 110 else ''}")
        options = [vi for sc, vi in d["cands"]]
        if d["vid"] is not None:
            if d["vid"] in options:
                options.remove(d["vid"])
            options.insert(0, d["vid"])
        for k, vi in enumerate(options, 1):
            mark = "  ← gợi ý" if vi == d["vid"] else ""
            print(f"     {k}) {video_names[vi][:70]}   (điểm {S[vi][j]:.2f}){mark}")
        print("     L) Liệt kê TẤT CẢ video để chọn   |   S) Bỏ qua ảnh này   |   T) Chấp nhận gợi ý cho TẤT CẢ ảnh còn lại")
        while True:
            ch = ask("     👉 Chọn [Enter = 1]: ", "1").lower() or "1"
            if ch == "s":
                d["final"] = "SKIP"; d["final_vid"] = None; break
            if ch == "t":
                accept_all = True; d["final"] = auto_label; d["final_vid"] = d["vid"]; break
            if ch == "l":
                for k, name in enumerate(video_names, 1):
                    print(f"        {k:3d}. {name[:75]}")
                n = ask("        Nhập số video (Enter = quay lại): ")
                if n.isdigit() and 1 <= int(n) <= len(video_names):
                    d["final"] = "MANUAL"; d["final_vid"] = int(n) - 1; break
                continue
            if ch.isdigit() and 1 <= int(ch) <= len(options):
                chosen = options[int(ch) - 1]
                d["final"] = auto_label if chosen == d["vid"] else "MANUAL"
                d["final_vid"] = chosen; break
            print("     ❌ Lựa chọn không hợp lệ.")
    return decisions

# ================= V13: NỐI ẢNH PNG ↔ DỮ LIỆU, KHÔNG BỎ SÓT ẢNH NÀO =================
def build_png_index(folder_path):
    idx, extra = {}, []
    for p in sorted(folder_path.iterdir()):
        if p.suffix.lower() == '.png':
            key = simplify_name(p.stem)
            if key in idx:
                extra.append(p)        # V13: ảnh trùng tên chuẩn hoá VẪN được ghép (như ảnh riêng)
            else:
                idx[key] = p
    return idx, extra

def _num_prefix(name):
    m = re.match(r'^(\d{1,3})[_\-\s.]', str(name))
    return int(m.group(1)) if m else None

def auto_bind(unbound, orphans):
    """Nối mục dữ liệu chưa có ảnh với ảnh chưa có dữ liệu: (1) tên gần giống, (2) cùng số thứ tự duy nhất."""
    pairs, left_d, left_p = [], list(unbound), list(orphans)
    cand = []
    for di, d in enumerate(left_d):
        for pi, p in enumerate(left_p):
            r = difflib.SequenceMatcher(None, d["out_simple"], simplify_name(p.stem)).ratio()
            if r >= 0.86:
                cand.append((r, di, pi))
    used_d, used_p = set(), set()
    for r, di, pi in sorted(cand, reverse=True):
        if di in used_d or pi in used_p:
            continue
        used_d.add(di); used_p.add(pi)
        pairs.append((left_d[di], left_p[pi], f"tên gần giống {r:.0%}"))
    left_d = [d for i, d in enumerate(left_d) if i not in used_d]
    left_p = [p for i, p in enumerate(left_p) if i not in used_p]
    by_d, by_p = {}, {}
    for d in left_d:
        by_d.setdefault(_num_prefix(d["mp4_target"]), []).append(d)
    for p in left_p:
        by_p.setdefault(_num_prefix(p.name), []).append(p)
    for num, ds in by_d.items():
        ps = by_p.get(num, [])
        if num is not None and len(ds) == 1 and len(ps) == 1:
            pairs.append((ds[0], ps[0], f"cùng số thứ tự {num:02d}"))
    done_p = {id(p) for _, p, _ in pairs}
    done_d = {id(d) for d, _, _ in pairs}
    return pairs, [d for d in unbound if id(d) not in done_d], [p for p in orphans if id(p) not in done_p]

def make_item(png, data, how, taken):
    if data is not None:
        base = Path(data["mp4_target"]).stem if how == "JSON" else png.stem
        it = dict(data)
    else:
        base = png.stem
        txt = slug_to_text(png.stem)
        it = {"prompt_text": "", "title_text": txt, "channel_text": "", "content_text": ""}
    name, k = f"{base}.mp4", 2
    while name.lower() in taken:
        name = f"{base}_{k}.mp4"; k += 1
    taken.add(name.lower())
    it.update({"png": png, "mp4_target": name, "source": how})
    return prepare_tokens(it)

def _next_versioned_filepath(directory: Path, base_title: str, ext: str, min_ver: int = 2) -> Path:
    """
    Tạo đường dẫn file theo đúng nguyên tắc thống nhất:
    MMDD_Tên_File_Version_Viết_tắt (Ví dụ: 1026_Bang_Dang_Bai_Facebook_Reels_V02.html -> 1105_..._V08.html)
    Mỗi phiên bản sau tự động cập nhật đúng thời gian MMDD và đồng bộ/tăng số thứ tự V02 -> V03 ... -> V08 -> V09...
    """
    from datetime import datetime as _dt
    mmdd = _dt.now().strftime("%m%d")
    ext_clean = ext if ext.startswith(".") else f".{ext}"
    # Đồng bộ số thứ tự Version tối thiểu với tên Folder Lô chứa nó (VD: 1105_Reels_..._V08 -> min_ver=8)
    for cand_dir in (directory, directory.parent if directory else None):
        if cand_dir is not None:
            m_dir_v = re.search(r"_V0?(\d{1,3})$", cand_dir.name, re.IGNORECASE)
            if m_dir_v:
                v_d = int(m_dir_v.group(1))
                if 1 <= v_d < 45:
                    min_ver = max(min_ver, v_d)
    pat = re.compile(rf"^(?:\d{{4}}_)?{re.escape(base_title)}_V0?(\d+){re.escape(ext_clean)}$", re.IGNORECASE)
    existing_vers = []
    if directory.exists():
        for p in directory.iterdir():
            if p.is_file():
                m = pat.match(p.name)
                if m:
                    v_f = int(m.group(1))
                    if 1 <= v_f < 45:
                        existing_vers.append(v_f)
    ver_num = max(max(existing_vers) + 1, min_ver) if existing_vers else min_ver
    return directory / f"{mmdd}_{base_title}_V{ver_num:02d}{ext_clean}"


def write_report(output_dir, rows, queue=None):
    try:
        names = ["anh_png", "nguon_du_lieu", "video_nen", "video_xuat", "cach_ghep", "lan_dung_video",
                 "bien_the", "diem_khop", "do_chenh", "tu_khoa_khop", "ket_qua"]
        csv_path = output_dir / "Bao_Cao_Ghep_Cap.csv"
        with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=names)
            w.writeheader(); w.writerows(rows)
        ver_csv = _next_versioned_filepath(output_dir, "Bao_Cao_Ghep_Cap", ".csv", min_ver=2)
        shutil.copy2(csv_path, ver_csv)

        json_path = output_dir / "Bao_Cao_Ghep_Cap.json"
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(rows, f, ensure_ascii=False, indent=2)
        ver_json = _next_versioned_filepath(output_dir, "Bao_Cao_Ghep_Cap", ".json", min_ver=2)
        shutil.copy2(json_path, ver_json)

        if queue:
            _write_posting_dashboard(output_dir, rows, queue)
    except Exception as ex:
        print(f"⚠️ Không ghi được báo cáo ghép cặp: {ex}")


def _write_posting_dashboard(output_dir, rows, queue):
    """
    Tạo Bảng Đăng Bài Facebook Reels siêu trực quan:
    - Số thứ tự Kênh (01 -> 46) SIÊU TO, RÕ NÉT, NỔI BẬT (42px).
    - Khối Copy Toàn Bộ Caption Kênh lấy ĐẦY ĐỦ Mô Tả Caption Nội Dung Kênh + Hashtag Đầy Đủ (TUYỆT ĐỐI KHÔNG LẤY TIÊU ĐỀ).
    - Nút Copy hoạt động 100% tức thì trên mọi trình duyệt (kể cả khi mở trực tiếp file:///), có Toast báo thành công.
    - Hỗ trợ Kéo & Thả (Drag & Drop) các Khối Nội Dung (Mô tả Caption, Hashtag, và các khối phụ) hoặc kéo thả sang cửa sổ Facebook Reels.
    - Tích hợp nút Tải về file .HTML giống phiên bản cũ của người dùng.
    - Tự động lưu trữ theo nguyên tắc MMDD_Bang_Dang_Bai_Facebook_Reels_Vxx.html.
    """
    output_dir = Path(output_dir)
    batch_dir = output_dir.parent

    # Tự động tra cứu bổ sung dữ liệu gốc từ file .json/.html trong thư mục Lô nếu queue truyền vào bị thiếu mô tả caption
    auto_by_idx = {}
    auto_by_simple = {}
    classic_v50_rel = "../05_Cong-cu-chu-man-hinh-V50-SoThuTuDuoiAnh.html"
    try:
        cand_files = []
        for search_d in (batch_dir, batch_dir.parent):
            if search_d and search_d.exists():
                for p in sorted(search_d.glob("*")):
                    if (
                        p.is_file()
                        and p.suffix.lower() in (".json", ".html")
                        and "Bang_Dang_Bai" not in p.name
                        and "Bao_Cao_Ghep_Cap" not in p.name
                        and "AI_Nhat_Ky" not in p.name
                        and "05_Cong-cu" not in p.name
                    ):
                        if search_d == batch_dir or p.stem.lower() in batch_dir.name.lower():
                            cand_files.append(str(p))
                        if p.suffix.lower() == ".html" and search_d == batch_dir:
                            classic_v50_rel = f"../{p.name}"
        if cand_files:
            scanned_recs, _ = scan_json_data(cand_files)
            for rec in (scanned_recs or []):
                if isinstance(rec, dict):
                    if rec.get("index"):
                        auto_by_idx[int(rec["index"])] = rec
                    if rec.get("out_simple"):
                        auto_by_simple[rec["out_simple"]] = rec
    except Exception:
        pass

    cards_html = []
    for idx, (r, q) in enumerate(zip(rows, queue), 1):
        it = dict(q.get("item", {}) or {})
        mp4_name = r.get("video_xuat", "")
        img_png = r.get("anh_png", "")
        m_ch = re.match(r"^(\d+)", img_png or mp4_name)
        ch_num = int(m_ch.group(1)) if m_ch else idx

        # Nếu thiếu block_caption_desc, tự động nạp từ dữ liệu JSON vừa quét (ưu tiên khớp tên file chính xác trước khi khớp số thứ tự)
        if not it.get("block_caption_desc"):
             fallback_rec = auto_by_simple.get(simplify_name(strip_ext(mp4_name))) or auto_by_idx.get(ch_num) or {}
             for k_f, v_f in fallback_rec.items():
                 if v_f and not it.get(k_f):
                     it[k_f] = v_f

        full_mp4_path = str((output_dir / mp4_name).resolve())
        kenh_raw = it.get("channel_text") or r.get("kenh") or f"KÊNH {ch_num:02d}"
        kenh = html.escape(kenh_raw)
        title_raw = it.get("block_title") or it.get("title_text") or r.get("tieu_de") or strip_ext(mp4_name)
        title = html.escape(title_raw)
        body_raw = it.get("block_body") or ""
        outro_raw = it.get("block_outro") or ""
        sig_raw = it.get("block_sig") or ""

        # Chuẩn hóa lại Mô tả Caption (không lấy tiêu đề) & Hashtag đầy đủ
        desc_raw = str(it.get("block_caption_desc") or "").strip()
        tags_raw = str(it.get("block_hashtags") or "").strip()
        if not desc_raw or not tags_raw:
            raw_cap_src = it.get("caption_raw") or r.get("caption_dang_bai") or ""
            d_ext, t_ext, _ = _extract_caption_and_hashtags(
                {"caption": raw_cap_src, "description": it.get("description_text", "")},
                block_title=title_raw,
                block_body=body_raw,
                block_outro=outro_raw,
                block_sig=sig_raw,
            )
            if not desc_raw:
                desc_raw = d_ext
            if not tags_raw:
                tags_raw = t_ext

        # [1031 PRO] Bảo vệ tuyệt đối tại Dashboard: Không bao giờ để 2 kênh có cùng đoạn mở đầu mô tả Caption
        if idx == 1:
            _seen_dash_prefixes = set()
        _p1_key = re.sub(r"[^a-z0-9àáảãạăắằẳẵặâấầẩẫậđèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ]+", " ", desc_raw.lower()).strip()[:38]
        if (not desc_raw) or (_p1_key in _seen_dash_prefixes) or ("(kênh" in desc_raw.lower()):
            _fallback_r = auto_by_simple.get(simplify_name(strip_ext(mp4_name))) or auto_by_idx.get(ch_num) or {}
            _lines_list = it.get("lines") or _fallback_r.get("lines") or [ln.lstrip("👉 ").strip() for ln in body_raw.splitlines() if ln.strip()]
            _synth_item = {
                "title": [title_raw],
                "lines": _lines_list,
                "outro": outro_raw or _fallback_r.get("block_outro", ""),
                "sig": sig_raw or _fallback_r.get("block_sig", ""),
            }
            _new_full_cap = build_unique_rich_channel_caption(_synth_item, ch_num, batch_topic=batch_dir.name)
            _found_t = re.findall(r"#[^\s#.,;!?]+", _new_full_cap)
            desc_raw = re.sub(r"(?:^|\s)#[^\s#]+", " ", _new_full_cap).strip()
            desc_raw = re.sub(r"\n{3,}", "\n\n", desc_raw).strip()
            tags_raw = " ".join(_found_t) if _found_t else tags_raw
            _p1_key = re.sub(r"[^a-z0-9àáảãạăắằẳẵặâấầẩẫậđèéẻẽẹêếềểễệìíỉĩịòóỏõọôốồổỗộơớờởỡợùúủũụưứừửữựỳýỷỹỵ]+", " ", desc_raw.lower()).strip()[:38]
        if _p1_key:
            _seen_dash_prefixes.add(_p1_key)

        # Toàn bộ Caption Kênh = Mô tả Caption Nội Dung Kênh + Hashtag đầy đủ (KHÔNG LẤY TIÊU ĐỀ)
        caption = "\n\n".join(p for p in [desc_raw, tags_raw] if p.strip()).strip()
        caption_esc = html.escape(caption)

        status = r.get("ket_qua", "OK")
        badge_cls = "ok" if status in ("OK", "GIU_NGUYEN") else "err"
        status_label = "✅ HOÀN THÀNH" if status in ("OK", "GIU_NGUYEN") else f"⚠️ {status}"

        # 2 Khối chính cấu thành Caption đăng bài (data-in-caption="true": Mô tả Caption + Hashtag đầy đủ, KHÔNG tiêu đề)
        blocks_html = []
        if desc_raw.strip():
            blocks_html.append(f"""
              <div class="drag-block blk-desc" draggable="true" data-role="caption_desc" data-in-caption="true" data-prefix="">
                <div class="blk-hdr">
                  <span class="drag-handle" title="Nắm kéo để đổi thứ tự khối hoặc kéo thả thẳng sang Facebook">⠿ 📝 KHỐI MÔ TẢ CAPTION NỘI DUNG KÊNH (Đầy đủ mô tả, không lấy tiêu đề)</span>
                  <button type="button" class="btn-mini-copy" onclick="copyBlockText(this)">📋 Copy Mô Tả Caption</button>
                </div>
                <div class="blk-content" contenteditable="true" oninput="rebuildCaptionFromBlocks({idx})">{html.escape(desc_raw)}</div>
              </div>""")
        if tags_raw.strip():
            blocks_html.append(f"""
              <div class="drag-block blk-tags" draggable="true" data-role="tags" data-in-caption="true" data-prefix="">
                <div class="blk-hdr">
                  <span class="drag-handle" title="Nắm kéo để đổi thứ tự khối hoặc kéo thả thẳng sang Facebook">⠿ #️⃣ KHỐI HASHTAG ĐẦY ĐỦ</span>
                  <button type="button" class="btn-mini-copy" onclick="copyBlockText(this)">📋 Copy Hashtag</button>
                </div>
                <div class="blk-content" contenteditable="true" oninput="rebuildCaptionFromBlocks({idx})">{html.escape(tags_raw)}</div>
              </div>""")

        # Các khối phụ trên màn hình ảnh PNG (data-in-caption="false" để tra cứu/copy riêng, không tự chèn Tiêu đề vào Caption)
        extra_blocks_html = []
        if title_raw.strip():
            extra_blocks_html.append(f"""
              <div class="drag-block blk-title" draggable="true" data-role="title" data-in-caption="false" data-prefix="">
                <div class="blk-hdr">
                  <span class="drag-handle">⠿ 🎯 Khối Tiêu Đề Trên Ảnh (Copy riêng nếu cần, không gộp vào Caption)</span>
                  <button type="button" class="btn-mini-copy" onclick="copyBlockText(this)">📋 Copy Tiêu Đề</button>
                </div>
                <div class="blk-content" contenteditable="true">{html.escape(title_raw)}</div>
              </div>""")
        if body_raw.strip():
            extra_blocks_html.append(f"""
              <div class="drag-block blk-body" draggable="true" data-role="body" data-in-caption="false" data-prefix="">
                <div class="blk-hdr">
                  <span class="drag-handle">⠿ 📖 Khối Các Ý Trên Ảnh PNG</span>
                  <button type="button" class="btn-mini-copy" onclick="copyBlockText(this)">📋 Copy Các Ý</button>
                </div>
                <div class="blk-content" contenteditable="true">{html.escape(body_raw)}</div>
              </div>""")
        if outro_raw.strip() or sig_raw.strip():
            outro_sig_txt = "\n".join(p for p in [outro_raw, sig_raw] if p.strip())
            extra_blocks_html.append(f"""
              <div class="drag-block blk-outro" draggable="true" data-role="outro" data-in-caption="false" data-prefix="">
                <div class="blk-hdr">
                  <span class="drag-handle">⠿ 🌸 Khối Câu Chốt & Chữ Ký Trên Ảnh</span>
                  <button type="button" class="btn-mini-copy" onclick="copyBlockText(this)">📋 Copy Câu Chốt</button>
                </div>
                <div class="blk-content" contenteditable="true">{html.escape(outro_sig_txt)}</div>
              </div>""")

        extra_details_section = ""
        if extra_blocks_html:
            extra_details_section = f"""
              <details class="extra-blocks-wrap">
                <summary>📂 Xem / Copy riêng chữ trên ảnh PNG (Tiêu đề, Thân bài, Câu chốt — Tách biệt khỏi Caption)</summary>
                <div class="extra-blocks-list">
                  {"".join(extra_blocks_html)}
                </div>
              </details>"""

        # Xác định ảnh PNG chữ màn hình của kênh để hiển thị preview trực quan
        img_rel_path = f"../{img_png}" if (img_png and (batch_dir / img_png).exists()) else (img_png if (output_dir / img_png).exists() else "")
        if not img_rel_path and img_png:
            img_rel_path = f"../{img_png}"

        preview_media_html = f'''<img src="{html.escape(img_rel_path)}" class="preview-img" alt="{title}" onerror="this.style.display=\'none\'; this.nextElementSibling.style.display=\'block\';">
              <video src="{html.escape(mp4_name)}" style="display:none;" controls preload="metadata" loop muted></video>''' if img_rel_path else f'''<video src="{html.escape(mp4_name)}" controls preload="metadata" loop muted></video>'''

        cards_html.append(f"""
        <div class="card" id="card-{idx}" data-idx="{idx}" data-id="{html.escape(mp4_name)}" draggable="true">
          <div class="card-head">
            <div class="channel-badge-giant" title="Số thứ tự Kênh #{ch_num:02d}">
              <span class="ch-prefix">KÊNH</span>
              <span class="ch-number">{ch_num:02d}</span>
            </div>
            <div class="head-meta">
              <div class="kenh-title">📺 {kenh} — <span class="badge {badge_cls}">{status_label}</span></div>
              <div class="main-title" title="Tiêu đề nhận diện bài viết">🎯 {title}</div>
            </div>
            <label class="posted-lbl">
              <input type="checkbox" data-mp4="{html.escape(mp4_name)}" onchange="togglePosted(this.dataset.mp4, this.checked)">
              <span>✅ ĐÃ ĐĂNG LÊN REELS</span>
            </label>
          </div>

          <div class="card-body">
            <div class="video-col">
              {preview_media_html}
              <button type="button" class="btn-action btn-path" data-val="{html.escape(full_mp4_path)}" onclick="copyFromAttr(this, 'data-val', 'Đường dẫn Video Kênh {ch_num:02d}')">
                📂 Copy Đường Dẫn Video
              </button>
              <button type="button" class="btn-action btn-fn" data-val="{html.escape(mp4_name)}" onclick="copyFromAttr(this, 'data-val', 'Tên file MP4 Kênh {ch_num:02d}')">
                🎞️ Copy Tên File MP4
              </button>
            </div>

            <div class="info">
              <div class="cap-label">📝 DUY NHẤT KHỐI CAPTION MÔ TẢ ĐẦY ĐỦ KÊNH {ch_num:02d} (Bấm Copy hoặc Nắm Kéo Thả sang Reels):</div>
              <textarea id="cap-{idx}" rows="8" draggable="true" ondragstart="onDragPlainText(event, this.value)">{caption_esc}</textarea>

              <div class="btn-row-bottom">
                <button type="button" class="btn-cap" onclick="copyTextareaById(this, 'cap-{idx}', 'TOÀN BỘ CAPTION KÊNH {ch_num:02d}')">
                  📋 BẤM COPY TOÀN BỘ CAPTION KÊNH {ch_num:02d}
                </button>
                <button type="button" class="btn-select-all" onclick="selectTextareaById('cap-{idx}')">
                  🔍 Bôi Đen Để Kéo Thả
                </button>
              </div>
            </div>
          </div>
        </div>""")

    ver_dash_path = _next_versioned_filepath(output_dir, "Bang_Dang_Bai_Facebook_Reels", ".html", min_ver=2)
    html_doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Bảng Copy Caption & Kéo Thả Đăng Bài Facebook Reels ({len(rows)} Kênh) — {ver_dash_path.stem}</title>
<style>
  :root {{
    --ui-zoom: 1;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    background: #070b14;
    color: #f0f6fc;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    margin: 0;
    padding: 20px 26px 60px 26px;
    zoom: var(--ui-zoom);
  }}
  .top-header {{
    background: linear-gradient(135deg, #111a2e 0%, #1b2845 100%);
    border: 2px solid #00b4d8;
    border-radius: 16px;
    padding: 18px 24px;
    margin-bottom: 22px;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.5);
    position: sticky;
    top: 10px;
    z-index: 1000;
  }}
  .hdr-left h1 {{
    margin: 0 0 6px 0;
    font-size: 24px;
    color: #ffd166;
    text-shadow: 0 2px 8px rgba(0,0,0,0.6);
  }}
  .hdr-left .sub {{
    color: #90e0ef;
    font-size: 14.5px;
    font-weight: 600;
  }}
  .hdr-controls {{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 10px;
  }}
  .ctrl-btn, .ctrl-select, .ctrl-search {{
    background: #1e293b;
    color: #f8fafc;
    border: 1px solid #475569;
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 14px;
    font-weight: 700;
  }}
  .ctrl-search {{ width: 240px; color: #ffd166; }}
  .ctrl-btn {{ cursor: pointer; transition: all 0.15s; }}
  .ctrl-btn:hover {{ background: #334155; border-color: #38bdf8; transform: translateY(-1px); }}
  .ctrl-btn.active {{ background: #0284c7; border-color: #7dd3fc; }}

  .grid {{
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(620px, 1fr));
    gap: 22px;
  }}
  .card {{
    background: #111827;
    border: 2px solid #2dd4bf;
    border-radius: 16px;
    padding: 18px;
    transition: transform 0.18s, box-shadow 0.18s, opacity 0.2s, border-color 0.2s;
    box-shadow: 0 8px 24px rgba(0,0,0,0.45);
  }}
  .card:hover {{
    border-color: #ffd166;
    box-shadow: 0 12px 32px rgba(255, 209, 102, 0.18);
  }}
  .card.dragging-card {{
    opacity: 0.45;
    border: 3px dashed #f59e0b;
    transform: scale(0.98);
  }}
  .card.posted {{
    opacity: 0.48;
    border-color: #22c55e;
    background: #0b131e;
  }}

  /* HUY HIỆU SỐ THỨ TỰ KÊNH SIÊU TO, RÕ NÉT, NỔI BẬT */
  .card-head {{
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 16px;
    padding-bottom: 12px;
    border-bottom: 2px solid #1f2937;
    cursor: grab;
  }}
  .channel-badge-giant {{
    background: linear-gradient(135deg, #ff6b00 0%, #ff0055 100%);
    color: #ffffff;
    border: 3px solid #ffd166;
    border-radius: 14px;
    padding: 6px 18px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    min-width: 110px;
    box-shadow: 0 6px 18px rgba(255, 107, 0, 0.45);
    flex-shrink: 0;
  }}
  .channel-badge-giant .ch-prefix {{
    font-size: 13px;
    font-weight: 900;
    letter-spacing: 2px;
    color: #ffe8a3;
    line-height: 1.1;
  }}
  .channel-badge-giant .ch-number {{
    font-size: 44px;
    font-weight: 900;
    line-height: 1.05;
    color: #ffffff;
    text-shadow: 0 3px 8px rgba(0,0,0,0.65);
  }}
  .head-meta {{
    flex: 1;
    min-width: 0;
  }}
  .kenh-title {{
    font-size: 20px;
    font-weight: 900;
    color: #38bdf8;
    margin-bottom: 4px;
  }}
  .card-drag-tip {{
    font-size: 12.5px;
    color: #94a3b8;
    font-weight: 600;
  }}
  .badge {{
    padding: 4px 10px;
    border-radius: 99px;
    font-size: 13px;
    font-weight: 800;
  }}
  .badge.ok {{ background: #064e3b; color: #34d399; border: 1px solid #10b981; }}
  .badge.err {{ background: #7f1d1d; color: #fca5a5; border: 1px solid #ef4444; }}
  .posted-lbl {{
    background: #064e3b;
    border: 2px solid #10b981;
    padding: 10px 14px;
    border-radius: 12px;
    cursor: pointer;
    color: #6ee7b7;
    font-weight: 900;
    font-size: 14px;
    display: flex;
    align-items: center;
    gap: 8px;
    user-select: none;
    flex-shrink: 0;
  }}
  .posted-lbl input {{
    width: 20px;
    height: 20px;
    cursor: pointer;
  }}

  .card-body {{
    display: flex;
    gap: 16px;
    align-items: flex-start;
  }}
  .video-col {{
    width: 175px;
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  video {{
    width: 175px;
    height: 310px;
    object-fit: cover;
    border-radius: 12px;
    background: #000;
    border: 2px solid #334155;
  }}
  .btn-action {{
    width: 100%;
    padding: 9px 8px;
    border-radius: 8px;
    border: 1px solid #38bdf8;
    background: #0f172a;
    color: #7dd3fc;
    font-weight: 800;
    font-size: 12.5px;
    cursor: pointer;
    transition: all 0.15s;
  }}
  .btn-action:hover {{
    background: #0284c7;
    color: #fff;
  }}

  .info {{
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 10px;
  }}
  .main-title {{
    font-weight: 900;
    font-size: 17px;
    color: #ffd166;
    background: #1e293b;
    padding: 8px 12px;
    border-radius: 10px;
    border-left: 5px solid #f59e0b;
    cursor: grab;
  }}
  .fn-row code {{
    display: block;
    background: #090d16;
    padding: 7px 10px;
    border-radius: 8px;
    font-size: 13px;
    color: #a5f3fc;
    border: 1px solid #1e293b;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    cursor: grab;
  }}

  /* KHỐI KÉO THẢ NỘI DUNG (DRAG & DROP CONTENT BLOCKS) */
  .blocks-title-bar {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 12.5px;
    font-weight: 800;
    color: #cbd5e1;
    margin-top: 2px;
  }}
  .btn-rebuild {{
    background: #3b82f6;
    color: #fff;
    border: none;
    border-radius: 6px;
    padding: 4px 10px;
    font-size: 12px;
    font-weight: 800;
    cursor: pointer;
  }}
  .blocks-container {{
    display: flex;
    flex-direction: column;
    gap: 8px;
    background: #090d16;
    padding: 10px;
    border-radius: 12px;
    border: 1px dashed #334155;
  }}
  .drag-block {{
    border-radius: 10px;
    padding: 8px 10px;
    border: 1px solid #334155;
    background: #161f33;
    transition: transform 0.12s, border-color 0.12s;
  }}
  .drag-block:hover {{
    border-color: #60a5fa;
  }}
  .drag-block.dragging-blk {{
    opacity: 0.4;
    border: 2px dashed #ffd166;
  }}
  .blk-desc {{ border-left: 4px solid #10b981; }}
  .blk-title {{ border-left: 4px solid #f59e0b; }}
  .blk-body {{ border-left: 4px solid #3b82f6; }}
  .blk-outro {{ border-left: 4px solid #ec4899; }}
  .blk-sig {{ border-left: 4px solid #8b5cf6; }}
  .blk-tags {{ border-left: 4px solid #06b6d4; }}

  .extra-blocks-wrap {{
    background: #0d1424;
    border: 1px dashed #334155;
    border-radius: 10px;
    padding: 6px 10px;
    margin-top: 2px;
  }}
  .extra-blocks-wrap summary {{
    font-size: 12px;
    font-weight: 800;
    color: #94a3b8;
    cursor: pointer;
    user-select: none;
  }}
  .extra-blocks-wrap summary:hover {{
    color: #ffd166;
  }}
  .extra-blocks-list {{
    display: flex;
    flex-direction: column;
    gap: 6px;
    margin-top: 8px;
  }}

  .ctrl-btn-dl {{
    background: linear-gradient(135deg, #f59e0b, #d97706);
    color: #fff;
    border: 1px solid #fde68a;
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 13.5px;
    font-weight: 900;
    cursor: pointer;
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}
  .ctrl-btn-dl:hover {{
    filter: brightness(1.1);
  }}
  .ctrl-btn-v50 {{
    background: linear-gradient(135deg, #0984e3, #6c5ce7);
    color: #fff;
    border: 1px solid #93c5fd;
    border-radius: 10px;
    padding: 9px 14px;
    font-size: 13.5px;
    font-weight: 900;
    cursor: pointer;
    text-decoration: none;
    display: inline-flex;
    align-items: center;
    gap: 6px;
  }}
  .ctrl-btn-v50:hover {{
    filter: brightness(1.12);
  }}

  .blk-hdr {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 4px;
  }}
  .drag-handle {{
    font-size: 12px;
    font-weight: 900;
    color: #93c5fd;
    cursor: grab;
    user-select: none;
  }}
  .btn-mini-copy {{
    background: #1e293b;
    color: #e2e8f0;
    border: 1px solid #475569;
    border-radius: 6px;
    padding: 3px 8px;
    font-size: 11.5px;
    font-weight: 800;
    cursor: pointer;
  }}
  .btn-mini-copy:hover {{
    background: #10b981;
    color: #052e16;
    border-color: #34d399;
  }}
  .blk-content {{
    font-size: 13.5px;
    line-height: 1.45;
    color: #f1f5f9;
    white-space: pre-wrap;
    outline: none;
    padding: 4px 6px;
    border-radius: 6px;
    background: rgba(0,0,0,0.25);
  }}
  .blk-content:focus {{
    background: #0f172a;
    box-shadow: 0 0 0 2px #38bdf8;
  }}

  .cap-label {{
    font-size: 13px;
    font-weight: 900;
    color: #4ade80;
    margin-top: 2px;
  }}
  textarea {{
    width: 100%;
    background: #050811;
    color: #f8fafc;
    border: 2px solid #334155;
    border-radius: 10px;
    padding: 10px;
    font-size: 14px;
    line-height: 1.5;
    resize: vertical;
    font-family: inherit;
    font-weight: 600;
  }}
  textarea:focus {{
    border-color: #22c55e;
    outline: none;
  }}

  .btn-row-bottom {{
    display: flex;
    gap: 10px;
    align-items: center;
  }}
  .btn-cap {{
    flex: 1;
    background: linear-gradient(135deg, #10b981 0%, #059669 100%);
    color: #ffffff;
    padding: 13px 16px;
    font-size: 15.5px;
    font-weight: 900;
    border: 2px solid #6ee7b7;
    border-radius: 12px;
    cursor: pointer;
    box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35);
    transition: all 0.15s;
  }}
  .btn-cap:hover {{
    filter: brightness(1.12);
    transform: translateY(-1px);
  }}
  .btn-cap.copied-ok {{
    background: linear-gradient(135deg, #f59e0b 0%, #d97706 100%);
    border-color: #fde68a;
    color: #fff;
  }}
  .btn-select-all {{
    background: #334155;
    color: #f8fafc;
    padding: 13px 14px;
    font-size: 13.5px;
    font-weight: 800;
    border: 1px solid #64748b;
    border-radius: 12px;
    cursor: pointer;
  }}
  .btn-select-all:hover {{
    background: #475569;
  }}

  /* TOAST THÔNG BÁO NỔI KHI COPY */
  #copyToast {{
    position: fixed;
    bottom: 24px;
    right: 24px;
    background: linear-gradient(135deg, #059669, #10b981);
    color: #ffffff;
    border: 2px solid #a7f3d0;
    border-radius: 14px;
    padding: 14px 24px;
    font-size: 16px;
    font-weight: 900;
    box-shadow: 0 12px 32px rgba(0,0,0,0.65);
    z-index: 99999;
    display: none;
    animation: popIn 0.2s ease-out;
  }}
  @keyframes popIn {{
    from {{ transform: translateY(20px) scale(0.95); opacity: 0; }}
    to {{ transform: translateY(0) scale(1); opacity: 1; }}
  }}
</style>
</head>
<body>
  <div class="top-header">
    <div class="hdr-left">
      <h1>🚀 BẢNG COPY CAPTION & KÉO THẢ ĐĂNG BÀI FACEBOOK REELS ({len(rows)} KÊNH)</h1>
      <div class="sub">
        ✨ Phiên bản: <b>{ver_dash_path.name}</b> &nbsp;|&nbsp;
        📋 Bấm 1 chạm <b>COPY TOÀN BỘ CAPTION KÊNH (Mô tả + Hashtag đầy đủ, Không lấy tiêu đề)</b> &nbsp;|&nbsp;
        ✋ <b>Kéo & Thả (Drag & Drop)</b> dễ dàng!
      </div>
    </div>
    <div class="hdr-controls">
      <input type="text" id="searchInp" class="ctrl-search" placeholder="🔍 Tìm số Kênh (VD: 05) hoặc từ khóa..." oninput="filterCards()">
      <button type="button" class="ctrl-btn active" id="flt-all" onclick="setFilterMode('all')">Tất cả ({len(rows)})</button>
      <button type="button" class="ctrl-btn" id="flt-unposted" onclick="setFilterMode('unposted')">⏳ Chưa đăng</button>
      <button type="button" class="ctrl-btn" id="flt-posted" onclick="setFilterMode('posted')">✅ Đã đăng</button>
      <button type="button" class="ctrl-btn-dl" onclick="downloadCurrentHtml('{ver_dash_path.name}')" title="Tải về máy file .HTML Bảng Copy Caption này">💾 Tải Về File .HTML Này</button>
      <a class="ctrl-btn-v50" href="{html.escape(classic_v50_rel)}" target="_blank" title="Mở file .HTML Công Cụ Chữ V50 (Giống phiên bản cũ)">📜 Mở / Tải File .HTML Bản Cũ (V50)</a>
      <button type="button" class="ctrl-btn" onclick="stepDashboardZoom(-0.1)" title="Thu nhỏ giao diện (Ctrl + '-')">➖</button>
      <select id="zoomSel" class="ctrl-select" onchange="setDashboardZoom(parseFloat(this.value))" title="Tuỳ chỉnh kích thước chữ & giao diện (Phím tắt: Ctrl + '+' / Ctrl + '-')">
        <option value="0.75">🔍 Cỡ: 75%</option>
        <option value="0.85">🔍 Cỡ: 85%</option>
        <option value="0.9">🔍 Cỡ: 90%</option>
        <option value="1" selected>🔍 Cỡ: 100% (Chuẩn)</option>
        <option value="1.1">🔍 Cỡ: 110% (To rõ)</option>
        <option value="1.2">🔍 Cỡ: 120% (Rất to)</option>
        <option value="1.35">🔍 Cỡ: 135% (Siêu to)</option>
        <option value="1.5">🔍 Cỡ: 150%</option>
      </select>
      <button type="button" class="ctrl-btn" onclick="stepDashboardZoom(0.1)" title="Phóng to giao diện (Ctrl + '+')">➕</button>
    </div>
  </div>

  <div class="grid" id="cardsGrid">{"".join(cards_html)}</div>
  <div id="copyToast">✅ ĐÃ COPY THÀNH CÔNG!</div>

<script>
let CURRENT_FILTER = 'all';
let toastTimer = null;
let CURRENT_UI_ZOOM = parseFloat(localStorage.getItem('reels_dash_zoom') || '1') || 1;

function setDashboardZoom(val) {{
  CURRENT_UI_ZOOM = Math.min(1.75, Math.max(0.65, Math.round(val * 100) / 100));
  document.documentElement.style.setProperty('--ui-zoom', String(CURRENT_UI_ZOOM));
  try {{ localStorage.setItem('reels_dash_zoom', String(CURRENT_UI_ZOOM)); }} catch(e) {{}}
  const sel = document.getElementById('zoomSel');
  if (sel) {{
    let matched = false;
    for (const opt of sel.options) {{
      if (Math.abs(parseFloat(opt.value) - CURRENT_UI_ZOOM) < 0.03) {{
        sel.value = opt.value;
        matched = true;
        break;
      }}
    }}
    if (!matched) {{
      let customOpt = document.getElementById('zoomOptCustom');
      if (!customOpt) {{
        customOpt = document.createElement('option');
        customOpt.id = 'zoomOptCustom';
        sel.appendChild(customOpt);
      }}
      customOpt.value = String(CURRENT_UI_ZOOM);
      customOpt.textContent = '🔍 Cỡ: ' + Math.round(CURRENT_UI_ZOOM * 100) + '%';
      sel.value = customOpt.value;
    }}
  }}
  showToast('🔍 Thu phóng giao diện: ' + Math.round(CURRENT_UI_ZOOM * 100) + '%');
}}

function stepDashboardZoom(delta) {{
  setDashboardZoom(CURRENT_UI_ZOOM + delta);
}}

window.addEventListener('keydown', function(e) {{
  if (e.ctrlKey || e.metaKey) {{
    if (e.key === '+' || e.key === '=' || e.code === 'Equal' || e.code === 'NumpadAdd') {{
      e.preventDefault();
      stepDashboardZoom(0.1);
    }} else if (e.key === '-' || e.key === '_' || e.code === 'Minus' || e.code === 'NumpadSubtract') {{
      e.preventDefault();
      stepDashboardZoom(-0.1);
    }} else if (e.key === '0' || e.code === 'Digit0' || e.code === 'Numpad0') {{
      e.preventDefault();
      setDashboardZoom(1.0);
    }}
  }}
}});
if (CURRENT_UI_ZOOM !== 1) {{
  setTimeout(() => setDashboardZoom(CURRENT_UI_ZOOM), 50);
}}

function downloadCurrentHtml(defaultFileName) {{
  try {{
    const htmlContent = '<!DOCTYPE html>\\n' + document.documentElement.outerHTML;
    const blob = new Blob([htmlContent], {{ type: 'text/html;charset=utf-8' }});
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = defaultFileName || 'Bang_Dang_Bai_Facebook_Reels.html';
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
    showToast('💾 Đã tải xuống file HTML: ' + (defaultFileName || 'Bang_Dang_Bai_Facebook_Reels.html'));
  }} catch (e) {{
    alert('Lỗi khi tải file HTML: ' + e.message);
  }}
}}

function showToast(msg) {{
  const t = document.getElementById('copyToast');
  if (!t) return;
  t.textContent = msg;
  t.style.display = 'block';
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => {{ t.style.display = 'none'; }}, 2200);
}}

/* CƠ CHẾ COPY KÉP (DUAL CLIPBOARD ENGINE): Chạy 100% ngay cả trên giao thức file:/// */
function universalCopyText(text, btnEl, labelInfo) {{
  const cleanText = String(text || '');
  let copiedOk = false;

  function onCopySuccess() {{
    if (copiedOk) return;
    copiedOk = true;
    if (btnEl) {{
      const origHtml = btnEl.dataset.origHtml || btnEl.innerHTML;
      btnEl.dataset.origHtml = origHtml;
      btnEl.innerHTML = '✅ ĐÃ COPY ' + (labelInfo || 'THÀNH CÔNG') + '!';
      btnEl.classList.add('copied-ok');
      setTimeout(() => {{
        btnEl.innerHTML = origHtml;
        btnEl.classList.remove('copied-ok');
      }}, 1800);
    }}
    showToast('✅ Đã Copy vào bộ nhớ tạm: ' + (labelInfo || 'Nội dung'));
  }}

  // Tầng 1: Dùng textarea ẩn + document.execCommand('copy') (Hoạt động 100% trên file:/// local HTML)
  try {{
    const ta = document.createElement('textarea');
    ta.value = cleanText;
    ta.setAttribute('readonly', '');
    ta.style.position = 'fixed';
    ta.style.top = '-9999px';
    ta.style.left = '-9999px';
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    ta.setSelectionRange(0, cleanText.length);
    const ok = document.execCommand('copy');
    document.body.removeChild(ta);
    if (ok) onCopySuccess();
  }} catch (err) {{}}

  // Tầng 2: Đồng thời ghi qua navigator.clipboard nếu trình duyệt cho phép
  if (navigator.clipboard && navigator.clipboard.writeText) {{
    navigator.clipboard.writeText(cleanText).then(() => {{
      onCopySuccess();
    }}).catch(() => {{}});
  }}
}}

function copyTextareaById(btnEl, textareaId, labelInfo) {{
  const ta = document.getElementById(textareaId);
  if (!ta) return;
  universalCopyText(ta.value, btnEl, labelInfo);
}}

function selectTextareaById(textareaId) {{
  const ta = document.getElementById(textareaId);
  if (!ta) return;
  ta.focus();
  ta.select();
  showToast('✋ Đã bôi đen toàn bộ Caption! Bạn có thể nắm chuột kéo thả thẳng sang Facebook.');
}}

function copyFromAttr(btnEl, attrName, labelInfo) {{
  const val = btnEl.getAttribute(attrName) || '';
  universalCopyText(val, btnEl, labelInfo);
}}

function copyBlockText(btnEl) {{
  const blk = btnEl.closest('.drag-block');
  if (!blk) return;
  const contentEl = blk.querySelector('.blk-content');
  const txt = contentEl ? contentEl.innerText.trim() : '';
  universalCopyText(txt, btnEl, 'Khối nội dung');
}}

function onDragPlainText(ev, txt) {{
  if (ev.dataTransfer) {{
    ev.dataTransfer.setData('text/plain', String(txt || '').trim());
    ev.dataTransfer.effectAllowed = 'copyMove';
  }}
}}

/* TỰ ĐỘNG GHÉP LẠI CAPTION THEO THỨ TỰ KHỐI ĐÃ KÉO THẢ (CHỈ GỘP MÔ TẢ CAPTION + HASHTAG, KHÔNG LẤY TIÊU ĐỀ) */
function rebuildCaptionFromBlocks(cardIdx, notifyToast) {{
  const container = document.getElementById('blocks-' + cardIdx);
  const ta = document.getElementById('cap-' + cardIdx);
  if (!container || !ta) return;
  const parts = [];
  container.querySelectorAll('.drag-block[data-in-caption="true"]').forEach(blk => {{
    const prefix = blk.getAttribute('data-prefix') || '';
    const contentEl = blk.querySelector('.blk-content');
    const txt = contentEl ? contentEl.innerText.trim() : '';
    if (txt) {{
      parts.push(prefix && !txt.startsWith(prefix.trim()) ? (prefix + txt) : txt);
    }}
  }});
  ta.value = parts.join('\\n\\n');
  if (notifyToast) {{
    showToast('🔄 Đã ghép lại Caption Kênh ' + String(cardIdx).padStart(2, '0') + ' (Mô tả + Hashtag đầy đủ, không lấy tiêu đề)!');
  }}
}}

/* KÉO & THẢ CÁC KHỐI NỘI DUNG BÊN TRONG TỪNG KÊNH (BLOCK DRAG & DROP) */
let draggedBlock = null;
document.addEventListener('dragstart', function(ev) {{
  const blk = ev.target.closest('.drag-block');
  if (blk) {{
    draggedBlock = blk;
    blk.classList.add('dragging-blk');
    const contentEl = blk.querySelector('.blk-content');
    const txt = contentEl ? contentEl.innerText.trim() : '';
    if (ev.dataTransfer) {{
      ev.dataTransfer.setData('text/plain', txt);
      ev.dataTransfer.effectAllowed = 'copyMove';
    }}
    ev.stopPropagation();
    return;
  }}
  const card = ev.target.closest('.card');
  if (card && ev.target.closest('.card-head')) {{
    draggedCard = card;
    card.classList.add('dragging-card');
    if (ev.dataTransfer) {{
      const ta = card.querySelector('textarea');
      ev.dataTransfer.setData('text/plain', ta ? ta.value : '');
      ev.dataTransfer.effectAllowed = 'move';
    }}
  }}
}});

document.addEventListener('dragend', function(ev) {{
  if (draggedBlock) {{
    draggedBlock.classList.remove('dragging-blk');
    const parentContainer = draggedBlock.closest('.blocks-container');
    if (parentContainer) {{
      const m = parentContainer.id.match(/blocks-(\\d+)/);
      if (m) rebuildCaptionFromBlocks(parseInt(m[1], 10), true);
    }}
    draggedBlock = null;
  }}
  if (draggedCard) {{
    draggedCard.classList.remove('dragging-card');
    draggedCard = null;
  }}
}});

document.querySelectorAll('.blocks-container').forEach(container => {{
  container.addEventListener('dragover', function(ev) {{
    if (!draggedBlock) return;
    ev.preventDefault();
    const afterElement = getDragAfterElement(container, ev.clientY, '.drag-block:not(.dragging-blk)');
    if (afterElement == null) {{
      container.appendChild(draggedBlock);
    }} else {{
      container.insertBefore(draggedBlock, afterElement);
    }}
  }});
}});

/* KÉO & THẢ ĐỔI VỊ TRÍ THẺ KÊNH (CARD DRAG & DROP) */
let draggedCard = null;
const gridEl = document.getElementById('cardsGrid');
if (gridEl) {{
  gridEl.addEventListener('dragover', function(ev) {{
    if (!draggedCard) return;
    ev.preventDefault();
    const targetCard = ev.target.closest('.card:not(.dragging-card)');
    if (targetCard && targetCard !== draggedCard) {{
      const rect = targetCard.getBoundingClientRect();
      const after = (ev.clientY - rect.top) > (rect.height / 2);
      if (after) {{
        targetCard.after(draggedCard);
      }} else {{
        targetCard.before(draggedCard);
      }}
    }}
  }});
}}

function getDragAfterElement(container, y, selector) {{
  const draggableElements = [...container.querySelectorAll(selector)];
  return draggableElements.reduce((closest, child) => {{
    const box = child.getBoundingClientRect();
    const offset = y - box.top - box.height / 2;
    if (offset < 0 && offset > closest.offset) {{
      return {{ offset: offset, element: child }};
    }} else {{
      return closest;
    }}
  }}, {{ offset: Number.NEGATIVE_INFINITY }}).element;
}}

/* ĐÁNH DẤU ĐÃ ĐĂNG & LỌC KÊNH */
function togglePosted(id, checked) {{
  localStorage.setItem('reels_posted_' + id, checked ? '1' : '0');
  document.querySelectorAll('.card').forEach(c => {{
    if (c.dataset.id === id) c.classList.toggle('posted', checked);
  }});
  filterCards();
}}

function setFilterMode(mode) {{
  CURRENT_FILTER = mode;
  ['all', 'unposted', 'posted'].forEach(m => {{
    const btn = document.getElementById('flt-' + m);
    if (btn) btn.classList.toggle('active', m === mode);
  }});
  filterCards();
}}

function filterCards() {{
  const q = (document.getElementById('searchInp')?.value || '').trim().toLowerCase();
  document.querySelectorAll('.card').forEach(c => {{
    const isPosted = c.classList.contains('posted');
    let matchMode = true;
    if (CURRENT_FILTER === 'unposted' && isPosted) matchMode = false;
    if (CURRENT_FILTER === 'posted' && !isPosted) matchMode = false;
    let matchQuery = true;
    if (q) {{
      const textContent = (c.innerText || '') + ' ' + (c.querySelector('textarea')?.value || '');
      matchQuery = textContent.toLowerCase().includes(q);
    }}
    c.style.display = (matchMode && matchQuery) ? '' : 'none';
  }});
}}

window.addEventListener('DOMContentLoaded', () => {{
  document.querySelectorAll('.card').forEach(c => {{
    const id = c.dataset.id;
    const isPosted = localStorage.getItem('reels_posted_' + id) === '1';
    if (isPosted) {{
      c.classList.add('posted');
      const cb = c.querySelector('input[type="checkbox"]');
      if (cb) cb.checked = true;
    }}
  }});
}});
</script>
</body>
</html>"""
    with open(to_safe_win_path(output_dir / "Bang_Dang_Bai_Facebook_Reels.html"), "w", encoding="utf-8") as f:
        f.write(html_doc)
    with open(to_safe_win_path(ver_dash_path), "w", encoding="utf-8") as f:
        f.write(html_doc)


CLI_TARGET_FILE = None
CLI_ALL_ORPHANS = False
CLI_VIDEO_FOLDER = None


def _parse_cli_overrides():
    """Hỗ trợ truyền tham số từ Studio Pro GUI hoặc dòng lệnh: --duration, --crossfade, --fps, --scale, --file, --video-folder, --auto."""
    global TARGET_DURATION, CROSSFADE_SEC, TARGET_FPS, OUTPUT_SCALE, AUTO_CONFIRM, COLLECT_DOWNLOADS, CLI_TARGET_FILE, CLI_VIDEO_FOLDER, CLI_ALL_ORPHANS
    if os.environ.get("REELS_AUTO_CONFIRM") == "1":
        AUTO_CONFIRM = True
    try:
        if not sys.stdin or not sys.stdin.isatty():
            AUTO_CONFIRM = True
    except Exception:
        AUTO_CONFIRM = True

    argv = sys.argv[1:]
    normalized_argv = []
    for raw_arg in argv:
        if raw_arg.startswith("--") and "=" in raw_arg:
            k, v = raw_arg.split("=", 1)
            normalized_argv.extend([k, v])
        else:
            normalized_argv.append(raw_arg)

    i = 0
    while i < len(normalized_argv):
        arg = normalized_argv[i]
        if arg in ("--duration", "-d") and i + 1 < len(normalized_argv):
            try:
                TARGET_DURATION = max(4.0, min(180.0, float(normalized_argv[i + 1])))
            except ValueError:
                pass
            i += 2
        elif arg in ("--jumping-box", "--hop-nhay"):
            ENABLE_JUMPING_BOX = True
            i += 1
        elif arg in ("--no-jumping-box", "--tat-hop-nhay"):
            ENABLE_JUMPING_BOX = False
            i += 1
        elif arg in ("--crossfade", "-x") and i + 1 < len(normalized_argv):
            try:
                CROSSFADE_SEC = max(0.4, min(4.0, float(normalized_argv[i + 1])))
            except ValueError:
                pass
            i += 2
        elif arg in ("--fps", "-f") and i + 1 < len(normalized_argv):
            try:
                TARGET_FPS = int(float(normalized_argv[i + 1]))
            except ValueError:
                pass
            i += 2
        elif arg in ("--scale", "-s") and i + 1 < len(normalized_argv):
            try:
                OUTPUT_SCALE = 2 if int(float(normalized_argv[i + 1])) >= 2 else 1
            except ValueError:
                pass
            i += 2
        elif arg in ("--file", "--data-file") and i + 1 < len(normalized_argv):
            CLI_TARGET_FILE = normalized_argv[i + 1].strip()
            i += 2
        elif arg in ("--all-orphans", "--orphans"):
            CLI_ALL_ORPHANS = True
            i += 1
        elif arg in ("--video-folder", "--video-dir", "-vd") and i + 1 < len(normalized_argv):
            CLI_VIDEO_FOLDER = normalized_argv[i + 1].strip()
            i += 2
        elif arg == "--auto":
            AUTO_CONFIRM = True
            i += 1
        elif arg == "--no-collect":
            COLLECT_DOWNLOADS = False
            i += 1
        else:
            i += 1

    if not CLI_VIDEO_FOLDER:
        env_vd = os.environ.get("REELS_VIDEO_SOURCE_DIR", "").strip()
        if env_vd and Path(env_vd).exists():
            CLI_VIDEO_FOLDER = env_vd


def _auto_collect_from_downloads_if_needed(folder_path: Path):
    """Tự động CẮT & CHUYỂN (Cut/Move) ảnh .png, file .html/.json và video nền Google Flow .mp4 mới tải từ Downloads về thư mục lô."""
    if not COLLECT_DOWNLOADS:
        return
    try:
        parent_dir = str(folder_path.resolve().parent)
        cur_dir = str(folder_path.resolve())
        for p in (cur_dir, parent_dir):
            if p not in sys.path:
                sys.path.insert(0, p)
        import ai_reels_brain
        res = ai_reels_brain.smart_collect_from_downloads_to_batch(folder_path, lookback_hours=72.0, move_files=True)
        c_png = len(res.get("collected_pngs", []))
        c_mp4 = len(res.get("collected_mp4s", []))
        c_html = len(res.get("collected_html_json", []))
        if c_png or c_mp4 or c_html:
            print(f"✂️ Đã tự động CẮT & CHUYỂN (Cut/Move) từ Downloads về Folder [{folder_path.resolve().name}]: "
                  f"+{c_png} ảnh PNG, +{c_mp4} video Google Flow MP4, +{c_html} file kịch bản.", flush=True)
    except Exception:
        pass


def rebuild_dashboard_only(folder_path: Path = Path(".")):
    """Tái tạo nhanh Bang_Dang_Bai_Facebook_Reels.html với Caption độc bản 100% cho Lô đã xuất video."""
    folder_path = Path(folder_path).resolve()
    output_dir = folder_path / OUTPUT_SUBDIR
    if not output_dir.exists():
        return False
    target_files = [
        str(p) for p in sorted(folder_path.glob("*"))
        if p.is_file() and p.suffix.lower() in (".json", ".html") and not _is_ignored_tool_or_system_file(p.name)
    ]
    for tf in target_files:
        if tf.lower().endswith(".json"):
            ensure_unique_rich_captions_in_json_file(Path(tf), batch_topic=folder_path.name)
    mapping_data, _ = scan_json_data(target_files) if target_files else ([], "")
    mapping_data = mapping_data or []
    by_simple = {d["out_simple"]: d for d in mapping_data if isinstance(d, dict) and d.get("out_simple")}
    by_idx = {int(d["index"]): d for d in mapping_data if isinstance(d, dict) and d.get("index")}

    report_json = output_dir / "Bao_Cao_Ghep_Cap.json"
    rows = []
    if report_json.exists():
        try:
            rows = json.loads(report_json.read_text(encoding="utf-8"))
        except Exception:
            rows = []
    if not rows:
        for idx_m, mp4_p in enumerate(sorted(output_dir.glob("*.mp4")), 1):
            rows.append({
                "anh_png": f"{mp4_p.stem}.png",
                "nguon_du_lieu": "JSON",
                "video_nen": "",
                "video_xuat": mp4_p.name,
                "cach_ghep": "AUTO",
                "lan_dung_video": "1/1",
                "bien_the": "goc",
                "diem_khop": 1.0,
                "do_chenh": 1.0,
                "tu_khoa_khop": "",
                "ket_qua": "OK",
            })
    if not rows:
        return False
    queue = []
    for idx_r, r in enumerate(rows, 1):
        mp4_name = r.get("video_xuat", "")
        m_ch = re.match(r"^(\d+)", r.get("anh_png", "") or mp4_name)
        ch_num = int(m_ch.group(1)) if m_ch else idx_r
        rec = by_simple.get(simplify_name(strip_ext(mp4_name))) or by_idx.get(ch_num) or {}
        it = dict(rec)
        it["png"] = folder_path / (r.get("anh_png") or f"{strip_ext(mp4_name)}.png")
        it["mp4_target"] = mp4_name
        it["source"] = r.get("nguon_du_lieu", "JSON")
        queue.append({"item": it, "j": idx_r - 1, "final": r.get("cach_ghep", "AUTO"), "vid_idx": 0, "alts": [], "score": 1.0, "margin": 1.0})
    _write_posting_dashboard(output_dir, rows, queue)
    print(f"🚀 Đã cập nhật Bảng Copy Caption Độc Bản: {OUTPUT_SUBDIR}/Bang_Dang_Bai_Facebook_Reels.html", flush=True)
    return True


def main():
    global OUTPUT_SCALE, MATCH_MODE, AUDIO_CACHE_DIR, TARGET_DURATION, CROSSFADE_SEC, TARGET_FPS
    _parse_cli_overrides()
    if "--dashboard-only" in sys.argv:
        rebuild_dashboard_only(Path("."))
        return
    print("\n" + "=" * 78, flush=True)
    print(f"🪄 THE ULTIMATE MERGER V18+ ({TARGET_DURATION:g}s SEAMLESS LOOP + HỘP NHẢY THÔNG MINH) 🪄", flush=True)
    print("=" * 78, flush=True)

    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("❌ LỖI: Không tìm thấy ffmpeg/ffprobe trong máy tính.", flush=True)
        if not AUTO_CONFIRM:
            input("\nNhấn Enter để thoát...")
        return

    folder_path = Path('.')
    _auto_collect_from_downloads_if_needed(folder_path)

    print("🔍 Bước 1: Quét file dữ liệu JSON/HTML/TXT...", flush=True)
    target_files = get_files_to_run()
    mapping_data = []
    if not target_files:
        print("   ⚠️ Không thấy file dữ liệu → V16+ vẫn ghép TẤT CẢ ảnh PNG, chủ đề đọc từ tên file ảnh.", flush=True)
    else:
        mapping_data, data_msg = scan_json_data(target_files)
        mapping_data = mapping_data or []
        if mapping_data:
            print(f"   ✅ Đã bóc tách thành công {len(mapping_data)} mục dữ liệu.", flush=True)
        else:
            print(f"   ⚠️ {data_msg} → V16+ vẫn ghép TẤT CẢ ảnh PNG, chủ đề đọc từ tên file ảnh.", flush=True)

    # ---------- Bước 2: quét ảnh + video ----------
    print("\n🔍 Bước 2: Quét Hình ảnh (.png) và Video gốc (.mp4)...", flush=True)
    png_index, png_extra = build_png_index(folder_path)
    all_pngs = list(png_index.values()) + png_extra
    all_mp4 = sorted(p for p in folder_path.iterdir() if p.suffix.lower() == '.mp4')
    raw_videos = {p.name: p for p in all_mp4 if not re.match(r'^\d{2,3}_', p.name)}
    ignored_vids = [p.name for p in all_mp4 if re.match(r'^\d{2,3}_', p.name)]

    # [NÂNG CẤP TOÀN QUYỀN]: Quét Folder chứa Video & toàn bộ các Folder con
    v_source_dir = None
    if CLI_VIDEO_FOLDER and Path(CLI_VIDEO_FOLDER).exists():
        v_source_dir = Path(CLI_VIDEO_FOLDER).resolve()
    else:
        # Tự đọc từ cấu hình ai_studio_config.json nếu có
        for cfg_cand in (folder_path / "ai_studio_config.json", folder_path.parent / "ai_studio_config.json"):
            if cfg_cand.exists():
                try:
                    c_data = json.loads(cfg_cand.read_text(encoding="utf-8"))
                    cf_p = c_data.get("video_source_folder")
                    if cf_p and Path(cf_p).exists():
                        v_source_dir = Path(cf_p).resolve()
                        break
                except Exception:
                    pass

    # Nếu được chỉ định Folder Chứa Video HOẶC thư mục Lô chưa có đủ video cho số ảnh PNG
    if v_source_dir and v_source_dir.exists() and (CLI_VIDEO_FOLDER or len(raw_videos) < max(1, len(all_pngs))):
        print(f"   🗂️ AI toàn quyền truy cập Folder Chứa Video & mọi Folder con: [{v_source_dir}]...", flush=True)
        sub_added = 0
        ignored_patterns = {"video_hoan_thien", "_tmp_audio", "trash", "$recycle.bin", ".git", ".vscode", "__pycache__"}
        for vp in v_source_dir.rglob("*.mp4"):
            try:
                v_str = str(vp).lower()
                if any(ign in v_str for ign in ignored_patterns):
                    continue
                clean_n = re.sub(r"\s*\(\d+\)(?=\.mp4$)", "", vp.name, flags=re.IGNORECASE)
                if "\ufffd" in clean_n or "?" in clean_n:
                    clean_n = re.sub(r"[^\x00-\x7F]+", "", clean_n)
                if re.match(r"^\d{2,3}_", clean_n):
                    continue
                if vp.stat().st_size < 120_000:
                    continue
                # Gắn tên Folder con vào định danh để AI hiểu ngữ cảnh chủ đề
                subf = vp.parent.name if vp.parent != v_source_dir else ""
                vid_key = f"[{subf}] {clean_n}" if subf else clean_n
                if vid_key not in raw_videos and clean_n not in raw_videos:
                    raw_videos[vid_key] = vp
                    sub_added += 1
            except Exception:
                continue
        if sub_added > 0:
            print(f"   ✅ AI đã tự đọc & nạp thêm +{sub_added} video nền MP4 từ tất cả các folder con!", flush=True)

    if not raw_videos and all_mp4:
        # Dự phòng: nếu trong thư mục chỉ có 1-2 video đã đánh số ở đầu tên mà chưa có video gốc khác,
        # vẫn lấy toàn bộ số video .mp4 hiện có để ghép hết toàn bộ ảnh .png overlay
        raw_videos = {p.name: p for p in all_mp4}
        ignored_vids = []

    if not all_pngs:
        print("❌ Lỗi: Không tìm thấy file ảnh .png nào trong thư mục!", flush=True)
        if not AUTO_CONFIRM:
            input("\nNhấn Enter để thoát...")
        return

    # Kiểm tra tính hợp lệ: nếu số lượng video <= 60, kiểm tra ffprobe toàn bộ ngay
    # Nếu danh sách video lớn, chỉ lọc file hỏng cơ bản, ffprobe sâu sẽ chạy khi AI lựa chọn
    if len(raw_videos) <= 60:
        for name in list(raw_videos):
            try:
                get_video_info(raw_videos[name])
            except Exception:
                print(f"   ⚠️ Video '{name[:50]}' bị hỏng/không đọc được → bỏ qua video này.", flush=True)
                del raw_videos[name]

    print(f"   ✅ Tổng cộng: {len(all_pngs)} ảnh PNG và {len(raw_videos)} video MP4 nền sẵn sàng để AI ghép cặp.", flush=True)
    if ignored_vids:
        print(f"   ℹ️ Bỏ qua {len(ignored_vids)} file .mp4 có tên bắt đầu bằng 2 chữ số (coi là video đã xử lý): "
              + ", ".join(n[:25] for n in ignored_vids[:3]) + ("..." if len(ignored_vids) > 3 else ""), flush=True)
    if not raw_videos:
        print("\n❌ Không có video gốc nào để làm nền. Hãy kiểm tra Folder chứa Video hoặc tải video .mp4 về rồi chạy lại.", flush=True)
        if not AUTO_CONFIRM:
            input("\nNhấn Enter để thoát...")
        return

    # ---------- Ảnh ↔ dữ liệu: KHỚP TÊN, rồi TỰ NỐI, rồi GIỮ CẢ ẢNH KHÔNG CÓ DỮ LIỆU ----------
    taken, items, used_png, unbound = set(), [], set(), []
    for data in mapping_data:
        png = png_index.get(data["out_simple"]) or png_index.get(data["title_simple"])
        if png is not None and png not in used_png:
            used_png.add(png)
            items.append(make_item(png, data, "JSON", taken))
        elif png is not None:
            print(f"   ⚠️ Hai mục dữ liệu cùng trỏ tới ảnh '{png.name}' → mục sau bị bỏ để tránh ghi đè.", flush=True)
        else:
            unbound.append(data)
    orphans = [p for p in all_pngs if p not in used_png]
    if unbound and orphans:
        pairs, unbound, orphans = auto_bind(unbound, orphans)
        for data, png, how in pairs:
            print(f"   🔗 Tự nối: '{png.name}'  ⇄  mục '{data['mp4_target'].replace('.mp4', '')}'  ({how})", flush=True)
            used_png.add(png)
            items.append(make_item(png, data, "NOI_GAN", taken))
    allow_orphans = CLI_ALL_ORPHANS or (not mapping_data and not used_png)
    if orphans:
        if allow_orphans:
            for png in orphans:
                items.append(make_item(png, None, "CHI_PNG", taken))
            print(f"   ➕ {len(orphans)} ảnh PNG không có trong file dữ liệu → VẪN ghép theo yêu cầu: "
                  + ", ".join(p.name[:30] for p in orphans[:4]) + ("..." if len(orphans) > 4 else ""), flush=True)
        else:
            print(f"   🛡️ [V03 Bảo Vệ Lô] Đã tự động bỏ qua {len(orphans)} ảnh PNG cũ từ các đợt trước để chỉ dựng đúng {len(items)} video chuẩn của kịch bản hiện tại!", flush=True)
    if unbound:
        print(f"   ℹ️ {len(unbound)} mục dữ liệu không có ảnh PNG (không có chữ overlay nên không render): "
              + ", ".join(d['mp4_target'][:28] for d in unbound[:4]) + ("..." if len(unbound) > 4 else ""), flush=True)
    items.sort(key=lambda x: x["png"].name)

    # ---------- Bước 3: chọn video đúng nhất cho MỌI ảnh ----------
    nv, ni = len(raw_videos), len(items)
    print("\n🧠 Bước 3: Chấm điểm video Google Flow ↔ ảnh (tách từ ghép + đồng nghĩa + bối cảnh) và gán tối ưu toàn cục...", flush=True)
    video_names = list(raw_videos.keys())
    video_paths = [raw_videos[n] for n in video_names]
    S, named_ok, vtoks_all, idf = compute_score_matrix(video_names, items)
    weak_named = [video_names[i] for i in range(nv) if not named_ok[i]]
    if weak_named:
        print(f"   ⚠️ {len(weak_named)} video có tên ít từ khoá (khó đánh giá chủ đề, vẫn được dùng khi cần): "
              + ", ".join(n[:22] for n in weak_named[:3]) + ("..." if len(weak_named) > 3 else ""), flush=True)
    if nv < ni:
        cap = -(-ni // nv)
        print(f"   🔁 Có {nv} video cho {ni} ảnh → mỗi video dùng tối đa {cap} lần; ảnh nào hợp video nào nhất sẽ được ưu tiên, "
              f"lần dùng lại tự đổi biến thể ({', '.join(v['name'] for v in VARIANTS[1:4])}...).", flush=True)
    decisions = decide_matches(S, named_ok, items)
    cnt = Counter(d["status"] for d in decisions)
    print(f"   🟢 Chắc chắn: {cnt['AUTO']}/{ni}   🟡 Gợi ý tốt nhất: {cnt['UNSURE']}   🟠 Tạm dùng (ít liên quan): {cnt['WEAK']}", flush=True)

    if not AUTO_CONFIRM and (cnt["UNSURE"] + cnt["WEAK"] > 0):
        dflt = "1" if MATCH_MODE != "ask" else "2"
        print("\n🎛  Chế độ xử lý các ảnh chưa chắc chắn:")
        print("     1) TỰ ĐỘNG ghép hết bằng video phù hợp nhất (khuyên dùng, không hỏi)")
        print("     2) HỎI tôi từng ảnh để tự chọn video")
        mode_in = ask(f"   👉 Chọn 1/2 [Enter = {dflt}]: ", dflt) or dflt
        MATCH_MODE = "ask" if mode_in == "2" else "auto"
    else:
        MATCH_MODE = "auto"
    decisions = resolve_interactively(items, decisions, video_names, S)

    queue = []
    for it, d, j in zip(items, decisions, range(ni)):
        vi = d.get("final_vid")
        queue.append({"item": it, "j": j, "final": d.get("final", "SKIP"), "vid_idx": vi,
                      "alts": d["alts"], "score": S[vi][j] if vi is not None else 0.0,
                      "margin": d["margin"] if d.get("final") == "AUTO" else 0.0})
    uses, total_uses = Counter(), Counter(q["vid_idx"] for q in queue if q["vid_idx"] is not None)
    for q in queue:
        if q["vid_idx"] is not None:
            q["variant"] = uses[q["vid_idx"]]
            uses[q["vid_idx"]] += 1
        else:
            q["variant"] = 0

    ICON = {"AUTO": "🟢 CHẮC CHẮN", "GOI_Y": "🟡 GỢI Ý TỐT NHẤT", "TAM_DUNG": "🟠 TẠM DÙNG",
            "MANUAL": "🔵 BẠN CHỌN", "SKIP": "⛔ BỎ QUA"}
    print("\n" + "━" * 78, flush=True)
    print(f"🎯 BẢNG GHÉP CẶP CUỐI CÙNG (THEO THỨ TỰ 01 ➜ {len(queue):02d}):", flush=True)
    print("━" * 78, flush=True)
    for idx_q, q in enumerate(queue, 1):
        pn = q["item"]["png"].name
        if q["vid_idx"] is None:
            print(f"   #{idx_q:02d} [{pn}]  {ICON['SKIP']}", flush=True)
            continue
        vtxt = video_names[q["vid_idx"]][:42]
        reuse = ""
        if total_uses[q["vid_idx"]] > 1:
            reuse = f"  🔁 lần {q['variant'] + 1}/{total_uses[q['vid_idx']]} ({get_variant(q['variant'])['name']})"
        src = {"JSON": "", "NOI_GAN": "  [tự nối dữ liệu]", "CHI_PNG": "  [chủ đề từ tên ảnh]"}[q["item"]["source"]]
        print(f"   #{idx_q:02d} [{pn}]  {ICON[q['final']]}  👉  {vtxt}  (điểm {q['score']:.2f}){reuse}{src}", flush=True)
    print("━" * 78, flush=True)

    to_render = [q for q in queue if q["vid_idx"] is not None]
    spare = [video_names[i] for i in range(nv) if total_uses[i] == 0]
    if spare:
        print(f"\n   ℹ️ {len(spare)} video gốc chưa dùng (không có ảnh nào hợp hơn): "
              + ", ".join(n[:25] for n in spare[:4]) + ("..." if len(spare) > 4 else ""), flush=True)
    if not to_render:
        print("\n❌ Không có cặp nào để render.", flush=True)
        if not AUTO_CONFIRM:
            input("\nNhấn Enter để thoát...")
        return

    print("\n" + "=" * 78, flush=True)
    if not AUTO_CONFIRM:
        dur_in = ask(
            f"⏱️  Thời lượng xuất video (12 / 15 / 16 / 20 / 24 / 30 giây hoặc số bất kỳ) [Enter = {TARGET_DURATION:g}s]: ",
            str(TARGET_DURATION),
        )
        if dur_in:
            try:
                TARGET_DURATION = max(4.0, min(180.0, float(dur_in.lower().replace("s", "").strip())))
            except ValueError:
                pass
        if OUTPUT_SCALE == 1:
            lim = f"tối đa {MAX_OUTPUT[0]}x{MAX_OUTPUT[1]}" if MAX_OUTPUT else "đúng bằng PNG"
            print(f"✨ Chế độ ghép: BÌNH THƯỜNG ({lim}, chuẩn Facebook, nhẹ) | Thời lượng: {TARGET_DURATION:g}s | Crossfade: {CROSSFADE_SEC:g}s")
        else:
            print(f"✨ Chế độ ghép: SIÊU NÉT 2x (2160x3840) | Thời lượng: {TARGET_DURATION:g}s | Crossfade: {CROSSFADE_SEC:g}s")
        sc_in = ask("   Bật chế độ SIÊU NÉT 2x? (Y = bật 2x | N = bình thường | Enter = giữ như trên): ").lower()
        if sc_in == "y": OUTPUT_SCALE = 2
        elif sc_in == "n": OUTPUT_SCALE = 1

        confirm = ask(f"❓ Sẵn sàng RENDER {len(to_render)} video ({TARGET_DURATION:g}s Seamless Loop). Xác nhận? (Y/N) [Enter = Y]: ", "y").lower()
        if confirm not in ('y', ''):
            print("\n⏹ ĐÃ HỦY THAO TÁC.")
            return
    else:
        print(f"⚡ Chế độ TỰ ĐỘNG (Studio Pro - Duy nhất 1 màn hình, Không chớp cửa sổ, Không chiếm chuột/phím): "
              f"Thời lượng = {TARGET_DURATION:g}s | Crossfade = {CROSSFADE_SEC:g}s | FPS = {TARGET_FPS or 'Gốc'} | Scale = {OUTPUT_SCALE}x", flush=True)

    output_dir = folder_path / OUTPUT_SUBDIR
    output_dir.mkdir(exist_ok=True)
    AUDIO_CACHE_DIR = output_dir / "_tmp_audio"
    print(f"\n🎬 BẮT ĐẦU QUÁ TRÌNH RENDER THEO THỨ TỰ (01 ➜ {len(queue):02d}) VÀO THƯ MỤC: {OUTPUT_SUBDIR}\n", flush=True)

    report, success, kept, fallback_used = [], 0, 0, 0
    fallback_uses = Counter()      # số lần video được dùng làm VIDEO THAY THẾ (để không trùng biến thể với các cặp đã lên kế hoạch)
    total_q = len(queue)
    for seq_idx, q in enumerate(queue, 1):
        it = q["item"]
        row = {"anh_png": it["png"].name, "nguon_du_lieu": it["source"], "video_nen": "",
               "video_xuat": it["mp4_target"], "cach_ghep": q["final"], "lan_dung_video": "",
               "bien_the": "", "diem_khop": round(q["score"], 3), "do_chenh": round(q["margin"], 3),
               "tu_khoa_khop": "", "ket_qua": "BO_QUA"}
        if q["vid_idx"] is not None:
            primary_vid_name = video_names[q["vid_idx"]][:44]
            print(f"⏳ [{seq_idx:02d}/{total_q:02d}] ĐANG GHÉP: {it['png'].name}  +  {primary_vid_name}...", flush=True)
            cands = [q["vid_idx"]] + [v for v in q["alts"][:RETRY_ALTERNATIVES]]
            for ci, vi in enumerate(cands):
                vidx = q["variant"] if ci == 0 else total_uses[vi] + fallback_uses[vi]
                if ci > 0:
                    print(f"   🔄 Thử video thay thế: {video_names[vi][:50]}", flush=True)
                try:
                    ok, state = process_pair(it["png"], video_paths[vi], output_dir / it["mp4_target"], vidx)
                except Exception as ex:
                    ok, state = False, "LOI_HE_THONG"
                    print(f"   ❌ Lỗi hệ thống khi xử lý {it['mp4_target']}: {ex}", flush=True)
                if ok:
                    if ci > 0:
                        fallback_uses[vi] += 1
                    success += 1
                    kept += 1 if state == "GIU_NGUYEN" else 0
                    row.update({"video_nen": video_names[vi], "bien_the": get_variant(vidx)["name"],
                                "lan_dung_video": f"{vidx + 1}/{max(total_uses[vi], vidx + 1)}",
                                "tu_khoa_khop": ", ".join(explain_match(vtoks_all[vi], it, idf)),
                                "ket_qua": "GIU_NGUYEN" if state == "GIU_NGUYEN" else "OK"})
                    if ci > 0:
                        row["cach_ghep"] = "DU_PHONG"
                        row["diem_khop"] = round(S[vi][q["j"]], 3)
                        fallback_used += 1
                    break
            else:
                row.update({"video_nen": video_names[q["vid_idx"]], "ket_qua": "LOI"})
        report.append(row)
    write_report(output_dir, report, queue)
    shutil.rmtree(AUDIO_CACHE_DIR, ignore_errors=True)
    print(f"\n🎉 QUY TRÌNH KẾT THÚC! ✅ Hoàn thiện {success}/{len(to_render)} video "
          f"({kept} giữ nguyên từ lần trước, {fallback_used} dùng video thay thế, "
          f"{len(queue) - len(to_render)} ảnh bị bỏ qua).", flush=True)
    print(f"📝 Báo cáo ghép cặp: {OUTPUT_SUBDIR}/Bao_Cao_Ghep_Cap.csv", flush=True)
    print(f"🚀 Bảng Copy Caption đăng Reels: {OUTPUT_SUBDIR}/Bang_Dang_Bai_Facebook_Reels.html", flush=True)

    # [1030 · V03] Dựng phim xong thì tự mở folder video hoàn thiện (dành cho cả thủ công và tự động)
    try:
        if output_dir.is_dir() and sys.platform == "win32":
            os.startfile(str(output_dir.resolve()))
    except Exception:
        pass

if __name__ == "__main__":
    try:
        main()
    except Exception as e:
        print("\n❌ LỖI KHÔNG MONG MUỐN:")
        traceback.print_exc()
    finally:
        if not AUTO_CONFIRM:
            try:
                input("\nNhấn Enter để thoát chương trình...")
            except EOFError:
                pass

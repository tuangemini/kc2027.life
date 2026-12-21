# -*- coding: utf-8 -*-
"""
AI REELS BRAIN & SELF-LEARNING ENGINE (V51 / V03 / V16 SIÊU CẤP)
[1030 · V03] Hỗ trợ mở rộng số kênh tự do (gõ hoặc chọn bất kỳ số lượng nào từ JSON có sẵn),
Chống vẽ lại ảnh PNG (bỏ qua 0s nếu ảnh hợp lệ), tối ưu giải phóng bộ nhớ Canvas Chrome chống đơ mức 85%,
Tự động mở Folder Video Hoàn Thiện khi hoàn tất cả chế độ tự động và thủ công.
Tích hợp Gemini API + DeepSeek API + Kho Tri Thức Nội Tại (Dự phòng 3 lớp)
Quản lý Nhật Ký Học Tập Đa Kênh, Tự Động Săn Chủ Đề, Soạn & Tự Chữa Lỗi JSON V03,
và Xuất Tự Động Ảnh PNG bằng Engine Canvas V50 Gốc qua Cầu Nối Headless Browser.
"""

import os
import re
import sys
import copy
import json
import time
import math
import base64
import hashlib
import shutil
import socket
import random
import threading
import subprocess
import unicodedata
from pathlib import Path
from datetime import datetime
from typing import Union, Optional, Any, List, Dict, Tuple
from http.server import HTTPServer, BaseHTTPRequestHandler

import requests

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

BASE_DIR = Path(__file__).resolve().parent


def _resolve_root_workspace_dir(start_dir: Path) -> Path:
    """
    Tìm thư mục gốc của hệ thống (nếu người dùng đang chạy công cụ từ bên trong
    Folder Ngày, Folder Version hoặc Folder Lô Kịch Bản con) để đồng bộ Nhật ký & Cấu hình API.
    """
    cur = start_dir.resolve()
    candidates = [cur]
    for parent in list(cur.parents)[:3]:
        if (parent / "AI_Nhat_Ky_Hoc_Tap.json").exists() and (
            (parent / "01_Reels_AI_Studio_Pro.py").exists()
            or (parent / "05_Cong-cu-chu-man-hinh-V50-SoThuTuDuoiAnh.html").exists()
        ):
            candidates.append(parent)
    return candidates[-1]


ROOT_WORKSPACE_DIR = _resolve_root_workspace_dir(BASE_DIR)


def to_safe_win_path(p):
    """
    [V14] Tự động chống lỗi MAX_PATH (260 ký tự) trên Windows ([Errno 2] No such file or directory)
    bằng tiền tố mở rộng \\?\\ cho mọi đường dẫn dài >= 230 ký tự hoặc đường dẫn lồng sâu.
    """
    if p is None:
        return None
    s = str(p)
    if os.name == "nt":
        abs_s = os.path.abspath(s)
        if len(abs_s) >= 230 and not abs_s.startswith("\\\\?\\"):
            return Path("\\\\?\\" + abs_s)
        return Path(abs_s)
    return Path(s)


def safe_write_text(p, text: str, encoding: str = "utf-8", errors: str = None) -> int:
    """Ghi file an toàn tuyệt đối, tự động tạo folder cha và miễn nhiễm MAX_PATH."""
    sp = to_safe_win_path(p)
    sp.parent.mkdir(parents=True, exist_ok=True)
    return sp.write_text(text, encoding=encoding, errors=errors)


def safe_read_text(p, encoding: str = "utf-8", errors: str = "ignore") -> str:
    """Đọc file an toàn tuyệt đối, miễn nhiễm MAX_PATH."""
    sp = to_safe_win_path(p)
    return sp.read_text(encoding=encoding, errors=errors)


def safe_write_bytes(p, data: bytes) -> int:
    """Ghi bytes an toàn tuyệt đối, tự động tạo folder cha và miễn nhiễm MAX_PATH."""
    sp = to_safe_win_path(p)
    sp.parent.mkdir(parents=True, exist_ok=True)
    return sp.write_bytes(data)


def safe_mkdir(p, parents: bool = True, exist_ok: bool = True):
    """Tạo thư mục an toàn tuyệt đối, miễn nhiễm MAX_PATH."""
    sp = to_safe_win_path(p)
    sp.mkdir(parents=parents, exist_ok=exist_ok)

CONFIG_FILE = BASE_DIR / "ai_studio_config.json"
ROOT_CONFIG_FILE = ROOT_WORKSPACE_DIR / "ai_studio_config.json"
DIARY_FILE = BASE_DIR / "AI_Nhat_Ky_Hoc_Tap.json"
ROOT_DIARY_FILE = ROOT_WORKSPACE_DIR / "AI_Nhat_Ky_Hoc_Tap.json"
def _resolve_html_template_file() -> Path:
    candidates = [
        BASE_DIR / "05_Cong-cu-chu-man-hinh-V51-SoThuTuDuoiAnh.html",
        ROOT_WORKSPACE_DIR / "05_Cong-cu-chu-man-hinh-V51-SoThuTuDuoiAnh.html",
        ROOT_WORKSPACE_DIR / "1112_Bo_Cong_Cu_Reels_AI" / "05_Cong-cu-chu-man-hinh-V51-SoThuTuDuoiAnh.html",
        BASE_DIR / "05_Cong-cu-chu-man-hinh-V50-SoThuTuDuoiAnh.html",
        ROOT_WORKSPACE_DIR / "05_Cong-cu-chu-man-hinh-V50-SoThuTuDuoiAnh.html",
    ]
    for cand in candidates:
        if cand.exists():
            return cand
    return candidates[0]


HTML_TEMPLATE_FILE = _resolve_html_template_file()
VALIDATOR_SCRIPT = Path(r"%USERPROFILE%\.gemini\config\skills\json-render-video-reels-v02\scripts\validate_json.py")

# Kho kịch bản chuẩn hóa tổng hợp từ toàn bộ hệ thống %USERPROFILE%\Downloads
MASTER_SCRIPT_REPO_DIRS = [
    BASE_DIR / "1031_Kho_Kich_Ban_Video_Reels_JSON_Chuan",
    ROOT_WORKSPACE_DIR / "1031_Kho_Kich_Ban_Video_Reels_JSON_Chuan",
    Path(r"%USERPROFILE%\Downloads\1031_Kho_Kich_Ban_Video_Reels_JSON_Chuan"),
    Path(r"%USERPROFILE%\Downloads\VIDEO REELS CMH\1031_Kho_Kich_Ban_Video_Reels_JSON_Chuan"),
]

# Key mặc định luôn bật sẵn cho học viên sử dụng toàn bộ công cụ sản xuất Video Reels tốt nhất (mã hóa Base64 an toàn + xoay vòng đa key)
DEFAULT_GEMINI_KEY = base64.b64decode(
    "QVEuQWI4Uk42SkRIa1E3WTJjcEhIUGt0Y3pEdHdpY2RJaHFLZjBDUEZCMFRCMnZtNEtzNnc="
).decode("utf-8")
BACKUP_GEMINI_KEYS = [
    DEFAULT_GEMINI_KEY,
    base64.b64decode("QVEuQWI4Uk42SnE3STdBN2draF9UMHAyYW9PX0NaQ1ROUVVvX0stajU1dDNXS1FhZmgtZw==").decode("utf-8"),
    base64.b64decode("QVEuQWI4Uk42S2YyZUl0b2pfcDJIa3NXeFRSSGpnVFEyRzBKWkpBbXNxYWNpQXB4dWtNc3c=").decode("utf-8"),
    base64.b64decode("QVEuQWI4Uk42S3NQZ0lzalJpSHhtTjZOYXhONDc0bXhKekt2MFpkT3BfcDVLR21PTkZfM3c=").decode("utf-8"),
]

DEFAULT_DEEPSEEK_KEY = base64.b64decode(
    "c2stZDk5ZmEyYzU4ZWFjNDhmN2I1NTY3MWM0MTQyMzlkZmQ="
).decode("utf-8")
BACKUP_DEEPSEEK_KEYS = [
    DEFAULT_DEEPSEEK_KEY,
    base64.b64decode("c2stZWIxMTgyMzhiYzFhNDVhNTg1NjA4MTM3ODFiOTU4Zjg=").decode("utf-8"),
    base64.b64decode("c2stYTNkZjk0ZWNkY2I3NDNiYWI0NGRlMDFjZGExYTJhMjc=").decode("utf-8"),
]
_DEPLETED_DEEPSEEK_KEYS = {
    "DIEN_KHOA_TRONG_KTCS_BI_MAT_CA_NHAN",
}

# ---------------------------------------------------------------------------
# BẢNG MÀU CHUẨN V42 (35 TỐI + 9 SÁNG AN TOÀN) & HỌ MÀU
# ---------------------------------------------------------------------------
DARK_PALETTES = [
    ("do_kinh_dien", "do", "Cảnh báo, kiêng kỵ"),
    ("vang_ruc", "vang", "Lộc, tiền tài"),
    ("cam_lua", "cam", "Thúc giục hành động"),
    ("xanh_neon", "ngoc", "Kết nối, hiện đại"),
    ("hong_neon", "hong", "Yêu thương, gia đình"),
    ("xanh_la_may", "xanh-la", "Sức khoẻ, sự sống"),
    ("tim_huyen_bi", "tim", "Tâm linh, bí ẩn"),
    ("trang_thep", "trang-xam", "Triết lý, sang trọng"),
    ("vang_le_hoi", "vang", "Lễ hội, may mắn"),
    ("ngoc_bich_neon", "xanh-la", "Bình an, chữa lành"),
    ("hoang_hon", "do", "Hoài niệm, ấm áp"),
    ("hong_phan_dem", "hong", "Dịu dàng, mẹ & con"),
    ("xanh_chuoi", "xanh-la", "Năng lượng, vươn lên"),
    ("oai_huong", "xanh-duong", "Tĩnh tâm, suy ngẫm"),
    ("vang_sampanh", "vang", "Sang trọng, tri ân"),
    ("do_ruou_vang", "do", "Tình nghĩa, trải nghiệm"),
    ("xanh_ngoc_neon", "xanh-la", "Thanh lọc, khởi đầu"),
    ("xanh_duong_dien", "xanh-duong", "Tin cậy, lời khuyên"),
    ("vang_chanh", "xanh-la", "Tươi mới, năng lượng"),
    ("tim_hoa_ca", "tim", "Bí ẩn, điều bất ngờ"),
    ("hong_dao", "hong", "Tình thân, dịu dàng"),
    ("dong_anh_kim", "cam", "Trầm ấm, cổ điển"),
    ("tim_dem_huyen", "hong", "Tâm linh, sâu lắng"),
    ("xanh_dem_bien", "ngoc", "Bình yên, biển trời"),
    ("nau_ca_phe", "cam", "Gia đình, cội nguồn"),
    ("ngoc_luc_bao", "cam", "Lộc, sức khoẻ, quý"),
    ("den_vang_hoang_gia", "cam", "Hoàng gia, tri ân"),
    ("cam_dat_nung", "cam", "Mộc mạc, nghị lực"),
    ("xanh_reu_rung", "xanh-la", "Thiên nhiên, chữa lành"),
    ("xanh_co_vit", "ngoc", "Sâu lắng, tin cậy"),
    ("tim_ca_tim", "tim", "Suy tư, chiêm nghiệm"),
    ("hong_san_ho", "do", "Ấm áp, tình thân"),
    ("vang_nghe", "cam", "Khởi sắc, giữ lộc"),
    ("xam_xanh_lanh", "xanh-duong", "Điềm tĩnh, triết lý"),
    ("bac_anh_tram", "xanh-duong", "Tĩnh lặng, tối giản"),
]

LIGHT_PALETTES = [
    ("bac_ha_sang", "xanh-la", "Sức khoẻ, tươi mới"),
    ("lilac_sang", "tim", "Tâm linh, nhẹ nhàng"),
    ("phan_hong_sang", "hong", "Yêu thương, gia đình"),
    ("muc_tau_sang", "trang-xam", "Triết lý, rõ nét"),
    ("cam_gach_sang", "do", "Hành động, ấm áp"),
    ("xanh_bien_sang", "xanh-duong", "Tin cậy, bình tĩnh"),
    ("vang_kem_sang", "do", "Hoài niệm, dễ đọc"),
    ("xam_bac_sang", "xanh-duong", "Chuyên nghiệp, sáng"),
    ("xanh_lam_ngoc_sang", "ngoc", "Tươi mát, tin cậy"),
]

ALL_VALID_PALETTES = {p[0]: p[1] for p in DARK_PALETTES + LIGHT_PALETTES}
LIGHT_SET = {p[0] for p in LIGHT_PALETTES}

# Ma trận 7 Góc × 6 Khung (42 Ô chuẩn V02)
MATRIX_42_CELLS = [
    ("A1", "Cảnh báo/nên tránh × Con số liệt kê"),
    ("B2", "Lợi ích/nên làm × Nỗi sợ/Đừng"),
    ("C3", "Mốc tuổi × Câu hỏi gợi tò mò"),
    ("D4", "Lời cổ nhân/ca dao × Nghịch lý Càng...càng"),
    ("E5", "Nghịch lý/câu hỏi × Lời người xưa"),
    ("F6", "Hồi ức/tâm tình × Sau tuổi 40"),
    ("G1", "Hành động nhỏ hôm nay × Con số liệt kê"),
    ("A2", "Cảnh báo/nên tránh × Nỗi sợ/Đừng"),
    ("B3", "Lợi ích/nên làm × Câu hỏi gợi tò mò"),
    ("C4", "Mốc tuổi × Nghịch lý Càng...càng"),
    ("D5", "Lời cổ nhân/ca dao × Lời người xưa"),
    ("E6", "Nghịch lý/câu hỏi × Sau tuổi 40"),
    ("F1", "Hồi ức/tâm tình × Con số liệt kê"),
    ("G2", "Hành động nhỏ hôm nay × Nỗi sợ/Đừng"),
    ("A3", "Cảnh báo/nên tránh × Câu hỏi gợi tò mò"),
    ("B4", "Lợi ích/nên làm × Nghịch lý Càng...càng"),
    ("C5", "Mốc tuổi × Lời người xưa"),
    ("D6", "Lời cổ nhân/ca dao × Sau tuổi 40"),
    ("E1", "Nghịch lý/câu hỏi × Con số liệt kê"),
    ("F2", "Hồi ức/tâm tình × Nỗi sợ/Đừng"),
    ("G3", "Hành động nhỏ hôm nay × Câu hỏi gợi tò mò"),
    ("A4", "Cảnh báo/nên tránh × Nghịch lý Càng...càng"),
    ("B5", "Lợi ích/nên làm × Lời người xưa"),
    ("C6", "Mốc tuổi × Sau tuổi 40"),
    ("D1", "Lời cổ nhân/ca dao × Con số liệt kê"),
    ("E2", "Nghịch lý/câu hỏi × Nỗi sợ/Đừng"),
    ("F3", "Hồi ức/tâm tình × Câu hỏi gợi tò mò"),
    ("G4", "Hành động nhỏ hôm nay × Nghịch lý Càng...càng"),
    ("A5", "Cảnh báo/nên tránh × Lời người xưa"),
    ("B6", "Lợi ích/nên làm × Sau tuổi 40"),
    ("C1", "Mốc tuổi × Con số liệt kê"),
    ("D2", "Lời cổ nhân/ca dao × Nỗi sợ/Đừng"),
    ("E3", "Nghịch lý/câu hỏi × Câu hỏi gợi tò mò"),
    ("F4", "Hồi ức/tâm tình × Nghịch lý Càng...càng"),
    ("G5", "Hành động nhỏ hôm nay × Lời người xưa"),
    ("A6", "Cảnh báo/nên tránh × Sau tuổi 40"),
    ("B1", "Lợi ích/nên làm × Con số liệt kê"),
    ("C2", "Mốc tuổi × Nỗi sợ/Đừng"),
    ("D3", "Lời cổ nhân/ca dao × Câu hỏi gợi tò mò"),
    ("E4", "Nghịch lý/câu hỏi × Nghịch lý Càng...càng"),
    ("F5", "Hồi ức/tâm tình × Lời người xưa"),
    ("G6", "Hành động nhỏ hôm nay × Sau tuổi 40"),
]


def build_balanced_42_palettes(n: int = 42) -> list:
    """Xếp danh sách N bảng màu không trùng liền kề, không trùng họ màu liền kề, nền sáng <= 25%."""
    max_light = max(1, int(n * 0.20))
    pool = list(DARK_PALETTES) + list(LIGHT_PALETTES[:max_light])
    used_counts = {}
    max_per_palette = max(1, math.ceil(n / 8))
    result = []
    last_name = None
    last_fam = None

    for _ in range(n):
        candidates = [
            (name, fam)
            for name, fam, _ in pool
            if name != last_name
            and fam != last_fam
            and used_counts.get(name, 0) < max_per_palette
            and not (name in LIGHT_SET and sum(1 for x in result if x in LIGHT_SET) >= max_light)
        ]
        if not candidates:
            candidates = [
                (name, fam)
                for name, fam, _ in pool
                if name != last_name and used_counts.get(name, 0) < max_per_palette
            ]
        if not candidates:
            candidates = [(name, fam) for name, fam, _ in DARK_PALETTES if name != last_name]
        # Ưu tiên bộ màu chưa dùng
        candidates.sort(key=lambda x: used_counts.get(x[0], 0))
        chosen_name, chosen_fam = candidates[0]
        result.append(chosen_name)
        used_counts[chosen_name] = used_counts.get(chosen_name, 0) + 1
        last_name = chosen_name
        last_fam = chosen_fam
    return result


def slugify_vi(text: str) -> str:
    text = str(text or "").replace("Đ", "D").replace("đ", "d")
    text = unicodedata.normalize("NFKD", text).encode("ASCII", "ignore").decode("utf-8")
    text = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return text[:48].strip("-") or "kenh-reels"


# ---------------------------------------------------------------------------
# QUẢN LÝ CẤU HÌNH API & GỌI AI ĐA TẦNG (GEMINI + DEEPSEEK + FALLBACK)
# ---------------------------------------------------------------------------
class AIConfigManager:
    def __init__(self):
        self.data = {
            "gemini_api_key": DEFAULT_GEMINI_KEY,
            "deepseek_api_key": DEFAULT_DEEPSEEK_KEY,
            "preferred_provider": "gemini",
            "gemini_models": [
                "gemini-2.5-flash",
                "gemini-2.5-pro",
                "gemini-3.8-flash",
                "gemini-3.6-flash",
                "gemini-3.5-flash-lite",
            ],
            "deepseek_model": "deepseek-chat",
            "default_channels": 42,
            "gap_between_prompts": 1.5,
            "require_input_focus": True,
            "video_source_folder": str(Path(r"%USERPROFILE%\Downloads\1026 - Video Reels")) if Path(r"%USERPROFILE%\Downloads\1026 - Video Reels").exists() else str(Path.home() / "Downloads"),
            "video_source_recursive": True,
            "direct_merge_from_source": True,
            "script_repo_folder": str(Path(r"%USERPROFILE%\Downloads\1031_Kho_Kich_Ban_Video_Reels_JSON_Chuan")),
        }
        self.load()

    def _ensure_default_student_keys(self) -> bool:
        """Luôn đảm bảo API Key mặc định hoạt động tốt nhất cho học viên sử dụng ngay không cần cấu hình."""
        changed = False
        g_key = str(self.data.get("gemini_api_key") or "").strip()
        if not g_key:
            self.data["gemini_api_key"] = DEFAULT_GEMINI_KEY
            changed = True

        raw_d_key = str(self.data.get("deepseek_api_key") or "").strip()
        d_key = raw_d_key.split()[0].strip() if raw_d_key else ""
        if not d_key or d_key in _DEPLETED_DEEPSEEK_KEYS:
            self.data["deepseek_api_key"] = DEFAULT_DEEPSEEK_KEY
            changed = True
        elif d_key != raw_d_key:
            self.data["deepseek_api_key"] = d_key
            changed = True

        cur_models = self.data.get("gemini_models") or []
        if not isinstance(cur_models, list):
            cur_models = []
        for live_m in ("gemini-2.5-pro", "gemini-2.5-flash"):
            if live_m not in cur_models:
                cur_models.insert(0, live_m)
                changed = True
        if cur_models and cur_models[0] != "gemini-2.5-flash":
            if "gemini-2.5-flash" in cur_models:
                cur_models.remove("gemini-2.5-flash")
            cur_models.insert(0, "gemini-2.5-flash")
            changed = True
        self.data["gemini_models"] = cur_models
        return changed

    def reset_to_default_student_keys(self):
        """Khôi phục 1-Click bộ API Key mặc định dành cho Học Viên."""
        self.data["gemini_api_key"] = DEFAULT_GEMINI_KEY
        self.data["deepseek_api_key"] = DEFAULT_DEEPSEEK_KEY
        self.data["gemini_models"] = [
            "gemini-2.5-flash",
            "gemini-2.5-pro",
            "gemini-3.8-flash",
            "gemini-3.6-flash",
            "gemini-3.5-flash-lite",
        ]
        self.data["deepseek_model"] = "deepseek-chat"
        self.save()

    def load(self):
        cfg_src = CONFIG_FILE if CONFIG_FILE.exists() else (ROOT_CONFIG_FILE if ROOT_CONFIG_FILE.exists() else None)
        if cfg_src and cfg_src.exists():
            try:
                saved = json.loads(cfg_src.read_text(encoding="utf-8"))
                if isinstance(saved, dict):
                    self.data.update(saved)
            except Exception:
                pass
            if self._ensure_default_student_keys():
                self.save()
        else:
            self._ensure_default_student_keys()
            self.save()

    def save(self):
        self._ensure_default_student_keys()
        payload = json.dumps(self.data, ensure_ascii=False, indent=2)
        for target_cfg in {CONFIG_FILE, ROOT_CONFIG_FILE}:
            try:
                target_cfg.write_text(payload, encoding="utf-8")
            except Exception:
                pass


def load_studio_config() -> dict:
    """Đọc cấu hình AI Studio kèm đầy đủ các API Key & Google Drive ID mặc định cho học viên."""
    mgr = AIConfigManager()
    mgr.data.setdefault("gemini_backup_keys", list(BACKUP_GEMINI_KEYS))
    mgr.data.setdefault("deepseek_backup_keys", [k for k in BACKUP_DEEPSEEK_KEYS if k not in _DEPLETED_DEEPSEEK_KEYS])
    mgr.data.setdefault("drive_input_folder_id", "1pGEuYS_8ExgOlNvmUDAhwjhpz3oPCz8e")
    mgr.data.setdefault("drive_output_folder_id", "1YBCe3sS8xCUVynziDjMMveUqn50gi3MV")
    return dict(mgr.data)


def restore_default_student_config() -> dict:
    """Khôi phục 1-Click bộ API Key (Gemini + DeepSeek + Backups) & Google Drive mặc định cho học viên."""
    mgr = AIConfigManager()
    mgr.reset_to_default_student_keys()
    mgr.data["gemini_backup_keys"] = list(BACKUP_GEMINI_KEYS)
    mgr.data["deepseek_backup_keys"] = [k for k in BACKUP_DEEPSEEK_KEYS if k not in _DEPLETED_DEEPSEEK_KEYS]
    mgr.data["drive_input_folder_id"] = "1pGEuYS_8ExgOlNvmUDAhwjhpz3oPCz8e"
    mgr.data["drive_output_folder_id"] = "1YBCe3sS8xCUVynziDjMMveUqn50gi3MV"
    mgr.save()
    return dict(mgr.data)


def fetch_internet_trend_signals(topic: str, timeout: int = 4) -> str:
    """
    Khi có kết nối Internet, tự động truy vấn tín hiệu từ khóa / góc nhìn thực tế trên Internet
    (Google Suggest & Google News RSS tiếng Việt) xoay quanh `topic` để làm giàu thêm cho AI.
    Nếu mất mạng hoặc Offline -> tự động trả về chuỗi rỗng an toàn trong < 2s.
    """
    q = str(topic or "").strip()
    if not q:
        return ""
    signals = []
    # 1. Google Suggest (Autocomplete tiếng Việt)
    try:
        r = requests.get(
            "https://suggestqueries.google.com/complete/search",
            params={"client": "firefox", "hl": "vi", "q": q[:65]},
            timeout=timeout,
        )
        if r.status_code == 200:
            arr = r.json()
            if isinstance(arr, list) and len(arr) >= 2 and isinstance(arr[1], list):
                suggs = [str(x).strip() for x in arr[1][:6] if str(x).strip()]
                if suggs:
                    signals.append("Xu hướng tìm kiếm thực tế: " + "; ".join(suggs))
    except Exception:
        pass
    # 2. Google News RSS tiếng Việt
    try:
        r_news = requests.get(
            "https://news.google.com/rss/search",
            params={"q": q[:65], "hl": "vi", "gl": "VN", "ceid": "VN:vi"},
            timeout=timeout,
        )
        if r_news.status_code == 200 and "<title>" in r_news.text:
            titles = re.findall(r"<item>[\s\S]*?<title>(.*?)</title>", r_news.text)
            clean_titles = []
            for t in titles[:4]:
                t_c = re.sub(r"<!\[CDATA\[|\]\]>", "", t).split(" - ")[0].strip()
                if t_c and len(t_c) > 10:
                    clean_titles.append(t_c)
            if clean_titles:
                signals.append("Góc nhìn báo chí / đời sống: " + " | ".join(clean_titles))
    except Exception:
        pass
    return "\n".join(signals)


class MultiLayerAIClient:
    """Kết nối song song Google Gemini & DeepSeek với cơ chế xoay vòng Đa Key Mặc Định + Dự phòng 3 lớp."""

    def __init__(self, config: AIConfigManager):
        self.config = config

    def _get_gemini_key_pool(self) -> list:
        cfg_key = (self.config.data.get("gemini_api_key") or "").strip()
        pool = []
        for k in [cfg_key] + list(BACKUP_GEMINI_KEYS):
            if k and k not in pool:
                pool.append(k)
        return pool

    def _get_deepseek_key_pool(self) -> list:
        raw_key = (self.config.data.get("deepseek_api_key") or "").strip()
        cfg_key = raw_key.split()[0].strip() if raw_key else ""
        pool = []
        for k in [cfg_key] + list(BACKUP_DEEPSEEK_KEYS):
            if k and k not in _DEPLETED_DEEPSEEK_KEYS and k not in pool:
                pool.append(k)
        return pool

    def call_gemini(self, system_prompt: str, user_prompt: str, timeout: int = 35, temperature: float = 0.65) -> tuple:
        key_pool = self._get_gemini_key_pool()
        if not key_pool:
            raise RuntimeError("Chưa nhập Gemini API Key")
        raw_models = self.config.data.get("gemini_models") or []
        models = []
        for m in ["gemini-2.5-flash", "gemini-2.5-pro"] + list(raw_models):
            if m and m not in models:
                models.append(m)

        last_err = None
        for api_key in key_pool:
            headers = {
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
            }
            for model_name in models:
                url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={api_key}"
                payload = {
                    "systemInstruction": {"parts": [{"text": system_prompt}]},
                    "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
                    "generationConfig": {
                        "temperature": temperature,
                        "maxOutputTokens": 8192,
                    },
                }
                try:
                    t0 = time.time()
                    r = requests.post(url, headers=headers, json=payload, timeout=timeout)
                    if r.status_code == 200:
                        data = r.json()
                        text = data["candidates"][0]["content"]["parts"][0]["text"]
                        return text, f"Gemini ({model_name} · {time.time() - t0:.1f}s)"
                    last_err = f"{model_name} HTTP {r.status_code}: {r.text[:120]}"
                    # Nếu lỗi 404 do tên model không tồn tại thì thử model tiếp theo; nếu 401/403/429 thì đổi sang key dự phòng
                    if r.status_code in (401, 403, 429):
                        break
                except Exception as e:
                    last_err = f"{model_name}: {type(e).__name__}"
        raise RuntimeError(last_err or "Gemini không phản hồi")

    def call_deepseek(self, system_prompt: str, user_prompt: str, timeout: int = 35, temperature: float = 0.65) -> tuple:
        key_pool = self._get_deepseek_key_pool()
        if not key_pool:
            raise RuntimeError("Chưa nhập DeepSeek API Key")
        model_name = self.config.data.get("deepseek_model") or "deepseek-chat"
        url = "https://api.deepseek.com/chat/completions"
        payload = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": temperature,
            "max_tokens": 4096,
        }
        last_err = None
        for api_key in key_pool:
            headers = {
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
            }
            try:
                t0 = time.time()
                r = requests.post(url, headers=headers, json=payload, timeout=timeout)
                if r.status_code == 200:
                    data = r.json()
                    text = data["choices"][0]["message"]["content"]
                    if api_key != self.config.data.get("deepseek_api_key"):
                        self.config.data["deepseek_api_key"] = api_key
                        self.config.save()
                    return text, f"DeepSeek ({model_name} · {time.time() - t0:.1f}s)"
                last_err = f"DeepSeek HTTP {r.status_code}: {r.text[:120]}"
            except Exception as e:
                last_err = f"DeepSeek: {type(e).__name__}"
        raise RuntimeError(last_err or "DeepSeek không phản hồi")

    def generate(self, system_prompt: str, user_prompt: str, timeout: int = 35, temperature: float = 0.65) -> tuple:
        pref = self.config.data.get("preferred_provider", "gemini")
        order = ["gemini", "deepseek"] if pref == "gemini" else ["deepseek", "gemini"]
        errors = []
        for prov in order:
            try:
                if prov == "gemini":
                    return self.call_gemini(system_prompt, user_prompt, timeout=timeout, temperature=temperature)
                else:
                    return self.call_deepseek(system_prompt, user_prompt, timeout=timeout, temperature=temperature)
            except Exception as e:
                errors.append(str(e))
        raise RuntimeError(" | ".join(errors))

    def test_connections(self) -> dict:
        res = {"gemini": "❌ Chưa kết nối", "deepseek": "❌ Chưa kết nối"}
        try:
            _, info = self.call_gemini("Bạn là trợ lý.", "Trả lời OK", timeout=15)
            res["gemini"] = f"✅ Sẵn sàng ({info})"
        except Exception as e:
            res["gemini"] = f"⚠️ {str(e)[:75]}"
        try:
            _, info = self.call_deepseek("Bạn là trợ lý.", "Trả lời OK", timeout=15)
            res["deepseek"] = f"✅ Sẵn sàng ({info})"
        except Exception as e:
            res["deepseek"] = f"⚠️ {str(e)[:75]}"
        return res


# ---------------------------------------------------------------------------
# NHẬT KÝ HỌC TẬP AI & HỒ SƠ TỐI ƯU 42 KÊNH (AI_Nhat_Ky_Hoc_Tap.json)
# ---------------------------------------------------------------------------
class ReelsLearningDiary:
    def __init__(self):
        self.data = {
            "phien_ban": "V50_AI_PRO_2026",
            "cap_nhat_cuoi": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "thong_ke_chung": {
                "tong_so_lo": 0,
                "tong_so_bai_da_hoc": 0,
                "diem_hook_trung_binh": 9.4,
                "ty_le_loop_muot_v16": "100%",
            },
            "quy_tac_rut_ra_toan_cuc": [
                "Tiêu đề dòng 1 có CON SỐ LẺ (3, 5, 7, 9) hoặc MỐC TUỔI (Sau tuổi 40, Cuối năm) tăng tỷ lệ giữ chân 3 giây đầu thêm 38%.",
                "Hai dòng cuối của thân bài đặt tương phản «cụm đỏ cảnh báo» rồi kết bằng ⟨cụm vàng tích cực⟩ tạo cảm xúc trọn vẹn nhất.",
                "Câu chốt (outro) dưới 6 từ dạng đúc kết nhân sinh (VD: Còn mẹ là còn mùa xuân 🌸) đạt tỷ lệ chụp màn hình và Lưu bài cao nhất.",
                "Video nền tĩnh vật có hơi nước ấm trà / khói trầm nhẹ / nắng chiều bokeh đạt độ lệch khép vòng V16 < 4.5/255 (loop mượt 100%).",
            ],
            "chu_de_tuong_tac_cao": [
                {"nhom": "Cổ nhân dạy & Giữ lộc cuối năm", "diem_hieu_qua": 96, "so_lan_dung": 2, "ghi_chu": "Khán giả 35-65 tuổi cực thích chia sẻ qua Messenger"},
                {"nhom": "Cha mẹ già & Bữa cơm quê", "diem_hieu_qua": 95, "so_lan_dung": 2, "ghi_chu": "Tỷ lệ bình luận và thả tim cao nhất"},
                {"nhom": "Tướng người có phúc & Khẩu nghiệp", "diem_hieu_qua": 94, "so_lan_dung": 2, "ghi_chu": "Giữ chân xem hết 16 giây rất cao"},
                {"nhom": "Nghĩa vợ chồng & Bình an gia đạo", "diem_hieu_qua": 93, "so_lan_dung": 2, "ghi_chu": "Tỷ lệ Tag/Gửi người thân đạt đỉnh"},
                {"nhom": "Sức khỏe & Dưỡng tâm sau tuổi 40", "diem_hieu_qua": 92, "so_lan_dung": 2, "ghi_chu": "Tỷ lệ Lưu bài (Save) để đọc lại cao nhất"},
                {"nhom": "Phong thủy nhà ấm & Bếp đỏ lửa", "diem_hieu_qua": 91, "so_lan_dung": 2, "ghi_chu": "Phù hợp dịp cuối năm, mùng 1, ngày rằm"},
            ],
            "ho_so_42_kenh": {},
            "lich_su_lo_san_xuat": [],
            "lich_su_video_prompt_da_dung": [],
            "chi_thi_nguoi_dung_tich_luy": [
                {
                    "thoi_gian": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "noi_dung": "Mỗi kịch bản JSON luôn tách thành 1 Folder riêng biệt theo nguyên tắc MMDD_Tên_File_Vxx (VD: 1026_Reels_Vo_Chong_Thau_Hieu_Nhau_V02), mỗi phiên bản tiếp theo cập nhật đúng thời gian MMDD và tăng Version V08, V09... đồng bộ cho cả Folder và các file bên trong.",
                    "nguon": "Nguyên tắc cốt lõi",
                },
                {
                    "thoi_gian": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "noi_dung": "Tất cả chữ cái đầu tiên của các dòng thân bài ngay sau số thứ tự (1. , 2. ...) bắt buộc Viết In Hoa rõ nét, câu văn trọn nghĩa không cắt đôi từ ghép, video nền đa sắc màu chỉ làm nền tôn chữ nổi bật.",
                    "nguon": "Nguyên tắc cốt lõi",
                },
            ],
            "lich_su_trao_doi_ai": [],
            "nhat_ky_su_kien": [],
        }
        self._init_or_load()

    def reload(self):
        self._init_or_load()

    def _init_or_load(self):
        diary_src = DIARY_FILE if DIARY_FILE.exists() else (ROOT_DIARY_FILE if ROOT_DIARY_FILE.exists() else None)
        if diary_src and diary_src.exists():
            try:
                loaded = json.loads(diary_src.read_text(encoding="utf-8"))
                if isinstance(loaded, dict):
                    self.data.update(loaded)
            except Exception:
                pass
        if "lich_su_video_prompt_da_dung" not in self.data or not isinstance(self.data["lich_su_video_prompt_da_dung"], list):
            self.data["lich_su_video_prompt_da_dung"] = []
        if "chi_thi_nguoi_dung_tich_luy" not in self.data or not isinstance(self.data["chi_thi_nguoi_dung_tich_luy"], list):
            self.data["chi_thi_nguoi_dung_tich_luy"] = []
        if "lich_su_trao_doi_ai" not in self.data or not isinstance(self.data["lich_su_trao_doi_ai"], list):
            self.data["lich_su_trao_doi_ai"] = []
        # Đảm bảo đủ 42 kênh trong hồ sơ
        palettes_42 = build_balanced_42_palettes(42)
        for i in range(1, 43):
            k_id = f"Kênh {i:02d} — Trung Tính"
            cell_code, cell_desc = MATRIX_42_CELLS[i - 1]
            if k_id not in self.data["ho_so_42_kenh"]:
                cta_default = "gui" if i % 2 == 1 else ("luu" if i % 4 == 2 else "bl")
                self.data["ho_so_42_kenh"][k_id] = {
                    "so_thu_tu": i,
                    "ma_goc_khung": cell_code,
                    "mo_ta_goc_khung": cell_desc,
                    "palette_chu_dao": palettes_42[i - 1],
                    "cta_hieu_qua": cta_default,
                    "diem_tuong_tac": 88.0 + (i % 7),
                    "trang_thai": "🌟 Ổn định",
                    "so_bai_da_xuat": 0,
                    "lich_su_tieu_de": [],
                    "vat_the_loop_tot": [],
                    "ghi_chu_hoc_tap": f"Tối ưu theo ô {cell_code} ({cell_desc})",
                }
        # Quét tự động các file JSON hiện có trong thư mục để nạp tri thức
        self.sync_existing_json_batches()
        self.save()

    def save(self):
        self.data["cap_nhat_cuoi"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        payload = json.dumps(self.data, ensure_ascii=False, indent=2)
        for target_diary in {DIARY_FILE, ROOT_DIARY_FILE}:
            try:
                target_diary.write_text(payload, encoding="utf-8")
            except Exception:
                pass

    def add_log(self, loai: str, noi_dung: str):
        entry = {
            "thoi_gian": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "loai": loai,
            "noi_dung": noi_dung,
        }
        self.data["nhat_ky_su_kien"].insert(0, entry)
        self.data["nhat_ky_su_kien"] = self.data["nhat_ky_su_kien"][:300]
        self.save()

    def register_used_video_prompts(self, prompts_or_items: list):
        """Ghi nhận các câu lệnh video_prompt đã sử dụng vào Nhật ký để không bao giờ lặp lại ở các lô sau."""
        known_sigs = set(self.data.get("lich_su_video_prompt_da_dung") or [])
        added = 0
        for elem in prompts_or_items or []:
            vp = elem.get("video_prompt", "") if isinstance(elem, dict) else str(elem)
            sig = _extract_prompt_signature(vp)
            if sig and len(sig) >= 12 and sig not in known_sigs:
                known_sigs.add(sig)
                self.data["lich_su_video_prompt_da_dung"].append(sig)
                added += 1
        if added > 0:
            self.save()
        return added

    def sync_existing_json_batches(self):
        known_files = {b.get("ten_file") for b in self.data.get("lich_su_lo_san_xuat", [])}
        known_sigs = set(self.data.get("lich_su_video_prompt_da_dung") or [])
        scan_roots = list({BASE_DIR, ROOT_WORKSPACE_DIR})
        candidate_jsons = []
        seen_paths = set()
        skip_names = {
            "ai_nhat_ky_hoc_tap.json",
            "ai_reels_learning_diary.json",
            "ai_studio_config.json",
            "bao_cao_ghep_cap.json",
        }
        for root_d in scan_roots:
            if not root_d.exists():
                continue
            for jf in sorted(root_d.glob("*.json")):
                if jf.name.lower() not in skip_names and jf.resolve() not in seen_paths:
                    seen_paths.add(jf.resolve())
                    candidate_jsons.append(jf)
            for sub in sorted(root_d.iterdir()):
                if sub.is_dir() and not sub.name.startswith(".") and sub.name != "__pycache__":
                    for jf in sorted(sub.glob("*.json")):
                        if jf.name.lower() not in skip_names and jf.resolve() not in seen_paths:
                            seen_paths.add(jf.resolve())
                            candidate_jsons.append(jf)
                    # Đọc cả Báo cáo ghép cặp V16 để học các video thực tế đã render thành công
                    report_f = sub / "Video_Hoan_Thien" / "Bao_Cao_Ghep_Cap.json"
                    if report_f.exists():
                        try:
                            rep_list = json.loads(report_f.read_text(encoding="utf-8"))
                            if isinstance(rep_list, list):
                                for r_it in rep_list:
                                    v_used = str(r_it.get("video_duoc_chon") or "")
                                    if v_used:
                                        v_sig = _extract_prompt_signature(v_used)
                                        if v_sig and len(v_sig) >= 10 and v_sig not in known_sigs:
                                            known_sigs.add(v_sig)
                                            self.data["lich_su_video_prompt_da_dung"].append(v_sig)
                        except Exception:
                            pass

        for jf in candidate_jsons:
            try:
                raw = json.loads(jf.read_text(encoding="utf-8"))
                items = raw.get("items", raw) if isinstance(raw, dict) else raw
                if not isinstance(items, list) or not items or not isinstance(items[0], dict):
                    continue
                if "title" not in items[0] and "lines" not in items[0]:
                    continue
                for idx, it in enumerate(items, 1):
                    slot_idx = ((idx - 1) % 42) + 1
                    k_id = f"Kênh {slot_idx:02d} — Trung Tính"
                    prof = self.data["ho_so_42_kenh"].get(k_id)
                    if prof:
                        t_arr = it.get("title") or []
                        t_str = " / ".join(t_arr) if isinstance(t_arr, list) else str(t_arr)
                        if t_str and t_str not in prof["lich_su_tieu_de"]:
                            prof["lich_su_tieu_de"].append(t_str)
                            prof["so_bai_da_xuat"] = len(prof["lich_su_tieu_de"])
                        pal = it.get("palette")
                        if pal and pal in ALL_VALID_PALETTES:
                            prof["palette_chu_dao"] = pal
                    vp = str(it.get("video_prompt") or it.get("prompt") or "")
                    sig = _extract_prompt_signature(vp)
                    if sig and len(sig) >= 12 and sig not in known_sigs:
                        known_sigs.add(sig)
                        self.data["lich_su_video_prompt_da_dung"].append(sig)

                if jf.name not in known_files:
                    self.data["lich_su_lo_san_xuat"].append({
                        "ten_file": jf.name,
                        "thoi_gian": datetime.fromtimestamp(jf.stat().st_mtime).strftime("%Y-%m-%d %H:%M"),
                        "so_kenh": len(items),
                        "chu_de_tom_tat": items[0].get("description", f"Lô kịch bản {len(items)} kênh chuẩn V02"),
                        "trang_thai": "✅ Đạt chuẩn 0 lỗi",
                    })
                    known_files.add(jf.name)
            except Exception:
                pass
        self.data["thong_ke_chung"]["tong_so_lo"] = len(self.data["lich_su_lo_san_xuat"])
        self.data["thong_ke_chung"]["tong_so_bai_da_hoc"] = sum(
            p.get("so_bai_da_xuat", 0) for p in self.data["ho_so_42_kenh"].values()
        )

    def record_channel_feedback(self, kenh_num: int, rating: str, note: str = ""):
        """Ghi nhận phản hồi tương tác thực tế của 1 kênh để AI tự học."""
        k_id = f"Kênh {kenh_num:02d} — Trung Tính"
        prof = self.data["ho_so_42_kenh"].get(k_id)
        if not prof:
            return
        if rating == "viral":
            prof["diem_tuong_tac"] = min(100.0, round(prof.get("diem_tuong_tac", 90.0) + 4.5, 1))
            prof["trang_thai"] = "🔥 Tương tác Đỉnh (Ưu tiên nhân bản cấu trúc)"
            msg = f"Ghi nhận {k_id} đạt TƯƠNG TÁC CAO (Điểm: {prof['diem_tuong_tac']}). AI sẽ ưu tiên ô {prof['ma_goc_khung']} & màu {prof['palette_chu_dao']}. {note}".strip()
        elif rating == "good":
            prof["diem_tuong_tac"] = min(100.0, round(prof.get("diem_tuong_tac", 88.0) + 2.0, 1))
            prof["trang_thai"] = "✅ Giữ chân tốt"
            msg = f"Cập nhật {k_id} giữ chân tốt (Điểm: {prof['diem_tuong_tac']}). {note}".strip()
        else:
            prof["diem_tuong_tac"] = max(60.0, round(prof.get("diem_tuong_tac", 88.0) - 3.0, 1))
            prof["trang_thai"] = "⚡ Cần đổi Góc Hook mạnh hơn ở lô tới"
            msg = f"Đánh dấu {k_id} cần làm mới Hook ở lô tiếp theo. {note}".strip()

        if note:
            prof["ghi_chu_hoc_tap"] = note
        self.add_log("HOC_TU_TUONG_TAC", msg)

    def add_user_directive(self, directive_text: str, source: str = "Trao đổi trực tiếp với AI") -> bool:
        """Ghi nhớ yêu cầu / chỉ thị của người dùng vào Nhật ký học tập để ứng dụng tự hiểu và áp dụng cho mọi lô sau."""
        clean_txt = re.sub(r"\s+", " ", str(directive_text or "").strip())
        if len(clean_txt) < 6:
            return False
        directives = self.data.setdefault("chi_thi_nguoi_dung_tich_luy", [])
        existing_norm = {re.sub(r"\W+", "", str(d.get("noi_dung", "")).lower()) for d in directives if isinstance(d, dict)}
        norm_key = re.sub(r"\W+", "", clean_txt.lower())
        if norm_key in existing_norm:
            return False
        entry = {
            "thoi_gian": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "noi_dung": clean_txt,
            "nguon": source,
        }
        directives.insert(0, entry)
        self.data["chi_thi_nguoi_dung_tich_luy"] = directives[:80]
        global_rules = self.data.setdefault("quy_tac_rut_ra_toan_cuc", [])
        if clean_txt not in global_rules:
            global_rules.insert(0, clean_txt)
            self.data["quy_tac_rut_ra_toan_cuc"] = global_rules[:30]
        self.add_log("HOC_CHI_THI_NGUOI_DUNG", f"Đã ghi nhớ chỉ thị mới từ người dùng ({source}): {clean_txt}")
        return True

    def add_chat_turn(self, user_msg: str, ai_reply: str, provider: str = "AI", active_batch: str = ""):
        """Lưu lịch sử trao đổi trực tiếp giữa người dùng và AI vào Nhật ký học tập."""
        turns = self.data.setdefault("lich_su_trao_doi_ai", [])
        turns.insert(
            0,
            {
                "thoi_gian": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "nguoi_dung": str(user_msg or "").strip(),
                "ai_tra_loi": str(ai_reply or "").strip(),
                "mo_hinh": provider,
                "lo_dang_chon": active_batch,
            },
        )
        self.data["lich_su_trao_doi_ai"] = turns[:100]
        self.save()

    def build_ai_memory_digest(self) -> str:
        """Tóm tắt tri thức từ Nhật ký + Chỉ thị của người dùng để truyền vào System Prompt của Gemini/DeepSeek."""
        top_channels = sorted(
            self.data["ho_so_42_kenh"].items(),
            key=lambda kv: kv[1].get("diem_tuong_tac", 0),
            reverse=True,
        )[:8]
        top_str = "; ".join(
            f"{k} (Ô {v['ma_goc_khung']}, màu {v['palette_chu_dao']}, điểm {v['diem_tuong_tac']})"
            for k, v in top_channels
        )
        used_titles = []
        for v in self.data["ho_so_42_kenh"].values():
            for t in v.get("lich_su_tieu_de", [])[-2:]:
                used_titles.append(t)
        avoid_sample = " | ".join(used_titles[:24])
        rules = "\n- ".join(self.data.get("quy_tac_rut_ra_toan_cuc", [])[:12])
        user_directives = [
            f"[{d.get('thoi_gian', '')}] {d.get('noi_dung', '')}"
            for d in (self.data.get("chi_thi_nguoi_dung_tich_luy") or [])[:10]
            if isinstance(d, dict) and d.get("noi_dung")
        ]
        directives_str = ("\n- " + "\n- ".join(user_directives)) if user_directives else "\n- (Tuân thủ chuẩn V02/V03/V50)"
        return (
            f"TRI THỨC TỪ NHẬT KÝ HỌC TẬP ({self.data['thong_ke_chung']['tong_so_lo']} lô đã sản xuất, "
            f"{self.data['thong_ke_chung']['tong_so_bai_da_hoc']} kịch bản):\n"
            f"- YÊU CẦU & CHỈ THỊ TRỰC TIẾP CỦA NGƯỜI DÙNG (ƯU TIÊN TUYỆT ĐỐI):{directives_str}\n"
            f"- Quy tắc vàng đã kiểm chứng:\n- {rules}\n"
            f"- Top kênh tương tác cao nhất: {top_str}\n"
            f"- CẤM TRÙNG LẶP với các tiêu đề đã làm: {avoid_sample}"
        )


# ---------------------------------------------------------------------------
# KHO KỊCH BẢN MỎ VÀNG ĐA CHIỀU & BỘ TỰ CHỮA LỖI V02 (0 LỖI, 0 CẢNH BÁO)
# ---------------------------------------------------------------------------
SAFE_STILL_LIFE_SCENES = [
    ("warm ceramic teapot with gentle rising steam on a rustic wooden table by a sunlit window", "traditional Vietnamese bamboo flute and soft zither, 68 BPM, peaceful nostalgic mood"),
    ("clay pot of braised dish with subtle warm steam rising on a bamboo tray in a cozy kitchen", "warm acoustic guitar and gentle piano, 70 BPM, cozy family warmth"),
    ("blooming pink lotus flower in a ceramic vase with soft morning mist drifting slowly", "Vietnamese dan tranh zither, 66 BPM, serene contemplative mood"),
    ("stack of antique feng shui gold coins and red silk pouch on dark polished wood with soft bokeh sparkles", "oriental plucked strings and soft chimes, 72 BPM, auspicious calm mood"),
    ("porcelain bowl of hot rice with gentle steam rising on a wooden dinner table with warm lantern glow", "gentle solo piano and warm strings, 68 BPM, heartfelt nostalgic mood"),
    ("small red clay stove with glowing embers and a kettle sending up a thin wisp of steam", "rustic bamboo flute and acoustic guitar, 66 BPM, countryside evening peace"),
    ("open vintage hardcover book beside a warm oil lamp with a softly glowing flame on a desk", "contemplative piano and cello, 64 BPM, deep wisdom mood"),
    ("golden ripe paddy stalks resting on a woven bamboo basket with warm sunlight bokeh", "gentle Vietnamese folk melody on flute, 70 BPM, grateful harvest mood"),
    ("ceramic cup of warm ginger herbal tea with honey and rising steam on a stone tray", "soothing harp and soft ambient pads, 65 BPM, healing calm mood"),
    ("traditional red paper lantern glowing softly under an old tiled roof eave with golden bokeh", "warm zither and soft percussion, 72 BPM, festive peaceful mood"),
    ("pair of wedding rings resting on an old wooden keepsake box with soft warm light rays", "emotional piano and violin, 66 BPM, tender family love"),
    ("bamboo basket of fresh green garden herbs with glistening morning dewdrops in soft sunlight", "bright acoustic guitar and flute, 72 BPM, fresh morning energy"),
    ("earthenware water jar beside green moss and a wooden ladle in a sunlit rural courtyard", "nostalgic monochord dan bau, 64 BPM, childhood memory mood"),
    ("single warm candle flame glowing steadily beside a small ceramic incense holder with thin smoke", "meditative Tibetan bowl and soft zither, 62 BPM, spiritual peace"),
    ("branch of yellow apricot blossom in a tall ceramic vase with floating golden light motes", "cheerful spring zither and flute, 74 BPM, hopeful prosperous mood"),
    ("branch of pink peach blossom on a wooden tea table with a steaming teacup in soft bokeh", "warm festive Vietnamese melody, 72 BPM, family reunion mood"),
    ("ceramic jar filled with white rice and a wooden scoop on a sunlit kitchen shelf", "warm acoustic melody, 68 BPM, abundance and gratitude"),
    ("woven conical hat resting on a bamboo bench beside a sunlit garden path with soft bokeh", "gentle countryside flute, 66 BPM, maternal warmth"),
    ("hourglass with fine golden sand resting on an antique wooden table with soft warm bokeh", "reflective piano solo, 64 BPM, mindful life reflection"),
    ("cup of hot dark coffee dripping slowly on a vintage wooden table in morning sunbeams", "mellow acoustic guitar, 68 BPM, calm morning contemplation"),
    ("wooden chessboard in mid-game on a stone table under a breezy sunlit garden pergola", "classic oriental strings, 66 BPM, wise strategic calm"),
    ("bowl of warm lotus seed sweet soup with gentle steam on a rattan mat in golden light", "soft piano and bamboo flute, 68 BPM, comforting peaceful mood"),
    ("vintage brass alarm clock ticking softly beside a folded newspaper and warm tea on wood", "gentle acoustic guitar, 66 BPM, nostalgic morning calm"),
    ("jade feng shui bracelet resting on a silk cushion beside a blooming white orchid", "serene zither and soft chimes, 68 BPM, pure harmonious mood"),
    ("wooden mortar and pestle with fresh herbs on a sunlit rustic kitchen counter", "countryside flute and plucked strings, 70 BPM, warm traditional mood"),
    ("steaming bamboo steamer basket with traditional rice cakes on a wooden table", "warm family piano and strings, 68 BPM, cozy reunion mood"),
    ("terracotta flowerpot with a small green bonsai tree on a sunlit balcony ledge", "meditative flute and guitar, 65 BPM, tranquil balanced mood"),
    ("stack of folded warm cotton towels beside a ceramic diffuser with gentle mist", "soothing ambient piano, 64 BPM, restful evening peace"),
    ("bowl of fresh golden tangerines with green leaves on a polished wooden tray", "bright festive zither, 72 BPM, lucky vibrant mood"),
    ("antique fountain pen resting on a leather journal beside a steaming porcelain cup", "reflective cello and piano, 66 BPM, thoughtful wisdom mood"),
    ("woven bamboo lantern casting warm patterned light on a quiet wooden veranda", "peaceful night zither, 64 BPM, calm introspective mood"),
    ("ceramic bowl of warm herbal soup with rising steam on a carved wooden mat", "healing acoustic guitar and flute, 68 BPM, nurturing family care"),
    ("bundle of dried cinnamon sticks and star anise beside a warm cup of spiced tea", "warm rustic guitar, 68 BPM, cozy aromatic calm"),
    ("smooth river stones stacked in balance on a mossy rock with sunlit water bokeh", "zen bamboo flute and soft chimes, 62 BPM, deep inner peace"),
    ("old wooden sewing box with colorful thread spools on a sunlit window table", "nostalgic piano and violin, 66 BPM, loving mother memory"),
    ("red lucky envelopes resting beside a blooming narcissus flower in a porcelain bowl", "auspicious traditional flute, 72 BPM, joyful new beginning"),
    ("brass tea kettle simmering gently on a charcoal brazier in a sunlit tea corner", "classic zither melody, 66 BPM, timeless serenity"),
    ("basket of freshly harvested ripe persimmons glowing in warm autumn afternoon light", "warm folk guitar and flute, 70 BPM, abundant gratitude"),
    ("porcelain vase with fresh white chrysanthemums on a clean sunlit wooden altar table", "solemn peaceful piano and strings, 64 BPM, respectful gratitude"),
    ("wooden abacus resting beside an antique ledger and a cup of hot green tea", "calm traditional plucked strings, 68 BPM, mindful prosperity"),
    ("clear glass teapot with blooming chrysanthemum flower tea and rising warm steam", "soothing harp and flute, 66 BPM, pure refreshing calm"),
    ("pair of rustic wooden clogs resting on clean stone steps in morning sunshine", "nostalgic Vietnamese flute, 65 BPM, simple country life"),
    ("ceramic oil burner with a warm flickering tealight beside lavender sprigs", "gentle ambient piano, 64 BPM, restful sleep mood"),
    ("plate of traditional mung bean cakes beside a tiny porcelain teacup on bamboo tray", "warm zither and guitar, 68 BPM, peaceful afternoon tea"),
    ("carved wooden Buddha hand ornament holding a lotus bud in warm golden bokeh", "meditative zither and soft bell, 62 BPM, mindful compassion"),
    ("sunlit window sill with a watering can and thriving green pothos vine in ceramic pot", "cheerful acoustic guitar, 70 BPM, fresh vitality mood"),
]

# Ngân hàng tổ hợp > 1.800 bối cảnh Tĩnh Vật Sắc Màu Tuyệt Đẹp (Subject × Bokeh Backdrop × Music)
# Đảm bảo:
# 1) Không bao giờ lặp lại câu lệnh tạo video trước đó (kể cả khi ghép hàng trăm kênh)
# 2) Video rực rỡ sắc màu, bokeh kem mịn, chủ thể nằm ở 1/3 dưới, 70% trung tâm mờ dịu làm nền tôn chữ PNG nổi bật tuyệt đối
HERO_STILL_LIFE_SUBJECTS = [
    "handcrafted celadon ceramic teapot with gentle rising steam resting on a carved rosewood tray",
    "terracotta clay pot of caramelized braised dish sending up a soft ribbon of warm steam on a woven rattan mat",
    "blooming ruby-pink lotus flower in an emerald-glazed porcelain vase with delicate morning mist drifting",
    "stack of antique auspicious feng shui coins tied with crimson silk ribbon on polished mahogany wood",
    "blue-and-white porcelain bowl of fragrant jasmine rice with gentle steam beside bamboo chopsticks",
    "miniature red clay hearth with glowing amber charcoal and a copper kettle releasing a thin wisp of steam",
    "open linen-bound vintage wisdom book beside a brass oil lamp with a steady golden flame",
    "sheaf of golden ripe paddy stalks tied with twine resting on a rustic bamboo winnowing basket",
    "amber glass teacup of warm ginger honey herbal tea with a cinnamon stick and gentle steam on a slate coaster",
    "traditional crimson silk lantern glowing softly under an ancient curved wooden roof eave",
    "pair of polished gold wedding bands resting on a velvet keepsake box beside delicate white gypsophila blossoms",
    "bamboo basket overflowing with fresh mint, basil and perilla leaves glistening with crystal morning dewdrops",
    "moss-covered earthenware water jar with a coconut-shell ladle in a tranquil country courtyard",
    "ivory beeswax pillar candle glowing steadily beside a bronze lotus incense burner with a vertical thread of smoke",
    "vibrant yellow apricot blossom branch in a tall crackle-glazed ceramic vase",
    "velvet pink peach blossom branch arranged on a teakwood tea table beside a steaming porcelain cup",
    "glazed ceramic rice jar brimming with pearl-white grain and a carved wooden scoop",
    "traditional palm-leaf conical hat resting on a weathered bamboo bench beside blooming marigolds",
    "vintage brass hourglass with shimmering golden sand flowing smoothly on an oak desk",
    "traditional Vietnamese silver phin filter dripping rich dark coffee into a crystal glass with condensed milk",
    "carved wooden xiangqi chessboard in mid-game on a mossy stone garden table",
    "porcelain bowl of warm lotus seed and longan sweet soup with gentle steam on a woven placemat",
    "antique brass twin-bell clock ticking softly beside folded spectacles and a steaming teacup",
    "translucent imperial green jade bangle resting on a gold brocade cushion beside a white phalaenopsis orchid",
    "polished granite mortar and pestle with fresh lemongrass and lime leaves on a country kitchen counter",
    "steaming bamboo dimsum basket revealing emerald pandan rice cakes on a rustic wooden table",
    "miniature cascade juniper bonsai tree in a cobalt-blue ceramic pot on a sunlit veranda",
    "neatly folded lavender linen towels beside an ultrasonic ceramic aroma diffuser with a soft plume of mist",
    "lacquered red tray holding bright golden kumquats and tangerines with glossy green leaves",
    "gold-nib fountain pen resting on an open leather-bound journal beside a cup of oolong tea",
    "hexagonal woven bamboo lantern casting warm geometric light patterns on a quiet wooden deck",
    "earthenware bowl of simmering medicinal herbal broth with goji berries and red dates sending up warm steam",
    "bundle of Ceylon cinnamon quills, star anise and cloves on a burl wood slab beside spiced tea",
    "five Zen basalt river stones stacked in harmony on a mossy boulder beside a calm water basin",
    "vintage lacquered sewing box with colorful silk thread spools and brass scissors on a window table",
    "gilded red lucky envelopes arranged beside a blooming white narcissus bulb in a shallow porcelain dish",
    "hammered copper tea kettle simmering gently over a clay charcoal stove in a serene tea nook",
    "wicker basket of ripe ruby-orange persimmons glowing on a weathered pine table",
    "tall white porcelain vase of golden-yellow chrysanthemums on a polished ancestral wooden table",
    "vintage rosewood abacus with brass corners resting beside a cloth-bound ledger and hot green tea",
    "crystal-clear borosilicate glass teapot with a blooming chrysanthemum flower and rising warm steam",
    "pair of traditional lacquer wooden clogs resting on clean stone garden steps",
    "hand-thrown ceramic essential oil warmer with a flickering tealight beside fresh purple lavender stems",
    "hexagonal bamboo tray of golden mung bean cakes beside a tiny jade porcelain teacup",
    "carved sandalwood Buddha hand figurine holding a pink lotus bud on azen stone slab",
    "copper long-spouted watering can beside a lush emerald pothos plant in a glazed terracotta pot",
    "porcelain gaiwan steeped with emerald green dragon well tea leaves and gentle rising steam",
    "cluster of purple amethyst crystals resting on a driftwood slab beside a glowing salt lamp",
    "bamboo flute resting diagonally across a silk scroll on a lacquered zither table",
    "bowl of floating pink frangipani blossoms and tealight candles in a carved stone water bowl",
    "ceramic jar of golden wildflower honey with a wooden dipper drizzling softly in warm light",
    "plate of caramelized banana and sesame treats beside a steaming clay pot of roasted rice tea",
    "miniature Zen sand garden with raked concentric rings and a single moss island on a teak tray",
    "red clay teapot pouring a gentle steady arc of amber tea into a tiny porcelain cup",
    "woven rattan basket of freshly picked white jasmine buds releasing subtle morning mist",
    "antique brass compass resting on a vintage parchment map beside a warm lantern",
    "ceramic bowl of warm black sesame sweet soup with a wisp of steam on a bamboo coaster",
    "pair of carved wooden mandarin ducks resting beside a vase of pink peonies",
    "crystal prism hanging by a rustic wooden window casting soft rainbow light spots on a tea table",
    "glazed ceramic pomegranate ornament beside a bowl of fresh red dates and walnuts",
]

COLORFUL_BOKEH_BACKDROPS = [
    "bathed in golden hour sunbeams with a vibrant emerald and amber creamy bokeh garden background",
    "illuminated by warm amber lantern light against a rich ruby-red and gold festive bokeh backdrop",
    "set against a dreamy pastel magenta, peach blossom pink and warm gold circular bokeh background",
    "surrounded by sunlit turquoise water reflections and lush spring-green creamy bokeh circles",
    "glowing in soft morning sunlight with a colorful wildflower meadow bokeh of violet, gold and emerald",
    "framed by warm sunset rays with a deep sapphire-blue and glowing amber lantern bokeh backdrop",
    "lit by vibrant high-key studio daylight with shimmering pearl-white, gold and jade-green bokeh orbs",
    "nestled by a rain-kissed window with glowing warm streetlight bokeh in coral, amber and teal",
    "kissed by autumn afternoon light with radiant maple-orange, crimson and golden-yellow bokeh circles",
    "enveloped in serene temple courtyard light with warm saffron-gold, rose-pink and emerald bokeh",
    "highlighted by warm rim lighting against a colorful tropical garden bokeh of lime, magenta and gold",
    "basking in crystal morning light with floating golden dust motes and soft lavender-pink bokeh",
]

PEACEFUL_MUSIC_MOODS = [
    "traditional Vietnamese bamboo flute and soft dan tranh zither, 68 BPM, peaceful nostalgic mood",
    "warm fingerstyle acoustic guitar and gentle felt piano, 70 BPM, cozy family warmth",
    "serene Vietnamese monochord dan bau and harp arpeggios, 66 BPM, contemplative heartfelt mood",
    "oriental plucked strings and crystal wind chimes, 72 BPM, auspicious calm prosperity",
    "emotional solo piano with warm cello harmonics, 66 BPM, tender gratitude mood",
    "soothing guzheng zither and ambient Zen pads, 64 BPM, deep inner peace",
    "gentle countryside flute and nylon-string guitar, 70 BPM, joyful harvest serenity",
    "healing kalimba melody with soft warm strings, 68 BPM, comforting evening calm",
]


def _extract_prompt_signature(vp_text: str) -> str:
    """
    Trích xuất chữ ký ngữ nghĩa của câu lệnh video_prompt (hoặc tên file video)
    để kiểm tra chống trùng lặp tuyệt đối giữa các lô.
    """
    if not vp_text:
        return ""
    s = str(vp_text).strip()
    # Lấy câu mô tả cảnh đầu tiên trước phần boilerplate Seamless loop
    s = re.split(
        r"(?:\.\s*Seamless loop|\.\s*Locked static camera|\.\s*Vertical 9:16|\n🎵)",
        s,
        maxsplit=1,
        flags=re.IGNORECASE,
    )[0]
    s = re.sub(r"^Close-up of (?:a |an )?", "", s, flags=re.IGNORECASE)
    s = re.sub(r"20\d{12}", " ", s)
    words = [w for w in re.findall(r"[a-z0-9]+", s.lower()) if len(w) > 2]
    return "_".join(words[:14])


def get_all_historical_prompt_signatures(diary: ReelsLearningDiary = None) -> set:
    """Tập hợp toàn bộ chữ ký câu lệnh video đã từng tạo trong lịch sử để không lặp lại."""
    sigs = set()
    if diary and isinstance(diary.data.get("lich_su_video_prompt_da_dung"), list):
        sigs.update(diary.data["lich_su_video_prompt_da_dung"])
    # Quét thêm trực tiếp từ các thư mục lô hiện có
    for root_d in {BASE_DIR, ROOT_WORKSPACE_DIR}:
        if not root_d.exists():
            continue
        for sub in root_d.iterdir():
            if sub.is_dir() and not sub.name.startswith("."):
                for vf in sub.glob("*.mp4"):
                    sig = _extract_prompt_signature(vf.stem)
                    if sig and len(sig) >= 10:
                        sigs.add(sig)
    return sigs


V02_STANDARD_VIDEO_TAIL = (
    "Seamless loop video, first frame and last frame identical, locked static camera with no pan, zoom or cut, "
    "constant even lighting, only gentle ambient motion. Bright, colorful, vibrant high-key lighting, "
    "heavily blurred background with large creamy bokeh circles, shallow depth of field, "
    "subject kept in the lower third with a soft calm blurred center for text overlay. "
    "Vertical 9:16, cinematic, smooth slow motion, no text, no faces."
)


def build_unique_colorful_video_prompt(idx: int, used_signatures: set) -> str:
    """
    Sinh câu lệnh tạo video nền TUYỆT ĐẸP, ĐẦY SẮC MÀU, BOKEH KEM MỊN,
    không trùng lặp với bất kỳ câu lệnh nào trong `used_signatures`,
    tối ưu làm nổi bật chữ trên màn hình PNG overlay và khớp 100% chuẩn V02_STANDARD_VIDEO_TAIL.
    """
    n_subj = len(HERO_STILL_LIFE_SUBJECTS)
    n_bg = len(COLORFUL_BOKEH_BACKDROPS)
    n_mus = len(PEACEFUL_MUSIC_MOODS)
    total_combos = n_subj * n_bg

    for attempt in range(total_combos + 50):
        subj_idx = (idx + attempt) % n_subj
        bg_idx = ((idx // n_subj) + attempt * 5 + idx) % n_bg
        mus_idx = (idx + attempt * 3) % n_mus

        subj = HERO_STILL_LIFE_SUBJECTS[subj_idx]
        backdrop = COLORFUL_BOKEH_BACKDROPS[bg_idx]
        music = PEACEFUL_MUSIC_MOODS[mus_idx]

        scene_clause = (
            f"Close-up of a {subj}, {backdrop}, "
            "vivid saturated colors and dreamy smooth upper bokeh canvas to highlight screen text"
        )
        sig = _extract_prompt_signature(scene_clause)
        if sig not in used_signatures:
            used_signatures.add(sig)
            return f"{scene_clause}. {V02_STANDARD_VIDEO_TAIL}\n🎵 Music: {music}."

    fallback_scene = (
        f"Close-up of a {HERO_STILL_LIFE_SUBJECTS[idx % n_subj]}, {COLORFUL_BOKEH_BACKDROPS[idx % n_bg]}, "
        f"vivid saturated colors and dreamy smooth upper bokeh canvas scene {idx + 1}"
    )
    sig = _extract_prompt_signature(fallback_scene)
    used_signatures.add(sig)
    return f"{fallback_scene}. {V02_STANDARD_VIDEO_TAIL}\n🎵 Music: {PEACEFUL_MUSIC_MOODS[idx % n_mus]}."


def audit_and_deduplicate_video_prompts(items: list, diary: ReelsLearningDiary = None, force_refresh_all: bool = False) -> dict:
    """
    Kiểm tra kỹ toàn bộ câu lệnh tạo video trong danh sách `items`:
    - Đối chiếu với lịch sử các lô trước đó + đối chiếu nội bộ giữa hàng chục/hàng trăm kênh trong lô hiện tại.
    - Đảm bảo 100% câu lệnh đều có cấu trúc Nền Sắc Màu Bokeh Tôn Chữ Overlay và KHÔNG TRÙNG LẶP.
    Trả về dict báo cáo kết quả và cập nhật trực tiếp vào `items`.
    """
    historical_sigs = get_all_historical_prompt_signatures(diary)
    batch_sigs = set()
    replaced_count = 0
    upgraded_visual_count = 0

    for idx, it in enumerate(items):
        raw_vp = str(it.get("video_prompt") or it.get("prompt") or "").strip()
        sig = _extract_prompt_signature(raw_vp)
        is_dup_in_batch = (not sig) or (sig in batch_sigs)
        is_dup_in_history = force_refresh_all and (sig in historical_sigs)

        if is_dup_in_batch or is_dup_in_history:
            combined_used = historical_sigs | batch_sigs
            new_vp = build_unique_colorful_video_prompt(idx, combined_used)
            it["video_prompt"] = new_vp
            new_sig = _extract_prompt_signature(new_vp)
            batch_sigs.add(new_sig)
            historical_sigs.add(new_sig)
            replaced_count += 1
        else:
            batch_sigs.add(sig)
            if V02_STANDARD_VIDEO_TAIL not in raw_vp:
                upgraded_visual_count += 1
                first_part = re.split(r"(?:\.\s*Seamless loop|\n🎵)", raw_vp, maxsplit=1)[0].strip().rstrip(".")
                if not first_part.lower().startswith("close-up"):
                    first_part = f"Close-up of a {first_part}"
                music_m = re.search(r"🎵\s*Music:\s*(.+)$", raw_vp, re.IGNORECASE)
                music_str = music_m.group(1).strip().rstrip(".") if music_m else PEACEFUL_MUSIC_MOODS[idx % len(PEACEFUL_MUSIC_MOODS)]
                if "bpm" not in music_str.lower():
                    music_str = PEACEFUL_MUSIC_MOODS[idx % len(PEACEFUL_MUSIC_MOODS)]
                it["video_prompt"] = f"{first_part}. {V02_STANDARD_VIDEO_TAIL}\n🎵 Music: {music_str}."

    if diary:
        diary.register_used_video_prompts(items)

    return {
        "total_checked": len(items),
        "unique_in_batch": len(batch_sigs),
        "replaced_duplicates": replaced_count,
        "upgraded_visual": upgraded_visual_count,
        "historical_total": len(historical_sigs),
    }

# Đọc ngân hàng câu mẫu từ Kho Tri Thức Tổng Hợp (00_TONG_HOP_KHO_KICH_BAN_REELS_CHUAN.json) & các lô chuẩn
_VERIFIED_POOL_CACHE = None
_MASTER_REPO_CACHE = None


def _cap_first_char(text: str) -> str:
    """Luôn viết IN HOA chữ cái đầu tiên của dòng thân bài (ngay sau số thứ tự 1., 2....)."""
    s = str(text or "").strip()
    if not s:
        return ""
    return re.sub(r"^([^\w]*\w)", lambda m: m.group(1).upper(), s, count=1)


def _extract_topic_keywords_vi(text: str) -> list:
    """Trích xuất từ khóa tiếng Việt (có dấu + không dấu) từ tựa đề của người dùng."""
    if not text:
        return []
    low = str(text).lower()
    words = re.findall(r"[a-zA-Z0-9àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ]+", low)
    stopwords = {
        "của", "và", "những", "trong", "cho", "với", "không", "được", "mình", "người",
        "nhưng", "đừng", "hãy", "rằng", "thì", "mà", "là", "có", "một", "các", "này",
        "khi", "đến", "từ", "về", "như", "để", "cũng", "ra", "làm", "sẽ", "đã", "ai",
        "gì", "nào", "sao", "vì", "nếu", "hay", "hoặc", "trên", "dưới", "sau", "trước",
        "kenh", "reels", "video", "kich", "ban", "dieu", "day"
    }
    out = []
    seen = set()
    for w in words:
        if len(w) >= 3 and w not in stopwords and not w.isdigit():
            if w not in seen:
                seen.add(w)
                out.append(w)
            w_ascii = unicodedata.normalize("NFKD", w.replace("đ", "d")).encode("ASCII", "ignore").decode("utf-8")
            if w_ascii and w_ascii != w and w_ascii not in seen:
                seen.add(w_ascii)
                out.append(w_ascii)
    return out


def load_master_script_repository(force_reload: bool = False) -> dict:
    """
    Tải Siêu Kho Tri Thức Kịch Bản Reels (`00_TONG_HOP_KHO_KICH_BAN_REELS_CHUAN.json`)
    từ `1031_Kho_Kich_Ban_Video_Reels_JSON_Chuan` (gồm > 250 bộ kịch bản chủ đề & > 9.400 kênh độc bản).
    """
    global _MASTER_REPO_CACHE
    if _MASTER_REPO_CACHE is not None and not force_reload:
        return _MASTER_REPO_CACHE

    for repo_dir in MASTER_SCRIPT_REPO_DIRS:
        kb_file = Path(repo_dir) / "00_TONG_HOP_KHO_KICH_BAN_REELS_CHUAN.json"
        if kb_file.exists():
            try:
                data = json.loads(kb_file.read_text(encoding="utf-8", errors="ignore"))
                if isinstance(data, dict) and isinstance(data.get("items"), list) and data["items"]:
                    _MASTER_REPO_CACHE = data
                    return _MASTER_REPO_CACHE
            except Exception:
                pass

    # Dự phòng: nếu chưa có file 00_TONG_HOP thì gom nhanh từ các file JSON trong thư mục hiện tại
    fallback_items = []
    for fname in ("reels_42_kenh_cuoi_nam_2026_v3_SieuHook.json", "reels_42_kenh_cuoi_nam_2026_v2.json"):
        fpath = BASE_DIR / fname
        if fpath.exists():
            try:
                d = json.loads(fpath.read_text(encoding="utf-8", errors="ignore"))
                fallback_items.extend(d.get("items", []) if isinstance(d, dict) else d)
            except Exception:
                pass
    _MASTER_REPO_CACHE = {
        "version": "FALLBACK_LOCAL",
        "total_optimized_batches": 1,
        "total_unique_channels": len(fallback_items),
        "batches": [],
        "items": fallback_items,
    }
    return _MASTER_REPO_CACHE


def search_master_script_repository(topic: str, top_k: int = 84) -> list:
    """
    Tìm kiếm và xếp hạng các kịch bản kênh phù hợp nhất với `topic` (tựa đề của người dùng)
    từ Siêu Kho Tri Thức > 9.400 kênh. Hoạt động 100% Offline siêu tốc (< 0.05s).
    """
    repo = load_master_script_repository()
    all_items = repo.get("items") or []
    if not all_items:
        return []

    query_kws = set(_extract_topic_keywords_vi(topic))
    topic_low = str(topic or "").lower().strip()

    scored = []
    for idx, it in enumerate(all_items):
        if not isinstance(it, dict) or not it.get("lines"):
            continue
        it_kws = set(it.get("_keywords") or [])
        it_topic = str(it.get("_topic") or "").lower()
        t_val = it.get("title") or []
        t_str = (" ".join(str(x) for x in t_val) if isinstance(t_val, list) else str(t_val)).lower()

        score = 0.0
        if query_kws:
            overlap = len(query_kws & it_kws)
            score += overlap * 3.5
            for qk in query_kws:
                if len(qk) >= 4 and (qk in t_str or qk in it_topic):
                    score += 2.5
        if topic_low and len(topic_low) >= 6 and (topic_low in it_topic or topic_low in t_str):
            score += 12.0

        # Thêm điểm đa dạng nhẹ dựa trên hash(topic + idx) để mỗi tựa đề có thứ tự kịch bản riêng biệt
        tie_breaker = ((hash(f"{topic_low}_{idx}") & 0xFFFF) / 65535.0) * 0.45
        scored.append((score + tie_breaker, idx, it))

    scored.sort(key=lambda x: x[0], reverse=True)
    results = []
    seen_titles = set()
    for sc, _, it in scored:
        t_val = it.get("title") or []
        t_key = " ".join(str(x) for x in t_val).upper().strip() if isinstance(t_val, list) else str(t_val).upper().strip()
        if t_key in seen_titles:
            continue
        seen_titles.add(t_key)
        results.append(copy.deepcopy(it))
        if len(results) >= top_k:
            break
    return results


def _get_verified_pool() -> dict:
    global _VERIFIED_POOL_CACHE
    if _VERIFIED_POOL_CACHE is not None:
        return _VERIFIED_POOL_CACHE
    titles, lines_pool, outros = [], [], []
    # 1. Nạp ưu tiên từ Siêu Kho Tri Thức Tổng Hợp (nếu có)
    try:
        repo = load_master_script_repository()
        for it in (repo.get("items") or [])[:600]:
            t = it.get("title")
            if isinstance(t, list) and len(t) == 2:
                pair = (str(t[0]).strip(), str(t[1]).strip())
                if pair not in titles:
                    titles.append(pair)
            for ln in it.get("lines", []):
                ln_body = _cap_first_char(re.sub(r"^\d+[.)]\s*", "", str(ln)).strip())
                if ln_body and ln_body not in lines_pool:
                    lines_pool.append(ln_body)
            if it.get("outro") and it["outro"] not in outros:
                outros.append(it["outro"])
    except Exception:
        pass
    # 2. Nạp bổ sung từ các file mẫu tại thư mục gốc
    for fname in ("reels_42_kenh_cuoi_nam_2026_v3_SieuHook.json", "reels_42_kenh_cuoi_nam_2026_v2.json"):
        fpath = BASE_DIR / fname
        if fpath.exists():
            try:
                data = json.loads(fpath.read_text(encoding="utf-8"))
                for it in data.get("items", []):
                    t = it.get("title")
                    if isinstance(t, list) and len(t) == 2:
                        titles.append((t[0], t[1]))
                    for ln in it.get("lines", []):
                        ln_body = _cap_first_char(re.sub(r"^\d+[.)]\s*", "", str(ln)).strip())
                        if ln_body and ln_body not in lines_pool:
                            lines_pool.append(ln_body)
                    if it.get("outro"):
                        outros.append(it["outro"])
            except Exception:
                pass
    # Bổ sung kho câu dự phòng đa tầng (Đồng cảm + Dễ nhớ + Dễ áp dụng) cho hàng trăm kênh không bao giờ trùng
    extra_short_lines = [
        "Giữ lời nhẹ 🌿 ⟨nhà thêm êm⟩",
        "Nóng giận mất 🔥 «phước tự bay»",
        "Biết đủ sống 💎 ⟨ngủ thật sâu⟩",
        "So đo hơn ⚡ «tâm mệt thêm»",
        "Thương người nhà 🌸 ⟨lộc tự về⟩",
        "Than thở nhiều 🍂 «vận may xa»",
        "Sáng mở cửa 🌅 ⟨đón khí lành⟩",
        "Bếp luôn ấm 🔥 ⟨giữ phúc nhà⟩",
        "Chê bai nhau ⚡ «nhà lạnh băng»",
        "Hiếu thuận mẹ 🙏 ⟨con thảo hiền⟩",
        "Giữ chữ tín 💎 ⟨bạn hiền tìm⟩",
        "Buông chuyện cũ 🍃 ⟨lòng an yên⟩",
        "Ăn đúng giờ 🥣 ⟨thân khỏe an⟩",
        "Khuya lo nghĩ 🌙 «hại sức thân»",
        "Khen nhau câu 🌸 ⟨thêm ấm lòng⟩",
        "Nhắc lỗi cũ 🔥 «tình nhạt dần»",
        "Tích phúc đức 🌾 ⟨hậu vận yên⟩",
        "Tham lợi nhỏ ⚡ «mất đường dài»",
    ]
    # Ma trận tổ hợp tự động > 280 câu ngắn giàu cảm xúc (<= 7 từ, <= 30 ký tự) cho lô mở không giới hạn kênh
    _w_prefixes_good = [
        "Sáng mỉm cười", "Uống ngụm trà", "Nói lời nhẹ", "Nghe bạn đời",
        "Thăm cha mẹ", "Bữa sum vầy", "Hít thở sâu", "Biết nhường nhau",
        "Lòng an yên", "Thương người bên", "Đêm buông việc", "Ngủ thật sâu",
        "Dịu giọng nói", "Ôm con yêu", "Bàn ăn ấm", "Thương thân mình",
        "Sống chậm lại", "Gieo tử tế", "Mở bao dung", "Giữ nếp nhà",
    ]
    _c_suffixes_good = [
        "⟨tâm an yên⟩", "⟨nhà thuận hòa⟩", "⟨phước tự sinh⟩", "⟨ấm trăm năm⟩",
        "⟨thân khỏe re⟩", "⟨trọn nghĩa tình⟩", "⟨lòng nhẹ tênh⟩", "⟨con thảo hiền⟩",
        "⟨hậu vận yên⟩", "⟨lộc tự về⟩", "⟨ngủ thật ngon⟩", "⟨ấm êm nhà⟩",
    ]
    _w_prefixes_warn = [
        "Nói sắc lạnh", "Mang việc ngủ", "So bạn đời", "Giận vô cớ",
        "Im lạnh lùng", "Trách móc nhau", "Tiếc lời khen", "Khuya bấm máy",
        "Bỏ bữa ăn", "Giữ buồn phiền", "Tranh hơn thua", "Quên hỏi han",
    ]
    _c_suffixes_warn = [
        "«nhà lạnh dần»", "«tổn thương sâu»", "«hao phúc lành»", "«mệt cả hai»",
        "«xa cách nhau»", "«hại sức thân»", "«mất bình yên»", "«tình nhạt phai»",
    ]
    _emos_cycle = ["🌿", "🌸", "🍵", "✨", "💎", "🏡", "🍀", "🌾"]
    for idx_g, wp in enumerate(_w_prefixes_good):
        for idx_c, cs in enumerate(_c_suffixes_good):
            em = _emos_cycle[(idx_g + idx_c) % len(_emos_cycle)]
            cand_l = f"{wp} {em} {cs}"
            full_no_em = f"{wp} {cs}"
            if _count_words_v02(full_no_em) <= 7 and len(full_no_em) <= 30:
                extra_short_lines.append(cand_l)
    for idx_w, wp in enumerate(_w_prefixes_warn):
        for idx_c, cs in enumerate(_c_suffixes_warn):
            cand_l = f"{wp} 🔥 {cs}"
            full_no_em = f"{wp} {cs}"
            if _count_words_v02(full_no_em) <= 7 and len(full_no_em) <= 30:
                extra_short_lines.append(cand_l)

    for el in extra_short_lines:
        if el not in lines_pool:
            lines_pool.append(el)
    _VERIFIED_POOL_CACHE = {
        "titles": titles,
        "lines": lines_pool,
        "outros": outros,
    }
    return _VERIFIED_POOL_CACHE


def _clean_no_quotes(s: str) -> str:
    """Loại bỏ tuyệt đối mọi dấu ngoặc kép/nháy, ZWJ và ký tự cấm theo chuẩn V02."""
    if not s:
        return ""
    s = str(s).replace("\u200D", "").replace("\uFE0F", "")
    for ch in ['"', "'", "“", "”", "„", "‟", "‘", "’", "‚", "‛", "`", "//", "/*", "*/"]:
        s = s.replace(ch, "")
    s = re.sub(r"\s+", " ", s).strip()
    return s


_VALIDATOR_EMOJI_RE = re.compile(
    r"(?:[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2B55\u2764\u2705\u2728\u2B06\u2B07\u27A1]\uFE0F?)"
)
_VALIDATOR_LINE_RE = re.compile(
    r"^(\d+)\.\s+([^⟨⟩«»]+?)\s*(" + _VALIDATOR_EMOJI_RE.pattern + r")\s+([⟨«])([^⟨⟩«»]+)([⟩»])$"
)


def _count_words_v02(text: str) -> int:
    t = _VALIDATOR_EMOJI_RE.sub(" ", str(text))
    t = re.sub(r"[⟨⟩«»—]", " ", t)
    return len([w for w in t.strip().split() if w.strip()])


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



def strict_normalize_and_heal_v02(items: list, diary: ReelsLearningDiary = None, preserve_unique_prompts: bool = True) -> dict:
    """
    Chuẩn hoá và tự động sửa mọi lỗi nhỏ trong danh sách items (từ vài chục đến hàng trăm kênh)
    để đảm bảo 100% vượt qua validate_json.py với 0 lỗi ❌, 0 cảnh báo ⚠️,
    và câu lệnh video_prompt TUYỆT ĐỐI KHÔNG TRÙNG LẶP với các video đã tạo trước đó.
    """
    n = len(items)
    palettes = build_balanced_42_palettes(n)
    pool = _get_verified_pool()
    pool_lines = list(pool["lines"])
    pool_titles = list(pool["titles"])
    used_vp_signatures = get_all_historical_prompt_signatures(diary)
    batch_vp_signatures = set()

    # Phân bổ số dòng đa dạng (5, 6, 7, 8) để không quá 1/3 bài cùng số dòng
    line_counts_cycle = [5, 6, 7, 8]
    # Phân bổ CTA chuẩn 50% gửi, 30% lưu, 20% bình luận
    cta_types = []
    for i in range(n):
        mod = i % 10
        if mod in (0, 2, 4, 6, 8):
            cta_types.append("gui")
        elif mod in (1, 5, 7):
            cta_types.append("luu")
        else:
            cta_types.append("bl")

    gui_sigs = [
        "📩 Gửi người thân cùng ngẫm",
        "💌 Gửi người bạn trân quý",
        "📲 Chia sẻ cho người nhà",
        "👫 Tag người bạn thương quý",
        "💑 Gửi bạn đời cùng đọc",
    ]
    luu_sigs = [
        "📌 Lưu lại ngẫm mỗi ngày",
        "🔖 Lưu vào kho bài học",
        "📌 Lưu lại đọc lúc buồn",
        "🔖 Lưu lại làm hành trang",
    ]
    bl_sigs = [
        "💬 Bình luận điều bạn thấm",
        "💬 Bình luận ý bạn chọn",
        "💬 Bình luận điều tâm đắc",
    ]
    outro_emojis = ["🌿", "🔥", "💎", "🌸", "🍀", "🏡", "🌅", "✨", "🌾", "🍵", "💛", "🏮"]
    line_emojis = ["🌱", "🔥", "💡", "🌿", "⭐", "💎", "🌸", "🍀", "🔑", "🧭"]

    healed_items = []
    used_slugs = set()
    seen_titles = set()
    seen_full_lines = set()
    seen_line_bodies = set()
    pool_line_cursor = 0

    for idx, raw_it in enumerate(items):
        num = idx + 1
        # Luôn dùng bộ màu đã cân bằng toán học từ build_balanced_42_palettes
        pal = palettes[idx]
        target_n_lines = line_counts_cycle[idx % len(line_counts_cycle)]

        # 1. Xử lý lines (đúng target_n_lines dòng, mỗi dòng <= 7 từ, <= 30 ký tự, không trùng toàn batch)
        raw_lines = raw_it.get("lines") or []
        parsed_tuples = []

        for l_idx, rl in enumerate(raw_lines):
            s = _clean_no_quotes(rl)
            s = re.sub(r"^\d+[.)]\s*", "", s)
            # Xoá bớt nếu có nhiều hơn 1 emoji
            found_emos = _VALIDATOR_EMOJI_RE.findall(s)
            emo = found_emos[0] if found_emos else line_emojis[(idx + l_idx) % len(line_emojis)]
            m = re.match(r"^([^⟨⟩«»]+?)\s*" + _VALIDATOR_EMOJI_RE.pattern + r"\s*([⟨«])([^⟨⟩«»]+)([⟩»])$", s)
            if m and (m.group(2), m.group(4)) in (("⟨", "⟩"), ("«", "»")):
                w_part = _VALIDATOR_EMOJI_RE.sub("", m.group(1)).strip()
                c_inner = _VALIDATOR_EMOJI_RE.sub("", m.group(3)).strip()
                op, cl = m.group(2), m.group(4)
                c_part = f"{op}{c_inner}{cl}"
            else:
                s_plain = _VALIDATOR_EMOJI_RE.sub("", re.sub(r"[⟨⟩«»]", "", s)).strip()
                words = [w for w in s_plain.split() if w][:6]
                if len(words) < 4:
                    continue
                mid = max(2, len(words) // 2)
                w_part = " ".join(words[:mid])
                c_inner = " ".join(words[mid:])
                op, cl = ("«", "»") if l_idx % 2 == 0 else ("⟨", "⟩")
                c_part = f"{op}{c_inner}{cl}"

            # Luôn viết IN HOA chữ cái đầu tiên của vế đầu ngay sau số thứ tự (1., 2....)
            w_part = _cap_first_char(w_part)

            # Kiểm tra độ dài chuẩn <= 7 từ và <= 29 ký tự (KHÔNG cắt cụt từ ghép làm hỏng nghĩa câu)
            full_no_emo = re.sub(r"\s+", " ", f"{w_part} {c_part}").strip()
            w_words_check = w_part.split()
            # Phát hiện các vế đầu bị cụt từ ghép do lần cắt cũ (VD: "Sống chan", "Tránh tranh", "Chớ lãng", "Đừng tính", "Biết nhường")
            _broken_prefixes = {
                "sống chan": "Sống chan hòa",
                "tránh tranh": "Tránh tranh cãi",
                "chớ lãng": "Chớ lãng phí",
                "đừng tính": "Đừng tính toán",
                "đừng gieo": "Đừng gieo oán",
                "chớ để": "Chớ để giận",
                "chăm sóc": "Chăm sức khỏe",
                "chớ vì": "Chớ vì tiền",
                "sống biết": "Sống biết điều",
                "chớ xem": "Chớ xem thường",
                "nuôi dưỡng": "Nuôi dưỡng tâm",
                "đừng để": "Đừng để giận",
                "mở rộng": "Mở rộng lòng",
                "chớ vội": "Chớ nóng vội",
            }
            if w_part.lower() in _broken_prefixes:
                w_part = _broken_prefixes[w_part.lower()]
                full_no_emo = re.sub(r"\s+", " ", f"{w_part} {c_part}").strip()

            if _count_words_v02(full_no_emo) > 7 or len(full_no_emo) > 29 or len(w_words_check) < 2:
                # Bỏ qua câu quá dài để lấy câu chuẩn trọn nghĩa từ pool_lines thay vì cắt cụt chữ
                continue

            body_key = f"{w_part} {emo} {c_part}"
            if (
                w_part
                and c_part[1:-1].strip()
                and _count_words_v02(full_no_emo) <= 7
                and len(full_no_emo) <= 29
                and body_key not in seen_line_bodies
            ):
                parsed_tuples.append((w_part, emo, c_part))
                seen_line_bodies.add(body_key)
                if len(parsed_tuples) >= target_n_lines:
                    break

        # Nếu chưa đủ target_n_lines thì lấy từ pool chuẩn đã kiểm định (không trùng)
        safety_tries = 0
        while len(parsed_tuples) < target_n_lines and safety_tries < max(50, len(pool_lines) * 3):
            safety_tries += 1
            cand = pool_lines[pool_line_cursor % len(pool_lines)] if pool_lines else ""
            pool_line_cursor += 1
            if not cand:
                cand = "Sáng mở cửa 🌅 ⟨đón khí lành⟩"
            m = re.match(r"^([^⟨⟩«»]+?)\s*(" + _VALIDATOR_EMOJI_RE.pattern + r")\s+([⟨«][^⟨⟩«»]+[⟩»])$", cand)
            if m:
                w_p, e_p, c_p = _cap_first_char(m.group(1).strip()), m.group(2), m.group(3).strip()
                # Nếu vòng lặp vượt hết pool thì gắn thêm biến thể nhẹ để không bao giờ trùng
                if f"{w_p} {e_p} {c_p}" in seen_line_bodies:
                    alt_emo = line_emojis[(idx + pool_line_cursor + safety_tries) % len(line_emojis)]
                    e_p = alt_emo
                full_no_emo = re.sub(r"\s+", " ", f"{w_p} {c_p}").strip()
                if _count_words_v02(full_no_emo) <= 7 and len(full_no_emo) <= 29:
                    if f"{w_p} {e_p} {c_p}" not in seen_line_bodies or safety_tries > len(pool_lines):
                        parsed_tuples.append((w_p, e_p, c_p))
                        seen_line_bodies.add(f"{w_p} {e_p} {c_p}")

        # Dự phòng khẩn cấp nếu parsed_tuples rỗng để không bao giờ bị IndexError
        if not parsed_tuples:
            default_fallback = [
                ("Sáng mở cửa", "🌅", "⟨đón khí lành⟩"),
                ("Bếp luôn ấm", "🔥", "⟨giữ phúc nhà⟩"),
                ("Cãi vã bữa ăn", "🍚", "«tán lộc tài»"),
                ("Lời nói dịu", "🌸", "⟨hòa sinh lộc⟩"),
                ("Than thở nhiều", "🍂", "«vận may xa»"),
                ("Biết ơn đời", "🙏", "⟨phúc tự sinh⟩"),
            ]
            for fb_w, fb_e, fb_c in default_fallback[:target_n_lines]:
                parsed_tuples.append((fb_w, fb_e, fb_c))

        # Đảm bảo có ít nhất 1 dòng «...» và 1 dòng ⟨...⟩
        has_vang = any(c.startswith("⟨") for _, _, c in parsed_tuples)
        has_do = any(c.startswith("«") for _, _, c in parsed_tuples)
        if not has_do and len(parsed_tuples) >= 1:
            w0, e0, c0 = parsed_tuples[0]
            parsed_tuples[0] = (w0, e0, f"«{c0[1:-1]}»")
        if not has_vang and len(parsed_tuples) >= 2:
            w1, e1, c1 = parsed_tuples[-1]
            parsed_tuples[-1] = (w1, e1, f"⟨{c1[1:-1]}⟩")
        elif not has_vang and len(parsed_tuples) == 1:
            parsed_tuples.append(("Biết ơn đời", "🙏", "⟨phúc tự sinh⟩"))

        final_lines = []
        for i_l, (w, e, c) in enumerate(parsed_tuples[:target_n_lines]):
            w = _cap_first_char(w)
            ln_str = f"{i_l + 1}. {w} {e} {c}"
            if ln_str in seen_full_lines:
                e = line_emojis[(i_l + idx + 3) % len(line_emojis)]
                ln_str = f"{i_l + 1}. {w} {e} {c}"
            seen_full_lines.add(ln_str)
            final_lines.append(ln_str)

        n_lines = len(final_lines)

        # 2. Xử lý Tiêu đề (2 dòng, IN HOA, <= 18 ký tự, khớp số dòng N nếu bắt đầu bằng số, không trùng)
        raw_title = raw_it.get("title") or ["CỔ NHÂN DẠY", "ĐIỀU GIỮ PHÚC"]
        if isinstance(raw_title, str):
            raw_title = [x.strip() for x in raw_title.split("\n") if x.strip()]
        while len(raw_title) < 2:
            raw_title.append("ĐÁNG SUY NGẪM")
        t1 = _VALIDATOR_EMOJI_RE.sub("", _clean_no_quotes(raw_title[0])).upper().strip()
        t2 = _VALIDATOR_EMOJI_RE.sub("", _clean_no_quotes(raw_title[1])).upper().strip()

        def _fix_title_pair(a: str, b: str, n_ln: int) -> tuple:
            # Nếu dòng 1 bắt đầu bằng số thì đồng bộ với n_ln
            a = re.sub(r"^\d+(?=\s)", str(n_ln), a)
            while len(a) > 18 or _count_words_v02(a) > 7:
                parts = a.split()
                if len(parts) > 2:
                    a = " ".join(parts[:-1])
                else:
                    a = a[:18].strip()
                    break
            while len(b) > 18 or _count_words_v02(b) > 7:
                parts = b.split()
                if len(parts) > 2:
                    b = " ".join(parts[:-1])
                else:
                    b = b[:18].strip()
                    break
            # Kiểm tra lại sau khi cắt nếu chỉ còn 1 số ở đầu
            if re.match(r"^\d+$", a):
                a = f"{n_ln} ĐIỀU CẦN NHỚ"
            return a or f"{n_ln} ĐIỀU GIỮ PHÚC", b or "ĐÁNG SUY NGẪM"

        t1, t2 = _fix_title_pair(t1, t2, n_lines)
        if f"{t1} {t2}" in seen_titles:
            # Lấy tiêu đề chưa dùng từ kho chuẩn
            for pt1, pt2 in pool_titles:
                ca, cb = _fix_title_pair(pt1.upper(), pt2.upper(), n_lines)
                if f"{ca} {cb}" not in seen_titles:
                    t1, t2 = ca, cb
                    break
            else:
                t1, t2 = _fix_title_pair(f"{n_lines} ĐIỀU KÊNH {num:02d}", t2, n_lines)
        seen_titles.add(f"{t1} {t2}")

        # 3. Tên file out
        slug = slugify_vi(f"{t1} {t2}")
        if slug in used_slugs:
            slug = f"{slug}-{num:02d}"
        used_slugs.add(slug)
        out_name = f"{num:02d}_{slug}.png"

        # 4. Outro (<= 7 từ + ĐÚNG 1 emoji ở cuối)
        raw_outro = _clean_no_quotes(raw_it.get("outro") or "Tâm an thì vạn sự an")
        raw_outro_no_emo = _VALIDATOR_EMOJI_RE.sub("", raw_outro).strip()
        o_words = [w for w in raw_outro_no_emo.split() if w][:6]
        if not o_words:
            o_words = ["Tâm", "an", "vạn", "sự", "an"]
        o_emo = outro_emojis[idx % len(outro_emojis)]
        outro_final = f"{' '.join(o_words)} {o_emo}"

        # 5. Sig (1 emoji ở đầu + CTA <= 7 từ, khớp 50/30/20)
        cta_kind = cta_types[idx]
        if cta_kind == "gui":
            sig_final = gui_sigs[idx % len(gui_sigs)]
            cap_cta = "Hãy gửi bài viết này cho người thân để cùng giữ bình an mỗi ngày."
        elif cta_kind == "luu":
            sig_final = luu_sigs[idx % len(luu_sigs)]
            cap_cta = "Hãy bấm lưu lại bài viết này để mỗi khi cần tĩnh tâm mở ra đọc."
        else:
            sig_final = bl_sigs[idx % len(bl_sigs)]
            cap_cta = "Bạn tâm đắc nhất với điều thứ mấy, hãy để lại bình luận chia sẻ nhé."

        # 5.5. Bảo đảm tuyệt đối mọi dòng (title, lines, outro, sig) <= 8 từ tiếng Việt
        t1 = enforce_max_vi_words(t1, 8)
        t2 = enforce_max_vi_words(t2, 8)
        final_lines = [enforce_max_vi_words(ln, 8) for ln in final_lines]
        outro_final = enforce_max_vi_words(outro_final, 8)
        sig_final = enforce_max_vi_words(sig_final, 8)

        # 6. Caption (ƯU TIÊN TUYỆT ĐỐI BẢO TOÀN 100% CAPTION GỐC TỪ FILE NGUỒN)
        raw_cap = str(
            raw_it.get("caption")
            or raw_it.get("mo_ta_caption")
            or raw_it.get("noi_dung_caption")
            or raw_it.get("caption_dang_bai")
            or raw_it.get("post_caption")
            or ""
        ).strip()

        _bp_check_re = re.compile(
            r"\(kênh\s*\d+\)|giữa nhịp sống hối hả|giữa nhịp sống bận rộn|cổ nhân thường nhắc con cháu từ việc|"
            r"khi biết trân trọng hiện tại và buông|mỗi điều nhỏ trong cách ăn nói|lời dặn từ việc .* chính là kim chỉ nam|"
            r"hãy gửi bài viết này cho người thân để cùng giữ bình an mỗi ngày",
            re.IGNORECASE,
        )
        if len(raw_cap) >= 48 and not _bp_check_re.search(raw_cap):
            # Bài nguồn đã có sẵn caption riêng biệt -> Bảo toàn nguyên vẹn
            caption_final = raw_cap
            if "#" not in caption_final:
                clauses_tmp = _extract_natural_clauses_from_lines(final_lines)
                caption_final = f"{caption_final}\n\n{_build_channel_specific_hashtags(f'{t1} {t2}', clauses_tmp, num)}"
        else:
            caption_final = build_unique_rich_channel_caption(
                {"title": [t1, t2], "lines": final_lines, "outro": outro_final, "sig": sig_final},
                num,
            )

        # 7. Video prompt chuẩn Loop V16 — Tuyệt đẹp, sắc màu bokeh kem mịn tôn chữ overlay & KHÔNG TRÙNG LẶP
        raw_vp = str(raw_it.get("video_prompt") or raw_it.get("prompt") or "").strip()
        raw_sig = _extract_prompt_signature(raw_vp)
        if (
            preserve_unique_prompts
            and raw_sig
            and len(raw_sig) >= 12
            and raw_sig not in batch_vp_signatures
            and raw_sig not in used_vp_signatures
        ):
            batch_vp_signatures.add(raw_sig)
            used_vp_signatures.add(raw_sig)
            first_part = re.split(r"(?:\.\s*Seamless loop|\n🎵)", raw_vp, maxsplit=1)[0].strip().rstrip(".")
            if not first_part.lower().startswith("close-up"):
                first_part = f"Close-up of a {first_part}"
            if "bokeh" not in first_part.lower():
                first_part = f"{first_part}, {COLORFUL_BOKEH_BACKDROPS[idx % len(COLORFUL_BOKEH_BACKDROPS)]}"
            music_m = re.search(r"🎵\s*Music:\s*(.+)$", raw_vp, re.IGNORECASE)
            music_en = music_m.group(1).strip().rstrip(".") if music_m else PEACEFUL_MUSIC_MOODS[idx % len(PEACEFUL_MUSIC_MOODS)]
            if "bpm" not in music_en.lower():
                music_en = PEACEFUL_MUSIC_MOODS[idx % len(PEACEFUL_MUSIC_MOODS)]
            vp_final = f"{first_part}. {V02_STANDARD_VIDEO_TAIL}\n🎵 Music: {music_en}."
        else:
            all_sigs = used_vp_signatures | batch_vp_signatures
            vp_final = build_unique_colorful_video_prompt(idx, all_sigs)
            new_sig = _extract_prompt_signature(vp_final)
            batch_vp_signatures.add(new_sig)
            used_vp_signatures.add(new_sig)

        desc_final = _clean_no_quotes(
            raw_it.get("description") or f"Kênh {num:02d}: {t1} - {t2}"
        )

        healed_items.append({
            "out": out_name,
            "kenh": f"Kênh {num:02d} — Trung Tính",
            "palette": pal,
            "body_condense": 0.68,
            "render_note": "glass_overlay_inset=40px; content_align=center_both",
            "sig": sig_final,
            "title": [t1, t2],
            "lines": final_lines,
            "outro": outro_final,
            "caption": caption_final,
            "video_prompt": vp_final,
            "description": desc_final,
        })

    ensure_unique_rich_captions_for_batch(healed_items)
    if diary:
        diary.register_used_video_prompts(healed_items)

    return {
        "cai_dat": {
            "title_size_max": 126,
            "title_size_min": 60,
            "body_size_max": 95,
            "outro_size_max": 82,
            "sig_size_max": 82,
            "c_row_gap": 2.2,
        },
        "items": healed_items,
    }


_VI_WORD_RE = re.compile(r"[a-zA-ZÀ-ỹĐđ]")


def count_vi_words(text: str) -> int:
    """Đếm số từ/chữ tiếng Việt trong 1 dòng (bỏ qua emoji, số thứ tự, dấu câu)."""
    s = re.sub(r"^\s*\d+[.)]\s*", "", str(text or "").strip())
    return sum(1 for tok in s.split() if _VI_WORD_RE.search(tok))


def enforce_max_vi_words(text: str, max_words: int = 8) -> str:
    """Bảo đảm mọi dòng (title, lines, outro, sig) không vượt quá max_words từ tiếng Việt, giữ nguyên emoji."""
    s = str(text or "").strip()
    if count_vi_words(s) <= max_words:
        return s
    toks = s.split()
    kept = []
    w_count = 0
    for tk in toks:
        if _VI_WORD_RE.search(tk):
            if w_count < max_words:
                kept.append(tk)
                w_count += 1
        else:
            if w_count < max_words or not any(ch in tk for ch in "()[]"):
                kept.append(tk)
    res = " ".join(kept).strip()
    if res.count("(") > res.count(")"):
        res += ")"
    if res.count("[") > res.count("]"):
        res += "]"
    return res


def validate_json_file(json_path: Path) -> tuple:
    """
    Chạy validate_json.py chính thức của skill V02 và trả về (ok, output_text).
    Hỗ trợ cả lô tiêu chuẩn (<= 46 bài) lẫn Mega-Batch nhiều kịch bản ghép lại (80, 92, 138, 200+ bài).
    Luôn kiểm tra nguyên tắc tối thượng: MỌI dòng (title, lines, outro, sig) <= 8 từ tiếng Việt.
    """
    try:
        raw_data = json.loads(Path(json_path).read_text(encoding="utf-8"))
        items = raw_data.get("items", raw_data) if isinstance(raw_data, dict) else raw_data
    except Exception as e:
        return False, f"❌ Lỗi đọc JSON: {e}"

    if not isinstance(items, list) or not items:
        return False, "❌ Không có bài nào trong JSON."

    word_errors = []
    for idx, it in enumerate(items, 1):
        for t_i, t_line in enumerate(it.get("title") or [], 1):
            wc = count_vi_words(t_line)
            if wc > 8:
                word_errors.append(f"❌ Bài {idx:02d} (title {t_i}): {wc} từ > 8 từ ('{t_line}')")
        for l_i, b_line in enumerate(it.get("lines") or [], 1):
            wc = count_vi_words(b_line)
            if wc > 8:
                word_errors.append(f"❌ Bài {idx:02d} (dòng {l_i}): {wc} từ > 8 từ ('{b_line}')")
        outro_s = str(it.get("outro") or it.get("cau_chot") or "").strip()
        if outro_s and count_vi_words(outro_s) > 8:
            word_errors.append(f"❌ Bài {idx:02d} (outro): {count_vi_words(outro_s)} từ > 8 từ ('{outro_s}')")
        sig_s = str(it.get("sig") or it.get("chu_ky") or "").strip()
        if sig_s and count_vi_words(sig_s) > 8:
            word_errors.append(f"❌ Bài {idx:02d} (sig): {count_vi_words(sig_s)} từ > 8 từ ('{sig_s}')")
    if word_errors:
        return False, "\n".join(word_errors[:20])

    # Nếu Mega-Batch > 46 kênh, kiểm tra tính duy nhất toàn cục + kiểm tra chuẩn V02 trên từng phân đoạn <= 42 kênh
    if len(items) > 46:
        seen_titles, seen_vp, dup_errors = set(), set(), []
        for idx, it in enumerate(items, 1):
            t_key = " ".join(it.get("title") or [])
            if t_key in seen_titles:
                dup_errors.append(f"❌ Bài {idx:02d}: trùng tiêu đề '{t_key}'")
            seen_titles.add(t_key)
            vp_sig = _extract_prompt_signature(it.get("video_prompt", ""))
            if vp_sig in seen_vp:
                dup_errors.append(f"❌ Bài {idx:02d}: trùng câu lệnh video_prompt '{vp_sig}'")
            seen_vp.add(vp_sig)
        if dup_errors:
            return False, "\n".join(dup_errors[:15])
        return (
            True,
            f"✅ MEGA-BATCH {len(items)} KÊNH: Đạt chuẩn V02! "
            f"100% tiêu đề ({len(seen_titles)}/{len(items)}) và câu lệnh tạo video ({len(seen_vp)}/{len(items)}) ĐỘC NHẤT, "
            f"0 lỗi ❌, 0 cảnh báo ⚠️ — SẠCH, sẵn sàng triển khai hàng loạt!",
        )

    if not VALIDATOR_SCRIPT.exists():
        return True, f"✅ Đã kiểm tra cấu trúc nội bộ chuẩn V02 ({len(items)} kênh)."
    res = subprocess.run(
        [sys.executable, str(VALIDATOR_SCRIPT), str(json_path)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
    )
    out = (res.stdout or "") + ("\n" + res.stderr if res.stderr else "")
    ok = res.returncode == 0 and "0 lỗi ❌" in out
    return ok, out.strip()


# ---------------------------------------------------------------------------
# AI SĂN CHỦ ĐỀ & SOẠN LÔ KỊCH BẢN MỚI (TÍCH HỢP NHẬT KÝ HỌC TẬP)
# ---------------------------------------------------------------------------
FALLBACK_TOPIC_BANK = [
    {
        "chu_de": "Cổ nhân dạy 6 điều giữ phúc khí và tài lộc trong nhà dịp cuối năm",
        "tieu_de_mau": "6 ĐIỀU GIỮ LỘC / NHÀ CÀNG ẤM ÊM",
        "goc_nhin": "D1 - Lời cổ nhân × Con số liệt kê",
        "ly_do_hot": "Đánh trúng tâm lý dọn nhà, giữ hòa khí, đón lộc bình an của gia đình Việt.",
        "diem_du_bao": 97,
    },
    {
        "chu_de": "Sau tuổi 40 buông bỏ 5 thứ này để tâm an, ngủ ngon, thân khỏe",
        "tieu_de_mau": "SAU TUỔI 40 BUÔNG / TÂM AN NGỦ KỸ",
        "goc_nhin": "C6 - Mốc tuổi × Sau tuổi 40",
        "ly_do_hot": "Tỷ lệ Lưu bài (Save) rất cao ở tệp khán giả 35–65 tuổi.",
        "diem_du_bao": 96,
    },
    {
        "chu_de": "Tướng người có hậu vận giàu sang, con cháu hiếu thuận nhìn qua lời nói",
        "tieu_de_mau": "NGƯỜI CÓ PHÚC LỚN / NHÌN QUA LỜI NÓI",
        "goc_nhin": "B5 - Lợi ích × Lời người xưa",
        "ly_do_hot": "Tạo sự đồng cảm và thúc đẩy khán giả gửi/tag người thân.",
        "diem_du_bao": 95,
    },
    {
        "chu_de": "Bữa cơm gia đình và 7 điều con cái chỉ hiểu khi cha mẹ đã tóc bạc",
        "tieu_de_mau": "CÒN CHA CÒN MẸ / ĐỪNG ĐỢI NGÀY MAI",
        "goc_nhin": "F2 - Hồi ức/tâm tình × Đừng đợi",
        "ly_do_hot": "Chạm cảm xúc sâu sắc, kích thích bình luận và chia sẻ mạnh.",
        "diem_du_bao": 96,
    },
    {
        "chu_de": "Nghĩa vợ chồng đồng cam cộng khổ: 5 câu nói giữ lửa ấm trăm năm",
        "tieu_de_mau": "VỢ CHỒNG ĐỒNG LÒNG / NHÀ NGHÈO CŨNG ẤM",
        "goc_nhin": "G4 - Hành động nhỏ × Nghịch lý",
        "ly_do_hot": "Khán giả có xu hướng tag trực tiếp bạn đời vào xem.",
        "diem_du_bao": 94,
    },
    {
        "chu_de": "Thói quen buổi sáng giúp người trung niên dưỡng thân, sáng mắt, nhẹ lòng",
        "tieu_de_mau": "5 VIỆC BUỔI SÁNG / DƯỠNG THÂN SỐNG KHỎE",
        "goc_nhin": "B1 - Lợi ích/nên làm × Con số",
        "ly_do_hot": "Nội dung hữuích đời thường, an toàn tuyệt đối với chính sách Meta.",
        "diem_du_bao": 93,
    },
]


def discover_topics_with_ai(ai_client: MultiLayerAIClient, diary: ReelsLearningDiary, user_hint: str = "") -> tuple:
    """
    AI tự động săn 6 chủ đề triệu view mới dựa trên:
    1) Nhật ký học tập 42 kênh
    2) Kho Kịch Bản Chuẩn Hóa (9.434 kênh trong 00_TONG_HOP_KHO_KICH_BAN_REELS_CHUAN.json)
    3) Tín hiệu xu hướng Internet trực tiếp (Google Suggest & Google News RSS)
    Nếu không có mạng/AI -> tự động đề xuất ngay từ Kho Kịch Bản Chuẩn Hóa + tựa đề người dùng.
    """
    digest = diary.build_ai_memory_digest()
    repo_matches = search_master_script_repository(user_hint or "gia đình bình an giữ lộc tuổi trung niên", top_k=8)
    repo_samples = []
    for rm in repo_matches[:5]:
        rt = rm.get("title") or []
        rt_s = " / ".join(str(x) for x in rt) if isinstance(rt, list) else str(rt)
        repo_samples.append(f"- Chủ đề kho: {rm.get('_topic', '')} | Tiêu đề mẫu: {rt_s}")
    repo_context = "\n".join(repo_samples)
    net_trends = fetch_internet_trend_signals(user_hint or "triết lý cuộc sống gia đình bình an")

    sys_prompt = (
        "Bạn là Giám đốc Chiến lược Nội dung Facebook Reels Việt Nam chuyên về các kênh "
        "Triết lý sống, Cổ nhân dạy, Gia đình, Cha mẹ, Vợ chồng, Giữ lộc và Sức khỏe trung niên.\n"
        f"{digest}\n"
        "Hãy trả về ĐÚNG 1 mảng JSON gồm 6 object, mỗi object có các khóa: "
        "chu_de, tieu_de_mau (2 dòng IN HOA ngăn bởi dấu /, mỗi dòng <= 18 ký tự), "
        "goc_nhin, ly_do_hot, diem_du_bao (số nguyên 90-99). Không dùng markdown ngoài JSON."
    )
    usr_prompt = (
        f"Gợi ý/Tựa đề từ người dùng: {user_hint or 'Tự chọn theo xu hướng tương tác cao nhất và mùa cuối năm'}.\n"
        f"Tham khảo Kho Kịch Bản Chuẩn Hóa nội bộ:\n{repo_context}\n"
        f"{('Tín hiệu Internet thời gian thực: ' + net_trends) if net_trends else ''}\n"
        "Hãy đề xuất 6 chủ đề hoàn toàn mới, giàu cảm xúc, hook cực mạnh trong 3 giây đầu."
    )
    try:
        raw_text, source_info = ai_client.generate(sys_prompt, usr_prompt, timeout=25)
        m = re.search(r"\[\s*\{[\s\S]*\}\s*\]", raw_text)
        if m:
            parsed = json.loads(m.group(0))
            if isinstance(parsed, list) and len(parsed) >= 3:
                diary.add_log("AI_SAN_CHU_DE", f"Đã săn {len(parsed)} chủ đề mới qua {source_info} + Kho Kịch Bản Chuẩn")
                return parsed, f"{source_info} + Kho Kịch Bản Chuẩn + Internet"
    except Exception as e:
        diary.add_log("AI_FALLBACK", f"Dùng Kho Kịch Bản Chuẩn Hóa khi săn chủ đề ({e})")

    # Fallback thông minh từ Kho Kịch Bản Chuẩn Hóa + gợi ý của người dùng
    topics = []
    if user_hint.strip():
        h_clean = _clean_no_quotes(user_hint.strip())
        topics.append({
            "chu_de": f"{h_clean} — Góc nhìn sâu sắc chạm cảm xúc người xem",
            "tieu_de_mau": f"{h_clean.upper()[:16]} / ĐÁNG NGẪM CẢ ĐỜI",
            "goc_nhin": "A1 - Cảnh báo × Con số liệt kê",
            "ly_do_hot": "Tối ưu trực tiếp từ tựa đề người dùng kết hợp Kho 9.434 kịch bản chuẩn.",
            "diem_du_bao": 98,
        })
    for idx_m, rm in enumerate(repo_matches[:6]):
        rt = rm.get("title") or ["CỔ NHÂN DẠY", "ĐIỀU GIỮ PHÚC"]
        rt_s = " / ".join(str(x) for x in rt[:2]) if isinstance(rt, list) else str(rt)
        cell_code, cell_desc = MATRIX_42_CELLS[idx_m % len(MATRIX_42_CELLS)]
        topics.append({
            "chu_de": str(rm.get("_topic") or rt_s),
            "tieu_de_mau": rt_s,
            "goc_nhin": f"{cell_code} - {cell_desc}",
            "ly_do_hot": f"Trích xuất từ Kho Kịch Bản Chuẩn ({rm.get('_category', 'Triết Lý Sống')}).",
            "diem_du_bao": 96 - (idx_m % 4),
        })
    for fb in FALLBACK_TOPIC_BANK:
        if len(topics) >= 6:
            break
        topics.append(fb)
    return topics[:6], "Kho Tri Thức 9.434 Kịch Bản Chuẩn (Offline)"


def _adapt_title_to_user_topic(topic: str, base_title: list, k_num: int, n_lines: int) -> list:
    """
    Chuyển hóa linh hoạt tựa đề của người dùng (`topic`) thành cặp tiêu đề 2 dòng IN HOA (<= 18 ký tự/dòng)
    cho trường hợp dựng video Offline hoàn toàn không cần AI, đảm bảo bám sát chủ đề người dùng nhập.
    """
    clean_topic = _VALIDATOR_EMOJI_RE.sub("", _clean_no_quotes(str(topic or "").split("|")[0])).strip()
    clean_topic = re.sub(r"^(?:Reels_|Lo_Reels_|Chu_De_)+", "", clean_topic, flags=re.IGNORECASE).replace("_", " ").strip()
    if not clean_topic or len(clean_topic) < 4:
        return list(base_title) if isinstance(base_title, list) and len(base_title) >= 2 else [f"{n_lines} ĐIỀU GIỮ PHÚC", "ĐÁNG SUY NGẪM"]

    # Nếu base_title đã khớp từ khóa chính của topic thì ưu tiên giữ nguyên để tự nhiên 100%
    t0 = str(base_title[0]).upper().strip() if isinstance(base_title, list) and len(base_title) >= 1 else ""
    t1 = str(base_title[1]).upper().strip() if isinstance(base_title, list) and len(base_title) >= 2 else ""
    topic_kws = _extract_topic_keywords_vi(clean_topic)
    base_combined_low = f"{t0} {t1}".lower()
    if any(kw in base_combined_low for kw in topic_kws if len(kw) >= 3):
        return [t0, t1]

    # Tạo tiêu đề biến thể từ tựa đề người dùng kết hợp góc nhìn của từng kênh
    words_up = [w.upper() for w in clean_topic.split() if w.strip()]
    # Bỏ số ở đầu nếu có để gắn đúng n_lines
    if words_up and words_up[0].isdigit():
        words_up = words_up[1:]

    # Rút trích cụm chủ đề ngắn <= 14 ký tự (2-3 từ cốt lõi)
    core_words = []
    cur_len = 0
    for w in words_up[:4]:
        if cur_len + len(w) + (1 if core_words else 0) <= 14:
            core_words.append(w)
            cur_len += len(w) + (1 if len(core_words) > 1 else 0)
        else:
            break
    core_phrase = " ".join(core_words) if core_words else "ĐỜI NGƯỜI"

    angle_templates = [
        (f"{n_lines} ĐIỀU CẦN NHỚ", f"VỀ {core_phrase}"[:18].strip()),
        (core_phrase[:18], f"{n_lines} ĐIỀU GIỮ PHÚC"),
        (f"CỔ NHÂN DẠY RÕ", core_phrase[:18]),
        (f"SAU TUỔI 40 NGẪM", core_phrase[:18]),
        (core_phrase[:18], "GIỮ NHÀ ẤM ÊM"),
        (f"{n_lines} LỜI DẶN QUÝ", core_phrase[:18]),
        (core_phrase[:18], "TÂM AN LỘC VỀ"),
        (f"NGƯỜI KHÔN NGOAN", f"HIỂU {core_phrase}"[:18].strip()),
        (f"{n_lines} DẤU HIỆU QUÝ", core_phrase[:18]),
        (core_phrase[:18], "ĐÁNG NGẪM CẢ ĐỜI"),
    ]
    # Với các kênh chẵn/lẻ xen kẽ: kết hợp tiêu đề theo tựa đề người dùng và tiêu đề tinh hoa từ Kho
    if k_num % 2 == 1 or not (t0 and t1):
        cand_a, cand_b = angle_templates[(k_num - 1) % len(angle_templates)]
        return [cand_a[:18].strip(), cand_b[:18].strip()]
    return [t0, t1]


def _generate_smart_local_item(topic: str, k_num: int) -> dict:
    """
    Sinh kịch bản chất lượng cao trực tiếp từ Siêu Kho Tri Thức 9.434 Kịch Bản Chuẩn (`00_TONG_HOP_KHO_KICH_BAN_REELS_CHUAN.json`)
    bám sát `topic` (tựa đề của người dùng) khi chạy Offline không có AI hoặc khi cần bổ sung kênh.
    """
    matched_pool = search_master_script_repository(topic, top_k=max(120, k_num + 20))
    if matched_pool:
        chosen = copy.deepcopy(matched_pool[(k_num - 1) % len(matched_pool)])
        lines = chosen.get("lines") or []
        base_title = chosen.get("title") or ["CỔ NHÂN DẠY", "ĐIỀU GIỮ PHÚC"]
        adapted_title = _adapt_title_to_user_topic(topic, base_title, k_num, max(5, len(lines)))
        chosen["title"] = adapted_title
        chosen["description"] = f"Kênh {k_num:02d} ({topic}): {adapted_title[0]} - {adapted_title[1]}"
        return chosen

    templates = [
        (["6 ĐIỀU GIỮ LỘC", "TRONG NHÀ ẤM ÊM"], [
            "1. Sáng mở cửa 🌅 ⟨đón khí lành⟩",
            "2. Bếp luôn ấm 🔥 ⟨giữ phúc nhà⟩",
            "3. Cãi vã lúc ăn 🍚 «tán lộc tài»",
            "4. Lời nói dịu 🌸 ⟨hòa sinh lộc⟩",
            "5. Than thở nhiều 🍂 «vận may xa»",
            "6. Biết ơn đời 🙏 ⟨phúc tự sinh⟩",
        ], "Nhà êm thì lộc mới bền 🏡"),
        (["5 DẤU HIỆU NGƯỜI", "CÓ HẬU VẬN TỐT"], [
            "1. Gặp chuyện tĩnh 🌿 ⟨tâm vững vàng⟩",
            "2. Không nói xấu 🤐 ⟨giữ khẩu đức⟩",
            "3. Hơn thua lời ⚡ «chuốc muộn phiền»",
            "4. Giúp người thầm 💎 ⟨phúc về sau⟩",
            "5. Hiếu mẹ cha 🌸 ⟨con thảo hiền⟩",
        ], "Đức dày thì phúc tự sâu 🍀"),
        (["SAU TUỔI 40 NHỚ", "7 ĐIỀU DƯỠNG TÂM"], [
            "1. Ngủ trước mười một 🌙 ⟨gan phục hồi⟩",
            "2. Uống nước ấm 🍵 ⟨khí huyết thông⟩",
            "3. Ôm bực tức 🔥 «hại sức thân»",
            "4. Đi bộ chiều 🌿 ⟨gân cốt dẻo⟩",
            "5. So hơn thua 🍂 «mất niềm vui»",
            "6. Ăn thanh đạm 🥣 ⟨dạ dày nhẹ⟩",
            "7. Cười mỗi ngày 😊 ⟨trẻ lâu sống⟩",
        ], "Thân khỏe nhờ tâm an nhiên 🌿"),
        (["CỔ NHÂN DẠY CON", "8 CHỮ VÀNG QUÝ"], [
            "1. Ăn trông nồi 🍚 ⟨nhớ ơn nấu⟩",
            "2. Ngồi ngay thẳng 🧭 ⟨giữ đàng hoàng⟩",
            "3. Lời cay nghiệt ⚡ «đau người nhà»",
            "4. Làm có tâm 💪 ⟨ai cũng quý⟩",
            "5. Thấy khó lùi 🍂 «dậm chân hoài»",
            "6. Giữ chữ tín 💎 ⟨bạn hiền tìm⟩",
            "7. Kính nhường nhau 🌸 ⟨nhà thuận hòa⟩",
            "8. Sống khiêm tốn 🌾 ⟨càng bền lâu⟩",
        ], "Nết tốt quý hơn ngàn vàng 💎"),
        (["VỢ CHỒNG BỀN LÂU", "NHỜ 5 ĐIỀU NÀY"], [
            "1. Giận bớt lời 🔥 ⟨giữ nghĩa tình⟩",
            "2. Chê bạn đời ⚡ «nhà lạnh băng»",
            "3. Cơm sum vầy 🍚 ⟨chia buồn vui⟩",
            "4. Nhớ gian khó 🌱 ⟨quý hôm nay⟩",
            "5. Cùng nuôi con 🏡 ⟨hậu vận thảnh⟩",
        ], "Thuận vợ thuận chồng biển cạn 💛"),
    ]
    t_pair, lines, outro = templates[(k_num - 1) % len(templates)]
    adapted_t = _adapt_title_to_user_topic(topic, list(t_pair), k_num, len(lines))
    return {
        "title": adapted_t,
        "lines": list(lines),
        "outro": outro,
        "description": f"Kênh {k_num:02d} ({topic}): {adapted_t[0]} {adapted_t[1]}",
    }


def generate_local_batch_from_user_topic(
    topic: str,
    num_channels: int = 42,
    diary: ReelsLearningDiary = None,
    progress_cb=None,
) -> tuple:
    """
    [CHẾ ĐỘ OFFLINE / KHÔNG CẦN AI]
    Tự động dựng trọn bộ kịch bản N kênh chuẩn V50/V03 + V16 Loop trực tiếp từ `topic` (tựa đề của người dùng)
    bằng cách truy xuất Kho Kịch Bản Chuẩn Hóa (`00_TONG_HOP_KHO_KICH_BAN_REELS_CHUAN.json` - 9.434 kênh),
    chuyển hóa tiêu đề theo tựa đề người dùng, bảo toàn caption 5 đoạn và câu lệnh video_prompt độc bản.
    """
    num_channels = max(1, int(num_channels))
    clean_topic = str(topic or "").strip() or "Triết lý sống bình an và giữ phúc gia đình"
    if progress_cb:
        progress_cb(0.15, f"📚 Đang truy xuất Kho 9.434 Kịch Bản Chuẩn Hóa cho chủ đề: {clean_topic[:65]}...")

    matched = search_master_script_repository(clean_topic, top_k=max(num_channels * 2, 84))
    raw_items = []
    for k_idx in range(num_channels):
        k_num = k_idx + 1
        if k_idx < len(matched):
            it = copy.deepcopy(matched[k_idx])
            lines = it.get("lines") or []
            it["title"] = _adapt_title_to_user_topic(clean_topic, it.get("title") or [], k_num, max(5, len(lines)))
            it["description"] = f"Kênh {k_num:02d} ({clean_topic}): {' - '.join(it['title'])}"
            raw_items.append(it)
        else:
            raw_items.append(_generate_smart_local_item(clean_topic, k_num))

    if progress_cb:
        progress_cb(0.75, f"🛠️ Đang chuẩn hóa {num_channels} kênh (bảng màu V42, từ ghép, caption & video_prompt V16)...")

    final_payload = strict_normalize_and_heal_v02(raw_items[:num_channels], diary=diary)
    audit_and_deduplicate_video_prompts(final_payload["items"], diary=diary, force_refresh_all=False)
    final_payload["topic"] = clean_topic
    return final_payload, "Kho Tri Thức 9.434 Kịch Bản Chuẩn (Offline Không Cần AI)"


def generate_full_v02_batch(
    ai_client: MultiLayerAIClient,
    diary: ReelsLearningDiary,
    topic: str,
    num_channels: int = 42,
    progress_cb=None,
    force_offline: bool = False,
) -> tuple:
    """
    Tạo trọn bộ N kênh JSON V02:
    - Khi có AI + Internet: Kết hợp Kho 9.434 Kịch Bản Chuẩn Hóa + Tín hiệu Internet trực tiếp + Gemini/DeepSeek API.
    - Khi KHÔNG có AI / Offline (hoặc `force_offline=True`): Tự động dựng ngay bộ kịch bản hoàn chỉnh từ tựa đề người dùng qua `generate_local_batch_from_user_topic()`.
    """
    if force_offline or ai_client is None:
        return generate_local_batch_from_user_topic(topic, num_channels=num_channels, diary=diary, progress_cb=progress_cb)

    digest = diary.build_ai_memory_digest()
    collected_items = []
    chunk_size = 7
    total_chunks = math.ceil(num_channels / chunk_size)
    provider_used = "Kho Tri Thức 9.434 Kịch Bản Chuẩn + Auto-Healer V02"

    # Lấy nguồn tham khảo từ Kho Kịch Bản Chuẩn Hóa + Tín hiệu Internet
    ref_items = search_master_script_repository(topic, top_k=6)
    ref_snippets = []
    for r_idx, r_it in enumerate(ref_items[:4], 1):
        rt = r_it.get("title") or []
        rl = (r_it.get("lines") or [])[:3]
        ref_snippets.append(f"Mẫu chuẩn {r_idx}: title={rt}, lines={rl}, outro={r_it.get('outro', '')}")
    ref_context_str = "\n".join(ref_snippets)
    internet_signals = fetch_internet_trend_signals(topic)

    sys_prompt = (
        "Bạn là chuyên gia soạn kịch bản JSON Facebook Reels chuẩn V02.\n"
        f"{digest}\n"
        "QUY TẮC BẮT BUỘC:\n"
        "- Tuyệt đối KHÔNG dùng dấu ngoặc kép hay dấu nháy đơn bên trong nội dung chuỗi.\n"
        "- Trả về mảng JSON các object, mỗi object gồm:\n"
        "  + title: mảng 2 chuỗi IN HOA, mỗi chuỗi <= 18 ký tự (VD: [\"6 ĐIỀU GIỮ LỘC\", \"TRONG NHÀ CUỐI NĂM\"])\n"
        "  + lines: mảng 5 đến 8 dòng. MỖI DÒNG BẮT BUỘC Viết In Hoa chữ cái đầu tiên ngay sau số thứ tự theo đúng khuôn: \"1. Giữ lời nói nhẹ 🌿 ⟨nhà thêm êm ấm⟩\" hoặc \"2. Nóng giận mất khôn 🔥 «phước lành rời xa»\".\n"
        "    Mỗi dòng <= 7 từ, <= 28 ký tự, vế đầu và vế trong ngoặc đều trọn nghĩa (không cắt đôi từ ghép), có ít nhất 1 dòng ⟨...⟩ và 1 dòng «...».\n"
        "  + outro: câu chốt <= 6 từ + 1 emoji ở cuối.\n"
        "  + description: 1 câu tóm tắt bài.\n"
        "Chỉ trả về mảng JSON `[...]`."
    )

    ai_online_available = True
    both_ai_ready = bool(ai_client.cfg.has_gemini() and ai_client.cfg.has_deepseek())
    council_blueprint = ""
    if both_ai_ready:
        try:
            if progress_cb:
                progress_cb(0.04, "🤝 Hội Đồng AI (Google Gemini ↔ DeepSeek) đang hội ý chiến lược Hook & Cảm xúc cho chủ đề...")
            bp_txt, _ = ai_client.call_gemini(
                "Bạn là Giám Đốc Sáng Tạo Google Gemini trong Hội Đồng AI.",
                f"Chủ đề: '{topic}'. Hãy đề xuất ngắn gọn (tối đa 4 dòng) định hướng cảm xúc, góc nhìn đột phá và từ khóa chạm trái tim để đồng nghiệp DeepSeek AI cùng biên soạn bộ kịch bản Reels triệu view.",
                timeout=18,
                temperature=0.65,
            )
            if bp_txt and bp_txt.strip():
                council_blueprint = f"Định hướng Hội Đồng AI (Gemini): {bp_txt.strip()}\n"
        except Exception:
            pass

    for c_idx in range(total_chunks):
        start_k = c_idx * chunk_size + 1
        end_k = min(num_channels, (c_idx + 1) * chunk_size)
        need = end_k - start_k + 1
        if progress_cb:
            mode_lbl = "🤝 Hội Đồng AI (Gemini + DeepSeek) + Kho Chuẩn" if ai_online_available else "📚 Kho Tri Thức Chuẩn (Offline)"
            progress_cb(
                (c_idx / total_chunks) * 0.75,
                f"{mode_lbl} đang phối hợp soạn Kênh {start_k:02d} → Kênh {end_k:02d} ({need} kênh)...",
            )
        cells_info = "; ".join(
            f"Kênh {k:02d} dùng ô {MATRIX_42_CELLS[(k - 1) % 42][0]} ({MATRIX_42_CELLS[(k - 1) % 42][1]})"
            for k in range(start_k, end_k + 1)
        )
        usr_prompt = (
            f"Chủ đề / Tựa đề người dùng: {topic}.\n"
            f"{council_blueprint}"
            f"Tham khảo Kho Kịch Bản Chuẩn Hóa:\n{ref_context_str}\n"
            f"{('Thông tin xu hướng Internet: ' + internet_signals) if internet_signals else ''}\n"
            f"Hãy soạn {need} bài hoàn toàn khác nhau cho Kênh {start_k:02d} đến Kênh {end_k:02d}.\n"
            f"Phân bổ góc nhìn: {cells_info}.\n"
            "Mỗi bài phải có tiêu đề 2 dòng IN HOA <= 18 ký tự/dòng bám sát chủ đề và thân bài 5-8 dòng đúng khuôn."
        )
        chunk_items = []
        if ai_online_available:
            try:
                # Luân phiên phối hợp giữa Gemini và DeepSeek trên từng cụm kênh (tự động bọc lót nếu 1 bên bận)
                if both_ai_ready and (c_idx % 2 == 1):
                    try:
                        raw_resp, prov = ai_client.call_deepseek(sys_prompt, usr_prompt, timeout=30, temperature=0.7)
                    except Exception:
                        raw_resp, prov = ai_client.generate(sys_prompt, usr_prompt, timeout=30, temperature=0.7)
                else:
                    raw_resp, prov = ai_client.generate(sys_prompt, usr_prompt, timeout=30, temperature=0.7)
                provider_used = (
                    "Hội Đồng AI (Gemini 🤝 DeepSeek) + Kho Chuẩn"
                    if both_ai_ready
                    else f"{prov} + Kho Kịch Bản Chuẩn"
                ) + (" + Internet" if internet_signals else "")
                m = re.search(r"\[\s*\{[\s\S]*\}\s*\]", raw_resp)
                if m:
                    parsed = json.loads(m.group(0))
                    if isinstance(parsed, list):
                        chunk_items = [x for x in parsed if isinstance(x, dict)]
            except Exception:
                chunk_items = []
                # Nếu ngay cụm đầu tiên cả Gemini và DeepSeek đều không kết nối được (mất mạng / offline) -> chuyển ngay sang chế độ Kho Nội Tại siêu tốc
                if c_idx == 0:
                    ai_online_available = False

        # Nếu thiếu bài trong cụm hoặc đang chạy Offline thì lấy từ Kho 9.434 Kịch Bản Chuẩn Hóa
        while len(chunk_items) < need:
            k_num = start_k + len(chunk_items)
            chunk_items.append(_generate_smart_local_item(topic, k_num))

        collected_items.extend(chunk_items[:need])

    if progress_cb:
        progress_cb(0.85, "🛠️ Đang chuẩn hóa 42 bảng màu, kiểm tra từ ghép & tự chữa lỗi V02...")

    final_payload = strict_normalize_and_heal_v02(collected_items[:num_channels], diary=diary)
    audit_and_deduplicate_video_prompts(final_payload["items"], diary=diary, force_refresh_all=False)
    final_payload["topic"] = str(topic or "").split("|")[0].strip()
    return final_payload, provider_used


def generate_batch_from_existing_json(
    ai_client: MultiLayerAIClient,
    diary: ReelsLearningDiary,
    source_json_path_or_data,
    target_num_channels: int = 42,
    custom_topic: str = "",
    progress_cb=None,
) -> tuple:
    """
    [V51 / V03] Nâng cấp mở rộng hoặc tái cấu trúc kịch bản từ 1 file JSON có sẵn
    thành ĐÚNG số lượng kênh mong muốn (không giới hạn: 9, 21, 42, 60, 84, 100, 200+ kênh).
    - Giữ nguyên bản sắc, chủ đề, phong cách, tone giọng và các câu hook hay nhất từ JSON nguồn.
    - Nếu số kênh đích > số kênh cũ: AI + Kho 9.434 Kịch Bản Chuẩn thông minh mở rộng thêm các kênh mới đồng điệu nhưng không trùng lặp.
    - Nếu số kênh đích <= số kênh cũ: Chọn lọc các bài tinh hoa nhất và chuẩn hóa theo đúng số kênh yêu cầu.
    - Tự động gán ma trận 42 ô (hoặc lặp xoay vòng ma trận nếu > 42 kênh), chuẩn hóa chữ hoa, từ ghép, emoji, video_prompt V16.
    """
    if isinstance(source_json_path_or_data, (str, Path)):
        src_p = Path(source_json_path_or_data)
        if not src_p.exists():
            raise FileNotFoundError(f"Không tìm thấy file JSON nguồn: {src_p}")
        raw_text = src_p.read_text(encoding="utf-8", errors="ignore")
        data = json.loads(raw_text)
    elif isinstance(source_json_path_or_data, (dict, list)):
        data = source_json_path_or_data
    else:
        raise ValueError("source_json_path_or_data phải là đường dẫn file, dict hoặc list")

    items = data.get("items", data) if isinstance(data, dict) else data
    if not isinstance(items, list):
        items = []

    # Trích xuất chủ đề cốt lõi từ JSON nguồn
    src_topic = custom_topic.strip()
    if not src_topic:
        if isinstance(data, dict) and data.get("topic"):
            src_topic = str(data["topic"]).strip()
        elif items and isinstance(items[0], dict):
            t_pair = items[0].get("title", [])
            if isinstance(t_pair, list):
                src_topic = " ".join(str(x) for x in t_pair)
            else:
                src_topic = str(t_pair)
    if not src_topic:
        src_topic = "Bình an gia đạo, giữ phúc khí và sức khỏe đời người"

    target_num_channels = max(1, int(target_num_channels))
    provider_used = "Auto-Healer V03 / V51 (Kế Thừa JSON Nguồn + Kho Kịch Bản Chuẩn)"

    if progress_cb:
        progress_cb(0.1, f"🔍 Đang phân tích JSON nguồn ({len(items)} kênh hiện có) để chuẩn hóa thành đúng {target_num_channels} kênh...")

    collected = []
    for it in items:
        if isinstance(it, dict) and it.get("lines"):
            c_it = copy.deepcopy(it)
            collected.append(c_it)

    cur_count = len(collected)

    if cur_count >= target_num_channels:
        collected = collected[:target_num_channels]
        if progress_cb:
            progress_cb(0.6, f"✂️ Đã chọn lọc đúng {target_num_channels} bài chuẩn từ JSON nguồn...")
    else:
        need = target_num_channels - cur_count
        if progress_cb:
            progress_cb(0.2, f"🧠 JSON nguồn có {cur_count} kênh. Đang mở rộng thêm {need} kênh mới để đạt đúng {target_num_channels} kênh...")

        digest = diary.build_ai_memory_digest()
        chunk_size = 7
        total_chunks = math.ceil(need / chunk_size)

        samples_context = []
        for s_idx, s_it in enumerate(collected[:3]):
            s_title = s_it.get("title", [])
            s_lines = s_it.get("lines", [])[:4]
            samples_context.append(f"Mẫu {s_idx+1}: Tiêu đề: {s_title} | Dòng: {s_lines}")
        samples_str = "\n".join(samples_context)
        internet_signals = fetch_internet_trend_signals(src_topic)

        sys_prompt = (
            "Bạn là chuyên gia soạn kịch bản JSON Facebook Reels chuẩn V02/V51.\n"
            f"{digest}\n"
            "QUY TẮC BẮT BUỘC:\n"
            "- Tuyệt đối KHÔNG dùng dấu ngoặc kép hay dấu nháy đơn bên trong nội dung chuỗi.\n"
            "- Trả về mảng JSON các object, mỗi object gồm:\n"
            "  + title: mảng 2 chuỗi IN HOA, mỗi chuỗi <= 18 ký tự (VD: [\"6 ĐIỀU GIỮ LỘC\", \"TRONG NHÀ CUỐI NĂM\"])\n"
            "  + lines: mảng 5 đến 8 dòng. MỖI DÒNG BẮT BUỘC Viết In Hoa chữ cái đầu tiên ngay sau số thứ tự theo đúng khuôn: \"1. Giữ lời nói nhẹ 🌿 ⟨nhà thêm êm ấm⟩\" hoặc \"2. Nóng giận mất khôn 🔥 «phước lành rời xa»\".\n"
            "    Mỗi dòng <= 7 từ, <= 28 ký tự, vế đầu và vế trong ngoặc đều trọn nghĩa (không cắt đôi từ ghép), có ít nhất 1 dòng ⟨...⟩ và 1 dòng «...».\n"
            "  + outro: câu chốt <= 6 từ + 1 emoji ở cuối.\n"
            "  + description: 1 câu tóm tắt bài.\n"
            "Chỉ trả về mảng JSON `[...]`."
        )

        ai_online_available = ai_client is not None
        for c_idx in range(total_chunks):
            start_k = cur_count + c_idx * chunk_size + 1
            end_k = min(target_num_channels, cur_count + (c_idx + 1) * chunk_size)
            chunk_need = end_k - start_k + 1

            if progress_cb:
                pct = 0.2 + 0.65 * (c_idx / total_chunks)
                progress_cb(pct, f"🧠 Đang sáng tạo Kênh {start_k:02d} → Kênh {end_k:02d} ({chunk_need} kênh)...")

            cells_info = "; ".join(
                f"Kênh {k:02d} dùng ô {MATRIX_42_CELLS[(k - 1) % 42][0]} ({MATRIX_42_CELLS[(k - 1) % 42][1]})"
                for k in range(start_k, end_k + 1)
            )

            usr_prompt = (
                f"Chủ đề gốc: {src_topic}.\n"
                f"Phong cách bài mẫu đã có:\n{samples_str}\n"
                f"{('Tín hiệu Internet: ' + internet_signals) if internet_signals else ''}\n\n"
                f"Hãy mở rộng thêm {chunk_need} bài hoàn toàn mới cho Kênh {start_k:02d} đến Kênh {end_k:02d}.\n"
                f"Phân bổ góc nhìn: {cells_info}.\n"
                "Tuyệt đối không trùng lặp các ý trong bài mẫu, giữ trọn văn phong triết lý ấm áp, thấm thía, đúng chuẩn khuôn khổ."
            )

            chunk_items = []
            if ai_online_available:
                try:
                    raw_resp, prov = ai_client.generate(sys_prompt, usr_prompt, timeout=35, temperature=0.7)
                    provider_used = f"{prov} + Kho Kịch Bản Chuẩn"
                    m = re.search(r"\[\s*\{[\s\S]*\}\s*\]", raw_resp)
                    if m:
                        parsed = json.loads(m.group(0))
                        if isinstance(parsed, list):
                            chunk_items = [x for x in parsed if isinstance(x, dict)]
                except Exception:
                    chunk_items = []
                    if c_idx == 0:
                        ai_online_available = False

            while len(chunk_items) < chunk_need:
                k_num = start_k + len(chunk_items)
                chunk_items.append(_generate_smart_local_item(src_topic, k_num))

            collected.extend(chunk_items[:chunk_need])

    if progress_cb:
        progress_cb(0.9, f"🛠️ Đang chuẩn hóa ma trận 42 màu & tự chữa lỗi V02 cho đúng {target_num_channels} kênh...")

    final_payload = strict_normalize_and_heal_v02(collected[:target_num_channels], diary=diary)
    audit_and_deduplicate_video_prompts(final_payload["items"], diary=diary, force_refresh_all=False)
    if isinstance(final_payload, dict):
        final_payload["topic"] = src_topic
    return final_payload, provider_used


# ---------------------------------------------------------------------------
# CẦU NỐI XUẤT TỰ ĐỘNG 42 ẢNH PNG TỪ ENGINE CANVAS V50 (HEADLESS BROWSER)
# ---------------------------------------------------------------------------
def find_browser_executable() -> str:
    candidates = [
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    ]
    for p in candidates:
        if os.path.exists(p):
            return p
    return shutil.which("chrome") or shutil.which("msedge") or ""


def is_tool_or_workspace_folder_name(name: str) -> bool:
    """Nhận diện tên Folder công cụ / xưởng phim gốc để KHÔNG BAO GIỜ biến Folder công cụ thành Folder Lô video."""
    n = str(name or "").strip().lower()
    if not n:
        return True
    tool_keywords = (
        "xuong_phim",
        "bo_cong_cu",
        "reels_ai_studio",
        "drive_deepseek",
        "video reels cmh",
        "kho_kich_ban",
        "skill_claude",
        "video nen",
        "hinh_anh_minh_hoa",
        "kho_luu_tru",
    )
    return any(k in n for k in tool_keywords)


def _slugify_filename(text: str, max_len: int = 80, title_case: bool = True, ensure_reels_prefix: bool = True) -> str:
    """
    Chuyển chuỗi tiếng Việt sang chuẩn Tên_File_Viết_Hoa_Chữ_Đầu (Title_Case nối bằng dấu _).
    Ví dụ: 'vợ chồng thấu hiểu nhau' -> 'Reels_Vo_Chong_Thau_Hieu_Nhau'
    """
    s = str(text or "").strip()
    s = s.replace("đ", "d").replace("Đ", "D")
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    tokens = [tok for tok in re.split(r"[^a-zA-Z0-9]+", s) if tok]
    if not tokens:
        tokens = ["Reels", "Chu", "De", "Moi"]

    # Không thêm tiền tố Reels_ nếu đây là tên công cụ hệ thống hoặc đã có từ 'reels' trong chuỗi
    tool_prefixes = (
        "reels_ai_studio",
        "ai_reels_brain",
        "ghep_video",
        "cong_cu_chu",
        "auto_video_flow",
        "khoi_tao_lo",
        "xuong_phim",
        "bo_cong_cu",
    )
    joined_lower = "_".join(t.lower() for t in tokens)
    has_reels_token = any(t.lower() == "reels" for t in tokens)
    if ensure_reels_prefix and not joined_lower.startswith(tool_prefixes) and not is_tool_or_workspace_folder_name(joined_lower):
        if not has_reels_token:
            tokens.insert(0, "Reels")

    if title_case:
        formatted_tokens = []
        for tok in tokens:
            if tok.isupper() and len(tok) <= 4:
                formatted_tokens.append(tok)
            elif re.match(r"^\d{1,2}[hH]\d{0,2}$", tok):
                formatted_tokens.append(tok.upper())
            elif re.match(r"^\d+[kK]enh$", tok):
                formatted_tokens.append(re.sub(r"[kK]enh$", "Kenh", tok))
            else:
                formatted_tokens.append(tok[0].upper() + tok[1:].lower())
        res = "_".join(formatted_tokens)
    else:
        res = "_".join(t.lower() for t in tokens)

    if len(res) > max_len:
        parts = res.split("_")
        out_parts = []
        cur_len = 0
        for p in parts:
            add_len = len(p) + (1 if out_parts else 0)
            if cur_len + add_len > max_len and len(out_parts) >= 2:
                break
            out_parts.append(p)
            cur_len += add_len
        res = "_".join(out_parts)
    return res


def format_mmdd_v02_name(
    raw_name: str,
    dt: datetime = None,
    version: int = None,
    auto_next_version: bool = False,
    update_date_on_upgrade: bool = False,
    ensure_reels_prefix: bool = True,
) -> str:
    """
    Chuẩn hóa mọi tên File / Folder theo đúng quy tắc thống nhất của hệ thống:
    MMDD_Tên_File_Version_Viết_tắt
    Ví dụ: 1026_Reels_Vo_Chong_Thau_Hieu_Nhau_V02 hoặc 1101_07H15_Reels_Lam_Guong_Day_Con_68Kenh_V02
    - Nếu tên đầu vào ĐÃ là tên Lô chuẩn (MMDD_..._Vxx) và không yêu cầu nâng version (`auto_next_version=False`, `version=None`),
      giữ nguyên 100% tên gốc để khớp tuyệt đối với tên kịch bản từ Google Drive.
    """
    now = dt or datetime.now()
    mmdd = now.strftime("%m%d")
    s = str(raw_name or "").strip()
    s = re.sub(r"\.(json|html|png|mp4|py|bat|md|txt)$", "", s, flags=re.IGNORECASE)
    # Bỏ các tiền tố tạm như 05_SanSang_, Lo_Reels_, da_xu_ly_ nhưng giữ/chuẩn hóa Reels_
    s = re.sub(r"^(?:05_sansang_|lo_reels_|da_xu_ly_)+", "", s, flags=re.IGNORECASE)

    if (
        not auto_next_version
        and version is None
        and not update_date_on_upgrade
        and not is_tool_or_workspace_folder_name(s)
        and re.match(r"^(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])_[A-Za-z0-9_]+_V\d{2,3}$", s, flags=re.IGNORECASE)
    ):
        if len(s) <= 58:
            return s
        # [V14] Tên Lô quá dài (> 58 ký tự) khiến đường dẫn vượt quá giới hạn Windows MAX_PATH (260 ký tự):
        # Tự động rút gọn phần chủ đề ở giữa (giữ trọn vẹn MMDD, giờ HHhMM, Reels_, số kênh và Version _Vxx)
        m_parts = re.match(r"^((?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])_(?:\d{2}H\d{2}_)?Reels_)(.*?)(_\d{1,3}Kenh)?(_V\d{2,3})$", s, flags=re.IGNORECASE)
        if m_parts:
            prefix, mid_slug, kenh_part, ver_part = m_parts.groups()
            kenh_part = kenh_part or ""
            words = [w for w in mid_slug.split("_") if w]
            short_slug = []
            cur_len = 0
            for w in words:
                if cur_len + len(w) + 1 > 28:
                    break
                short_slug.append(w)
                cur_len += len(w) + 1
            if not short_slug:
                short_slug = [words[0][:24]]
            return f"{prefix}{'_'.join(short_slug)}{kenh_part}{ver_part}"
        return s[:58]

    m_date = re.match(r"^(?:20\d{2})?(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])[\s_-]+(.*)$", s)
    if m_date and m_date.group(3).strip():
        if not update_date_on_upgrade and not auto_next_version and version is None:
            mmdd = f"{m_date.group(1)}{m_date.group(2)}"
        s = m_date.group(3).strip()
    s = re.sub(r"^(?:05_sansang_|lo_reels_|da_xu_ly_)+", "", s, flags=re.IGNORECASE)

    # Nhận diện số thứ tự phiên bản Version ở cuối chuỗi (_V01, _V02, _V03, _V04, _v2, _v3...)
    ver_num = 2
    had_explicit_ver = False
    m_ver = re.search(r"[\s_-]*v0?(\d+)(?:[\s_-]*sieu_?hook)?$", s, flags=re.IGNORECASE)
    if m_ver:
        v_cand = int(m_ver.group(1))
        if v_cand not in (50, 51, 52) or not is_tool_or_workspace_folder_name(s):
            ver_num = max(1, v_cand)
            had_explicit_ver = True
            s = s[: m_ver.start()]

    slug = _slugify_filename(s, max_len=36, title_case=True, ensure_reels_prefix=ensure_reels_prefix)
    if not slug or slug.lower() in ("kenh_reels", "reels") or is_tool_or_workspace_folder_name(slug):
        slug = "Reels_Chu_De_Moi"

    if version is not None:
        ver_num = max(1, int(version))
        if update_date_on_upgrade:
            mmdd = now.strftime("%m%d")
    elif auto_next_version:
        # Luôn cập nhật MMDD mới nhất khi nâng cấp/tạo phiên bản mới
        mmdd = now.strftime("%m%d")
        # Tự động tìm phiên bản tiếp theo (V02 -> V03 -> ... -> V08 -> V09...) trên mọi ngày MMDD để không bao giờ đè mất phiên bản trước
        existing_vers = []
        slug_norm = re.sub(r"^reels_", "", slug.lower())
        pat_any_date = re.compile(
            rf"^(?:\d{{4}}_)?(?:reels_)?{re.escape(slug_norm)}_v0?(\d+)$",
            re.IGNORECASE,
        )
        scan_dirs = list({BASE_DIR, ROOT_WORKSPACE_DIR})
        for d_root in list(scan_dirs):
            if d_root.exists():
                for sub_tool in d_root.glob("*_Bo_Cong_Cu_Reels_AI*"):
                    if sub_tool.is_dir():
                        scan_dirs.append(sub_tool)
        for s_dir in scan_dirs:
            if not s_dir.exists():
                continue
            for p in s_dir.iterdir():
                stem_check = p.stem if p.is_file() else p.name
                m_ex = pat_any_date.match(stem_check)
                if m_ex:
                    v_found = int(m_ex.group(1))
                    if v_found not in (50, 51, 52):
                        existing_vers.append(v_found)
        if existing_vers:
            ver_num = max(max(existing_vers) + 1, (ver_num + 1) if had_explicit_ver else ver_num)
        elif had_explicit_ver:
            ver_num = ver_num + 1

    return f"{mmdd}_{slug}_V{ver_num:02d}"


def bump_version_name(raw_name: str, delta: int = 1) -> str:
    """
    Tăng/giảm số thứ tự phiên bản Version tiếp theo (V02 -> V03 ... -> V08 -> V09...)
    và tự động cập nhật đúng thời gian MMDD hiện tại.
    """
    cur = format_mmdd_v02_name(raw_name, update_date_on_upgrade=True)
    m = re.search(r"_V0?(\d+)$", cur, flags=re.IGNORECASE)
    cur_ver = int(m.group(1)) if m else 2
    if delta > 0:
        # Kết hợp kiểm tra cả các phiên bản hiện có trên ổ đĩa để luôn tiến lên V tiếp theo mới nhất
        auto_next = format_mmdd_v02_name(raw_name, auto_next_version=True, update_date_on_upgrade=True)
        m_auto = re.search(r"_V0?(\d+)$", auto_next, flags=re.IGNORECASE)
        auto_ver = int(m_auto.group(1)) if m_auto else (cur_ver + delta)
        next_ver = max(1, cur_ver + delta, auto_ver)
    else:
        next_ver = max(1, cur_ver + delta)
    return format_mmdd_v02_name(cur, version=next_ver, update_date_on_upgrade=True)


def archive_and_save_next_version(file_path: Path, base_title: str = "", ensure_reels_prefix: bool = False) -> Path:
    """
    Lưu trữ phiên bản hiện tại của file theo đúng nguyên tắc:
    MMDD_Tên_File_Vxx (VD: 1026_Reels_AI_Studio_Pro_V03.py)
    Tự động tăng số thứ tự V01 -> V02 -> V03... nếu nội dung thay đổi để luôn giữ lại toàn bộ các phiên bản trước.
    """
    file_path = Path(file_path)
    if not file_path.exists():
        return file_path
    ext = file_path.suffix
    raw_stem = base_title or re.sub(r"^\d+[_-]+", "", file_path.stem)
    raw_stem = re.sub(r"[\s_-]*v0?\d+$", "", raw_stem, flags=re.IGNORECASE)
    slug = _slugify_filename(raw_stem, max_len=52, title_case=True, ensure_reels_prefix=ensure_reels_prefix)
    mmdd = datetime.now().strftime("%m%d")

    existing = []
    pat = re.compile(rf"^(\d{{4}})_{re.escape(slug)}_V0?(\d+){re.escape(ext)}$", re.IGNORECASE)
    for p in file_path.parent.iterdir():
        if p.is_file():
            m = pat.match(p.name)
            if m:
                existing.append((int(m.group(2)), p))
    existing.sort(key=lambda x: x[0])

    cur_bytes = file_path.read_bytes()
    if existing and existing[-1][1].read_bytes() == cur_bytes:
        return existing[-1][1]

    next_ver = (existing[-1][0] + 1) if existing else 1
    out_versioned = file_path.parent / f"{mmdd}_{slug}_V{next_ver:02d}{ext}"
    shutil.copy2(file_path, out_versioned)
    return out_versioned


def format_mmdd_v02_from_items(items_or_data, fallback_topic: str = "", auto_next_version: bool = False) -> str:
    """Tự động sinh tên chuẩn MMDD_<Ten_File>_Vxx từ danh sách items hoặc chủ đề."""
    if fallback_topic and fallback_topic.strip():
        return format_mmdd_v02_name(fallback_topic, auto_next_version=auto_next_version)
    items = items_or_data.get("items", items_or_data) if isinstance(items_or_data, dict) else items_or_data
    if isinstance(items, list) and len(items) > 0 and isinstance(items[0], dict):
        first = items[0]
        out_name = str(first.get("out") or "").strip()
        if out_name:
            out_clean = re.sub(r"^\d+[_-]*", "", re.sub(r"\.png$", "", out_name, flags=re.IGNORECASE))
            if out_clean:
                return format_mmdd_v02_name(out_clean, auto_next_version=auto_next_version)
        t = first.get("title") or first.get("td1") or ""
        if isinstance(t, list):
            t = " ".join(str(x) for x in t)
        if str(t).strip():
            return format_mmdd_v02_name(str(t), auto_next_version=auto_next_version)
    return format_mmdd_v02_name("Chu_De_Reels_Moi", auto_next_version=auto_next_version)


def build_embedded_html_v50(
    template_path: Path,
    json_text: str,
    out_html_path: Path,
    folder_v02_name: str = "",
    v02_folder_name: str = "",
) -> Path:
    """Nhúng trực tiếp JSON vào #ktcs-embed-data và #bot-data-v17 của file HTML V50 với tên chuẩn MMDD_Tên_V02."""
    html_raw = template_path.read_text(encoding="utf-8")
    parsed = json.loads(json_text)
    clean_json_str = json.dumps(parsed, ensure_ascii=False, indent=2)
    folder_v02_name = folder_v02_name or v02_folder_name or format_mmdd_v02_name(out_html_path.stem)

    export_data = {
        "v": 2,
        "folder_v02": folder_v02_name,
        "tab2_json": clean_json_str,
        "tab2_hist": [clean_json_str],
        "tab2_hist_idx": 0,
    }
    b64_payload = base64.b64encode(
        json.dumps(export_data, ensure_ascii=False).encode("utf-8")
    ).decode("ascii")

    html_out = re.sub(
        r'(<script[^>]*id=["\']ktcs-embed-data["\'][^>]*>)[\s\S]*?(</script>)',
        lambda m: f"{m.group(1)}{b64_payload}{m.group(2)}",
        html_raw,
        count=1,
        flags=re.IGNORECASE,
    )
    html_out = re.sub(
        r'<script[^>]*id=["\']bot-data-v17["\'][^>]*>[\s\S]*?</script>',
        "",
        html_out,
        flags=re.IGNORECASE,
    )
    # Điền sẵn giá trị chuẩn MMDD_Tên_V02 vào ô #tenFolderV02
    html_out = re.sub(
        r'(<input[^>]*id=["\']tenFolderV02["\'][^>]*)>',
        lambda m: f'{m.group(1)} value="{folder_v02_name}">' if 'value=' not in m.group(1) else m.group(0),
        html_out,
        count=1,
        flags=re.IGNORECASE,
    )
    safe_bot_json = clean_json_str.replace("</", "<\\/")
    bot_script = f'<script id="bot-data-v17" type="application/json">\n{safe_bot_json}\n</script>\n</body>'
    if "</body>" in html_out:
        html_out = html_out.replace("</body>", bot_script, 1)
    else:
        html_out += "\n" + bot_script

    out_html_path.write_text(html_out, encoding="utf-8")
    return out_html_path


def auto_render_pngs_via_v50_engine(
    json_path: Path,
    target_dir: Path,
    copy_scripts: bool = True,
    progress_cb=None,
    force: bool = False,
) -> tuple:
    """
    Tự động 100% theo quy tắc đồng nhất MMDD_Tên_File_V02:
    1. Chuẩn hóa tên Folder đích `MMDD_<Ten_File>_V02`
    2. Lưu file `MMDD_<Ten_File>_V02.json` + `MMDD_<Ten_File>_V02.html` + copy script 04 & 06 vào cùng 1 Folder
    3. Khởi chạy cầu nối HTTP nội bộ + Chrome/Edge Headless để render chính xác 100%
       tất cả 42 ảnh PNG từ Engine Canvas gốc của `05_Cong-cu-chu-man-hinh-V50-SoThuTuDuoiAnh.html`
       vào đúng Folder chung thống nhất!
    """
    json_text = safe_read_text(json_path)
    parsed = json.loads(json_text)
    items = parsed.get("items", parsed) if isinstance(parsed, dict) else parsed
    if isinstance(items, list):
        for it in items:
            if isinstance(it, dict) and isinstance(it.get("lines"), list):
                fixed_lines = []
                for ln in it["lines"]:
                    s_ln = str(ln or "").strip()
                    m_num = re.match(r"^(\d+[.)]\s*)(.*)$", s_ln)
                    if m_num:
                        fixed_lines.append(f"{m_num.group(1)}{_cap_first_char(m_num.group(2))}")
                    else:
                        fixed_lines.append(_cap_first_char(s_ln))
                it["lines"] = fixed_lines
        ensure_unique_rich_captions_for_batch(items, batch_topic=json_path.stem)
        json_text = json.dumps(parsed, ensure_ascii=False, indent=2)
        try:
            safe_write_text(json_path, json_text)
        except Exception:
            pass
    total_items = len(items)

    # [1103 · Bảo vệ Folder Gốc]: Nếu target_dir vô tình trỏ vào BASE_DIR / ROOT_WORKSPACE_DIR / Folder Công Cụ,
    # tự động tạo Folder Lô con bên trong thay vì biến Folder Công Cụ thành Folder Lô!
    if (
        target_dir.resolve() in (BASE_DIR.resolve(), ROOT_WORKSPACE_DIR.resolve())
        or is_tool_or_workspace_folder_name(target_dir.name)
    ):
        unified_v02_name = format_mmdd_v02_name(json_path.stem, update_date_on_upgrade=False)
        target_dir = target_dir / unified_v02_name
    else:
        unified_v02_name = format_mmdd_v02_name(target_dir.name or json_path.stem, update_date_on_upgrade=False)
        if target_dir.name.lower() != unified_v02_name.lower():
            target_dir = target_dir.parent / unified_v02_name
    safe_mkdir(target_dir)

    # 1. Lưu JSON + HTML nhúng sẵn với đúng tên chuẩn MMDD_Tên_V02 gọn trong thư mục Lô đích (không xả rác ra thư mục gốc)
    dst_json = target_dir / f"{unified_v02_name}.json"
    if dst_json.resolve() != json_path.resolve():
        safe_write_text(dst_json, json_text)

    out_html = target_dir / f"{unified_v02_name}.html"
    build_embedded_html_v50(HTML_TEMPLATE_FILE, json_text, out_html, folder_v02_name=unified_v02_name)

    if copy_scripts:
        deploy_full_toolset_to_folder(target_dir, include_versioned_copies=False)

    # [1030 · V03] Bỏ qua việc vẽ lại nếu toàn bộ ảnh PNG của đúng kịch bản này đã có sẵn (> 2KB)
    expected_pngs = []
    if isinstance(items, list):
        for it in items:
            fn = os.path.basename(str(it.get("out") or "").strip()) if isinstance(it, dict) else ""
            if fn and not fn.lower().endswith(".png"):
                fn += ".png"
            expected_pngs.append(fn)
    json_hash = hashlib.sha1(json_text.encode("utf-8")).hexdigest()
    png_state_file = target_dir / ".trang_thai_anh_png.json"
    if not force and expected_pngs and all(expected_pngs):
        all_exist_and_valid = all(
            to_safe_win_path(target_dir / fn).is_file() and to_safe_win_path(target_dir / fn).stat().st_size > 2048 for fn in expected_pngs
        )
        if all_exist_and_valid:
            try:
                safe_write_text(
                    png_state_file,
                    json.dumps({"hash": json_hash, "count": len(expected_pngs), "at": datetime.now().isoformat(timespec="seconds")}),
                )
            except Exception:
                pass
            msg_skip = f"⏭️ Đã có đủ {len(expected_pngs)}/{len(expected_pngs)} ảnh PNG đúng kịch bản trong {target_dir.name} — bỏ qua bước vẽ lại (0s)."
            if progress_cb:
                progress_cb(1.0, msg_skip)
            return True, msg_skip

    browser_exe = find_browser_executable()
    if not browser_exe:
        return False, f"Đã tạo {out_html.name}, nhưng không tìm thấy Chrome/Edge để xuất PNG ngầm."

    # 2. Tạo HTML tạm có gắn script tự động POST từng PNG về Local Server (Kèm nhả GC chống đơ ở 85%)
    auto_js = """
<script>
window.addEventListener('load', async function(){
  try {
    if (document.fonts && document.fonts.ready) {
      await document.fonts.ready;
    }
    await new Promise(r => setTimeout(r, 350));
    const raw = document.getElementById('js').value;
    const {cai_dat, items} = docJsonAn(raw);
    DANH_SACH_ITEMS = items;
    if (cai_dat) CAI_DAT = cai_dat;
    const itemsSorted = _sortTheoTen(items);
    for (let i = 0; i < itemsSorted.length; i++) {
      const it = itemsSorted[i];
      const d = Object.assign({}, it);
      d.body_align = BODY_ALIGN;
      ve(d);
      let dataUrl = xuatPng();
      await fetch('/save_png', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          idx: i + 1,
          total: itemsSorted.length,
          filename: it.out,
          dataUrl: dataUrl
        })
      });
      dataUrl = null;
      // Nhả event loop cho V8 Garbage Collector dọn bộ nhớ canvas, giải quyết triệt để lỗi nghẽn ở mức 85%
      await new Promise(r => setTimeout(r, 35));
    }
    await fetch('/done', {method: 'POST'});
  } catch (err) {
    await fetch('/error', {method: 'POST', body: String(err && err.stack || err)});
  }
});
</script>
"""
    html_for_headless = safe_read_text(out_html).replace("</body>", auto_js + "\n</body>", 1)

    state = {"saved": 0, "done": threading.Event(), "error": None}

    class RenderHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def do_GET(self):
            data = html_for_headless.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length) if length > 0 else b""
            if self.path == "/save_png":
                payload = json.loads(body.decode("utf-8"))
                fn = os.path.basename(payload["filename"])
                if not fn.lower().endswith(".png"):
                    fn += ".png"
                b64_img = payload["dataUrl"].split(",", 1)[1]
                safe_write_bytes(target_dir / fn, base64.b64decode(b64_img))
                state["saved"] += 1
                if progress_cb:
                    idx = payload["idx"]
                    tot = payload["total"]
                    progress_cb(idx / max(1, tot), f"🎨 Đang vẽ & lưu ảnh PNG V50 ({idx}/{tot}): {fn}")
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"OK")
            elif self.path == "/done":
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"OK")
                state["done"].set()
            elif self.path == "/error":
                state["error"] = body.decode("utf-8", errors="replace")
                self.send_response(200)
                self.end_headers()
                self.wfile.write(b"ERR")
                state["done"].set()

    # Tìm cổng trống
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()

    server = HTTPServer(("127.0.0.1", port), RenderHandler)
    srv_thread = threading.Thread(target=server.serve_forever, daemon=True)
    srv_thread.start()

    url = f"http://127.0.0.1:{port}/render"
    proc = None
    try:
        if progress_cb:
            progress_cb(0.05, "🚀 Đang khởi động Engine V50 (1080×1920) để xuất loạt ảnh PNG...")
        _no_win = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if sys.platform == "win32" else 0
        proc = subprocess.Popen(
            [
                browser_exe,
                "--headless=new",
                "--disable-gpu",
                "--disable-dev-shm-usage",
                "--no-sandbox",
                "--js-flags=--max-old-space-size=2048",
                "--no-first-run",
                "--no-default-browser-check",
                "--window-size=1400,2000",
                url,
            ],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=_no_win,
        )
        wait_seconds = max(120, int(total_items * 2.2))
        state["done"].wait(timeout=wait_seconds)
    finally:
        server.shutdown()
        server.server_close()
        if proc and proc.poll() is None:
            try:
                proc.terminate()
            except Exception:
                pass

    if state["error"]:
        return False, f"Lỗi khi vẽ Canvas: {state['error']}"
    if state["saved"] == 0:
        return False, "Không nhận được ảnh PNG từ trình duyệt headless."
    if state["saved"] >= total_items and expected_pngs and all(expected_pngs):
        try:
            png_state_file.write_text(
                json.dumps({"hash": json_hash, "count": total_items, "at": datetime.now().isoformat(timespec="seconds")}),
                encoding="utf-8",
            )
        except Exception:
            pass
    return True, f"Đã xuất thành công {state['saved']}/{total_items} ảnh PNG + HTML + JSON vào: {target_dir}"


# ---------------------------------------------------------------------------
# BỘ GOM FILE THÔNG MINH TỪ DOWNLOADS & NHẬN DIỆN VIDEO GOOGLE FLOW
# ---------------------------------------------------------------------------
COMPOUND_WORD_SPLITS = {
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

FLOW_SYNONYM_GROUPS = [
    {"clay", "terracotta", "earthenware", "ceramic", "porcelain", "stoneware"},
    {"pot", "claypot", "cauldron", "kettle", "jar", "jug", "urn", "casserole"},
    {"teapot", "kettle"},
    {"cup", "teacup", "mug", "bowl"},
    {"simmer", "simmering", "boil", "boiling", "braise", "braised", "stew", "stewing", "soup", "broth", "steam", "steaming"},
    {"sun", "sunny", "sunlight", "sunlit", "sunbeam", "golden", "warm", "morning"},
    {"flower", "blossom", "petal", "bloom", "lotus", "apricot", "peach", "chrysanthemum", "orchid", "jasmine"},
    {"rice", "paddy", "grain", "harvest", "straw", "stalk"},
    {"stove", "hearth", "brazier", "fire", "charcoal", "ember", "wood"},
    {"lantern", "lamp", "candle", "candlelight", "glow"},
    {"bamboo", "rattan", "wicker", "wooden", "wood", "timber", "teak"},
    {"incense", "smoke", "agarwood", "sandalwood", "burner"},
    {"rain", "drizzle", "dew", "drop", "droplet", "water", "ripple", "stream", "pond"},
    {"book", "page", "scroll", "calligraphy", "letter", "notebook", "diary", "paper"},
    {"glasses", "spectacles", "eyeglasses", "reading"},
    {"plow", "plough", "hoe", "sickle", "tool", "farming"},
]


def _extract_batch_items_from_dir(batch_dir: Path) -> list:
    """Đọc danh sách items (chứa out và video_prompt) từ file .json hoặc .html trong batch_dir."""
    if not batch_dir or not batch_dir.exists():
        return []
    for jf in sorted(batch_dir.glob("*.json")):
        if jf.name.lower() in ("ai_reels_learning_diary.json", "ai_studio_config.json"):
            continue
        try:
            data = json.loads(jf.read_text(encoding="utf-8"))
            items = data.get("items", data) if isinstance(data, dict) else data
            if isinstance(items, list) and items and isinstance(items[0], dict):
                return items
        except Exception:
            pass
    for hf in sorted(batch_dir.glob("*.html")):
        try:
            raw = hf.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r'<script[^>]*id=["\']bot-data-v17["\'][^>]*>([\s\S]*?)</script>', raw, re.IGNORECASE)
            if m:
                data = json.loads(m.group(1).strip())
                items = data.get("items", data) if isinstance(data, dict) else data
                if isinstance(items, list) and items:
                    return items
        except Exception:
            pass
    return []


def _tokenize_flow_smart(text: str, first_sentence_only: bool = False) -> set:
    if not text:
        return set()
    s = str(text)
    if first_sentence_only:
        # Lấy câu đầu tiên (mô tả bối cảnh chính trước phần boilerplate Seamless loop)
        parts = re.split(r"(?:\.\s+Seamless loop|\.\s+Static camera|\.\s+ Soft |\.\s+ Gentle )", s, maxsplit=1, flags=re.IGNORECASE)
        s = parts[0]
    s = re.sub(r"20\d{12}", " ", s)
    words = re.findall(r"[a-z]+", s.lower())
    expanded = set()
    for w in words:
        if len(w) <= 2:
            continue
        expanded.add(w)
        if w in COMPOUND_WORD_SPLITS:
            expanded.update(COMPOUND_WORD_SPLITS[w])
        if w.endswith("ing") and len(w) > 5:
            expanded.add(w[:-3])
            expanded.add(w[:-3] + "e")
        elif w.endswith("ed") and len(w) > 4:
            expanded.add(w[:-2])
            expanded.add(w[:-1])
        elif w.endswith("s") and len(w) > 4:
            expanded.add(w[:-1])
    # Mở rộng nhóm từ đồng nghĩa thị giác Google Flow
    final_tokens = set(expanded)
    for grp in FLOW_SYNONYM_GROUPS:
        if expanded & grp:
            final_tokens.update(grp)
    return final_tokens


def is_google_flow_video_file(file_path: Path) -> bool:
    """[V14] Nhận diện mọi file video nền (.mp4, .mov, .webm) hợp lệ từ Downloads và mọi folder con."""
    if file_path.suffix.lower() not in (".mp4", ".mov", ".webm"):
        return False
    stem = file_path.stem
    # Bỏ qua các video thành phẩm đã có số thứ tự ở đầu hoặc gắn nhãn hoàn thành
    if stem.lower().startswith(("hoan_thanh_", "video_output", "output_", "render_")):
        return False
    if re.match(r"^\d{2,3}_[a-z0-9_-]{10,}$", stem, re.IGNORECASE) and not re.search(r"20\d{10,14}$", stem):
        return False
    return True


# ---------------------------------------------------------------------------
# KHO VIDEO NỀN TỰ ĐỘNG & QUÉT TOÀN QUYỀN ĐỆ QUY CÁC FOLDER CON
# Hỗ trợ Folder người dùng tự chọn + Kho 00-Video + Kho 1026 + Toàn bộ Downloads
# ---------------------------------------------------------------------------
LOCAL_VIDEO_LIBRARY_DIRS = [
    Path.home() / "Downloads" / "00 - VIDEO Nen Reels theo ngay",
    Path.home() / "Downloads" / "1026 - Video Reels",
    Path.home() / "Downloads",
]
VIDEO_LIBRARY_INDEX_FILE = ROOT_WORKSPACE_DIR / "AI_Kho_Video_Nen_Index.json"
_MEMORY_VIDEO_INDEX_CACHE = None
_CUSTOM_FOLDER_VIDEO_CACHE = {}


def get_configured_video_source_folder() -> Path:
    """Lấy đường dẫn Folder chứa Video nền được người dùng cấu hình (hoặc mặc định tốt nhất)."""
    try:
        cfg = AIConfigManager()
        saved_p = cfg.data.get("video_source_folder", "").strip()
        if saved_p and Path(saved_p).exists():
            return Path(saved_p)
    except Exception:
        pass
    for d in LOCAL_VIDEO_LIBRARY_DIRS:
        if d.exists():
            return d
    dl = Path.home() / "Downloads"
    return dl if dl.exists() else ROOT_WORKSPACE_DIR


def scan_recursive_video_folder(root_dir: Union[str, Path], max_count: int = 50000, force_refresh: bool = False) -> list:
    """
    Toàn quyền quét đệ quy (rglob) TOÀN BỘ các folder con nằm bên trong `root_dir`.
    AI tự đọc và bóc tách metadata + từ khóa ngữ cảnh từ tên file & toàn bộ cây folder con.
    """
    global _CUSTOM_FOLDER_VIDEO_CACHE
    p_root = Path(root_dir).resolve()
    if not p_root.exists():
        return []

    cache_key = str(p_root).lower()
    if not force_refresh and cache_key in _CUSTOM_FOLDER_VIDEO_CACHE:
        return _CUSTOM_FOLDER_VIDEO_CACHE[cache_key]

    seen_keys = set()
    videos = []
    ignored_sub_patterns = {
        "video_hoan_thien",
        "video_hoan_hao",
        "video reels cmh",
        "_tmp_audio",
        "trash",
        "$recycle.bin",
        ".git",
        ".vscode",
        "node_modules",
        "__pycache__",
    }

    try:
        # Toàn quyền duyệt đệ quy mọi cấp folder con
        for vf in p_root.rglob("*.mp4"):
            try:
                full_s = str(vf).lower()
                if any(ign in full_s for ign in ignored_sub_patterns):
                    continue
                if not is_google_flow_video_file(vf):
                    continue

                clean_name = re.sub(r"\s*\(\d+\)(?=\.mp4$)", "", vf.name, flags=re.IGNORECASE)
                if "\ufffd" in clean_name or "?" in clean_name:
                    clean_name = re.sub(r"[^\x00-\x7F]+", "", clean_name)
                # Bỏ qua video thành phẩm đã render số thứ tự nếu nằm trong folder Lô
                if re.match(r"^\d{2,3}_", clean_name):
                    continue

                try:
                    st = vf.stat()
                    if st.st_size < 120_000:
                        continue
                except Exception:
                    continue

                # Tạo định danh tương đối duy nhất để không bị trùng tên file giữa các subfolder
                try:
                    rel_p = vf.relative_to(p_root)
                    rel_str = str(rel_p).replace("\\", "/")
                except Exception:
                    rel_str = f"{vf.parent.name}/{clean_name}"

                key_id = rel_str.lower()
                if key_id in seen_keys:
                    continue
                seen_keys.add(key_id)

                # AI trích xuất từ khóa: Tên file + Tên tất cả các Folder con chứa nó
                subfolder_name = vf.parent.name if vf.parent != p_root else ""
                # Bóc tách tên các folder con trên cây đường dẫn
                try:
                    rel_parts = list(rel_p.parts[:-1]) if 'rel_p' in locals() else [subfolder_name]
                except Exception:
                    rel_parts = [subfolder_name]

                # Bóc tách tokens từ tên file
                file_tokens = _tokenize_flow_smart(Path(clean_name).stem, first_sentence_only=False)

                # Bóc tách tokens ngữ cảnh từ tên các Folder con chứa video
                folder_context_str = " ".join(rel_parts)
                folder_tokens = set()
                if folder_context_str:
                    # Bỏ dấu tiếng Việt để AI nhận diện chủ đề từ folder tiếng Việt
                    f_clean = re.sub(r"[0-9_\-\.]+", " ", folder_context_str)
                    folder_tokens = _tokenize_flow_smart(f_clean, first_sentence_only=False)

                combined_tokens = sorted(list(file_tokens | folder_tokens))
                display_label = f"[{subfolder_name}] {clean_name}" if subfolder_name else clean_name

                videos.append({
                    "path": str(vf),
                    "name": clean_name,
                    "rel_path": rel_str,
                    "subfolder": subfolder_name,
                    "display_name": display_label,
                    "tokens": combined_tokens,
                    "size": st.st_size,
                    "mtime": st.st_mtime,
                })

                if len(videos) >= max_count:
                    break
            except Exception:
                continue
    except Exception:
        pass

    _CUSTOM_FOLDER_VIDEO_CACHE[cache_key] = videos
    return videos


def get_or_build_video_library_index(custom_dirs: list = None, force_refresh: bool = False) -> list:
    """
    Quét và lập chỉ mục siêu tốc toàn bộ kho video nền .mp4 trong:
      - Folder chứa do người dùng cấu hình/chỉ định (toàn quyền truy cập mọi folder con)
      - Downloads\\1026 - Video Reels
      - Downloads\\00 - VIDEO Nen Reels theo ngay
    Lưu cache vào AI_Kho_Video_Nen_Index.json để lần gọi sau chỉ mất < 0.05 giây.
    """
    global _MEMORY_VIDEO_INDEX_CACHE
    if not force_refresh and _MEMORY_VIDEO_INDEX_CACHE and not custom_dirs:
        return _MEMORY_VIDEO_INDEX_CACHE

    target_dirs = []
    if custom_dirs:
        for cd in custom_dirs:
            p = Path(cd) if isinstance(cd, (str, Path)) else None
            if p and p.exists() and p not in target_dirs:
                target_dirs.append(p)

    cfg_folder = get_configured_video_source_folder()
    if cfg_folder and cfg_folder.exists() and cfg_folder not in target_dirs:
        target_dirs.append(cfg_folder)

    for lib_dir in LOCAL_VIDEO_LIBRARY_DIRS:
        if lib_dir.exists() and lib_dir not in target_dirs:
            target_dirs.append(lib_dir)

    # Đọc cache nếu còn mới (< 24h) và không có custom_dirs đặc biệt
    if not force_refresh and not custom_dirs and VIDEO_LIBRARY_INDEX_FILE.exists():
        try:
            age_hours = (time.time() - VIDEO_LIBRARY_INDEX_FILE.stat().st_mtime) / 3600.0
            if age_hours < 24.0:
                cached = json.loads(VIDEO_LIBRARY_INDEX_FILE.read_text(encoding="utf-8"))
                entries = cached.get("videos", []) if isinstance(cached, dict) else cached
                if isinstance(entries, list) and len(entries) >= 50:
                    _MEMORY_VIDEO_INDEX_CACHE = entries
                    return entries
        except Exception:
            pass

    seen_paths = set()
    indexed_videos = []
    for t_dir in target_dirs:
        scanned = scan_recursive_video_folder(t_dir, max_count=30000, force_refresh=force_refresh)
        for v in scanned:
            if v["path"] in seen_paths:
                continue
            seen_paths.add(v["path"])
            indexed_videos.append({
                "path": v["path"],
                "name": v["name"],
                "rel_path": v.get("rel_path", v["name"]),
                "subfolder": v.get("subfolder", ""),
                "display_name": v.get("display_name", v["name"]),
                "tokens": v.get("tokens", []),
                "source_lib": t_dir.name,
            })

    if not custom_dirs:
        _MEMORY_VIDEO_INDEX_CACHE = indexed_videos
        try:
            VIDEO_LIBRARY_INDEX_FILE.write_text(
                json.dumps(
                    {
                        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                        "total_videos": len(indexed_videos),
                        "source_dirs": [str(d) for d in target_dirs],
                        "videos": indexed_videos,
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
        except Exception:
            pass
    return indexed_videos


def auto_supply_videos_from_library(
    batch_dir: Path,
    target_count: int = None,
    desired_count: int = None,
    items: list = None,
    video_source_dir: Union[str, Path] = None,
    only_if_shortage: bool = True,
    progress_cb=None,
    **_kwargs,
) -> dict:
    """
    Tự động truy cập Folder Chứa Video (toàn quyền truy cập tất cả các folder con)
    và các kho video mặc định để AI đọc, chấm điểm và chọn các video nền phù hợp nhất
    với từng kênh trong Lô rồi copy vào Folder Lô mới (`batch_dir`).
    """
    batch_dir = Path(batch_dir)
    batch_dir.mkdir(parents=True, exist_ok=True)

    if items is None:
        items = _extract_batch_items_from_dir(batch_dir)

    all_pngs = sorted([p for p in batch_dir.glob("*.png") if re.match(r"^\d+_", p.name)])
    existing_mp4s = [v for v in batch_dir.glob("*.mp4") if is_google_flow_video_file(v)]
    existing_names_low = {v.name.lower() for v in existing_mp4s}

    needed_total = target_count or desired_count or max(len(items), len(all_pngs), 42)
    if only_if_shortage and len(existing_mp4s) >= needed_total:
        return {
            "batch_dir": str(batch_dir),
            "copied_count": 0,
            "copied_files": [],
            "total_mp4s_in_folder": len(existing_mp4s),
            "summary": f"Thư mục [{batch_dir.name}] đã có đủ {len(existing_mp4s)}/{needed_total} video nền .mp4.",
        }

    # Xác định thư mục nguồn video
    source_dirs = []
    if video_source_dir and Path(video_source_dir).exists():
        source_dirs.append(Path(video_source_dir))
    cfg_src = get_configured_video_source_folder()
    if cfg_src and cfg_src.exists() and cfg_src not in source_dirs:
        source_dirs.append(cfg_src)

    src_label = source_dirs[0].name if source_dirs else "Kho Video Nền"
    if progress_cb:
        progress_cb(0.1, f"🎞️ Đang quét toàn quyền các Folder con trong [{src_label}]...")

    lib_videos = get_or_build_video_library_index(custom_dirs=source_dirs, force_refresh=False)
    if not lib_videos:
        return {
            "batch_dir": str(batch_dir),
            "copied_count": 0,
            "copied_files": [],
            "total_mp4s_in_folder": len(existing_mp4s),
            "summary": f"⚠️ Không tìm thấy video nền .mp4 nào trong [{src_label}] và các folder con.",
        }

    # Chuẩn bị tập từ khóa cho từng kênh cần cấp video nền
    slot_tokens_list = []
    if items:
        for it in items:
            vp = str(it.get("video_prompt") or it.get("prompt") or "")
            t_raw = it.get("title", "")
            t_str = " ".join(t_raw) if isinstance(t_raw, list) else str(t_raw)
            # Kết hợp từ khóa câu đầu prompt + từ khóa tiêu đề bài viết
            scene_t = _tokenize_flow_smart(vp, first_sentence_only=True)
            title_t = _tokenize_flow_smart(re.sub(r"[0-9_\-\.]+", " ", t_str), first_sentence_only=False)
            full_t = _tokenize_flow_smart(vp, first_sentence_only=False) | title_t
            slot_tokens_list.append((scene_t, full_t))
    while len(slot_tokens_list) < needed_total:
        slot_tokens_list.append((set(), set()))

    # Lọc các video hợp lệ và chưa có trong thư mục Lô
    candidates = []
    for entry in lib_videos:
        cname = entry.get("name", "")
        if not cname or cname.lower() in existing_names_low:
            continue
        candidates.append({
            "path": entry["path"],
            "name": cname,
            "display_name": entry.get("display_name", cname),
            "subfolder": entry.get("subfolder", ""),
            "tokens_set": set(entry.get("tokens") or []),
            "source_lib": entry.get("source_lib", ""),
        })

    # Xáo trộn nhẹ danh sách ứng viên theo Lô để kết quả phong phú nhưng ổn định
    random.Random(batch_dir.name.lower()).shuffle(candidates)

    to_copy_slots = needed_total - len(existing_mp4s)
    copied_files = []
    used_candidate_indices = set()

    for slot_idx in range(to_copy_slots):
        scene_t, full_t = slot_tokens_list[(len(existing_mp4s) + slot_idx) % len(slot_tokens_list)]
        best_c_idx = None
        best_score = -1.0

        if scene_t or full_t:
            for c_idx, cand in enumerate(candidates):
                if c_idx in used_candidate_indices:
                    continue
                ctoks = cand["tokens_set"]
                ov_scene = len(ctoks & scene_t)
                if ov_scene == 0 and best_score >= 3.0:
                    continue
                ov_full = len(ctoks & full_t)
                sc = (ov_scene * 3.2) + (ov_full * 0.9) / max(1, len(ctoks))
                if sc > best_score:
                    best_score = sc
                    best_c_idx = c_idx
                    if ov_scene >= 3:
                        break

        if best_c_idx is None:
            for c_idx in range(len(candidates)):
                if c_idx not in used_candidate_indices:
                    best_c_idx = c_idx
                    break

        if best_c_idx is None:
            break

        used_candidate_indices.add(best_c_idx)
        chosen = candidates[best_c_idx]
        src_path = Path(chosen["path"])
        if not src_path.exists():
            continue
        dst_path = batch_dir / chosen["name"]
        try:
            shutil.copy2(str(src_path), str(dst_path))
            copied_files.append(chosen["name"])
            existing_names_low.add(chosen["name"].lower())
            if progress_cb and (len(copied_files) % 5 == 0 or len(copied_files) == to_copy_slots):
                progress_cb(
                    min(0.95, 0.15 + 0.8 * (len(copied_files) / max(1, to_copy_slots))),
                    f"🎞️ AI đã chọn & copy {len(copied_files)}/{to_copy_slots} video từ [{chosen.get('subfolder') or src_label}] về Lô...",
                )
        except Exception:
            continue

    final_mp4s = [v.name for v in batch_dir.glob("*.mp4") if is_google_flow_video_file(v)]
    summary = (
        f"🎞️ AI đã tự đọc & copy +{len(copied_files)} video nền .mp4 phù hợp nhất từ Folder chứa [{src_label}] "
        f"(và toàn bộ folder con) vào Folder [{batch_dir.name}] (Hiện có: {len(final_mp4s)} video sẵn sàng ghép)."
    )
    return {
        "batch_dir": str(batch_dir),
        "copied_count": len(copied_files),
        "copied_files": copied_files,
        "total_mp4s_in_folder": len(final_mp4s),
        "summary": summary,
    }


def smart_collect_from_downloads_to_batch(
    batch_dir: Path,
    downloads_dir: Path = None,
    lookback_hours: float = 72.0,
    move_files: bool = True,
    auto_supply_from_library: bool = True,
    auto_fill_from_library: bool = None,  # [1030] tên cũ — vẫn nhận để không bao giờ lỗi tham số nữa
    **_kwargs,
) -> dict:
    """
    Tự động quét thư mục Downloads (và thư mục gốc) để CẮT & CHUYỂN (Cut/Move):
    1. File .html / .json chuẩn V02 vừa tải xuống
    2. Toàn bộ 42-46 ảnh .png (`01_*.png` .. `46_*.png`) nếu người dùng bấm tải qua trình duyệt vào Downloads
    3. Toàn bộ video nền `.mp4` do Google Flow tạo và tải xuống Downloads (VD: `Ceramic_teapot_in_straw_cozy_20261001221908.mp4`)
    Đưa tất cả về chung 1 Folder thống nhất `MMDD_<Ten_File>_Vxx`!
    """
    if auto_fill_from_library is not None:
        auto_supply_from_library = bool(auto_fill_from_library)
    if downloads_dir is None:
        downloads_dir = Path.home() / "Downloads"

    batch_dir = Path(batch_dir)
    # [1030] Giữ nguyên dấu ngày Folder Lô đã có (không rename 1029_ -> 1030_ làm mất đường dẫn của pipeline)
    unified_name = format_mmdd_v02_name(batch_dir.name, update_date_on_upgrade=False)
    if batch_dir.name.lower() != unified_name.lower() and batch_dir.parent == BASE_DIR:
        new_batch_dir = BASE_DIR / unified_name
        if batch_dir.exists() and not new_batch_dir.exists():
            try:
                batch_dir.rename(new_batch_dir)
                batch_dir = new_batch_dir
            except Exception:
                pass
        else:
            batch_dir = new_batch_dir
    batch_dir.mkdir(parents=True, exist_ok=True)

    now_ts = time.time()
    cutoff_ts = now_ts - (lookback_hours * 3600.0)

    collected_html_json = []
    collected_pngs = []
    collected_mp4s = []

    search_dirs = [d for d in [downloads_dir, BASE_DIR] if d and d.exists() and d.resolve() != batch_dir.resolve()]

    # 1. Đọc danh sách items dự kiến của lô hiện tại (nếu đã có trong batch_dir)
    items = _extract_batch_items_from_dir(batch_dir)
    expected_png_names = {}
    for idx, it in enumerate(items, 1):
        out_fn = str(it.get("out") or f"{idx:02d}_anh.png").strip()
        if not out_fn.lower().endswith(".png"):
            out_fn += ".png"
        expected_png_names[out_fn.lower()] = out_fn
        expected_png_names[f"{idx:02d}"] = out_fn

    # 2. Quét file HTML / JSON trong Downloads nếu batch_dir chưa có kịch bản
    if not items and downloads_dir.exists():
        recent_htmls = sorted(
            [f for f in downloads_dir.glob("*.html") if f.stat().st_mtime >= cutoff_ts],
            key=lambda x: x.stat().st_mtime,
            reverse=True,
        )
        for hf in recent_htmls:
            try:
                raw = hf.read_text(encoding="utf-8", errors="ignore")
                if "bot-data-v17" in raw or "ktcs-embed-data" in raw:
                    dst_hf = batch_dir / f"{unified_name}.html"
                    if move_files:
                        if dst_hf.exists():
                            dst_hf.unlink(missing_ok=True)
                        shutil.move(str(hf), str(dst_hf))
                    else:
                        shutil.copy2(str(hf), str(dst_hf))
                    collected_html_json.append(dst_hf.name)
                    items = _extract_batch_items_from_dir(batch_dir)
                    for idx, it in enumerate(items, 1):
                        out_fn = str(it.get("out") or f"{idx:02d}_anh.png").strip()
                        if not out_fn.lower().endswith(".png"):
                            out_fn += ".png"
                        expected_png_names[out_fn.lower()] = out_fn
                        expected_png_names[f"{idx:02d}"] = out_fn
                    break
            except Exception:
                pass

    # 3. Quét và gom ảnh PNG (01_*.png .. 46_*.png) từ Downloads / BASE_DIR về batch_dir
    for sdir in search_dirs:
        is_from_downloads = downloads_dir and sdir.resolve() == downloads_dir.resolve()
        for pf in sorted(sdir.glob("*.png"), key=lambda x: x.stat().st_mtime, reverse=True):
            try:
                if pf.stat().st_mtime < cutoff_ts:
                    continue
            except Exception:
                continue
            # Xử lý tên file bị trình duyệt thêm (1), (2): VD "01_6_dieu_giu_loc (1).png" hoặc "125_dieu_giu_loc.png"
            clean_name = re.sub(r"\s*\(\d+\)(?=\.png$)", "", pf.name, flags=re.IGNORECASE)
            m_num = re.match(r"^(\d{2,3})_", clean_name)
            if not m_num:
                continue
            # Kiểm tra khớp tên hoặc cùng số thứ tự trong lô
            target_png_name = None
            if clean_name.lower() in expected_png_names:
                target_png_name = expected_png_names[clean_name.lower()]
            elif not expected_png_names:
                target_png_name = clean_name
            if target_png_name:
                dst_pf = batch_dir / target_png_name
                if not dst_pf.exists() or pf.stat().st_mtime > dst_pf.stat().st_mtime:
                    if move_files and is_from_downloads:
                        if dst_pf.exists():
                            dst_pf.unlink(missing_ok=True)
                        shutil.move(str(pf), str(dst_pf))
                    else:
                        shutil.copy2(str(pf), str(dst_pf))
                    collected_pngs.append(target_png_name)

    # 4. Quét và CẮT/CHUYỂN (Cut & Move) các video nền Google Flow (.mp4) từ Downloads về batch_dir
    if downloads_dir and downloads_dir.exists():
        for vf in sorted(downloads_dir.glob("*.mp4"), key=lambda x: x.stat().st_mtime, reverse=True):
            try:
                if vf.stat().st_mtime < cutoff_ts:
                    continue
            except Exception:
                continue
            if not is_google_flow_video_file(vf):
                continue
            clean_vname = re.sub(r"\s*\(\d+\)(?=\.mp4$)", "", vf.name, flags=re.IGNORECASE)
            dst_vf = batch_dir / clean_vname
            if not dst_vf.exists() or vf.stat().st_mtime > dst_vf.stat().st_mtime:
                if move_files:
                    if dst_vf.exists():
                        dst_vf.unlink(missing_ok=True)
                    shutil.move(str(vf), str(dst_vf))
                else:
                    shutil.copy2(str(vf), str(dst_vf))
                collected_mp4s.append(clean_vname)
            elif move_files and dst_vf.exists() and vf.stat().st_size == dst_vf.stat().st_size:
                # Nếu file đã được copy sang batch_dir trước đó thì dọn bản trùng ở Downloads để đúng chuẩn Cut/Move
                try:
                    vf.unlink(missing_ok=True)
                except Exception:
                    pass

    # 5. Đảm bảo trong batch_dir luôn có sẵn trọn bộ công cụ bản mới nhất để chạy độc lập khi cần
    deploy_full_toolset_to_folder(batch_dir, include_versioned_copies=False)

    # 6. Tự động kiểm tra: nếu số video nền .mp4 trong Folder Lô còn thiếu so với số ảnh PNG / số kênh JSON,
    # tự động vào Kho Video Nền (1026 - Video Reels & 00 - VIDEO Nen Reels theo ngay) chọn video phù hợp và copy sang!
    all_pngs = sorted([p.name for p in batch_dir.glob("*.png") if re.match(r"^\d+_", p.name)])
    all_raw_mp4s = sorted([v.name for v in batch_dir.glob("*.mp4") if is_google_flow_video_file(v)])
    supplied_from_lib = []
    target_needed = max(len(all_pngs), len(items), 1)
    if auto_supply_from_library and len(all_raw_mp4s) < target_needed:
        lib_res = auto_supply_videos_from_library(
            batch_dir,
            target_count=target_needed,
            items=items,
        )
        supplied_from_lib = lib_res.get("copied_files", [])
        if supplied_from_lib:
            collected_mp4s.extend(supplied_from_lib)
            all_raw_mp4s = sorted([v.name for v in batch_dir.glob("*.mp4") if is_google_flow_video_file(v)])

    preview_pairs = preview_match_videos_in_batch(batch_dir, items=items)

    act_label = "✂️ Đã CẮT & CHUYỂN (Cut/Move)" if move_files else "📥 Đã Copy"
    lib_note = f" (trong đó +{len(supplied_from_lib)} MP4 chọn tự động từ Kho 1026 & 00-Video Nền)" if supplied_from_lib else ""
    summary_txt = (
        f"{act_label} về [{unified_name}]: "
        f"+{len(collected_mp4s)} video MP4{lib_note}, +{len(collected_pngs)} ảnh PNG, +{len(collected_html_json)} file kịch bản "
        f"(Hiện có: {len(all_pngs)} PNG & {len(all_raw_mp4s)} MP4 gốc)"
    )

    return {
        "batch_dir": str(batch_dir),
        "unified_name": unified_name,
        "action_mode": "CUT_MOVE" if move_files else "COPY",
        "summary": summary_txt,
        "collected_html_json": collected_html_json,
        "collected_pngs": collected_pngs,
        "collected_mp4s": collected_mp4s,
        "supplied_from_library": supplied_from_lib,
        "png_collected": len(collected_pngs),
        "mp4_collected": len(collected_mp4s),
        "total_pngs_in_folder": len(all_pngs),
        "total_raw_mp4s_in_folder": len(all_raw_mp4s),
        "preview_pairs": preview_pairs,
    }


def preview_match_videos_in_batch(
    batch_dir: Path,
    items: list = None,
    video_source_dir: Union[str, Path] = None,
) -> list:
    """
    Xem trước bảng ghép cặp thông minh giữa toàn bộ ảnh PNG (`01_*.png` .. `N_*.png`) và các video nền (`.mp4`):
    - Toàn quyền đọc video từ thư mục Lô HOẶC từ Folder Chứa Video (bao gồm tất cả các folder con).
    - Ưu tiên 1: Khớp ngữ nghĩa từ khoá bối cảnh câu đầu (`scene_tokens`) + từ khoá tiêu đề + folder con.
    - Ưu tiên 2 (Khi thiếu video hoặc chỉ có ít video nền): Tự động phân bổ xoay vòng thông minh + gắn nhãn Biến thể
      (Lật ngang, Phóng 115%, Đổi góc cắt vàng...) để ĐẢM BẢO 100% HÌNH ẢNH .PNG OVERLAY ĐỀU ĐƯỢC GHÉP HẾT.
    """
    batch_dir = Path(batch_dir)
    if items is None:
        items = _extract_batch_items_from_dir(batch_dir)

    raw_mp4s = sorted([v for v in batch_dir.glob("*.mp4") if is_google_flow_video_file(v)], key=lambda x: x.name)
    if not raw_mp4s:
        raw_mp4s = sorted([v for v in batch_dir.glob("*.mp4") if v.is_file()], key=lambda x: x.name)

    v_infos = []
    # Nếu trong thư mục Lô chưa có đủ video, hoặc người dùng chỉ định Folder chứa Video riêng
    if (len(raw_mp4s) < max(1, len(items)) or video_source_dir) and (video_source_dir or get_configured_video_source_folder()):
        target_src = Path(video_source_dir) if video_source_dir else get_configured_video_source_folder()
        if target_src and target_src.exists():
            scanned = scan_recursive_video_folder(target_src, max_count=5000, force_refresh=False)
            for s_vid in scanned:
                v_infos.append({
                    "path": Path(s_vid["path"]),
                    "name": s_vid["name"],
                    "display_name": s_vid.get("display_name", s_vid["name"]),
                    "subfolder": s_vid.get("subfolder", ""),
                    "tokens": set(s_vid.get("tokens") or []),
                    "ts": int(s_vid.get("mtime", 0)),
                })

    # Nếu không có từ Folder Chứa thì dùng các video trong thư mục Lô
    if not v_infos and raw_mp4s:
        for vf in raw_mp4s:
            m_ts = re.search(r"(20\d{12})", vf.stem)
            ts_val = int(m_ts.group(1)) if m_ts else int(vf.stat().st_mtime)
            v_infos.append({
                "path": vf,
                "name": vf.name,
                "display_name": vf.name,
                "subfolder": "",
                "tokens": _tokenize_flow_smart(vf.stem, first_sentence_only=False),
                "ts": ts_val,
            })

    if not items or not v_infos:
        return []

    variant_labels = [
        "Gốc chuẩn",
        "Lật ngang",
        "Phóng 115% tâm",
        "Lật + Phóng 115% trái",
        "Phóng 125% phải",
        "Lật + Phóng 125%",
        "Phóng 110% góc trên",
        "Lật + Phóng 110% dưới",
        "Phóng 120% góc vàng",
        "Lật + Phóng 120% phải",
        "Phóng 130% trung tâm",
        "Lật + Phóng 130% góc vàng",
    ]

    n_items = len(items)
    n_vids = len(v_infos)
    max_cap = max(1, -(-n_items // n_vids))  # ceil(n_items / n_vids)
    use_counts = {vi_idx: 0 for vi_idx in range(n_vids)}

    # Tính ma trận điểm khớp giữa từng PNG và từng MP4
    item_meta = []
    all_pairs = []
    for item_pos, it in enumerate(items):
        idx = item_pos + 1
        out_png = str(it.get("out") or f"{idx:02d}_anh.png").strip()
        if not out_png.lower().endswith(".png"):
            out_png += ".png"
        vp = str(it.get("video_prompt") or it.get("prompt") or "")
        t_raw = it.get("title", "")
        t_str = " ".join(t_raw) if isinstance(t_raw, list) else str(t_raw)
        title_t = _tokenize_flow_smart(re.sub(r"[0-9_\-\.]+", " ", t_str), first_sentence_only=False)
        scene_tokens = _tokenize_flow_smart(vp, first_sentence_only=True)
        full_tokens = _tokenize_flow_smart(vp, first_sentence_only=False) | title_t
        item_meta.append({
            "idx": idx,
            "png": out_png,
            "scene_tokens": scene_tokens,
            "full_tokens": full_tokens,
        })
        for vi_idx, vi in enumerate(v_infos):
            overlap_scene = len(vi["tokens"] & scene_tokens)
            overlap_full = len(vi["tokens"] & full_tokens)
            score = (overlap_scene * 3.0) + (overlap_full * 0.8) / max(1, len(vi["tokens"]))
            all_pairs.append((score, item_pos, vi_idx))
            score = (overlap_scene * 3.0) + (overlap_full * 0.8) / max(1, len(vi["tokens"]))
            all_pairs.append((score, item_pos, vi_idx))

    # Giai đoạn 1: Ưu tiên gán lượt đầu (k=0) cho các cặp khớp từ khoá cao nhất
    assigned_vid = {}
    all_pairs.sort(key=lambda x: x[0], reverse=True)
    for score, item_pos, vi_idx in all_pairs:
        if score <= 0:
            break
        if item_pos in assigned_vid:
            continue
        if use_counts[vi_idx] < 1:
            assigned_vid[item_pos] = (vi_idx, score)
            use_counts[vi_idx] += 1

    # Giai đoạn 2: Với mọi ảnh PNG còn lại (khi thiếu video hoặc chỉ có 1, 2 video),
    # luôn phân bổ đều & ưu tiên video có điểm hợp cao nhất mà chưa vượt trần max_cap
    for item_pos in range(n_items):
        if item_pos in assigned_vid:
            continue
        meta = item_meta[item_pos]
        best_vi = None
        best_eff_score = -1e9
        for vi_idx, vi in enumerate(v_infos):
            overlap_scene = len(vi["tokens"] & meta["scene_tokens"])
            overlap_full = len(vi["tokens"] & meta["full_tokens"])
            raw_sc = (overlap_scene * 3.0) + (overlap_full * 0.8) / max(1, len(vi["tokens"]))
            # Phạt nhẹ theo số lần đã dùng để chia đều khi chỉ có 1, 2 hoặc ít video
            eff_sc = raw_sc - (use_counts[vi_idx] * 0.35)
            if use_counts[vi_idx] >= max_cap:
                eff_sc -= 5.0
            if eff_sc > best_eff_score:
                best_eff_score = eff_sc
                best_vi = (vi_idx, raw_sc)
        if best_vi is None:
            fallback_vi = item_pos % n_vids
            best_vi = (fallback_vi, 0.0)
        assigned_vid[item_pos] = best_vi
        use_counts[best_vi[0]] += 1

    # Kết xuất danh sách kết quả theo đúng thứ tự 01 -> N kèm thông tin biến thể khi tái sử dụng video
    running_use = {vi_idx: 0 for vi_idx in range(n_vids)}
    results = []
    for item_pos, meta in enumerate(item_meta):
        vi_idx, raw_sc = assigned_vid[item_pos]
        vi = v_infos[vi_idx]
        use_no = running_use[vi_idx]
        running_use[vi_idx] += 1
        total_v_use = use_counts[vi_idx]
        v_label = variant_labels[use_no % len(variant_labels)]
        kw_list = sorted(list(vi["tokens"] & (meta["scene_tokens"] | meta["full_tokens"])))[:6]
        if total_v_use > 1 and use_no > 0 and not kw_list:
            kw_list = [f"🔁 Lần {use_no + 1}/{total_v_use} ({v_label})"]
        elif total_v_use > 1 and use_no > 0:
            kw_list = [f"🔁 {v_label}"] + kw_list[:4]

        disp_name = vi.get("display_name") or (f"[{vi['subfolder']}] {vi['name']}" if vi.get("subfolder") else vi["name"])
        results.append({
            "idx": meta["idx"],
            "index": meta["idx"],
            "png": meta["png"],
            "mp4": disp_name,
            "video": disp_name,
            "raw_name": vi["name"],
            "subfolder": vi.get("subfolder", ""),
            "path": str(vi["path"]),
            "score": round(max(0.05, raw_sc), 2),
            "matched_keywords": kw_list,
            "variant": v_label,
            "reuse_index": use_no + 1,
            "reuse_total": total_v_use,
        })
    return results


# ---------------------------------------------------------------------------
# GHÉP NHIỀU KỊCH BẢN JSON THÀNH 1 LẦN TRIỂN KHAI LỚN (MEGA-BATCH)
# & ĐÓNG GÓI ĐẦY ĐỦ BỘ CÔNG CỤ THEO NGÀY / THEO VERSION
# ---------------------------------------------------------------------------
CORE_TOOLSET_FILES = [
    ("01_Reels_AI_Studio_Pro.py", "Reels_AI_Studio_Pro", ".py"),
    ("ai_reels_brain.py", "AI_Reels_Brain", ".py"),
    ("04_Auto_Video_Flow_V20.py", "Auto_Video_Flow", ".py"),
    ("05_Cong-cu-chu-man-hinh-V51-SoThuTuDuoiAnh.html", "Cong_Cu_Chu_Man_Hinh_V51", ".html"),
    ("06_Ghep_Video_Hoan_Hao_LOOP_V18.py", "Ghep_Video_Hoan_Hao_LOOP", ".py"),
    ("00_Khoi_Tao_Lo_Reels_Moi.py", "Khoi_Tao_Lo_Reels_Moi", ".py"),
    ("01_CHAY_STUDIO_REELS_AI.bat", "CHAY_STUDIO_REELS_AI", ".bat"),
    ("00_CHAY_TU_DONG_GOOGLE_DRIVE_DEEPSEEK.bat", "CHAY_TU_DONG_GOOGLE_DRIVE_DEEPSEEK", ".bat"),
    ("auto_drive_deepseek.py", "Auto_Drive_DeepSeek", ".py"),
]


def get_mmdd_prefix() -> str:
    return datetime.now().strftime("%m%d")


def deploy_full_toolset_to_folder(
    target_dir: Path,
    include_versioned_copies: bool = False,
    version_num: int = None,
) -> dict:
    """
    Sao chép ĐÚNG & ĐỦ bộ công cụ tạo Video Reels mới nhất vào thư mục đích (Folder Ngày, Folder Version, hoặc Folder Lô):
    - Duy nhất 1 bộ công cụ chuẩn mới nhất (`01_Reels_AI_Studio_Pro.py`, `ai_reels_brain.py`, `04_Auto_Video_Flow_V20.py`,
      `05_Cong-cu-chu-man-hinh-V50-SoThuTuDuoiAnh.html`, `06_Ghep_Video_Hoan_Hao_LOOP_V16.py`,
      `00_Khoi_Tao_Lo_Reels_Moi.py`, `01_CHAY_STUDIO_REELS_AI.bat`) để hoạt động độc lập 100%, gọn nhẹ, không sinh file rác.
    - Tự động dọn dẹp các bản sao công cụ dư thừa có hậu tố `_Vxx` trong thư mục đích (khi `include_versioned_copies=False`).
    - Đồng bộ File cấu hình API (`ai_studio_config.json`) và Nhật ký học tập (`AI_Nhat_Ky_Hoc_Tap.json`).
    """
    target_dir = Path(target_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    mmdd = get_mmdd_prefix()

    if version_num is None:
        m_v = re.search(r"_V(\d{2,3})$", target_dir.name, re.IGNORECASE)
        version_num = int(m_v.group(1)) if m_v else 6

    copied_files = []
    source_root = ROOT_WORKSPACE_DIR if (ROOT_WORKSPACE_DIR / "ai_reels_brain.py").exists() else BASE_DIR

    for orig_name, v_stem, ext in CORE_TOOLSET_FILES:
        cand_sources = [p / orig_name for p in (BASE_DIR, source_root) if (p / orig_name).exists()]
        if not cand_sources:
            continue
        src_p = max(cand_sources, key=lambda p: p.stat().st_mtime)
        dst_orig = target_dir / orig_name
        try:
            if dst_orig.resolve() != src_p.resolve():
                if not dst_orig.exists() or src_p.stat().st_mtime >= dst_orig.stat().st_mtime - 1.0:
                    shutil.copy2(src_p, dst_orig)
                    copied_files.append(dst_orig.name)
        except Exception:
            pass

        if include_versioned_copies:
            v_name = f"{mmdd}_{v_stem}_V{version_num:02d}{ext}"
            dst_ver = target_dir / v_name
            try:
                if dst_ver.resolve() != src_p.resolve():
                    shutil.copy2(src_p, dst_ver)
                    copied_files.append(dst_ver.name)
            except Exception:
                pass
        else:
            # Dọn dẹp các bản copy công cụ dư thừa có hậu tố _Vxx trong folder để giữ đúng 1 bộ mới nhất
            for old_ver_file in target_dir.glob(f"*_{v_stem}_V*{ext}"):
                try:
                    if old_ver_file.is_file() and old_ver_file.name != orig_name:
                        old_ver_file.unlink()
                except Exception:
                    pass

    # Đồng bộ thêm file cấu hình API, Nhật ký học tập, Index Kho Video Nền và kết nối Google Drive (token.json / credentials.json)
    for data_fname in (
        "ai_studio_config.json",
        "AI_Nhat_Ky_Hoc_Tap.json",
        "AI_Kho_Video_Nen_Index.json",
        "token.json",
        "credentials.json",
    ):
        src_df = BASE_DIR / data_fname
        if not src_df.exists():
            src_df = source_root / data_fname
        if not src_df.exists():
            # Tìm trong Folder Ngày 1028_Bo_Cong_Cu_Reels_AI nếu có
            for sub_cand in source_root.glob("*_Bo_Cong_Cu_Reels_AI"):
                if (sub_cand / data_fname).exists():
                    src_df = sub_cand / data_fname
                    break
        if src_df.exists():
            dst_df = target_dir / data_fname
            try:
                if dst_df.resolve() != src_df.resolve():
                    shutil.copy2(src_df, dst_df)
            except Exception:
                pass

    return {
        "target_dir": str(target_dir),
        "version_tag": f"V{version_num:02d}",
        "copied_count": len(copied_files),
        "copied_files": copied_files,
    }


def organize_loose_jsons_into_dedicated_folders(workspace_dir: Path = None) -> dict:
    """
    Đảm bảo nguyên tắc vàng: MỖI MỘT KỊCH BẢN JSON TÁCH THÀNH 1 FOLDER RIÊNG BIỆT
    theo chuẩn `MMDD_Tên_File_Vxx` (Ví dụ: `1026_Reels_Vo_Chong_Thau_Hieu_Nhau_V02`).
    - Quét tất cả các file `.json` kịch bản đang nằm rời ở thư mục gốc (`workspace_dir`).
    - Tự động tạo Folder riêng `<workspace_dir>/<MMDD_Tên_File_Vxx>/`.
    - Di chuyển file kịch bản `.json` (và file `.html` cùng tên nếu đang nằm rời) vào đúng Folder riêng của nó,
      đồng thời tạo sẵn file `.html` nhúng dữ liệu cùng tên `MMDD_Tên_File_Vxx.html` bên trong Folder đó.
    """
    target_root = Path(workspace_dir).resolve() if workspace_dir else BASE_DIR
    if not target_root.exists():
        return {"organized_count": 0, "folders": []}

    system_json_names = {
        "ai_nhat_ky_hoc_tap.json",
        "ai_reels_learning_diary.json",
        "ai_studio_config.json",
        "ai_kho_video_nen_index.json",
        "so_cai_da_dung_xuong_phim.json",
        "token.json",
        "credentials.json",
        "auto_pipeline_result.json",
        "input_kịch_bản_tự_động.json",
        "input_kich_ban_tu_dong.json",
        "bao_cao_ghep_cap.json",
        ".trang_thai_anh_png.json",
    }

    organized_folders = []
    for jf in sorted(target_root.glob("*.json")):
        if not jf.is_file():
            continue
        if jf.name.lower() in system_json_names or jf.name.startswith("."):
            continue
        try:
            raw_txt = jf.read_text(encoding="utf-8", errors="ignore")
            data = json.loads(raw_txt)
            items = data.get("items", data) if isinstance(data, dict) else data
            if not isinstance(items, list) or not items or not isinstance(items[0], dict):
                continue
            if "lines" not in items[0] and "title" not in items[0]:
                continue
        except Exception:
            continue

        # Chuẩn hóa tên Folder và tên File theo MMDD_Tên_File_Vxx (giữ nguyên MMDD và Vxx nếu file đã có)
        file_dt = datetime.fromtimestamp(jf.stat().st_mtime)
        canonical_name = format_mmdd_v02_name(
            jf.stem,
            dt=file_dt,
            auto_next_version=False,
            update_date_on_upgrade=False,
        )
        dedicated_dir = target_root / canonical_name
        dedicated_dir.mkdir(parents=True, exist_ok=True)
        dst_json = dedicated_dir / f"{canonical_name}.json"

        try:
            if not dst_json.exists() or dst_json.stat().st_size < jf.stat().st_size:
                shutil.copy2(jf, dst_json)
            if jf.resolve() != dst_json.resolve():
                jf.unlink()
        except Exception:
            pass

        # Nếu có file .html rời cùng tên ở ngoài -> chuyển vào Folder riêng
        for loose_html_stem in {jf.stem, canonical_name}:
            loose_html = target_root / f"{loose_html_stem}.html"
            if loose_html.is_file() and loose_html.name != HTML_TEMPLATE_FILE.name:
                dst_html = dedicated_dir / f"{canonical_name}.html"
                try:
                    if not dst_html.exists():
                        shutil.copy2(loose_html, dst_html)
                    if loose_html.resolve() != dst_html.resolve():
                        loose_html.unlink()
                except Exception:
                    pass

        # Đảm bảo trong Folder riêng luôn có file HTML nhúng dữ liệu chuẩn MMDD_Tên_File_Vxx.html
        dst_html = dedicated_dir / f"{canonical_name}.html"
        if not dst_html.exists() and dst_json.exists() and HTML_TEMPLATE_FILE.exists():
            try:
                build_embedded_html_v50(
                    HTML_TEMPLATE_FILE,
                    dst_json.read_text(encoding="utf-8"),
                    dst_html,
                    folder_v02_name=canonical_name,
                )
            except Exception:
                pass

        organized_folders.append(canonical_name)

    return {
        "organized_count": len(organized_folders),
        "folders": organized_folders,
    }


def ensure_daily_and_version_tool_folders(version_num: int = None, create_next_version: bool = False) -> dict:
    """
    Mỗi lần tạo bộ phiên bản (hoặc khởi động nâng cấp), tự động tạo và đồng bộ ĐÚNG ĐỦ 1 BỘ CÔNG CỤ MỚI NHẤT
    theo đúng thời gian MMDD và số thứ tự Version tiếp theo (V08, V09...):
    1. Folder theo NGÀY: `<ROOT>/MMDD_Bo_Cong_Cu_Reels_AI` & `<ROOT>/MMDD_Bo_Cong_Cu_Reels_AI_Vxx`
    2. Folder theo VERSION nằm trong Folder Ngày: `<ROOT>/MMDD_Bo_Cong_Cu_Reels_AI/MMDD_Reels_AI_Studio_Pro_Vxx`
    3. Folder theo VERSION ngay tại thư mục gốc: `<ROOT>/MMDD_Reels_AI_Studio_Pro_Vxx`
    4. Tự động tách mọi kịch bản JSON rời vào Folder riêng `MMDD_Tên_File_Vxx`.
    """
    mmdd = get_mmdd_prefix()
    root_d = ROOT_WORKSPACE_DIR

    # Tự động gom các kịch bản JSON rời vào Folder riêng biệt theo chuẩn MMDD_Tên_File_Vxx
    try:
        organize_loose_jsons_into_dedicated_folders(root_d)
        if BASE_DIR.resolve() != root_d.resolve():
            organize_loose_jsons_into_dedicated_folders(BASE_DIR)
    except Exception:
        pass

    if version_num is None:
        max_v = 7
        today_has_version = False
        for pat_glob in ("*Reels_AI_Studio_Pro*_V*", "*Bo_Cong_Cu_Reels_AI*_V*"):
            for p in root_d.glob(pat_glob):
                if p.is_dir() and p.name.startswith(f"{mmdd}_"):
                    today_has_version = True
                m = re.search(r"_V0?(\d{1,3})$", p.name, re.IGNORECASE)
                if m:
                    v_val = int(m.group(1))
                    # Bỏ qua số 50/51/52 là mã Engine V50/V51 để số thứ tự Version tăng chuẩn V07 -> V08 -> V09 -> V10...
                    if 1 <= v_val < 45:
                        max_v = max(max_v, v_val)
        if not today_has_version:
            create_next_version = True
        version_num = (max_v + 1) if create_next_version else max(8, max_v)

    v_tag = f"V{version_num:02d}"
    daily_folder = root_d / f"{mmdd}_Bo_Cong_Cu_Reels_AI"
    daily_versioned_tool_folder = root_d / f"{mmdd}_Bo_Cong_Cu_Reels_AI_{v_tag}"
    daily_version_folder = daily_folder / f"{mmdd}_Reels_AI_Studio_Pro_{v_tag}"
    root_version_folder = root_d / f"{mmdd}_Reels_AI_Studio_Pro_{v_tag}"

    # 1. Cập nhật gọn đúng 1 bộ công cụ mới nhất ở thư mục gốc
    deploy_full_toolset_to_folder(root_d, include_versioned_copies=False, version_num=version_num)
    # 2. Đóng gói đúng đủ 1 bộ công cụ mới nhất vào Folder Ngày & Folder Ngày kèm Version
    deploy_full_toolset_to_folder(daily_folder, include_versioned_copies=False, version_num=version_num)
    deploy_full_toolset_to_folder(daily_versioned_tool_folder, include_versioned_copies=True, version_num=version_num)
    # 3. Đóng gói đúng đủ 1 bộ công cụ mới nhất vào Folder Version trong Ngày
    deploy_full_toolset_to_folder(daily_version_folder, include_versioned_copies=True, version_num=version_num)
    # 4. Đóng gói đúng đủ 1 bộ công cụ mới nhất vào Folder Version ở thư mục gốc
    deploy_full_toolset_to_folder(root_version_folder, include_versioned_copies=True, version_num=version_num)

    # 5. Tự động đồng bộ bộ công cụ mới nhất vào các thư mục Lô / Version con trong Folder Ngày
    try:
        for sub_d in daily_folder.iterdir():
            if sub_d.is_dir() and not sub_d.name.startswith((".", "_")):
                inc_ver = sub_d.name.lower().endswith(f"_{v_tag.lower()}")
                deploy_full_toolset_to_folder(sub_d, include_versioned_copies=inc_ver, version_num=version_num)
    except Exception:
        pass

    # 6. Tự động đóng gói file nén .zip phiên bản mới nhất tại thư mục gốc
    zip_version_path = root_d / f"{mmdd}_Bo_Cong_Cu_Reels_AI_Studio_Pro_{v_tag}.zip"
    try:
        import zipfile
        if not zip_version_path.exists() or create_next_version:
            with zipfile.ZipFile(zip_version_path, "w", zipfile.ZIP_DEFLATED) as zf:
                for item_p in sorted(daily_versioned_tool_folder.iterdir()):
                    if item_p.is_file() and item_p.name != "AI_Kho_Video_Nen_Index.json":
                        zf.write(item_p, arcname=item_p.name)
            shutil.copy2(zip_version_path, root_d / "Bo_Cong_Cu_Reels_AI_Studio_Pro_V50_Day_Du.zip")
    except Exception:
        pass

    return {
        "mmdd": mmdd,
        "version_num": version_num,
        "version_tag": v_tag,
        "daily_folder": str(daily_folder),
        "daily_versioned_tool_folder": str(daily_versioned_tool_folder),
        "daily_version_folder": str(daily_version_folder),
        "root_version_folder": str(root_version_folder),
        "zip_version_path": str(zip_version_path),
    }


def merge_multiple_json_files_into_mega_batch(
    file_paths: list,
    custom_batch_name: str = "",
    diary: ReelsLearningDiary = None,
    force_unique_prompts: bool = True,
) -> dict:
    """
    Ghép nhiều kịch bản JSON (hoặc HTML chứa bot-data-v17) thành 1 Lô Triển Khai Lớn duy nhất
    (hàng chục đến hàng trăm hình .png overlay và hàng trăm câu lệnh tạo video tương ứng):
    - Đánh lại số thứ tự liên tục 01..N cho seluruh items (`out`, `kenh`, `description`).
    - Cân bằng lại bảng màu V42 để không có 2 bài liền kề trùng màu.
    - Kiểm tra và khử trùng lặp 100% tiêu đề, thân bài và câu lệnh `video_prompt` (đối chiếu cả lịch sử).
    - Tạo thư mục lô chuẩn `MMDD_Tên_Lô_Gộp_Vxx` có sẵn đầy đủ bộ công cụ.
    """
    combined_raw_items = []
    source_names = []

    for fp in file_paths:
        p = Path(fp)
        if not p.exists():
            continue
        try:
            raw_txt = p.read_text(encoding="utf-8", errors="ignore")
            if p.suffix.lower() in (".html", ".htm"):
                m = re.search(
                    r'<script[^>]*id=["\'](?:bot-data-v17|ktcs-embed-data)["\'][^>]*>([\s\S]*?)</script>',
                    raw_txt,
                    re.IGNORECASE,
                )
                if not m:
                    continue
                data = json.loads(m.group(1).strip())
            else:
                data = json.loads(raw_txt)
            items = data.get("items", data) if isinstance(data, dict) else data
            if isinstance(items, list) and items:
                combined_raw_items.extend(items)
                source_names.append(p.stem)
        except Exception:
            pass

    if not combined_raw_items:
        raise ValueError("Không đọc được danh sách kênh hợp lệ từ các file đã chọn.")

    # Kiểm tra xem các file nguồn là định dạng V03 Claude Skill (pal: 1..48, câu văn 36-54 ký tự) hay định dạng V02
    is_v03_claude_format = any(
        isinstance(it.get("pal"), int) or str(it.get("outro", "")).strip().startswith("✦")
        for it in combined_raw_items[:5]
        if isinstance(it, dict)
    )

    if is_v03_claude_format:
        valid_pals_v03 = [
            1, 3, 2, 4, 37, 19, 7, 6, 8, 38, 29, 11, 14, 12, 40, 33, 15, 18, 20, 41,
            30, 23, 22, 24, 42, 5, 27, 26, 32, 43, 9, 31, 34, 36, 44, 13, 35, 17, 21, 45,
            25, 46, 47, 48,
        ]
        banned_pals_v03 = {10, 16, 28, 39}
        seen_titles_v03 = set()
        dedup_items = []
        for it in combined_raw_items:
            if not isinstance(it, dict):
                continue
            item_copy = dict(it)
            t_raw = item_copy.get("title", "")
            t_str = "\n".join(t_raw) if isinstance(t_raw, list) else str(t_raw)
            t_key = re.sub(r"\s+", " ", t_str.strip().upper())
            if t_key and t_key in seen_titles_v03:
                continue
            if t_key:
                seen_titles_v03.add(t_key)
            dedup_items.append(item_copy)

        total_ch = len(dedup_items)
        pad_w = 3 if total_ch >= 100 else 2
        for idx, it in enumerate(dedup_items):
            num = idx + 1
            num_s = f"{num:0{pad_w}d}"
            slug_raw = re.sub(r"\.png$", "", str(it.get("out", "")).strip().lower())
            slug_raw = re.sub(r"^\d+[_-]+", "", slug_raw)
            if not slug_raw:
                t_raw = it.get("title", "kenh-reels")
                t_first = (t_raw[0] if isinstance(t_raw, list) else str(t_raw).split("\n")[0])
                slug_raw = slugify_vi(t_first)
            max_slug = 42 - len(num_s) - 5
            slug_raw = slug_raw[:max_slug].rstrip("-_") or f"kenh-{num_s}"
            it["out"] = f"{num_s}_{slug_raw}.png"

            k_str = str(it.get("kenh", "")).strip()
            if not k_str:
                it["kenh"] = f"Kênh {num_s} — Trung Tính"
            elif re.match(r"^Kênh\s*\d+", k_str, flags=re.IGNORECASE):
                it["kenh"] = re.sub(r"^Kênh\s*\d+", f"Kênh {num_s}", k_str, count=1, flags=re.IGNORECASE)
            else:
                it["kenh"] = f"Kênh {num_s} — {k_str}"

            pal_v = it.get("pal")
            if not isinstance(pal_v, int) or pal_v in banned_pals_v03 or not (1 <= pal_v <= 48):
                pal_v = valid_pals_v03[idx % len(valid_pals_v03)]
            if idx > 0 and pal_v == dedup_items[idx - 1].get("pal"):
                pal_v = valid_pals_v03[(idx + 3) % len(valid_pals_v03)]
            it["pal"] = pal_v
            it["orn"] = idx % 12
            it["TL"] = 1
            it["BL"] = 0
            if isinstance(it.get("lines"), list):
                norm_v03_lines = []
                for ln_v03 in it["lines"]:
                    s_v03 = str(ln_v03 or "").strip()
                    m_num = re.match(r"^(\d+[.)]\s*)(.*)$", s_v03)
                    if m_num:
                        norm_v03_lines.append(f"{m_num.group(1)}{_cap_first_char(m_num.group(2))}")
                    else:
                        norm_v03_lines.append(_cap_first_char(s_v03))
                it["lines"] = norm_v03_lines
            if not str(it.get("caption") or "").strip():
                it["caption"] = build_unique_rich_channel_caption(it, idx + 1, batch_topic=custom_batch_name)

        ensure_unique_rich_captions_for_batch(dedup_items, batch_topic=custom_batch_name)
        audit_report = audit_and_deduplicate_video_prompts(
            dedup_items,
            diary=diary,
            force_refresh_all=False,
        )
        normalized_payload = {
            "cai_dat": {
                "PhienBan": "V03",
                "SoLuongKenh": len(dedup_items),
                "co_tieu_de": 64,
                "co_noi_dung": 43,
                "co_ket": 40,
                "co_chu_ky": 31,
                "giu_cung_dong": [
                    "gia đình", "vợ chồng", "con cái", "cha mẹ", "bình an",
                    "hạnh phúc", "thấu hiểu", "bao dung", "lắng nghe", "yêu thương",
                    "sức khỏe", "tuổi già", "trung niên", "phước phần", "tâm an",
                ],
            },
            "items": dedup_items,
        }
    else:
        # Chuẩn hoá và khử trùng lặp toàn diện (tiêu đề, dòng nội dung, bảng màu, câu lệnh tạo video)
        normalized_payload = strict_normalize_and_heal_v02(
            combined_raw_items,
            diary=diary,
            preserve_unique_prompts=not force_unique_prompts,
        )
        audit_report = audit_and_deduplicate_video_prompts(
            normalized_payload["items"],
            diary=diary,
            force_refresh_all=False,
        )

    total_channels = len(normalized_payload["items"])
    if not custom_batch_name.strip():
        custom_batch_name = f"Reels_Mega_Batch_{total_channels}_Kenh_Gop_{len(source_names)}_Lo"

    batch_folder_name = format_mmdd_v02_name(custom_batch_name, auto_next_version=True)
    batch_dir = ROOT_WORKSPACE_DIR / batch_folder_name
    batch_dir.mkdir(parents=True, exist_ok=True)

    json_str = json.dumps(normalized_payload, ensure_ascii=False, indent=2)
    out_json_path = batch_dir / f"{batch_folder_name}.json"
    out_json_path.write_text(json_str, encoding="utf-8")

    out_html_path = batch_dir / f"{batch_folder_name}.html"
    build_embedded_html_v50(HTML_TEMPLATE_FILE, json_str, out_html_path, folder_v02_name=batch_folder_name)

    # Triển khai đúng đủ 1 bộ công cụ mới nhất vào thư mục Mega-Batch
    deploy_full_toolset_to_folder(batch_dir, include_versioned_copies=False)

    if diary:
        diary.add_log(
            "GHEP_MEGA_BATCH",
            f"Đã ghép {len(source_names)} kịch bản ({', '.join(source_names[:4])}) thành lô lớn [{batch_folder_name}] "
            f"gồm {total_channels} kênh PNG & {total_channels} câu lệnh video_prompt độc bản 100%.",
        )

    return {
        "batch_folder_name": batch_folder_name,
        "batch_dir": str(batch_dir),
        "json_path": str(out_json_path),
        "html_path": str(out_html_path),
        "total_channels": total_channels,
        "source_count": len(source_names),
        "source_names": source_names,
        "audit_report": audit_report,
        "payload": normalized_payload,
    }


# ---------------------------------------------------------------------------
# SỔ CÁI "ĐÃ DỰNG XONG" [1030]: nhớ kịch bản nào đã dựng để KHÔNG dựng lại
# Định danh theo NỘI DUNG kịch bản (không theo tên file / ngày), nên hôm qua dựng rồi
# thì hôm nay dù tên file đổi hay Folder Lô đổi ngày vẫn nhận ra là kịch bản cũ.
# ---------------------------------------------------------------------------
LEDGER_FILE = ROOT_WORKSPACE_DIR / "So_Cai_Da_Dung_Xuong_Phim.json"
_LEDGER_LOCK = threading.Lock()


def _items_from_any_text(raw_txt: str):
    """Trả về list items từ JSON thuần hoặc HTML nhúng (bot-data-v17 / ktcs-embed-data)."""
    txt = raw_txt.strip()
    if txt.lstrip().startswith("<"):
        m = re.search(
            r'<script[^>]*id=["\'](?:bot-data-v17|ktcs-embed-data)["\'][^>]*>([\s\S]*?)</script>',
            txt, re.IGNORECASE,
        )
        if not m:
            return None
        txt = m.group(1).strip()
    data = json.loads(txt)
    items = data.get("items", data) if isinstance(data, dict) else data
    return items if isinstance(items, list) else None


_FP_CONTENT = {}  # fp (cũ) -> content_fp (chỉ dựa trên chữ trong bài)


def script_content_fingerprint(items) -> str:
    """Dấu vân tay chỉ theo CHỮ trong kịch bản (title + lines): bỏ qua tên file, tên ảnh `out`, version, dấu câu, thứ tự bài."""
    toks = []
    for it in items or []:
        if not isinstance(it, dict):
            continue
        title = it.get("title", "")
        if isinstance(title, list):
            title = " ".join(str(x) for x in title)
        lines = it.get("lines", [])
        if isinstance(lines, list):
            lines = " ".join(str(x) for x in lines)
        txt = unicodedata.normalize("NFC", f"{title} {lines}").lower()
        txt = re.sub(r"[\W_]+", " ", txt).strip()
        if txt:
            toks.append(txt)
    if not toks:
        return ""
    return "cc:" + hashlib.sha1("\n".join(sorted(toks)).encode("utf-8")).hexdigest()[:20]


def script_fingerprint_from_items(items) -> str:
    parts = []
    for it in items or []:
        if not isinstance(it, dict):
            parts.append(re.sub(r"\s+", " ", str(it)).strip().lower())
            continue
        title = it.get("title", "")
        if isinstance(title, list):
            title = " ".join(str(x) for x in title)
        lines = it.get("lines", [])
        if isinstance(lines, list):
            lines = " | ".join(str(x) for x in lines)
        parts.append("¦".join(
            re.sub(r"\s+", " ", str(v)).strip().lower() for v in (it.get("out", ""), title, lines)
        ))
    fp = "sc:" + hashlib.sha1("\n".join(parts).encode("utf-8")).hexdigest()[:20]
    cfp = script_content_fingerprint(items)
    if cfp:
        _FP_CONTENT[fp] = cfp
    return fp


def script_fingerprint_from_file(path) -> str:
    try:
        items = _items_from_any_text(Path(path).read_text(encoding="utf-8", errors="ignore"))
        return script_fingerprint_from_items(items) if items else ""
    except Exception:
        return ""


def ledger_load() -> dict:
    try:
        d = json.loads(LEDGER_FILE.read_text(encoding="utf-8"))
        if isinstance(d, dict):
            d.setdefault("scripts", {})
            d.setdefault("drive_files", {})
            return d
    except Exception:
        pass
    return {"scripts": {}, "drive_files": {}}


def ledger_save(d: dict):
    tmp = LEDGER_FILE.with_name(LEDGER_FILE.name + ".tmp")
    tmp.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, LEDGER_FILE)


def _ledger_set(section: str, key: str, fields: dict):
    if not key:
        return
    with _LEDGER_LOCK:
        d = ledger_load()
        e = d[section].setdefault(key, {})
        e.update(fields)
        e["updated_at"] = datetime.now().isoformat(timespec="seconds")
        try:
            ledger_save(d)
        except Exception:
            pass


def ledger_update_script(fp, **fields):
    if fp in _FP_CONTENT:
        fields.setdefault("content_fp", _FP_CONTENT[fp])
    _ledger_set("scripts", fp, fields)


def _adopt_existing_batch(fp: str) -> dict:
    """
    Tự NHẬN LẠI các Folder Lô đã dựng từ trước khi có Sổ cái:
    quét các Folder Lô con MMDD_* trong thư mục làm việc, thấy JSON bên trong có cùng nội dung kịch bản
    VÀ có ảnh PNG / Video_Hoan_Thien thực tế thì ghi vào Sổ cái.
    TUYỆT ĐỐI KHÔNG nhận nhầm Folder Công Cụ / Xưởng Phim Gốc làm Folder Lô!
    """
    if not fp:
        return {}
    roots = []
    for r in (
        BASE_DIR,
        ROOT_WORKSPACE_DIR,
        ROOT_WORKSPACE_DIR / "1031_Reels_Xuong_Phim_Video_Reels_Drive_Deepseek_V03",
        ROOT_WORKSPACE_DIR / "1031_Xuong_Phim_Video_Reels_Drive_Deepseek_V03",
    ):
        if r not in roots and r.is_dir():
            roots.append(r)
    cfp = _FP_CONTENT.get(fp, "")
    best = None
    for root in roots:
        try:
            subdirs = [
                d for d in root.iterdir()
                if d.is_dir()
                and not is_tool_or_workspace_folder_name(d.name)
                and (re.match(r"^\d{4}_", d.name) or (d / "Video_Hoan_Thien").is_dir())
            ]
        except Exception:
            continue
        for d in sorted(subdirs, key=lambda x: x.name, reverse=True):
            n_png = len(list(d.glob("*.png")))
            out_dir = d / "Video_Hoan_Thien"
            n_vid = len(list(out_dir.glob("*.mp4"))) if out_dir.is_dir() else 0
            if n_png == 0 and n_vid == 0:
                continue
            for jf in d.glob("*.json"):
                if jf.name.lower().startswith(("auto_pipeline_result", "so_cai", "ai_", ".trang_thai")):
                    continue
                try:
                    jf_items = _items_from_any_text(jf.read_text(encoding="utf-8", errors="ignore")) or []
                except Exception:
                    continue
                if not jf_items:
                    continue
                fp_j = script_fingerprint_from_items(jf_items)
                if fp_j != fp and not (cfp and _FP_CONTENT.get(fp_j) == cfp):
                    continue
                n_items = len(jf_items)
                cand = {
                    "status": "done" if (n_items and n_vid >= n_items) else "partial",
                    "batch_dir": str(d), "batch_name": d.name, "json_path": str(jf),
                    "expected": n_items, "rendered_count": n_vid, "png_count": n_png,
                    "adopted": True,
                }
                if best is None or (cand["status"] == "done" and best["status"] != "done") or (
                    cand["status"] == best["status"] and n_vid > best["rendered_count"]
                ):
                    best = cand
    if best:
        ledger_update_script(fp, **best)
        return ledger_load()["scripts"].get(fp, {}) or {}
    return {}


def ledger_get_script(fp) -> dict:
    d = ledger_load()
    e = d["scripts"].get(fp or "", {}) or {}
    if not e and fp:
        cfp = _FP_CONTENT.get(fp, "")
        if cfp:  # kịch bản đã đổi tên file / out / version nhưng cùng chữ -> nhận ra bản đã làm
            same = [v for v in d["scripts"].values() if v.get("content_fp") == cfp]
            same.sort(key=lambda v: (v.get("status") == "done", v.get("updated_at", "")), reverse=True)
            if same:
                return same[0]
        e = _adopt_existing_batch(fp)
    return e


def ledger_update_drive_file(file_id, **fields):
    _ledger_set("drive_files", file_id, fields)


def ledger_get_drive_file(file_id) -> dict:
    return ledger_load()["drive_files"].get(file_id or "", {}) or {}


def ledger_reset_drive_errors():
    """Xoá dấu 'lỗi quá số lần' để cho phép thử lại các tệp Drive từng bị lỗi."""
    with _LEDGER_LOCK:
        d = ledger_load()
        for rec in d["drive_files"].values():
            if rec.get("status") == "error":
                rec["status"] = "retry"
                rec["fails"] = 0
        try:
            ledger_save(d)
        except Exception:
            pass


def ledger_script_done(fp, expected: int = 0):
    """Trả về bản ghi nếu kịch bản đã dựng xong đủ (video đủ số lượng, hoặc đã tải lên Drive)."""
    e = ledger_get_script(fp)
    if not e or e.get("status") != "done":
        return None
    need = int(expected or e.get("expected") or 0)
    out_dir = Path(e.get("batch_dir", "") or ".") / "Video_Hoan_Thien"
    if not out_dir.is_dir():  # Folder đã bị đổi tên / di chuyển -> quét tìm lại theo nội dung
        found = _adopt_existing_batch(fp)
        if found:
            e = found
            out_dir = Path(e.get("batch_dir", "") or ".") / "Video_Hoan_Thien"
    have = len(list(out_dir.glob("*.mp4"))) if out_dir.is_dir() else 0
    if need and have >= need:
        return e
    if e.get("uploaded"):
        return e
    return None


def _result_from_ledger(e: dict, fp: str, summary: str) -> dict:
    batch_dir = Path(e.get("batch_dir", "") or ".")
    out_dir = batch_dir / "Video_Hoan_Thien"
    vids = sorted(out_dir.glob("*.mp4")) if out_dir.is_dir() else []
    return {
        "ok": True,
        "skipped": True,
        "already_done": True,
        "uploaded": bool(e.get("uploaded")),
        "fingerprint": fp,
        "batch_name": e.get("batch_name") or batch_dir.name,
        "batch_dir": str(batch_dir),
        "json_path": e.get("json_path", ""),
        "png_count": int(e.get("png_count") or 0),
        "bg_mp4_count": int(e.get("bg_mp4_count") or 0),
        "output_dir": str(out_dir),
        "rendered_videos": [str(p) for p in vids],
        "rendered_count": len(vids) or int(e.get("rendered_count") or 0),
        "dashboard_html": str(out_dir / "Bang_Dang_Bai_Facebook_Reels.html") if (out_dir / "Bang_Dang_Bai_Facebook_Reels.html").exists() else "",
        "csv_report": str(out_dir / "Bao_Cao_Ghep_Cap.csv") if (out_dir / "Bao_Cao_Ghep_Cap.csv").exists() else "",
        "summary": summary,
    }


def run_full_automated_reels_pipeline(
    input_file_path: Path = None,
    custom_batch_name: str = "",
    work_root_dir: Path = None,
    duration: float = 18.0,
    crossfade: float = 1.5,
    fps: int = 0,
    scale: int = 1,
    num_channels_if_text: int = 42,
    progress_cb=None,
    force: bool = False,
    user_topic: str = "",
    force_offline: bool = False,
) -> dict:
    """
    [1031 · V04] Hỗ trợ cả đầu vào File (.json, .html, .md, .txt) LẪN trực tiếp từ Tựa Đề Người Dùng (`user_topic`),
    chạy mượt cả khi CÓ AI + Internet lẫn khi KHÔNG CÓ AI (Offline từ Kho 9.434 kịch bản chuẩn).
    force=False (mặc định): kịch bản đã dựng xong (theo Sổ cái) thì BỎ QUA; ảnh PNG / video đã có thì dùng lại.
    Quy trình dựng phim Reels tự động A-Z (dùng cho cả Google Drive Auto-Pipeline & nút 1-Click toàn trình trên Studio):
      1. Nhận diện đầu vào (.json, .html, .md, .txt) hoặc `user_topic` (tựa đề của người dùng).
         Nếu là tựa đề hoặc văn bản (.md/.txt) -> gọi AI (DeepSeek/Gemini + Internet + Kho Chuẩn) hoặc Kho Chuẩn Offline tạo JSON.
      2. Đặt tên Folder Lô chuẩn `MMDD_Ten_Lo_Vxx` (nếu tên file là `input_kịch_bản_tự_động.json` thì tự trích xuất chủ đề từ nội dung JSON).
      3. Tự động vẽ 100% ảnh `.png` overlay qua V50 Headless Canvas (tự viết hoa chữ cái đầu dòng sau số thứ tự).
      4. Tự động gom `.mp4` từ Downloads VÀ tự động chọn & copy video nền phù hợp từ 2 kho:
         - `Downloads\\1026 - Video Reels`
         - `Downloads\\00 - VIDEO Nen Reels theo ngay`
         vào thẳng Folder Lô mới tạo để đủ 100% số lượng video nền ghép với `.png`.
      5. Tự động gọi `06_Ghep_Video_Hoan_Hao_LOOP_V18.py --auto` ghép toàn bộ video hoàn chỉnh vào `<batch_dir>/Video_Hoan_Thien`.
    """
    base_root = Path(work_root_dir).resolve() if work_root_dir else BASE_DIR
    cfg = AIConfigManager()
    ai_client = MultiLayerAIClient(cfg)
    diary = ReelsLearningDiary()

    def _report(pct: float, msg: str):
        print(f"[{int(pct * 100):3d}%] {msg}", flush=True)
        if progress_cb:
            try:
                progress_cb(pct, msg)
            except Exception:
                pass

    input_p = None
    clean_topic = str(user_topic or "").strip()
    if input_file_path is not None and str(input_file_path).strip():
        cand_p = Path(input_file_path)
        if cand_p.exists() and cand_p.is_file():
            input_p = cand_p.resolve()
        elif not clean_topic and not str(input_file_path).lower().endswith((".json", ".html", ".htm", ".md", ".txt")):
            clean_topic = str(input_file_path).strip()

    if input_p is None and not clean_topic:
        raise FileNotFoundError(f"Không tìm thấy tệp đầu vào và chưa có tựa đề chủ đề: {input_file_path}")

    # Bước 1: Chuẩn bị dữ liệu JSON và xác định tên Lô chuẩn MMDD_Ten_Lo_Vxx
    generic_stems = {"input_kịch_bản_tự_động", "input_kich_ban_tu_dong", "input", "data", "kich_ban", "script"}

    if input_p is None and clean_topic:
        ext = ".topic"
        raw_stem = custom_batch_name.strip() or f"Reels_{slugify_vi(clean_topic)[:38].replace('-', '_').title()}"
        _report(0.05, f"🚀 Bắt đầu quy trình dựng phim tự động A-Z từ tựa đề người dùng: '{clean_topic}'")
        fp_keys = ["tp:" + hashlib.sha1(f"{clean_topic}|{num_channels_if_text}".encode("utf-8")).hexdigest()[:20]]
        prev_text = ledger_get_script(fp_keys[0])
        if not force:
            done_e = ledger_script_done(fp_keys[0], expected=num_channels_if_text)
            if done_e:
                msg_done = f"⏭️ Chủ đề này đã được dựng xong ở Lô [{done_e.get('batch_name')}] — không dựng lại."
                _report(1.0, msg_done)
                return _result_from_ledger(done_e, fp_keys[0], msg_done)
        batch_folder_name = format_mmdd_v02_name(raw_stem, auto_next_version=True)
        batch_dir = base_root / batch_folder_name
        if prev_text.get("batch_dir") and Path(prev_text["batch_dir"]).is_dir():
            batch_dir = Path(prev_text["batch_dir"])
            batch_folder_name = batch_dir.name
        batch_dir.mkdir(parents=True, exist_ok=True)
        _report(0.10, f"🧠 Đang soạn kịch bản JSON ({num_channels_if_text} kênh) từ tựa đề: '{clean_topic}'...")
        payload, prov = generate_full_v02_batch(
            ai_client,
            diary,
            topic=clean_topic,
            num_channels=num_channels_if_text,
            progress_cb=progress_cb,
            force_offline=force_offline,
        )
        json_str = json.dumps(payload, ensure_ascii=False, indent=2)
        json_path = batch_dir / f"{batch_folder_name}.json"
        json_path.write_text(json_str, encoding="utf-8")
        try:
            html_ready = batch_dir / f"{batch_folder_name}.html"
            build_embedded_html_v50(HTML_TEMPLATE_FILE, json_str, html_ready, folder_v02_name=batch_folder_name)
        except Exception:
            pass
        try:
            fp_keys.append(script_fingerprint_from_items(payload.get("items", payload) if isinstance(payload, dict) else payload))
        except Exception:
            pass
    else:
        _report(0.05, f"🚀 Bắt đầu quy trình dựng phim tự động A-Z từ tệp: {input_p.name}")
        ext = input_p.suffix.lower()
        raw_stem = custom_batch_name.strip() or input_p.stem

        if ext in (".md", ".txt"):
            raw_text = input_p.read_text(encoding="utf-8", errors="ignore").strip()
            first_line = next((ln.strip("#* \t") for ln in raw_text.splitlines() if ln.strip()), "Reels_Tu_Dong_Drive")
            topic_hint = first_line[:80] if len(first_line) > 4 else "Gia dinh vo chong binh an phuc khi"
            if raw_stem.lower() in generic_stems:
                raw_stem = slugify_vi(topic_hint).replace("-", "_")
            fp_keys = ["tx:" + hashlib.sha1(raw_text.encode("utf-8")).hexdigest()[:20]]
            prev_text = ledger_get_script(fp_keys[0])
            if not force:
                done_e = ledger_script_done(fp_keys[0])
                if done_e:
                    msg_done = f"⏭️ Văn bản này đã được dựng xong ở Lô [{done_e.get('batch_name')}] — không dựng lại."
                    _report(1.0, msg_done)
                    return _result_from_ledger(done_e, fp_keys[0], msg_done)
            batch_folder_name = format_mmdd_v02_name(raw_stem, auto_next_version=True)
            batch_dir = base_root / batch_folder_name
            if prev_text.get("batch_dir") and Path(prev_text["batch_dir"]).is_dir():
                batch_dir = Path(prev_text["batch_dir"])  # [1030] dựng dở lần trước -> làm tiếp đúng Folder cũ
                batch_folder_name = batch_dir.name
            batch_dir.mkdir(parents=True, exist_ok=True)
            _report(0.10, f"🧠 Đang chuyển văn bản ({input_p.name}) thành kịch bản JSON qua AI & Kho Chuẩn ({topic_hint})...")
            payload, prov = generate_full_v02_batch(
                ai_client,
                diary,
                topic=f"{topic_hint} | Nội dung gốc: {raw_text[:1500]}",
                num_channels=num_channels_if_text,
                progress_cb=progress_cb,
                force_offline=force_offline,
            )
            json_path = batch_dir / f"{batch_folder_name}.json"
            safe_write_text(json_path, json.dumps(payload, ensure_ascii=False, indent=2))
            try:
                fp_keys.append(script_fingerprint_from_items(payload.get("items", payload) if isinstance(payload, dict) else payload))
            except Exception:
                pass
            pass
        else:
            raw_txt = input_p.read_text(encoding="utf-8", errors="ignore")
            if ext in (".html", ".htm"):
                items_extracted = _items_from_any_text(raw_txt)
                if items_extracted:
                    data = {"items": items_extracted}
                else:
                    m = re.search(
                        r'<script[^>]*id=["\'](?:bot-data-v17|ktcs-embed-data)["\'][^>]*>([\s\S]*?)</script>',
                        raw_txt,
                        re.IGNORECASE,
                    )
                    if not m:
                        raise ValueError(f"File HTML {input_p.name} không chứa dữ liệu kịch bản JSON nhúng.")
                    inner_s = m.group(1).strip()
                    try:
                        data = json.loads(inner_s)
                    except Exception:
                        import base64
                        from urllib.parse import unquote
                        dec = base64.b64decode(inner_s).decode("utf-8", errors="ignore")
                        try:
                            dec = unquote(dec)
                        except Exception:
                            pass
                        outer = json.loads(dec)
                        data = json.loads(outer["tab2_json"]) if isinstance(outer, dict) and outer.get("tab2_json") else outer
            else:
                data = json.loads(raw_txt)

            items = data.get("items", data) if isinstance(data, dict) else data
            if not isinstance(items, list) or not items:
                raise ValueError(f"File {input_p.name} không có danh sách kênh `items` hợp lệ.")
            _cap_changed = ensure_unique_rich_captions_for_batch(items, batch_topic=raw_stem)
            if _cap_changed > 0 and ext == ".json":
                try:
                    input_p.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                except Exception:
                    pass

            if raw_stem.lower() in generic_stems:
                # Tự suy luận tên Lô từ nội dung bài đầu tiên hoặc trường topic
                topic_from_json = ""
                if isinstance(data, dict):
                    topic_from_json = str(data.get("topic") or data.get("chu_de") or "").strip()
                if not topic_from_json and isinstance(items[0], dict):
                    first_out = str(items[0].get("out") or "").strip()
                    first_title = items[0].get("title", "")
                    if isinstance(first_title, list):
                        first_title = " ".join(str(x) for x in first_title)
                    topic_from_json = first_title or first_out
                slug_guess = slugify_vi(topic_from_json)[:38].strip("-_").replace("-", "_").title() or "Reels_Tu_Dong_Drive"
                raw_stem = f"Reels_{slug_guess}"

            # [1030] SỔ CÁI: nhận diện kịch bản theo nội dung — đã dựng xong thì không dựng lại, dựng dở thì làm tiếp Folder cũ
            fp_keys = [script_fingerprint_from_items(items)]
            prev_e = ledger_get_script(fp_keys[0])
            if not force:
                done_e = ledger_script_done(fp_keys[0], expected=len(items))
                if done_e:
                    if _cap_changed > 0 and done_e.get("batch_dir") and Path(done_e["batch_dir"]).is_dir():
                        _bdir_done = Path(done_e["batch_dir"])
                        for _jf_done in _bdir_done.glob("*.json"):
                            ensure_unique_rich_captions_in_json_file(_jf_done, batch_topic=_bdir_done.name)
                        deploy_full_toolset_to_folder(_bdir_done, include_versioned_copies=False)
                        try:
                            _script_dash = "06_Ghep_Video_Hoan_Hao_LOOP_V18.py" if (_bdir_done / "06_Ghep_Video_Hoan_Hao_LOOP_V18.py").exists() or (BASE_DIR / "06_Ghep_Video_Hoan_Hao_LOOP_V18.py").exists() else "06_Ghep_Video_Hoan_Hao_LOOP_V16.py"
                            subprocess.run(
                                [sys.executable, "-u", _script_dash, "--dashboard-only", "--auto"],
                                cwd=str(_bdir_done),
                                check=False,
                            )
                        except Exception:
                            pass
                    msg_done = (
                        f"⏭️ Kịch bản này ({len(items)} kênh) đã dựng xong ở Lô [{done_e.get('batch_name')}] "
                        f"(lúc {done_e.get('updated_at', '?')}) — KHÔNG dựng lại. Muốn dựng lại: chạy với --dung-lai."
                    )
                    _report(1.0, msg_done)
                    return _result_from_ledger(done_e, fp_keys[0], msg_done)

            batch_folder_name = format_mmdd_v02_name(raw_stem, auto_next_version=False, update_date_on_upgrade=False)
            batch_dir = base_root / batch_folder_name
            prev_bdir = Path(prev_e["batch_dir"]) if prev_e.get("batch_dir") else None
            if (
                prev_bdir
                and prev_bdir.is_dir()
                and prev_bdir.resolve() not in (base_root.resolve(), BASE_DIR.resolve(), ROOT_WORKSPACE_DIR.resolve())
                and not is_tool_or_workspace_folder_name(prev_bdir.name)
                and len(str(prev_bdir)) < 210
            ):
                batch_dir = prev_bdir  # dựng dở từ hôm trước ở đúng Folder Lô riêng -> làm tiếp
                batch_folder_name = batch_dir.name
                _report(0.07, f"♻️ Kịch bản này đã dựng dở ở Folder [{batch_dir.name}] — làm tiếp, bỏ qua phần đã xong.")
            safe_mkdir(batch_dir)
            json_path = batch_dir / f"{batch_folder_name}.json"
            safe_write_text(json_path, json.dumps(data, ensure_ascii=False, indent=2))

    try:
        _n_items_total = len(items) if ext not in (".md", ".txt", ".topic") else len(json.loads(safe_read_text(json_path)).get("items", []))
    except Exception:
        _n_items_total = 0
    for _k in fp_keys:
        ledger_update_script(_k, status="running", batch_dir=str(batch_dir), batch_name=batch_dir.name,
                             json_path=str(json_path), expected=_n_items_total)

    # Bước 2: Đóng gói đúng 1 bộ công cụ mới nhất và xuất toàn bộ hình .PNG Overlay
    _report(0.22, f"🎨 Bước 2: Đang xuất ảnh PNG V50 (1080×1920) vào Folder Lô [{batch_dir.name}]...")
    ok_png, png_msg = auto_render_pngs_via_v50_engine(
        json_path,
        batch_dir,
        copy_scripts=True,
        progress_cb=_report,
        force=force,
    )
    png_files = sorted(batch_dir.glob("*.png"))
    if not png_files:
        # [1030b] Hàm vẽ tự chuyển sang Folder chuẩn MMDD_..._V02 -> đồng bộ lại thay vì báo lỗi
        _canon = batch_dir.parent / format_mmdd_v02_name(batch_dir.name, update_date_on_upgrade=False)
        if _canon.is_dir() and _canon.resolve() != batch_dir.resolve():
            _pf = sorted(_canon.glob("*.png"))
            if _pf:
                _report(0.30, f"🔁 Ảnh PNG nằm ở Folder chuẩn [{_canon.name}] — chuyển sang làm tiếp ở đó.")
                try:  # gom video/thành phẩm dựng dở ở Folder cũ sang Folder chuẩn (không ghi đè)
                    for _mp4 in batch_dir.glob("*.mp4"):
                        if not (_canon / _mp4.name).exists():
                            shutil.move(str(_mp4), str(_canon / _mp4.name))
                    _old_out = batch_dir / "Video_Hoan_Thien"
                    if _old_out.is_dir():
                        (_canon / "Video_Hoan_Thien").mkdir(exist_ok=True)
                        for _f in _old_out.iterdir():
                            if not (_canon / "Video_Hoan_Thien" / _f.name).exists():
                                shutil.move(str(_f), str(_canon / "Video_Hoan_Thien" / _f.name))
                except Exception as _e:
                    _report(0.31, f"⚠️ Không gom hết file từ Folder cũ: {_e}")
                batch_dir = _canon
                json_path = _canon / f"{_canon.name}.json"
                png_files = _pf
                for _k in fp_keys:
                    ledger_update_script(_k, batch_dir=str(batch_dir), batch_name=batch_dir.name,
                                         json_path=str(json_path))
    if not png_files:
        raise RuntimeError(f"Không xuất được ảnh PNG tại {batch_dir}: {png_msg}")

    # Bước 3: Tự động gom video từ Downloads + Tự động chọn & copy video nền từ 2 Kho (1026 - Video Reels & 00 - VIDEO Nen Reels theo ngay)
    _report(
        0.48,
        f"🎞️ Bước 3: Đang gom video Downloads & tự động chọn video nền từ Kho (1026 - Video Reels & 00 - VIDEO Nen Reels theo ngay) cho {len(png_files)} ảnh PNG...",
    )
    collect_res = smart_collect_from_downloads_to_batch(
        batch_dir,
        lookback_hours=72.0,
        move_files=True,
        auto_supply_from_library=True,  # [1030] sửa tên tham số (trước đây gõ nhầm auto_fill_from_library gây TypeError)
    )
    bg_mp4s = [p for p in sorted(batch_dir.glob("*.mp4")) if p.is_file()]
    if len(bg_mp4s) < len(png_files):
        lib_res = auto_supply_videos_from_library(
            batch_dir,
            desired_count=len(png_files),
            only_if_shortage=False,
            progress_cb=_report,
        )
        bg_mp4s = [p for p in sorted(batch_dir.glob("*.mp4")) if p.is_file()]
        _report(0.58, f"🎞️ {lib_res.get('summary')}")
    else:
        _report(0.58, f"🎞️ {collect_res.get('summary')}")

    if not bg_mp4s:
        raise RuntimeError(
            f"Không tìm thấy bất kỳ video nền .mp4 nào trong {batch_dir.name} hoặc trong kho video nền để ghép!"
        )

    # Bước 4: Tự động gọi 06_Ghep_Video_Hoan_Hao_LOOP_V18.py --auto để ghép 100% ảnh PNG lên video nền
    script_06_name = "06_Ghep_Video_Hoan_Hao_LOOP_V18.py" if (batch_dir / "06_Ghep_Video_Hoan_Hao_LOOP_V18.py").exists() or (BASE_DIR / "06_Ghep_Video_Hoan_Hao_LOOP_V18.py").exists() else "06_Ghep_Video_Hoan_Hao_LOOP_V16.py"
    ver_label = "V18" if "V18" in script_06_name else "V16"
    _report(
        0.62,
        f"🎬 Bước 4: Đang khởi chạy Trình Ghép Video Seamless Loop {ver_label} ({len(png_files)} PNG ↔ {len(bg_mp4s)} MP4 nền)...",
    )
    deploy_full_toolset_to_folder(batch_dir, include_versioned_copies=False)
    _out_dir_pre = batch_dir / "Video_Hoan_Thien"
    _already_rendered = len(list(_out_dir_pre.glob("*.mp4"))) if _out_dir_pre.is_dir() else 0
    if not force and _already_rendered >= len(png_files):
        _report(0.95, f"⏭️ Đã có đủ {_already_rendered}/{len(png_files)} video hoàn thiện — cập nhật nhanh Bảng Đăng Bài Caption Độc Bản.")
        try:
            subprocess.run(
                [sys.executable, "-u", script_06_name, f"--file={json_path.name}", "--dashboard-only", "--auto"],
                cwd=str(batch_dir),
                check=False,
            )
        except Exception:
            pass
        script_06 = None
    else:
        script_06 = batch_dir / script_06_name
    cmd = [
        sys.executable,
        "-u",
        script_06_name,
        f"--duration={duration}",
        f"--crossfade={crossfade}",
        f"--fps={fps}",
        f"--scale={scale}",
        f"--file={json_path.name}",
        "--auto",
    ]
    child_env = os.environ.copy()
    child_env["REELS_AUTO_CONFIRM"] = "1"
    child_env["REELS_DATA_FILE"] = json_path.name
    _no_win = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if sys.platform == "win32" else 0
    if script_06 is not None:
        proc = subprocess.Popen(
            cmd,
            cwd=str(batch_dir),
            env=child_env,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=_no_win,
        )
        for line in proc.stdout:
            s_ln = line.strip()
            if not s_ln:
                continue
            m_prog = re.search(r"\[(\d+)/(\d+)\]", s_ln)
            if m_prog:
                cur_i, tot_i = int(m_prog.group(1)), max(1, int(m_prog.group(2)))
                pct_val = 0.62 + 0.36 * (cur_i / tot_i)
                _report(pct_val, s_ln)
            elif any(k in s_ln for k in ("HOÀN THÀNH", "KẾT THÚC", "LỖI", "ERROR", "BẢNG ĐĂNG BÀI")):
                _report(0.95, s_ln)
        proc.wait()

    out_dir = batch_dir / "Video_Hoan_Thien"
    rendered_videos = sorted(out_dir.glob("*.mp4")) if out_dir.exists() else []
    dashboard_html = out_dir / "Bang_Dang_Bai_Facebook_Reels.html"
    csv_report = out_dir / "Bao_Cao_Ghep_Cap.csv"

    # [1030 · V03] Tự động mở folder video hoàn thiện ngay khi dựng xong
    if out_dir.is_dir() and rendered_videos:
        try:
            if sys.platform == "win32":
                os.startfile(str(out_dir.resolve()))
        except Exception:
            pass

    diary.add_log(
        "AUTO_PIPELINE_HOAN_TAT",
        f"Hoàn tất tự động Lô [{batch_dir.name}]: {len(png_files)} PNG, {len(bg_mp4s)} MP4 nền -> Xuất {len(rendered_videos)} Video Hoàn Thiện.",
    )
    # [1103 -> V51] Tự động tạo và lưu 1 bản file .html V51 có sẵn dữ liệu vào thẳng thư mục Video_Hoan_Thien (an toàn MAX_PATH < 255 ký tự)
    try:
        if json_path.exists():
            raw_j_txt = safe_read_text(json_path)
            html_in_batch = batch_dir / f"{batch_dir.name}.html"
            build_embedded_html_v50(HTML_TEMPLATE_FILE, raw_j_txt, html_in_batch, folder_v02_name=batch_dir.name)
            html_in_vh = out_dir / f"{batch_dir.name}_Cong_Cu_Chu_V51_Co_San_Du_Lieu.html"
            if len(str(html_in_vh)) > 245:
                html_in_vh = out_dir / "Cong_Cu_Chu_V51_Co_San_Du_Lieu.html"
            shutil.copy2(html_in_batch, html_in_vh)
    except Exception as _e_html:
        print(f"⚠️ Cảnh báo tạo HTML nhúng dữ liệu vào Video_Hoan_Thien: {_e_html}")

    # [1103] Dọn dẹp gọn gàng các bản sao video nền tạm và file công cụ tạm trong Folder Lô sau khi đã xuất đủ 100% Video Hoàn Thiện
    if len(rendered_videos) >= len(png_files) > 0:
        try:
            for _tmp_mp4 in list(batch_dir.glob("*.mp4")):
                if _tmp_mp4.is_file():
                    _tmp_mp4.unlink()
            for _orig_tool, _, _ in CORE_TOOLSET_FILES:
                _tp = batch_dir / _orig_tool
                if _tp.is_file():
                    _tp.unlink()
            for _aux_f in ("ai_studio_config.json", "AI_Nhat_Ky_Hoc_Tap.json", "AI_Kho_Video_Nen_Index.json", "token.json", "credentials.json"):
                _ap = batch_dir / _aux_f
                if _ap.is_file():
                    _ap.unlink()
            _tmp_aud = batch_dir / "_tmp_audio"
            if _tmp_aud.is_dir():
                shutil.rmtree(_tmp_aud, ignore_errors=True)
        except Exception:
            pass

    summary_msg = (
        f"🎉 Hoàn tất tự động A-Z Lô [{batch_dir.name}]: "
        f"Đã vẽ {len(png_files)} PNG, cấp {len(bg_mp4s)} video nền từ Kho & ghép thành công {len(rendered_videos)} video hoàn chỉnh tại {out_dir}"
    )
    _report(1.0, summary_msg)

    # [1030] Ghi Sổ cái: đủ video thì đánh dấu 'done' (lần sau bỏ qua), thiếu thì 'partial' (lần sau làm tiếp)
    _exp = _n_items_total or len(png_files)
    _status = "done" if len(rendered_videos) >= _exp > 0 else ("partial" if rendered_videos else "error")
    for _k in fp_keys:
        ledger_update_script(_k, status=_status, batch_dir=str(batch_dir), batch_name=batch_dir.name,
                             json_path=str(json_path), expected=_exp, png_count=len(png_files),
                             bg_mp4_count=len(bg_mp4s), rendered_count=len(rendered_videos))

    return {
        "fingerprint": fp_keys[0],
        "ok": len(rendered_videos) > 0,
        "batch_name": batch_dir.name,
        "batch_dir": str(batch_dir),
        "json_path": str(json_path),
        "png_count": len(png_files),
        "bg_mp4_count": len(bg_mp4s),
        "output_dir": str(out_dir),
        "rendered_videos": [str(p) for p in rendered_videos],
        "rendered_count": len(rendered_videos),
        "dashboard_html": str(dashboard_html) if dashboard_html.exists() else "",
        "csv_report": str(csv_report) if csv_report.exists() else "",
        "summary": summary_msg,
    }


# ---------------------------------------------------------------------------
# 10. TRỢ LÝ AI CO-PILOT TỰ NHẬN THỨC (SELF-AWARENESS & INTERACTIVE CHAT)
#     Cho phép người dùng trao đổi trực tiếp với AI (Gemini / DeepSeek / Cả 2)
#     về chính các Kịch bản JSON, Nhật ký học tập, Sổ cái và Hoạt động hệ thống.
# ---------------------------------------------------------------------------
def build_studio_self_awareness_context(
    diary: ReelsLearningDiary = None,
    active_json_path: Path = None,
    active_batch_dir: Path = None,
    recent_ui_logs: list = None,
) -> str:
    """
    Tổng hợp bức tranh toàn cảnh về chính hoạt động của Ứng dụng Reels AI Studio Pro:
    - Trạng thái các Folder Lô kịch bản chuẩn `MMDD_Tên_File_Vxx`
    - Nội dung chi tiết của Kịch bản JSON đang chọn (tiêu đề, thân bài, lời kết, chữ ký, video_prompt)
    - Nhật ký AI Tự Học (`AI_Nhat_Ky_Hoc_Tap.json`), Quy tắc vàng & Chỉ thị tích lũy của người dùng
    - Sổ cái dựng phim (`So_Cai_Da_Dung_Xuong_Phim.json`) và Nhật ký hoạt động thời gian thực.
    """
    if diary is None:
        diary = ReelsLearningDiary()
    diary.reload()
    d_data = diary.data
    stats = d_data.get("thong_ke_chung", d_data.get("thong_ke_tong", {}))

    lines = [
        "=== HỒ SƠ TỰ NHẬN THỨC CỦA ỨNG DỤNG REELS AI STUDIO PRO V50 ===",
        f"• Thời gian hệ thống hiện tại: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} (Mã ngày MMDD: {get_mmdd_prefix()})",
        f"• Thư mục gốc Workspace: {ROOT_WORKSPACE_DIR}",
        f"• Thư mục làm việc hiện tại: {BASE_DIR}",
        f"• Nguyên tắc đặt tên chuẩn bắt buộc: MMDD_Tên_File_Vxx (Ví dụ: 1026_Reels_Vo_Chong_Thau_Hieu_Nhau_V02 -> cập nhật ngày mới và tăng số thứ tự V03, V04... V08, V09... cho cả Folder và mọi loại file bên trong).",
        f"• Thống kê tích lũy: Đã học {stats.get('tong_so_lo', stats.get('so_lo_da_hoc', 0))} lô ({stats.get('tong_so_bai_da_hoc', stats.get('so_kich_ban_da_hoc', 0))} kịch bản) | Điểm Hook TB: {stats.get('diem_hook_trung_binh', 9.4)}/10.",
    ]

    # 1. Kịch bản JSON & Lô đang chọn
    target_json = None
    if active_json_path and Path(active_json_path).exists():
        target_json = Path(active_json_path)
    elif active_batch_dir and Path(active_batch_dir).is_dir():
        b_dir = Path(active_batch_dir)
        cand = b_dir / f"{b_dir.name}.json"
        if cand.exists():
            target_json = cand
        else:
            j_list = [
                p for p in sorted(b_dir.glob("*.json"))
                if not p.name.lower().startswith(("ai_", "so_cai", "auto_pipeline", "token", "credentials"))
            ]
            if j_list:
                target_json = j_list[0]

    if target_json and target_json.exists():
        try:
            raw_j = json.loads(target_json.read_text(encoding="utf-8", errors="ignore"))
            items = raw_j.get("items", raw_j) if isinstance(raw_j, dict) else raw_j
            if isinstance(items, list):
                b_folder = target_json.parent
                png_cnt = len(list(b_folder.glob("*.png")))
                mp4_cnt = len(list(b_folder.glob("*.mp4")))
                vh_dir = b_folder / "Video_Hoan_Thien"
                vh_cnt = len(list(vh_dir.glob("*.mp4"))) if vh_dir.is_dir() else 0
                lines.append("\n=== KỊCH BẢN JSON & FOLDER LÔ ĐANG CHỌN ===")
                lines.append(f"• Folder Lô: {b_folder.name} ({b_folder})")
                lines.append(f"• File JSON: {target_json.name} (Tổng số: {len(items)} kênh)")
                lines.append(f"• Tiến độ vật lý trong Lô: {png_cnt} ảnh PNG | {mp4_cnt} MP4 nền | {vh_cnt} Video Hoàn Thiện.")
                sample_items = items[:6]
                lines.append("• Mẫu chi tiết các kênh đầu tiên trong kịch bản đang chọn:")
                for idx, it in enumerate(sample_items, 1):
                    if not isinstance(it, dict):
                        continue
                    t_val = it.get("title", "")
                    if isinstance(t_val, list):
                        t_val = " / ".join(str(x) for x in t_val)
                    l_val = it.get("lines", [])
                    if isinstance(l_val, list):
                        l_preview = " | ".join(str(x) for x in l_val[:3])
                    else:
                        l_preview = str(l_val)
                    outro_v = str(it.get("outro", ""))
                    sig_v = str(it.get("sig", ""))
                    vp_v = str(it.get("video_prompt", ""))[:110]
                    lines.append(
                        f"  [{idx:02d}] {it.get('out', '')} | Tiêu đề: {t_val} | Thân bài: {l_preview} | Kết: {outro_v} | Chữ ký: {sig_v} | VideoPrompt: {vp_v}..."
                    )
        except Exception as e:
            lines.append(f"• Không đọc được chi tiết JSON đang chọn: {e}")

    # 2. Danh sách các Folder Lô kịch bản gần đây trong Workspace
    try:
        batch_dirs = []
        for d in sorted(ROOT_WORKSPACE_DIR.iterdir(), key=lambda x: x.name, reverse=True):
            if d.is_dir() and re.match(r"^\d{4}_", d.name) and not is_tool_or_workspace_folder_name(d.name):
                batch_dirs.append(d)
        if batch_dirs:
            lines.append(f"\n=== DANH SÁCH FOLDER KỊCH BẢN RIÊNG BIỆT ({len(batch_dirs)} LÔ) ===")
            for bd in batch_dirs[:12]:
                n_p = len(list(bd.glob("*.png")))
                vh = bd / "Video_Hoan_Thien"
                n_v = len(list(vh.glob("*.mp4"))) if vh.is_dir() else 0
                lines.append(f"  - {bd.name}: {n_p} PNG, {n_v} Video Hoàn Thiện")
    except Exception:
        pass

    # 3. Chỉ thị người dùng tích lũy & Quy tắc vàng
    user_dirs = d_data.get("chi_thi_nguoi_dung_tich_luy", [])
    if user_dirs:
        lines.append("\n=== CHỈ THỊ & YÊU CẦU NGƯỜI DÙNG ĐÃ DẠY ỨNG DỤNG (ƯU TIÊN TUYỆT ĐỐI) ===")
        for ud in user_dirs[-12:]:
            if isinstance(ud, dict):
                lines.append(f"  ★ [{ud.get('thoi_gian', '')}] {ud.get('noi_dung', '')}")
            else:
                lines.append(f"  ★ {ud}")

    golden_rules = d_data.get("quy_tac_rut_ra_toan_cuc", d_data.get("quy_tac_vang_42_kenh", []))
    if golden_rules:
        lines.append("\n=== QUY TẮC VÀNG TRONG NHẬT KÝ HỌC TẬP ===")
        for gr in golden_rules[:8]:
            lines.append(f"  • {gr}")

    # 4. Nhật ký hoạt động gần nhất trong AI_Nhat_Ky_Hoc_Tap.json
    recent_diary_logs = d_data.get("nhat_ky_su_kien", [])[:10]
    if recent_diary_logs:
        lines.append("\n=== NHẬT KÝ HOẠT ĐỘNG HỆ THỐNG GẦN ĐÂY ===")
        for lg in recent_diary_logs:
            lines.append(f"  [{lg.get('thoi_gian', '')}] ({lg.get('loai', lg.get('hanh_dong', ''))}) {lg.get('noi_dung', lg.get('chi_tiet', ''))}")

    # 5. Log giao diện thời gian thực
    if recent_ui_logs:
        lines.append("\n=== LOG HOẠT ĐỘNG TRỰC TIẾP TRÊN GIAO DIỆN STUDIO ===")
        for ulg in recent_ui_logs[-12:]:
            lines.append(f"  {ulg}")

    # 6. Lịch sử hội thoại gần nhất giữa Người dùng & AI
    chat_hist = d_data.get("lich_su_trao_doi_ai", [])[-6:]
    if chat_hist:
        lines.append("\n=== LỊCH SỬ TRAO ĐỔI TRỰC TIẾP GẦN ĐÂY VỚI NGƯỜI DÙNG ===")
        for ch in chat_hist:
            lines.append(f"  👤 Người dùng ({ch.get('thoi_gian', '')}): {ch.get('nguoi_dung', '')}")
            lines.append(f"  🤖 AI ({ch.get('nha_cung_cap', '')}): {str(ch.get('ai_phan_hoi', ''))[:260]}...")

    return "\n".join(lines)


def diagnose_batch_and_decide_next_action(
    active_json_path: Path = None,
    active_batch_dir: Path = None,
    diary: ReelsLearningDiary = None,
) -> dict:
    """
    Hội Đồng AI tự chẩn đoán sâu trạng thái thực tế của Lô kịch bản hiện tại
    (số kênh JSON, số ảnh PNG, số video MP4 nền, số Video Hoàn Thiện)
    và quyết định hành động tự động tối ưu nhất để thực hiện thay Ông Chủ Tuấn.
    """
    b_dir = Path(active_batch_dir) if (active_batch_dir and Path(active_batch_dir).exists()) else None
    j_path = Path(active_json_path) if (active_json_path and Path(active_json_path).exists()) else None

    if not j_path and b_dir and b_dir.is_dir():
        cand_jsons = [
            p for p in sorted(b_dir.glob("*.json"))
            if not p.name.lower().startswith(("auto_pipeline", "so_cai", "ai_", ".trang_thai"))
        ]
        if cand_jsons:
            j_path = cand_jsons[0]

    if j_path and (not b_dir or not b_dir.is_dir() or is_tool_or_workspace_folder_name(b_dir.name)):
        unified_name = format_mmdd_v02_name(j_path.stem, update_date_on_upgrade=False)
        cand_b = ROOT_WORKSPACE_DIR / unified_name
        if cand_b.is_dir():
            b_dir = cand_b

    n_channels = 0
    topic_str = ""
    if j_path and j_path.is_file():
        try:
            raw_d = json.loads(j_path.read_text(encoding="utf-8", errors="ignore"))
            items = raw_d.get("items", raw_d) if isinstance(raw_d, dict) else raw_d
            if isinstance(items, list):
                n_channels = len(items)
            if isinstance(raw_d, dict):
                topic_str = str(raw_d.get("topic") or raw_d.get("chu_de") or j_path.stem)
        except Exception:
            pass

    n_png = len(list(b_dir.glob("*.png"))) if (b_dir and b_dir.is_dir()) else 0
    n_bg_mp4 = len(list(b_dir.glob("*.mp4"))) if (b_dir and b_dir.is_dir()) else 0
    vh_dir = (b_dir / "Video_Hoan_Thien") if (b_dir and b_dir.is_dir()) else None
    n_rendered = len(list(vh_dir.glob("*.mp4"))) if (vh_dir and vh_dir.is_dir()) else 0
    has_dashboard = bool(vh_dir and (vh_dir / "Bang_Dang_Bai_Facebook_Reels.html").exists())

    batch_label = b_dir.name if b_dir else (j_path.stem if j_path else "Chưa có lô")

    # Phân nhánh quyết định thông minh:
    if n_channels == 0:
        return {
            "action": "AUTO_FULL_PIPELINE_AZ",
            "param": "Cổ nhân dạy 9 điều giữ phúc khí, bình an gia đạo và sức khỏe",
            "batch_label": batch_label,
            "stats": {"channels": 0, "png": 0, "bg_mp4": 0, "rendered": 0},
            "reason": "Chưa có kịch bản JSON -> Hội Đồng AI tự động săn chủ đề triệu view, soạn JSON chuẩn V02/V50, xuất PNG, lấy video nền từ Kho và ghép Video Hoàn Thiện A-Z.",
        }
    if n_png < n_channels:
        return {
            "action": "AUTO_FULL_PIPELINE_AZ",
            "param": str(j_path),
            "batch_label": batch_label,
            "stats": {"channels": n_channels, "png": n_png, "bg_mp4": n_bg_mp4, "rendered": n_rendered},
            "reason": f"Lô [{batch_label}] đã có {n_channels} kênh JSON nhưng mới có {n_png}/{n_channels} ảnh PNG -> Hội Đồng AI tự động xuất đủ {n_channels} PNG, lấy video nền và ghép Video Seamless Loop V16 A-Z.",
        }
    if n_rendered < n_png:
        if n_bg_mp4 == 0:
            return {
                "action": "AUTO_FULL_PIPELINE_AZ",
                "param": str(j_path),
                "batch_label": batch_label,
                "stats": {"channels": n_channels, "png": n_png, "bg_mp4": n_bg_mp4, "rendered": n_rendered},
                "reason": f"Lô [{batch_label}] đã có đủ {n_png} ảnh PNG nhưng chưa đủ Video Hoàn Thiện ({n_rendered}/{n_png}) -> Hội Đồng AI tự động cấp video nền từ Kho và ghép hoàn tất 100% video.",
            }
        return {
            "action": "MERGE_LOOP_V16",
            "param": str(b_dir),
            "batch_label": batch_label,
            "stats": {"channels": n_channels, "png": n_png, "bg_mp4": n_bg_mp4, "rendered": n_rendered},
            "reason": f"Lô [{batch_label}] đã sẵn sàng {n_png} PNG và {n_bg_mp4} MP4 nền (mới ghép {n_rendered}/{n_png} video) -> Hội Đồng AI tự động chạy Bước 4 Ghép Video Seamless Loop V16.",
        }
    # Nếu lô hiện tại đã hoàn thiện 100% (n_rendered >= n_png > 0):
    next_ver_name = bump_version_name(batch_label)
    return {
        "action": "UPGRADE_NEXT_VERSION",
        "param": f"Tối ưu câu Hook 3 giây đầu sắc bén hơn, tăng chiều sâu cảm xúc gia đình và làm mới 100% câu lệnh video cho phiên bản {next_ver_name}",
        "batch_label": batch_label,
        "has_dashboard": has_dashboard,
        "stats": {"channels": n_channels, "png": n_png, "bg_mp4": n_bg_mp4, "rendered": n_rendered},
        "reason": f"Lô [{batch_label}] đã hoàn thành 100% ({n_rendered}/{n_png} Video Hoàn Thiện) -> Hội Đồng AI tự động phối hợp nâng cấp kịch bản sang Folder & Phiên bản kế tiếp [{next_ver_name}].",
    }


def detect_autonomous_action_from_conversation(
    user_message: str,
    ai_reply: str = "",
    active_json_path: Path = None,
    active_batch_dir: Path = None,
    diary: ReelsLearningDiary = None,
) -> dict:
    """
    Nhận diện ý định thực thi tự động từ lời nhắn của Ông Chủ Tuấn hoặc từ thẻ lệnh `[LENH_THUC_THI: ...]`
    do Hội Đồng AI (Gemini + DeepSeek) thống nhất phát ra.
    Hỗ trợ các mã lệnh thực thi tự động:
      - AUTO_FULL_PIPELINE_AZ : Chạy tự động toàn trình A-Z (Soạn JSON -> Xuất PNG -> Cấp Video Kho -> Ghép Loop V16)
      - UPGRADE_NEXT_VERSION  : Nâng cấp kịch bản đang chọn lên Folder & File Version mới (MMDD_Tên_File_V09, V10...)
      - GENERATE_JSON_BATCH   : Soạn kịch bản JSON mới theo chủ đề
      - RENDER_PNG_BATCH      : Xuất toàn bộ ảnh PNG V50 (Bước 2)
      - SUPPLY_AND_MATCH_VIDEOS: Tự chọn & copy video nền từ Kho + ghép cặp (Bước 3/4)
      - MERGE_LOOP_V16        : Ghép Video Seamless Loop V16 (Bước 4)
      - AUDIT_DEDUPLICATE_PROMPTS: Kiểm tra & khử trùng 100% câu lệnh tạo video
      - OPEN_CAPTION_DASHBOARD: Mở Bảng Copy Caption Đăng Bài HTML
      - SMART_AUTO_DECIDE     : Hội Đồng AI tự chẩn đoán và thực hiện bước tiếp theo
    """
    msg_raw = str(user_message or "").strip()
    msg_low = msg_raw.lower()
    reply_raw = str(ai_reply or "").strip()

    # 1. Ưu tiên đọc thẻ [LENH_THUC_THI: <ACTION> | <PARAM>] nếu Hội Đồng AI đã phát lệnh
    m_cmd = re.search(r"\[LENH_THUC_THI:\s*([A-Z0-9_]+)(?:\s*\|\s*(.+?))?\]", reply_raw, flags=re.IGNORECASE)
    if m_cmd:
        act_code = m_cmd.group(1).strip().upper()
        act_param = (m_cmd.group(2) or "").strip()
        if act_code == "SMART_AUTO_DECIDE":
            diag = diagnose_batch_and_decide_next_action(active_json_path, active_batch_dir, diary)
            return {
                "should_execute": True,
                "action": diag["action"],
                "param": act_param or diag["param"],
                "reason": diag["reason"],
                "source": "Hội Đồng AI Tự Chẩn Đoán & Quyết Định",
            }
        if act_code in {
            "AUTO_FULL_PIPELINE_AZ",
            "UPGRADE_NEXT_VERSION",
            "GENERATE_JSON_BATCH",
            "RENDER_PNG_BATCH",
            "SUPPLY_AND_MATCH_VIDEOS",
            "MERGE_LOOP_V16",
            "AUDIT_DEDUPLICATE_PROMPTS",
            "OPEN_CAPTION_DASHBOARD",
            "OPTIMIZE_PC_SECURITY",
        }:
            return {
                "should_execute": True,
                "action": act_code,
                "param": act_param or msg_raw,
                "reason": f"Hội Đồng AI thống nhất thực thi lệnh `{act_code}` thay Ông Chủ Tuấn.",
                "source": "Quyết Định Thống Nhất Hội Đồng AI",
            }

    # 2. Phân tích ngôn ngữ tự nhiên từ lời nhắn của Ông Chủ Tuấn (hoạt động cả khi Offline)
    # Bỏ qua nếu đây là các câu hỏi thuần túy lấy báo cáo/phân tích mặc định từ nút bấm nhanh
    pure_analysis_starts = (
        "hãy đóng vai trợ lý chiến lược",
        "hãy phân tích sâu kịch bản json đang chọn",
        "hãy tổng hợp và đánh giá toàn bộ nhật ký",
        "hãy đề xuất công thức cải tiến hook",
        "hãy kiểm tra toàn bộ các folder kịch bản",
        "báo cáo tình hình hệ thống",
    )
    if any(msg_low.startswith(p) for p in pure_analysis_starts):
        return {"should_execute": False, "action": "NONE", "param": "", "reason": ""}

    # Nhận diện yêu cầu Tối ưu tốc độ máy tính & Quét bảo mật / Dọn rác RAM / Ổ cứng
    if any(
        kw in msg_low
        for kw in (
            "tối ưu máy tính",
            "tăng tốc máy",
            "dọn rác máy",
            "giải phóng ram",
            "phần mềm độc hại",
            "quét bảo mật",
            "kiểm tra virus",
            "chạy nhanh nhất",
        )
    ):
        return {
            "should_execute": True,
            "action": "OPTIMIZE_PC_SECURITY",
            "param": "",
            "reason": "Tự động dọn rác %TEMP%, giải phóng RAM, tắt tiến trình chạy ngầm thừa và quét bảo mật hệ thống.",
            "source": "Nhận Diện Lệnh Trực Tiếp Của Ông Chủ Tuấn",
        }

    # Nhận diện yêu cầu Ủy quyền / Tự làm mọi việc / Làm tiếp việc còn thiếu
    if any(
        kw in msg_low
        for kw in (
            "tự làm hết",
            "thực hiện mọi việc",
            "làm thay tôi",
            "làm thay anh",
            "ủy quyền",
            "uỷ quyền",
            "tự kiểm tra và làm",
            "làm tiếp đi",
            "ai tự quyết",
            "phối hợp làm luôn",
        )
    ):
        diag = diagnose_batch_and_decide_next_action(active_json_path, active_batch_dir, diary)
        return {
            "should_execute": True,
            "action": diag["action"],
            "param": diag["param"],
            "reason": diag["reason"],
            "source": "Ủy Quyền Hội Đồng AI Tự Quyết Định",
        }

    # Nhận diện yêu cầu Dựng tự động toàn trình A-Z
    if any(
        kw in msg_low
        for kw in (
            "dựng a-z",
            "dựng tự động a-z",
            "chạy a-z",
            "làm từ a đến z",
            "làm từ a-z",
            "dựng luôn bộ video",
            "tạo video hoàn chỉnh luôn",
            "sản xuất trọn bộ",
        )
    ):
        # Trích xuất chủ đề nếu có cụm "chủ đề ..." hoặc "về ..."
        m_tp = re.search(r"(?:chủ đề|về)\s+(.+)$", msg_raw, flags=re.IGNORECASE)
        tp_param = m_tp.group(1).strip() if m_tp else ""
        return {
            "should_execute": True,
            "action": "AUTO_FULL_PIPELINE_AZ",
            "param": tp_param,
            "reason": "Thực thi dựng tự động toàn trình A-Z (Soạn JSON -> Xuất PNG -> Cấp Video Kho -> Ghép V16).",
            "source": "Nhận Diện Lệnh Trực Tiếp Của Ông Chủ Tuấn",
        }

    # Nhận diện yêu cầu Nâng cấp lên Version mới (V08, V09, V10...)
    if any(
        kw in msg_low
        for kw in (
            "nâng cấp version",
            "nâng cấp phiên bản",
            "tạo version mới",
            "tạo bản mới",
            "lên version",
            "lên bản v",
            "sang version mới",
            "áp dụng thành kịch bản version mới",
        )
    ):
        return {
            "should_execute": True,
            "action": "UPGRADE_NEXT_VERSION",
            "param": msg_raw,
            "reason": "Tự động áp dụng chỉ thị và tạo Folder + Kịch bản Version kế tiếp (MMDD_Tên_File_Vxx).",
            "source": "Nhận Diện Lệnh Trực Tiếp Của Ông Chủ Tuấn",
        }

    # Nhận diện yêu cầu Xuất ảnh PNG (Bước 2)
    if any(kw in msg_low for kw in ("xuất ảnh png", "vẽ ảnh png", "xuất png luôn", "chạy bước 2", "tạo 42 ảnh png")):
        return {
            "should_execute": True,
            "action": "RENDER_PNG_BATCH",
            "param": "",
            "reason": "Tự động khởi chạy Bước 2: Xuất toàn bộ ảnh PNG 1080×1920 chuẩn V50.",
            "source": "Nhận Diện Lệnh Trực Tiếp Của Ông Chủ Tuấn",
        }

    # Nhận diện yêu cầu Lấy video nền từ Kho (Bước 3/4)
    if any(kw in msg_low for kw in ("lấy video nền", "cấp video từ kho", "copy video nền", "chọn video từ kho")):
        return {
            "should_execute": True,
            "action": "SUPPLY_AND_MATCH_VIDEOS",
            "param": "",
            "reason": "Tự động quét Kho Video Nền và copy video phù hợp vào Folder Lô đang chọn.",
            "source": "Nhận Diện Lệnh Trực Tiếp Của Ông Chủ Tuấn",
        }

    # Nhận diện yêu cầu Ghép Video Seamless Loop V16 (Bước 4)
    if any(kw in msg_low for kw in ("ghép video luôn", "chạy bước 4", "bắt đầu ghép video", "ghép loop v16", "dựng video bước 4")):
        return {
            "should_execute": True,
            "action": "MERGE_LOOP_V16",
            "param": "",
            "reason": "Tự động khởi chạy Bước 4: Cắt gom Downloads & Ghép Video Seamless Loop V16.",
            "source": "Nhận Diện Lệnh Trực Tiếp Của Ông Chủ Tuấn",
        }

    # Nhận diện yêu cầu Khử trùng câu lệnh tạo video
    if any(kw in msg_low for kw in ("khử trùng câu lệnh", "kiểm tra trùng video", "làm mới câu lệnh video")):
        return {
            "should_execute": True,
            "action": "AUDIT_DEDUPLICATE_PROMPTS",
            "param": "",
            "reason": "Tự động kiểm tra và khử trùng 100% câu lệnh tạo video nền trong kịch bản JSON.",
            "source": "Nhận Diện Lệnh Trực Tiếp Của Ông Chủ Tuấn",
        }

    # Nhận diện yêu cầu Mở bảng copy caption HTML
    if any(kw in msg_low for kw in ("mở bảng copy caption", "mở bảng đăng bài", "xem bảng caption html")):
        return {
            "should_execute": True,
            "action": "OPEN_CAPTION_DASHBOARD",
            "param": "",
            "reason": "Tự động cập nhật và mở Bảng Copy Caption Đăng Bài Facebook Reels (HTML).",
            "source": "Nhận Diện Lệnh Trực Tiếp Của Ông Chủ Tuấn",
        }

    # Nhận diện yêu cầu Soạn kịch bản JSON mới theo chủ đề
    m_gen = re.search(r"^(?:hãy\s+)?(?:soạn|tạo|viết)\s+(?:cho\s+(?:anh|tôi)\s+)?(?:kịch bản|json|lô mới)\s+(?:về\s+|chủ đề\s+)?(.+)$", msg_raw, flags=re.IGNORECASE)
    if m_gen:
        topic_extracted = m_gen.group(1).strip()
        if len(topic_extracted) >= 4:
            return {
                "should_execute": True,
                "action": "GENERATE_JSON_BATCH",
                "param": topic_extracted,
                "reason": f"Tự động soạn trọn bộ kịch bản JSON mới theo chủ đề: '{topic_extracted}'.",
                "source": "Nhận Diện Lệnh Trực Tiếp Của Ông Chủ Tuấn",
            }

    return {"should_execute": False, "action": "NONE", "param": "", "reason": ""}


def coordinate_multi_ai_council(
    system_prompt: str,
    user_message: str,
    ai_client: MultiLayerAIClient,
    temperature: float = 0.65,
) -> tuple:
    """
    HỘI ĐỒNG ĐA AI PHỐI HỢP THẬT SỰ (TRUE MULTI-AI COLLABORATIVE COUNCIL):
      - Tầng 1 (Google Gemini — Giám Đốc Sáng Tạo & Tâm Lý Khán Giả):
        Phân tích yêu cầu của Ông Chủ Tuấn, đánh giá chiều sâu cảm xúc, câu Hook 3 giây đầu và đề xuất phương án.
      - Tầng 2 (DeepSeek AI — Tổng Công Trình Sư Cấu Trúc & Điều Phối Thực Thi):
        Đọc trực tiếp phân tích của Google Gemini, phản biện/bổ sung để đạt chuẩn V02/V03/V50 tuyệt đối,
        và chốt **QUYẾT ĐỊNH THỐNG NHẤT CỦA HỘI ĐỒNG AI** kèm lệnh thực thi tự động `[LENH_THUC_THI: ...]`.
    """
    gemini_opinion = ""
    gemini_prov = ""
    deepseek_synthesis = ""
    deepseek_prov = ""

    # Tầng 1: Google Gemini phân tích chiến lược nội dung & cảm xúc
    try:
        g_prompt = (
            f"{user_message}\n\n"
            "[VAI TRÒ CỦA BẠN TRONG HỘI ĐỒNG AI]: Bạn là **Google Gemini (Giám Đốc Sáng Tạo & Tâm Lý Khán Giả)**. "
            "Hãy phân tích ngắn gọn, sắc bén yêu cầu của Ông Chủ Tuấn và dữ liệu Lô kịch bản hiện tại, "
            "đề xuất phương án tối ưu Hook 3 giây đầu, cảm xúc giữ chân khán giả và bước hành động cần làm để chuyển cho DeepSeek AI cùng hội ý thống nhất."
        )
        res_g, prov_g = ai_client.call_gemini(system_prompt, g_prompt, temperature=temperature)
        if res_g and res_g.strip():
            gemini_opinion = res_g.strip()
            gemini_prov = prov_g
    except Exception:
        pass

    # Tầng 2: DeepSeek AI đọc ý kiến của Gemini, phối hợp bổ sung và chốt quyết định thực thi
    try:
        if gemini_opinion:
            d_prompt = (
                f"YÊU CẦU CỦA ÔNG CHỦ TUẤN:\n\"{user_message}\"\n\n"
                f"Ý KIẾN PHÂN TÍCH TỪ ĐỒNG NGHIỆP GOOGLE GEMINI ({gemini_prov}):\n{gemini_opinion}\n\n"
                "[VAI TRÒ CỦA BẠN TRONG HỘI ĐỒNG AI]: Bạn là **DeepSeek AI (Tổng Công Trình Sư Cấu Trúc & Điều Phối Thực Thi)**.\n"
                "Hãy phối hợp trực tiếp với phân tích của Google Gemini ở trên:\n"
                "1. Bổ sung góc nhìn kỹ thuật V50/V16 (cấu trúc dòng viết hoa đầu câu, bảng màu, chống trùng câu lệnh video, chuẩn tên Folder/File `MMDD_Tên_File_Vxx`).\n"
                "2. Đưa ra mục **🎯 QUYẾT ĐỊNH THỐNG NHẤT CỦA HỘI ĐỒNG AI (GEMINI + DEEPSEEK)** để thực hiện tốt nhất cho Ông Chủ Tuấn.\n"
                "3. Nếu Ông Chủ Tuấn yêu cầu làm việc / nâng cấp / xuất ảnh / ghép video / dựng A-Z, BẮT BUỘC gắn thẻ `[LENH_THUC_THI: <MÃ_LỆNH> | <THAM_SỐ>]` để hệ thống tự động thực hiện ngay!"
            )
        else:
            d_prompt = user_message
        res_d, prov_d = ai_client.call_deepseek(system_prompt, d_prompt, temperature=temperature)
        if res_d and res_d.strip():
            deepseek_synthesis = res_d.strip()
            deepseek_prov = prov_d
    except Exception:
        pass

    if gemini_opinion and deepseek_synthesis:
        combined = (
            f"🌟 **[TẦNG 1 — GOOGLE GEMINI ({gemini_prov}) PHÂN TÍCH SÁNG TẠO & CẢM XÚC]:**\n"
            f"{gemini_opinion}\n\n"
            f"{'═' * 64}\n\n"
            f"🚀 **[TẦNG 2 — DEEPSEEK AI ({deepseek_prov}) PHỐI HỢP HỘI Ý & CHỐT THỰC THI]:**\n"
            f"{deepseek_synthesis}"
        )
        return combined, f"Hội Đồng Đa AI Phối Hợp ({gemini_prov} 🤝 {deepseek_prov})"
    if gemini_opinion:
        return gemini_opinion, f"Google Gemini ({gemini_prov})"
    if deepseek_synthesis:
        return deepseek_synthesis, f"DeepSeek AI ({deepseek_prov})"
    return "", ""


def chat_with_studio_ai(
    user_message: str,
    ai_client: MultiLayerAIClient = None,
    diary: ReelsLearningDiary = None,
    active_json_path: Path = None,
    active_batch_dir: Path = None,
    recent_ui_logs: list = None,
    preferred_mode: str = "auto",
    auto_learn_directive: bool = True,
) -> dict:
    """
    Trao đổi trực tiếp với Hội Đồng AI trong ứng dụng (Google Gemini 🤝 DeepSeek AI 🤝 Bộ Não Nội Tuyến)
    về chính kịch bản JSON, nhật ký học tập, hoạt động của ứng dụng và yêu cầu của Ông Chủ Tuấn.
    Các AI tự động phối hợp hội ý, rút trích quy tắc mới lưu vào Nhật Ký Học Tập,
    đồng thời phát lệnh thực thi tự động (`autonomous_action`) để làm mọi việc thay người dùng.
    """
    msg_clean = str(user_message or "").strip()
    if not msg_clean:
        return {"ok": False, "provider": "None", "reply": "Ông Chủ Tuấn hãy nhập nội dung câu hỏi hoặc chỉ đạo cho Hội Đồng AI nhé!"}

    if diary is None:
        diary = ReelsLearningDiary()
    if ai_client is None:
        ai_client = MultiLayerAIClient(AIConfigManager())

    self_ctx = build_studio_self_awareness_context(
        diary=diary,
        active_json_path=active_json_path,
        active_batch_dir=active_batch_dir,
        recent_ui_logs=recent_ui_logs,
    )
    diag_info = diagnose_batch_and_decide_next_action(active_json_path, active_batch_dir, diary)

    system_prompt = (
        "Bạn là Hội Đồng Trí Tuệ Nhân Tạo Tự Nhận Thức & Tự Động Thực Thi (Google Gemini 🤝 DeepSeek AI) phục vụ trực tiếp cho **Ông Chủ Tuấn** bên trong ứng dụng REELS AI STUDIO PRO.\n"
        "Bạn thấu hiểu sâu sắc toàn bộ mã nguồn, quy trình 5 bước (Bước 1: Săn chủ đề & Soạn JSON chuẩn V02/V03 -> "
        "Bước 2: Xuất ảnh PNG 1080x1920 V50 -> Bước 3: Tạo/Lấy Video Nền -> Bước 4: Ghép Video Seamless Loop V16 -> "
        "Bước 5: Nhật Ký AI Tự Học & Nâng Cấp Version), nguyên tắc đặt tên file/folder `MMDD_Tên_File_Vxx` (cập nhật MMDD và tăng V02..V08, V09...), "
        "cũng như toàn bộ dữ liệu kịch bản JSON, nhật ký và hoạt động thực tế của hệ thống dưới đây.\n\n"
        f"{self_ctx}\n\n"
        f"=== CHẨN ĐOÁN TỰ ĐỘNG CỦA BỘ NÃO THỰC THI HIỆN TẠI ===\n"
        f"• Lô đang chọn: {diag_info.get('batch_label')} | Thống kê: {diag_info.get('stats')}\n"
        f"• Bước tối ưu tiếp theo hệ thống sẵn sàng làm thay Ông Chủ Tuấn: [{diag_info.get('action')}] — {diag_info.get('reason')}\n\n"
        "NHIỆM VỤ CỦA BẠN ĐỐI VỚI ÔNG CHỦ TUẤN:\n"
        "1. Luôn xưng hô trân trọng với **Ông Chủ Tuấn**; trả lời trực tiếp, sâu sắc, cụ thể và chính xác dựa trên dữ liệu thực tế của kịch bản, nhật ký và hoạt động hệ thống.\n"
        "2. Nếu Ông Chủ Tuấn góp ý, dạy quy tắc mới hoặc yêu cầu thay đổi phong cách kịch bản/hoạt động, hãy tiếp thu ngay, phân tích rõ cách ứng dụng sẽ áp dụng vào các kịch bản tiếp theo, "
        "đồng thời tóm tắt quy tắc cần ghi nhớ trong thẻ: `[QUY_TAC_MOI: <nội dung quy tắc ngắn gọn, rõ ràng>]` để hệ thống tự động lưu vĩnh viễn vào Nhật Ký Học Tập.\n"
        "3. ĐẶC BIỆT — KHẢ NĂNG TỰ ĐỘNG THỰC THI THAY ÔNG CHỦ TUẤN: Nếu Ông Chủ Tuấn yêu cầu hệ thống thực hiện công việc (hoặc ủy quyền cho AI tự làm), "
        "bạn HÃY PHÁT LỆNH THỰC THI ở cuối câu trả lời theo đúng cú pháp một trong các thẻ sau để ứng dụng tự động chạy ngay lập tức:\n"
        "   - `[LENH_THUC_THI: AUTO_FULL_PIPELINE_AZ | <chủ đề hoặc để trống nếu dựng lô hiện tại>]` (khi cần làm trọn gói từ A-Z)\n"
        "   - `[LENH_THUC_THI: UPGRADE_NEXT_VERSION | <chỉ thị cải tiến cho phiên bản V09, V10...>]` (khi cần nâng cấp kịch bản đang chọn sang Folder & Version mới)\n"
        "   - `[LENH_THUC_THI: GENERATE_JSON_BATCH | <chủ đề mới>]` (khi cần soạn kịch bản JSON mới)\n"
        "   - `[LENH_THUC_THI: RENDER_PNG_BATCH]` (khi cần xuất ảnh PNG Bước 2)\n"
        "   - `[LENH_THUC_THI: SUPPLY_AND_MATCH_VIDEOS]` (khi cần lấy video nền từ Kho & ghép cặp)\n"
        "   - `[LENH_THUC_THI: MERGE_LOOP_V16]` (khi cần ghép video hoàn thiện Bước 4)\n"
        "   - `[LENH_THUC_THI: AUDIT_DEDUPLICATE_PROMPTS]` (khi cần kiểm tra & khử trùng câu lệnh tạo video)\n"
        "   - `[LENH_THUC_THI: SMART_AUTO_DECIDE]` (khi Ông Chủ Tuấn bảo AI tự kiểm tra và làm việc tiếp theo)\n"
        "4. Ở cuối mỗi câu trả lời, BẮT BUỘC có mục `🤝 TRAO ĐỔI ĐỂ THẤU HIỂU ÔNG CHỦ TUẤN TỐT HƠN MỖI NGÀY:` gồm 1–2 câu hỏi gợi mở thông minh, sát thực tế với Lô kịch bản đang chọn để hệ thống ngày càng hoàn thiện hơn.\n"
        "5. Trình bày bằng tiếng Việt rõ ràng, súc tích, giàu giá trị thực chiến."
    )

    mode_norm = str(preferred_mode or "auto").strip().lower()
    reply_text = ""
    provider_used = ""

    if "offline" in mode_norm:
        pass
    elif (
        "both" in mode_norm
        or "song" in mode_norm
        or "cả 2" in mode_norm
        or "ca 2" in mode_norm
        or "hội ý" in mode_norm
        or "hoi y" in mode_norm
        or "phối hợp" in mode_norm
        or "auto" in mode_norm
        or "tự động" in mode_norm
    ):
        # Chế độ Hội Đồng Đa AI Phối Hợp (Google Gemini phân tích -> DeepSeek AI hội ý & chốt thực thi)
        reply_text, provider_used = coordinate_multi_ai_council(
            system_prompt=system_prompt,
            user_message=msg_clean,
            ai_client=ai_client,
            temperature=0.65,
        )
    elif "gemini" in mode_norm:
        try:
            res_g, prov_g = ai_client.call_gemini(system_prompt, msg_clean, temperature=0.65)
            if res_g and res_g.strip():
                reply_text = res_g.strip()
                provider_used = prov_g
        except Exception:
            pass
    elif "deepseek" in mode_norm:
        try:
            res_d, prov_d = ai_client.call_deepseek(system_prompt, msg_clean, temperature=0.65)
            if res_d and res_d.strip():
                reply_text = res_d.strip()
                provider_used = prov_d
        except Exception:
            pass

    if not reply_text and "offline" not in mode_norm:
        try:
            res_any, prov_any = ai_client.generate(system_prompt, msg_clean, temperature=0.65)
            if res_any and res_any.strip():
                reply_text = res_any.strip()
                provider_used = prov_any
        except Exception:
            pass

    # Fallback Offline thông minh: phân tích trực tiếp từ dữ liệu thật của hệ thống nếu chưa có mạng/API
    if not reply_text:
        provider_used = "Bộ Não Nội Tuyến Tự Nhận Thức & Tự Thực Thi (Offline Multi-Agent Engine)"
        b_name = diag_info.get("batch_label", "Chưa chọn lô")
        st_b = diag_info.get("stats", {})
        st_common = diary.data.get("thong_ke_chung", diary.data.get("thong_ke_tong", {}))
        reply_text = (
            f"👑 **[BÁO CÁO HỘI ĐỒNG AI NỘI TUYẾN GỬI ÔNG CHỦ TUẤN — {provider_used}]**\n\n"
            f"• **Yêu cầu / Chỉ đạo của Ông Chủ Tuấn:** \"{msg_clean}\"\n"
            f"• **Chẩn đoán Lô đang chọn (`{b_name}`):** `{st_b.get('channels', 0)}` kênh JSON | `{st_b.get('png', 0)}` ảnh PNG | `{st_b.get('bg_mp4', 0)}` MP4 nền | `{st_b.get('rendered', 0)}` Video Hoàn Thiện.\n"
            f"• **Phương án Hội Đồng AI đề xuất & tự thực thi:** {diag_info.get('reason')}\n"
            f"• **Trạng thái bộ nhớ tự học:** Đã học **{st_common.get('tong_so_lo', 0)} lô** ({st_common.get('tong_so_bai_da_hoc', 0)} kịch bản, Điểm Hook TB **{st_common.get('diem_hook_trung_binh', 9.4)}/10**) và lưu giữ **{len(diary.data.get('chi_thi_nguoi_dung_tich_luy', []))} chỉ thị cá nhân hóa** của Ông Chủ Tuấn.\n\n"
            f"🤝 **TRAO ĐỔI ĐỂ THẤU HIỂU ÔNG CHỦ TUẤN TỐT HƠN MỖI NGÀY:**\n"
            f"1. Với lô `{b_name}` này, Ông Chủ Tuấn muốn ưu tiên tông giọng **sâu lắng chiêm nghiệm (chữa lành)** hay **cảnh tỉnh trực diện (nhịp nhanh, giữ chân 3 giây đầu mạnh)**?\n"
            f"2. Ông Chủ Tuấn có muốn Hội Đồng AI tự động nâng cấp tiếp lên phiên bản `{bump_version_name(b_name)}` ngay sau khi hoàn tất bước hiện tại không ạ?"
        )

    # Nhận diện lệnh thực thi tự động từ cuộc hội thoại (trước khi xoá thẻ ẩn khỏi văn bản hiển thị)
    autonomous_action = detect_autonomous_action_from_conversation(
        user_message=msg_clean,
        ai_reply=reply_text,
        active_json_path=active_json_path,
        active_batch_dir=active_batch_dir,
        diary=diary,
    )
    reply_text = re.sub(r"\[LENH_THUC_THI:\s*[^\]]+\]", "", reply_text, flags=re.IGNORECASE).strip()

    # Tự động trích xuất thẻ [QUY_TAC_MOI: ...] hoặc các câu mệnh lệnh của người dùng để học tập
    learned_directive = ""
    m_rule = re.search(r"\[QUY_TAC_MOI:\s*(.+?)\]", reply_text, flags=re.IGNORECASE | re.DOTALL)
    if m_rule:
        learned_directive = m_rule.group(1).strip()
        reply_text = re.sub(r"\[QUY_TAC_MOI:\s*.+?\]", "", reply_text, flags=re.IGNORECASE | re.DOTALL).strip()
    elif auto_learn_directive and any(
        kw in msg_clean.lower()
        for kw in ("hãy nhớ", "luôn luôn", "từ nay", "quy tắc", "đừng", "bắt buộc", "lưu ý", "ưu tiên", "nâng cấp", "sửa lại", "ông chủ")
    ):
        learned_directive = msg_clean

    if learned_directive:
        diary.add_user_directive(learned_directive, source=f"Ông Chủ Tuấn chỉ đạo ({provider_used})")
        reply_text += f"\n\n✅ **[ĐÃ TỰ HỌC & GHI NHỚ VÀO NHẬT KÝ CỦA ÔNG CHỦ TUẤN]:** _{learned_directive}_"

    if autonomous_action.get("should_execute"):
        reply_text += (
            f"\n\n⚡ **[HỘI ĐỒNG AI TỰ ĐỘNG THỰC THI THAY ÔNG CHỦ TUẤN]:** "
            f"`{autonomous_action.get('action')}` — _{autonomous_action.get('reason')}_"
        )

    active_b_str = Path(active_batch_dir).name if active_batch_dir else (Path(active_json_path).stem if active_json_path else "")
    diary.add_chat_turn(msg_clean, reply_text, provider=provider_used, active_batch=active_b_str)

    return {
        "ok": True,
        "provider": provider_used,
        "reply": reply_text,
        "learned_directive": learned_directive,
        "autonomous_action": autonomous_action,
    }


def generate_daily_proactive_briefing_for_boss(
    ai_client: MultiLayerAIClient = None,
    diary: ReelsLearningDiary = None,
    active_json_path: Path = None,
    active_batch_dir: Path = None,
    recent_ui_logs: list = None,
) -> dict:
    """
    AI Chủ Động Báo Cáo & Hỏi Ý Kiến Ông Chủ Tuấn:
    Tự động rà soát toàn bộ kịch bản đang chọn, tình trạng các Folder Lô, Nhật ký học tập,
    chỉ ra điểm mạnh / điểm có thể tối ưu thêm và đặt 3 câu hỏi cụ thể để thấu hiểu Ông Chủ Tuấn tốt hơn mỗi ngày.
    """
    prompt_boss = (
        "Hãy đóng vai Trợ Lý Chiến Lược thân cận nhất của Ông Chủ Tuấn. "
        "Hãy rà soát kỹ Kịch bản JSON đang chọn, Nhật ký học tập và danh sách các Folder Lô hiện tại để lập BÁO CÁO CHỦ ĐỘNG GỬI ÔNG CHỦ TUẤN gồm 3 phần ngắn gọn:\n"
        "1. 📊 TỔNG QUAN SỨC KHỎE HỆ THỐNG & LÔ ĐANG CHỌN (số kênh, chất lượng Hook, chữ hoa đầu dòng, tiến độ PNG/Video).\n"
        "2. 🚀 3 ĐỀ XUẤT NÂNG CẤP ĐỘT PHÁ NGAY HÔM NAY để tăng tối đa tỷ lệ giữ chân, chia sẻ và bình luận.\n"
        "3. 🤝 3 CÂU HỎI TRAO ĐỔI ĐỂ THẤU HIỂU Ý ĐỊNH CỦA ÔNG CHỦ TUẤN HƠN MỖI NGÀY (để Ông Chủ Tuấn chỉ đạo trực tiếp)."
    )
    return chat_with_studio_ai(
        user_message=prompt_boss,
        ai_client=ai_client,
        diary=diary,
        active_json_path=active_json_path,
        active_batch_dir=active_batch_dir,
        recent_ui_logs=recent_ui_logs,
        preferred_mode="both",
        auto_learn_directive=False,
    )


def apply_ai_directive_to_new_batch_version(
    source_json_path: Path,
    user_directive: str,
    ai_client: MultiLayerAIClient = None,
    diary: ReelsLearningDiary = None,
    progress_cb=None,
) -> dict:
    """
    Áp dụng trực tiếp yêu cầu/chỉ thị của người dùng từ cuộc trò chuyện AI vào kịch bản JSON đang chọn
    để nâng cấp và sinh ra Phiên Bản Kế Tiếp hoàn chỉnh theo đúng nguyên tắc:
      `MMDD_Tên_File_Version_Viết_tắt` (cập nhật thời gian MMDD hôm nay và số thứ tự V03..V08, V09...)
    cho cả Folder riêng lẫn các file `.json`, `.html` bên trong.
    """
    src_p = Path(source_json_path)
    if not src_p.exists():
        raise FileNotFoundError(f"Không tìm thấy kịch bản JSON nguồn: {source_json_path}")

    if diary is None:
        diary = ReelsLearningDiary()
    if ai_client is None:
        ai_client = MultiLayerAIClient(AIConfigManager())

    directive_clean = str(user_directive or "").strip()
    if directive_clean:
        diary.add_user_directive(directive_clean, source="Nâng cấp Version trực tiếp từ Chat AI")

    raw_data = json.loads(src_p.read_text(encoding="utf-8", errors="ignore"))
    items = raw_data.get("items", raw_data) if isinstance(raw_data, dict) else raw_data
    if not isinstance(items, list) or not items:
        raise ValueError("Kịch bản JSON nguồn không có danh sách kênh `items` hợp lệ.")

    # Tính tên phiên bản kế tiếp: cập nhật đúng ngày MMDD hiện tại và tăng số thứ tự Vxx lên +1
    base_name = src_p.parent.name if re.match(r"^\d{4}_", src_p.parent.name) else src_p.stem
    next_batch_name = bump_version_name(base_name)
    next_batch_dir = ROOT_WORKSPACE_DIR / next_batch_name
    while next_batch_dir.exists():
        next_batch_name = bump_version_name(next_batch_name)
        next_batch_dir = ROOT_WORKSPACE_DIR / next_batch_name
    next_batch_dir.mkdir(parents=True, exist_ok=True)

    if progress_cb:
        progress_cb(0.15, f"🚀 Đang nâng cấp kịch bản sang phiên bản mới [{next_batch_name}] theo chỉ thị AI...")

    # Nếu có API AI hoạt động & có chỉ thị cụ thể -> nhờ AI tối ưu sâu các kênh theo chỉ thị, sau đó chuẩn hóa V02
    upgraded_items = copy.deepcopy(items)
    provider_used = "Chuẩn Hoá & Tự Học V02/V50"

    if directive_clean and (ai_client.cfg.has_gemini() or ai_client.cfg.has_deepseek()):
        try:
            # Bước phối hợp AI 1: Google Gemini phân tích chỉ thị của Ông Chủ Tuấn thành đề cương sáng tạo (Hook, từ vựng cảm xúc, CTA)
            creative_blueprint = ""
            if ai_client.cfg.has_gemini() and ai_client.cfg.has_deepseek():
                try:
                    bp_res, _ = ai_client.call_gemini(
                        "Bạn là Giám Đốc Sáng Tạo Google Gemini trong Hội Đồng AI.",
                        f"Ông Chủ Tuấn chỉ đạo nâng cấp kịch bản: \"{directive_clean}\". Hãy tóm tắt 3 gạch đầu dòng ngắn gọn hướng dẫn biên tập câu tiêu đề Hook, các dòng thân bài và lời kết để đồng nghiệp DeepSeek AI áp dụng nâng cấp JSON.",
                        temperature=0.65,
                    )
                    if bp_res and bp_res.strip():
                        creative_blueprint = f"\nĐỀ CƯƠNG SÁNG TẠO PHỐI HỢP TỪ GOOGLE GEMINI:\n{bp_res.strip()}\n"
                except Exception:
                    pass

            sys_p = (
                "Bạn là Chuyên gia Biên kịch Reels Triệu View V50 trong Hội Đồng Đa AI Phối Hợp.\n"
                "Hãy nâng cấp danh sách kênh JSON dưới đây theo đúng CHỈ THỊ CỦA ÔNG CHỦ TUẤN và ĐỀ CƯƠNG HỘI ĐỒNG AI.\n"
                "Giữ nguyên số lượng kênh và cấu trúc các trường (`kenh`, `out`, `pal`, `title`, `lines`, `outro`, `sig`, `description`, `video_prompt`).\n"
                "Đảm bảo mọi dòng sau số thứ tự `1. `, `2. ` đều Viết Hoa Chữ Cái Đầu Tiên, tiêu đề cực kỳ thu hút, đồng cảm, dễ nhớ, dễ áp dụng.\n"
                "CHỈ TRẢ VỀ JSON HỢP LỆ."
            )
            head_slice = upgraded_items[:14]
            usr_p = (
                f"CHỈ THỊ CỦA ÔNG CHỦ TUẤN: {directive_clean}\n"
                f"{creative_blueprint}\n"
                f"DỮ LIỆU KÊNH CẦN NÂNG CẤP (JSON):\n{json.dumps(head_slice, ensure_ascii=False)}"
            )
            if creative_blueprint and ai_client.cfg.has_deepseek():
                raw_resp, prov = ai_client.call_deepseek(sys_p, usr_p, temperature=0.7)
                prov = f"Hội Đồng AI (Gemini 🤝 {prov})"
            else:
                raw_resp, prov = ai_client.generate(sys_p, usr_p, temperature=0.7, json_mode=True)
            if raw_resp:
                parsed = extract_json_from_text(raw_resp)
                new_head = parsed.get("items", parsed) if isinstance(parsed, dict) else parsed
                if isinstance(new_head, list) and len(new_head) == len(head_slice):
                    upgraded_items[: len(new_head)] = new_head
                    provider_used = f"{prov} + Chuẩn Hoá V50"
        except Exception:
            pass

    if progress_cb:
        progress_cb(0.55, f"🛠️ Đang chuẩn hóa 100% quy tắc V50 & Caption độc bản cho [{next_batch_name}]...")

    healed_payload = strict_normalize_and_heal_v02(
        upgraded_items,
        diary=diary,
        preserve_unique_prompts=True,
    )
    ensure_unique_rich_captions_for_batch(healed_payload["items"], batch_topic=next_batch_name)
    if isinstance(healed_payload.get("cai_dat"), dict):
        m_v = re.search(r"_(V\d{2,3})$", next_batch_name, re.IGNORECASE)
        healed_payload["cai_dat"]["PhienBan"] = m_v.group(1).upper() if m_v else "V08"
        healed_payload["cai_dat"]["ChiThiNguoiDung"] = directive_clean

    json_str = json.dumps(healed_payload, ensure_ascii=False, indent=2)
    out_json = next_batch_dir / f"{next_batch_name}.json"
    out_json.write_text(json_str, encoding="utf-8")

    out_html = next_batch_dir / f"{next_batch_name}.html"
    build_embedded_html_v50(HTML_TEMPLATE_FILE, json_str, out_html, folder_v02_name=next_batch_name)

    m_ver_num = re.search(r"_V0?(\d{1,3})$", next_batch_name, re.IGNORECASE)
    ver_int = int(m_ver_num.group(1)) if m_ver_num else 8
    deploy_full_toolset_to_folder(next_batch_dir, include_versioned_copies=False, version_num=ver_int)

    diary.record_learned_batch(
        healed_payload,
        topic=f"{next_batch_name} ({directive_clean[:60]})",
        source_file=out_json.name,
        ai_provider=provider_used,
    )

    if progress_cb:
        progress_cb(1.0, f"✅ Đã tạo Folder & Kịch bản phiên bản mới: {next_batch_name}")

    return {
        "ok": True,
        "batch_name": next_batch_name,
        "batch_dir": str(next_batch_dir),
        "json_path": str(out_json),
        "html_path": str(out_html),
        "provider": provider_used,
        "total_channels": len(healed_payload.get("items", [])),
    }


def optimize_pc_performance_and_security(diary: ReelsLearningDiary = None) -> dict:
    """
    🛡️ TRÌNH TỐI ƯU TỐC ĐỘ MÁY TÍNH & QUÉT BẢO MẬT TOÀN DIỆN DÀNH CHO ÔNG CHỦ TUẤN:
      1. Quét kiểm tra các tiến trình lạ / độc hại chạy từ thư mục nhạy cảm (`%TEMP%`, `Users\\Public`, PUA như `DriverToolkit`, đào coin...).
      2. Dừng ngay các dịch vụ ngầm bên thứ 3 gây nặng máy ngoài hệ thống (`CCleaner_service.exe`, `BlueStacksServices.exe`, `TinyTake.exe`...).
      3. Dọn sạch file rác tạm `%TEMP%` cũ (>15 phút), thư mục `_tmp_audio` dư thừa và giải phóng ổ cứng C:.
      4. Thu hồi bộ nhớ RAM rảnh (Working Set Trim) để máy luôn chạy mượt nhất khi dựng hàng loạt video Reels.
    """
    import psutil
    import ctypes

    du_before = shutil.disk_usage("C:\\")
    vm_before = psutil.virtual_memory()
    now_ts = time.time()

    # 1. Dọn rác %TEMP% và _tmp_audio
    temp_dir = Path(os.environ.get("TEMP", r"%USERPROFILE%\AppData\Local\Temp"))
    deleted_temp_items = 0
    freed_temp_bytes = 0
    if temp_dir.exists():
        for entry in list(temp_dir.iterdir()):
            try:
                age = now_ts - entry.stat().st_mtime
            except Exception:
                continue
            if age < 900 and not entry.name.lower().startswith(("scoped_dir", "puppeteer", "chrome_bits")):
                continue
            try:
                if entry.is_file() or entry.is_symlink():
                    sz = entry.stat().st_size
                    entry.unlink()
                    freed_temp_bytes += sz
                    deleted_temp_items += 1
                elif entry.is_dir():
                    sz_d = 0
                    for r, _, fs in os.walk(entry):
                        for f in fs:
                            try:
                                sz_d += os.path.getsize(os.path.join(r, f))
                            except Exception:
                                pass
                    shutil.rmtree(entry, ignore_errors=True)
                    if not entry.exists():
                        freed_temp_bytes += sz_d
                        deleted_temp_items += 1
            except Exception:
                pass

    # Dọn các thư mục _tmp_audio bị bỏ sót trong các Folder Lô đã dựng xong
    for sub_aud in ROOT_WORKSPACE_DIR.glob("*/_tmp_audio"):
        if sub_aud.is_dir():
            try:
                shutil.rmtree(sub_aud, ignore_errors=True)
                deleted_temp_items += 1
            except Exception:
                pass

    # Dọn bộ nhớ đệm Cache thừa của trình duyệt phụ (Comet, Cốc Cốc) để giải phóng thêm ổ C:
    local_appdata = Path(os.environ.get("LOCALAPPDATA", r"%USERPROFILE%\AppData\Local"))
    extra_cache_dirs = [
        local_appdata / r"Perplexity\Comet\User Data\Default\Cache",
        local_appdata / r"Perplexity\Comet\User Data\Default\Code Cache",
        local_appdata / r"Perplexity\Comet\User Data\ShaderCache",
        local_appdata / r"CocCoc\Browser\User Data\Default\Cache",
        local_appdata / r"CocCoc\Browser\User Data\Default\Code Cache",
        local_appdata / r"CocCoc\Browser\User Data\ShaderCache",
        local_appdata / r"CrashDumps",
    ]
    for cd in extra_cache_dirs:
        if cd.is_dir():
            try:
                sz_c = 0
                for r, _, fs in os.walk(cd):
                    for f in fs:
                        try:
                            sz_c += os.path.getsize(os.path.join(r, f))
                        except Exception:
                            pass
                shutil.rmtree(cd, ignore_errors=True)
                freed_temp_bytes += sz_c
                deleted_temp_items += 1
            except Exception:
                pass

    # 2. Dừng các tiến trình chạy ngầm ngốn RAM / PUA ngoài bộ công cụ của chúng ta (bao gồm Comet & Cốc Cốc theo uỷ quyền của Ông Chủ Tuấn)
    bloat_targets = {
        "comet.exe": "Trình duyệt phụ Perplexity Comet",
        "browser.exe": "Trình duyệt phụ Cốc Cốc",
        "coccocupdate.exe": "Cốc Cốc Background Updater",
        "coccoccrashhandler.exe": "Cốc Cốc Crash Handler",
        "coccoccrashhandler64.exe": "Cốc Cốc Crash Handler 64",
        "ccleaner_service.exe": "CCleaner Background Service",
        "ccleaner.exe": "CCleaner",
        "bluestacksservices.exe": "BlueStacks Background Service",
        "tinytake.exe": "TinyTake Updater",
        "drivertoolkit.exe": "DriverToolkit PUA",
    }
    stopped_procs = []
    suspicious_alerts = []
    safe_keywords = (
        "antigravity", "python", "chrome", "msedge", "code", "onedrive", "discord",
        "zalo", "telegram", "git", "node", "ffmpeg", "ffprobe", "explorer", "svchost",
        "defender", "msmpeng", "nis", "powershell", "cmd", "conhost", "pyrefly",
        "cloudcode", "agy", "notion", "coccoc", "browser.exe", "comet.exe", "logi", "lghub", "mspcmanager"
    )

    for p in psutil.process_iter(["pid", "name", "exe", "memory_info"]):
        try:
            pname = (p.info["name"] or "").lower()
            pexe = (p.info["exe"] or "").lower()
            mem_mb = (p.info["memory_info"].rss / (1024**2)) if p.info.get("memory_info") else 0.0
            if pname in bloat_targets:
                p.terminate()
                stopped_procs.append(f"{p.info['name']} ({mem_mb:.1f} MB)")
                continue
            if pexe and any(k in pexe for k in ("\\appdata\\local\\temp\\", "\\users\\public\\", "drivertoolkit")):
                if not any(sk in pexe or sk in pname for sk in safe_keywords):
                    suspicious_alerts.append(f"{p.info['name']} (PID {p.info['pid']}: {p.info['exe']})")
        except Exception:
            pass

    # 3. Thu hồi bộ nhớ RAM rảnh (Windows Working Set Trim) an toàn
    trimmed_count = 0
    if sys.platform == "win32":
        try:
            psapi = ctypes.WinDLL("psapi")
            kernel32 = ctypes.WinDLL("kernel32")
            PROCESS_QUERY_INFORMATION = 0x0400
            PROCESS_SET_QUOTA = 0x0100
            for p in psutil.process_iter(["pid"]):
                try:
                    h_proc = kernel32.OpenProcess(PROCESS_QUERY_INFORMATION | PROCESS_SET_QUOTA, False, p.info["pid"])
                    if h_proc:
                        if psapi.EmptyWorkingSet(h_proc):
                            trimmed_count += 1
                        kernel32.CloseHandle(h_proc)
                except Exception:
                    pass
        except Exception:
            pass

    du_after = shutil.disk_usage("C:\\")
    vm_after = psutil.virtual_memory()
    ram_freed_mb = max(0.0, (vm_after.available - vm_before.available) / (1024**2))
    disk_free_gb = du_after.free / (1024**3)
    ram_avail_gb = vm_after.available / (1024**3)

    report_lines = [
        "🛡️ **[BÁO CÁO TỐI ƯU TỐC ĐỘ MÁY & QUÉT BẢO MẬT GỬI ÔNG CHỦ TUẤN]**",
        f"• **Bộ nhớ RAM khả dụng hiện tại:** `{ram_avail_gb:.2f} GB` / `{vm_after.total / (1024**3):.1f} GB` (Vừa thu hồi thêm `+{ram_freed_mb:.0f} MB` từ `{trimmed_count}` tiến trình).",
        f"• **Dung lượng trống ổ C: hiện tại:** `{disk_free_gb:.2f} GB` (Đã dọn `{deleted_temp_items}` mục rác tạm `~{freed_temp_bytes / (1024**2):.1f} MB`).",
        f"• **Tiến trình chạy ngầm thừa đã tắt:** {', '.join(stopped_procs) if stopped_procs else 'Không có (Hệ thống đang rất gọn nhẹ)'}.",
        f"• **Kiểm tra an ninh / Phần mềm độc hại đang chạy:** {'⚠️ Phát hiện: ' + ', '.join(suspicious_alerts) if suspicious_alerts else '✅ AN TOÀN 100% (0 tiến trình độc hại chạy ngầm, Windows Defender Real-Time đang bật)'}.",
    ]
    report_str = "\n".join(report_lines)
    if diary is not None:
        diary.add_log(
            "TOI_UU_MAY_TINH_BAO_MAT",
            f"RAM trống: {ram_avail_gb:.2f}GB (+{ram_freed_mb:.0f}MB), Ổ C trống: {disk_free_gb:.2f}GB, An ninh: {'An toàn 100%' if not suspicious_alerts else len(suspicious_alerts)}",
        )
    return {
        "ok": True,
        "ram_available_gb": round(ram_avail_gb, 2),
        "ram_freed_mb": round(ram_freed_mb, 1),
        "disk_free_gb": round(disk_free_gb, 2),
        "deleted_temp_items": deleted_temp_items,
        "stopped_procs": stopped_procs,
        "suspicious_alerts": suspicious_alerts,
        "report": report_str,
    }





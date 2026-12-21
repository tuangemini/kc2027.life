# -*- coding: utf-8 -*-
r"""
1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01.py
Loi Kho Tri Thuc Tu Hoc (SQLite WAL), Bo Dieu Phoi Tiet Kiem Tin Dung ($300 Google Cloud Guard),
Kiem Duyet Tieng Viet Chuan KTCS xAI (Tuan Tu Te), Kiem Tra CPU-Only / Hien Thi,
va Lien Thong Toan He Sinh Thai tren C:\ va o D:\.

Nguyen tac bat di bat dich:
  - Khong bao gio dung tu "Thay" -> luon dung "Tuan Tu Te".
  - Phat am TTS cho KTCSxAI = "Kien Tao Cuoc Song ich ay ai" (khong dau phay tach ich va ay ai).
  - Cam dau suy luan tho (>, ->, =>, "dau lon", "dau nho").
  - Giau van dieu, phep doi (tu... sang...), am ap cho hoc vien trung nien 38-58 tuoi.
  - Khoa tu mo coi tieu de chinh bang non-breaking space (\u00a0).
  - Tich hop dung khan cap Ctrl + Shift + Q va co STOP_NOW.flag.
"""
from __future__ import annotations

import ctypes
import hashlib
import json
import os
import re
import sqlite3
import subprocess
import time
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

# Ep Ollama & AI cuc bo chay CPU-only hoan toan
os.environ.setdefault("OLLAMA_LLM_LIBRARY", "cpu")
os.environ.setdefault("OLLAMA_VULKAN", "false")
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
os.environ.setdefault("OLLAMA_NUM_GPU", "0")

BASE_DIR = Path(os.environ.get("KTCS_REMOTE_DIR", os.path.dirname(os.path.abspath(__file__))))
ANTIGRAVITY_ROOT = Path(os.environ.get("KTCS_BASE_DIR", os.path.dirname(os.path.abspath(__file__))))
TU_C_GOC_WEBSITE = Path(os.environ.get("KTCS_WEBSITE_DIR", os.path.dirname(os.path.abspath(__file__))))
D_VIDEO_OUT = Path(r"D:\Video\KTCS_xAI_Moi_San_Xuat")
D_ARCHIVE = Path(r"D:\_Kho_Du_Lieu_Nang")

DB_PATH = BASE_DIR / "1130_Kho_Tri_Thuc_Tu_Hoc_V01.db"
STOP_FLAG_PATH = BASE_DIR / "STOP_NOW.flag"
CACHE_DIR = BASE_DIR / "_cache_ffmpeg_1130"

FFMPEG_EXE = Path(r"%USERPROFILE%\AppData\Roaming\Python\Python312\Scripts\ffmpeg.exe")
FFPROBE_EXE = Path(r"%USERPROFILE%\AppData\Roaming\Python\Python312\Scripts\ffprobe.exe")
DENO_EXE = Path(
    r"%USERPROFILE%\AppData\Local\Microsoft\WinGet\Packages\DenoLand.Deno_Microsoft.Winget.Source_8wekyb3d8bbwe\deno.exe"
)
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_TAGS_URL = "http://127.0.0.1:11434/api/tags"
OLLAMA_MODEL = "qwen2.5:1.5b"

AVATAR_MASTER = (
    ANTIGRAVITY_ROOT / "PHIM STUDIO" / "KTCS_AI_Film_Studio_V700" / "assets" / "Avatar_TuanTuTe_Master_V700.jpg"
)
AVATAR_REFS_DIR = ANTIGRAVITY_ROOT / "PHIM STUDIO" / "KTCS_AI_Film_Studio_V700" / "assets" / "avatar_refs"

# Bang anh xa du an lien thong toan may & o D:\
ECOSYSTEM_REGISTRY: list[dict[str, str]] = [
    {
        "project_key": "workspace_mcp_8765",
        "name": "Google Workspace MCP & Personal Intelligence",
        "category": "mcp",
        "path": str(BASE_DIR / "1129_Workspace_MCP_Ca_Nhan_V01.py"),
        "url": "http://127.0.0.1:8765/",
        "health_url": "http://127.0.0.1:8765/api/health",
    },
    {
        "project_key": "zalo_oa_7893",
        "name": "Zalo OA (+8493333369 / 0935836868)",
        "category": "zalo_oa",
        "path": str(BASE_DIR / "1125_Zalo_OA_Kich_Ban_V01.py"),
        "url": "http://127.0.0.1:7893/",
        "health_url": "http://127.0.0.1:7893/api/health",
    },
    {
        "project_key": "giao_an_pho_thong_7895",
        "name": "Cong Cu Soan Bai Giang Pho Thong VN",
        "category": "education",
        "path": str(BASE_DIR / "1125_Giao_An_Pho_Thong_V01.py"),
        "url": "http://127.0.0.1:7895/",
        "health_url": "http://127.0.0.1:7895/api/health",
    },
    {
        "project_key": "xuong_phim_flow_1126",
        "name": "Xuong Phim Google Flow Tuan Tu Te V01",
        "category": "film",
        "path": str(BASE_DIR / "1126_Phim_Flow_Tuan_Tu_Te_V01.py"),
        "url": "",
        "health_url": "",
    },
    {
        "project_key": "xuong_phim_tu_hoc_1130",
        "name": "Xuong Phim Tu Hoc CPU-Only V01",
        "category": "film",
        "path": str(BASE_DIR / "1130_Xuong_Phim_Tu_Hoc_CPU_V01.py"),
        "url": "http://127.0.0.1:7897/",
        "health_url": "http://127.0.0.1:7897/api/health",
    },
    {
        "project_key": "facebook_reels_publisher",
        "name": "Facebook Daily Reels & Comments Bot",
        "category": "facebook",
        "path": str(BASE_DIR / "facebook_daily_reels_publisher.py"),
        "url": "",
        "health_url": "",
    },
    {
        "project_key": "neonclipping_1122",
        "name": "Neon Clipping Open Source Engine",
        "category": "video",
        "path": str(BASE_DIR / "neonclipping" / "1122_Neon_Clip_V01.py"),
        "url": "",
        "health_url": "",
    },
    {
        "project_key": "mcp_port_ai_core",
        "name": "MCP Port AI Core & Web-AI Bridge",
        "category": "mcp",
        "path": str(BASE_DIR / "mcp_port_ai_core.py"),
        "url": "",
        "health_url": "",
    },
    {
        "project_key": "phim_long_biet_on",
        "name": "Du An Phim Long Biet On",
        "category": "film",
        "path": str(ANTIGRAVITY_ROOT / "PHIM STUDIO" / "DuAn_Phim_Long_Biet_On" / "1125_Phim_Long_Biet_On_V01.py"),
        "url": "",
        "health_url": "",
    },
    {
        "project_key": "website_chinh_7890",
        "name": "Website KTCS xAI (00_ANTIGRAVITY)",
        "category": "website",
        "path": str(ANTIGRAVITY_ROOT / "WEBSITE"),
        "url": "http://127.0.0.1:7890/",
        "health_url": "http://127.0.0.1:7890/",
    },
    {
        "project_key": "website_tu_c_goc",
        "name": "Kho Website Mau GitHub (Tu_C_Goc)",
        "category": "website",
        "path": str(TU_C_GOC_WEBSITE),
        "url": "",
        "health_url": "",
    },
    {
        "project_key": "kho_video_o_d",
        "name": "Kho Video Thanh Pham Theo Ngay (O D)",
        "category": "storage",
        "path": str(D_VIDEO_OUT),
        "url": "",
        "health_url": "",
    },
    {
        "project_key": "kho_ban_cu_o_d",
        "name": "Kho Luu Tru Ban Cu & Trung Lap (O D)",
        "category": "storage",
        "path": str(D_ARCHIVE),
        "url": "",
        "health_url": "",
    },
]

# Cac bai hoc ky thuat & tam ly cot loi nap san cho nao tu hoc (tieng Viet UTF-8 chuan, khong ky hieu tho)
SEED_LESSONS: list[tuple[str, str, str, int]] = [
    (
        "ffmpeg_cpu_only",
        "Quadro M4000 & Chuẩn MP4 Phổ Quát",
        "Luôn mã hóa H.264 High@L4.1, yuv420p, CRF 18, maxrate 8M, bufsize 16M, AAC 48000 Hz Stereo 192k, asetnsamples=1024, +faststart; tránh 96000 Hz từ loudnorm.",
        10,
    ),
    (
        "ffmpeg_layer_cache",
        "Tách Lớp FFmpeg Có Cache Trên CPU Xeon 24 Luồng",
        "Tách riêng lớp nền bg_layer (1280x720 24fps theo MD5 và thời lượng), lớp tiếng audio_layer và lớp phụ đề sub_layer giúp giảm 45–70% thời gian dựng lại.",
        10,
    ),
    (
        "tts_edge_stability",
        "Edge-TTS 7.3.1 Ổn Định Tuyệt Đối",
        "Truyền rate='+0%' vào edge_tts để tránh lỗi NoAudioReceived, sau đó tinh chỉnh nhịp mượt bằng FFmpeg atempo=1.08 (NamMinh) hoặc 1.12 (HoaiMy).",
        10,
    ),
    (
        "clip_dedup_motion",
        "Chống Lặp Cảnh & Không Dùng -stream_loop -1",
        "Mỗi phân cảnh dùng clip chuyển động thật độc lập (kiểm tra MD5 duy nhất và thời lượng gốc lớn hơn thời lượng thoại); tuyệt đối không lặp clip hay dùng ảnh tĩnh.",
        10,
    ),
    (
        "psychology_38_58",
        "Tâm Lý Học Viên 38–58 Tuổi (Thân – Tâm – Trí)",
        "Chạm đúng nỗi lo mệt mỏi, áp lực gia đình và e ngại công nghệ; chuyển hóa bằng phép đối 'từ... sang...' ấm áp, dễ hiểu, nhàn thân và bền bỉ Vrace 05:30.",
        10,
    ),
    (
        "copy_standards",
        "Chuẩn Phát Âm & Chính Tả KTCS xAI",
        "Không dùng từ 'Thầy' (luôn là Tuấn Tử Tế). TTS đọc KTCSxAI là 'Kiến Tạo Cuộc Sống ích ây ai' (không dấu phẩy). Khóa từ mồ côi tiêu đề bằng \\u00a0.",
        10,
    ),
    (
        "credit_guard",
        "Ưu Tiên Cục Bộ, Khóa Tín Dụng $300 Google Cloud",
        "Thứ tự ưu tiên: Kho Rule/SQLite Cache trước, tới Ollama qwen2.5:1.5b CPU-only (127.0.0.1:11434), tới Workspace MCP cục bộ; chỉ dùng $300 Cloud khi bật cờ thủ công.",
        10,
    ),
]


def get_conn(db_path: Path = DB_PATH) -> sqlite3.Connection:
    """Mo ket noi SQLite voi che do WAL va timeout an toan."""
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path), timeout=30.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA synchronous=NORMAL;")
    conn.execute("PRAGMA busy_timeout=15000;")
    return conn


def init_db(db_path: Path = DB_PATH) -> dict[str, Any]:
    """Khoi tao CSDL tu hoc SQLite va nap san cac bai hoc cot loi."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    with get_conn(db_path) as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS ecosystem_projects (
                project_key TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                path TEXT NOT NULL,
                url TEXT DEFAULT '',
                health_url TEXT DEFAULT '',
                exists_on_disk INTEGER NOT NULL DEFAULT 0,
                service_status TEXT DEFAULT 'unknown',
                last_checked TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS learning_lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                category TEXT NOT NULL,
                title TEXT NOT NULL,
                lesson TEXT NOT NULL,
                source TEXT DEFAULT 'system_seed',
                priority INTEGER DEFAULT 5,
                created_at TEXT NOT NULL,
                UNIQUE(category, title)
            );

            CREATE TABLE IF NOT EXISTS credit_budget_ledger (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tier TEXT NOT NULL,
                provider TEXT NOT NULL,
                estimated_usd REAL NOT NULL DEFAULT 0.0,
                cloud_300_unlocked INTEGER NOT NULL DEFAULT 0,
                reason TEXT NOT NULL,
                created_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS ffmpeg_layer_cache (
                cache_key TEXT PRIMARY KEY,
                layer_type TEXT NOT NULL,
                source_path TEXT NOT NULL,
                source_md5 TEXT NOT NULL,
                output_path TEXT NOT NULL,
                duration_sec REAL NOT NULL DEFAULT 0.0,
                size_bytes INTEGER NOT NULL DEFAULT 0,
                hits INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                last_used_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS multichannel_actions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                channel TEXT NOT NULL,
                action_type TEXT NOT NULL,
                dedup_key TEXT NOT NULL,
                status TEXT NOT NULL,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL,
                UNIQUE(channel, action_type, dedup_key)
            );
            """
        )
        now = datetime.now().isoformat(timespec="seconds")
        for cat, title, lesson, prio in SEED_LESSONS:
            conn.execute(
                """
                INSERT INTO learning_lessons (category, title, lesson, source, priority, created_at)
                VALUES (?, ?, ?, 'system_seed', ?, ?)
                ON CONFLICT(category, title) DO UPDATE SET
                    lesson=excluded.lesson,
                    priority=excluded.priority
                """,
                (cat, title, lesson, prio, now),
            )
        conn.commit()
    return {"ok": True, "db_path": str(db_path), "journal_mode": "wal"}


class EmergencyStopController:
    """Bo giam sat dung khan cap Ctrl + Shift + Q hoac STOP_NOW.flag."""

    VK_CONTROL = 0x11
    VK_SHIFT = 0x10
    VK_Q = 0x51

    def __init__(self, flag_path: Path = STOP_FLAG_PATH) -> None:
        self.flag_path = flag_path
        self.triggered = False
        self.reason = ""

    def check(self) -> tuple[bool, str]:
        """Kiem tra STOP_NOW.flag va to hop phim Ctrl + Shift + Q."""
        if self.flag_path.exists():
            self.triggered = True
            self.reason = f"Phat hien co dung an toan: {self.flag_path}"
            return True, self.reason
        try:
            user32 = ctypes.windll.user32
            ctrl_down = (user32.GetAsyncKeyState(self.VK_CONTROL) & 0x8000) != 0
            shift_down = (user32.GetAsyncKeyState(self.VK_SHIFT) & 0x8000) != 0
            q_down = (user32.GetAsyncKeyState(self.VK_Q) & 0x8000) != 0
            if ctrl_down and shift_down and q_down:
                self.triggered = True
                self.reason = "Phat hien phim dung khan cap Ctrl + Shift + Q"
                return True, self.reason
        except Exception:
            pass
        return False, ""

    def raise_if_stopped(self) -> None:
        stopped, reason = self.check()
        if stopped:
            raise KeyboardInterrupt(reason)


def compute_md5(file_path: Path) -> str:
    """Tinh ma MD5 chuan xac cho tep tin."""
    h = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def lock_orphan_words(text: str) -> str:
    """Khoa 2 tu cuoi cua dong tieu de bang non-breaking space de khong rot tu mo coi."""
    s = (text or "").strip()
    if not s or "\u00a0" in s:
        return s
    parts = s.rsplit(" ", 1)
    if len(parts) == 2 and len(parts[1]) <= 12:
        return parts[0] + "\u00a0" + parts[1]
    return s


def validate_ktcs_copy(text: str, allow_raw_symbols: bool = False) -> dict[str, Any]:
    """Kiem duyet cau chu tieng Viet UTF-8 theo chuan KTCS xAI (Tuan Tu Te)."""
    issues: list[str] = []
    if re.search(r"\b[Tt]hầy\b", text):
        issues.append("Chua tu cam 'Thay' (phai dung 'Tuan Tu Te').")
    if not allow_raw_symbols:
        for bad in ["->", "=>", "dấu lớn", "dấu nhỏ"]:
            if bad.lower() in text.lower():
                issues.append(f"Chua ky hieu/cum tu suy luan tho: '{bad}'.")
        if re.search(r"(?<![a-zA-Z0-9=\"'/])>(?![a-zA-Z0-9\"'/])", text):
            issues.append("Chua dau '>' doc lap.")
    if "[] " in text or text.strip() == "[]":
        issues.append("Chua '[]' rong tu LLM nho.")
    return {"ok": len(issues) == 0, "issues": issues, "utf8_valid": True}


def to_tts_speech(text: str) -> str:
    """Chuyen van ban sang dang doc Edge-TTS chuan xac (giu nguyen ban goc cho phu de)."""
    out = text
    out = re.sub(r"\bKTCS\s*xAI\b", "Kiến Tạo Cuộc Sống ích ây ai", out)
    out = re.sub(r"\bKTCS\b", "Kiến Tạo Cuộc Sống", out)
    out = re.sub(r"\bxAI\b", "ích ây ai", out)
    out = out.replace("38–58", "38 đến 58").replace("38-58", "38 đến 58")
    out = out.replace("05:30", "5 giờ 30 phút").replace("20:00", "20 giờ")
    out = out.replace("\u00a0", " ")
    return out


def check_http_status(url: str, timeout: float = 1.5) -> dict[str, Any]:
    """Kiem tra trang thai HTTP thuc te cua mot endpoint cuc bo."""
    if not url:
        return {"online": False, "status": 0, "detail": "no_url"}
    try:
        req = urllib.request.Request(url, method="GET")
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return {"online": 200 <= resp.status < 400, "status": int(resp.status), "detail": "ok"}
    except Exception as exc:
        return {"online": False, "status": 0, "detail": str(exc)[:120]}


def sync_ecosystem_registry(db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    """Quet va cap nhat ban do lien thong toan PC + o D:\\ vao SQLite."""
    init_db(db_path)
    now = datetime.now().isoformat(timespec="seconds")
    results: list[dict[str, Any]] = []
    with get_conn(db_path) as conn:
        for item in ECOSYSTEM_REGISTRY:
            exists = 1 if Path(item["path"]).exists() else 0
            status = "disk_ok" if exists else "missing"
            http_code = 0
            if item["health_url"]:
                st = check_http_status(item["health_url"], timeout=1.2)
                http_code = st["status"]
                status = f"http_{st['status']}" if st["online"] else "offline"
            conn.execute(
                """
                INSERT INTO ecosystem_projects
                    (project_key, name, category, path, url, health_url, exists_on_disk, service_status, last_checked)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(project_key) DO UPDATE SET
                    name=excluded.name,
                    category=excluded.category,
                    path=excluded.path,
                    url=excluded.url,
                    health_url=excluded.health_url,
                    exists_on_disk=excluded.exists_on_disk,
                    service_status=excluded.service_status,
                    last_checked=excluded.last_checked
                """,
                (
                    item["project_key"],
                    item["name"],
                    item["category"],
                    item["path"],
                    item["url"],
                    item["health_url"],
                    exists,
                    status,
                    now,
                ),
            )
            results.append(
                {
                    **item,
                    "exists_on_disk": bool(exists),
                    "service_status": status,
                    "http_status": http_code,
                }
            )
        conn.commit()
    return results


def audit_system_cpu_display() -> dict[str, Any]:
    """Kiem tra phan cung CPU-only, RAM, man hinh va FFmpeg/Ollama."""
    cpu_cores = os.cpu_count() or 8
    optimal_threads = max(4, min(16, int(cpu_cores * 0.67)))
    ram_gb = 64.0
    screen = "1920x1080"
    try:
        class MEMORYSTATUSEX(ctypes.Structure):
            _fields_ = [
                ("dwLength", ctypes.c_ulong),
                ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong),
                ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong),
                ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong),
                ("ullAvailVirtual", ctypes.c_ulonglong),
                ("sullAvailExtendedVirtual", ctypes.c_ulonglong),
            ]
        mem = MEMORYSTATUSEX()
        mem.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
        ram_gb = round(mem.ullTotalPhys / (1024 ** 3), 1)
        w = ctypes.windll.user32.GetSystemMetrics(0)
        h = ctypes.windll.user32.GetSystemMetrics(1)
        if w > 0 and h > 0:
            screen = f"{w}x{h}"
    except Exception:
        pass

    ollama_info = check_http_status(OLLAMA_TAGS_URL, timeout=1.5)
    return {
        "cpu_logical_threads": cpu_cores,
        "recommended_ffmpeg_threads": optimal_threads,
        "ram_gb": ram_gb,
        "display_resolution": screen,
        "cpu_only_enforced": {
            "OLLAMA_LLM_LIBRARY": os.environ.get("OLLAMA_LLM_LIBRARY"),
            "OLLAMA_VULKAN": os.environ.get("OLLAMA_VULKAN"),
            "CUDA_VISIBLE_DEVICES": os.environ.get("CUDA_VISIBLE_DEVICES"),
            "OLLAMA_NUM_GPU": os.environ.get("OLLAMA_NUM_GPU"),
        },
        "ffmpeg_exists": FFMPEG_EXE.exists(),
        "ffprobe_exists": FFPROBE_EXE.exists(),
        "deno_exists": DENO_EXE.exists(),
        "ollama_online": ollama_info["online"],
        "ollama_model": OLLAMA_MODEL,
        "video_target_profile": "H.264 High@L4.1 yuv420p CRF18 maxrate=8M + AAC 48000Hz Stereo 192k",
    }


def record_lesson(
    category: str,
    title: str,
    lesson: str,
    source: str = "runtime_learning",
    priority: int = 8,
    db_path: Path = DB_PATH,
) -> None:
    """Luu bai hoc tu log/loi/phan hoi vao kho tri thuc SQLite."""
    init_db(db_path)
    now = datetime.now().isoformat(timespec="seconds")
    with get_conn(db_path) as conn:
        conn.execute(
            """
            INSERT INTO learning_lessons (category, title, lesson, source, priority, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(category, title) DO UPDATE SET
                lesson=excluded.lesson,
                source=excluded.source,
                priority=excluded.priority
            """,
            (category, title, lesson, source, priority, now),
        )
        conn.commit()


def query_lessons(query_text: str = "", limit: int = 5, db_path: Path = DB_PATH) -> list[dict[str, Any]]:
    """Tim bai hoc lien quan theo tu khoa (tach OR, fallback bai hoc moi nhat, tranh [])."""
    init_db(db_path)
    keywords = [w for w in re.split(r"[\s,;:.!?]+", query_text.strip()) if len(w) >= 2][:6]
    with get_conn(db_path) as conn:
        rows = []
        if keywords:
            cond = " OR ".join(["(title LIKE ? OR lesson LIKE ? OR category LIKE ?)"] * len(keywords))
            params: list[Any] = []
            for kw in keywords:
                pat = f"%{kw}%"
                params.extend([pat, pat, pat])
            params.append(limit)
            rows = conn.execute(
                f"SELECT id, category, title, lesson, priority, created_at FROM learning_lessons "
                f"WHERE {cond} ORDER BY priority DESC, id DESC LIMIT ?",
                params,
            ).fetchall()
        if not rows:
            rows = conn.execute(
                "SELECT id, category, title, lesson, priority, created_at FROM learning_lessons "
                "ORDER BY priority DESC, id DESC LIMIT ?",
                (limit,),
            ).fetchall()
    return [dict(r) for r in rows]


def log_budget_usage(
    tier: str,
    provider: str,
    reason: str,
    estimated_usd: float = 0.0,
    cloud_300_unlocked: bool = False,
    db_path: Path = DB_PATH,
) -> None:
    """Ghi so tiet kiem tin dung ($300 Google Cloud mac dinh khoa $0)."""
    init_db(db_path)
    with get_conn(db_path) as conn:
        conn.execute(
            """
            INSERT INTO credit_budget_ledger (tier, provider, estimated_usd, cloud_300_unlocked, reason, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (tier, provider, float(estimated_usd), 1 if cloud_300_unlocked else 0, reason, datetime.now().isoformat(timespec="seconds")),
        )
        conn.commit()


def get_budget_summary(db_path: Path = DB_PATH) -> dict[str, Any]:
    """Thong ke so lan dung cuc bo mien phi va tong chi tieu Cloud ($300 guard)."""
    init_db(db_path)
    with get_conn(db_path) as conn:
        total_usd = conn.execute("SELECT COALESCE(SUM(estimated_usd), 0.0) FROM credit_budget_ledger").fetchone()[0]
        local_calls = conn.execute(
            "SELECT COUNT(*) FROM credit_budget_ledger WHERE estimated_usd = 0.0"
        ).fetchone()[0]
        cloud_calls = conn.execute(
            "SELECT COUNT(*) FROM credit_budget_ledger WHERE estimated_usd > 0.0"
        ).fetchone()[0]
    return {
        "google_cloud_credit_usd": 300.0,
        "spent_usd": round(float(total_usd), 4),
        "remaining_usd": round(300.0 - float(total_usd), 4),
        "local_zero_cost_calls": int(local_calls),
        "cloud_paid_calls": int(cloud_calls),
        "cloud_300_locked_by_default": True,
    }


def smart_generate_text(
    prompt: str,
    mode: str = "personalized",
    fallback_text: str = "",
    use_ollama: bool = True,
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    """
    Sinh phan hoi tiet kiem tin dung:
      - mode='personalized': doc bai hoc SQLite phu hop + ghi nhan luot dung cuc bo.
      - mode='ephemeral': luong tam thoi, KHONG doc ho so ca nhan, KHONG ghi bat ky dong nao vao SQLite.
    """
    if mode not in ("personalized", "ephemeral"):
        mode = "personalized"

    context_lines = []
    if mode == "personalized":
        lessons = query_lessons(prompt, limit=3, db_path=db_path)
        context_lines = [f"- {it['title']}: {it['lesson']}" for it in lessons]

    selected_text = ""
    provider = "rule_fallback"

    if use_ollama and check_http_status(OLLAMA_TAGS_URL, timeout=1.0)["online"]:
        try:
            sys_prompt = (
                "Bạn là trợ lý tiếng Việt của Tuấn Tử Tế (Kiến Tạo Cuộc Sống xAI) dành cho người 38-58 tuổi. "
                "Tuyệt đối không dùng từ 'Thầy', không dùng dấu '>' hay '->'. Viết ấm áp, ngắn gọn, có vần điệu 'từ... sang...'."
            )
            full_prompt = sys_prompt + "\n"
            if context_lines:
                full_prompt += "Bối cảnh hệ sinh thái:\n" + "\n".join(context_lines) + "\n"
            full_prompt += f"Yêu cầu: {prompt}\nTrả lời bằng tiếng Việt trong 2-3 câu:"

            payload = json.dumps(
                {
                    "model": OLLAMA_MODEL,
                    "prompt": full_prompt,
                    "stream": False,
                    "options": {"num_gpu": 0, "temperature": 0.4, "num_predict": 140},
                }
            ).encode("utf-8")
            req = urllib.request.Request(
                OLLAMA_URL,
                data=payload,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="ignore"))
                cand = (data.get("response") or "").strip()
                check = validate_ktcs_copy(cand)
                if cand and check["ok"] and len(cand) >= 16 and not cand.startswith("["):
                    selected_text = cand
                    provider = f"ollama_cpu_only:{OLLAMA_MODEL}"
        except Exception:
            pass

    if not selected_text:
        selected_text = fallback_text or (
            "Từ nhịp chạy sáng Vrace 5 giờ 30 phút khỏe Thân, cộng đồng Tuấn Tử Tế cùng nhau chuyển "
            "từ áp lực lo toan sang an Tâm vững vàng và làm chủ trợ lý AI sáng Trí, nhàn thân mỗi ngày."
        )
        provider = "rule_local_template"

    if mode == "personalized":
        log_budget_usage(
            tier="tier1_2_local",
            provider=provider,
            reason=f"smart_generate_text:{prompt[:40]}",
            estimated_usd=0.0,
            cloud_300_unlocked=False,
            db_path=db_path,
        )

    return {
        "ok": True,
        "mode": mode,
        "provider": provider,
        "persisted_to_sqlite": mode == "personalized",
        "text": selected_text,
        "copy_validation": validate_ktcs_copy(selected_text),
    }


def register_multichannel_action(
    channel: str,
    action_type: str,
    dedup_key: str,
    status: str,
    payload: dict[str, Any],
    db_path: Path = DB_PATH,
) -> dict[str, Any]:
    """Ghi hanh dong da kenh kem khoa chong trung lap (channel, action_type, dedup_key)."""
    init_db(db_path)
    with get_conn(db_path) as conn:
        existing = conn.execute(
            "SELECT id, status, created_at FROM multichannel_actions WHERE channel=? AND action_type=? AND dedup_key=?",
            (channel, action_type, dedup_key),
        ).fetchone()
        if existing:
            return {"inserted": False, "duplicate": True, "existing": dict(existing)}
        conn.execute(
            """
            INSERT INTO multichannel_actions (channel, action_type, dedup_key, status, payload_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                channel,
                action_type,
                dedup_key,
                status,
                json.dumps(payload, ensure_ascii=False),
                datetime.now().isoformat(timespec="seconds"),
            ),
        )
        conn.commit()
    return {"inserted": True, "duplicate": False, "dedup_key": dedup_key}


def run_self_test() -> dict[str, Any]:
    """Tu kiem chung loi SQLite WAL, lien thong du an, tin dung $300, chuan tieng Viet va co dung."""
    init_db(DB_PATH)
    projects = sync_ecosystem_registry(DB_PATH)
    hw = audit_system_cpu_display()

    bad_check = validate_ktcs_copy("Thầy ơi A -> B dấu lớn lắm")
    good_text = "Từ áp lực tuổi trung niên sang làm chủ AI nhàn thân cùng Tuấn Tử Tế tại KTCSxAI"
    good_check = validate_ktcs_copy(good_text)
    tts_text = to_tts_speech(good_text)
    orphan_locked = lock_orphan_words("Hệ Sinh Thái Tự Hành KTCSxAI Cho Người Trung Niên")

    # Ephemeral test: verify SQLite row counts do NOT increase
    with get_conn(DB_PATH) as conn:
        before_cnt = conn.execute("SELECT COUNT(*) FROM credit_budget_ledger").fetchone()[0]
    ephem = smart_generate_text("Kiểm tra luồng tạm thời", mode="ephemeral", use_ollama=False)
    with get_conn(DB_PATH) as conn:
        after_cnt = conn.execute("SELECT COUNT(*) FROM credit_budget_ledger").fetchone()[0]

    pers = smart_generate_text("Nhắc chạy bộ sáng Vrace và giữ an Tâm", mode="personalized", use_ollama=False)

    # Test EmergencyStopController with temporary STOP_NOW.flag
    stopper = EmergencyStopController()
    stopped_before, _ = stopper.check()
    test_flag = STOP_FLAG_PATH
    test_flag_created = False
    stopped_when_flagged = False
    try:
        if not test_flag.exists():
            test_flag.write_text("SELF_TEST_STOP", encoding="utf-8")
            test_flag_created = True
        stopped_when_flagged, _ = stopper.check()
    finally:
        if test_flag_created and test_flag.exists():
            test_flag.unlink()

    report = {
        "ok": (
            hw["ffmpeg_exists"]
            and hw["ffprobe_exists"]
            and not bad_check["ok"]
            and good_check["ok"]
            and "ích ây ai" in tts_text
            and "\u00a0" in orphan_locked
            and before_cnt == after_cnt
            and pers["persisted_to_sqlite"] is True
            and not stopped_before
            and stopped_when_flagged
        ),
        "db_path": str(DB_PATH),
        "hardware": hw,
        "ecosystem_count": len(projects),
        "ecosystem_existing_on_disk": sum(1 for p in projects if p["exists_on_disk"]),
        "bad_copy_caught": bad_check["issues"],
        "tts_ktcsxai": tts_text,
        "orphan_locked_sample": orphan_locked,
        "ephemeral_row_delta": after_cnt - before_cnt,
        "budget": get_budget_summary(DB_PATH),
        "emergency_stop_verified": stopped_when_flagged and not stopped_before,
    }
    return report


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="KTCS xAI Core Knowledge Base & Credit Orchestrator V01")
    parser.add_argument("--self-test", action="store_true", help="Chay kiem chung loi SQLite, tiep kien tin dung & chuan copy")
    parser.add_argument("--sync", action="store_true", help="Quet va dong bo ban do du an")
    args = parser.parse_args()

    if args.self_test:
        res = run_self_test()
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1
    if args.sync:
        res = sync_ecosystem_registry(DB_PATH)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    init_db(DB_PATH)
    print(json.dumps({"ok": True, "budget": get_budget_summary(DB_PATH)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

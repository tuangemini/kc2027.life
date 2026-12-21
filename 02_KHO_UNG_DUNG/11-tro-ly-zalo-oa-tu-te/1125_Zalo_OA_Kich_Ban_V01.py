# -*- coding: utf-8 -*-
"""
====================================================================================
1125_Zalo_OA_Kich_Ban_V01.py
He thong Kich ban Phan hoi Tu khoa & Lich nhac Tu dong Zalo OA (+8493333369)
Ket noi lien thong Zalo 0935836868 & He sinh thai Kien Tao Cuoc Song xAI (Tuan Tu Te)
====================================================================================
Muc tieu:
  - Ho tro hoc vien di lam do tuoi 38-58 khoe Than (chay bo sang Vrace),
    an Tam (giam cang thang), sang Tri (ung dung AI de hieu, nhe nhang)
    va gieo hat di san tri thuc - loi song nhieu the he.
  - Uu tien Rule-based + Ollama cuc bo (qwen2.5:1.5b tai 127.0.0.1:11434, CPU-only)
    truoc khi dung API ngoai de tiet kiem han muc.
  - Chong trung lap lich nhac bang SQLite + JSON, luu UTF-8 chuan tieng Viet.
  - Khong doc ten dau suy luan tho (nhu "dau lon", ">", "->"), giau van dieu &
    phep doi (tu... sang...), de doc tren man hinh dien thoai, khong rot tu mo coi.
  - Tich hop phim dung khan cap Ctrl + Shift + Q, Ctrl + C va STOP_NOW.flag.
  - Doi soat Zalo OA qua CDP cong 9230+ thuan DOM/Selector (cam toa do tinh),
    tu dung an toan khi gap man hinh dang nhap / QR.
====================================================================================
"""

from __future__ import annotations

import argparse
import ctypes
import importlib.util
import json
import os
import re
import shutil
import signal
import sqlite3
import subprocess
import sys
import textwrap
import threading
import time
import unicodedata
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import requests

try:
    import websocket
except ImportError:
    websocket = None  # type: ignore

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


# ====================================================================================
# 1. DUONG DAN CHUAN & CO CHE DUNG KHAN CAP (CTRL + SHIFT + Q / FLAG)
# ====================================================================================

SCRIPT_PATH = Path(__file__).resolve()
DEFAULT_REMOTE_CHROME = Path(os.environ.get("KTCS_REMOTE_DIR", os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = DEFAULT_REMOTE_CHROME if DEFAULT_REMOTE_CHROME.exists() else SCRIPT_PATH.parent

CONFIG_FILE = DATA_DIR / "1125_Zalo_OA_Kich_Ban_V01_config.json"
if not CONFIG_FILE.exists() and (SCRIPT_PATH.parent / "1125_Zalo_OA_Kich_Ban_V01_config.json").exists():
    CONFIG_FILE = SCRIPT_PATH.parent / "1125_Zalo_OA_Kich_Ban_V01_config.json"

DB_FILE = DATA_DIR / "1125_Zalo_OA_Kich_Ban_V01.db"
JOURNAL_FILE = DATA_DIR / "1125_Zalo_OA_Kich_Ban_V01_journal.json"
HUB_STOP_FLAG = Path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "STOP_NOW.flag"))
LOCAL_STOP_FLAG = DATA_DIR / "STOP_ZALO_OA.flag"

IO_LOCK = threading.RLock()
STOP_REQUESTED = False

def _ktcs_portable_root() -> Path:
    env_root = os.environ.get("KTCS_WORKSPACE_ROOT", "").strip()
    if env_root:
        return Path(env_root)
    if Path("D:/").exists():
        return Path("D:/KTCS_Diamond_2027")
    return Path.home() / "KTCS_Diamond_2027"


DEFAULT_CONFIG: dict[str, Any] = {
    "schema_version": "1.0",
    "module_name": "1125_Zalo_OA_Kich_Ban_V01",
    "ecosystem": {
        "brand_name": "Kiến Tạo Cuộc Sống xAI (KTCS xAI)",
        "trainer_name": "Tuấn Tử Tế",
        "target_age_range": "38-58",
        "zalo_oa_phone_e164": "+8493333369",
        "zalo_oa_phone_local": "093333369",
        "zalo_oa_url": "https://zalo.me/8493333369",
        "zalo_linked_phone": "0935836868",
        "zalo_linked_url": "https://zalo.me/0935836868",
        "vrace_url": "https://vrace.com.vn/",
        "ktcs_portal_url": "https://ktcs.life/",
        "class_schedule_text": "20:00–22:00 tối Thứ Tư & Thứ Bảy hàng tuần",
    },
    "ai_routing": {
        "rule_first": True,
        "ollama_enabled": True,
        "ollama_url": "http://127.0.0.1:11434",
        "ollama_model": "qwen2.5:1.5b",
        "ollama_cpu_only": True,
        "ollama_timeout_seconds": 18,
        "external_api_fallback": False,
    },
    "mobile_formatting": {
        "max_chars_per_line": 42,
        "prevent_orphan_words": True,
        "forbidden_tokens": [
            "dấu lớn",
            "dấu nhỏ",
            "->",
            "=>",
            "**",
            "###",
            "<thought>",
            "</thought>",
        ],
    },
    "reminders": {
        "dry_run_default": True,
        "recipient_target": "Zalo OA +8493333369 • Nhóm Học Viên 38–58",
        "milestones": {
            "morning_vrace": {
                "enabled": True,
                "title": "Chào buổi sáng & Khích lệ Thân khỏe Vrace",
                "weekdays": [0, 1, 2, 3, 4, 5, 6],
                "time": "05:30",
                "window_minutes": 120,
            },
            "class_wed_sat": {
                "enabled": True,
                "title": "Nhắc trước giờ học tối Thứ Tư & Thứ Bảy (20:00–22:00)",
                "weekdays": [2, 5],
                "time": "19:30",
                "window_minutes": 45,
            },
            "weekend_ai_legacy": {
                "enabled": True,
                "title": "Ôn luyện AI nhẹ nhàng & Gieo hạt Di sản cuối tuần",
                "weekdays": [6],
                "time": "08:30",
                "window_minutes": 180,
            },
        },
    },
    "cdp_audit": {
        "ports": [9230, 9231, 9232, 9235, 9236],
        "target_hosts": ["oa.zalo.me", "chat.zalo.me", "id.zalo.me"],
        "default_oa_url": "https://oa.zalo.me/",
        "dry_run": True,
    },
    "sync_targets": {
        "remote_chrome_dir": os.environ.get("KTCS_REMOTE_DIR", os.path.dirname(os.path.abspath(__file__))),
        "workspace_zalo_oa_dir": os.path.dirname(os.path.abspath(__file__)),
        "d_google_antigravity_dir": str(_ktcs_portable_root() / "Zalo_OA"),
        "hub_logs_dir": os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs"),
        "d_hub_logs_dir": str(_ktcs_portable_root() / "_Logs_Va_Ban_Luu"),
    },
    "dashboard": {"host": "127.0.0.1", "port": 7893},
}


def _handle_sigint(_sig: int, _frame: Any) -> None:
    global STOP_REQUESTED
    STOP_REQUESTED = True


try:
    signal.signal(signal.SIGINT, _handle_sigint)
except Exception:
    pass


def is_emergency_stop_pressed() -> tuple[bool, str]:
    """Kiem tra dung khan cap: Ctrl + Shift + Q (Win32), Ctrl + C, hoac file STOP flag."""
    if STOP_REQUESTED:
        return True, "Nhan tin hieu Ctrl + C"
    for flag_path in (HUB_STOP_FLAG, LOCAL_STOP_FLAG):
        if flag_path.exists():
            return True, f"Phat hien co dung khan cap: {flag_path}"
    if os.name == "nt":
        try:
            u32 = ctypes.windll.user32
            ctrl = (u32.GetAsyncKeyState(0x11) & 0x8000) != 0
            shift = (u32.GetAsyncKeyState(0x10) & 0x8000) != 0
            key_q = (u32.GetAsyncKeyState(0x51) & 0x8000) != 0
            if ctrl and shift and key_q:
                return True, "Nguoi dung nhan phim dung khan cap Ctrl + Shift + Q"
        except Exception:
            pass
    return False, ""


def resolve_next_version_path(target_path: Path) -> Path:
    """Dam bao khong bao gio ghi de file dang chay; tu tang V02, V03... neu da ton tai."""
    if not target_path.exists():
        return target_path
    stem = target_path.stem
    m = re.search(r"_V(\d{2})$", stem, flags=re.IGNORECASE)
    if m:
        prefix = stem[: m.start()]
        ver = int(m.group(1))
    else:
        prefix = stem
        ver = 1
    while True:
        ver += 1
        candidate = target_path.with_name(f"{prefix}_V{ver:02d}{target_path.suffix}")
        if not candidate.exists():
            return candidate


def atomic_write_json(path: Path, data: Any) -> bool:
    """Ghi JSON UTF-8 an toan da luong (.tmp -> os.replace)."""
    with IO_LOCK:
        try:
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp = path.with_suffix(path.suffix + f".{os.getpid()}.{threading.get_ident()}.tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            os.replace(str(tmp), str(path))
            return True
        except Exception:
            return False


def load_config() -> dict[str, Any]:
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    if CONFIG_FILE.exists():
        try:
            disk = json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
            for key, val in disk.items():
                if isinstance(val, dict) and isinstance(cfg.get(key), dict):
                    cfg[key].update(val)
                else:
                    cfg[key] = val
        except Exception:
            pass
    else:
        atomic_write_json(CONFIG_FILE, cfg)
    return cfg


def save_config(cfg: dict[str, Any]) -> bool:
    return atomic_write_json(CONFIG_FILE, cfg)


# ====================================================================================
# 2. LAM MOI PATH, KIEM TRA CONG CU CPU-ONLY & KHOI DONG OLLAMA
# ====================================================================================

def refresh_windows_path() -> str:
    """Lam moi bien moi truong PATH tu Registry Windows va cac thu muc cong cu chuan."""
    extra_dirs = [
        r"%USERPROFILE%\AppData\Roaming\Python\Python312\Scripts",
        r"%USERPROFILE%\AppData\Local\Microsoft\WinGet\Links",
        r"%USERPROFILE%\AppData\Local\Programs\Ollama",
        r"C:\Program Files\Python312\Scripts",
        r"C:\Program Files\Python312",
    ]
    deno_pkg_root = Path(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages"))
    if deno_pkg_root.exists():
        for match in deno_pkg_root.glob("DenoLand.Deno*"):
            extra_dirs.append(str(match))

    if os.name == "nt":
        try:
            import winreg
            for hive, subkey in (
                (winreg.HKEY_LOCAL_MACHINE, r"SYSTEM\CurrentControlSet\Control\Session Manager\Environment"),
                (winreg.HKEY_CURRENT_USER, r"Environment"),
            ):
                try:
                    with winreg.OpenKey(hive, subkey) as k:
                        val, _ = winreg.QueryValueEx(k, "Path")
                        for seg in str(val).split(";"):
                            seg = os.path.expandvars(seg.strip())
                            if seg:
                                extra_dirs.append(seg)
                except OSError:
                    pass
        except Exception:
            pass

    current = [p for p in os.environ.get("PATH", "").split(";") if p]
    seen = {os.path.normcase(p) for p in current}
    for d in extra_dirs:
        if d and os.path.isdir(d) and os.path.normcase(d) not in seen:
            current.append(d)
            seen.add(os.path.normcase(d))
    os.environ["PATH"] = ";".join(current)
    return os.environ["PATH"]


def detect_local_tools() -> dict[str, Any]:
    refresh_windows_path()
    tools: dict[str, Any] = {
        "python": sys.version.split()[0],
        "sqlite3": sqlite3.sqlite_version,
        "ffmpeg": shutil.which("ffmpeg") or "",
        "deno": shutil.which("deno") or "",
        "ollama": shutil.which("ollama") or "",
        "websocket_client": websocket is not None,
    }
    if not tools["ollama"]:
        fallback_ol = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
        if fallback_ol.is_file():
            tools["ollama"] = str(fallback_ol)
    return tools


def ensure_ollama_cpu(cfg: dict[str, Any], auto_start: bool = True) -> dict[str, Any]:
    """Dam bao Ollama (qwen2.5:1.5b) chay muot tren CPU-only tai 127.0.0.1:11434."""
    ai_cfg = cfg.get("ai_routing", {})
    base_url = ai_cfg.get("ollama_url", "http://127.0.0.1:11434").rstrip("/")
    preferred = ai_cfg.get("ollama_model", "qwen2.5:1.5b")

    def _probe() -> list[str] | None:
        try:
            r = requests.get(f"{base_url}/api/tags", timeout=1.8)
            if r.ok:
                return [m.get("name", "") for m in r.json().get("models", [])]
        except Exception:
            return None
        return None

    models = _probe()
    if models is not None:
        chosen = preferred if any(preferred in m for m in models) else (models[0] if models else "")
        return {"ok": bool(chosen), "model": chosen, "models": models, "started_now": False}

    if not auto_start:
        return {"ok": False, "model": "", "models": [], "started_now": False, "error": "Ollama offline"}

    tools = detect_local_tools()
    ollama_exe = tools.get("ollama", "")
    if not ollama_exe:
        return {"ok": False, "model": "", "models": [], "started_now": False, "error": "Ollama binary not found"}

    env = os.environ.copy()
    if ai_cfg.get("ollama_cpu_only", True):
        # Buoc CPU-only giup Ollama bo qua do GPU Vulkan/CUDA, khoi dong trong ~1 giay
        env["OLLAMA_LLM_LIBRARY"] = "cpu"
        env["OLLAMA_VULKAN"] = "false"
        env["CUDA_VISIBLE_DEVICES"] = "-1"
        env["OLLAMA_NUM_GPU"] = "0"

    try:
        creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        subprocess.Popen(
            [ollama_exe, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            env=env,
            creationflags=creationflags,
        )
        for _ in range(16):
            stopped, reason = is_emergency_stop_pressed()
            if stopped:
                return {"ok": False, "model": "", "models": [], "started_now": False, "error": reason}
            time.sleep(0.5)
            models = _probe()
            if models is not None:
                chosen = preferred if any(preferred in m for m in models) else (models[0] if models else "")
                return {"ok": bool(chosen), "model": chosen, "models": models, "started_now": True}
    except Exception as exc:
        return {"ok": False, "model": "", "models": [], "started_now": False, "error": str(exc)}

    return {"ok": False, "model": "", "models": [], "started_now": False, "error": "Ollama timeout"}


# ====================================================================================
# 3. CHUAN HOA NGON NGU TIENG VIET, CHONG TU MO COI & BAO VE DINH DANG DIEN THOAI
# ====================================================================================

NBSP = "\u00a0"

FORBIDDEN_PATTERNS = [
    re.compile(r"\bdấu\s+lớn\b", re.IGNORECASE),
    re.compile(r"\bdấu\s+nhỏ\b", re.IGNORECASE),
    re.compile(r"</?thought>", re.IGNORECASE),
    re.compile(r"->|=>"),
    re.compile(r"\*\*|__|\#\#\#"),
    re.compile(r"[<>]"),
]

CJK_RE = re.compile(r"[\u4e00-\u9fff\u3400-\u4dbf]")


def strip_vietnamese_accents(text: str) -> str:
    text = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", text)
    return "".join(ch for ch in nfkd if not unicodedata.combining(ch))


def format_for_tts(text: str) -> str:
    """Chuan hoa cach doc xAI thanh 'ich ay ai' khi ket noi TTS giong Viet."""
    clean = text.replace(NBSP, " ")
    clean = re.sub(r"\bKTCSxAI\b", "KTCS ích ây ai", clean)
    clean = re.sub(r"\bxAI\b", "ích ây ai", clean)
    return clean


def sanitize_reply_text(raw_text: str) -> str:
    """Loai bo ky hieu tho, markdown va cum tu suy luan tho khoi tin nhan Zalo."""
    text = (raw_text or "").replace("\r\n", "\n").replace("\r", "\n").strip()
    text = re.sub(r"<thought>.*?</thought>", " ", text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"\bdấu\s+lớn\b", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\bdấu\s+nhỏ\b", "", text, flags=re.IGNORECASE)
    text = text.replace("->", " sang ").replace("=>", " sang ")
    text = re.sub(r"[*_`#<>]", "", text)

    lines: list[str] = []
    for line in text.split("\n"):
        cleaned = re.sub(r"^\s*[-•]*\s*", lambda m: "• " if "•" in m.group(0) else "", line)
        cleaned = re.sub(r"[ \t]+", " ", cleaned).strip()
        if cleaned:
            lines.append(cleaned)
    return "\n".join(lines)


def lock_vietnamese_orphans(text: str) -> str:
    """
    Khoa tu mo coi tieng Viet cho man hinh dien thoai:
    - Dam bao moi dong (sau khi chia theo xuong dong) khong bao gio chi co 1 tu don le.
    - Noi 2 tu cuoi cua moi doan (khong phai URL don doc) bang non-breaking space (\u00a0)
      de khi tu dong xuong dong tren man hinh nho (36-44 ky tu), tu cuoi khong rot mot minh.
    """
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    locked: list[str] = []
    for para in paragraphs:
        # Giu lien so dien thoai voi tu dung truoc de khong rot so don le tren man hinh nho
        para = re.sub(r"\b(Zalo\s+OA|OA|Zalo)\s+(\+?8493333369|0935836868)\b", lambda m: f"{m.group(1)}{NBSP}{m.group(2)}", para)
        words = para.split(" ")
        if len(words) == 1 and locked:
            locked[-1] = f"{locked[-1]}{NBSP}{words[0]}"
            continue
        if len(words) >= 3 and not re.search(r"https?://\S+$", para):
            tail_pair = f"{words[-2]}{NBSP}{words[-1]}"
            if len(tail_pair) <= 32:
                para = " ".join(words[:-2] + [tail_pair])
        locked.append(para)
    return "\n".join(locked)


def simulate_mobile_wrap(text: str, width: int = 40) -> list[str]:
    """Mo phong xuong dong tren dien thoai, ton trong non-breaking space (\u00a0)."""
    wrapped_lines: list[str] = []
    for para in text.split("\n"):
        para = para.strip()
        if not para:
            continue
        tokens = para.split(" ")
        cur = ""
        for tok in tokens:
            if not cur:
                cur = tok
            elif len(cur) + 1 + len(tok) <= width:
                cur = f"{cur} {tok}"
            else:
                wrapped_lines.append(cur)
                cur = tok
        if cur:
            wrapped_lines.append(cur)
    return wrapped_lines


def check_mobile_quality(text: str, widths: tuple[int, ...] = (36, 40, 44)) -> dict[str, Any]:
    """Kiem tra chat luong tieng Viet UTF-8, chong tu mo coi va cam ky hieu tho."""
    issues: list[str] = []
    try:
        rt = text.encode("utf-8").decode("utf-8")
        utf8_ok = rt == text and "\ufffd" not in text
    except Exception:
        utf8_ok = False
    if not utf8_ok:
        issues.append("Loi ma hoa UTF-8")

    if CJK_RE.search(text):
        issues.append("Phat hien ky tu ngoai lai (CJK)")

    for pat in FORBIDDEN_PATTERNS:
        if pat.search(text):
            issues.append(f"Chua ky hieu/cum tu cam: {pat.pattern}")

    explicit_lines = [ln.strip() for ln in text.split("\n") if ln.strip()]
    for ln in explicit_lines:
        words = [w for w in ln.replace(NBSP, " ").split() if w]
        if len(words) < 2:
            issues.append(f"Dong qua ngan / mo coi: '{ln}'")

    orphan_widths: list[int] = []
    for w in widths:
        wrapped = simulate_mobile_wrap(text, width=w)
        # Kiem tra dong cuoi cua moi doan khi wrap: neu chi co 1 nhom tu va ngan khong co NBSP
        for idx, wl in enumerate(wrapped):
            visual_words = [x for x in wl.replace(NBSP, " ").split() if x]
            # Neu dong bi rot dung 1 tu don doc (khong co URL, khong co NBSP giu 2 tu)
            if len(visual_words) == 1 and "http" not in wl.lower():
                orphan_widths.append(w)
                issues.append(f"Rot tu mo coi o be rong {w}: '{wl}'")
                break

    has_parallelism = bool(re.search(r"\btừ\b.{3,48}\bsang\b", text, flags=re.IGNORECASE))
    return {
        "ok": len(issues) == 0,
        "utf8_ok": utf8_ok,
        "has_parallelism": has_parallelism,
        "line_count": len(explicit_lines),
        "char_count": len(text),
        "issues": issues,
    }


# ====================================================================================
# 4. SQLITE STATE, LOG VAN HANH & KHO TRI THUC (KTCS_KHO_TRI_THUC BRIDGE)
# ====================================================================================

class StateStore:
    """Luu tru SQLite UTF-8 chuan cho tuong tac, chong trung lich nhac, CDP audit & tri thuc."""

    def __init__(self, db_path: Path = DB_FILE):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=15)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _init_schema(self) -> None:
        with IO_LOCK, self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS interaction_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    learner_id TEXT NOT NULL,
                    incoming_text TEXT NOT NULL,
                    normalized_text TEXT NOT NULL,
                    matched_group TEXT NOT NULL,
                    match_source TEXT NOT NULL,
                    confidence REAL NOT NULL,
                    reply_text TEXT NOT NULL,
                    quality_ok INTEGER NOT NULL,
                    dry_run INTEGER NOT NULL,
                    status TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS reminder_dispatches (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    dedup_key TEXT NOT NULL UNIQUE,
                    milestone_id TEXT NOT NULL,
                    scheduled_date TEXT NOT NULL,
                    scheduled_time TEXT NOT NULL,
                    dispatched_at TEXT NOT NULL,
                    recipient_target TEXT NOT NULL,
                    message_text TEXT NOT NULL,
                    dry_run INTEGER NOT NULL,
                    status TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS oa_cdp_audits (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    checked_at TEXT NOT NULL,
                    cdp_port INTEGER NOT NULL,
                    tab_url TEXT NOT NULL,
                    tab_title TEXT NOT NULL,
                    auth_state TEXT NOT NULL,
                    dom_summary TEXT NOT NULL,
                    notes TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS knowledge_items (
                    item_key TEXT PRIMARY KEY,
                    topic_group TEXT NOT NULL,
                    title TEXT NOT NULL,
                    content TEXT NOT NULL,
                    source_module TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                """
            )

    def log_interaction(
        self,
        learner_id: str,
        incoming_text: str,
        normalized_text: str,
        matched_group: str,
        match_source: str,
        confidence: float,
        reply_text: str,
        quality_ok: bool,
        dry_run: bool,
        status: str,
    ) -> int:
        now_s = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with IO_LOCK, self._connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO interaction_logs (
                    created_at, learner_id, incoming_text, normalized_text,
                    matched_group, match_source, confidence, reply_text,
                    quality_ok, dry_run, status
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    now_s,
                    learner_id,
                    incoming_text,
                    normalized_text,
                    matched_group,
                    match_source,
                    float(confidence),
                    reply_text,
                    1 if quality_ok else 0,
                    1 if dry_run else 0,
                    status,
                ),
            )
            return int(cur.lastrowid or 0)

    def count_group_replies(self, matched_group: str) -> int:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT COUNT(*) AS c FROM interaction_logs WHERE matched_group = ?",
                (matched_group,),
            ).fetchone()
            return int(row["c"]) if row else 0

    def has_reminder_dispatched(self, dedup_key: str) -> bool:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT 1 FROM reminder_dispatches WHERE dedup_key = ?",
                (dedup_key,),
            ).fetchone()
            return row is not None

    def record_reminder_dispatch(
        self,
        dedup_key: str,
        milestone_id: str,
        scheduled_date: str,
        scheduled_time: str,
        recipient_target: str,
        message_text: str,
        dry_run: bool,
        status: str,
    ) -> bool:
        now_s = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with IO_LOCK, self._connect() as conn:
            try:
                conn.execute(
                    """
                    INSERT INTO reminder_dispatches (
                        dedup_key, milestone_id, scheduled_date, scheduled_time,
                        dispatched_at, recipient_target, message_text, dry_run, status
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        dedup_key,
                        milestone_id,
                        scheduled_date,
                        scheduled_time,
                        now_s,
                        recipient_target,
                        message_text,
                        1 if dry_run else 0,
                        status,
                    ),
                )
                return True
            except sqlite3.IntegrityError:
                return False

    def record_cdp_audit(
        self,
        cdp_port: int,
        tab_url: str,
        tab_title: str,
        auth_state: str,
        dom_summary: str,
        notes: str,
    ) -> None:
        now_s = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with IO_LOCK, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO oa_cdp_audits (
                    checked_at, cdp_port, tab_url, tab_title, auth_state, dom_summary, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (now_s, cdp_port, tab_url, tab_title, auth_state, dom_summary, notes),
            )

    def upsert_knowledge_item(
        self,
        item_key: str,
        topic_group: str,
        title: str,
        content: str,
        source_module: str,
    ) -> None:
        now_s = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with IO_LOCK, self._connect() as conn:
            conn.execute(
                """
                INSERT INTO knowledge_items (item_key, topic_group, title, content, source_module, updated_at)
                VALUES (?, ?, ?, ?, ?, ?)
                ON CONFLICT(item_key) DO UPDATE SET
                    topic_group=excluded.topic_group,
                    title=excluded.title,
                    content=excluded.content,
                    source_module=excluded.source_module,
                    updated_at=excluded.updated_at
                """,
                (item_key, topic_group, title, content, source_module, now_s),
            )

    def fetch_recent_summary(self, limit: int = 20) -> dict[str, Any]:
        with self._connect() as conn:
            interactions = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM interaction_logs ORDER BY id DESC LIMIT ?", (limit,)
                ).fetchall()
            ]
            reminders = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM reminder_dispatches ORDER BY id DESC LIMIT ?", (limit,)
                ).fetchall()
            ]
            audits = [
                dict(r)
                for r in conn.execute(
                    "SELECT * FROM oa_cdp_audits ORDER BY id DESC LIMIT ?", (limit,)
                ).fetchall()
            ]
            knowledge_count = conn.execute("SELECT COUNT(*) AS c FROM knowledge_items").fetchone()["c"]
        return {
            "interactions": interactions,
            "reminders": reminders,
            "audits": audits,
            "knowledge_count": int(knowledge_count),
        }


class KnowledgeWarehouseBridge:
    """
    Ket noi linh hoat voi ktcs_kho_tri_thuc / 1124_Kho_Tri_Thuc_V01.py (neu co tren may)
    cung kho tri thuc tich hop san cua he sinh thai Kiến Tạo Cuộc Sống xAI.
    """

    SEARCH_DIRS = [
        Path(os.environ.get("KTCS_REMOTE_DIR", os.path.dirname(os.path.abspath(__file__)))),
        Path(os.environ.get("KTCS_BASE_DIR", os.path.dirname(os.path.abspath(__file__)))),
        Path(os.path.dirname(os.path.abspath(__file__))),
        Path(os.path.expandvars(r"%USERPROFILE%\Downloads\00_ANTIGRAVITY\TRAIN THE TRAINERS")),
        _ktcs_portable_root(),
    ]

    BUILTIN_KNOWLEDGE = [
        (
            "ktcs_than_vrace",
            "than_khoe",
            "Nhịp chạy bộ sáng Vrace cho tuổi 38–58",
            "Giữ nhịp chạy chậm hoặc đi bộ đều 10–20 phút mỗi sáng trên Vrace (vrace.com.vn), không ép sức quá ngưỡng.",
        ),
        (
            "ktcs_tam_an_nhien",
            "tam_an",
            "Chuyển nhịp âu lo sang an nhiên",
            "Thở sâu ba nhịp, đặt điện thoại xuống 15 phút buổi tối để bảo toàn sự tĩnh tại giữa áp lực công việc và gia đình.",
        ),
        (
            "ktcs_tri_lenh_vang_ai",
            "tri_ai",
            "Công thức Lệnh Vàng AI 4 bước cho người bận rộn",
            "Nói với AI theo 4 ý gọn: Vai trò + Việc cần làm + Bối cảnh + Định dạng, thực hành 15 phút mỗi ngày cho nhàn thân.",
        ),
        (
            "ktcs_di_san_lich_hoc",
            "di_san",
            "Lịch sinh hoạt & Di sản KTCS xAI",
            "Học trực tuyến vào 20:00–22:00 tối Thứ Tư & Thứ Bảy hàng tuần, kết nối Tuấn Tử Tế qua Zalo OA +8493333369 và Zalo 0935836868.",
        ),
    ]

    def __init__(self, store: StateStore):
        self.store = store
        self.discovered_sources: list[str] = []

    def sync_knowledge(self) -> dict[str, Any]:
        for key, group, title, content in self.BUILTIN_KNOWLEDGE:
            self.store.upsert_knowledge_item(key, group, title, content, "ktcs_builtin_v01")

        found_files: list[Path] = []
        for root in self.SEARCH_DIRS:
            if not root.exists():
                continue
            for name in ("1124_Kho_Tri_Thuc_V01.py", "ktcs_kho_tri_thuc.py", "ktcs_kho_tri_thuc.json"):
                cand = root / name
                if cand.is_file():
                    found_files.append(cand)

        imported = 0
        for fpath in found_files:
            self.discovered_sources.append(str(fpath))
            if fpath.suffix.lower() == ".json":
                try:
                    raw = json.loads(fpath.read_text(encoding="utf-8"))
                    items = raw if isinstance(raw, list) else raw.get("items", [])
                    for idx, item in enumerate(items[:100]):
                        if isinstance(item, dict):
                            k = str(item.get("id") or f"ext_{fpath.stem}_{idx}")
                            g = str(item.get("group") or "di_san")
                            t = str(item.get("title") or "Tri thức KTCS")
                            c = str(item.get("content") or item.get("summary") or "")
                            if c:
                                self.store.upsert_knowledge_item(k, g, t, c, fpath.name)
                                imported += 1
                except Exception:
                    pass
            elif fpath.suffix.lower() == ".py":
                try:
                    spec = importlib.util.spec_from_file_location("ktcs_kho_tri_thuc_ext", str(fpath))
                    if spec and spec.loader:
                        mod = importlib.util.module_from_spec(spec)
                        spec.loader.exec_module(mod)
                        getter = getattr(mod, "get_knowledge_items", None) or getattr(mod, "export_items", None)
                        if callable(getter):
                            for idx, item in enumerate(list(getter())[:100]):
                                if isinstance(item, dict):
                                    self.store.upsert_knowledge_item(
                                        str(item.get("id") or f"py_{idx}"),
                                        str(item.get("group") or "di_san"),
                                        str(item.get("title") or "Tri thức KTCS"),
                                        str(item.get("content") or ""),
                                        fpath.name,
                                    )
                                    imported += 1
                except Exception:
                    pass

        return {
            "external_files": self.discovered_sources,
            "external_imported": imported,
            "builtin_seeded": len(self.BUILTIN_KNOWLEDGE),
        }


# ====================================================================================
# 5. BO KHOP TU KHOA THONG MINH (5 NHOM HOC VIEN 38-58 + OLLAMA CUC BO)
# ====================================================================================

@dataclass
class MatchResult:
    group: str
    group_label: str
    confidence: float
    match_source: str
    matched_terms: list[str] = field(default_factory=list)
    reply_text: str = ""
    quality: dict[str, Any] = field(default_factory=dict)


GROUP_LABELS = {
    "than_khoe": "Nhóm (a) Thân khỏe • Vrace & Nhịp sáng",
    "tam_an": "Nhóm (b) Tâm an • Gỡ áp lực & Bình an",
    "tri_ai": "Nhóm (c) Trí sáng • AI nhẹ nhàng 38–58",
    "di_san": "Nhóm (d) Di sản • Tri thức & Lịch học T4/T7",
    "chua_khop": "Nhóm (e) Từ khóa lạ • Kết nối mở tử tế",
}

# Moi rule: (regex_pattern, weight, label_hien_thi, require_accented_text)
KEYWORD_RULES: dict[str, list[tuple[str, float, str, bool]]] = {
    "than_khoe": [
        (r"(?<!\w)thân(?:\s+khỏe|\s+thể)?(?!\w)", 3.2, "thân", True),
        (r"(?<!\w)chạy\s*bộ(?!\w)", 3.5, "chạy bộ", True),
        (r"(?<!\w)sức\s*khỏe(?!\w)", 3.5, "sức khỏe", True),
        (r"(?<!\w)mệt\s*mỏi(?!\w)", 3.2, "mệt mỏi", True),
        (r"(?<!\w)(?:đi\s*bộ|thể\s*dục|đau\s*nhức|ngủ\s*ngon|buổi\s*sáng|uể\s*oải|khớp)(?!\w)", 2.6, "vận động", True),
        (r"(?<!\w)vrace(?:\.com\.vn)?(?!\w)", 4.0, "vrace", False),
        (r"(?<!\w)chay\s*bo(?!\w)", 3.2, "chay bo", False),
        (r"(?<!\w)suc\s*khoe(?!\w)", 3.2, "suc khoe", False),
        (r"(?<!\w)met\s*moi(?!\w)", 3.0, "met moi", False),
        (r"(?<!\w)(?:than\s+khoe|tap\s+the\s+duc|di\s+bo|dau\s+nhuc)(?!\w)", 2.8, "than khoe", False),
        (r"(?<!\w)than(?!\w)", 2.2, "than", False),
    ],
    "tam_an": [
        (r"(?<!\w)tâm(?:\s+an|\s+trạng|\s+tĩnh)?(?!\w)", 3.2, "tâm", True),
        (r"(?<!\w)bình\s*an(?!\w)", 3.6, "bình an", True),
        (r"(?<!\w)căng\s*thẳng(?!\w)", 3.6, "căng thẳng", True),
        (r"(?<!\w)gia\s*đình(?!\w)", 3.2, "gia đình", True),
        (r"(?<!\w)áp\s*lực(?!\w)", 3.6, "áp lực", True),
        (r"(?<!\w)(?:lo\s*âu|nóng\s*giận|muộn\s*phiền|vợ\s*chồng|con\s*cái|buồn\s*bã|nặng\s*lòng)(?!\w)", 2.8, "cảm xúc", True),
        (r"(?<!\w)binh\s*an(?!\w)", 3.2, "binh an", False),
        (r"(?<!\w)cang\s*thang(?!\w)", 3.2, "cang thang", False),
        (r"(?<!\w)gia\s*dinh(?!\w)", 2.9, "gia dinh", False),
        (r"(?<!\w)ap\s*luc(?!\w)", 3.2, "ap luc", False),
        (r"(?<!\w)(?:stress|lo\s+au|tam\s+an)(?!\w)", 3.0, "tam an", False),
        (r"(?<!\w)tam(?!\w)", 2.1, "tam", False),
    ],
    "tri_ai": [
        (r"(?<!\w)trí(?:\s+tuệ|\s+sáng|\s+nhớ)?(?!\w)", 3.0, "trí", True),
        (r"(?<!\w)không\s*rành\s*công\s*nghệ(?!\w)", 4.2, "không rành công nghệ", True),
        (r"(?<!\w)(?:mù\s*công\s*nghệ|ngại\s*công\s*nghệ|sợ\s*công\s*nghệ|lệnh\s*vàng|máy\s*tính|điện\s*thoại)(?!\w)", 3.2, "công nghệ", True),
        (r"(?<!\w)thực\s*hành(?!\w)", 3.0, "thực hành", True),
        (r"(?<!\w)khó(?:\s+hiểu|\s+quá|\s+dùng|\s+làm)?(?!\w)", 2.1, "khó", True),
        (r"(?<!\w)(?:chatgpt|gemini|prompt|tri\s*tue\s*nhan\s*tao|ung\s*dung\s*ai|hoc\s*ai|dung\s*ai|lam\s*chu\s*ai)(?!\w)", 3.6, "ai", False),
        (r"(?<!\w)khong\s*ranh\s*cong\s*nghe(?!\w)", 3.8, "khong ranh cong nghe", False),
        (r"(?<!\w)thuc\s*hanh(?!\w)", 2.8, "thuc hanh", False),
        (r"(?<!\w)(?:cong\s*nghe|may\s*tinh|dien\s*thoai)(?!\w)", 2.6, "cong nghe", False),
        (r"(?<!\w)tri(?!\w)", 2.2, "tri", False),
        (r"(?<!\w)kho(?!\w)", 2.0, "kho", False),
    ],
    "di_san": [
        (r"(?<!\w)di\s*sản(?!\w)", 3.8, "di sản", True),
        (r"(?<!\w)bài\s*giảng(?!\w)", 3.5, "bài giảng", True),
        (r"(?<!\w)tử\s*tế(?!\w)", 3.4, "tử tế", True),
        (r"(?<!\w)lịch\s*học(?!\w)", 3.8, "lịch học", True),
        (r"(?<!\w)(?:sách|khóa\s*học|đăng\s*ký|tài\s*liệu|thứ\s*tư|thứ\s*bảy)(?!\w)", 3.0, "học tập", True),
        (r"(?<!\w)di\s*san(?!\w)", 3.5, "di san", False),
        (r"(?<!\w)bai\s*giang(?!\w)", 3.2, "bai giang", False),
        (r"(?<!\w)tu\s*te(?!\w)", 3.0, "tu te", False),
        (r"(?<!\w)lich\s*hoc(?!\w)", 3.5, "lich hoc", False),
        (r"(?<!\w)(?:sach|khoa\s*hoc|dang\s*ky|zoom|ktcs|93333369|0935836868)(?!\w)", 2.8, "ktcs", False),
    ],
}


RESPONSE_TEMPLATES: dict[str, list[str]] = {
    "than_khoe": [
        (
            "Chào anh/chị thương mến, Tuấn Tử Tế nghe rõ nhịp mệt trong lời nhắn hôm nay.\n"
            "Tuổi 38–58 mình không cần chạy thật nhanh, chỉ cần giữ nhịp Thân khỏe đều đặn mỗi sáng — từ gồng gánh vội vàng, sang nhẹ nhàng bền bỉ.\n"
            "Sáng mai anh/chị thử đi bộ nhẹ hoặc chạy chậm 10–15 phút vừa sức rồi ghi nhận lên Vrace (vrace.com.vn) để tiếp sinh khí mới nhé.\n"
            "Cần bạn đồng hành giữ nhịp mỗi ngày, anh/chị nhắn Zalo OA +8493333369 (https://zalo.me/8493333369) hoặc Zalo 0935836868 cùng lớp mình ạ."
        ),
        (
            "Thương gửi anh/chị, một ngày bận rộn có thể làm đôi vai mỏi, nhưng đừng quên chăm lại ngôi nhà Thân mình nhé.\n"
            "Mình chọn vận động dịu êm mỗi sớm mai — từ mệt mỏi rã rời, sang khoan thai khỏe khoắn; bước chân nhỏ đều đặn còn quý hơn buổi tập nặng rồi bỏ dở.\n"
            "Hôm nay anh/chị thử uống ngụm nước ấm, vươn vai năm phút và hẹn nhịp chạy bộ Vrace (vrace.com.vn) sáng mai nha.\n"
            "Tuấn Tử Tế luôn sẵn sàng tiếp sức cùng anh/chị qua Zalo OA +8493333369 và Zalo 0935836868 ạ."
        ),
    ],
    "tam_an": [
        (
            "Chào anh/chị thương mến, giữa trăm bề công việc và gia đình ở tuổi 38–58, lòng mình có lúc chông chênh là điều rất dễ hiểu.\n"
            "Anh/chị cho phép mình chậm lại một nhịp tối nay nhé — từ rối bời âu lo, sang thảnh thơi an nhiên; từ tự trách gồng mình, sang trân trọng bản thân.\n"
            "Mình thử gác điện thoại 15 phút trước khi ngủ, hít sâu ba hơi thật êm để lòng lắng xuống, vì tâm có yên thì nhà mới ấm.\n"
            "Khi cần một khoảng lặng sẻ chia cùng cộng đồng Kiến Tạo Cuộc Sống xAI, anh/chị cứ nhắn Zalo OA +8493333369 hoặc Zalo 0935836868 cho Tuấn Tử Tế nha."
        ),
        (
            "Thương gửi anh/chị, áp lực công việc hay chuyện gia đình nhiều khi đến dồn dập, nhưng mình không phải đi một mình đâu ạ.\n"
            "Ta cùng đổi nhịp nhẹ lại từng chút một — từ nặng lòng căng thẳng, sang nhẹ nhõm bình an; giữ sự tử tế với chính mình trước rồi mọi việc sẽ dần thông.\n"
            "Ngay lúc này anh/chị hãy thả lỏng hai vai, uống một ngụm nước ấm và chọn đúng một việc nhỏ nhất để làm cho gọn thôi nhé.\n"
            "Cần lắng nghe hay gỡ rối thêm, anh/chị nhắn thẳng về Zalo OA +8493333369 (https://zalo.me/8493333369) hoặc Zalo 0935836868 ạ."
        ),
    ],
    "tri_ai": [
        (
            "Chào anh/chị, đừng ngại nếu mình thấy công nghệ còn mới mẻ; học viên tuổi 38–58 của lớp đều đi từ bước đầu rất chậm mà chắc — từ bỡ ngỡ e dè, sang làm chủ nhẹ nhàng.\n"
            "Mỗi ngày anh/chị chỉ cần mở điện thoại hoặc máy tính 15 phút theo đúng 3 bước: Chọn 1 việc mất thời gian nhất — Nhờ AI soạn theo Vai trò và Việc cần làm — Rà lại bằng kinh nghiệm sống của mình rồi dùng ngay cho nhàn thân.\n"
            "Không cần nhớ thuật ngữ phức tạp, cứ gõ bằng tiếng Việt tự nhiên như đang trò chuyện với một người trợ lý tận tâm vậy ạ.\n"
            "Muốn nhận bộ câu mẫu thực hành AI dễ hiểu từng bước, anh/chị nhắn Zalo OA +8493333369 hoặc Zalo 0935836868 để Tuấn Tử Tế gửi ngay nhé."
        ),
        (
            "Gửi anh/chị thương mến, học AI ở tuổi đi làm không phải để chạy đua kỹ thuật, mà để công việc nhẹ gánh và đầu óc thảnh thơi — từ loay hoay tốn sức, sang nhàn thân sáng trí.\n"
            "Anh/chị bắt đầu bằng 1 câu hỏi đơn giản ngay trên điện thoại: nhờ AI tóm tắt văn bản dài, viết tin nhắn lịch sự hay lập kế hoạch tuần cho gia đình.\n"
            "Làm đều mỗi ngày một thao tác nhỏ, chỉ sau vài tối thứ Tư và thứ Bảy thực hành cùng lớp là tay quen mắt sáng ngay ạ.\n"
            "Cần Tuấn Tử Tế cầm tay chỉ từng bước, anh/chị nhắn về Zalo OA +8493333369 (https://zalo.me/8493333369) hoặc Zalo 0935836868 nhé."
        ),
    ],
    "di_san": [
        (
            "Chào anh/chị thương mến, quý nhất ở tuổi 38–58 là chắt lọc trải nghiệm sống thành ngọn đèn trao lại — từ tri thức giữ cho riêng mình, sang di sản tử tế gửi trao nhiều thế hệ.\n"
            "Hệ sinh thái Kiến Tạo Cuộc Sống xAI sinh hoạt đều đặn vào 20:00–22:00 tối Thứ Tư và tối Thứ Bảy hàng tuần, kết hợp chạy bộ sáng Vrace (vrace.com.vn) và thực hành AI nhẹ nhàng ban ngày.\n"
            "Sách hay bài giảng khi được sống cùng mỗi ngày sẽ thành nếp nhà bền vững cho cả con cháu mai sau noi theo.\n"
            "Anh/chị bấm mở hỗ trợ trực tiếp từ Tuấn Tử Tế tại https://zalo.me/8493333369 (Zalo OA +8493333369) hoặc kết nối Zalo 0935836868 để nhận lịch và tài liệu mới nhất nhé."
        ),
        (
            "Thân chào anh/chị, cảm ơn anh/chị đã quan tâm tới hành trình sách, bài giảng và giá trị di sản sống của cộng đồng Kiến Tạo Cuộc Sống xAI.\n"
            "Lịch đào tạo chính thức diễn ra từ 20:00 đến 22:00 tối Thứ Tư và Thứ Bảy mỗi tuần — từ tích lũy âm thầm một mình, sang lan tỏa nếp sống Khỏe Thân, An Tâm, Sáng Trí cho cả gia đình.\n"
            "Anh/chị có thể lưu lại kênh Zalo OA +8493333369 (https://zalo.me/8493333369) và Zalo kết nối 0935836868 để nhận bài giảng, đường dẫn Zoom và đồng hành cùng Tuấn Tử Tế nhé."
        ),
    ],
    "chua_khop": [
        (
            "Chào anh/chị thương mến, Tuấn Tử Tế cùng kênh Zalo OA +8493333369 đã nhận được lời nhắn của anh/chị rồi ạ.\n"
            "Giữa nhịp sống bận rộn tuổi 38–58, mình luôn có thể dừng lại một nhịp nhẹ — từ vội vã chưa rõ lối, sang bình tâm chọn đúng điều mình cần.\n"
            "Hôm nay anh/chị đang muốn hỗ trợ thêm về giữ nhịp chạy bộ Vrace cho khỏe Thân, tìm sự bình an cho Tâm, làm quen AI cho sáng Trí hay nhận lịch học 20:00–22:00 tối Thứ Tư và Thứ Bảy ạ?"
        ),
    ],
}


class KeywordMatcherEngine:
    """Bo khop tu khoa da tang: Rule tieng Viet -> Kho tri thuc -> Ollama cuc bo -> Fallback am ap."""

    def __init__(self, cfg: dict[str, Any], store: StateStore, kb: KnowledgeWarehouseBridge):
        self.cfg = cfg
        self.store = store
        self.kb = kb

    @staticmethod
    def _has_ai_intent(original_text: str, unaccented_text: str) -> bool:
        if re.search(r"(?<!\w)AI(?!\w)", original_text):
            return True
        if re.search(
            r"(?<!\w)(?:tri\s*tue\s*nhan\s*tao|ung\s*dung\s*ai|hoc\s*ai|dung\s*ai|lam\s*chu\s*ai|hoi\s*ai|nho\s*ai|ai\s*kho|ai\s*de)(?!\w)",
            unaccented_text,
        ):
            return True
        return False

    def score_rules(self, incoming_text: str) -> tuple[str, float, list[str]]:
        raw = (incoming_text or "").strip()
        lower_acc = re.sub(r"\s+", " ", raw.lower())
        unacc = strip_vietnamese_accents(lower_acc)

        # Kiem tra dau tieng Viet de han che nham khi nguoi dung da go co dau chuan
        has_accents = lower_acc != unacc
        scores: dict[str, float] = {k: 0.0 for k in KEYWORD_RULES}
        matched_terms: dict[str, list[str]] = {k: [] for k in KEYWORD_RULES}

        if self._has_ai_intent(raw, unacc):
            scores["tri_ai"] += 3.6
            matched_terms["tri_ai"].append("AI")

        for group, rules in KEYWORD_RULES.items():
            for pattern, weight, label, need_accent in rules:
                if need_accent:
                    if re.search(pattern, lower_acc, flags=re.IGNORECASE):
                        scores[group] += weight
                        if label not in matched_terms[group]:
                            matched_terms[group].append(label)
                else:
                    # Voi cac tu ngan de nham ("than", "tam", "tri", "kho"), chi bat unaccented neu nguoi dung go khong dau
                    # hoac la tu khoa dac thu (vrace, chatgpt, ktcs, 93333369...)
                    is_ambiguous_short = label in {"than", "tam", "tri", "kho"}
                    if is_ambiguous_short and has_accents:
                        continue
                    if re.search(pattern, unacc, flags=re.IGNORECASE):
                        scores[group] += weight
                        if label not in matched_terms[group]:
                            matched_terms[group].append(label)

        best_group = max(scores, key=lambda g: scores[g])
        best_score = scores[best_group]
        if best_score < 2.0:
            return "chua_khop", best_score, []
        return best_group, best_score, matched_terms[best_group]

    def _query_ollama_local(self, incoming_text: str) -> tuple[str, str] | None:
        ai_cfg = self.cfg.get("ai_routing", {})
        if not ai_cfg.get("ollama_enabled", True):
            return None
        ol = ensure_ollama_cpu(self.cfg, auto_start=True)
        if not ol.get("ok"):
            return None

        model = ol["model"]
        base_url = ai_cfg.get("ollama_url", "http://127.0.0.1:11434").rstrip("/")
        timeout_s = int(ai_cfg.get("ollama_timeout_seconds", 18))

        prompt = (
            "Bạn là trợ lý Zalo OA của Tuấn Tử Tế (hệ sinh thái Kiến Tạo Cuộc Sống xAI, số +8493333369 / 0935836868), "
            "đồng hành với học viên đi làm tuổi 38-58.\n"
            "Phân loại lời nhắn sau vào ĐÚNG 1 nhóm: than_khoe, tam_an, tri_ai, di_san, chua_khop.\n"
            "Sau đó viết lời đáp tiếng Việt 100% (tuyệt đối không chêm chữ Hán hay tiếng Anh thừa, "
            "không viết dấu suy luận như 'dấu lớn', không dùng ký hiệu '>' hoặc '->' hoặc markdown '**').\n"
            "Giọng ấm áp, giàu nhịp điệu, có 1 cặp phép đối 'từ... sang...', ngắn gọn dễ đọc trên điện thoại, "
            "kết thúc bằng 1 câu hỏi mở nhẹ nhàng.\n"
            "Trả về ĐÚNG 2 dòng:\n"
            "NHOM: <tên_nhóm>\n"
            "TRA_LOI: <nội dung lời đáp>\n\n"
            f"Lời nhắn học viên: {incoming_text}"
        )
        try:
            r = requests.post(
                f"{base_url}/api/generate",
                json={
                    "model": model,
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.35, "num_predict": 180},
                },
                timeout=timeout_s,
            )
            if not r.ok:
                return None
            raw = (r.json().get("response") or "").strip()
            m_group = re.search(r"NHOM\s*:\s*(than_khoe|tam_an|tri_ai|di_san|chua_khop)", raw, flags=re.IGNORECASE)
            m_reply = re.search(r"TRA_LOI\s*:\s*(.+)", raw, flags=re.IGNORECASE | re.DOTALL)
            group = m_group.group(1).lower() if m_group else "chua_khop"
            reply = m_reply.group(1).strip() if m_reply else raw
            reply = sanitize_reply_text(reply)
            if CJK_RE.search(reply) or len(reply) < 50 or len(reply) > 560:
                return None
            if not re.search(r"\btừ\b.{3,48}\bsang\b", reply, flags=re.IGNORECASE):
                return None
            if "?" not in reply:
                reply = f"{reply}\nAnh/chị đang muốn Tuấn Tử Tế hỗ trợ thêm điểm nào trước ạ?"
            if "+8493333369" not in reply and "0935836868" not in reply:
                reply = f"{reply}\nKết nối trực tiếp cùng Tuấn Tử Tế qua Zalo OA +8493333369 hoặc Zalo 0935836868 nhé."
            reply = lock_vietnamese_orphans(reply)
            qual = check_mobile_quality(reply)
            if not qual["ok"]:
                return None
            return group, reply
        except Exception:
            return None

    def match_and_reply(
        self,
        incoming_text: str,
        learner_id: str = "guest_38_58",
        use_ollama: bool = True,
        dry_run: bool = True,
        record_log: bool = True,
    ) -> MatchResult:
        stopped, reason = is_emergency_stop_pressed()
        if stopped:
            raise KeyboardInterrupt(reason)

        norm = strip_vietnamese_accents(re.sub(r"\s+", " ", (incoming_text or "").strip().lower()))
        group, score, terms = self.score_rules(incoming_text)

        source = "rule"
        if group != "chua_khop":
            variants = RESPONSE_TEMPLATES[group]
            idx = self.store.count_group_replies(group) % len(variants)
            reply = lock_vietnamese_orphans(sanitize_reply_text(variants[idx]))
            confidence = min(0.99, round(0.65 + score * 0.06, 2))
        else:
            ollama_ans = self._query_ollama_local(incoming_text) if use_ollama else None
            if ollama_ans is not None:
                group, reply = ollama_ans
                source = "ollama_local"
                confidence = 0.78
            else:
                variants = RESPONSE_TEMPLATES["chua_khop"]
                reply = lock_vietnamese_orphans(sanitize_reply_text(variants[0]))
                source = "fallback_warm"
                confidence = 0.50

        quality = check_mobile_quality(reply)
        if not quality["ok"]:
            # Bao hiem tuyet doi: quay ve mau chuan da kiem dinh neu co loi phat sinh
            reply = lock_vietnamese_orphans(sanitize_reply_text(RESPONSE_TEMPLATES[group][0]))
            quality = check_mobile_quality(reply)

        if record_log:
            self.store.log_interaction(
                learner_id=learner_id,
                incoming_text=incoming_text,
                normalized_text=norm,
                matched_group=group,
                match_source=source,
                confidence=confidence,
                reply_text=reply,
                quality_ok=bool(quality["ok"]),
                dry_run=dry_run,
                status="DRY_RUN_LOGGED" if dry_run else "READY_DISPATCH",
            )

        return MatchResult(
            group=group,
            group_label=GROUP_LABELS.get(group, group),
            confidence=confidence,
            match_source=source,
            matched_terms=terms,
            reply_text=reply,
            quality=quality,
        )


# ====================================================================================
# 6. BO LAP LICH NHAC TU DONG CHONG TRUNG LAP (SQLITE + JSON)
# ====================================================================================

REMINDER_TEMPLATES: dict[str, str] = {
    "morning_vrace": (
        "Chào buổi sáng bình an từ Tuấn Tử Tế và Zalo OA +8493333369.\n"
        "Mời anh/chị tuổi 38–58 khởi động nhẹ để giữ nhịp Thân khỏe bền lâu — từ uể oải đầu ngày, sang khoan thai tràn sinh khí.\n"
        "Không cần chạy nhanh hay ép sức, chỉ cần 10–20 phút đi bộ hoặc chạy chậm rồi ghi nhận lên Vrace (vrace.com.vn) cùng đồng đội là đủ quý rồi ạ.\n"
        "Chúc anh/chị một ngày làm việc nhẹ nhàng; cần tiếp sức cứ nhắn Zalo OA +8493333369 hoặc Zalo 0935836868 nhé."
    ),
    "class_wed_sat": (
        "Nhắc hẹn yêu thương trước giờ sinh hoạt tối nay (20:00–22:00) cùng hệ sinh thái Kiến Tạo Cuộc Sống xAI.\n"
        "Mình thu xếp công việc sớm hơn một chút để bước vào lớp với tâm thế thảnh thơi — từ vội vã cả ngày, sang tĩnh tại sáng trí.\n"
        "Tối nay chúng ta cùng rèn nhịp Thân khỏe, Tâm an, ứng dụng AI dễ hiểu và giữ nếp di sản sống cùng Tuấn Tử Tế nhé.\n"
        "Cần nhận lại đường dẫn phòng học hoặc hỗ trợ kỹ thuật, anh/chị nhắn ngay Zalo OA +8493333369 hoặc Zalo 0935836868 ạ."
    ),
    "weekend_ai_legacy": (
        "Chào cuối tuần ấm áp từ Tuấn Tử Tế (Zalo OA +8493333369 • Zalo 0935836868).\n"
        "Cuối tuần là lúc nhẹ nhàng ôn lại một mẹo AI nho nhỏ và gieo một hạt di sản tri thức cho gia đình — từ tri thức cất giữ, sang giá trị trao truyền.\n"
        "Anh/chị thử dành 15 phút dùng AI soạn một bức thư cảm ơn, tóm tắt một trang sách hay ghi lại bài học sống gửi con cháu nhé.\n"
        "Hẹn gặp lại anh/chị vào nhịp học 20:00–22:00 tối Thứ Tư và Thứ Bảy cùng lớp Kiến Tạo Cuộc Sống xAI ạ."
    ),
}


class ReminderScheduler:
    """Bo lap lich nhac tu dong theo nhip song hoc vien 38-58, chong gui lap qua SQLite."""

    def __init__(self, cfg: dict[str, Any], store: StateStore):
        self.cfg = cfg
        self.store = store

    def update_milestone(
        self,
        milestone_id: str,
        enabled: bool | None = None,
        time_hhmm: str | None = None,
        window_minutes: int | None = None,
        weekdays: list[int] | None = None,
    ) -> dict[str, Any]:
        milestones = self.cfg.setdefault("reminders", {}).setdefault("milestones", {})
        if milestone_id not in milestones:
            raise KeyError(f"Khong tim thay moc lich nhac: {milestone_id}")
        item = milestones[milestone_id]
        if enabled is not None:
            item["enabled"] = bool(enabled)
        if time_hhmm is not None:
            if not re.match(r"^(?:[01]\d|2[0-3]):[0-5]\d$", time_hhmm):
                raise ValueError("Khung gio phai theo dinh dang HH:MM (VD: 05:30, 19:30)")
            item["time"] = time_hhmm
        if window_minutes is not None:
            item["window_minutes"] = max(5, min(720, int(window_minutes)))
        if weekdays is not None:
            item["weekdays"] = [int(d) for d in weekdays if 0 <= int(d) <= 6]
        save_config(self.cfg)
        return item

    @staticmethod
    def _is_due_now(now_dt: datetime, item: dict[str, Any]) -> bool:
        if now_dt.weekday() not in item.get("weekdays", []):
            return False
        hh, mm = [int(x) for x in str(item.get("time", "05:30")).split(":")]
        scheduled_dt = now_dt.replace(hour=hh, minute=mm, second=0, microsecond=0)
        window = int(item.get("window_minutes", 60))
        delta_min = (now_dt - scheduled_dt).total_seconds() / 60.0
        return -15.0 <= delta_min <= float(window)

    def run_cycle(
        self,
        now_dt: datetime | None = None,
        dry_run: bool | None = None,
        recipient_group: str = "cohort_38_58",
        force_milestone: str | None = None,
    ) -> list[dict[str, Any]]:
        current = now_dt or datetime.now()
        rem_cfg = self.cfg.get("reminders", {})
        is_dry = rem_cfg.get("dry_run_default", True) if dry_run is None else bool(dry_run)
        target_label = rem_cfg.get("recipient_target", "Zalo OA +8493333369")
        milestones = rem_cfg.get("milestones", {})
        results: list[dict[str, Any]] = []

        for mid, item in milestones.items():
            stopped, reason = is_emergency_stop_pressed()
            if stopped:
                results.append({"milestone_id": mid, "status": "STOPPED_EMERGENCY", "reason": reason})
                break

            if force_milestone and mid != force_milestone:
                continue

            if not item.get("enabled", True):
                results.append({"milestone_id": mid, "status": "SKIP_DISABLED", "title": item.get("title", mid)})
                continue

            if not force_milestone and not self._is_due_now(current, item):
                results.append({"milestone_id": mid, "status": "NOT_DUE", "time": item.get("time")})
                continue

            date_str = current.strftime("%Y-%m-%d")
            dedup_key = f"{mid}:{date_str}:{recipient_group}"
            if self.store.has_reminder_dispatched(dedup_key):
                results.append(
                    {
                        "milestone_id": mid,
                        "dedup_key": dedup_key,
                        "status": "SKIP_DUPLICATE",
                        "title": item.get("title", mid),
                    }
                )
                continue

            raw_msg = REMINDER_TEMPLATES.get(mid, REMINDER_TEMPLATES["morning_vrace"])
            msg = lock_vietnamese_orphans(sanitize_reply_text(raw_msg))
            qual = check_mobile_quality(msg)
            dispatch_status = "DRY_RUN_LOGGED" if is_dry else "READY_FOR_OA_SEND"

            inserted = self.store.record_reminder_dispatch(
                dedup_key=dedup_key,
                milestone_id=mid,
                scheduled_date=date_str,
                scheduled_time=str(item.get("time", "")),
                recipient_target=target_label,
                message_text=msg,
                dry_run=is_dry,
                status=dispatch_status,
            )
            results.append(
                {
                    "milestone_id": mid,
                    "dedup_key": dedup_key,
                    "status": dispatch_status if inserted else "SKIP_DUPLICATE",
                    "dry_run": is_dry,
                    "quality_ok": qual["ok"],
                    "message_preview": msg,
                }
            )
        return results


# ====================================================================================
# 7. DOI SOAT ZALO OA QUA CDP CONG 9230+ (DOM/SELECTOR, TU DUNG KHI CAN DANG NHAP)
# ====================================================================================

class ZaloOACDPBridge:
    """Doi soat tab Zalo OA qua Chrome CDP (9230+) bang DOM/Selector, cam click toa do tinh."""

    def __init__(self, cfg: dict[str, Any], store: StateStore):
        self.cfg = cfg
        self.store = store

    def inspect_ports(self, open_oa_if_missing: bool = False) -> list[dict[str, Any]]:
        cdp_cfg = self.cfg.get("cdp_audit", {})
        ports = cdp_cfg.get("ports", [9230, 9231, 9232, 9235, 9236])
        target_hosts = tuple(cdp_cfg.get("target_hosts", ["oa.zalo.me", "chat.zalo.me", "id.zalo.me"]))
        findings: list[dict[str, Any]] = []

        for port in ports:
            stopped, reason = is_emergency_stop_pressed()
            if stopped:
                findings.append({"port": port, "status": "STOPPED_EMERGENCY", "notes": reason})
                break
            try:
                resp = requests.get(f"http://127.0.0.1:{port}/json", timeout=1.5)
                if not resp.ok:
                    continue
                tabs = [t for t in resp.json() if t.get("type") == "page"]
            except Exception:
                findings.append({"port": port, "status": "PORT_OFFLINE", "tab_count": 0})
                continue

            zalo_tabs = [
                t
                for t in tabs
                if any(h in (t.get("url") or "").lower() for h in target_hosts)
            ]

            if not zalo_tabs and open_oa_if_missing and port == ports[0]:
                try:
                    default_url = cdp_cfg.get("default_oa_url", "https://oa.zalo.me/")
                    new_tab = requests.put(f"http://127.0.0.1:{port}/json/new?{default_url}", timeout=4)
                    if new_tab.ok:
                        time.sleep(2.5)
                        zalo_tabs = [new_tab.json()]
                except Exception:
                    pass

            if not zalo_tabs:
                self.store.record_cdp_audit(
                    cdp_port=int(port),
                    tab_url="",
                    tab_title="",
                    auth_state="NO_ZALO_TAB",
                    dom_summary=f"{len(tabs)} page tabs open",
                    notes="Khong can thiep tab khac",
                )
                findings.append(
                    {
                        "port": port,
                        "status": "NO_ZALO_TAB",
                        "open_tabs": len(tabs),
                    }
                )
                continue

            for tab in zalo_tabs:
                ws_url = tab.get("webSocketDebuggerUrl", "")
                t_url = tab.get("url", "")
                t_title = tab.get("title", "")
                auth_state, dom_summary = self._inspect_dom_via_ws(ws_url, t_url)
                self.store.record_cdp_audit(
                    cdp_port=int(port),
                    tab_url=t_url,
                    tab_title=t_title,
                    auth_state=auth_state,
                    dom_summary=dom_summary,
                    notes="Tu dung an toan neu can xac thuc" if auth_state == "AUTH_REQUIRED" else "DOM ready",
                )
                findings.append(
                    {
                        "port": port,
                        "url": t_url,
                        "title": t_title,
                        "auth_state": auth_state,
                        "dom_summary": dom_summary,
                    }
                )
        return findings

    @staticmethod
    def _inspect_dom_via_ws(ws_url: str, tab_url: str) -> tuple[str, str]:
        if "id.zalo.me" in tab_url.lower():
            return "AUTH_REQUIRED", "URL dang o trang xac thuc id.zalo.me -> tu dung an toan"
        if not ws_url or websocket is None:
            return "METADATA_ONLY", "WebSocket khong kha dung hoac thieu ws_url"

        ws = None
        try:
            ws = websocket.create_connection(ws_url, timeout=4)
            expr = r"""(() => {
                const bodyText = (document.body ? document.body.innerText : '').slice(0, 600);
                const hasLogin = /đăng nhập|quét mã qr|scan qr|xác thực|otp/i.test(bodyText)
                    || !!document.querySelector('input[type="password"], .qr-container, [data-testid*="qr"]');
                const inputs = document.querySelectorAll('[contenteditable="true"], textarea, [role="textbox"]').length;
                return JSON.stringify({
                    title: document.title,
                    hasLogin,
                    inputs,
                    sample: bodyText.replace(/\s+/g, ' ').slice(0, 160)
                });
            })()"""
            ws.send(json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": expr, "returnByValue": True}}))
            while True:
                msg = json.loads(ws.recv())
                if msg.get("id") == 1:
                    val = msg.get("result", {}).get("result", {}).get("value") or "{}"
                    info = json.loads(val)
                    auth = "AUTH_REQUIRED" if info.get("hasLogin") else "AUTHENTICATED"
                    return auth, f"inputs={info.get('inputs', 0)} | {info.get('sample', '')}"
        except Exception as exc:
            return "INSPECT_ERROR", str(exc)
        finally:
            if ws is not None:
                try:
                    ws.close()
                except Exception:
                    pass


# ====================================================================================
# 8. DONG BO HE SINH THAI (DI DONG TREN MOI MAY WINDOWS)
# ====================================================================================

def update_journal_snapshot(cfg: dict[str, Any], store: StateStore, tools: dict[str, Any], kb_info: dict[str, Any]) -> dict[str, Any]:
    summary = store.fetch_recent_summary(limit=25)
    payload = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "module": cfg.get("module_name"),
        "ecosystem": cfg.get("ecosystem"),
        "tools": tools,
        "knowledge_bridge": kb_info,
        "summary": summary,
    }
    atomic_write_json(JOURNAL_FILE, payload)
    return payload


def sync_ecosystem_mirrors(cfg: dict[str, Any]) -> list[str]:
    """Dong bo file nguon, cau hinh, .bat va journal giua cac thu muc KTCS di dong."""
    targets_cfg = cfg.get("sync_targets", {})
    src_dir = Path(targets_cfg.get("remote_chrome_dir", str(DATA_DIR)))
    mirror_dirs = [
        Path(targets_cfg.get("workspace_zalo_oa_dir", os.path.dirname(os.path.abspath(__file__)))),
        Path(targets_cfg.get("d_google_antigravity_dir", str(_ktcs_portable_root() / "Zalo_OA"))),
    ]
    sync_files = [
        "1125_Zalo_OA_Kich_Ban_V01.py",
        "1125_Zalo_OA_Kich_Ban_V01_config.json",
        "1125_Zalo_OA_Kich_Ban_V01_journal.json",
        "1125_CHAY_ZALO_OA_KICH_BAN_V01.bat",
    ]
    synced: list[str] = []
    for mdir in mirror_dirs:
        try:
            mdir.mkdir(parents=True, exist_ok=True)
            for fname in sync_files:
                src = src_dir / fname
                dst = mdir / fname
                if src.is_file() and src.resolve() != dst.resolve():
                    shutil.copy2(str(src), str(dst))
                    synced.append(str(dst))
        except Exception:
            pass
    return synced


# ====================================================================================
# 9. BANG DIEU KHIEN HTTP CUC BO (127.0.0.1:7893, /api/health, PREVIEW DIEN THOAI)
# ====================================================================================

DASHBOARD_HTML = r"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Zalo OA +8493333369 • KTCS xAI Control Hub</title>
<style>
  :root {
    --bg: #0f172a; --card: #1e293b; --soft: #334155; --text: #f8fafc;
    --muted: #cbd5e1; --accent: #10b981; --gold: #f59e0b; --danger: #ef4444;
  }
  * { box-sizing: border-box; }
  body { margin: 0; font-family: 'Segoe UI', Tahoma, sans-serif; background: var(--bg); color: var(--text); line-height: 1.5; }
  .wrap { max-width: 1120px; margin: 0 auto; padding: 20px; }
  .hero { background: linear-gradient(135deg, #064e3b, #1e293b); border: 1px solid #10b98155; border-radius: 16px; padding: 20px 24px; margin-bottom: 18px; }
  .hero h1 { margin: 0 0 6px; font-size: 1.45rem; color: #fef3c7; }
  .hero p { margin: 0; color: #d1fae5; font-size: 0.95rem; }
  .grid { display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 18px; }
  @media (max-width: 860px) { .grid { grid-template-columns: 1fr; } }
  .card { background: var(--card); border: 1px solid #475569; border-radius: 14px; padding: 18px; }
  .card h2 { margin: 0 0 12px; font-size: 1.1rem; color: #fde68a; }
  textarea, input { width: 100%; background: #0f172a; color: var(--text); border: 1px solid #475569; border-radius: 10px; padding: 10px 12px; font-size: 1rem; }
  .chips { display: flex; flex-wrap: wrap; gap: 8px; margin: 10px 0; }
  button { border: 0; border-radius: 10px; padding: 9px 14px; font-weight: 600; cursor: pointer; font-size: 0.92rem; }
  .btn-chip { background: #334155; color: #e2e8f0; }
  .btn-chip:hover { background: #475569; }
  .btn-primary { background: var(--accent); color: #052e16; }
  .btn-gold { background: var(--gold); color: #1f1300; }
  .phone-preview { background: #ffffff; color: #0f172a; border-radius: 22px; padding: 16px; max-width: 340px; border: 6px solid #334155; margin-top: 12px; font-size: 0.94rem; white-space: pre-wrap; word-break: normal; overflow-wrap: break-word; }
  .meta { font-size: 0.85rem; color: var(--muted); margin-top: 8px; }
  .row { display: flex; justify-content: space-between; align-items: center; gap: 10px; padding: 10px 0; border-bottom: 1px solid #334155; }
  .badge { display: inline-block; padding: 2px 8px; border-radius: 999px; font-size: 0.78rem; font-weight: 700; background: #065f46; color: #d1fae5; }
</style>
</head>
<body>
<div class="wrap">
  <div class="hero">
    <h1>Zalo OA +8493333369 • Kết nối 0935836868 • Kiến Tạo Cuộc Sống xAI</h1>
    <p>Hệ thống kịch bản từ khóa & lịch nhắc học viên 38–58 tuổi (Thân – Tâm – Trí – Di sản) • Dừng khẩn cấp: Ctrl + Shift + Q</p>
  </div>
  <div class="grid">
    <div class="card">
      <h2>1. Thử Khớp Từ Khóa & Xem Trước Màn Hình Điện Thoại</h2>
      <div class="chips">
        <button class="btn-chip" onclick="testSample('Sáng nay chạy bộ Vrace hơi mệt mỏi nhưng vẫn muốn giữ sức khỏe')">(a) Thân / Vrace</button>
        <button class="btn-chip" onclick="testSample('Áp lực gia đình và công việc làm tâm căng thẳng quá')">(b) Tâm / Bình an</button>
        <button class="btn-chip" onclick="testSample('Tôi 52 tuổi không rành công nghệ, học AI thấy khó thực hành')">(c) Trí / AI</button>
        <button class="btn-chip" onclick="testSample('Cho tôi xin lịch học tối Thứ Tư và sách giá trị di sản tử tế')">(d) Di sản / Lịch học</button>
        <button class="btn-chip" onclick="testSample('Chào anh Tuấn, hôm nay trời mát quá ạ')">(e) Từ khóa lạ</button>
      </div>
      <textarea id="msgInput" rows="3" placeholder="Nhập tin nhắn thử của học viên 38–58 tuổi..."></textarea>
      <div style="margin-top:10px; display:flex; gap:10px; flex-wrap:wrap;">
        <button class="btn-primary" onclick="runMatch()">Kiểm Tra Phản Hồi</button>
        <button class="btn-gold" onclick="runSimReminders()">Mô Phỏng Lịch Nhắc (Dry-Run)</button>
        <button class="btn-chip" onclick="runCdpAudit()">Đối Soát CDP 9230+</button>
      </div>
      <div id="matchMeta" class="meta"></div>
      <div id="phoneBox" class="phone-preview">Kết quả phản hồi sẽ hiển thị theo khổ màn hình điện thoại tại đây...</div>
    </div>
    <div class="card">
      <h2>2. Lịch Nhắc Tự Động & Trạng Thái Hệ Thống</h2>
      <div id="remindersList"></div>
      <h2 style="margin-top:16px;">3. Nhật Ký SQLite UTF-8 Gần Nhất</h2>
      <div id="logsBox" class="meta" style="max-height:260px; overflow:auto;"></div>
    </div>
  </div>
</div>
<script>
async function testSample(txt) {
  document.getElementById('msgInput').value = txt;
  await runMatch();
}
async function runMatch() {
  const text = document.getElementById('msgInput').value.trim();
  if (!text) return;
  const res = await fetch('/api/match', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({text, dry_run: true})
  });
  const data = await res.json();
  document.getElementById('matchMeta').innerHTML =
    `<span class="badge">${data.group_label}</span> Nguồn: <b>${data.match_source}</b> • Tin cậy: ${data.confidence} • Chuẩn di động không rớt từ mồ côi: <b>${data.quality.ok ? 'ĐẠT' : 'CẦN SỬA'}</b>`;
  document.getElementById('phoneBox').textContent = data.reply_text;
  await loadState();
}
async function runSimReminders() {
  const res = await fetch('/api/reminders/dry-run', {method: 'POST'});
  const data = await res.json();
  document.getElementById('phoneBox').textContent = JSON.stringify(data, null, 2);
  await loadState();
}
async function runCdpAudit() {
  const res = await fetch('/api/cdp-audit', {method: 'POST'});
  const data = await res.json();
  document.getElementById('phoneBox').textContent = JSON.stringify(data, null, 2);
  await loadState();
}
async function toggleMilestone(id, enabled) {
  await fetch('/api/reminders/config', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({milestone_id: id, enabled})
  });
  await loadState();
}
async function saveTime(id) {
  const timeVal = document.getElementById('time_' + id).value.trim();
  await fetch('/api/reminders/config', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({milestone_id: id, time: timeVal})
  });
  await loadState();
}
async function loadState() {
  const [remRes, logRes] = await Promise.all([fetch('/api/reminders'), fetch('/api/logs')]);
  const rem = await remRes.json();
  const logs = await logRes.json();
  const rEl = document.getElementById('remindersList');
  rEl.innerHTML = Object.entries(rem.milestones).map(([id, m]) => `
    <div class="row">
      <div style="flex:1;"><b>${m.title}</b><br><small>Thứ: ${m.weekdays.join(',')}</small></div>
      <input id="time_${id}" type="text" value="${m.time}" style="width:74px; text-align:center; padding:6px;">
      <button class="btn-chip" onclick="saveTime('${id}')">Lưu giờ</button>
      <button class="${m.enabled ? 'btn-primary' : 'btn-chip'}" onclick="toggleMilestone('${id}', ${!m.enabled})">
        ${m.enabled ? 'Đang BẬT' : 'Đang TẮT'}
      </button>
    </div>
  `).join('');
  document.getElementById('logsBox').innerHTML =
    `<div><b>Tương tác (${logs.interactions.length}):</b> ` +
    logs.interactions.slice(0, 5).map(x => `<div>• [${x.matched_group}/${x.match_source}] ${x.incoming_text.slice(0,48)}</div>`).join('') +
    `</div><div style="margin-top:8px;"><b>Lịch nhắc (${logs.reminders.length}):</b> ` +
    logs.reminders.slice(0, 5).map(x => `<div>• [${x.status}] ${x.dedup_key}</div>`).join('') +
    `</div>`;
}
loadState();
</script>
</body>
</html>
"""


def run_dashboard_server(cfg: dict[str, Any], store: StateStore, matcher: KeywordMatcherEngine, scheduler: ReminderScheduler, kb_info: dict[str, Any]) -> None:
    host = cfg.get("dashboard", {}).get("host", "127.0.0.1")
    port = int(cfg.get("dashboard", {}).get("port", 7893))

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, _fmt: str, *_args: Any) -> None:
            return

        def _send_json(self, code: int, payload: Any) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(body)

        def do_OPTIONS(self) -> None:
            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
            self.send_header("Access-Control-Allow-Headers", "Content-Type")
            self.end_headers()

        def do_GET(self) -> None:
            path = urlparse(self.path).path
            if path == "/api/health":
                stopped, reason = is_emergency_stop_pressed()
                self._send_json(
                    200,
                    {
                        "ok": not stopped,
                        "module": cfg.get("module_name"),
                        "zalo_oa": cfg["ecosystem"]["zalo_oa_phone_e164"],
                        "zalo_linked": cfg["ecosystem"]["zalo_linked_phone"],
                        "emergency_stop": stopped,
                        "stop_reason": reason,
                        "tools": detect_local_tools(),
                        "knowledge_bridge": kb_info,
                    },
                )
                return
            if path == "/api/reminders":
                self._send_json(200, cfg.get("reminders", {}))
                return
            if path == "/api/logs":
                self._send_json(200, store.fetch_recent_summary(limit=25))
                return
            if path in ("/", "/index.html"):
                body = DASHBOARD_HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            self._send_json(404, {"ok": False, "error": "Not found"})

        def do_POST(self) -> None:
            path = urlparse(self.path).path
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length > 0 else b"{}"
            try:
                body = json.loads(raw.decode("utf-8"))
            except Exception:
                self._send_json(400, {"ok": False, "error": "Invalid JSON"})
                return

            if path == "/api/match":
                res = matcher.match_and_reply(
                    incoming_text=str(body.get("text", "")),
                    learner_id=str(body.get("learner_id", "ui_tester")),
                    use_ollama=bool(body.get("use_ollama", True)),
                    dry_run=bool(body.get("dry_run", True)),
                )
                self._send_json(
                    200,
                    {
                        "group": res.group,
                        "group_label": res.group_label,
                        "confidence": res.confidence,
                        "match_source": res.match_source,
                        "matched_terms": res.matched_terms,
                        "reply_text": res.reply_text,
                        "quality": res.quality,
                    },
                )
                return

            if path == "/api/reminders/config":
                mid = str(body.get("milestone_id", ""))
                try:
                    updated = scheduler.update_milestone(
                        milestone_id=mid,
                        enabled=body.get("enabled"),
                        time_hhmm=body.get("time"),
                        window_minutes=body.get("window_minutes"),
                        weekdays=body.get("weekdays"),
                    )
                    self._send_json(200, {"ok": True, "milestone": updated})
                except Exception as exc:
                    self._send_json(400, {"ok": False, "error": str(exc)})
                return

            if path == "/api/reminders/dry-run":
                sim_now = datetime(2026, 11, 25, 19, 30)  # Thu Tu 19:30 truoc gio hoc 20:00
                out = scheduler.run_cycle(now_dt=sim_now, dry_run=True, recipient_group="ui_dry_run")
                self._send_json(200, {"ok": True, "simulated_at": sim_now.isoformat(), "results": out})
                return

            if path == "/api/cdp-audit":
                cdp = ZaloOACDPBridge(cfg, store)
                findings = cdp.inspect_ports(open_oa_if_missing=False)
                self._send_json(200, {"ok": True, "findings": findings})
                return

            self._send_json(404, {"ok": False, "error": "Not found"})

    server = ThreadingHTTPServer((host, port), Handler)
    server.timeout = 1.0
    print(f"[Zalo OA Hub] Dang chay tai http://{host}:{port}/ (Ctrl+Shift+Q hoac Ctrl+C de dung)")
    try:
        while True:
            stopped, reason = is_emergency_stop_pressed()
            if stopped:
                print(f"[EMERGENCY STOP] {reason}")
                break
            server.handle_request()
    finally:
        server.server_close()


# ====================================================================================
# 10. CONG KIEM CHUNG TOAN DIEN (--self-test) & CLI
# ====================================================================================

def run_self_test(
    cfg: dict[str, Any],
    store: StateStore,
    kb: KnowledgeWarehouseBridge,
    matcher: KeywordMatcherEngine,
    scheduler: ReminderScheduler,
    cdp: ZaloOACDPBridge,
) -> int:
    print("=== [SELF-TEST] BAT DAU KIEM CHUNG MO-DUN ZALO OA (+8493333369) ===")
    tools = detect_local_tools()
    print("1. Cong cu he thong:", json.dumps(tools, ensure_ascii=False))

    kb_info = kb.sync_knowledge()
    print("2. Kho tri thuc:", json.dumps(kb_info, ensure_ascii=False))

    ollama_info = ensure_ollama_cpu(cfg, auto_start=True)
    print("3. Ollama CPU-only:", json.dumps(ollama_info, ensure_ascii=False))

    test_cases = [
        ("than_khoe", "Sáng nay chạy bộ Vrace hơi mệt mỏi nhưng vẫn muốn giữ sức khỏe tuổi 48"),
        ("tam_an", "Công việc và gia đình áp lực quá làm tâm mình căng thẳng mất bình an"),
        ("tri_ai", "Tôi 53 tuổi không rành công nghệ, học AI thấy khó thực hành quá"),
        ("di_san", "Cho xin sách, bài giảng tử tế và lịch học để lại di sản cho con"),
        ("chua_khop", "Chào buổi trưa, có ai đang trực trang không cho mình hỏi thăm"),
        ("chua_khop", "Hôm nay trời mát mẻ quá, tạm biệt anh nhé"),
        ("than_khoe", "toi muon chay bo vrace giu suc khoe ma so met moi"),
    ]

    failed = 0
    print("4. Bo test khop tu khoa (5 nhom + tranh nham lan co dau/khong dau):")
    for expected_group, text in test_cases:
        res = matcher.match_and_reply(
            text,
            learner_id=f"selftest_{expected_group}",
            use_ollama=(expected_group == "chua_khop"),
            dry_run=True,
        )
        ok_group = res.group == expected_group
        ok_qual = bool(res.quality.get("ok"))
        ok_tts = "ích ây ai" in format_for_tts("KTCSxAI")
        status = "PASS" if (ok_group and ok_qual and ok_tts) else "FAIL"
        if status == "FAIL":
            failed += 1
        print(
            f"   [{status}] expected={expected_group} got={res.group} "
            f"source={res.match_source} qual={res.quality} | input='{text}'"
        )

    print("5. Mo phong lich nhac dry-run & kiem chung chong trung lap SQLite:")
    sim_tag = f"selftest_{int(time.time())}"
    sim_moments = [
        ("morning_vrace", datetime(2026, 11, 25, 5, 35)),   # Thu Tu 05:35
        ("class_wed_sat", datetime(2026, 11, 25, 19, 30)),  # Thu Tu 19:30
        ("class_wed_sat", datetime(2026, 11, 28, 19, 35)),  # Thu Bay 19:35
        ("weekend_ai_legacy", datetime(2026, 11, 29, 8, 45)),  # Chu Nhat 08:45
    ]
    for expected_mid, dt in sim_moments:
        first = scheduler.run_cycle(now_dt=dt, dry_run=True, recipient_group=sim_tag, force_milestone=expected_mid)
        second = scheduler.run_cycle(now_dt=dt, dry_run=True, recipient_group=sim_tag, force_milestone=expected_mid)
        s1 = first[0]["status"] if first else "EMPTY"
        s2 = second[0]["status"] if second else "EMPTY"
        q1 = first[0].get("quality_ok", False) if first else False
        ok = (s1 == "DRY_RUN_LOGGED") and (s2 == "SKIP_DUPLICATE") and q1
        if not ok:
            failed += 1
        print(f"   [{'PASS' if ok else 'FAIL'}] {expected_mid} @ {dt.strftime('%Y-%m-%d %H:%M')}: pass1={s1}, pass2={s2}, qual={q1}")

    print("6. Kiem tra doi soat CDP 9230+ (passive read-only):")
    cdp_findings = cdp.inspect_ports(open_oa_if_missing=False)
    print("   CDP findings:", json.dumps(cdp_findings, ensure_ascii=False))

    print("7. Kiem tra toan bo kho mau cau phan hoi & lich nhac (be rong 36/40/44):")
    for grp, variants in RESPONSE_TEMPLATES.items():
        for idx, tmpl in enumerate(variants):
            locked = lock_vietnamese_orphans(sanitize_reply_text(tmpl))
            q = check_mobile_quality(locked)
            if not (q["ok"] and q["has_parallelism"]):
                failed += 1
                print(f"   [FAIL] template {grp}[{idx}]: {q}")
    for mid, tmpl in REMINDER_TEMPLATES.items():
        locked = lock_vietnamese_orphans(sanitize_reply_text(tmpl))
        q = check_mobile_quality(locked)
        if not (q["ok"] and q["has_parallelism"]):
            failed += 1
            print(f"   [FAIL] reminder {mid}: {q}")
    if failed == 0:
        print("   [PASS] 100% mau cau & lich nhac dat chuan UTF-8, phep doi tu... sang..., khong rot tu mo coi")

    print("8. Truy van SQLite UTF-8 kiem chung luu tru tieng Viet:")
    summary = store.fetch_recent_summary(limit=10)
    utf8_checked = all(
        ("\ufffd" not in row["reply_text"] and "\ufffd" not in row["incoming_text"])
        for row in summary["interactions"]
    )
    print(
        f"   [{'PASS' if utf8_checked else 'FAIL'}] interactions={len(summary['interactions'])}, "
        f"reminders={len(summary['reminders'])}, knowledge={summary['knowledge_count']}, utf8_ok={utf8_checked}"
    )
    if not utf8_checked:
        failed += 1

    update_journal_snapshot(cfg, store, tools, kb_info)
    synced = sync_ecosystem_mirrors(cfg)
    print(f"9. Dong bo he sinh thai: {len(synced)} tep da dong bo.")
    print(f"=== KET THUC SELF-TEST: {'PASS 100%' if failed == 0 else f'FAIL ({failed})'} ===")
    return 0 if failed == 0 else 1


def build_arg_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Zalo OA (+8493333369) Kich ban & Lich nhac KTCS xAI")
    p.add_argument("--self-test", action="store_true", help="Chay toan bo bo kiem chung tu dong")
    p.add_argument("--match", type=str, default="", help="Thu khop 1 tin nhan hoc vien")
    p.add_argument("--no-ollama", action="store_true", help="Chi dung rule + fallback (bo qua Ollama)")
    p.add_argument("--schedule-sim", action="store_true", help="Chay mo phong lich nhac dry-run")
    p.add_argument("--toggle-reminder", nargs=2, metavar=("MILESTONE_ID", "on|off"), help="Bat/tat moc lich nhac")
    p.add_argument("--set-reminder-time", nargs=2, metavar=("MILESTONE_ID", "HH:MM"), help="Doi gio nhac")
    p.add_argument("--cdp-audit", action="store_true", help="Doi soat tab Zalo OA qua CDP 9230+")
    p.add_argument("--open-oa", action="store_true", help="Mo https://oa.zalo.me/ tren cong 9230 neu chua co tab")
    p.add_argument("--sync", action="store_true", help="Dong bo sang thu muc Zalo OA workspace di dong")
    p.add_argument("--serve", action="store_true", help="Bat may chu dieu khien cuc bo 127.0.0.1:7893")
    p.add_argument("--port", type=int, default=0, help="Cong may chu cuc bo (mac dinh 7893)")
    return p


def main() -> int:
    args = build_arg_parser().parse_args()
    cfg = load_config()
    if args.port > 0:
        cfg.setdefault("dashboard", {})["port"] = args.port

    store = StateStore(DB_FILE)
    kb = KnowledgeWarehouseBridge(store)
    kb_info = kb.sync_knowledge()
    matcher = KeywordMatcherEngine(cfg, store, kb)
    scheduler = ReminderScheduler(cfg, store)
    cdp = ZaloOACDPBridge(cfg, store)

    if args.toggle_reminder:
        mid, state = args.toggle_reminder
        updated = scheduler.update_milestone(mid, enabled=state.lower() in ("on", "true", "1", "bat"))
        print(json.dumps({"ok": True, "milestone_id": mid, "updated": updated}, ensure_ascii=False, indent=2))
        sync_ecosystem_mirrors(cfg)
        return 0

    if args.set_reminder_time:
        mid, hhmm = args.set_reminder_time
        updated = scheduler.update_milestone(mid, time_hhmm=hhmm)
        print(json.dumps({"ok": True, "milestone_id": mid, "updated": updated}, ensure_ascii=False, indent=2))
        sync_ecosystem_mirrors(cfg)
        return 0

    if args.match:
        res = matcher.match_and_reply(args.match, use_ollama=not args.no_ollama, dry_run=True)
        print(json.dumps(res.__dict__, ensure_ascii=False, indent=2))
        update_journal_snapshot(cfg, store, detect_local_tools(), kb_info)
        return 0

    if args.schedule_sim:
        res = scheduler.run_cycle(dry_run=True)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        update_journal_snapshot(cfg, store, detect_local_tools(), kb_info)
        return 0

    if args.cdp_audit:
        res = cdp.inspect_ports(open_oa_if_missing=args.open_oa)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        update_journal_snapshot(cfg, store, detect_local_tools(), kb_info)
        return 0

    if args.sync:
        update_journal_snapshot(cfg, store, detect_local_tools(), kb_info)
        synced = sync_ecosystem_mirrors(cfg)
        print(json.dumps({"ok": True, "synced": synced}, ensure_ascii=False, indent=2))
        return 0

    if args.self_test:
        return run_self_test(cfg, store, kb, matcher, scheduler, cdp)

    if args.serve:
        ensure_ollama_cpu(cfg, auto_start=True)
        update_journal_snapshot(cfg, store, detect_local_tools(), kb_info)
        sync_ecosystem_mirrors(cfg)
        run_dashboard_server(cfg, store, matcher, scheduler, kb_info)
        return 0

    # Mac dinh neu go khong tham so: chay self-test an toan
    return run_self_test(cfg, store, kb, matcher, scheduler, cdp)


if __name__ == "__main__":
    raise SystemExit(main())

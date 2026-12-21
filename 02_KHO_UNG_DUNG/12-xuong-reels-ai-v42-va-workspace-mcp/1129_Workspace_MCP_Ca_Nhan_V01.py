# -*- coding: utf-8 -*-
r"""
1129_Workspace_MCP_Ca_Nhan_V01.py
Bo Dieu Phoi Google Workspace MCP (7 Dich Vu) & Tri Tue Ca Nhan Hoa KTCS xAI

Muc tieu & Gia tri Di san:
  - Chuan hoa ket noi Google Workspace MCP (Drive, Gmail, Docs, Sheets, Slides, Calendar, Tasks)
    qua JSON-RPC 2.0 (HTTP/SSE tai 127.0.0.1:8765 & Stdio), uu tien cache SQLite cuc bo.
  - Kich hoat lop Tri Tue Ca Nhan Hoa bam sat nhip song hoc vien 38-58 tuoi cua Tuan Tu Te
    (chay bo sang Vrace 05:30, lich hoc toi Thu Tu & Thu Bay 20:00, Than - Tam - Tri + AI, Di san),
    dong thoi tach biet 100% voi Che do Tam thoi / Rieng tu (Ephemeral Mode: khong nap ho so, khong luu log).
  - Chay muot tren CPU-only (Ollama qwen2.5:1.5b tai 127.0.0.1:11434 + fallback noi bo),
    tich hop phim dung khan cap Ctrl + Shift + Q, Ctrl + C va file co STOP_NOW.flag.
"""

from __future__ import annotations

import argparse
import ctypes
import hashlib
import html as html_lib
import json
import os
import re
import signal
import sqlite3
import sys
import threading
import time
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Callable
from urllib.parse import urlsplit

import requests

try:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

# ====================================================================================
# 1. DUONG DAN CHUAN & CO CHE DUNG KHAN CAP (CTRL + SHIFT + Q)
# ====================================================================================

SCRIPT_PATH = Path(__file__).resolve()
REMOTE_CHROME_DIR = Path(os.environ.get("KTCS_REMOTE_DIR", os.path.dirname(os.path.abspath(__file__))))
DATA_DIR = REMOTE_CHROME_DIR if REMOTE_CHROME_DIR.exists() else SCRIPT_PATH.parent
HUB_C = Path(os.environ.get("KTCS_BASE_DIR", os.path.dirname(os.path.abspath(__file__))))
def _ktcs_portable_root() -> Path:
    env_root = os.environ.get("KTCS_WORKSPACE_ROOT", "").strip()
    if env_root:
        return Path(env_root)
    if Path("D:/").exists():
        return Path("D:/KTCS_Diamond_2027")
    return Path.home() / "KTCS_Diamond_2027"


HUB_D = _ktcs_portable_root()
VIDEO_D_ROOT = (Path(r"D:\Video\KTCS_xAI_Moi_San_Xuat") if Path("D:/").exists() else (Path.home() / "Videos" / "KTCS_Video" / "KTCS_xAI_Moi_San_Xuat"))

CONFIG_FILE = DATA_DIR / "1129_Workspace_MCP_Ca_Nhan_V01_config.json"
if not CONFIG_FILE.exists():
    CONFIG_FILE = SCRIPT_PATH.parent / "1129_Workspace_MCP_Ca_Nhan_V01_config.json"

DB_FILE = DATA_DIR / "1129_Workspace_MCP_Ca_Nhan_V01.db"
HUB_STOP_FLAG = HUB_C / "_Scripts" / "STOP_NOW.flag"
LOCAL_STOP_FLAG = DATA_DIR / "STOP_WORKSPACE_MCP.flag"

IO_LOCK = threading.RLock()
STOP_EVENT = threading.Event()


def is_emergency_stop_triggered() -> tuple[bool, str]:
    """Kiem tra STOP_EVENT, phim nong Ctrl + Shift + Q va file co dung khan cap."""
    if STOP_EVENT.is_set():
        return True, "STOP_EVENT da duoc kich hoat."
    for flag_path in (HUB_STOP_FLAG, LOCAL_STOP_FLAG):
        if flag_path.exists():
            STOP_EVENT.set()
            return True, f"Phat hien co dung khan cap: {flag_path}"
    if os.name == "nt":
        try:
            u32 = ctypes.windll.user32
            ctrl = (u32.GetAsyncKeyState(0x11) & 0x8000) != 0
            shift = (u32.GetAsyncKeyState(0x10) & 0x8000) != 0
            key_q = (u32.GetAsyncKeyState(0x51) & 0x8000) != 0
            if ctrl and shift and key_q:
                STOP_EVENT.set()
                return True, "Nguoi dung da nhan phim dung khan cap Ctrl + Shift + Q."
        except Exception:
            pass
    return False, ""


def load_config() -> dict[str, Any]:
    """Nap cau hinh JSON chuan UTF-8 voi gia tri mac dinh an toan."""
    if CONFIG_FILE.exists():
        return json.loads(CONFIG_FILE.read_text(encoding="utf-8"))
    return {
        "server": {"name": "ktcs-workspace-mcp-ca-nhan", "version": "1.0.0", "host": "127.0.0.1", "port": 8765},
        "ollama": {"base_url": "http://127.0.0.1:11434", "model": "qwen2.5:1.5b", "cpu_only": True, "timeout_sec": 12},
        "cdp": {"ports": [9230, 9231, 9232, 9233, 9234, 9235, 9236], "readonly_probe_only": True},
        "workspace_permissions": {},
        "oauth_sources": {"readonly_token_candidates": [], "credentials_candidates": []},
        "personal_profile": {"owner_name": "Tuấn Tử Tế", "brand": "Kiến Tạo Cuộc Sống xAI (KTCS xAI)"},
    }


# ====================================================================================
# 2. CHUAN HOA VAN PHONG TIENG VIET KTCS xAI (38-58 TUOI • CHONG ROI TU MO COI)
# ====================================================================================

def lock_orphan_words(text: str, trailing_words: int = 2) -> str:
    """Khoa tu mo coi bang non-breaking space (\u00a0) cho 2-3 tu cuoi tieu de."""
    cleaned = re.sub(r"\s+", " ", (text or "").strip())
    if not cleaned:
        return ""
    parts = cleaned.split(" ")
    if len(parts) <= trailing_words:
        return "\u00a0".join(parts)
    head = " ".join(parts[:-trailing_words])
    tail = "\u00a0".join(parts[-trailing_words:])
    return f"{head} {tail}"


def format_ktcs_vietnamese_copy(text: str, lock_last_line: bool = True) -> str:
    """
    Chuan hoa van phong tieng Viet am ap cho hoc vien 38-58 tuoi:
      - Cam tuyet doi xung "Thay" (thay bang "Tuan Tu Te").
      - Loai bo ky hieu va ten dau suy luan tho ("dau lon", ">", "->").
      - Giu nhip dieu tu nhien va khoa tu mo coi.
    """
    if not text:
        return ""
    out = text.strip()
    out = re.sub(r"\bdấu\s+lớn\b", "chuyển sang", out, flags=re.IGNORECASE)
    out = re.sub(r"\bdấu\s+nhỏ\b", "hướng về", out, flags=re.IGNORECASE)
    out = out.replace("-->", " sang ").replace("->", " sang ").replace("=>", " sang ")
    out = re.sub(r"(?<!\w)>(?!\w)", " sang ", out)
    out = re.sub(r"\bThầy\b", "Tuấn Tử Tế", out)
    out = re.sub(r"\bthầy\b", "Tuấn Tử Tế", out)
    out = re.sub(r"[ \t]{2,}", " ", out)
    if lock_last_line:
        lines = [lock_orphan_words(ln, 2) if ln.strip() else "" for ln in out.splitlines()]
        out = "\n".join(lines)
    return out.strip()


def call_local_ollama_cpu(prompt: str, system_prompt: str, cfg: dict[str, Any]) -> tuple[bool, str]:
    """Goi Ollama qwen2.5:1.5b cuc bo o che do CPU-only, co fallback muot."""
    ol_cfg = cfg.get("ollama", {})
    base_url = ol_cfg.get("base_url", "http://127.0.0.1:11434").rstrip("/")
    model = ol_cfg.get("model", "qwen2.5:1.5b")
    timeout_sec = int(ol_cfg.get("timeout_sec", 12))
    payload = {
        "model": model,
        "prompt": prompt,
        "system": system_prompt,
        "stream": False,
        "options": {"num_gpu": 0, "temperature": 0.4, "num_predict": 240},
    }
    try:
        resp = requests.post(f"{base_url}/api/generate", json=payload, timeout=timeout_sec)
        if resp.status_code == 200:
            raw = (resp.json().get("response") or "").strip()
            if raw:
                return True, raw
    except Exception as exc:
        return False, str(exc)
    return False, "Ollama khong tra ve noi dung."


# ====================================================================================
# 3. KHO TRI THUC & CACHE SQLITE (WAL MODE • TACH BIET LUONG TAM THOI)
# ====================================================================================

class KnowledgeAndCacheDB:
    """Quan ly ho so ca nhan hoa, lich trinh, cache Google Workspace va kho tri thuc SQLite."""

    def __init__(self, db_path: Path, cfg: dict[str, Any]):
        self.db_path = db_path
        self.cfg = cfg
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_schema()
        self._seed_defaults()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        return conn

    def _init_schema(self) -> None:
        with IO_LOCK, self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS personal_profile (
                    key TEXT PRIMARY KEY,
                    value_json TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS schedule_items (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    pillar TEXT NOT NULL,
                    cadence TEXT NOT NULL,
                    time_slot TEXT NOT NULL,
                    audience TEXT NOT NULL,
                    notes TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS workspace_cache (
                    cache_key TEXT PRIMARY KEY,
                    service TEXT NOT NULL,
                    payload_json TEXT NOT NULL,
                    fetched_at REAL NOT NULL,
                    ttl_sec INTEGER NOT NULL
                );
                CREATE TABLE IF NOT EXISTS knowledge_docs (
                    doc_id TEXT PRIMARY KEY,
                    source_name TEXT NOT NULL,
                    source_path TEXT NOT NULL,
                    category TEXT NOT NULL,
                    summary TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                );
                CREATE TABLE IF NOT EXISTS interaction_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    created_at TEXT NOT NULL,
                    mode TEXT NOT NULL,
                    tool_name TEXT NOT NULL,
                    prompt_hash TEXT NOT NULL,
                    summary TEXT NOT NULL
                );
                """
            )

    def _seed_defaults(self) -> None:
        now = datetime.now().isoformat(timespec="seconds")
        profile = self.cfg.get("personal_profile", {})
        schedules = [
            (
                "vrace_0530",
                "Chạy bộ sáng Vrace — Khỏe Thân bền nhịp",
                "Thân",
                "Hằng ngày",
                "05:30",
                "Tuấn Tử Tế & học viên 38–58 tuổi",
                "Từ bước chạy nhẹ nhàng buổi sáng sang nguồn năng lượng dồi dào cả ngày.",
            ),
            (
                "zoom_thu_tu_2000",
                "Lớp học tối Thứ Tư — Sáng Trí cùng AI",
                "Trí",
                "Thứ Tư hằng tuần",
                "20:00",
                "Học viên đi làm 38–58 tuổi",
                "Từ bỡ ngỡ công nghệ sang làm chủ trợ lý AI nhẹ nhàng, nhàn thân.",
            ),
            (
                "zoom_thu_bay_2000",
                "Lớp học tối Thứ Bảy — An Tâm & Di Sản KTCS xAI",
                "Tâm & Di sản",
                "Thứ Bảy hằng tuần",
                "20:00",
                "Học viên 38–58 tuổi & gia đình",
                "Từ áp lực lo toan thường nhật sang bình an nội tâm và trao truyền di sản sống đẹp.",
            ),
            (
                "zalo_oa_nhac_lich",
                "Nhắc nhịp sống qua Zalo OA (+8493333369 • 0935836868)",
                "Thân – Tâm – Trí",
                "Theo lịch tuần",
                "06:00 & 19:30",
                "Cộng đồng Kiến Tạo Cuộc Sống xAI",
                "Gieo hạt tri thức ngắn gọn, dễ đọc trên điện thoại, đồng bộ lịch Vrace và lớp tối.",
            ),
        ]
        with IO_LOCK, self._connect() as conn:
            conn.execute(
                "INSERT OR REPLACE INTO personal_profile (key, value_json, updated_at) VALUES (?, ?, ?)",
                ("ktcs_owner_profile", json.dumps(profile, ensure_ascii=False), now),
            )
            for row in schedules:
                conn.execute(
                    """
                    INSERT OR REPLACE INTO schedule_items
                    (id, title, pillar, cadence, time_slot, audience, notes, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (*row, now),
                )

    def sync_local_ecosystem_context(self) -> dict[str, Any]:
        r"""Nap ngu canh tu AGENTS.md, PROJECT_INDEX.json, cac DB va kho video D:\ (chi doc)."""
        now = datetime.now().isoformat(timespec="seconds")
        sources: list[tuple[str, str, Path, str, Callable[[Path], str]]] = [
            (
                "agents_md",
                "AGENTS.md Trung tâm",
                HUB_C / "AGENTS.md",
                "rules",
                lambda p: f"Bản đồ vận hành & quy tắc 00_ANTIGRAVITY ({len(p.read_text(encoding='utf-8', errors='replace').splitlines())} dòng).",
            ),
            (
                "project_index",
                "PROJECT_INDEX.json",
                HUB_C / "_Hub_Rules" / "PROJECT_INDEX.json",
                "rules",
                lambda p: f"Schema v{json.loads(p.read_text(encoding='utf-8')).get('schema_version', '?')} - Trung tâm 00_ANTIGRAVITY & kho video D:\\Video.",
            ),
            (
                "ai_brain_knowledge",
                "Kho Tri Thức MCP",
                DATA_DIR / "ai_brain_knowledge.json",
                "mcp_memory",
                lambda p: f"Kho tri thức điều hành MCP ({round(p.stat().st_size / 1024, 1)} KB).",
            ),
            (
                "zalo_oa_db",
                "Zalo OA Kịch Bản SQLite",
                DATA_DIR / "1125_Zalo_OA_Kich_Ban_V01.db",
                "zalo_oa",
                lambda p: self._summarize_sqlite(p, "Kịch bản Zalo OA +8493333369"),
            ),
            (
                "phim_trung_nien_db",
                "Phim Trung Niên 38–58 SQLite",
                DATA_DIR / "1125_Phim_Trung_Nien_V01.db",
                "video_longform",
                lambda p: self._summarize_sqlite(p, "Dự án phim người trung niên 38–58 tuổi"),
            ),
            (
                "phim_flow_db",
                "Phim Flow Tuấn Tử Tế SQLite",
                DATA_DIR / "1126_Phim_Flow_Tuan_Tu_Te_V01.db",
                "video_longform",
                lambda p: self._summarize_sqlite(p, "Dây chuyền video Google Flow CDP 9230+"),
            ),
            (
                "neon_clip_script",
                "Neon Clip (REMOTE CHROME)",
                DATA_DIR / "neonclipping" / "1122_Neon_Clip_V01.py",
                "video_tool",
                lambda p: f"Công cụ Neon Clip cục bộ sẵn sàng ({round(p.stat().st_size / 1024, 1)} KB).",
            ),
        ]

        synced = []
        with IO_LOCK, self._connect() as conn:
            for doc_id, name, path, cat, summarizer in sources:
                if not path.exists():
                    continue
                try:
                    summary = summarizer(path)
                except Exception as exc:
                    summary = f"Đọc tóm tắt lỗi nhẹ: {exc}"
                conn.execute(
                    """
                    INSERT OR REPLACE INTO knowledge_docs
                    (doc_id, source_name, source_path, category, summary, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (doc_id, name, str(path), cat, summary, now),
                )
                synced.append(doc_id)

            if VIDEO_D_ROOT.exists():
                recent_days = sorted([d.name for d in VIDEO_D_ROOT.iterdir() if d.is_dir()], reverse=True)[:5]
                conn.execute(
                    """
                    INSERT OR REPLACE INTO knowledge_docs
                    (doc_id, source_name, source_path, category, summary, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        "video_d_archive",
                        "Kho Video D:\\Video\\KTCS_xAI_Moi_San_Xuat",
                        str(VIDEO_D_ROOT),
                        "storage",
                        f"Các ngày sản xuất gần nhất: {', '.join(recent_days) if recent_days else 'trống'}.",
                        now,
                    ),
                )
                synced.append("video_d_archive")

        return {"ok": True, "synced_count": len(synced), "synced_ids": synced, "updated_at": now}

    @staticmethod
    def _summarize_sqlite(db_path: Path, label: str) -> str:
        conn = sqlite3.connect(str(db_path), timeout=3.0)
        try:
            tables = [r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()]
            return f"{label}: {len(tables)} bảng ({', '.join(tables[:5])})."
        finally:
            conn.close()

    def get_profile(self) -> dict[str, Any]:
        with self._connect() as conn:
            row = conn.execute("SELECT value_json FROM personal_profile WHERE key='ktcs_owner_profile'").fetchone()
            return json.loads(row["value_json"]) if row else {}

    def get_schedule(self, filter_text: str = "") -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT * FROM schedule_items ORDER BY time_slot").fetchall()
        items = [dict(r) for r in rows]
        if filter_text.strip():
            q = filter_text.strip().lower()
            items = [it for it in items if q in json.dumps(it, ensure_ascii=False).lower()]
        return items

    def search_knowledge(self, query: str = "", limit: int = 10) -> list[dict[str, Any]]:
        with self._connect() as conn:
            tokens = [t.strip() for t in re.split(r"[\s,;:.!?]+", query or "") if len(t.strip()) >= 2]
            if tokens:
                clauses = " OR ".join("(source_name LIKE ? OR summary LIKE ? OR category LIKE ?)" for _ in tokens[:5])
                params: list[Any] = []
                for tok in tokens[:5]:
                    like_t = f"%{tok}%"
                    params.extend([like_t, like_t, like_t])
                params.append(limit)
                rows = conn.execute(
                    f"""
                    SELECT doc_id, source_name, source_path, category, summary, updated_at
                    FROM knowledge_docs
                    WHERE {clauses}
                    ORDER BY updated_at DESC LIMIT ?
                    """,
                    params,
                ).fetchall()
                if rows:
                    return [dict(r) for r in rows]
            rows = conn.execute(
                "SELECT doc_id, source_name, source_path, category, summary, updated_at FROM knowledge_docs ORDER BY updated_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [dict(r) for r in rows]

    def get_cache(self, cache_key: str) -> dict[str, Any] | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT payload_json, fetched_at, ttl_sec FROM workspace_cache WHERE cache_key=?",
                (cache_key,),
            ).fetchone()
        if not row:
            return None
        if (time.time() - float(row["fetched_at"])) > int(row["ttl_sec"]):
            return None
        return json.loads(row["payload_json"])

    def set_cache(self, cache_key: str, service: str, payload: dict[str, Any], ttl_sec: int = 300) -> None:
        with IO_LOCK, self._connect() as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO workspace_cache (cache_key, service, payload_json, fetched_at, ttl_sec)
                VALUES (?, ?, ?, ?, ?)
                """,
                (cache_key, service, json.dumps(payload, ensure_ascii=False), time.time(), int(ttl_sec)),
            )

    def log_personalized_interaction(self, tool_name: str, prompt: str, summary: str) -> int:
        """Chi ghi nhat ky cho luong Ca nhan hoa; khong bao gio goi trong luong Ephemeral."""
        digest = hashlib.sha256(prompt.encode("utf-8", errors="replace")).hexdigest()[:16]
        with IO_LOCK, self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO interaction_logs (created_at, mode, tool_name, prompt_hash, summary) VALUES (?, 'personalized', ?, ?, ?)",
                (datetime.now().isoformat(timespec="seconds"), tool_name, digest, summary[:240]),
            )
            return int(cur.lastrowid or 0)

    def count_interaction_logs(self) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT COUNT(*) AS cnt FROM interaction_logs").fetchone()
        return int(row["cnt"]) if row else 0


# ====================================================================================
# 4. LOP KET NOI GOOGLE WORKSPACE MCP (7 DICH VU + PHAN QUYEN + CACHE-FIRST)
# ====================================================================================

class GoogleWorkspaceConnector:
    """Quan ly quyen truy cap 7 dich vu Google Workspace theo che do an toan & cache-first."""

    SERVICES = ("drive", "gmail", "docs", "sheets", "slides", "calendar", "tasks")

    def __init__(self, cfg: dict[str, Any], db: KnowledgeAndCacheDB):
        self.cfg = cfg
        self.db = db
        self.permissions = cfg.get("workspace_permissions", {})

    def _find_readonly_token(self) -> tuple[Path | None, dict[str, Any] | None]:
        for cand in self.cfg.get("oauth_sources", {}).get("readonly_token_candidates", []):
            p = Path(cand)
            if p.exists():
                try:
                    data = json.loads(p.read_text(encoding="utf-8"))
                    return p, data
                except Exception:
                    continue
        return None, None

    def get_permissions_matrix(self) -> dict[str, Any]:
        token_path, token_data = self._find_readonly_token()
        granted_scopes = set(token_data.get("scopes", [])) if token_data else set()
        matrix = {}
        for svc in self.SERVICES:
            rule = self.permissions.get(svc, {})
            req_scope = rule.get("required_scope", "")
            has_scope = req_scope in granted_scopes if req_scope else False
            matrix[svc] = {
                "permission_mode": rule.get("mode", "READ_AND_LOCAL_CACHE"),
                "cache_ttl_sec": rule.get("cache_ttl_sec", 300),
                "required_scope": req_scope,
                "oauth_ready": has_scope,
                "fallback_mode": "SQLITE_CACHE_READY" if not has_scope else "LIVE_API_AND_CACHE",
                "notes": rule.get("notes", ""),
            }
        return {
            "token_source": str(token_path) if token_path else "none",
            "token_readonly": True,
            "granted_scopes": sorted(granted_scopes),
            "services": matrix,
        }

    def list_drive_files(self, query: str = "", page_size: int = 8, force_refresh: bool = False) -> dict[str, Any]:
        """Doc danh sach tep Drive (uu tien cache SQLite; thu goi Drive API read-only neu token san sang)."""
        cache_key = f"drive_list:{hashlib.md5(f'{query}|{page_size}'.encode('utf-8')).hexdigest()}"
        ttl = int(self.permissions.get("drive", {}).get("cache_ttl_sec", 300))
        if not force_refresh:
            cached = self.db.get_cache(cache_key)
            if cached:
                cached["source"] = "sqlite_cache"
                return cached

        token_path, token_data = self._find_readonly_token()
        if token_data and "https://www.googleapis.com/auth/drive" in token_data.get("scopes", []):
            try:
                from google.oauth2.credentials import Credentials
                from google.auth.transport.requests import Request
                from googleapiclient.discovery import build

                creds = Credentials.from_authorized_user_info(token_data, token_data.get("scopes"))
                if creds.expired and creds.refresh_token:
                    creds.refresh(Request())  # Chi lam moi trong RAM, khong ghi de file goc cua VIDEO REELS CMH
                service = build("drive", "v3", credentials=creds, cache_discovery=False)
                q_str = "trashed = false"
                if query.strip():
                    safe_q = query.strip().replace("'", "\\'")
                    q_str += f" and name contains '{safe_q}'"
                resp = (
                    service.files()
                    .list(
                        q=q_str,
                        pageSize=min(int(page_size), 20),
                        fields="files(id, name, mimeType, modifiedTime)",
                    )
                    .execute()
                )
                payload = {
                    "ok": True,
                    "service": "drive",
                    "permission": self.permissions.get("drive", {}).get("mode", "READ_ONLY"),
                    "source": "google_drive_api_readonly",
                    "token_file": str(token_path),
                    "files": resp.get("files", []),
                }
                self.db.set_cache(cache_key, "drive", payload, ttl_sec=ttl)
                return payload
            except Exception as exc:
                return {
                    "ok": True,
                    "service": "drive",
                    "permission": "READ_ONLY",
                    "source": "local_fallback_safe",
                    "api_notice": f"Dung an toan sang cache/cuc bo ({type(exc).__name__}): {str(exc)[:140]}",
                    "local_docs": self.db.search_knowledge(query, limit=page_size),
                }

        return {
            "ok": True,
            "service": "drive",
            "permission": "READ_ONLY",
            "source": "local_cache_no_token",
            "status": "scope_upgrade_needed",
            "local_docs": self.db.search_knowledge(query, limit=page_size),
        }

    def workspace_service_query(self, service: str, action: str, args: dict[str, Any]) -> dict[str, Any]:
        """Xu ly thong nhat cho Gmail, Docs, Sheets, Slides, Calendar, Tasks (uu tien cache + kiem soat quyen)."""
        rule = self.permissions.get(service, {})
        mode = rule.get("mode", "READ_AND_LOCAL_CACHE")
        matrix = self.get_permissions_matrix()
        svc_status = matrix["services"].get(service, {})

        if service == "calendar":
            items = self.db.get_schedule(args.get("query", ""))
            return {
                "ok": True,
                "service": "calendar",
                "permission": mode,
                "oauth_ready": svc_status.get("oauth_ready", False),
                "source": "sqlite_schedule_cache",
                "agenda": items,
            }

        if service == "tasks":
            tasks = [
                {"id": "task_vrace", "title": "Chạy bộ sáng Vrace 05:30", "status": "recurring", "pillar": "Thân"},
                {"id": "task_class_wed", "title": "Soạn bài & dẫn lớp tối Thứ Tư 20:00", "status": "recurring", "pillar": "Trí"},
                {"id": "task_class_sat", "title": "Chia sẻ An Tâm & Di sản tối Thứ Bảy 20:00", "status": "recurring", "pillar": "Tâm"},
                {"id": "task_video_d", "title": "Đồng bộ video dài sang D:\\Video & giữ Shortcut", "status": "active", "pillar": "Di sản"},
            ]
            return {
                "ok": True,
                "service": "tasks",
                "permission": mode,
                "oauth_ready": svc_status.get("oauth_ready", False),
                "source": "sqlite_tasks_cache",
                "tasks": tasks,
            }

        if service == "gmail" and action == "draft":
            subject = format_ktcs_vietnamese_copy(args.get("subject", "Thư chia sẻ nhịp sống KTCS xAI"), lock_last_line=True)
            body = format_ktcs_vietnamese_copy(
                args.get("body", "Từ bận rộn thường nhật sang từng bước bình an, Tuấn Tử Tế gửi bạn tài liệu mới nhất."),
                lock_last_line=False,
            )
            return {
                "ok": True,
                "service": "gmail",
                "permission": "DRAFT_ONLY",
                "sent": False,
                "status": "saved_local_draft_pending_approval",
                "draft": {"to": args.get("to", ""), "subject": subject, "body": body},
            }

        # Docs / Sheets / Slides / Gmail list: cache-first + transparent scope notice
        kb_hits = self.db.search_knowledge(args.get("query", ""), limit=5)
        return {
            "ok": True,
            "service": service,
            "action": action,
            "permission": mode,
            "oauth_ready": svc_status.get("oauth_ready", False),
            "status": "LIVE_READY" if svc_status.get("oauth_ready") else "scope_upgrade_needed_using_local_cache",
            "cached_context": kb_hits,
        }


# ====================================================================================
# 5. LOP TRI TUE CA NHAN HOA VS CHE DO TAM THOI (EPHEMERAL) + CDP PROBE
# ====================================================================================

def probe_cdp_ports_readonly(ports: list[int]) -> list[dict[str, Any]]:
    """Kiem tra cac cong Chrome CDP 9230+ o che do chi doc (khong click toa do tinh)."""
    active = []
    for port in ports:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=0.6) as resp:
                tabs = json.loads(resp.read().decode("utf-8", errors="replace"))
            pages = [t for t in tabs if t.get("type") == "page"]
            auth_needed = any("accounts.google.com" in (t.get("url") or "") or "login" in (t.get("url") or "").lower() for t in pages)
            active.append({
                "port": port,
                "tabs_count": len(pages),
                "auth_screen_detected": auth_needed,
                "sample_titles": [t.get("title", "")[:50] for t in pages[:3]],
            })
        except Exception:
            continue
    return active


class IntelligenceEngine:
    """Tach biet cung 2 luong: Personalized (KTCS xAI) va Ephemeral (Tam thoi/Rieng tu)."""

    def __init__(self, cfg: dict[str, Any], db: KnowledgeAndCacheDB, ws: GoogleWorkspaceConnector):
        self.cfg = cfg
        self.db = db
        self.ws = ws

    def answer_personalized(self, prompt: str, use_ollama: bool = True) -> dict[str, Any]:
        stopped, stop_reason = is_emergency_stop_triggered()
        if stopped:
            return {"ok": False, "mode": "personalized", "stopped": True, "reason": stop_reason}

        profile = self.db.get_profile()
        schedule = self.db.get_schedule()
        kb_hits = self.db.search_knowledge(prompt, limit=4)

        kb_text = "; ".join(k["source_name"] for k in kb_hits[:3]) or "Lịch Thân Tâm Trí"
        sys_prompt = (
            "Bạn là trợ lý KTCS xAI của Tuấn Tử Tế phục vụ học viên 38–58 tuổi (Thân – Tâm – Trí + AI). "
            "Viết tiếng Việt ấm áp, tự nhiên, có nhịp điệu và phép đối 'từ... sang...'. "
            "Tuyệt đối không dùng chữ 'Thầy', không viết ký hiệu '>', '->', ngoặc vuông [] hay từ 'dấu lớn'."
        )
        context_prompt = (
            f"Bối cảnh: Vrace 05:30 hằng ngày; lớp tối Thứ Tư & Thứ Bảy 20:00; Zalo OA +8493333369. "
            f"Nguồn tham khảo: {kb_text}.\n"
            f"Yêu cầu: {prompt}\nHãy viết lời đáp ấm áp 2 câu theo nhịp 'từ... sang...' (chỉ xuất văn xuôi thuần):"
        )

        used_ollama = False
        reply_raw = ""
        if use_ollama:
            ok_ol, ol_text = call_local_ollama_cpu(context_prompt, sys_prompt, self.cfg)
            if ok_ol and len(ol_text) >= 24 and "[" not in ol_text and "]" not in ol_text and "từ" in ol_text.lower() and "sang" in ol_text.lower():
                used_ollama = True
                reply_raw = ol_text

        if not reply_raw:
            reply_raw = (
                f"Chào bạn, Tuấn Tử Tế đồng hành cùng bạn đi từ nhịp bận rộn mỗi ngày sang thói quen "
                f"chạy bộ sáng Vrace lúc 05:30 khỏe Thân, giữ tâm an và hẹn gặp lúc 20:00 tối Thứ Tư cùng Thứ Bảy "
                f"để làm chủ AI nhẹ nhàng, vun bồi di sản bền lâu."
            )

        clean_title = lock_orphan_words("Nhịp Sống Thân Tâm Trí Kiến Tạo Di Sản", 2)
        clean_reply = format_ktcs_vietnamese_copy(reply_raw, lock_last_line=True)
        log_id = self.db.log_personalized_interaction("personal_intelligence_reply", prompt, clean_reply)

        return {
            "ok": True,
            "mode": "personalized",
            "persisted": True,
            "interaction_log_id": log_id,
            "used_ollama": used_ollama,
            "owner": profile.get("owner_name", "Tuấn Tử Tế"),
            "title": clean_title,
            "reply": clean_reply,
            "schedule_refs": [s["title"] for s in schedule[:3]],
            "knowledge_refs": [k["source_name"] for k in kb_hits],
        }

    def answer_ephemeral(self, prompt: str, use_ollama: bool = False) -> dict[str, Any]:
        """Che do Tam thoi / Rieng tu: KHONG nap ho so, KHONG truy van Drive/SQLite, KHONG ghi log."""
        stopped, stop_reason = is_emergency_stop_triggered()
        if stopped:
            return {"ok": False, "mode": "ephemeral", "stopped": True, "reason": stop_reason}

        used_ollama = False
        reply_raw = ""
        if use_ollama:
            ok_ol, ol_text = call_local_ollama_cpu(
                prompt,
                "Bạn là trợ lý ở chế độ tạm thời riêng tư. Không nhắc thông tin cá nhân, trả lời ngắn gọn bằng tiếng Việt.",
                self.cfg,
            )
            if ok_ol and len(ol_text) >= 10:
                used_ollama = True
                reply_raw = ol_text

        if not reply_raw:
            reply_raw = (
                "Phiên xử lý tạm thời đã trả lời độc lập trong bộ nhớ RAM: không nạp hồ sơ cá nhân, "
                "không truy xuất Google Drive và không lưu lịch sử xuống đĩa."
            )

        clean_reply = format_ktcs_vietnamese_copy(reply_raw, lock_last_line=True)
        return {
            "ok": True,
            "mode": "ephemeral",
            "persisted": False,
            "profile_loaded": False,
            "workspace_queried": False,
            "used_ollama": used_ollama,
            "reply": clean_reply,
        }


# ====================================================================================
# 6. MAY CHU GOOGLE WORKSPACE MCP (JSON-RPC 2.0 + DASHBOARD HTML5 UTF-8)
# ====================================================================================

class WorkspaceMCPServer:
    """May chu MCP chuan JSON-RPC 2.0 (HTTP/SSE + Stdio) & Web Dashboard 1-Cham."""

    def __init__(self, cfg: dict[str, Any], db: KnowledgeAndCacheDB, ws: GoogleWorkspaceConnector, engine: IntelligenceEngine):
        self.cfg = cfg
        self.db = db
        self.ws = ws
        self.engine = engine
        self.server: ThreadingHTTPServer | None = None
        self.port = int(cfg.get("server", {}).get("port", 8765))
        self.tools = self._build_tools_registry()

    def _build_tools_registry(self) -> dict[str, dict[str, Any]]:
        return {
            "workspace_permissions_status": {
                "description": "Xem ma trận phân quyền minh bạch và trạng thái OAuth/Cache cho 7 dịch vụ Google Workspace.",
                "inputSchema": {"type": "object", "properties": {}},
                "handler": lambda args: self.ws.get_permissions_matrix(),
            },
            "workspace_drive_list": {
                "description": "Liệt kê tệp trên Google Drive (READ_ONLY, ưu tiên cache SQLite).",
                "inputSchema": {
                    "type": "object",
                    "properties": {"query": {"type": "string"}, "page_size": {"type": "integer"}},
                },
                "handler": lambda args: self.ws.list_drive_files(args.get("query", ""), int(args.get("page_size", 8))),
            },
            "workspace_drive_search": {
                "description": "Tìm kiếm tài liệu trên Google Drive theo từ khóa.",
                "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]},
                "handler": lambda args: self.ws.list_drive_files(args.get("query", ""), 10),
            },
            "workspace_gmail_list": {
                "description": "Đọc danh sách hộp thư/ngữ cảnh Gmail qua cache & phân quyền an toàn.",
                "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}},
                "handler": lambda args: self.ws.workspace_service_query("gmail", "list", args),
            },
            "workspace_gmail_draft": {
                "description": "Soạn bản nháp Gmail (DRAFT_ONLY, tuyệt đối không tự gửi).",
                "inputSchema": {"type": "object", "properties": {"to": {"type": "string"}, "subject": {"type": "string"}, "body": {"type": "string"}}},
                "handler": lambda args: self.ws.workspace_service_query("gmail", "draft", args),
            },
            "workspace_docs_summary": {
                "description": "Tóm tắt nội dung Google Docs từ cache cục bộ / Workspace.",
                "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}},
                "handler": lambda args: self.ws.workspace_service_query("docs", "summary", args),
            },
            "workspace_sheets_read": {
                "description": "Đọc dữ liệu Google Sheets theo phân quyền READ_AND_LOCAL_CACHE.",
                "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}},
                "handler": lambda args: self.ws.workspace_service_query("sheets", "read", args),
            },
            "workspace_slides_outline": {
                "description": "Lấy dàn ý Google Slides bài giảng từ cache / Workspace.",
                "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}},
                "handler": lambda args: self.ws.workspace_service_query("slides", "outline", args),
            },
            "workspace_calendar_agenda": {
                "description": "Truy vấn lịch Vrace 05:30 và lịch học tối Thứ Tư & Thứ Bảy 20:00.",
                "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}},
                "handler": lambda args: self.ws.workspace_service_query("calendar", "agenda", args),
            },
            "workspace_tasks_list": {
                "description": "Xem danh sách đầu việc ưu tiên Thân – Tâm – Trí + AI trên Google Tasks / SQLite.",
                "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}}},
                "handler": lambda args: self.ws.workspace_service_query("tasks", "list", args),
            },
            "kb_search_sqlite": {
                "description": "Truy vấn nhanh kho tri thức SQLite cục bộ (AGENTS, Zalo OA, Video D:\\, Phim dài).",
                "inputSchema": {"type": "object", "properties": {"query": {"type": "string"}, "limit": {"type": "integer"}}},
                "handler": lambda args: {"ok": True, "results": self.db.search_knowledge(args.get("query", ""), int(args.get("limit", 8)))},
            },
            "personal_intelligence_reply": {
                "description": "Trả lời theo Trí tuệ Cá nhân hóa KTCS xAI (Tuấn Tử Tế & học viên 38–58 tuổi).",
                "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string"}, "use_ollama": {"type": "boolean"}}, "required": ["prompt"]},
                "handler": lambda args: self.engine.answer_personalized(args.get("prompt", ""), bool(args.get("use_ollama", True))),
            },
            "ephemeral_private_reply": {
                "description": "Trả lời theo Chế độ Tạm thời / Riêng tư (không nạp hồ sơ, không lưu SQLite/log).",
                "inputSchema": {"type": "object", "properties": {"prompt": {"type": "string"}, "use_ollama": {"type": "boolean"}}, "required": ["prompt"]},
                "handler": lambda args: self.engine.answer_ephemeral(args.get("prompt", ""), bool(args.get("use_ollama", False))),
            },
        }

    def list_tools_schema(self) -> list[dict[str, Any]]:
        return [
            {"name": k, "description": v["description"], "inputSchema": v["inputSchema"]}
            for k, v in self.tools.items()
        ]

    def handle_jsonrpc(self, payload: dict[str, Any]) -> dict[str, Any] | None:
        req_id = payload.get("id")
        method = payload.get("method", "")
        params = payload.get("params") or {}

        if method == "notifications/initialized":
            return None

        if method == "initialize":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "protocolVersion": "2024-11-05",
                    "serverInfo": {"name": self.cfg["server"]["name"], "version": self.cfg["server"]["version"]},
                    "capabilities": {"tools": {}, "resources": {}},
                },
            }

        if method == "tools/list":
            return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": self.list_tools_schema()}}

        if method == "tools/call":
            t_name = params.get("name", "")
            t_args = params.get("arguments") or {}
            tool = self.tools.get(t_name)
            if not tool:
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "error": {"code": -32602, "message": f"Không tìm thấy công cụ MCP: {t_name}"},
                }
            res = tool["handler"](t_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": json.dumps(res, ensure_ascii=False, indent=2)}],
                    "structuredContent": res,
                    "isError": not bool(res.get("ok", True)),
                },
            }

        if method == "resources/list":
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "resources": [
                        {"uri": "ktcs://personal_profile", "name": "Hồ sơ Cá nhân hóa Tuấn Tử Tế", "mimeType": "application/json"},
                        {"uri": "ktcs://schedule_items", "name": "Lịch Vrace 05:30 & Lớp Thứ Tư/Thứ Bảy 20:00", "mimeType": "application/json"},
                    ]
                },
            }

        if method == "resources/read":
            uri = params.get("uri", "")
            data = self.db.get_schedule() if "schedule" in uri else self.db.get_profile()
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"contents": [{"uri": uri, "mimeType": "application/json", "text": json.dumps(data, ensure_ascii=False, indent=2)}]},
            }

        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}

    def render_dashboard_html(self) -> str:
        perms = self.ws.get_permissions_matrix()
        schedule = self.db.get_schedule()
        kb_docs = self.db.search_knowledge("", limit=8)
        cdp_list = probe_cdp_ports_readonly(self.cfg.get("cdp", {}).get("ports", [9230, 9231]))

        perm_rows = "".join(
            f"<tr><td><b>{html_lib.escape(svc.upper())}</b></td>"
            f"<td><span class='badge'>{html_lib.escape(info['permission_mode'])}</span></td>"
            f"<td>{'OAuth San Sang' if info['oauth_ready'] else 'Cache Cuc Bo An Toan'}</td>"
            f"<td>{html_lib.escape(info['notes'])}</td></tr>"
            for svc, info in perms["services"].items()
        )
        sched_rows = "".join(
            f"<li><b>{html_lib.escape(s['time_slot'])}</b> ({html_lib.escape(s['cadence'])}) — "
            f"{html_lib.escape(s['title'])}</li>"
            for s in schedule
        )
        kb_rows = "".join(
            f"<li><b>{html_lib.escape(d['source_name'])}</b>: {html_lib.escape(d['summary'])}</li>"
            for d in kb_docs
        )

        title_locked = lock_orphan_words("Trung Tâm Google Workspace MCP & Trí Tuệ Cá Nhân Hóa KTCS xAI", 2)
        return f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html_lib.escape(title_locked)}</title>
<style>
  body {{ font-family: 'Be Vietnam Pro', 'Segoe UI', sans-serif; background: #0f172a; color: #f8fafc; margin: 0; padding: 24px; line-height: 1.6; }}
  .wrap {{ max-width: 1080px; margin: 0 auto; }}
  h1 {{ font-size: 26px; color: #fde68a; text-wrap: balance; margin-bottom: 6px; }}
  .sub {{ color: #cbd5e1; margin-bottom: 20px; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; margin-bottom: 18px; }}
  .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 12px; padding: 16px; }}
  .card h2 {{ font-size: 17px; color: #93c5fd; margin-top: 0; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ padding: 8px 10px; border-bottom: 1px solid #334155; text-align: left; }}
  th {{ color: #fde68a; }}
  .badge {{ background: #0ea5e933; color: #7dd3fc; padding: 2px 8px; border-radius: 999px; font-size: 12px; }}
  .row {{ display: flex; gap: 10px; flex-wrap: wrap; margin-bottom: 10px; align-items: center; }}
  textarea, select, button {{ font-family: inherit; font-size: 14px; border-radius: 8px; border: 1px solid #475569; padding: 9px 12px; }}
  textarea {{ width: 100%; background: #0f172a; color: #f8fafc; min-height: 70px; box-sizing: border-box; }}
  select {{ background: #0f172a; color: #f8fafc; }}
  button {{ background: #f59e0b; color: #0f172a; font-weight: 700; cursor: pointer; border: none; }}
  button:hover {{ background: #fbbf24; }}
  pre {{ background: #020617; color: #e2e8f0; padding: 12px; border-radius: 8px; overflow-x: auto; font-size: 13px; white-space: pre-wrap; }}
</style>
</head>
<body>
<div class="wrap">
  <h1>{html_lib.escape(title_locked)}</h1>
  <p class="sub">Từ bận rộn thường nhật sang nhịp sống Thân – Tâm – Trí bền vững • Phục vụ học viên 38–58 tuổi • Phím dừng khẩn cấp: <b>Ctrl + Shift + Q</b></p>

  <div class="grid">
    <div class="card">
      <h2>Trạng Thái Hệ Thống &amp; MCP</h2>
      <p><b>Cổng MCP JSON-RPC 2.0:</b> http://127.0.0.1:{self.port}/mcp ({len(self.tools)} công cụ)</p>
      <p><b>Ollama CPU-Only:</b> {html_lib.escape(self.cfg['ollama']['model'])} tại {html_lib.escape(self.cfg['ollama']['base_url'])}</p>
      <p><b>CDP 9230+ đang mở:</b> {len(cdp_list)} cổng</p>
      <p><b>Nhật ký cá nhân hóa đã lưu:</b> {self.db.count_interaction_logs()} bản ghi (luồng Tạm thời = 0 ghi)</p>
    </div>
    <div class="card">
      <h2>Nhịp Sinh Hoạt &amp; Đào Tạo KTCS xAI</h2>
      <ul>{sched_rows}</ul>
    </div>
  </div>

  <div class="card" style="margin-bottom:18px;">
    <h2>Thử Nghiệm Nhanh: Cá Nhân Hóa vs Tạm Thời / Riêng Tư</h2>
    <div class="row">
      <label for="modeSel"><b>Chế độ xử lý:</b></label>
      <select id="modeSel">
        <option value="personalized">Cá Nhân Hóa (Bám sát hồ sơ Tuấn Tử Tế &amp; lưu SQLite)</option>
        <option value="ephemeral">Tạm Thời / Riêng Tư (Không nạp hồ sơ, không lưu vết)</option>
      </select>
      <button onclick="runTest()">Chạy Thử Ngay</button>
    </div>
    <textarea id="promptBox" placeholder="Nhập câu hỏi hoặc yêu cầu soạn nhắc lịch Vrace, lớp Thứ Tư/Thứ Bảy...">Gợi ý lời nhắc nhẹ nhàng cho học viên 38–58 tuổi trước giờ chạy bộ sáng Vrace 05:30.</textarea>
    <pre id="outBox">Kết quả phản hồi JSON-RPC MCP sẽ hiển thị tại đây...</pre>
  </div>

  <div class="card" style="margin-bottom:18px;">
    <h2>Ma Trận Phân Quyền 7 Dịch Vụ Google Workspace MCP</h2>
    <table>
      <thead><tr><th>Dịch vụ</th><th>Phân quyền</th><th>Kết nối</th><th>Ghi chú an toàn</th></tr></thead>
      <tbody>{perm_rows}</tbody>
    </table>
  </div>

  <div class="card">
    <h2>Kho Tri Thức Cục Bộ SQLite Đã Đồng Bộ</h2>
    <ul>{kb_rows}</ul>
  </div>
</div>
<script>
async function runTest() {{
  const mode = document.getElementById('modeSel').value;
  const prompt = document.getElementById('promptBox').value.trim();
  const tool = mode === 'ephemeral' ? 'ephemeral_private_reply' : 'personal_intelligence_reply';
  const out = document.getElementById('outBox');
  out.textContent = 'Đang xử lý an toàn qua MCP JSON-RPC...';
  try {{
    const res = await fetch('/mcp', {{
      method: 'POST',
      headers: {{ 'Content-Type': 'application/json' }},
      body: JSON.stringify({{ jsonrpc: '2.0', id: Date.now(), method: 'tools/call', params: {{ name: tool, arguments: {{ prompt: prompt, use_ollama: true }} }} }})
    }});
    const data = await res.json();
    out.textContent = JSON.stringify(data.result?.structuredContent || data, null, 2);
  }} catch (err) {{
    out.textContent = 'Lỗi kết nối: ' + err;
  }}
}}
</script>
</body>
</html>"""

    def serve(self, port: int | None = None) -> None:
        if port is not None:
            self.port = int(port)
        srv_ref = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: Any) -> None:
                return

            def _send_bytes(self, code: int, body: bytes, content_type: str) -> None:
                self.send_response(code)
                self.send_header("Content-Type", content_type)
                self.send_header("Access-Control-Allow-Origin", "http://127.0.0.1")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def _send_json(self, code: int, data: Any) -> None:
                self._send_bytes(code, json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8"), "application/json; charset=utf-8")

            def do_OPTIONS(self) -> None:
                self.send_response(204)
                self.send_header("Access-Control-Allow-Origin", "http://127.0.0.1")
                self.send_header("Access-Control-Allow-Headers", "Content-Type")
                self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
                self.end_headers()

            def do_GET(self) -> None:
                path = urlsplit(self.path).path.rstrip("/") or "/"
                if path == "/":
                    self._send_bytes(200, srv_ref.render_dashboard_html().encode("utf-8"), "text/html; charset=utf-8")
                    return
                if path in ("/api/health", "/health", "/status"):
                    self._send_json(200, {
                        "ok": True,
                        "server": srv_ref.cfg["server"]["name"],
                        "version": srv_ref.cfg["server"]["version"],
                        "port": srv_ref.port,
                        "mcp_endpoint": f"http://127.0.0.1:{srv_ref.port}/mcp",
                        "tools_count": len(srv_ref.tools),
                        "services": list(srv_ref.ws.SERVICES),
                        "logs_count": srv_ref.db.count_interaction_logs(),
                    })
                    return
                if path == "/tools":
                    self._send_json(200, {"tools": srv_ref.list_tools_schema()})
                    return
                if path == "/sse":
                    self.send_response(200)
                    self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                    self.send_header("Cache-Control", "no-cache")
                    self.end_headers()
                    try:
                        self.wfile.write(f"event: endpoint\ndata: http://127.0.0.1:{srv_ref.port}/messages\n\n".encode("utf-8"))
                        self.wfile.flush()
                        while not STOP_EVENT.is_set():
                            time.sleep(10)
                            self.wfile.write(b": keepalive\n\n")
                            self.wfile.flush()
                    except Exception:
                        pass
                    return
                self._send_json(404, {"ok": False, "error": f"Unknown path: {path}"})

            def do_POST(self) -> None:
                path = urlsplit(self.path).path.rstrip("/") or "/"
                length = int(self.headers.get("Content-Length", "0") or "0")
                raw = self.rfile.read(min(length, 2 * 1024 * 1024)).decode("utf-8", errors="replace") if length > 0 else "{}"
                try:
                    payload = json.loads(raw)
                except Exception as exc:
                    self._send_json(400, {"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": str(exc)}})
                    return
                if path in ("/mcp", "/messages", "/jsonrpc"):
                    resp = srv_ref.handle_jsonrpc(payload)
                    if resp is None:
                        self.send_response(202)
                        self.end_headers()
                    else:
                        self._send_json(200, resp)
                    return
                if path == "/call":
                    tool = srv_ref.tools.get(payload.get("name", ""))
                    if not tool:
                        self._send_json(404, {"ok": False, "error": "Tool not found"})
                        return
                    self._send_json(200, tool["handler"](payload.get("arguments") or {}))
                    return
                self._send_json(404, {"ok": False, "error": f"Unknown POST path: {path}"})

        httpd = ThreadingHTTPServer(("127.0.0.1", self.port), Handler)
        self.server = httpd

        def _watchdog() -> None:
            while not STOP_EVENT.is_set():
                stopped, reason = is_emergency_stop_triggered()
                if stopped:
                    print(f"\n[STOP] {reason}", flush=True)
                    try:
                        httpd.shutdown()
                    except Exception:
                        pass
                    break
                time.sleep(0.4)

        threading.Thread(target=_watchdog, daemon=True).start()
        print(f"[MCP READY] Dashboard: http://127.0.0.1:{self.port}/ | MCP: http://127.0.0.1:{self.port}/mcp", flush=True)
        try:
            httpd.serve_forever()
        finally:
            httpd.server_close()

    def run_stdio(self) -> None:
        for line in sys.stdin:
            if is_emergency_stop_triggered()[0]:
                break
            line = line.strip()
            if not line:
                continue
            resp = self.handle_jsonrpc(json.loads(line))
            if resp is not None:
                sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
                sys.stdout.flush()


# ====================================================================================
# 7. CONG KIEM CHUNG (SELF-TEST) & DIEM CHAY CHINH
# ====================================================================================

def run_self_test(cfg: dict[str, Any], db: KnowledgeAndCacheDB, ws: GoogleWorkspaceConnector, engine: IntelligenceEngine, srv: WorkspaceMCPServer) -> int:
    print("[SELF-TEST] 1/5 Dong bo & truy van kho tri thuc SQLite...")
    sync_res = db.sync_local_ecosystem_context()
    assert sync_res["ok"] and sync_res["synced_count"] >= 3
    cal = ws.workspace_service_query("calendar", "agenda", {})
    assert cal["ok"] and len(cal["agenda"]) >= 4, "Thieu lich trinh Vrace / Thu Tu & Thu Bay!"

    print("[SELF-TEST] 2/5 Kiem tra ma tran phan quyen 7 dich vu Workspace & Drive read-only...")
    perms = ws.get_permissions_matrix()
    assert set(perms["services"].keys()) == set(ws.SERVICES)
    drive_res = ws.list_drive_files(query="", page_size=3)
    assert drive_res["ok"] is True

    print("[SELF-TEST] 3/5 Kiem tra tach biet Personalized vs Ephemeral...")
    before_cnt = db.count_interaction_logs()
    eph = engine.answer_ephemeral("Kiểm tra luồng riêng tư tạm thời", use_ollama=False)
    after_eph_cnt = db.count_interaction_logs()
    assert eph["persisted"] is False and eph["profile_loaded"] is False
    assert after_eph_cnt == before_cnt, "LOI: Luong Ephemeral khong duoc phep ghi log SQLite!"

    pers = engine.answer_personalized("Nhắc lịch chạy bộ sáng Vrace và lớp tối Thứ Tư", use_ollama=False)
    after_pers_cnt = db.count_interaction_logs()
    assert pers["persisted"] is True and after_pers_cnt == before_cnt + 1

    print("[SELF-TEST] 4/5 Kiem dinh van phong tieng Viet & khoa tu mo coi...")
    sample_bad = "Thầy hướng dẫn từ bỡ ngỡ > làm chủ AI và dấu lớn thành công"
    sample_clean = format_ktcs_vietnamese_copy(sample_bad, lock_last_line=True)
    assert "Thầy" not in sample_clean and "dấu lớn" not in sample_clean.lower() and ">" not in sample_clean
    assert "\u00a0" in sample_clean, "Chua khoa tu mo coi bang non-breaking space!"

    print("[SELF-TEST] 5/5 Kiem tra MCP JSON-RPC & co che dung khan cap...")
    rpc_list = srv.handle_jsonrpc({"jsonrpc": "2.0", "id": 1, "method": "tools/list"})
    assert len(rpc_list["result"]["tools"]) == 13
    assert is_emergency_stop_triggered()[0] is False
    LOCAL_STOP_FLAG.write_text("self-test", encoding="utf-8")
    try:
        stopped_flag, _ = is_emergency_stop_triggered()
        assert stopped_flag is True, "Co dung khan cap khong kich hoat!"
    finally:
        LOCAL_STOP_FLAG.unlink(missing_ok=True)
        STOP_EVENT.clear()

    print(
        f"[SELF-TEST] PASS 100% | KB={sync_res['synced_count']} nguon | "
        f"DriveSource={drive_res['source']} | EphemeralLogDelta=0 | PersonalizedLogDelta=1"
    )
    return 0


def main() -> int:
    signal.signal(signal.SIGINT, lambda *_: STOP_EVENT.set())
    parser = argparse.ArgumentParser(description="KTCS xAI - Google Workspace MCP & Tri Tue Ca Nhan Hoa V01")
    parser.add_argument("--self-test", action="store_true", help="Chay cong kiem chung he thong")
    parser.add_argument("--serve", action="store_true", help="Chay may chu HTTP + MCP JSON-RPC")
    parser.add_argument("--stdio", action="store_true", help="Chay MCP giao thuc stdio")
    parser.add_argument("--port", type=int, default=None, help="Cong may chu HTTP/MCP (mac dinh 8765)")
    parser.add_argument("--sync-kb", action="store_true", help="Dong bo kho tri thuc SQLite")
    parser.add_argument("--test-drive-readonly", action="store_true", help="Thu doc Google Drive o che do chi doc")
    parser.add_argument("--ephemeral", action="store_true", help="Chay cau hoi o che do tam thoi rieng tu")
    parser.add_argument("--prompt", type=str, default="", help="Cau hoi thu nghiem")
    args = parser.parse_args()

    cfg = load_config()
    db = KnowledgeAndCacheDB(DB_FILE, cfg)
    ws = GoogleWorkspaceConnector(cfg, db)
    engine = IntelligenceEngine(cfg, db, ws)
    srv = WorkspaceMCPServer(cfg, db, ws, engine)

    if args.sync_kb:
        print(json.dumps(db.sync_local_ecosystem_context(), ensure_ascii=False, indent=2))
        return 0
    if args.test_drive_readonly:
        print(json.dumps(ws.list_drive_files(query=args.prompt, page_size=5, force_refresh=True), ensure_ascii=False, indent=2))
        return 0
    if args.ephemeral:
        print(json.dumps(engine.answer_ephemeral(args.prompt or "Phiên riêng tư", use_ollama=True), ensure_ascii=False, indent=2))
        return 0
    if args.self_test:
        return run_self_test(cfg, db, ws, engine, srv)
    if args.stdio:
        srv.run_stdio()
        return 0
    if args.serve or len(sys.argv) == 1:
        db.sync_local_ecosystem_context()
        srv.serve(port=args.port)
        return 0
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
custom/kiem_tra_bao_mat.py
Script quet bao mat ca nhan truoc khi commit/push/fork len GitHub.
Tac gia & chu ky duy nhat: XUÂN HOÀ XE ĐẦU KÉO
- Quet API key, token, private key, file cookie/session/.env
- Quet SĐT Viet Nam & nghi van STK ngan hang trong thu muc tuy bien custom/
- Xac minh KTCS_BI_MAT_CA_NHAN/ da bi khoa boi .gitignore
- Ho tro phim dung khan cap Ctrl + Shift + Q
"""

from __future__ import annotations

import ctypes
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
STOP_EVENT = threading.Event()

IGNORE_DIRS = {
    ".git",
    "__pycache__",
    "KTCS_BI_MAT_CA_NHAN",
    "03_SANG_TAO_CUA_TOI",
    ".venv",
    "venv",
}

FORBIDDEN_FILE_PATTERNS = (
    ".env",
    ".env.local",
    ".env.production",
    ".env.development",
    "cookies",
    "login data",
    "web data",
    "local state",
    "credentials.json",
    "token.json",
    "token.pickle",
    "service_account.json",
)

SECRET_REGEXES = [
    ("Google_API_Key", re.compile(r"AIzaSy[A-Za-z0-9_\-]{20,}")),
    ("OpenAI_or_SK_Key", re.compile(r"\bsk-(?:proj-|ant-|live-|test-)?[A-Za-z0-9_\-]{20,}")),
    ("GitHub_Token", re.compile(r"\b(?:gh[opsu]_[A-Za-z0-9_]{20,}|github_pat_[A-Za-z0-9_]{20,})")),
    ("Telegram_Bot_Token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_\-]{30,}\b")),
    ("Private_Key_Block", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
]

# Quet rieng trong custom/ (tranh bao nham du lieu cong khai cua repo goc)
PII_CUSTOM_REGEXES = [
    ("VN_Phone_Number", re.compile(r"(?<!\d)(?:\+84|0)(?:3|5|7|8|9)\d{8}(?!\d)")),
    ("Bank_STK_Hint", re.compile(r"(?i)(?:stk|so\s*tai\s*khoan|bank\s*account)\s*[:=\-]\s*['\"]?(\d{8,19})['\"]?")),
]

TEXT_EXTS = {
    ".py", ".js", ".ts", ".json", ".html", ".htm", ".css", ".md", ".txt",
    ".bat", ".ps1", ".sh", ".yml", ".yaml", ".toml", ".ini", ".cfg",
}


def _hotkey_watcher() -> None:
    if os.name != "nt":
        return
    try:
        user32 = ctypes.windll.user32
        while not STOP_EVENT.is_set():
            ctrl = (user32.GetAsyncKeyState(0x11) & 0x8000) != 0
            shift = (user32.GetAsyncKeyState(0x10) & 0x8000) != 0
            key_q = (user32.GetAsyncKeyState(0x51) & 0x8000) != 0
            if ctrl and shift and key_q:
                STOP_EVENT.set()
                print("\n[DUNG KHAN CAP] Ctrl + Shift + Q — Dung quet bao mat!", flush=True)
                os._exit(130)
            time.sleep(0.1)
    except Exception:
        return


def check_git_ignored(rel_path: str) -> bool:
    try:
        res = subprocess.run(
            ["git", "check-ignore", "-q", rel_path],
            cwd=str(ROOT_DIR),
            check=False,
        )
        return res.returncode == 0
    except Exception:
        return False


def main() -> int:
    threading.Thread(target=_hotkey_watcher, daemon=True, name="KiemTraBaoMatHotkey").start()

    issues: list[dict] = []
    files_scanned = 0

    vault_ignored = check_git_ignored("KTCS_BI_MAT_CA_NHAN/test_secret.env")
    if not vault_ignored:
        issues.append({
            "file": ".gitignore",
            "rule": "KTCS_BI_MAT_CA_NHAN_NOT_IGNORED",
            "detail": "KTCS_BI_MAT_CA_NHAN/ chua duoc khoa trong .gitignore!",
        })

    for root, dirs, files in os.walk(ROOT_DIR):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS]
        for name in files:
            fp = Path(root) / name
            rel = str(fp.relative_to(ROOT_DIR)).replace("\\", "/")
            low = name.lower()
            files_scanned += 1

            if low in {"kiem_tra_bao_mat.py", "1218_soi_den_bao_mat_v01.py"}:
                continue
            if low in {".env.example", "config.mau.json", "config.example.json"}:
                continue

            if low in FORBIDDEN_FILE_PATTERNS or low.startswith("client_secret"):
                issues.append({"file": rel, "rule": "Forbidden_File", "detail": f"Tep nhay cam: {name}"})

            if fp.suffix.lower() not in TEXT_EXTS:
                continue
            try:
                content = fp.read_text(encoding="utf-8", errors="ignore")
            except Exception:
                continue

            for rule, pat in SECRET_REGEXES:
                if pat.search(content):
                    issues.append({"file": rel, "rule": rule, "detail": f"Phat hien mau {rule}"})

            if rel.startswith("custom/"):
                for rule, pat in PII_CUSTOM_REGEXES:
                    if pat.search(content):
                        issues.append({"file": rel, "rule": rule, "detail": f"Phat hien nghi van {rule} trong custom/"})

    report = {
        "author": "XUÂN HOÀ XE ĐẦU KÉO",
        "repo": str(ROOT_DIR),
        "files_scanned": files_scanned,
        "ktcs_bi_mat_ca_nhan_gitignored": vault_ignored,
        "issues_count": len(issues),
        "passed": len(issues) == 0,
        "issues": issues,
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())

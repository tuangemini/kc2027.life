#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
1218_Soi_Den_Bao_Mat_V01.py
Cong Soi Den Bao Mat 3 Lop (Bat kha xam pham mat khau Chrome, API key, token & tep >25MB)
chay bat buoc truoc moi lenh git push cho he sinh thai KTCS xAI - Diamond xAI 2027.
Tich hop phim dung khan cap Ctrl + Shift + Q.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import re
import sys
import threading
import time
from pathlib import Path

STOP_EVENT = threading.Event()
MAX_FILE_BYTES = 25 * 1024 * 1024  # 25MB

# Thu muc/tep Chrome & bi mat bi chan tuyet doi (khong bao gio duoc phep ton tai trong repo)
FORBIDDEN_DIR_NAMES = {
    "user data",
    "chrome_muse_profiles",
    "session_vault",
    "ktcs_bi_mat_ca_nhan",
    "ktcs_chrome_sach_9230",
    ".venv",
    "venv",
}

FORBIDDEN_DIR_PREFIXES = (
    "chrome_profile",
    "chrome_user_data",
)

FORBIDDEN_EXACT_FILES = {
    ".env",
    ".env.local",
    ".env.production",
    ".env.development",
    "cookies",
    "login data",
    "login data for account",
    "web data",
    "local state",
    "credentials.json",
    "token.json",
    "token.pickle",
    "service_account.json",
}

ALLOWED_TEMPLATE_FILES = {
    ".env.example",
    "config.mau.json",
    "config.example.json",
}

FORBIDDEN_EXTENSIONS = {
    ".db",
    ".sqlite",
    ".sqlite3",
    ".db-wal",
    ".db-shm",
    ".pem",
    ".key",
    ".p12",
    ".pfx",
    ".mp4",
    ".mov",
    ".mkv",
    ".avi",
    ".wav",
}

TEXT_EXTENSIONS = {
    ".py", ".js", ".ts", ".json", ".html", ".htm", ".css", ".md", ".txt",
    ".bat", ".ps1", ".sh", ".yml", ".yaml", ".toml", ".ini", ".cfg", ".xml", ".env",
}

# Lop 2: Chuoi khoa / token bi mat
SECRET_PATTERNS = [
    ("Google_API_Key", re.compile(r"AIzaSy[A-Za-z0-9_\-]{20,}")),
    ("Google_Vertex_AQ_Key", re.compile(r"\bAQ\.[A-Za-z0-9_\-]{30,}")),
    ("OpenAI_or_SK_Key", re.compile(r"\bsk-(?:proj-|ant-|live-|test-)?[A-Za-z0-9_\-]{20,}")),
    ("GitHub_Token", re.compile(r"\bgh[opsu]_[A-Za-z0-9_]{20,}")),
    ("GitHub_Fine_PAT", re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}")),
    ("Meta_FB_Token", re.compile(r"\bEAA[A-Za-z0-9]{25,}")),
    ("Telegram_Bot_Token", re.compile(r"\b\d{8,10}:[A-Za-z0-9_\-]{30,}\b")),
    ("Private_Key_Block", re.compile(r"-----BEGIN (?:RSA |EC |DSA |OPENSSH )?PRIVATE KEY-----")),
    ("Hardcoded_Zalo_Secret", re.compile(r'(?i)(?:zalo_app_secret|app_secret|refresh_token|access_token|secret_key|api_key)\s*[:=]\s*["\']([A-Za-z0-9_\-]{18,})["\']')),
]

PLACEHOLDER_WORDS = (
    "dien_", "nhap_", "your_", "example", "mau_", "placeholder", "xxx", "change_me", "thay_", "<", ">"
)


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
                print("\n[DUNG KHAN CAP] Ctrl + Shift + Q — Dung Soi Den Bao Mat ngay!", flush=True)
                os._exit(130)
            time.sleep(0.08)
    except Exception:
        return


def start_hotkey_listener() -> None:
    t = threading.Thread(target=_hotkey_watcher, daemon=True, name="SoiDenCtrlShiftQ")
    t.start()


def is_placeholder(val: str) -> bool:
    low = val.lower()
    return any(w in low for w in PLACEHOLDER_WORDS)


def scan_repo(target_dir: Path) -> dict:
    findings_l1: list[dict] = []
    findings_l2: list[dict] = []
    warnings_l3: list[dict] = []
    files_scanned = 0

    if not target_dir.exists():
        return {
            "target": str(target_dir),
            "passed": False,
            "error": "Thu muc muc tieu khong ton tai",
            "layer1_files": [],
            "layer2_secrets": [],
            "layer3_portability_warnings": [],
        }

    # Kiem tra .git/config khong chua token
    git_config = target_dir / ".git" / "config"
    if git_config.exists():
        try:
            cfg_txt = git_config.read_text(encoding="utf-8", errors="ignore")
            for name, pat in SECRET_PATTERNS:
                if pat.search(cfg_txt):
                    findings_l2.append({
                        "file": ".git/config",
                        "rule": name,
                        "detail": "Phat hien token/khoa trong .git/config",
                    })
        except Exception:
            pass

    for root, dirs, files in os.walk(target_dir):
        if STOP_EVENT.is_set():
            raise SystemExit(130)

        # Khong quet lich su object ben trong .git va bo qua 03_SANG_TAO_CUA_TOI (da duoc .gitignore bao ve)
        pruned_dirs = []
        for d in dirs:
            d_low = d.lower()
            full_d = Path(root) / d
            rel_d = os.path.relpath(full_d, target_dir).replace("\\", "/")
            if d == ".git" or d == "__pycache__":
                continue
            if rel_d == "03_SANG_TAO_CUA_TOI":
                continue
            if d_low in FORBIDDEN_DIR_NAMES or any(d_low.startswith(p) for p in FORBIDDEN_DIR_PREFIXES):
                findings_l1.append({
                    "path": rel_d,
                    "rule": "Forbidden_Profile_Or_Secret_Dir",
                    "detail": f"Thu muc nhay cam bi cam dua vao Git: {d}",
                })
                continue
            # Kiem tra thu muc Profiles co chua du lieu Chrome khong
            if d_low == "profiles" and ((full_d / "Default").exists() or (full_d / "Local State").exists()):
                findings_l1.append({
                    "path": rel_d,
                    "rule": "Forbidden_Chrome_Profiles",
                    "detail": "Thu muc Profiles chua du lieu dang nhap Chrome",
                })
                continue
            pruned_dirs.append(d)
        dirs[:] = pruned_dirs

        for fn in files:
            fp = Path(root) / fn
            rel = os.path.relpath(fp, target_dir).replace("\\", "/")
            fn_low = fn.lower()
            ext_low = fp.suffix.lower()
            files_scanned += 1

            if fn_low in ALLOWED_TEMPLATE_FILES:
                continue

            # Lop 1: Tep nhay cam, .db, video, >25MB
            if fn_low in FORBIDDEN_EXACT_FILES or fn_low.startswith("client_secret"):
                findings_l1.append({
                    "path": rel,
                    "rule": "Forbidden_Sensitive_File",
                    "detail": f"Tep bi mat khong duoc phep len Git: {fn}",
                })
            if ext_low in FORBIDDEN_EXTENSIONS:
                findings_l1.append({
                    "path": rel,
                    "rule": "Forbidden_Extension",
                    "detail": f"Dinh dang bi chan ({ext_low}): {rel}",
                })
            try:
                sz = fp.stat().st_size
                if sz > MAX_FILE_BYTES:
                    findings_l1.append({
                        "path": rel,
                        "rule": "File_Over_25MB",
                        "detail": f"Dung luong {sz / (1024 * 1024):.2f} MB vuot gioi han 25 MB",
                    })
            except OSError:
                continue

            # Lop 2: Quet chuoi bi mat trong tep van ban
            if ext_low in TEXT_EXTENSIONS or fn_low in {".gitignore", ".nojekyll", "cname"}:
                try:
                    content = fp.read_text(encoding="utf-8", errors="ignore")
                except Exception:
                    continue

                for name, pat in SECRET_PATTERNS:
                    for m in pat.finditer(content):
                        matched = m.group(1) if m.groups() else m.group(0)
                        if is_placeholder(matched):
                            continue
                        # Bo qua mo ta trong tai lieu ky thuat/skill hoac chinh file scanner
                        if fp.name == "1218_Soi_Den_Bao_Mat_V01.py":
                            continue
                        findings_l2.append({
                            "path": rel,
                            "rule": name,
                            "detail": f"Phat hien mau khoa/token {name} (do dai {len(matched)})",
                        })
                        break

                # Lop 3: Kiem tra duong dan cung trong code thuc thi cua 02_KHO_UNG_DUNG
                if rel.startswith("02_KHO_UNG_DUNG/") and ext_low in {".py", ".bat", ".ps1", ".js", ".html"}:
                    if re.search(
                        r"[A-Za-z]:\\\\Users\\\\PC\\\\|[A-Za-z]:/Users/PC/|[A-Za-z]:\\Users\\PC\\"
                        r"|D:\\\\Google Antigravity|D:/Google Antigravity|D:\\Google Antigravity",
                        content,
                        re.I,
                    ):
                        warnings_l3.append({
                            "path": rel,
                            "rule": "Hardcoded_Owner_Path",
                            "detail": "Con duong dan cung cua may chu so huu trong ma thuc thi",
                        })

    passed = (len(findings_l1) == 0) and (len(findings_l2) == 0)
    return {
        "target": str(target_dir),
        "files_scanned": files_scanned,
        "passed": passed,
        "layer1_count": len(findings_l1),
        "layer2_count": len(findings_l2),
        "layer3_warning_count": len(warnings_l3),
        "layer1_files": findings_l1,
        "layer2_secrets": findings_l2,
        "layer3_portability_warnings": warnings_l3,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Cong Soi Den Bao Mat 3 Lop KTCS xAI")
    parser.add_argument("--target", type=str, default=".", help="Thu muc repo can soi den")
    parser.add_argument("--strict-portable", action="store_true", help="Chan luon ca canh bao duong dan cung")
    parser.add_argument("--json", action="store_true", help="In ket qua JSON")
    parser.add_argument("--self-test", action="store_true", help="Tu kiem tra thuat toan nhan dien & phim dung")
    args = parser.parse_args()

    start_hotkey_listener()

    if args.self_test:
        sample = "AIzaSyTestFakeKeyForSelfCheck1234567890"
        hit = any(p.search(sample) for _, p in SECRET_PATTERNS)
        print(json.dumps({"self_test": "PASS" if hit else "FAIL", "hotkey": "Ctrl+Shift+Q_armed"}, ensure_ascii=False))
        return 0 if hit else 1

    res = scan_repo(Path(args.target).resolve())
    if args.strict_portable and res["layer3_warning_count"] > 0:
        res["passed"] = False

    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2))
    else:
        status = "XANH AN TOAN (0 RO RI)" if res["passed"] else "CHAN PUSH (PHAT HIEN VI PHAM)"
        print(f"[SOI DEN BAO MAT] {res['target']} -> {status}")
        print(f"  - Tep da quet: {res['files_scanned']} | Lop 1 (File/Chrome/>25MB): {res['layer1_count']} | Lop 2 (Key/Token): {res['layer2_count']} | Lop 3 (Portable): {res['layer3_warning_count']}")
        for item in res["layer1_files"] + res["layer2_secrets"]:
            print(f"  [CHAN] {item.get('path', item.get('file'))}: {item['detail']}")
        for w in res["layer3_portability_warnings"][:10]:
            print(f"  [CANH BAO PORTABLE] {w['path']}: {w['detail']}")

    return 0 if res["passed"] else 2


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
1218_Sinh_Catalog_Json_V01.py
Tu dong quet tat ca 02_KHO_UNG_DUNG/*/app.json de sinh catalog.json chuan cho
Sieu Thi Ung Dung kc2027.life va kho Private diamond-xai-2027-vault.
Tich hop phim dung khan cap Ctrl + Shift + Q.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import threading
import time
from datetime import datetime
from pathlib import Path

STOP_EVENT = threading.Event()
DIAMOND_MEMBER_COUNT = 68


def _hotkey_watcher() -> None:
    if os.name != "nt":
        return
    try:
        user32 = ctypes.windll.user32
        while not STOP_EVENT.is_set():
            if (
                (user32.GetAsyncKeyState(0x11) & 0x8000) != 0
                and (user32.GetAsyncKeyState(0x10) & 0x8000) != 0
                and (user32.GetAsyncKeyState(0x51) & 0x8000) != 0
            ):
                STOP_EVENT.set()
                print("\n[DUNG KHAN CAP] Ctrl + Shift + Q — Dung sinh catalog.json!", flush=True)
                os._exit(130)
            time.sleep(0.08)
    except Exception:
        return


def generate_catalog(repo_dir: Path) -> dict:
    apps_root = repo_dir / "02_KHO_UNG_DUNG"
    apps: list[dict] = []
    if apps_root.exists():
        for app_dir in sorted(apps_root.iterdir(), key=lambda p: p.name.lower()):
            if not app_dir.is_dir():
                continue
            meta_path = app_dir / "app.json"
            if not meta_path.exists():
                continue
            data = json.loads(meta_path.read_text(encoding="utf-8"))
            data["folder"] = f"02_KHO_UNG_DUNG/{app_dir.name}"
            apps.append(data)

    total_weekly = sum(int(a.get("hours_saved_per_week", 0)) for a in apps)
    public_count = sum(1 for a in apps if str(a.get("tier", "")).lower() == "public")
    diamond_count = sum(1 for a in apps if str(a.get("tier", "")).lower() == "diamond")

    catalog = {
        "schema_version": "2.0",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ecosystem": "Kiến Tạo Cuộc Sống xAI — Diamond xAI 2027",
        "founder": "Tuấn Tử Tế Từ Tâm",
        "zalo_oa": "+8493333369",
        "domain": "https://kc2027.life",
        "stats": {
            "total_apps": len(apps),
            "public_apps": public_count,
            "diamond_apps": diamond_count,
            "hours_saved_per_week_per_member": total_weekly,
            "diamond_members": DIAMOND_MEMBER_COUNT,
            "community_yearly_hours_saved": total_weekly * DIAMOND_MEMBER_COUNT * 52,
        },
        "apps": apps,
    }
    out_file = repo_dir / "catalog.json"
    out_file.write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return catalog


def main() -> int:
    parser = argparse.ArgumentParser(description="Sinh tu dong catalog.json tu 02_KHO_UNG_DUNG/*/app.json")
    parser.add_argument("--target", type=str, default=".", help="Thu muc repo chua 02_KHO_UNG_DUNG")
    args = parser.parse_args()

    threading.Thread(target=_hotkey_watcher, daemon=True).start()
    repo_dir = Path(args.target).resolve()
    cat = generate_catalog(repo_dir)
    st = cat["stats"]
    print(
        f"[CATALOG OK] {repo_dir} -> {st['total_apps']} ung dung "
        f"(Public={st['public_apps']}, Diamond={st['diamond_apps']}), "
        f"{st['hours_saved_per_week_per_member']} gio/tuan/nguoi, "
        f"{st['community_yearly_hours_saved']:,} gio/nam cho {st['diamond_members']} hoc vien."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

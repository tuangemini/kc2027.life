#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""run_all_daemons.py — Khoi dong dong thoi KTCS Hub + 6 Tinh Hoa Toan Cau V02 (ban di dong)."""
import os, subprocess, sys, time
from pathlib import Path

CORE_DIR = Path(__file__).resolve().parent
APP_DIR = CORE_DIR.parent
APPS_ROOT = APP_DIR.parent
BASE_PORT = int(os.environ.get("KTCS_BASE_PORT", "8100"))
OFFSET = BASE_PORT - 8100

SERVICES = [
    ("Hub", BASE_PORT, APP_DIR / "core/ktcs_hub_server.py"),
    ("StirlingPDF", 8101 + OFFSET, APPS_ROOT / "14-stirling-pdf-pro-v02/core/stirling_pdf_server.py"),
    ("ActualBudget", 8102 + OFFSET, APPS_ROOT / "15-actual-budget-pro-v02/core/actual_budget_server.py"),
    ("Memos", 8103 + OFFSET, APPS_ROOT / "16-memos-pro-v02/core/memos_local_server.py"),
    ("Excalidraw", 8104 + OFFSET, APPS_ROOT / "17-excalidraw-studio-v02/core/excalidraw_studio_server.py"),
    ("LosslessCut", 8105 + OFFSET, APPS_ROOT / "18-lossless-cut-studio-v02/core/losslesscut_companion.py"),
    ("HabitTracker", 8106 + OFFSET, APPS_ROOT / "19-open-habit-tracker-v02/core/open_habit_tracker_server.py"),
]

procs = []
for name, port, script in SERVICES:
    if not script.exists():
        print(f"[BO QUA] Khong tim thay {name}: {script}", flush=True)
        continue
    env = os.environ.copy()
    env["KTCS_PORT"] = str(port)
    env["CUDA_VISIBLE_DEVICES"] = "-1"
    p = subprocess.Popen([sys.executable, str(script)], cwd=str(script.parent), env=env)
    procs.append((name, port, p))
    print(f"[DA BAT] {name} -> http://127.0.0.1:{port}/ (PID {p.pid})", flush=True)

try:
    while True:
        time.sleep(2)
except KeyboardInterrupt:
    for _, _, p in procs:
        try: p.terminate()
        except Exception: pass

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
1218_GPS_Github_kc2027_V01.py (Nang cap Dong Co Cau Lenh V3 — 7 Lop Tu Chua Loi)
Kiem ke 100% cay ma nguon that tren GitHub (tuangemini/kc2027.life & tuangemini/diamond-xai-2027-vault),
gan toa do GPS 3 tang du phong + APP_RUNBOOK + web_prompt/pc_prompt/quick_prompt/bootstrap_pc_prompt
chuan V3 vao tung app.json & catalog.json, sinh SETUP_1_CHAM.md cho moi ung dung,
kiem chung HTTP 200 toan bo duong dan va xuat bao cao sync/GEMINI_SYNC_REPORT.md.
Tich hop phim dung khan cap Ctrl + Shift + Q.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import re
import subprocess
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime
from pathlib import Path

STOP_EVENT = threading.Event()

OWNER = "tuangemini"
PUBLIC_REPO = f"{OWNER}/kc2027.life"
PRIVATE_REPO = f"{OWNER}/diamond-xai-2027-vault"
BRANCH = "main"
DOMAIN_BASE = "https://kc2027.life"

GITHUB_ROOT = Path(r"C:\Users\PC\Downloads\00_ANTIGRAVITY\GitHub")
WEBSITE_ROOT = Path(r"C:\Users\PC\Downloads\00_ANTIGRAVITY\WEBSITE")
PUBLIC_DIR = WEBSITE_ROOT / "kc2027.life"
PRIVATE_DIR = GITHUB_ROOT / "diamond-xai-2027-vault"

RUNTIME_CONFIG: dict[str, dict[str, str]] = {
    "01-cam-nang-bat-dau-tu-so-0": {
        "runtime_mode": "WEB_INSTANT",
        "runtime_label": "🟢 Chạy Ngay Trên Web",
        "live_url": f"{DOMAIN_BASE}/cam-nang-bat-dau.html",
    },
    "02-bai-giang-html-4d-ktcs": {
        "runtime_mode": "WEB_INSTANT",
        "runtime_label": "🟢 Chạy Ngay Trên Web",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/02-bai-giang-html-4d-ktcs/KTCS_ENGINE_V10_LOCKED/template_index.html",
    },
    "03-soan-bai-giang-pho-thong": {
        "runtime_mode": "WEB_TO_PC_HYBRID",
        "runtime_label": "🟡 Web → Windows 1 Chạm",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/03-soan-bai-giang-pho-thong/SETUP_1_CHAM.md",
    },
    "04-website-ca-nhan-di-san": {
        "runtime_mode": "WEB_INSTANT",
        "runtime_label": "🟢 Chạy Ngay Trên Web",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/04-website-ca-nhan-di-san/website_di_san_mau.html",
    },
    "05-nhat-ky-vrace-than-tam-tri": {
        "runtime_mode": "WEB_INSTANT",
        "runtime_label": "🟢 Chạy Ngay Trên Web",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/05-nhat-ky-vrace-than-tam-tri/nhat_ky_vrace.html",
    },
    "06-mo-chrome-cdp-9230-sach": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/06-mo-chrome-cdp-9230-sach/SETUP_1_CHAM.md",
    },
    "07-xuong-phim-ffmpeg-cpu": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/07-xuong-phim-ffmpeg-cpu/SETUP_1_CHAM.md",
    },
    "08-neonclipping-cat-clip-ai": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/08-neonclipping-cat-clip-ai/SETUP_1_CHAM.md",
    },
    "09-kho-tri-thuc-sqlite-ollama": {
        "runtime_mode": "WEB_TO_PC_HYBRID",
        "runtime_label": "🟡 Web → Windows 1 Chạm",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/09-kho-tri-thuc-sqlite-ollama/SETUP_1_CHAM.md",
    },
    "10-tro-ly-facebook-cdp-9230": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/10-tro-ly-facebook-cdp-9230/SETUP_1_CHAM.md",
    },
    "11-tro-ly-zalo-oa-tu-te": {
        "runtime_mode": "WEB_TO_PC_HYBRID",
        "runtime_label": "🟡 Web → Windows 1 Chạm",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/11-tro-ly-zalo-oa-tu-te/SETUP_1_CHAM.md",
    },
    "12-xuong-reels-ai-v42-va-workspace-mcp": {
        "runtime_mode": "WEB_TO_PC_HYBRID",
        "runtime_label": "🟡 Web → Windows 1 Chạm",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/12-xuong-reels-ai-v42-va-workspace-mcp/SETUP_1_CHAM.md",
    },
    "13-xuong-phim-ai-tron-goi-v700-pro": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/13-xuong-phim-ai-tron-goi-v700-pro/SETUP_1_CHAM.md",
    },
    "14-stirling-pdf-pro-v02": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/14-stirling-pdf-pro-v02/SETUP_1_CHAM.md",
    },
    "15-actual-budget-pro-v02": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/15-actual-budget-pro-v02/SETUP_1_CHAM.md",
    },
    "16-memos-pro-v02": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/16-memos-pro-v02/SETUP_1_CHAM.md",
    },
    "17-excalidraw-studio-v02": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/17-excalidraw-studio-v02/SETUP_1_CHAM.md",
    },
    "18-lossless-cut-studio-v02": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/18-lossless-cut-studio-v02/SETUP_1_CHAM.md",
    },
    "19-open-habit-tracker-v02": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/19-open-habit-tracker-v02/SETUP_1_CHAM.md",
    },
    "20-ktcs-hub-6-tinh-hoa-v02": {
        "runtime_mode": "PC_DESKTOP_APP",
        "runtime_label": "🔵 PC Tự Động Hóa",
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/20-ktcs-hub-6-tinh-hoa-v02/core/KTCS_Hub_6_Ung_Dung.html",
    },
}

# Runbook chi tiet rieng cho tung ung dung (20/20)
APP_RUNBOOK: dict[str, dict] = {
    "01-cam-nang-bat-dau-tu-so-0": {
        "entry_file": "cam-nang-bat-dau.html",
        "launch_cmd": 'start "" "https://kc2027.life/cam-nang-bat-dau.html"',
        "port": None,
        "health_url": f"{DOMAIN_BASE}/cam-nang-bat-dau.html",
        "smoke_test_cmd": "Kiem tra cam-nang-bat-dau.html mo duoc UTF-8, 0 loi Console.",
        "pip_packages": [],
        "system_deps": [],
        "upstream_repo": "",
        "public_fallback_app": "",
        "extra_raw_files": [],
    },
    "02-bai-giang-html-4d-ktcs": {
        "entry_file": "KTCS_Tuong_Phan_Studio/studio_server.py",
        "launch_cmd": 'python "KTCS_Tuong_Phan_Studio\\studio_server.py"',
        "port": 7895,
        "health_url": "http://127.0.0.1:7895/",
        "smoke_test_cmd": "Kiem tra template_index.html mo duoc, hoac studio_server.py cong 7895 / server_7892.py cong 7892 tra HTTP 200.",
        "pip_packages": ["fastapi", "uvicorn", "edge-tts", "Pillow", "numpy", "requests", "websocket-client", "gTTS"],
        "system_deps": ["python"],
        "upstream_repo": "",
        "public_fallback_app": "",
        "extra_raw_files": [
            "KTCS_ENGINE_V10_LOCKED/ktcs_engine.css",
            "KTCS_ENGINE_V10_LOCKED/ktcs_engine.js",
            "KTCS_ENGINE_V10_LOCKED/server_7892.py",
            "KTCS_ENGINE_V10_LOCKED/engine_manifest.json",
            "KTCS_Tuong_Phan_Studio/studio_server.py",
            "KTCS_Tuong_Phan_Studio/studio_ui.html",
            "KTCS_Tuong_Phan_Studio/contrast_generator.py",
            "KTCS_Tuong_Phan_Studio/lecture_template.html",
        ],
    },
    "03-soan-bai-giang-pho-thong": {
        "entry_file": "1125_Giao_An_Pho_Thong_V01.py",
        "launch_cmd": 'python "1125_Giao_An_Pho_Thong_V01.py"',
        "port": 7895,
        "health_url": "http://127.0.0.1:7895/",
        "smoke_test_cmd": "Kiem tra http://127.0.0.1:7895/ tra HTTP 200 va da tao tep Bai_Giang_Da_Xuat/Bai_Giang_Mau_Pho_Thong_VN.html.",
        "pip_packages": [],
        "system_deps": ["python", "ollama-optional"],
        "upstream_repo": "",
        "public_fallback_app": "",
        "extra_raw_files": ["1125_Giao_An_Pho_Thong_V01.py"],
    },
    "04-website-ca-nhan-di-san": {
        "entry_file": "website_di_san_mau.html",
        "launch_cmd": 'start "" "website_di_san_mau.html"',
        "port": None,
        "health_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/04-website-ca-nhan-di-san/website_di_san_mau.html",
        "smoke_test_cmd": "Chay Create-WebFromTemplate.ps1 -DryRun -OutputDir <tam> va xac nhan sinh ra index.html UTF-8 > 5KB, khong can gh CLI.",
        "pip_packages": [],
        "system_deps": [],
        "upstream_repo": "",
        "public_fallback_app": "",
        "extra_raw_files": ["website_di_san_mau.html", "Create-WebFromTemplate.ps1"],
    },
    "05-nhat-ky-vrace-than-tam-tri": {
        "entry_file": "nhat_ky_vrace.html",
        "launch_cmd": 'start "" "nhat_ky_vrace.html"',
        "port": None,
        "health_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/05-nhat-ky-vrace-than-tam-tri/nhat_ky_vrace.html",
        "smoke_test_cmd": "Mo nhat_ky_vrace.html, thu luu 1 buoi chay mau vao localStorage, xac nhan 0 loi Console.",
        "pip_packages": [],
        "system_deps": [],
        "upstream_repo": "",
        "public_fallback_app": "",
        "extra_raw_files": ["nhat_ky_vrace.html"],
    },
    "06-mo-chrome-cdp-9230-sach": {
        "entry_file": "Mo_Chrome_Cong_9230.bat",
        "launch_cmd": 'call "Mo_Chrome_Cong_9230.bat"',
        "port": 9230,
        "health_url": "http://127.0.0.1:9230/json/version",
        "smoke_test_cmd": 'python "kiem_tra_cdp_9230.py"',
        "pip_packages": [],
        "system_deps": ["chrome", "python"],
        "upstream_repo": "",
        "public_fallback_app": "",
        "extra_raw_files": ["Mo_Chrome_Cong_9230.bat", "kiem_tra_cdp_9230.py"],
    },
    "07-xuong-phim-ffmpeg-cpu": {
        "entry_file": "1130_Xuong_Phim_Tu_Hoc_CPU_V01.py",
        "launch_cmd": 'python "1130_Xuong_Phim_Tu_Hoc_CPU_V01.py" --probe-cdp',
        "port": None,
        "health_url": None,
        "smoke_test_cmd": 'python "1130_Xuong_Phim_Tu_Hoc_CPU_V01.py" --probe-cdp',
        "pip_packages": ["edge-tts", "python-dotenv", "google-genai", "gTTS", "requests"],
        "system_deps": ["python", "ffmpeg"],
        "upstream_repo": "",
        "public_fallback_app": "13-xuong-phim-ai-tron-goi-v700-pro",
        "extra_raw_files": ["1130_Xuong_Phim_Tu_Hoc_CPU_V01.py", "1125_Phim_Trung_Nien_V01.py", "1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01.py"],
    },
    "08-neonclipping-cat-clip-ai": {
        "entry_file": "app.py",
        "launch_cmd": 'python "app.py"',
        "port": 8770,
        "health_url": "http://127.0.0.1:8770/",
        "smoke_test_cmd": "Kiem tra http://127.0.0.1:8770/ tra HTTP 200.",
        "pip_packages": ["fastapi", "uvicorn", "python-multipart", "yt-dlp", "numpy", "Pillow", "faster-whisper", "opencv-python-headless", "streamlink", "pytchat", "av", "static-ffmpeg"],
        "system_deps": ["python-3.12", "ffmpeg"],
        "upstream_repo": "",
        "public_fallback_app": "18-lossless-cut-studio-v02",
        "extra_raw_files": ["app.py", "compat.py", "install.ps1", "1122_Neon_Clip_V01.py", "index.html", "app.js", "style.css", "requirements.txt"],
    },
    "09-kho-tri-thuc-sqlite-ollama": {
        "entry_file": "1130_Trung_Tam_Dieu_Phoi_Web_V01.py",
        "launch_cmd": 'python "1130_Trung_Tam_Dieu_Phoi_Web_V01.py"',
        "port": 7897,
        "health_url": "http://127.0.0.1:7897/",
        "smoke_test_cmd": "Kiem tra http://127.0.0.1:7897/ tra HTTP 200.",
        "pip_packages": [],
        "system_deps": ["python", "ollama-optional"],
        "upstream_repo": "",
        "public_fallback_app": "16-memos-pro-v02",
        "extra_raw_files": ["1130_Trung_Tam_Dieu_Phoi_Web_V01.py", "1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01.py"],
    },
    "10-tro-ly-facebook-cdp-9230": {
        "entry_file": "1130_Ket_Noi_Da_Kenh_KTCS_V01.py",
        "launch_cmd": 'python "1130_Ket_Noi_Da_Kenh_KTCS_V01.py" --dry-run',
        "port": 9230,
        "health_url": None,
        "smoke_test_cmd": 'python "1130_Ket_Noi_Da_Kenh_KTCS_V01.py" --dry-run',
        "pip_packages": ["requests", "websocket-client"],
        "system_deps": ["python", "chrome"],
        "upstream_repo": "",
        "public_fallback_app": "06-mo-chrome-cdp-9230-sach",
        "extra_raw_files": ["1130_Ket_Noi_Da_Kenh_KTCS_V01.py", "02_QUAN_LY_CHROME_AI.py", "1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01.py"],
    },
    "11-tro-ly-zalo-oa-tu-te": {
        "entry_file": "1125_Zalo_OA_Kich_Ban_V01.py",
        "launch_cmd": 'python "1125_Zalo_OA_Kich_Ban_V01.py" --serve',
        "port": 7893,
        "health_url": "http://127.0.0.1:7893/api/health",
        "smoke_test_cmd": 'python "1125_Zalo_OA_Kich_Ban_V01.py" --self-test',
        "pip_packages": ["requests", "websocket-client"],
        "system_deps": ["python", "ollama-optional"],
        "upstream_repo": "",
        "public_fallback_app": "06-mo-chrome-cdp-9230-sach",
        "extra_raw_files": ["1125_Zalo_OA_Kich_Ban_V01.py"],
    },
    "12-xuong-reels-ai-v42-va-workspace-mcp": {
        "entry_file": "1129_Workspace_MCP_Ca_Nhan_V01.py",
        "launch_cmd": 'python "1129_Workspace_MCP_Ca_Nhan_V01.py" --serve',
        "port": 8765,
        "health_url": "http://127.0.0.1:8765/api/health",
        "smoke_test_cmd": 'python "1129_Workspace_MCP_Ca_Nhan_V01.py" --self-test',
        "pip_packages": ["requests", "Pillow", "customtkinter", "numpy", "psutil", "pyperclip", "pyautogui", "keyboard", "google-api-python-client", "google-auth-oauthlib"],
        "system_deps": ["python-3.12", "ffmpeg"],
        "upstream_repo": "",
        "public_fallback_app": "20-ktcs-hub-6-tinh-hoa-v02",
        "extra_raw_files": ["1129_Workspace_MCP_Ca_Nhan_V01.py", "Reels_AI_V42/ai_studio_config.json"],
    },
    "13-xuong-phim-ai-tron-goi-v700-pro": {
        "entry_file": "core/studio_app.py",
        "launch_cmd": 'python "core\\studio_app.py"',
        "port": 7904,
        "health_url": None,
        "smoke_test_cmd": 'python -c "import sys; sys.path.insert(0, \'core\'); import config, psychology_engine, video_engine, audio_post_engine, ktcs_unified_tts; print(\'OK\')"',
        "pip_packages": ["customtkinter", "python-dotenv", "edge-tts", "requests", "Pillow", "websocket-client", "google-genai", "gTTS"],
        "system_deps": ["python-3.12", "ffmpeg"],
        "upstream_repo": "",
        "public_fallback_app": "",
        "extra_raw_files": [
            "core/studio_app.py",
            "core/config.py",
            "core/psychology_engine.py",
            "core/video_engine.py",
            "core/audio_post_engine.py",
            "core/ktcs_unified_tts.py",
            "core/server_xem_phim_7904.py",
            "core/kich_ban_mau_v700_pro.json",
        ],
    },
    "14-stirling-pdf-pro-v02": {
        "entry_file": "core/stirling_pdf_server.py",
        "launch_cmd": 'python "core\\stirling_pdf_server.py"',
        "port": 8101,
        "health_url": "http://127.0.0.1:8101/api/health",
        "smoke_test_cmd": "Kiem tra http://127.0.0.1:8101/api/health tra 200 OK & chay thu 1 Preset PDF mau.",
        "pip_packages": ["PyMuPDF", "Pillow", "qrcode"],
        "system_deps": ["python-3.12"],
        "upstream_repo": "https://github.com/Stirling-Tools/Stirling-PDF",
        "public_fallback_app": "",
        "extra_raw_files": ["core/stirling_pdf_server.py", "core/ktcs_iceberg_shared.py"],
    },
    "15-actual-budget-pro-v02": {
        "entry_file": "core/actual_budget_server.py",
        "launch_cmd": 'python "core\\actual_budget_server.py"',
        "port": 8102,
        "health_url": "http://127.0.0.1:8102/api/health",
        "smoke_test_cmd": "Kiem tra http://127.0.0.1:8102/api/health tra 200 OK & SQLite tao dung trong KTCS_BI_MAT_CA_NHAN/actual_data/.",
        "pip_packages": [],
        "system_deps": ["python"],
        "upstream_repo": "https://github.com/actualbudget/actual",
        "public_fallback_app": "",
        "extra_raw_files": ["core/actual_budget_server.py", "core/ktcs_iceberg_shared.py"],
    },
    "16-memos-pro-v02": {
        "entry_file": "core/memos_local_server.py",
        "launch_cmd": 'python "core\\memos_local_server.py"',
        "port": 8103,
        "health_url": "http://127.0.0.1:8103/api/health",
        "smoke_test_cmd": "Kiem tra http://127.0.0.1:8103/api/health va /api/v1/memos tra 200 OK.",
        "pip_packages": [],
        "system_deps": ["python"],
        "upstream_repo": "https://github.com/usememos/memos",
        "public_fallback_app": "",
        "extra_raw_files": ["core/memos_local_server.py", "core/ktcs_iceberg_shared.py", "core/memos_mau_biet_on_o2.md"],
    },
    "17-excalidraw-studio-v02": {
        "entry_file": "core/excalidraw_studio_server.py",
        "launch_cmd": 'python "core\\excalidraw_studio_server.py"',
        "port": 8104,
        "health_url": "http://127.0.0.1:8104/api/health",
        "smoke_test_cmd": "Kiem tra http://127.0.0.1:8104/api/health tra 200 OK, nap du 5 mau & 8 icon SVG offline.",
        "pip_packages": [],
        "system_deps": ["python"],
        "upstream_repo": "https://github.com/excalidraw/excalidraw",
        "public_fallback_app": "",
        "extra_raw_files": ["core/excalidraw_studio_server.py", "core/ktcs_iceberg_shared.py"],
    },
    "18-lossless-cut-studio-v02": {
        "entry_file": "core/losslesscut_companion.py",
        "launch_cmd": 'python "core\\losslesscut_companion.py"',
        "port": 8105,
        "health_url": "http://127.0.0.1:8105/api/health",
        "smoke_test_cmd": "Kiem tra http://127.0.0.1:8105/api/health tra 200 OK; tuy chon chay core/tai_losslesscut_portable.py de tai ban chinh hang.",
        "pip_packages": [],
        "system_deps": ["python", "ffmpeg"],
        "upstream_repo": "https://github.com/mifi/lossless-cut",
        "public_fallback_app": "",
        "extra_raw_files": ["core/losslesscut_companion.py", "core/tai_losslesscut_portable.py", "core/ktcs_iceberg_shared.py"],
    },
    "19-open-habit-tracker-v02": {
        "entry_file": "core/open_habit_tracker_server.py",
        "launch_cmd": 'python "core\\open_habit_tracker_server.py"',
        "port": 8106,
        "health_url": "http://127.0.0.1:8106/api/health",
        "smoke_test_cmd": "Kiem tra http://127.0.0.1:8106/api/health tra 200 OK & du 3 thuc the Habits + Tasks + Notes.",
        "pip_packages": ["PyYAML"],
        "system_deps": ["python"],
        "upstream_repo": "https://github.com/Jinjinov/OpenHabitTracker",
        "public_fallback_app": "",
        "extra_raw_files": ["core/open_habit_tracker_server.py", "core/ktcs_iceberg_shared.py"],
    },
    "20-ktcs-hub-6-tinh-hoa-v02": {
        "entry_file": "core/run_all_daemons.py",
        "launch_cmd": 'python "core\\run_all_daemons.py"',
        "port": 8100,
        "health_url": "http://127.0.0.1:8100/api/health",
        "smoke_test_cmd": "Kiem tra 7/7 cong 8100-8106 tra /api/health HTTP 200 OK.",
        "pip_packages": ["PyMuPDF", "Pillow", "qrcode", "PyYAML"],
        "system_deps": ["python", "ffmpeg"],
        "upstream_repo": "",
        "public_fallback_app": "",
        "extra_raw_files": ["core/ktcs_hub_server.py", "core/run_all_daemons.py", "core/KTCS_Hub_6_Ung_Dung.html", "core/ktcs_iceberg_shared.py"],
    },
}

CORE_PRIORITY_FILES = [
    "SETUP_1_CHAM.md",
    "MANIFEST.json",
    "AGENTS.md",
    "README.md",
    "app.json",
    "config.example.json",
    "config.mau.json",
    ".env.example",
    "core/requirements.txt",
    "core/ktcs_custom_override.py",
    "chay_ung_dung.bat",
    "dung_toan_bo.bat",
]

PRIVATE_EXTRA_FILES: dict[str, list[str]] = {
    "07-xuong-phim-ffmpeg-cpu": ["1130_Xuong_Phim_Tu_Hoc_CPU_V01.py", "1125_Phim_Trung_Nien_V01.py", "chay_ung_dung.bat"],
    "08-neonclipping-cat-clip-ai": ["app.py", "chay_ung_dung.bat"],
    "09-kho-tri-thuc-sqlite-ollama": ["1130_Trung_Tam_Dieu_Phoi_Web_V01.py", "1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01.py", "chay_ung_dung.bat"],
    "10-tro-ly-facebook-cdp-9230": ["1130_Ket_Noi_Da_Kenh_KTCS_V01.py", "02_QUAN_LY_CHROME_AI.py", "chay_ung_dung.bat"],
    "11-tro-ly-zalo-oa-tu-te": ["1125_Zalo_OA_Kich_Ban_V01.py", "chay_ung_dung.bat"],
    "12-xuong-reels-ai-v42-va-workspace-mcp": ["1129_Workspace_MCP_Ca_Nhan_V01.py", "Reels_AI_V42/ai_studio_config.json", "chay_ung_dung.bat"],
}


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
                print("\n[DUNG KHAN CAP] Ctrl + Shift + Q — Dung kiem ke GPS an toan!", flush=True)
                os._exit(130)
            time.sleep(0.08)
    except Exception:
        return


def get_github_token() -> str | None:
    tok = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if tok:
        return tok.strip()
    try:
        out = subprocess.check_output(["git", "remote", "-v"], cwd=str(WEBSITE_ROOT), text=True, stderr=subprocess.DEVNULL)
        m = re.search(r"https://([^:@]+):?([^@]*)@github\.com", out)
        if m:
            cand = m.group(2) if m.group(2) else m.group(1)
            if cand and cand.startswith(("gho_", "ghp_", "github_pat_")):
                return cand
    except Exception:
        pass
    return None


def build_bootstrap_pc_prompt() -> str:
    return (
        "Bạn là Tổng Chỉ Huy Chuẩn Bị Máy Tính Windows (CPU-only) của hệ sinh thái **Kiến Tạo Cuộc Sống xAI — https://kc2027.life**.\n"
        "Hãy khám sức khỏe & dựng sẵn môi trường sạch lần đầu cho tôi (học viên 38–58 tuổi) để từ nay kéo mọi ứng dụng trên kc2027.life chạy mượt 1 chạm:\n"
        "1. Tự chọn thư mục gốc di động: nếu máy có ổ `D:\\` thì dùng `D:\\KTCS_Diamond_2027` và `D:\\Video\\`; nếu chỉ có ổ `C:\\` thì dùng `%USERPROFILE%\\KTCS_Diamond_2027` và `%USERPROFILE%\\Videos\\KTCS_Video\\`. Tạo sẵn thư mục bí mật ngoài Git `KTCS_BI_MAT_CA_NHAN`.\n"
        "2. Kiểm tra nhanh `git`, `python` (3.10+), `ffmpeg`, Google Chrome. Chỉ báo/hướng dẫn cài thứ thực sự thiếu bằng `winget` (VD: `winget install Git.Git`, `winget install Python.Python.3.12`, `winget install Gyan.FFmpeg`) — KHÔNG ép cài Docker nặng.\n"
        "3. Kéo kho Public chuẩn `https://github.com/tuangemini/kc2027.life.git` (bằng `git clone --depth 1` nếu có git, nếu chưa thì tải thẳng `skill-hoc-vien/SKILL.md` và `catalog.json` từ https://kc2027.life/ — tuyệt đối không đòi file `.zip`).\n"
        "4. Đọc và ghi nhớ kỹ năng học viên tại https://kc2027.life/skill-hoc-vien/SKILL.md (Luật 3 Ngăn Lego `core/` + `custom/`, Tảng Băng Trôi 2 Chế Độ, cấm gọi trực tiếp `pip.exe` — chỉ dùng `python -m pip`, xử lý `WinError 4551`, cấm đụng Chrome `User Data`/`Cookies`/`Login Data`, cấm `git push` khi chưa duyệt, phím dừng khẩn cấp `Ctrl + Shift + Q`).\n"
        "5. Chạy Cổng Soi Đèn Bảo Mật `01_LOI_CHUAN/scripts/1218_Soi_Den_Bao_Mat_V01.py --target .`, rồi báo cáo ngắn gọn tiếng Việt + link bấm mở thẳng thư mục dự án (không bọc URL trong dấu backtick) và hỏi hôm nay tôi muốn mở ứng dụng nào!"
    )


def write_setup_1_cham(box_dir: Path, meta: dict, rt: dict, rb: dict) -> None:
    mode = rt["runtime_mode"]
    mode_guide = {
        "WEB_INSTANT": "Chạy trực tiếp trên trình duyệt hoặc nhờ Antigravity Web xuất ngay file HTML mới hoàn chỉnh cho riêng bạn mà không cần cài đặt phần mềm.",
        "WEB_TO_PC_HYBRID": "Trên Web Cloud, AI tạo sẵn `config.json` mẫu và `Cai_Dat_Va_Chay_1_Cham.bat`. Trên PC Windows, nhấp đúp `chay_ung_dung.bat` để chạy cục bộ.",
        "PC_DESKTOP_APP": "Chạy trên Google Antigravity bản PC Windows (CPU-only): tự chọn `D:\\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\\KTCS_Diamond_2027`), tạo `KTCS_BI_MAT_CA_NHAN`, cài gói thiếu bằng `python -m pip` và chạy 1 chạm.",
    }[mode]

    tier_note = (
        "Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`."
        if meta.get("tier") == "Public"
        else f"Tầng **Diamond xAI 2027 (Đã mở quyền công khai 100% cho học viên)**: toàn bộ mã nguồn thật đã có sẵn tại CẢ HAI kho `https://github.com/{PUBLIC_REPO}` và `https://github.com/{PRIVATE_REPO}` — không cần xin quyền, không còn lỗi 404!"
    )
    pip_note = ", ".join(rb.get("pip_packages") or []) or "Không cần cài thêm gói Python ngoài"
    sys_note = ", ".join(rb.get("system_deps") or []) or "Chỉ cần trình duyệt web hiện đại"
    port_note = f"http://127.0.0.1:{rb['port']}/" if rb.get("port") else "Không cần mở cổng cục bộ"
    upstream_line = f"- **Nguồn gốc mã nguồn mở:** {rb['upstream_repo']}\n" if rb.get("upstream_repo") else ""

    content = (
        f"# ⚡ SETUP 1 CHẠM — {meta['name']}\n\n"
        f"- **Chế độ chạy:** {rt['runtime_label']} (`{mode}`)\n"
        f"- **Chuyển hóa:** {meta['pain_to_result']}\n"
        f"- **Tiết kiệm ước tính:** ~{meta['hours_saved_per_week']} giờ/tuần | **Trụ cột:** {meta['pillar']}\n"
        f"- **Điểm chạy chính:** `{rb.get('entry_file')}` | **Địa chỉ:** {port_note}\n"
        f"- **Yêu cầu hệ thống:** {sys_note}\n"
        f"- **Gói Python (`python -m pip`):** {pip_note}\n"
        f"{upstream_line}"
        f"- **Kho lưu trữ:** {tier_note}\n\n"
        f"## 1. Công dụng ngắn gọn\n{meta['description']}\n\n"
        f"## 2. File cấu hình & Bảo mật 3 lớp\n"
        f"- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).\n"
        f"- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa riêng của bạn.\n"
        f"- Tuyệt đối không sửa đè `core/`; mọi tùy biến đặt trong `custom/`.\n\n"
        f"## 3. Cách chạy & Kiểm chứng 1 chạm\n"
        f"- {mode_guide}\n"
        f"- Lệnh khởi chạy: `{rb.get('launch_cmd')}`\n"
        f"- Tự kiểm chứng: `{rb.get('smoke_test_cmd')}`\n"
        f"- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp an toàn.\n"
    )
    (box_dir / "SETUP_1_CHAM.md").write_text(content, encoding="utf-8")


def collect_existing_raw_files(box_dir: Path, repo_slug: str, folder_path: str, extra_list: list[str] | None = None) -> list[str]:
    candidates = list(CORE_PRIORITY_FILES) + (extra_list or [])
    seen: set[str] = set()
    urls: list[str] = []
    for rel in candidates:
        if rel in seen or "__pycache__" in rel or rel.endswith(".pyc"):
            continue
        p = box_dir / rel
        if p.exists() and p.is_file():
            seen.add(rel)
            urls.append(f"https://raw.githubusercontent.com/{repo_slug}/{BRANCH}/{folder_path}/{rel}")
    return urls


def build_web_prompt(meta: dict, rb: dict) -> str:
    raw_lines = "\n".join(f"  - {u}" for u in meta["raw_files"])
    mode = meta["runtime_mode"]
    port = rb.get("port")
    entry = rb.get("entry_file", "chay_ung_dung.bat")
    pip_pkgs = rb.get("pip_packages") or []
    pip_cmd = "python -m pip install --user -r core/requirements.txt" if pip_pkgs else "(Không cần cài gói Python ngoài)"

    if mode == "WEB_INSTANT":
        cloud_rule = (
            "Đây là ứng dụng chạy ngay trên Web (`WEB_INSTANT`): hãy đọc toàn bộ mã nguồn thật trong danh sách `raw_files` ở trên rồi xuất ngay cho tôi một tệp `.html` độc lập hoàn chỉnh cá nhân hóa theo nhu cầu của tôi "
            "(font `Be Vietnam Pro`, cỡ chữ tối thiểu `18px`, công tắc Tảng Băng Trôi `🟢 Chế Độ Nhàn Thân` ↔ `⚙️ Mở Rộng Chuyên Sâu`, nút `A-/A+`, `❓ Hướng Dẫn 60s` giọng `vi-VN`, `↩️ Mặc Định`, nút `⬇️ Tải HTML`, không rớt từ mồ côi và không dùng số 4 trong cấu trúc trang). "
            "Tuyệt đối KHÔNG yêu cầu tôi nén `.zip` hay đụng ổ đĩa cục bộ."
        )
    else:
        url_open = f'start "" "http://127.0.0.1:{port}/"\n' if port else ""
        cloud_rule = (
            f"Đây là ứng dụng `{mode}` chạy trên Windows CPU-only: bạn đang ở Antigravity Web Cloud nên TUYỆT ĐỐI KHÔNG yêu cầu đọc/ghi trực tiếp ổ `C:\\` hay `D:\\` trên Cloud và KHÔNG đòi tôi tải `.zip` lên.\n"
            f"Hãy đọc danh sách `raw_files` ở trên rồi xuất ngay cho tôi **2 tệp tải về máy Windows**:\n"
            f"1) `config.json` mẫu hoàn chỉnh (chỉ chứa placeholder an toàn, hướng dẫn đặt vào `KTCS_BI_MAT_CA_NHAN`).\n"
            f"2) `Cai_Dat_Va_Chay_1_Cham.bat` tự động: chọn `D:\\KTCS_Diamond_2027` (hoặc `%USERPROFILE%\\KTCS_Diamond_2027` nếu không có ổ D), tạo `KTCS_BI_MAT_CA_NHAN` + thư mục Video, kiểm tra `python` (cấm `pip.exe` — dùng `{pip_cmd}`), chạy `{entry}`, tích hợp ghi chú phím dừng `Ctrl + Shift + Q`.\n"
            f"Gợi ý dòng mở giao diện trong `.bat`: `{url_open.strip() or entry}`"
        )

    private_note = ""
    if meta["tier"] == "Diamond":
        private_note = (
            f"\n- Kho Diamond xAI 2027 (ĐÃ MỞ CÔNG KHAI 100% cho học viên): `{PRIVATE_REPO}` -> {meta['github_tree_url']} "
            f"(đồng thời toàn bộ mã nguồn thật cũng có sẵn tại kho `{PUBLIC_REPO}` ở trên — không cần xin quyền!)."
        )

    return (
        f"Bạn là trợ lý KTCS xAI đồng hành cùng học viên 38–58 tuổi. Hãy triển khai giúp tôi ứng dụng: **{meta['name']}**.\n"
        f"TỌA ĐỘ GPS GITHUB CHÍNH XÁC:\n"
        f"- Kho công khai chuẩn: `{PUBLIC_REPO}` (nhánh `{BRANCH}`)\n"
        f"- Đường dẫn thư mục: `{meta['folder_path']}`\n"
        f"- Cây thư mục: {meta.get('public_mirror_tree_url', meta['github_tree_url'])}\n"
        f"- Link trực tiếp trên web: {meta['live_url']}{private_note}\n"
        f"- Danh sách tệp lõi đọc thẳng (`raw.githubusercontent.com`):\n{raw_lines}\n\n"
        f"QUY TẮC 3 TẦNG DỰ PHÒNG (BẮT BUỘC):\n"
        f"1. Ưu tiên đọc kho `{PUBLIC_REPO}` qua plugin GitHub hoặc `git clone --depth 1 https://github.com/{PUBLIC_REPO}.git`.\n"
        f"2. Nếu chưa nối plugin GitHub (hoặc mới nối hãy nhắc tôi bấm **`+ New Conversation`** rồi dán lại), tự đọc trực tiếp danh sách `raw.githubusercontent.com` và `{meta['live_url']}`.\n"
        f"3. Tuyệt đối KHÔNG dừng lại đòi tôi tải file `.zip` lên.\n\n"
        f"YÊU CẦU ĐẦU RA:\n{cloud_rule}"
    )


def build_pc_prompt(meta: dict, rb: dict) -> str:
    is_diamond = meta["tier"] == "Diamond"
    target_repo = meta["repo"]
    clone_url = f"https://github.com/{target_repo}.git"
    public_clone_url = f"https://github.com/{PUBLIC_REPO}.git"
    slug = meta["folder_path"].split("/")[-1]
    entry = rb.get("entry_file", "chay_ung_dung.bat")
    launch = rb.get("launch_cmd", f'call "chay_ung_dung.bat"')
    port = rb.get("port")
    health = rb.get("health_url") or meta["live_url"]
    smoke = rb.get("smoke_test_cmd", "Kiem tra khoi chay sach, 0 loi.")
    pip_pkgs = rb.get("pip_packages") or []
    sys_deps = rb.get("system_deps") or []
    upstream = rb.get("upstream_repo", "")
    fb_app = rb.get("public_fallback_app", "")

    if is_diamond:
        raw_sample = ", ".join(meta["raw_files"][:6])
        fetch_step = (
            f"2. **Kéo mã 3 tầng mở công khai (KHÔNG còn lỗi 404 / KHÔNG cần xin quyền):**\n"
            f"   - Cả hai kho `{clone_url}` và `{public_clone_url}` đều **ĐÃ MỞ CÔNG KHAI 100%** chứa đầy đủ mã nguồn thật.\n"
            f"   - Tầng 1: Nếu có `git`, chạy `git clone --depth 1 {public_clone_url} \"<ROOT>\\kc2027.life\"` (nếu đã có, chạy `Cap_Nhat_Loi_Khong_Xung_Dot.bat`). Hoặc clone trực tiếp `{clone_url}`.\n"
            f"   - Tầng 2: Nếu máy CHƯA có `git`, tự tải trực tiếp toàn bộ `raw_files` của `{meta['folder_path']}` bằng Python `urllib.request` / PowerShell `Invoke-WebRequest` (VD: {raw_sample}).\n"
            f"   - Tầng 3: Dự phòng tham khảo tại {meta['live_url']} và https://kc2027.life/catalog.json."
        )
    else:
        raw_sample = ", ".join(meta["raw_files"][:6])
        fetch_step = (
            f"2. **Kéo mã 3 tầng không bao giờ kẹt (Cấm đòi `.zip`):**\n"
            f"   - Tầng 1: Nếu có `git`, chạy `git clone --depth 1 {public_clone_url} \"<ROOT>\\kc2027.life\"` (nếu đã có, chạy `Cap_Nhat_Loi_Khong_Xung_Dot.bat` để bảo toàn 100% `custom/` & `03_SANG_TAO_CUA_TOI/`).\n"
            f"   - Tầng 2: Nếu máy CHƯA có `git`, tự tải trực tiếp toàn bộ `raw_files` của `{meta['folder_path']}` bằng Python `urllib.request` / PowerShell `Invoke-WebRequest` (VD: {raw_sample}).\n"
            f"   - Tầng 3: Tra cứu bổ sung tại {meta['live_url']} và https://kc2027.life/catalog.json."
        )

    deps_parts = []
    if "python-3.12" in sys_deps:
        deps_parts.append("`Python 3.10–3.13` (QUAN TRỌNG: nếu máy đang dùng **Python 3.14+**, cài song song `winget install -e --id Python.Python.3.12 --scope user` không phá bản 3.14 rồi tạo `.venv` bằng Python 3.12 để tránh lỗi wheel cho `av`/`faster-whisper`/`PyMuPDF`)")
    elif "python" in sys_deps:
        deps_parts.append("`python` (3.10+, hướng dẫn `winget install Python.Python.3.12` nếu thiếu)")
    if "ffmpeg" in sys_deps:
        deps_parts.append("`ffmpeg` (hướng dẫn `winget install Gyan.FFmpeg` nếu thiếu)")
    if "chrome" in sys_deps:
        deps_parts.append("Google Chrome (cổng sạch `9230` tách biệt khỏi cổng `9233` của Google Flow)")
    if "ollama-optional" in sys_deps:
        deps_parts.append("Ollama (tùy chọn — app vẫn chạy mượt khi chưa có Ollama)")
    deps_line = ", ".join(deps_parts) if deps_parts else "Không bắt buộc phần mềm phụ (chạy thuần trình duyệt/Windows)"

    if pip_pkgs:
        pip_line = f"Cài gói thiếu CHỈ bằng `python -m pip install --user -r core/requirements.txt` (hoặc `.venv\\Scripts\\python.exe -m pip install -r core/requirements.txt` nếu dùng `.venv` Python 3.12; CẤM gọi trực tiếp `pip.exe`!). Gói cần có: {', '.join(pip_pkgs)}."
    else:
        pip_line = "Ứng dụng này KHÔNG cần cài gói Python ngoài (`0` pip bắt buộc)."

    upstream_line = f"\n- **Nguồn gốc mã nguồn mở:** {upstream}" if upstream else ""
    port_line = f"\n- **Cổng cục bộ:** `http://127.0.0.1:{port}/`" if port else ""

    return (
        f"Bạn là trợ lý KTCS xAI chạy trên Google Antigravity PC (Windows 11 CPU-only). Hãy kéo, cài đặt và chạy hoàn chỉnh ứng dụng: **{meta['name']}**.\n\n"
        f"TỌA ĐỘ GPS GITHUB CHÍNH XÁC:\n"
        f"- Kho chính: `{target_repo}` ({clone_url}, nhánh `{BRANCH}`)\n"
        f"- Thư mục ứng dụng: `{meta['folder_path']}`\n"
        f"- Cây thư mục: {meta['github_tree_url']}\n"
        f"- Link hướng dẫn nhanh: {meta['live_url']}{port_line}{upstream_line}\n\n"
        f"QUY TRÌNH 7 LỚP TỰ CHỮA LỖI (BẮT BUỘC THỰC HIỆN ĐỦ):\n"
        f"1. **Thư mục di động & Bảo mật ngoài Git (Không lỗi thiếu ổ `D:`):**\n"
        f"   - Tự kiểm tra: nếu có ổ `D:\\` đặt `<ROOT>` = `D:\\KTCS_Diamond_2027` và `<VIDEO>` = `D:\\Video\\`; nếu chỉ có ổ `C:\\` đặt `<ROOT>` = `%USERPROFILE%\\KTCS_Diamond_2027` và `<VIDEO>` = `%USERPROFILE%\\Videos\\KTCS_Video\\`.\n"
        f"   - Tạo `<ROOT>\\KTCS_BI_MAT_CA_NHAN` (ngoài Git). Sao chép `config.mau.json` sang đó (TUYỆT ĐỐI không ghi đè cấu hình/DB cá nhân nếu đã tồn tại).\n"
        f"{fetch_step}\n"
        f"3. **Kiểm tra môi trường đúng thứ cần & Cài gói an toàn:**\n"
        f"   - Yêu cầu hệ thống: {deps_line}.\n"
        f"   - {pip_line}\n"
        f"   - Đặt biến CPU-only (`OLLAMA_LLM_LIBRARY=cpu`, `OLLAMA_VULKAN=false`, `CUDA_VISIBLE_DEVICES=-1`). Nếu Windows chặn `.exe` chưa ký (`WinError 4551`), giữ nguyên bản gốc và chạy engine Python tương thích.\n"
        f"4. **Kiến trúc 3 Ngăn Lego & Tảng Băng Trôi 2 Chế Độ:**\n"
        f"   - Giữ `core/` chỉ đọc; mọi tùy biến đặt vào `custom/` hoặc `03_SANG_TAO_CUA_TOI/`.\n"
        f"   - Không lược bỏ tính năng gốc (`🟢 Chế Độ Nhàn Thân` ↔ `⚙️ Mở Rộng Chuyên Sâu`, font `Be Vietnam Pro`, `>=18px`, `A-/A+`, `❓ Hướng Dẫn 60s` `vi-VN`, `↩️ Mặc Định`, không dùng số 4 trong cấu trúc trang, phím dừng khẩn cấp `Ctrl + Shift + Q`).\n"
        f"   - TUYỆT ĐỐI không đụng mật khẩu Chrome, `User Data`, `Cookies`, `Login Data`, hay `git push` khi tôi chưa duyệt.\n"
        f"5. **Khởi chạy chính xác:**\n"
        f"   - Điểm vào: `{entry}` (hoặc nhấp đúp `chay_ung_dung.bat` trong `{meta['folder_path']}`).\n"
        f"   - Lệnh chạy trực tiếp: `{launch}`\n"
        f"6. **Cổng tự kiểm chứng (BẮT BUỘC trước khi báo xong):**\n"
        f"   - {smoke}\n"
        f"   - Địa chỉ kiểm tra: {health}\n"
        f"   - Xác nhận UTF-8 tiếng Việt sạch, `0` rò rỉ khóa bí mật; nếu có lỗi phải tự khắc phục xong mới bàn giao.\n"
        f"7. **Bàn giao 1 chạm thân thiện tuổi 38–58:**\n"
        f"   - Trả về link bấm mở thẳng trình duyệt (KHÔNG bọc URL trong dấu backtick) + link mở thẳng thư mục `<ROOT>` và tệp `chay_ung_dung.bat` + 3 bước bấm chuột đầu tiên ngắn gọn!"
    )


def build_quick_prompt(meta: dict, rb: dict) -> str:
    slug = meta["folder_path"].split("/")[-1]
    port_txt = f" (mở http://127.0.0.1:{rb['port']}/)" if rb.get("port") else ""
    return (
        f"Áp dụng Skill `ktcs-antigravity-hoc-vien` (https://kc2027.life/skill-hoc-vien/SKILL.md) và 7 Luật V3.\n"
        f"Hãy kéo và chạy ngay ứng dụng `{slug}` (**{meta['name']}**) từ kho `{meta['repo']}` (dự phòng Public `{PUBLIC_REPO}` -> `{meta['folder_path']}`).\n"
        f"Tự chọn ổ `D:\\` hoặc `%USERPROFILE%`, cài gói thiếu bằng `python -m pip`, giữ `core/` + `custom/`, kiểm chứng `{rb.get('entry_file')}` hoạt động thật{port_txt} và bàn giao link 1 chạm kèm thư mục dự án."
    )


def build_gps_and_catalog() -> dict:
    apps_summary: list[dict] = []
    pub_apps_root = PUBLIC_DIR / "02_KHO_UNG_DUNG"
    priv_apps_root = PRIVATE_DIR / "02_KHO_UNG_DUNG"

    for app_dir in sorted(pub_apps_root.iterdir(), key=lambda p: p.name.lower()):
        if not app_dir.is_dir():
            continue
        meta_path = app_dir / "app.json"
        if not meta_path.exists():
            continue

        slug = app_dir.name
        meta = json.loads(meta_path.read_text(encoding="utf-8"))
        rt = RUNTIME_CONFIG.get(slug, {
            "runtime_mode": "WEB_TO_PC_HYBRID",
            "runtime_label": "🟡 Web → Windows 1 Chạm",
            "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/{slug}/SETUP_1_CHAM.md",
        })
        rb = APP_RUNBOOK.get(slug, {
            "entry_file": meta.get("entry_file", "chay_ung_dung.bat"),
            "launch_cmd": 'call "chay_ung_dung.bat"',
            "port": meta.get("port"),
            "health_url": None,
            "smoke_test_cmd": "Kiem tra chay sach khong loi.",
            "pip_packages": [],
            "system_deps": ["python"],
            "upstream_repo": meta.get("upstream_repo", ""),
            "public_fallback_app": "",
            "extra_raw_files": [],
        })

        # 1. Tao SETUP_1_CHAM.md o ca 2 kho
        write_setup_1_cham(app_dir, meta, rt, rb)
        priv_box = priv_apps_root / slug
        if priv_box.exists():
            write_setup_1_cham(priv_box, meta, rt, rb)

        # 2. Gan toa do GPS that 100% + day du raw_files
        folder_path = f"02_KHO_UNG_DUNG/{slug}"
        is_diamond = str(meta.get("tier", "")).lower() == "diamond"
        primary_repo = PRIVATE_REPO if is_diamond else PUBLIC_REPO

        public_raws = collect_existing_raw_files(app_dir, PUBLIC_REPO, folder_path, rb.get("extra_raw_files", []))
        private_raws = (
            collect_existing_raw_files(priv_box, PRIVATE_REPO, folder_path, PRIVATE_EXTRA_FILES.get(slug, []))
            if (is_diamond and priv_box.exists())
            else []
        )

        meta.update({
            "repo": primary_repo,
            "branch": BRANCH,
            "folder_path": folder_path,
            "folder": folder_path,
            "entry_file": rb["entry_file"],
            "github_tree_url": f"https://github.com/{primary_repo}/tree/{BRANCH}/{folder_path}",
            "public_mirror_tree_url": f"https://github.com/{PUBLIC_REPO}/tree/{BRANCH}/{folder_path}",
            "raw_files": public_raws,
            "private_raw_files": private_raws,
            "live_url": rt["live_url"],
            "runtime_mode": rt["runtime_mode"],
            "runtime_label": rt["runtime_label"],
            "runbook": {
                "entry_file": rb["entry_file"],
                "launch_cmd": rb["launch_cmd"],
                "port": rb["port"],
                "health_url": rb["health_url"],
                "smoke_test_cmd": rb["smoke_test_cmd"],
                "pip_packages": rb["pip_packages"],
                "system_deps": rb["system_deps"],
                "upstream_repo": rb["upstream_repo"],
                "public_fallback_app": rb["public_fallback_app"],
            },
        })
        meta["web_prompt"] = build_web_prompt(meta, rb)
        meta["pc_prompt"] = build_pc_prompt(meta, rb)
        meta["quick_prompt"] = build_quick_prompt(meta, rb)
        # Smart default: WEB_INSTANT -> web_prompt, PC/HYBRID -> pc_prompt!
        meta["install_prompt"] = meta["web_prompt"] if rt["runtime_mode"] == "WEB_INSTANT" else meta["pc_prompt"]

        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if priv_box.exists():
            (priv_box / "app.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        apps_summary.append(meta)

    total_weekly = sum(int(a.get("hours_saved_per_week", 0)) for a in apps_summary)
    public_count = sum(1 for a in apps_summary if str(a.get("tier", "")).lower() == "public")
    diamond_count = sum(1 for a in apps_summary if str(a.get("tier", "")).lower() == "diamond")

    catalog = {
        "schema_version": "3.0-gps-7layers",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ecosystem": "Kiến Tạo Cuộc Sống xAI — Diamond xAI 2027",
        "founder": "Tuấn Tử Tế Từ Tâm",
        "zalo_oa": "+8493333369",
        "domain": DOMAIN_BASE,
        "public_repo": PUBLIC_REPO,
        "private_repo": PRIVATE_REPO,
        "branch": BRANCH,
        "bootstrap_pc_prompt": build_bootstrap_pc_prompt(),
        "stats": {
            "total_apps": len(apps_summary),
            "public_apps": public_count,
            "diamond_apps": diamond_count,
            "web_instant_apps": sum(1 for a in apps_summary if a["runtime_mode"] == "WEB_INSTANT"),
            "hybrid_apps": sum(1 for a in apps_summary if a["runtime_mode"] == "WEB_TO_PC_HYBRID"),
            "pc_desktop_apps": sum(1 for a in apps_summary if a["runtime_mode"] == "PC_DESKTOP_APP"),
            "hours_saved_per_week_per_member": total_weekly,
            "diamond_members": 68,
            "community_yearly_hours_saved": total_weekly * 68 * 52,
        },
        "apps": apps_summary,
    }

    for target_repo_dir in (PUBLIC_DIR, PRIVATE_DIR):
        (target_repo_dir / "catalog.json").write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    print(
        f"[GPS V3 BUILD OK] Da gan toa do GPS 3 tang + 7 Lop Tu Chua Loi cho {len(apps_summary)} ung dung "
        f"(WEB_INSTANT={catalog['stats']['web_instant_apps']}, "
        f"HYBRID={catalog['stats']['hybrid_apps']}, "
        f"PC_DESKTOP={catalog['stats']['pc_desktop_apps']})."
    )
    return catalog


def check_url_status(url: str, token: str | None = None) -> int:
    headers = {"User-Agent": "KTCS-GPS-Verifier/3.0"}
    if PRIVATE_REPO in url and token:
        m = re.match(rf"https://github\.com/{re.escape(PRIVATE_REPO)}/tree/{BRANCH}/(.+)", url)
        if m:
            api_url = f"https://api.github.com/repos/{PRIVATE_REPO}/contents/{m.group(1)}?ref={BRANCH}"
            req = urllib.request.Request(api_url, headers={"Authorization": f"token {token}", "User-Agent": "KTCS-GPS"})
            try:
                with urllib.request.urlopen(req, timeout=15) as r:
                    return int(r.status)
            except urllib.error.HTTPError as e:
                return int(e.code)
        m2 = re.match(rf"https://raw\.githubusercontent\.com/{re.escape(PRIVATE_REPO)}/{BRANCH}/(.+)", url)
        if m2:
            api_url = f"https://api.github.com/repos/{PRIVATE_REPO}/contents/{m2.group(1)}?ref={BRANCH}"
            req = urllib.request.Request(api_url, headers={"Authorization": f"token {token}", "User-Agent": "KTCS-GPS"})
            try:
                with urllib.request.urlopen(req, timeout=15) as r:
                    return int(r.status)
            except urllib.error.HTTPError as e:
                return int(e.code)
    req = urllib.request.Request(url, headers=headers, method="GET")
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            return int(r.status)
    except urllib.error.HTTPError as e:
        return int(e.code)
    except Exception:
        return 0


def verify_all_urls_and_write_report() -> tuple[bool, dict]:
    cat_path = PUBLIC_DIR / "catalog.json"
    catalog = json.loads(cat_path.read_text(encoding="utf-8"))
    token = get_github_token()
    rows, failures = [], []
    total_checked = total_ok = 0

    portal_urls = [
        f"{DOMAIN_BASE}/",
        f"{DOMAIN_BASE}/yeu-cau.html",
        f"{DOMAIN_BASE}/catalog.json",
        f"{DOMAIN_BASE}/CATALOG.md",
        f"{DOMAIN_BASE}/CATALOG_AI_INDEX.md",
        f"{DOMAIN_BASE}/MANIFEST_TONG.json",
        f"{DOMAIN_BASE}/cam-nang-bat-dau.html",
        f"{DOMAIN_BASE}/skill-hoc-vien/SKILL.md",
        f"{DOMAIN_BASE}/skill-hoc-vien/nap-skill-gemini.html",
        f"{DOMAIN_BASE}/downloads/KTCS_Skill_ktcs-antigravity-hoc-vien_kc2027_V02.zip",
    ]
    for pu in portal_urls:
        st_p = check_url_status(pu)
        total_checked += 1
        if st_p == 200:
            total_ok += 1
        else:
            failures.append(f"PORTAL {st_p}: {pu}")

    for app in catalog["apps"]:
        if STOP_EVENT.is_set():
            raise SystemExit(130)
        tree_url = app["github_tree_url"]
        mirror_url = app.get("public_mirror_tree_url", tree_url)
        live_url = app["live_url"]
        raws = app.get("raw_files", [])
        st_tree = check_url_status(tree_url, token=token)
        st_mirror = check_url_status(mirror_url) if mirror_url != tree_url else st_tree
        st_live = check_url_status(live_url)
        raw_ok = 0
        for ru in raws:
            st_r = check_url_status(ru)
            total_checked += 1
            if st_r == 200:
                total_ok += 1
                raw_ok += 1
            else:
                failures.append(f"RAW {st_r}: {ru}")
        for label, u, st in [("TREE", tree_url, st_tree), ("MIRROR", mirror_url, st_mirror), ("LIVE", live_url, st_live)]:
            total_checked += 1
            if st == 200:
                total_ok += 1
            else:
                failures.append(f"{label} {st}: {u}")
        rows.append({
            "name": app["name"], "tier": app["tier"], "runtime_mode": app["runtime_mode"],
            "folder_path": app["folder_path"], "tree_status": st_tree,
            "raw_passed": f"{raw_ok}/{len(raws)}", "live_status": st_live, "live_url": live_url,
        })

    pct = round((total_ok / total_checked) * 100, 2) if total_checked else 0.0
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    md_lines = [
        "# BÁO CÁO ĐỒNG BỘ TỌA ĐỘ GPS GITHUB V3 — KC2027.LIFE (DIAMOND xAI 2027)",
        "",
        f"- **Thời điểm kiểm chứng:** `{now_str}`",
        f"- **Tổng số liên kết đã kiểm tra thực tế (`HTTP 200`):** **{total_ok}/{total_checked} ({pct}%)**",
        f"- **Số liên kết lỗi:** **{len(failures)}**",
        "",
        "| Sản phẩm | Tầng | Chế độ | Thư mục | Tree | Raw | Live |",
        "| :--- | :--- | :--- | :--- | :---: | :---: | :---: |",
    ]
    for r in rows:
        md_lines.append(
            f"| {r['name']} | {r['tier']} | `{r['runtime_mode']}` | `{r['folder_path']}` "
            f"| HTTP {r['tree_status']} | {r['raw_passed']} | HTTP {r['live_status']} |"
        )
    if failures:
        md_lines.append("\n## Danh sách lỗi\n")
        for f in failures:
            md_lines.append(f"- `{f}`")
    report_text = "\n".join(md_lines) + "\n"
    for dest in (PUBLIC_DIR / "sync" / "GEMINI_SYNC_REPORT.md", PRIVATE_DIR / "sync" / "GEMINI_SYNC_REPORT.md", GITHUB_ROOT / "sync" / "GEMINI_SYNC_REPORT.md"):
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(report_text, encoding="utf-8")
    summary = {"total_checked": total_checked, "total_ok": total_ok, "pass_rate_pct": pct, "failures": failures}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return (len(failures) == 0), summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Gan toa do GPS GitHub 3 tang + Dong Co Cau Lenh V3 cho kc2027.life")
    parser.add_argument("--build", action="store_true", help="Tao SETUP_1_CHAM.md, cap nhat app.json & catalog.json")
    parser.add_argument("--verify-urls", action="store_true", help="Kiem tra HTTP 200 tat ca URL va xuat sync/GEMINI_SYNC_REPORT.md")
    args = parser.parse_args()
    threading.Thread(target=_hotkey_watcher, daemon=True).start()
    if args.build or not args.verify_urls:
        build_gps_and_catalog()
    if args.verify_urls:
        ok, _ = verify_all_urls_and_write_report()
        return 0 if ok else 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

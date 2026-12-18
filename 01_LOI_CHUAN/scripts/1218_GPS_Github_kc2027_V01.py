#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
1218_GPS_Github_kc2027_V01.py
Kiem ke 100% cay ma nguon that tren GitHub (tuangemini/kc2027.life & tuangemini/diamond-xai-2027-vault),
gan toa do GPS 3 tang du phong vao tung app.json & catalog.json, sinh SETUP_1_CHAM.md cho moi ung dung,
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
        "live_url": f"{DOMAIN_BASE}/02_KHO_UNG_DUNG/04-website-ca-nhan-di-san/SETUP_1_CHAM.md",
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
    "nhat_ky_vrace.html",
    "Mo_Chrome_Cong_9230.bat",
    "kiem_tra_cdp_9230.py",
    "1125_Giao_An_Pho_Thong_V01.py",
    "Create-WebFromTemplate.ps1",
    "KTCS_ENGINE_V10_LOCKED/template_index.html",
    "KTCS_ENGINE_V10_LOCKED/audit_lecture.py",
    "chay_ung_dung.bat",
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


def write_setup_1_cham(box_dir: Path, meta: dict, rt: dict) -> None:
    mode = rt["runtime_mode"]
    mode_guide = {
        "WEB_INSTANT": "Chạy trực tiếp trên trình duyệt hoặc nhờ Antigravity Web xuất ngay file HTML mới hoàn chỉnh cho riêng bạn mà không cần cài đặt phần mềm.",
        "WEB_TO_PC_HYBRID": "Trên Antigravity Web, AI sẽ tạo sẵn file `config.json` mẫu và tệp `Cai_Dat_1_Cham.bat` để bạn tải về máy Windows, đặt khóa riêng vào `KTCS_BI_MAT_CA_NHAN` và chạy 1 chạm.",
        "PC_DESKTOP_APP": "Chạy trên Google Antigravity bản PC Windows (CPU-only): tự tải kho về thư mục `KTCS_Diamond_2027`, tạo sẵn `KTCS_BI_MAT_CA_NHAN`, `D:\\Video` và phím dừng `Ctrl + Shift + Q`.",
    }[mode]

    tier_note = (
        "Tầng **Public Mở**: toàn bộ mã nguồn có sẵn tại `https://github.com/tuangemini/kc2027.life`."
        if meta.get("tier") == "Public"
        else "Tầng **Diamond xAI 2027**: file mẫu & hướng dẫn mở công khai tại `tuangemini/kc2027.life`; mã nguồn chuyên sâu nằm tại kho Private `tuangemini/diamond-xai-2027-vault` (liên hệ Zalo `+8493333369`)."
    )

    content = (
        f"# ⚡ SETUP 1 CHẠM — {meta['name']}\n\n"
        f"- **Chế độ chạy:** {rt['runtime_label']} (`{mode}`)\n"
        f"- **Chuyển hóa:** {meta['pain_to_result']}\n"
        f"- **Tiết kiệm ước tính:** ~{meta['hours_saved_per_week']} giờ/tuần | **Trụ cột:** {meta['pillar']}\n"
        f"- **Kho lưu trữ:** {tier_note}\n\n"
        f"## 1. Công dụng ngắn gọn\n{meta['description']}\n\n"
        f"## 2. File cấu hình mẫu\n"
        f"- Tệp mẫu: `config.mau.json` và `.env.example` (chỉ chứa ô trống an toàn).\n"
        f"- Khi dùng trên Windows, sao chép sang thư mục `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa API của riêng bạn.\n\n"
        f"## 3. Cách chạy 1 chạm cho người mới\n"
        f"- {mode_guide}\n"
        f"- Nhấn **Ctrl + Shift + Q** bất kỳ lúc nào để dừng khẩn cấp script Python an toàn.\n"
    )
    (box_dir / "SETUP_1_CHAM.md").write_text(content, encoding="utf-8")


def collect_existing_raw_files(box_dir: Path, repo_slug: str, folder_path: str, extra_list: list[str] | None = None) -> list[str]:
    candidates = list(CORE_PRIORITY_FILES) + (extra_list or [])
    seen: set[str] = set()
    urls: list[str] = []
    for rel in candidates:
        if rel in seen:
            continue
        p = box_dir / rel
        if p.exists() and p.is_file():
            seen.add(rel)
            urls.append(f"https://raw.githubusercontent.com/{repo_slug}/{BRANCH}/{folder_path}/{rel}")
    return urls


def build_web_prompt(meta: dict) -> str:
    raw_lines = "\n".join(f"  - {u}" for u in meta["raw_files"])
    mode = meta["runtime_mode"]
    if mode == "WEB_INSTANT":
        cloud_rule = (
            "Đây là ứng dụng chạy ngay trên Web (WEB_INSTANT): hãy đọc mã nguồn mẫu trên rồi tạo ngay cho tôi một file `.html` mới hoàn chỉnh theo chủ đề & tên của tôi "
            "(giữ font Be Vietnam Pro chữ to rõ, nút A-/A+, nút Tải HTML, giọng đọc tiếng Việt và tuyệt đối không dùng số 4 trong cấu trúc trang). "
            "Không yêu cầu tôi nén file .zip hay sửa ổ đĩa cục bộ."
        )
    else:
        cloud_rule = (
            f"Đây là ứng dụng {mode} chạy trên Windows: bạn đang ở môi trường Antigravity Web Cloud nên TUYỆT ĐỐI KHÔNG yêu cầu đọc/ghi trực tiếp ổ đĩa `C:\\` hay `D:\\` trên Cloud, "
            "và KHÔNG dừng lại đòi tôi tải file .zip lên. Hãy đọc các file mẫu ở trên rồi tạo ngay cho tôi 2 tệp để tôi tải về máy Windows: "
            "(1) tệp `config.json` mẫu hoàn chỉnh (chỉ để placeholder an toàn, hướng dẫn tôi bỏ vào thư mục `KTCS_BI_MAT_CA_NHAN`) và "
            "(2) tệp `Cai_Dat_1_Cham.bat` tự động tạo `KTCS_BI_MAT_CA_NHAN` + `D:\\Video` và khởi chạy an toàn trên Windows CPU-only."
        )

    private_note = ""
    if meta["tier"] == "Diamond":
        private_note = (
            f"\n- Kho mã nguồn chuyên sâu (Private cho 68 học viên Diamond): `{PRIVATE_REPO}` -> {meta['github_tree_url']} "
            f"(nếu tài khoản chưa có quyền kho Private, hãy dùng trọn bộ file mẫu công khai của `{PUBLIC_REPO}` bên dưới để tạo sẵn gói cấu hình & hướng dẫn)."
        )

    return (
        f"Bạn là trợ lý KTCS xAI đồng hành cùng học viên 38–58 tuổi. Hãy triển khai giúp tôi ứng dụng: **{meta['name']}**.\n"
        f"TỌA ĐỘ GPS GITHUB CHÍNH XÁC:\n"
        f"- Kho công khai chuẩn: `{PUBLIC_REPO}` (nhánh `{BRANCH}`)\n"
        f"- Đường dẫn thư mục: `{meta['folder_path']}`\n"
        f"- Link cây thư mục: {meta.get('public_mirror_tree_url', meta['github_tree_url'])}\n"
        f"- Link trực tiếp trên web: {meta['live_url']}{private_note}\n"
        f"- Danh sách tệp lõi đọc thẳng (raw.githubusercontent.com):\n{raw_lines}\n\n"
        f"QUY TẮC 3 TẦNG DỰ PHÒNG (BẮT BUỘC):\n"
        f"1. Ưu tiên đọc kho `{PUBLIC_REPO}` qua GitHub hoặc `git clone --depth 1 https://github.com/{PUBLIC_REPO}.git`.\n"
        f"2. Nếu chưa nối plugin GitHub, hãy tự đọc trực tiếp từ danh sách link `raw.githubusercontent.com` và `{meta['live_url']}` công khai ở trên.\n"
        f"3. Tuyệt đối KHÔNG dừng lại đòi tôi tải file `.zip` lên.\n\n"
        f"YÊU CẦU ĐẦU RA:\n{cloud_rule}"
    )


def build_pc_prompt(meta: dict) -> str:
    target_repo = meta["repo"]
    clone_url = f"https://github.com/{target_repo}.git"
    return (
        f"Bạn là trợ lý KTCS xAI chạy trên Google Antigravity PC (Windows 11 CPU-only). Hãy cài đặt và chạy giúp tôi ứng dụng: **{meta['name']}**.\n"
        f"TỌA ĐỘ GPS GITHUB CHÍNH XÁC:\n"
        f"- Kho GitHub: `{target_repo}` ({clone_url}, nhánh `{BRANCH}`)\n"
        f"- Thư mục ứng dụng: `{meta['folder_path']}`\n"
        f"- Cây thư mục: {meta['github_tree_url']}\n"
        f"- Link hướng dẫn nhanh: {meta['live_url']}\n\n"
        f"NHIỆM VỤ TỰ ĐỘNG TRÊN MÁY WINDOWS CỦA TÔI:\n"
        f"1. Tự clone (hoặc `git pull` nếu đã có) kho `{clone_url}` vào thư mục `KTCS_Diamond_2027` mà tuyệt đối không ghi đè `03_SANG_TAO_CUA_TOI`.\n"
        f"2. Tự tạo sẵn thư mục bí mật ngoài Git `KTCS_BI_MAT_CA_NHAN` và thư mục lưu video `D:\\Video` (nếu chưa có).\n"
        f"3. Kiểm tra `{meta['folder_path']}/SETUP_1_CHAM.md` và `config.mau.json`, chép file mẫu sang `KTCS_BI_MAT_CA_NHAN`, tối ưu chạy mượt CPU-only (không cần GPU rời).\n"
        f"4. Xuất sẵn tệp `.bat` chạy 1 chạm tích hợp phím dừng khẩn cấp `Ctrl + Shift + Q` và hướng dẫn tôi bước bấm chuột đầu tiên bằng tiếng Việt thật dễ hiểu."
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

        # 1. Tao SETUP_1_CHAM.md o ca 2 kho
        write_setup_1_cham(app_dir, meta, rt)
        priv_box = priv_apps_root / slug
        if priv_box.exists():
            write_setup_1_cham(priv_box, meta, rt)

        # 2. Gan toa do GPS that 100%
        folder_path = f"02_KHO_UNG_DUNG/{slug}"
        is_diamond = str(meta.get("tier", "")).lower() == "diamond"
        primary_repo = PRIVATE_REPO if is_diamond else PUBLIC_REPO

        public_raws = collect_existing_raw_files(app_dir, PUBLIC_REPO, folder_path)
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
            "github_tree_url": f"https://github.com/{primary_repo}/tree/{BRANCH}/{folder_path}",
            "public_mirror_tree_url": f"https://github.com/{PUBLIC_REPO}/tree/{BRANCH}/{folder_path}",
            "raw_files": public_raws,
            "private_raw_files": private_raws,
            "live_url": rt["live_url"],
            "runtime_mode": rt["runtime_mode"],
            "runtime_label": rt["runtime_label"],
        })
        meta["web_prompt"] = build_web_prompt(meta)
        meta["pc_prompt"] = build_pc_prompt(meta)
        meta["install_prompt"] = meta["web_prompt"]

        # Luu app.json vao ca 2 kho
        meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        if priv_box.exists():
            (priv_box / "app.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        apps_summary.append(meta)

    total_weekly = sum(int(a.get("hours_saved_per_week", 0)) for a in apps_summary)
    public_count = sum(1 for a in apps_summary if str(a.get("tier", "")).lower() == "public")
    diamond_count = sum(1 for a in apps_summary if str(a.get("tier", "")).lower() == "diamond")

    catalog = {
        "schema_version": "2.1-gps",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ecosystem": "Kiến Tạo Cuộc Sống xAI — Diamond xAI 2027",
        "founder": "Tuấn Tử Tế Từ Tâm",
        "zalo_oa": "+8493333369",
        "domain": DOMAIN_BASE,
        "public_repo": PUBLIC_REPO,
        "private_repo": PRIVATE_REPO,
        "branch": BRANCH,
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
        f"[GPS BUILD OK] Da gan toa do GPS 3 tang cho {len(apps_summary)} ung dung "
        f"(WEB_INSTANT={catalog['stats']['web_instant_apps']}, "
        f"HYBRID={catalog['stats']['hybrid_apps']}, "
        f"PC_DESKTOP={catalog['stats']['pc_desktop_apps']})."
    )
    return catalog


def check_url_status(url: str, token: str | None = None) -> int:
    headers = {"User-Agent": "KTCS-GPS-Verifier/1.0"}
    # Voi kho Private, kiem tra qua GitHub Contents API bang token trong RAM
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

    rows: list[dict] = []
    total_checked = 0
    total_ok = 0
    failures: list[str] = []

    # Kiem tra cac diem vao chinh cua mat tien kc2027.life & Skill 10 giay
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
            "name": app["name"],
            "tier": app["tier"],
            "runtime_mode": app["runtime_mode"],
            "folder_path": app["folder_path"],
            "tree_status": st_tree,
            "raw_passed": f"{raw_ok}/{len(raws)}",
            "live_status": st_live,
            "live_url": live_url,
        })

    pct = round((total_ok / total_checked) * 100, 2) if total_checked else 0.0
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    md_lines = [
        "# BÁO CÁO ĐỒNG BỘ TỌA ĐỘ GPS GITHUB — KC2027.LIFE (DIAMOND xAI 2027)",
        "",
        f"- **Thời điểm kiểm chứng:** `{now_str}`",
        f"- **Kho Public:** `{PUBLIC_REPO}` (nhánh `{BRANCH}`)",
        f"- **Kho Private:** `{PRIVATE_REPO}` (nhánh `{BRANCH}`)",
        f"- **Tổng số liên kết đã kiểm tra thực tế (`HTTP 200`):** **{total_ok}/{total_checked} ({pct}%)**",
        f"- **Số liên kết lỗi (`404`/khác):** **{len(failures)}**",
        "",
        "## Bảng đối chiếu 100% sản phẩm trong `catalog.json`",
        "",
        "| Sản phẩm | Tầng | Chế độ (`runtime_mode`) | Thư mục (`folder_path`) | Tree URL | Raw Files | Live URL |",
        "| :--- | :--- | :--- | :--- | :---: | :---: | :---: |",
    ]
    for r in rows:
        md_lines.append(
            f"| {r['name']} | {r['tier']} | `{r['runtime_mode']}` | `{r['folder_path']}` "
            f"| HTTP {r['tree_status']} | {r['raw_passed']} | HTTP {r['live_status']} |"
        )
    if failures:
        md_lines.append("\n## Danh sách lỗi cần xử lý\n")
        for f in failures:
            md_lines.append(f"- `{f}`")
    else:
        md_lines.append("\n> ✅ **ĐẠT 100% HTTP 200:** Toàn bộ cây thư mục GitHub, tệp `raw.githubusercontent.com` và liên kết `https://kc2027.life` đều sống 100%.\n")

    report_text = "\n".join(md_lines) + "\n"
    for dest in (PUBLIC_DIR / "sync" / "GEMINI_SYNC_REPORT.md", PRIVATE_DIR / "sync" / "GEMINI_SYNC_REPORT.md", GITHUB_ROOT / "sync" / "GEMINI_SYNC_REPORT.md"):
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(report_text, encoding="utf-8")

    summary = {
        "total_checked": total_checked,
        "total_ok": total_ok,
        "pass_rate_pct": pct,
        "failures": failures,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return (len(failures) == 0), summary


def main() -> int:
    parser = argparse.ArgumentParser(description="Gan toa do GPS GitHub 3 tang & kiem tra 100% HTTP 200 cho kc2027.life")
    parser.add_argument("--build", action="store_true", help="Tao SETUP_1_CHAM.md, cap nhat app.json & catalog.json")
    parser.add_argument("--verify-urls", action="store_true", help="Kiem tra HTTP 200 tat ca URL va xuat sync/GEMINI_SYNC_REPORT.md")
    args = parser.parse_args()

    threading.Thread(target=_hotkey_watcher, daemon=True).start()

    if args.build:
        build_gps_and_catalog()
    if args.verify_urls:
        ok, _ = verify_all_urls_and_write_report()
        return 0 if ok else 2
    if not args.build and not args.verify_urls:
        build_gps_and_catalog()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

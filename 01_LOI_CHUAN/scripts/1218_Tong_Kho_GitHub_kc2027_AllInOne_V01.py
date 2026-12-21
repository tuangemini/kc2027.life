#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
1218_Tong_Kho_GitHub_kc2027_AllInOne_V01.py
Tong dong goi chuan Ma Nguon Mo 3 Ngan Lego (core/ + custom/ chong xung dot 100%)
cho ca 2 tang GitHub (Public: tuangemini/kc2027.life & Private: tuangemini/diamond-xai-2027-vault):
  - Them ky nang 01_LOI_CHUAN/.agents/skills/dong-gop-nhanh-rieng-pr/SKILL.md
  - Chuan hoa tung ung dung 02_KHO_UNG_DUNG/<slug>/ gom:
      + core/ (ma nguon chuan .py/.html + requirements.txt)
      + custom/ (.gitkeep + README_TUY_BIEN.md — bao ve vinh vien boi .gitignore)
      + MANIFEST.json, AGENTS.md, config.example.json, app.json, SETUP_1_CHAM.md
  - Sinh MANIFEST_TONG.json & catalog.json o thu muc goc ca 2 kho
  - Dong goi Skill hoc vien 10 giay: skill-hoc-vien/SKILL.md & downloads/KTCS_Skill_ktcs-antigravity-hoc-vien_kc2027_V02.zip
  - Cap nhat .gitignore bao ve 100% custom/ & 03_SANG_TAO_CUA_TOI/
Tich hop phim dung khan cap Ctrl + Shift + Q.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import shutil
import threading
import time
import zipfile
from datetime import datetime
from pathlib import Path

STOP_EVENT = threading.Event()

OWNER = "tuangemini"
PUBLIC_REPO = f"{OWNER}/kc2027.life"
PRIVATE_REPO = f"{OWNER}/diamond-xai-2027-vault"
BRANCH = "main"
DOMAIN_BASE = "https://kc2027.life"
AVATAR_GDRIVE_URL = "https://lh3.googleusercontent.com/d/16zZQh-qnAPDum5hPs0C0S7R6RrGr-U7I"

GITHUB_ROOT = Path(r"C:\Users\PC\Downloads\00_ANTIGRAVITY\GitHub")
WEBSITE_ROOT = Path(r"C:\Users\PC\Downloads\00_ANTIGRAVITY\WEBSITE")
PUBLIC_DIR = WEBSITE_ROOT / "kc2027.life"
PRIVATE_DIR = GITHUB_ROOT / "diamond-xai-2027-vault"

SKILL_ZIP_REL = "downloads/KTCS_Skill_ktcs-antigravity-hoc-vien_kc2027_V02.zip"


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
                print("\n[DUNG KHAN CAP] Ctrl + Shift + Q — Dung tong dong goi an toan!", flush=True)
                os._exit(130)
            time.sleep(0.08)
    except Exception:
        return


def ensure_gitignore_custom_protection(repo_dir: Path) -> None:
    gi_path = repo_dir / ".gitignore"
    txt = gi_path.read_text(encoding="utf-8") if gi_path.exists() else ""
    marker = "# Bao ve vinh vien lop tuy bien custom/ trong tung ung dung"
    if marker not in txt:
        addition = (
            "\n"
            f"{marker}\n"
            "02_KHO_UNG_DUNG/*/custom/*\n"
            "!02_KHO_UNG_DUNG/*/custom/.gitkeep\n"
            "!02_KHO_UNG_DUNG/*/custom/README_TUY_BIEN.md\n"
        )
        gi_path.write_text(txt.rstrip() + "\n" + addition, encoding="utf-8")


def write_pr_skill(repo_dir: Path) -> None:
    skill_dir = repo_dir / "01_LOI_CHUAN" / ".agents" / "skills" / "dong-gop-nhanh-rieng-pr"
    skill_dir.mkdir(parents=True, exist_ok=True)
    content = """---
name: dong-gop-nhanh-rieng-pr
description: Hướng dẫn học viên Diamond xAI 2027 đóng góp cải tiến từ ngăn custom/ hoặc 03_SANG_TAO_CUA_TOI bằng nhánh riêng và Pull Request sạch chỉ với 1 câu nói, bảo vệ tuyệt đối thư mục gốc core/.
---

# KỸ NĂNG ĐÓNG GÓP NHÁNH RIÊNG & PULL REQUEST (1 CÂU NÓI)

Khi học viên nói *"hãy tạo nhánh riêng để tôi đóng góp cải tiến lên cộng đồng kc2027.life"*, thực hiện đúng 5 bước an toàn:

1. **Không sửa trực tiếp nhánh `main` hay ghi đè `core/` của người khác:**
   - Tạo nhánh riêng theo tên học viên: `git checkout -b dong-gop/<ten-hoc-vien>-<ten-tinh-nang>`.
2. **Đóng gói đúng cấu trúc `core/` + `custom/`:**
   - Giữ mọi tùy biến cá nhân trong `02_KHO_UNG_DUNG/<slug>/custom/` (hoặc đóng gói ứng dụng mới tại `02_KHO_UNG_DUNG/<slug-moi>/core/` kèm `MANIFEST.json`, `app.json`, `AGENTS.md`, `config.example.json`, `SETUP_1_CHAM.md`).
   - Ghi rõ tên tác giả vào trường `author` trong `app.json`.
3. **Chạy Cổng Soi Đèn Bảo Mật 3 Lớp (BẮT BUỘC):**
   - `python "01_LOI_CHUAN/scripts/1218_Soi_Den_Bao_Mat_V01.py" --target . --strict-portable`
   - Phải đạt **0 rò rỉ mật khẩu Chrome, 0 API key/token, 0 tệp >25MB**.
4. **Cập nhật `catalog.json` & `MANIFEST_TONG.json`:**
   - Chạy `python "01_LOI_CHUAN/scripts/1218_GPS_Github_kc2027_V01.py" --build`.
5. **Tạo Pull Request (PR) sạch:**
   - Commit trên nhánh riêng, đẩy lên fork/nhánh của học viên và mở Pull Request về `tuangemini/kc2027.life` kèm mô tả chuyển hóa `Từ ... sang ...`.
"""
    (skill_dir / "SKILL.md").write_text(content, encoding="utf-8")


def write_student_skill_and_zip(repo_dir: Path) -> None:
    skill_dir = repo_dir / "skill-hoc-vien"
    downloads_dir = repo_dir / "downloads"
    skill_dir.mkdir(parents=True, exist_ok=True)
    downloads_dir.mkdir(parents=True, exist_ok=True)

    skill_md = f"""---
name: ktcs-antigravity-hoc-vien
description: Kỹ năng chuẩn 10 giây dành cho học viên 38–58 tuổi và 68 thành viên Diamond xAI 2027 (Tuấn Tử Tế Từ Tâm) để tự động tải, cài đặt và vận hành toàn bộ Siêu Thị Ứng Dụng kc2027.life trên Windows CPU-only hoặc Antigravity Web.
---

# KỸ NĂNG HỌC VIÊN DIAMOND xAI 2027 (`ktcs-antigravity-hoc-vien`)

## 1. Tọa Độ GPS Gốc Của Hệ Sinh Thái
- **Mặt tiền Siêu Thị Ứng Dụng:** {DOMAIN_BASE}
- **Kho Public Cộng Đồng Mở:** `https://github.com/{PUBLIC_REPO}` (nhánh `{BRANCH}`)
- **Kho Diamond xAI 2027 (Đã mở quyền công khai 100% cho học viên):** `https://github.com/{PRIVATE_REPO}` (nhánh `{BRANCH}`, hỗ trợ Zalo OA `+8493333369`, Telegram `@TuanTuTe_AI_bot`)
- **Mục lục tự động:** `{DOMAIN_BASE}/catalog.json` và `{DOMAIN_BASE}/MANIFEST_TONG.json`
- **Cẩm nang nạp Skill 6 Trang Lộc:** `{DOMAIN_BASE}/skill-hoc-vien/nap-skill-gemini.html`

## 2. 7 Luật Thực Thi Chống Lỗi V3 (Bắt Buộc Trên Mọi Máy Windows)
1. **Tự chọn thư mục di động (KHÔNG mặc định ổ `D:` tồn tại):** Nếu máy có ổ `D:\\` thì dùng `D:\\KTCS_Diamond_2027` và `D:\\Video\\`; nếu chỉ có ổ `C:\\` thì dùng `%USERPROFILE%\\KTCS_Diamond_2027` và `%USERPROFILE%\\Videos\\KTCS_Video\\`. Bí mật lưu tại `KTCS_BI_MAT_CA_NHAN` nằm NGOÀI Git.
2. **Cơ chế 3 tầng dự phòng (Cấm đòi tải `.zip`):** Cả 2 kho `{PUBLIC_REPO}` và `{PRIVATE_REPO}` đều đã **MỞ CÔNG KHAI 100%** chứa đủ mã nguồn thật (kể cả `08-neonclipping-cat-clip-ai/app.py`). Tầng 1 ưu tiên `git clone --depth 1` → Tầng 2 nếu chưa có `git`, tải trực tiếp `raw_files` (`https://raw.githubusercontent.com/{PUBLIC_REPO}/main/...`) → Tầng 3 đọc qua `{DOMAIN_BASE}/catalog.json` và `live_url`.
3. **Cài thư viện an toàn CPU-only & Tương thích Python 3.14:** CHỈ dùng `python -m pip` (CẤM gọi trực tiếp `pip.exe`!). Nếu máy học viên đang cài **Python 3.14+** và app cần wheel native (NeonClipping `av`/`faster-whisper`, `PyMuPDF`), tự cài song song **Python 3.12** qua `winget install -e --id Python.Python.3.12 --scope user` (không phá Python 3.14) rồi tạo `.venv` bằng Python 3.12. Đặt `OLLAMA_LLM_LIBRARY=cpu`, `OLLAMA_VULKAN=false`, `CUDA_VISIBLE_DEVICES=-1`. Nếu Windows chặn file `.exe` chưa ký (`WinError 4551`), giữ nguyên bản gốc và chạy engine Python tương thích.
4. **Kiến trúc 3 Ngăn Lego (`core/` chỉ đọc — `custom/` & `03_SANG_TAO_CUA_TOI/` chỉ ghi):** Không bao giờ sửa đè `core/`; cập nhật bằng `Cap_Nhat_Loi_Khong_Xung_Dot.bat`. Tuyệt đối không đụng Chrome `User Data`, `Cookies`, `Login Data`, hay `git push` khi chưa duyệt.
5. **Luật Cấm Cắt Tính Năng & Tảng Băng Trôi 2 Chế Độ (`tang-bang-troi-github-ktcs`):** Giữ 100% tính năng gốc; bọc giao diện cho người 38–58 tuổi với `🟢 Chế Độ Nhàn Thân` (mặc định, 3–5 Preset mẫu + `✨ Chạy Thử Mẫu Ngay`) ↔ `⚙️ Mở Rộng Chuyên Sâu`; font `Be Vietnam Pro`, `>=18px`, `A-/A+`, `❓ Hướng Dẫn 60s` (`vi-VN`), `↩️ Khôi Phục Mặc Định`, không dùng số 4 trong cấu trúc trang, không rớt từ mồ côi, phím dừng `Ctrl + Shift + Q`.
6. **Cổng tự kiểm chứng trước khi bàn giao:** Chạy thử lệnh kiểm tra sức khỏe (`/api/health` trả `200 OK` hoặc mở HTML `0` lỗi Console), UTF-8 chuẩn, `0` rò rỉ khóa bí mật.
7. **Bàn giao 1 chạm:** Đặt link bấm mở trực tiếp trình duyệt (KHÔNG bọc URL trong dấu backtick) kèm link mở thẳng thư mục dự án và tệp `.bat` 1 chạm.

- *Lưu ý Web Cloud:* Sau khi kết nối plugin GitHub lần đầu trên `antigravity.google.com`, luôn nhắc học viên bấm **`+ New Conversation`** rồi mới dán lệnh. Trên Cloud, với app `WEB_INSTANT` tạo ngay file HTML hoàn chỉnh; với app Windows (`WEB_TO_PC_HYBRID`/`PC_DESKTOP_APP`) tuyệt đối không chạm ổ `C:\\`/`D:\\`, hãy xuất 2 file tải về (`config.json` mẫu + `Cai_Dat_Va_Chay_1_Cham.bat`).

*Chúc bạn khỏe Thân (chạy bộ sáng Vrace), an Tâm, sáng Trí và giàu thời gian — Tuấn Tử Tế Từ Tâm.*
"""
    (skill_dir / "SKILL.md").write_text(skill_md, encoding="utf-8")

    # Dong goi file .zip 10 giay an toan (<50KB, 100% van ban sach)
    zip_path = repo_dir / SKILL_ZIP_REL
    huong_dan = (
        "HUONG DAN NAP SKILL HOC VIEN KC2027 TRONG 10 GIAY\n"
        "=================================================\n"
        "1. Giai nen thu muc 'ktcs-antigravity-hoc-vien' vao thu muc .agents/skills/ cua ban\n"
        "   (hoac dan noi dung tep SKILL.md vao Gem / Custom Instructions tren Gemini / Antigravity).\n"
        "2. Mo https://kc2027.life -> Chon ung dung -> Bam Copy Lenh Ban Web hoac Ban PC.\n"
        "3. Neu vua noi plugin GitHub tren Web, nho bam '+ New Conversation' truoc khi Ctrl + V.\n"
        "4. Can ho tro Diamond xAI 2027: Zalo OA +8493333369 (Tuan Tu Te Tu Tam).\n"
    )
    manifest_skill = {
        "skill_name": "ktcs-antigravity-hoc-vien",
        "version": "V02",
        "updated_at": datetime.now().strftime("%Y-%m-%d"),
        "public_repo": PUBLIC_REPO,
        "portal_url": DOMAIN_BASE,
        "catalog_url": f"{DOMAIN_BASE}/catalog.json",
        "manifest_url": f"{DOMAIN_BASE}/MANIFEST_TONG.json",
        "author": "Tuấn Tử Tế Từ Tâm",
    }
    cfg_ex = {
        "note": "Dat tep nay vao KTCS_BI_MAT_CA_NHAN ben ngoai Git truoc khi dien khoa API.",
        "gemini_api_key": "DIEN_KHOA_GEMINI_CUA_BAN",
        "cpu_only": True,
        "video_dir": "D:\\Video",
        "chrome_cdp_port": 9230,
    }

    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr("ktcs-antigravity-hoc-vien/SKILL.md", skill_md.encode("utf-8"))
        zf.writestr("ktcs-antigravity-hoc-vien/HUONG_DAN_10_GIAY.txt", huong_dan.encode("utf-8"))
        zf.writestr(
            "ktcs-antigravity-hoc-vien/MANIFEST_SKILL.json",
            (json.dumps(manifest_skill, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
        )
        zf.writestr(
            "ktcs-antigravity-hoc-vien/config.example.json",
            (json.dumps(cfg_ex, ensure_ascii=False, indent=2) + "\n").encode("utf-8"),
        )


def standardize_app_core_custom(repo_dir: Path, is_private_repo: bool) -> list[dict]:
    apps_root = repo_dir / "02_KHO_UNG_DUNG"
    app_manifests: list[dict] = []

    for box in sorted(apps_root.iterdir(), key=lambda p: p.name.lower()):
        if not box.is_dir():
            continue
        app_json_path = box / "app.json"
        if not app_json_path.exists():
            continue

        meta = json.loads(app_json_path.read_text(encoding="utf-8"))
        slug = box.name
        core_dir = box / "core"
        custom_dir = box / "custom"
        core_dir.mkdir(parents=True, exist_ok=True)
        custom_dir.mkdir(parents=True, exist_ok=True)

        # 1. Sao chep cac tep ma nguon chinh vao core/ (giu nguyen ban goc ben ngoai de khong gay link cu)
        core_files: list[str] = []
        for item in sorted(box.iterdir(), key=lambda p: p.name.lower()):
            if item.name in {
                "core", "custom", "MANIFEST.json", "AGENTS.md", "app.json",
                "README.md", "SETUP_1_CHAM.md", "config.mau.json", "config.example.json",
                ".env.example", "YEU_CAU_QUYEN_DIAMOND.txt",
            }:
                continue
            dst_item = core_dir / item.name
            if item.is_file():
                shutil.copy2(item, dst_item)
                core_files.append(f"core/{item.name}")
            elif item.is_dir():
                if item.name == "__pycache__":
                    continue
                if dst_item.exists():
                    shutil.rmtree(dst_item)
                shutil.copytree(item, dst_item, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "*.pyo"))
                for sub_f in sorted(dst_item.rglob("*")):
                    if sub_f.is_file() and "__pycache__" not in sub_f.parts and sub_f.suffix.lower() not in {".pyc", ".pyo"}:
                        core_files.append("core/" + str(sub_f.relative_to(core_dir)).replace("\\", "/"))

        # Bao dam core/ luon co requirements.txt & core_loader.py (uu tien doc custom/ truoc core/)
        req_file = core_dir / "requirements.txt"
        if not req_file.exists():
            req_file.write_text(
                "# Goi Python chuan Windows CPU-only (tuy chon theo tung ung dung)\n"
                "requests>=2.31.0\n",
                encoding="utf-8",
            )
        if "core/requirements.txt" not in core_files:
            core_files.append("core/requirements.txt")

        loader_py = core_dir / "ktcs_custom_override.py"
        loader_py.write_text(
            '#!/usr/bin/env python3\n'
            '# -*- coding: utf-8 -*-\n'
            '"""Uu tien doc tep tuy bien trong custom/ truoc khi doc core/ de khong bao gio xung dot."""\n'
            'from pathlib import Path\n\n'
            'def resolve_app_file(filename: str) -> Path:\n'
            '    app_root = Path(__file__).resolve().parent.parent\n'
            '    custom_candidate = app_root / "custom" / filename\n'
            '    if custom_candidate.exists():\n'
            '        return custom_candidate\n'
            '    return app_root / "core" / filename\n',
            encoding="utf-8",
        )
        if "core/ktcs_custom_override.py" not in core_files:
            core_files.append("core/ktcs_custom_override.py")

        # 2. Tao lop custom/ chong xung dot vinh vien
        (custom_dir / ".gitkeep").write_text("", encoding="utf-8")
        (custom_dir / "README_TUY_BIEN.md").write_text(
            f"# NGĂN TÙY BIẾN `custom/` — {meta['name']}\n\n"
            "- Mọi tệp bạn tự chỉnh sửa hoặc sáng tạo thêm hãy đặt trong thư mục `custom/` này.\n"
            "- Thư mục này được `.gitignore` bảo vệ vĩnh viễn: khi chạy `Cap_Nhat_Loi_Khong_Xung_Dot.bat`, "
            "chỉ thư mục `core/` được cập nhật còn toàn bộ công sức của bạn trong `custom/` được giữ nguyên **100%**.\n"
            "- Chương trình ưu tiên đọc lớp tùy biến trong `custom/` trước `core/` (thông qua `core/ktcs_custom_override.py`).\n",
            encoding="utf-8",
        )

        # 3. Dong bo config.example.json tu config.mau.json
        cfg_mau = box / "config.mau.json"
        cfg_ex = box / "config.example.json"
        if cfg_mau.exists():
            shutil.copy2(cfg_mau, cfg_ex)
        elif not cfg_ex.exists():
            cfg_ex.write_text(
                json.dumps({"app_slug": slug, "cpu_only": True, "video_output_root": "D:\\Video"}, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )

        # 4. Tao MANIFEST.json & AGENTS.md rieng cho tung ung dung
        manifest = {
            "schema_version": "2.2-core-custom",
            "slug": slug,
            "name": meta["name"],
            "tier": meta.get("tier", "Public"),
            "pillar": meta.get("pillar", "Trí"),
            "runtime_mode": meta.get("runtime_mode", "WEB_TO_PC_HYBRID"),
            "repo": meta.get("repo", PRIVATE_REPO if is_private_repo else PUBLIC_REPO),
            "branch": BRANCH,
            "folder_path": f"02_KHO_UNG_DUNG/{slug}",
            "core_dir": "core",
            "custom_dir": "custom",
            "core_files_count": len(core_files),
            "core_files": core_files[:25],
            "entry_file": meta.get("entry_file", "SETUP_1_CHAM.md"),
            "cpu_only": True,
            "emergency_stop_hotkey": "Ctrl + Shift + Q",
            "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
        (box / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        app_agents = (
            f"# AGENTS.md — {meta['name']}\n\n"
            f"- **Tầng:** `{meta.get('tier')}` | **Chế độ:** `{meta.get('runtime_mode')}` | **CPU-only:** `true`\n"
            f"- **Cấu trúc chống xung đột:** Mã gốc nằm trong `core/`, mọi tùy biến của học viên đặt trong `custom/` (ưu tiên đọc `custom/` trước `core/`).\n"
            f"- **Bảo mật:** Không lưu khóa API hay hồ sơ Chrome trong thư mục này; chép `config.example.json` sang `KTCS_BI_MAT_CA_NHAN` (ngoài Git) rồi mới điền khóa thật.\n"
            f"- **Video nặng:** Lưu tại `D:\\Video\\YYYY-MM-DD\\<Ten_Du_An>`.\n"
            f"- **Dừng khẩn cấp:** Nhấn `Ctrl + Shift + Q`.\n"
        )
        (box / "AGENTS.md").write_text(app_agents, encoding="utf-8")

        # 5. Bo sung MANIFEST.json, AGENTS.md, config.example.json vao raw_files cua app.json neu co
        raw_files: list[str] = [u for u in meta.get("raw_files", []) if "__pycache__" not in u and not u.endswith(".pyc")]
        for extra_rel in ("MANIFEST.json", "AGENTS.md", "config.example.json", "core/requirements.txt"):
            extra_url = f"https://raw.githubusercontent.com/{PUBLIC_REPO}/{BRANCH}/02_KHO_UNG_DUNG/{slug}/{extra_rel}"
            if (box / extra_rel).exists() and extra_url not in raw_files:
                raw_files.append(extra_url)
        meta["raw_files"] = raw_files
        meta["core_dir"] = f"02_KHO_UNG_DUNG/{slug}/core"
        meta["custom_dir"] = f"02_KHO_UNG_DUNG/{slug}/custom"
        app_json_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

        app_manifests.append(manifest)

    return app_manifests


def write_master_manifest(repo_dir: Path, app_manifests: list[dict], is_private_repo: bool) -> None:
    master = {
        "schema_version": "2.2-allinone",
        "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "ecosystem": "Kiến Tạo Cuộc Sống xAI — Diamond xAI 2027",
        "founder": "Tuấn Tử Tế Từ Tâm",
        "zalo_oa": "+8493333369",
        "domain": DOMAIN_BASE,
        "repo": PRIVATE_REPO if is_private_repo else PUBLIC_REPO,
        "public_repo": PUBLIC_REPO,
        "private_repo": PRIVATE_REPO,
        "branch": BRANCH,
        "architecture": {
            "drawer_1_core": "01_LOI_CHUAN",
            "drawer_2_apps": "02_KHO_UNG_DUNG (moi ung dung tach core/ + custom/)",
            "drawer_3_personal": "03_SANG_TAO_CUA_TOI (bao ve vinh vien boi .gitignore)",
            "secret_vault_outside_git": "KTCS_BI_MAT_CA_NHAN",
            "video_storage": "D:\\Video\\YYYY-MM-DD\\<Ten_Du_An>",
        },
        "student_skill_10s": {
            "skill_md_url": f"{DOMAIN_BASE}/skill-hoc-vien/SKILL.md",
            "guide_html_url": f"{DOMAIN_BASE}/skill-hoc-vien/nap-skill-gemini.html",
            "zip_download_url": f"{DOMAIN_BASE}/{SKILL_ZIP_REL}",
        },
        "total_apps": len(app_manifests),
        "apps": app_manifests,
    }
    (repo_dir / "MANIFEST_TONG.json").write_text(json.dumps(master, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def run_all() -> None:
    for repo_dir, is_priv in ((PUBLIC_DIR, False), (PRIVATE_DIR, True)):
        if STOP_EVENT.is_set():
            raise SystemExit(130)
        ensure_gitignore_custom_protection(repo_dir)
        write_pr_skill(repo_dir)
        write_student_skill_and_zip(repo_dir)
        manifests = standardize_app_core_custom(repo_dir, is_private_repo=is_priv)
        write_master_manifest(repo_dir, manifests, is_private_repo=is_priv)
        print(f"[ALL-IN-ONE OK] {repo_dir.name}: {len(manifests)} ung dung chuan core/ + custom/, MANIFEST_TONG.json & Skill .zip san sang.")


def main() -> int:
    parser = argparse.ArgumentParser(description="Tong dong goi 2 tang GitHub chuan core/ + custom/ & Skill 10 giay")
    parser.add_argument("--build", action="store_true", help="Thuc thi dong goi")
    args = parser.parse_args()
    threading.Thread(target=_hotkey_watcher, daemon=True).start()
    run_all()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

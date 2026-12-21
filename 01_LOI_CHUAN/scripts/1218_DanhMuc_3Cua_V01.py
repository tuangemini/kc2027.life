#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
1218_DanhMuc_3Cua_V01.py
Chuan hoa 100% app.json trong 02_KHO_UNG_DUNG/* (va templates/* neu co),
dong bo sinh 4 tep Danh Muc 3 Cua Tim Kiem tu 1 nguon duy nhat:
  1) catalog.json          (Tim kiem web kc2027.life & cong cu cuc bo)
  2) CATALOG.md            (Bang tra cuu tieng Viet theo nhom tai goc GitHub + chen link vao README.md)
  3) CATALOG_AI_INDEX.md   (Ban tom tat sieu gon, khong code, nap cho Gemini chat cua hoc vien)
  4) MANIFEST_TONG.json    (Cau truc chi tiet cho Google Antigravity cua hoc vien)

Ho tro tim kiem tieng Viet co dau/khong dau & phim dung khan cap Ctrl + Shift + Q.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import os
import re
import threading
import time
import unicodedata
from datetime import datetime
from pathlib import Path

STOP_EVENT = threading.Event()

OWNER = "tuangemini"
PUBLIC_REPO = f"{OWNER}/kc2027.life"
PRIVATE_REPO = f"{OWNER}/diamond-xai-2027-vault"
BRANCH = "main"
DOMAIN_BASE = "https://kc2027.life"
DIAMOND_MEMBERS = 68

GITHUB_ROOT = Path(r"C:\Users\PC\Downloads\00_ANTIGRAVITY\GitHub")
WEBSITE_ROOT = Path(r"C:\Users\PC\Downloads\00_ANTIGRAVITY\WEBSITE")
PUBLIC_DIR = WEBSITE_ROOT / "kc2027.life"
PRIVATE_DIR = GITHUB_ROOT / "diamond-xai-2027-vault"

GROUP_LABELS: dict[str, str] = {
    "than": "🏃 Thân — Sức Khỏe & Vrace",
    "tam": "🕊️ Tâm — Bình An & Kết Nối Tử Tế",
    "tri": "💡 Trí — Tri Thức & Trợ Lý AI",
    "media": "🎬 Media — Phim, Video & Reels AI",
    "giao-duc": "🎓 Giáo Dục — Bài Giảng & Cẩm Nang",
    "kinh-doanh": "💼 Kinh Doanh — Website & Đa Kênh",
    "tien-ich": "🛠️ Tiện Ích — Tự Động Hóa Windows",
}

LEVEL_LABELS: dict[str, str] = {
    "co-ban": "Cơ bản (Người mới)",
    "trung-cap": "Trung cấp",
    "chuyen-sau": "Chuyên sâu",
}

APP_ENRICHMENT: dict[str, dict] = {
    "01-cam-nang-bat-dau-tu-so-0": {
        "phien_ban": "2.3",
        "nhom": "giao-duc",
        "muc_do": "co-ban",
        "ke_thua_tu": "KTCS_6_Trang_Loc_V2",
        "tu_khoa_them": [
            "cẩm nang", "bắt đầu từ số 0", "người mới", "học AI", "trung niên",
            "hướng dẫn", "sách điện tử", "6 trang lộc", "đọc giọng việt", "offline",
            "copy paste", "làm quen máy tính", "cam nang", "nguoi moi", "bat dau",
        ],
    },
    "02-bai-giang-html-4d-ktcs": {
        "phien_ban": "V21.3",
        "nhom": "giao-duc",
        "muc_do": "trung-cap",
        "ke_thua_tu": "KTCS_ENGINE_V10_LOCKED",
        "tu_khoa_them": [
            "bài giảng", "bài giảng html", "slide", "thuyết trình", "giảng dạy",
            "tương phản", "trình chiếu", "đào tạo", "train the trainers", "4d",
            "bai giang", "trinh chieu", "thuyet trinh", "dao tao", "tuong phan",
        ],
    },
    "03-soan-bai-giang-pho-thong": {
        "phien_ban": "1.2",
        "nhom": "giao-duc",
        "muc_do": "co-ban",
        "ke_thua_tu": "KTCS_GiaoAn_PhoThong_V01",
        "tu_khoa_them": [
            "giáo án", "soạn bài", "bài giảng phổ thông", "giáo viên", "dạy học",
            "học sinh", "sư phạm", "trường học", "ollama", "html offline",
            "giao an", "soan bai", "bai giang", "giao vien", "day hoc",
        ],
    },
    "04-website-ca-nhan-di-san": {
        "phien_ban": "2.1",
        "nhom": "kinh-doanh",
        "muc_do": "co-ban",
        "ke_thua_tu": "KTCS_Website_DiSan_Template",
        "tu_khoa_them": [
            "website", "trang web cá nhân", "thương hiệu cá nhân", "di sản", "tên miền",
            "github pages", "landing page", "bán hàng", "giới thiệu bản thân", "cname",
            "lam web", "trang web", "web ca nhan", "thuong hieu", "di san",
        ],
    },
    "05-nhat-ky-vrace-than-tam-tri": {
        "phien_ban": "1.5",
        "nhom": "than",
        "muc_do": "co-ban",
        "ke_thua_tu": "KTCS_Vrace_ThanTamTri_V1",
        "tu_khoa_them": [
            "chạy bộ", "vrace", "sức khỏe", "thể dục", "thói quen tốt",
            "nhật ký", "thân tâm trí", "kỷ luật buổi sáng", "bước chân", "năng lượng",
            "chay bo", "suc khoe", "the duc", "nhat ky", "than tam tri",
        ],
    },
    "06-mo-chrome-cdp-9230-sach": {
        "phien_ban": "1.3",
        "nhom": "tien-ich",
        "muc_do": "co-ban",
        "ke_thua_tu": "KTCS_Chrome_CDP_9230_Core",
        "tu_khoa_them": [
            "chrome", "trình duyệt", "cổng 9230", "cdp", "tự động hóa trình duyệt",
            "hồ sơ sạch", "bảo mật mật khẩu", "mở chrome", "browser",
            "mo chrome", "cong 9230", "trinh duyet", "bao mat", "tu dong hoa",
        ],
    },
    "07-xuong-phim-ffmpeg-cpu": {
        "phien_ban": "1.4",
        "nhom": "media",
        "muc_do": "chuyen-sau",
        "ke_thua_tu": "KTCS_FFmpeg_CPU_Engine",
        "tu_khoa_them": [
            "làm phim", "dựng video", "video", "ffmpeg", "ghép phim", "lồng tiếng",
            "phụ đề", "cpu only", "không cần card rời", "phim trung niên",
            "lam phim", "dung video", "ghep video", "phu de", "long tieng",
        ],
    },
    "08-neonclipping-cat-clip-ai": {
        "phien_ban": "2.0",
        "nhom": "media",
        "muc_do": "trung-cap",
        "ke_thua_tu": "KTCS_NeonClipping_Core",
        "tu_khoa_them": [
            "cắt clip", "video ngắn", "shorts", "reels", "tiktok", "phụ đề tự động",
            "cắt video dài", "highlight", "neonclipping", "chỉnh sửa video",
            "cat clip", "video ngan", "cat video", "phu de", "chinh sua video",
        ],
    },
    "09-kho-tri-thuc-sqlite-ollama": {
        "phien_ban": "1.6",
        "nhom": "tri",
        "muc_do": "chuyen-sau",
        "ke_thua_tu": "KTCS_Knowledge_SQLite_V01",
        "tu_khoa_them": [
            "kho tri thức", "ghi chú", "tìm kiếm tài liệu", "não thứ hai", "ai cục bộ",
            "ollama", "sqlite", "bảo mật dữ liệu", "tự học", "tra cứu",
            "kho tri thuc", "ghi chu", "tai lieu", "tra cuu", "tu hoc",
        ],
    },
    "10-tro-ly-facebook-cdp-9230": {
        "phien_ban": "1.5",
        "nhom": "kinh-doanh",
        "muc_do": "chuyen-sau",
        "ke_thua_tu": "KTCS_DaKenh_CDP_9230",
        "tu_khoa_them": [
            "facebook", "đăng bài", "trợ lý mạng xã hội", "fanpage", "đa kênh",
            "tương tác", "chăm sóc khách hàng", "marketing tử tế", "bán hàng",
            "dang bai", "mang xa hoi", "cham soc khach hang", "da kenh",
        ],
    },
    "11-tro-ly-zalo-oa-tu-te": {
        "phien_ban": "1.5",
        "nhom": "tam",
        "muc_do": "trung-cap",
        "ke_thua_tu": "KTCS_ZaloOA_7893_V01",
        "tu_khoa_them": [
            "zalo", "zalo oa", "nhắn tin", "chăm sóc học viên", "kịch bản zalo",
            "kết nối cộng đồng", "chúc buổi sáng", "gửi tin tử tế", "cộng đồng",
            "nhan tin", "kich ban zalo", "cham soc hoc vien", "ket noi",
        ],
    },
    "12-xuong-reels-ai-v42-va-workspace-mcp": {
        "phien_ban": "V42",
        "nhom": "media",
        "muc_do": "chuyen-sau",
        "ke_thua_tu": "KTCS_Reels_V42_WorkspaceMCP",
        "tu_khoa_them": [
            "reels", "video ngắn", "google drive", "gmail", "google sheets",
            "workspace", "mcp", "tự động sản xuất video", "hàng loạt", "lịch hẹn",
            "video", "san xuat video", "tu dong", "van phong",
        ],
    },
    "13-xuong-phim-ai-tron-goi-v700-pro": {
        "phien_ban": "V700",
        "nhom": "media",
        "muc_do": "chuyen-sau",
        "ke_thua_tu": "KTCS_AI_Film_Studio_V700",
        "tu_khoa_them": [
            "xưởng phim ai", "phim điện ảnh", "video chuyển động", "google flow",
            "veo", "kịch bản phim", "thuyết minh", "v700", "1 lệnh ra phim",
            "xuong phim", "lam phim", "video", "phim ai", "thuyet minh",
        ],
    },
    "14-stirling-pdf-pro-v02": {
        "phien_ban": "V02",
        "nhom": "tien-ich",
        "muc_do": "co-ban",
        "ke_thua_tu": "Stirling-Tools/Stirling-PDF",
        "tu_khoa_them": [
            "pdf", "stirling", "ghép pdf", "tách pdf", "nén pdf", "ký pdf",
            "che đen mật", "chuyển ảnh pdf", "qr", "văn phòng", "6 tinh hoa",
            "ghep pdf", "tach pdf", "nen pdf", "ky pdf", "ma nguon mo",
        ],
    },
    "15-actual-budget-pro-v02": {
        "phien_ban": "V02",
        "nhom": "kinh-doanh",
        "muc_do": "co-ban",
        "ke_thua_tu": "actualbudget/actual",
        "tu_khoa_them": [
            "tài chính", "ngân sách", "5 hũ", "chi tiêu", "actual budget",
            "gia đình", "tiết kiệm", "csv", "sqlite", "6 tinh hoa",
            "tai chinh", "ngan sach", "5 hu", "chi tieu", "ma nguon mo",
        ],
    },
    "16-memos-pro-v02": {
        "phien_ban": "V02",
        "nhom": "tam",
        "muc_do": "co-ban",
        "ke_thua_tu": "usememos/memos",
        "tu_khoa_them": [
            "memos", "ghi chú", "biết ơn", "nhật ký", "ô 2", "markdown",
            "sổ tay", "heatmap", "ý tưởng", "6 tinh hoa",
            "ghi chu", "biet on", "nhat ky", "o 2", "so tay", "ma nguon mo",
        ],
    },
    "17-excalidraw-studio-v02": {
        "phien_ban": "V02",
        "nhom": "giao-duc",
        "muc_do": "co-ban",
        "ke_thua_tu": "excalidraw/excalidraw",
        "tu_khoa_them": [
            "excalidraw", "vẽ sơ đồ", "bảng vẽ", "zoom", "mindmap", "mermaid",
            "thuyết trình", "ký tên từ tâm", "laser zoom", "6 tinh hoa",
            "ve so do", "bang ve", "so do tu duy", "ma nguon mo",
        ],
    },
    "18-lossless-cut-studio-v02": {
        "phien_ban": "V02",
        "nhom": "media",
        "muc_do": "co-ban",
        "ke_thua_tu": "mifi/lossless-cut",
        "tu_khoa_them": [
            "losslesscut", "lossless", "cắt video", "ghép video", "ffmpeg",
            "tách mp3", "không giảm nét", "chuyển mp4", "6 tinh hoa",
            "cat video", "ghep video", "khong giam net", "ma nguon mo",
        ],
    },
    "19-open-habit-tracker-v02": {
        "phien_ban": "V02",
        "nhom": "than",
        "muc_do": "co-ban",
        "ke_thua_tu": "Jinjinov/OpenHabitTracker",
        "tu_khoa_them": [
            "thói quen", "kỷ luật", "habit", "pomodoro", "công việc", "vrace",
            "thân tâm trí", "đọc sách", "6 tinh hoa",
            "thoi quen", "ky luat", "cong viec", "than tam tri", "ma nguon mo",
        ],
    },
    "20-ktcs-hub-6-tinh-hoa-v02": {
        "phien_ban": "V02",
        "nhom": "tien-ich",
        "muc_do": "co-ban",
        "ke_thua_tu": "KTCS_6_Tinh_Hoa_Toan_Cau_V02",
        "tu_khoa_them": [
            "hub", "6 tinh hoa", "trọn bộ", "mã nguồn mở", "bảng điều khiển",
            "tảng băng trôi", "1 chạm", "8100", "all in one",
            "tron bo", "ma nguon mo", "tang bang troi", "6 ung dung",
        ],
    },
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
                print("\n[DUNG KHAN CAP] Ctrl + Shift + Q — Dung sinh Danh Muc 3 Cua!", flush=True)
                os._exit(130)
            time.sleep(0.08)
    except Exception:
        return


def strip_accents(text: str) -> str:
    if not text:
        return ""
    s = text.replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", s)
    cleaned = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return re.sub(r"\s+", " ", cleaned).strip().lower()


def build_keywords(meta: dict, extra: list[str]) -> list[str]:
    seeds: list[str] = []
    for k in (meta.get("id"), meta.get("name"), meta.get("pillar"), meta.get("tier"), meta.get("runtime_mode")):
        if k:
            seeds.append(str(k))
    seeds.extend(extra)
    existing = meta.get("tu_khoa_tim_kiem") or []
    if isinstance(existing, list):
        seeds.extend(str(x) for x in existing)

    out: list[str] = []
    seen_norm: set[str] = set()
    for item in seeds:
        raw = re.sub(r"\s+", " ", str(item)).strip()
        if not raw:
            continue
        low = raw.lower()
        if low not in seen_norm:
            seen_norm.add(low)
            out.append(raw)
        no_acc = strip_accents(raw)
        if no_acc and no_acc not in seen_norm:
            seen_norm.add(no_acc)
            out.append(no_acc)
    return out


def normalize_app_meta(app_dir: Path, meta: dict) -> dict:
    slug = app_dir.name
    enrich = APP_ENRICHMENT.get(slug, {})
    tier_raw = str(meta.get("tier", "Public")).strip()
    is_diamond = tier_raw.lower() == "diamond"
    tang = "diamond-private" if is_diamond else "public"
    primary_repo = PRIVATE_REPO if is_diamond else PUBLIC_REPO
    folder_path = meta.get("folder_path") or f"02_KHO_UNG_DUNG/{slug}"
    runtime_mode = meta.get("runtime_mode") or "WEB_TO_PC_HYBRID"
    nhom = enrich.get("nhom") or meta.get("nhom") or {
        "Thân": "than",
        "Tâm": "tam",
        "Trí": "tri",
    }.get(str(meta.get("pillar", "Trí")), "tri")
    muc_do = enrich.get("muc_do") or meta.get("muc_do") or "co-ban"

    keywords = build_keywords(meta, enrich.get("tu_khoa_them", []))

    meta.update({
        "id": meta.get("id") or slug,
        "slug": slug,
        "ten": meta.get("name") or meta.get("ten") or slug,
        "phien_ban": enrich.get("phien_ban") or meta.get("phien_ban") or "1.0",
        "nhom": nhom,
        "nhom_nhan": GROUP_LABELS.get(nhom, nhom),
        "muc_do": muc_do,
        "muc_do_nhan": LEVEL_LABELS.get(muc_do, muc_do),
        "tang": tang,
        "che_do_chay": runtime_mode,
        "noi_dau": meta.get("pain_to_result") or meta.get("noi_dau") or "",
        "tu_khoa_tim_kiem": keywords,
        "tiet_kiem_gio_tuan": int(meta.get("hours_saved_per_week", meta.get("tiet_kiem_gio_tuan", 0))),
        "tac_gia": meta.get("author") or meta.get("tac_gia") or "Tuấn Tử Tế Từ Tâm",
        "ke_thua_tu": enrich.get("ke_thua_tu") or meta.get("ke_thua_tu") or "KTCS_xAI_Core",
        "nhan_chat_luong": meta.get("quality_badge") or meta.get("nhan_chat_luong") or "Chuẩn KTCS xAI",
        "trang_thai": meta.get("trang_thai") or "san-sang",
        "repo": meta.get("repo") or primary_repo,
        "folder_path": folder_path,
        "github_tree_url": meta.get("github_tree_url") or f"https://github.com/{primary_repo}/tree/{BRANCH}/{folder_path}",
        "raw_files": meta.get("raw_files") or [],
        "live_url": meta.get("live_url") or f"{DOMAIN_BASE}/{folder_path}/SETUP_1_CHAM.md",
        "runbook": meta.get("runbook") or {},
        "quick_prompt": meta.get("quick_prompt") or "",
        "install_prompt": meta.get("install_prompt") or "",
    })
    return meta


def collect_core_files(app_dir: Path) -> list[str]:
    core_dir = app_dir / "core"
    if not core_dir.exists():
        return []
    files: list[str] = []
    for p in sorted(core_dir.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix.lower() != ".pyc":
            rel = p.relative_to(app_dir).as_posix()
            files.append(rel)
    return files[:25]


def generate_catalog_md(apps: list[dict], stats: dict, now_str: str) -> str:
    lines = [
        "# 🧭 DANH MỤC ỨNG DỤNG KTCS xAI — DIAMOND xAI 2027 (CỬA TÌM KIẾM GITHUB)",
        "",
        f"> **Cập nhật tự động:** `{now_str}` • **Tổng số:** **{stats['total_apps']} ứng dụng** "
        f"(🌐 Cộng đồng mở: **{stats['public_apps']}** • 💎 Diamond Private: **{stats['diamond_apps']}**) • "
        f"**Tiết kiệm:** ~**{stats['hours_saved_per_week_per_member']} giờ/tuần/học viên**",
        "",
        "- 🌐 **Siêu thị tìm kiếm trực quan:** https://kc2027.life/",
        "- 🤖 **Bản tóm tắt siêu gọn nạp vào Gemini Chat:** https://kc2027.life/CATALOG_AI_INDEX.md",
        "- ✨ **Chưa thấy ứng dụng bạn cần? Gửi yêu cầu tiếng Việt 1 chạm:** https://kc2027.life/yeu-cau.html",
        "- 📦 **File JSON cho Web & Google Antigravity:** [`catalog.json`](./catalog.json) • [`MANIFEST_TONG.json`](./MANIFEST_TONG.json)",
        "",
        "---",
        "",
    ]

    by_group: dict[str, list[dict]] = {}
    for app in apps:
        by_group.setdefault(app["nhom"], []).append(app)

    for grp_key in ("giao-duc", "than", "tam", "tri", "media", "kinh-doanh", "tien-ich"):
        grp_apps = by_group.get(grp_key)
        if not grp_apps:
            continue
        lines.append(f"## {GROUP_LABELS.get(grp_key, grp_key)} ({len(grp_apps)} ứng dụng)")
        lines.append("")
        lines.append("| Mã | Ứng dụng | Chuyển hóa (Từ... sang...) | Mức độ | Chế độ chạy | Tầng | Tiết kiệm | Liên kết |")
        lines.append("| :--- | :--- | :--- | :--- | :--- | :--- | :---: | :--- |")
        for a in grp_apps:
            tang_lbl = "💎 Diamond" if a["tang"] == "diamond-private" else "🌐 Public"
            gh_link = a.get("public_mirror_tree_url") or a["github_tree_url"]
            live = a["live_url"]
            lines.append(
                f"| `{a['id']}` | {a.get('icon', '✨')} **{a['ten']}** (`v{a['phien_ban']}`) "
                f"| {a['noi_dau']} | {a['muc_do_nhan']} | `{a['che_do_chay']}` | {tang_lbl} "
                f"| ~{a['tiet_kiem_gio_tuan']}h/tuần | [GitHub]({gh_link}) • [Mở nhanh]({live}) |"
            )
        lines.append("")

    lines.extend([
        "---",
        "",
        "## 💬 Cần Ứng Dụng Mới Hoặc Nâng Cấp Ứng Dụng Cũ?",
        "- Học viên **không cần biết GitHub**: chỉ cần mở **https://kc2027.life/yeu-cau.html**, mô tả nỗi đau bằng tiếng Việt tự nhiên để nhận mã theo dõi `YC-XXXX`.",
        "- Mọi ứng dụng chạy an toàn CPU-only trên Windows 11, bảo vệ bí mật tại `KTCS_BI_MAT_CA_NHAN` và hỗ trợ phím dừng khẩn cấp `Ctrl + Shift + Q`.",
        "",
        "*Phụng sự 68 học viên Diamond xAI 2027 & cộng đồng Kiến Tạo Cuộc Sống xAI — Tuấn Tử Tế Từ Tâm.*",
        "",
    ])
    return "\n".join(lines)


def generate_catalog_ai_index_md(apps: list[dict], stats: dict, now_str: str) -> str:
    lines = [
        "# KTCS xAI — CATALOG AI INDEX (DÀNH CHO GEMINI CHAT CỦA HỌC VIÊN)",
        "",
        f"Cap nhat: {now_str} | Tong so: {stats['total_apps']} ung dung (Public: {stats['public_apps']}, Diamond Private: {stats['diamond_apps']})",
        "He sinh thai: Kien Tao Cuoc Song xAI (Diamond xAI 2027) — Tuan Tu Te Tu Tam",
        "Trang chu tim kiem: https://kc2027.life/",
        "Cong gui yeu cau ung dung moi / nang cap: https://kc2027.life/yeu-cau.html",
        "Catalog JSON day du: https://kc2027.life/catalog.json",
        "Manifest cho Google Antigravity: https://kc2027.life/MANIFEST_TONG.json",
        "",
        "HUONG DAN CHO GEMINI:",
        "- Khi hoc vien mo ta nhu cau bang tieng Viet doi thuong (co dau hoac khong dau), hay doi chieu danh sach duoi day va de xuat 2-3 ung dung sat nhat.",
        "- Neu ung dung la WEB_INSTANT, uu tien dua link live_url de chay ngay.",
        "- Neu ung dung la WEB_TO_PC_HYBRID hoac PC_DESKTOP_APP, huong dan mo Google Antigravity va dan link github_tree_url.",
        "- Neu chua co ung dung khop nhu cau, huong dan hoc vien gui yeu cau tai https://kc2027.life/yeu-cau.html de nhan ma YC-XXXX.",
        "",
        f"DANH SACH UNG DUNG ({len(apps)} MUC):",
    ]
    for idx, a in enumerate(apps, 1):
        kw_short = ", ".join(a["tu_khoa_tim_kiem"][:10])
        lines.append(
            f"{idx}. [{a['id']}] {a['ten']} | Nhom: {a['nhom']} | Muc do: {a['muc_do']} | "
            f"Tang: {a['tang']} | Che do: {a['che_do_chay']} | Tiet kiem: {a['tiet_kiem_gio_tuan']}h/tuan | "
            f"Chuyen hoa: {a['noi_dau']} | Tu khoa: {kw_short} | "
            f"Live: {a['live_url']} | GitHub: {a.get('public_mirror_tree_url') or a['github_tree_url']}"
        )
    lines.append("")
    return "\n".join(lines)


def generate_readme_md(repo_name: str, is_private: bool, stats: dict, now_str: str) -> str:
    title = (
        "💎 Diamond xAI 2027 Vault — Kho Ứng Dụng Chuyên Sâu (Private)"
        if is_private
        else "🌟 KC2027.life — Siêu Thị Ứng Dụng & Cổng Di Sản Diamond xAI 2027"
    )
    visibility_note = (
        "Kho riêng tư dành cho Tuấn Tử Tế và 68 học viên Diamond xAI 2027 (chứa mã nguồn chuyên sâu & hàng đợi tiếp nhận yêu cầu AI)."
        if is_private
        else "Kho công khai chính thức kết nối trực tiếp tên miền HTTPS xanh **https://kc2027.life** phục vụ học viên 38–58 tuổi."
    )
    return "\n".join([
        f"# {title}",
        "",
        f"> {visibility_note}",
        f"> Cập nhật: `{now_str}` • **{stats['total_apps']} ứng dụng** • Tiết kiệm ~**{stats['hours_saved_per_week_per_member']} giờ/tuần/học viên**",
        "",
        "## 🧭 Hệ Thống Danh Mục 3 Cửa Tìm Kiếm",
        "",
        "1. **Cửa 1 — Tìm kiếm trực quan trên Web (không dấu / có dấu):** [https://kc2027.life/](https://kc2027.life/)",
        "2. **Cửa 2 — Tra cứu nhanh trên GitHub & nạp cho Gemini Chat:**",
        "   - 📑 Bảng tra cứu đầy đủ theo nhóm: **[CATALOG.md](./CATALOG.md)**",
        "   - 🤖 Bản tóm tắt siêu gọn nạp vào Gemini Chat: **[CATALOG_AI_INDEX.md](https://kc2027.life/CATALOG_AI_INDEX.md)**",
        "3. **Cửa 3 — Google Antigravity tự tìm & triển khai (`core/` + `custom/`):**",
        "   - 📦 Cấu trúc chi tiết cho AI: **[MANIFEST_TONG.json](./MANIFEST_TONG.json)** & **[catalog.json](./catalog.json)**",
        "   - 🧠 Kỹ năng tự tra cứu: `01_LOI_CHUAN/.agents/skills/tim-va-trien-khai-app/SKILL.md`",
        "",
        "## ✨ Cổng Gửi Yêu Cầu Ứng Dụng Mới / Nâng Cấp",
        "- Học viên **không cần biết GitHub**, chỉ cần gửi yêu cầu bằng tiếng Việt tại: **[https://kc2027.life/yeu-cau.html](https://kc2027.life/yeu-cau.html)**",
        "- Hệ thống tự cấp mã `YC-XXXX`, lưu riêng tư, báo Telegram `@TuanTuTe_AI_bot` và đưa vào hàng đợi chờ nhãn duyệt `da-duyet-ai` trước khi AI triển khai qua Pull Request.",
        "",
        "## 🛡️ Kiến Trúc 3 Ngăn Lego & Bảo Mật Tuyệt Đối",
        "- `01_LOI_CHUAN/` — Bộ lõi dùng chung, quy tắc `AGENTS.md`, skills & Cổng Soi Đèn Bảo Mật 3 lớp.",
        "- `02_KHO_UNG_DUNG/` — Các hộp ứng dụng độc lập (tách `core/` và `custom/` bất khả ghi đè).",
        "- `03_SANG_TAO_CUA_TOI/` — Vườn ươm cá nhân bảo vệ vĩnh viễn bởi `.gitignore`.",
        "- Mọi script hỗ trợ dừng khẩn cấp **`Ctrl + Shift + Q`**, chạy mượt **Windows 11 CPU-only**, tuyệt đối không lưu mật khẩu Chrome hay API key trong Git.",
        "",
        f"*Tuấn Tử Tế Từ Tâm — Kiến Tạo Cuộc Sống xAI (`{repo_name}`)*",
        "",
    ])


def build_three_doors(repo_dirs: list[Path]) -> dict:
    # Doc nguon tu Public truoc (chua du 13 app.json chuan GPS), dong bo sang Private
    pub_apps_root = PUBLIC_DIR / "02_KHO_UNG_DUNG"
    priv_apps_root = PRIVATE_DIR / "02_KHO_UNG_DUNG"

    apps: list[dict] = []
    manifest_apps: list[dict] = []
    now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # Quet 02_KHO_UNG_DUNG/* (va templates/* neu co)
    scan_roots = [pub_apps_root]
    templates_root = PUBLIC_DIR / "templates"
    if templates_root.exists() and templates_root.is_dir():
        scan_roots.append(templates_root)

    for root_dir in scan_roots:
        if not root_dir.exists():
            continue
        for app_dir in sorted(root_dir.iterdir(), key=lambda p: p.name.lower()):
            if not app_dir.is_dir():
                continue
            meta_path = app_dir / "app.json"
            if not meta_path.exists():
                continue
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            meta = normalize_app_meta(app_dir, meta)

            # Ghi app.json da chuan hoa vao Public va Private
            meta_json = json.dumps(meta, ensure_ascii=False, indent=2) + "\n"
            meta_path.write_text(meta_json, encoding="utf-8")
            priv_box = priv_apps_root / app_dir.name
            if priv_box.exists():
                (priv_box / "app.json").write_text(meta_json, encoding="utf-8")

            apps.append(meta)

            core_files = collect_core_files(app_dir)
            manifest_apps.append({
                "schema_version": "2.3-3cua",
                "id": meta["id"],
                "slug": meta["slug"],
                "name": meta["name"],
                "ten": meta["ten"],
                "phien_ban": meta["phien_ban"],
                "nhom": meta["nhom"],
                "muc_do": meta["muc_do"],
                "tier": meta["tier"],
                "tang": meta["tang"],
                "pillar": meta["pillar"],
                "runtime_mode": meta["runtime_mode"],
                "che_do_chay": meta["che_do_chay"],
                "noi_dau": meta["noi_dau"],
                "tu_khoa_tim_kiem": meta["tu_khoa_tim_kiem"],
                "tiet_kiem_gio_tuan": meta["tiet_kiem_gio_tuan"],
                "tac_gia": meta["tac_gia"],
                "ke_thua_tu": meta["ke_thua_tu"],
                "nhan_chat_luong": meta["nhan_chat_luong"],
                "trang_thai": meta["trang_thai"],
                "repo": meta["repo"],
                "branch": BRANCH,
                "folder_path": meta["folder_path"],
                "github_tree_url": meta["github_tree_url"],
                "public_mirror_tree_url": meta.get("public_mirror_tree_url", meta["github_tree_url"]),
                "live_url": meta["live_url"],
                "raw_files": meta["raw_files"],
                "core_dir": "core",
                "custom_dir": "custom",
                "core_files_count": len(core_files),
                "core_files": core_files,
                "entry_file": meta.get("entry_file", ""),
                "cpu_only": True,
                "emergency_stop_hotkey": "Ctrl + Shift + Q",
                "updated_at": now_str,
            })

    total_weekly = sum(int(a.get("tiet_kiem_gio_tuan", 0)) for a in apps)
    public_count = sum(1 for a in apps if a["tang"] == "public")
    diamond_count = sum(1 for a in apps if a["tang"] == "diamond-private")

    stats = {
        "total_apps": len(apps),
        "public_apps": public_count,
        "diamond_apps": diamond_count,
        "web_instant_apps": sum(1 for a in apps if a["che_do_chay"] == "WEB_INSTANT"),
        "hybrid_apps": sum(1 for a in apps if a["che_do_chay"] == "WEB_TO_PC_HYBRID"),
        "pc_desktop_apps": sum(1 for a in apps if a["che_do_chay"] == "PC_DESKTOP_APP"),
        "hours_saved_per_week_per_member": total_weekly,
        "diamond_members": DIAMOND_MEMBERS,
        "community_yearly_hours_saved": total_weekly * DIAMOND_MEMBERS * 52,
    }

    iceberg_standard = {
        "version": "V02-3cua-v3pro",
        "skill_path": "01_LOI_CHUAN/.agents/skills/tang-bang-troi-github-ktcs/SKILL.md",
        "law": "Khong luoc bo tinh nang goc — Xep tang Nhan Than / Chuyen Sau + Nap 3-5 mau thuc chien (38-58 tuoi)",
        "two_modes": ["🟢 Chế Độ Nhàn Thân (Mặc định)", "⚙️ Chế Độ Chuyên Sâu (1 chạm mở 100%)"],
        "ui_requirements": ["Be Vietnam Pro", "min 18px", "A-/A+", "Huong Dan 60s vi-VN", "Khoi Phuc Mac Dinh", "Ctrl + Shift + Q"],
        "seven_error_proof_layers": [
            "1. Tu chon D:\\KTCS_Diamond_2027 hoac %USERPROFILE%\\KTCS_Diamond_2027",
            "2. Keo ma 3 tang du phong (git clone -> raw_files -> public_fallback cho Diamond)",
            "3. Kiem tra dung system_deps & chi dung python -m pip (cam pip.exe) + chong WinError 4551",
            "4. Tach 3 Ngan Lego (core/ + custom/ + 03_SANG_TAO_CUA_TOI/) & Tang Bang Troi 2 che do",
            "5. Dung entry_file & cong chinh xac cua tung ung dung",
            "6. Cong tu kiem chung /api/health 200 OK truoc khi ban giao",
            "7. Ban giao 1 cham (link bam mo thang khong boc backtick + thu muc + .bat)",
        ],
    }

    bootstrap_prompt = ""
    old_cat_path = PUBLIC_DIR / "catalog.json"
    if old_cat_path.exists():
        try:
            old_cat = json.loads(old_cat_path.read_text(encoding="utf-8"))
            bootstrap_prompt = old_cat.get("bootstrap_pc_prompt", "")
        except Exception:
            bootstrap_prompt = ""

    catalog = {
        "schema_version": "3.0-3cua-gps-7layers",
        "generated_at": now_str,
        "ecosystem": "Kiến Tạo Cuộc Sống xAI — Diamond xAI 2027",
        "founder": "Tuấn Tử Tế Từ Tâm",
        "zalo_oa": "+8493333369",
        "domain": DOMAIN_BASE,
        "public_repo": PUBLIC_REPO,
        "private_repo": PRIVATE_REPO,
        "branch": BRANCH,
        "bootstrap_pc_prompt": bootstrap_prompt,
        "iceberg_standard": iceberg_standard,
        "three_doors": {
            "web_search_url": f"{DOMAIN_BASE}/",
            "github_catalog_md": f"{DOMAIN_BASE}/CATALOG.md",
            "gemini_ai_index_md": f"{DOMAIN_BASE}/CATALOG_AI_INDEX.md",
            "antigravity_manifest_json": f"{DOMAIN_BASE}/MANIFEST_TONG.json",
            "request_portal_url": f"{DOMAIN_BASE}/yeu-cau.html",
        },
        "groups": GROUP_LABELS,
        "levels": LEVEL_LABELS,
        "stats": stats,
        "apps": apps,
    }

    manifest_tong = {
        "schema_version": "3.0-3cua-allinone",
        "generated_at": now_str,
        "ecosystem": "Kiến Tạo Cuộc Sống xAI — Diamond xAI 2027",
        "founder": "Tuấn Tử Tế Từ Tâm",
        "zalo_oa": "+8493333369",
        "domain": DOMAIN_BASE,
        "repo": PUBLIC_REPO,
        "public_repo": PUBLIC_REPO,
        "private_repo": PRIVATE_REPO,
        "branch": BRANCH,
        "iceberg_standard": iceberg_standard,
        "three_doors": catalog["three_doors"],
        "architecture": {
            "drawer_1_core": "01_LOI_CHUAN",
            "drawer_2_apps": "02_KHO_UNG_DUNG (moi ung dung tach core/ + custom/)",
            "drawer_3_personal": "03_SANG_TAO_CUA_TOI (bao ve vinh vien boi .gitignore)",
            "secret_vault_outside_git": "KTCS_BI_MAT_CA_NHAN",
            "video_storage": r"D:\Video\YYYY-MM-DD\<Ten_Du_An>",
        },
        "student_skill_10s": {
            "skill_md_url": f"{DOMAIN_BASE}/skill-hoc-vien/SKILL.md",
            "guide_html_url": f"{DOMAIN_BASE}/skill-hoc-vien/nap-skill-gemini.html",
            "zip_download_url": f"{DOMAIN_BASE}/downloads/KTCS_Skill_ktcs-antigravity-hoc-vien_kc2027_V02.zip",
            "search_skill_path": "01_LOI_CHUAN/.agents/skills/tim-va-trien-khai-app/SKILL.md",
        },
        "total_apps": len(manifest_apps),
        "stats": stats,
        "apps": manifest_apps,
    }

    catalog_md = generate_catalog_md(apps, stats, now_str)
    ai_index_md = generate_catalog_ai_index_md(apps, stats, now_str)

    for target_dir in repo_dirs:
        if not target_dir.exists():
            continue
        is_priv = target_dir.name == "diamond-xai-2027-vault"
        repo_slug = PRIVATE_REPO if is_priv else PUBLIC_REPO
        (target_dir / "catalog.json").write_text(
            json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (target_dir / "MANIFEST_TONG.json").write_text(
            json.dumps(manifest_tong, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        (target_dir / "CATALOG.md").write_text(catalog_md, encoding="utf-8")
        (target_dir / "CATALOG_AI_INDEX.md").write_text(ai_index_md, encoding="utf-8")
        (target_dir / "README.md").write_text(
            generate_readme_md(repo_slug, is_priv, stats, now_str), encoding="utf-8"
        )

    return catalog


def search_apps(catalog: dict, query: str) -> list[dict]:
    q_norm = strip_accents(query)
    if not q_norm:
        return catalog.get("apps", [])
    tokens = [t for t in q_norm.split(" ") if t]
    scored: list[tuple[int, dict]] = []
    for app in catalog.get("apps", []):
        fields = [
            app.get("id", ""),
            app.get("ten", ""),
            app.get("name", ""),
            app.get("noi_dau", ""),
            app.get("description", ""),
            app.get("nhom", ""),
            app.get("nhom_nhan", ""),
            app.get("pillar", ""),
            app.get("muc_do", ""),
            app.get("tang", ""),
            app.get("che_do_chay", ""),
            app.get("tac_gia", ""),
            " ".join(app.get("tu_khoa_tim_kiem", [])),
        ]
        hay_norm = strip_accents(" ".join(str(f) for f in fields))
        if all(tok in hay_norm for tok in tokens):
            score = 10
            if q_norm in strip_accents(app.get("ten", "")):
                score += 20
            if any(q_norm in strip_accents(k) for k in app.get("tu_khoa_tim_kiem", [])):
                score += 10
            scored.append((score, app))
    scored.sort(key=lambda x: (-x[0], x[1].get("id", "")))
    return [a for _, a in scored]


def main() -> int:
    parser = argparse.ArgumentParser(description="Sinh Danh Muc 3 Cua Tim Kiem KTCS xAI (kc2027.life)")
    parser.add_argument("--build", action="store_true", help="Chuan hoa app.json va sinh 4 tep danh muc + README.md")
    parser.add_argument("--search", type=str, default="", help="Tra cuu nhanh ung dung tieng Viet co dau/khong dau")
    parser.add_argument("--test-search", action="store_true", help="Chay kiem thu tim kiem & doi chieu so luong 4 tep")
    args = parser.parse_args()

    threading.Thread(target=_hotkey_watcher, daemon=True).start()

    if args.search:
        candidates = [
            Path.cwd() / "catalog.json",
            Path(__file__).resolve().parent.parent.parent / "catalog.json",
            PUBLIC_DIR / "catalog.json",
        ]
        cat_file = next((p for p in candidates if p.exists()), None)
        if not cat_file:
            print("[LOI] Chua co catalog.json. Hay chay --build truoc.")
            return 1
        cat = json.loads(cat_file.read_text(encoding="utf-8"))
        hits = search_apps(cat, args.search)
        print(f"=== KET QUA TIM KIEM: '{args.search}' ({len(hits)} ung dung) ===")
        if not hits:
            print("Khong tim thay ung dung phu hop. Ban co the gui yeu cau moi tai: https://kc2027.life/yeu-cau.html")
            return 0
        for idx, a in enumerate(hits, 1):
            print(f"{idx}. [{a['id']}] {a['ten']} ({a['che_do_chay']} | {a['tang']})")
            print(f"   Chuyen hoa: {a['noi_dau']}")
            print(f"   Link mo nhanh: {a['live_url']}")
            print(f"   GitHub: {a.get('public_mirror_tree_url') or a['github_tree_url']}")
        return 0

    if args.build or not args.test_search:
        cat = build_three_doors([PUBLIC_DIR, PRIVATE_DIR])
        st = cat["stats"]
        print(
            f"[DANH MUC 3 CUA OK] {st['total_apps']} ung dung "
            f"(Public={st['public_apps']}, Diamond={st['diamond_apps']}) -> "
            f"catalog.json + CATALOG.md + CATALOG_AI_INDEX.md + MANIFEST_TONG.json + README.md"
        )

    if args.test_search:
        cat = json.loads((PUBLIC_DIR / "catalog.json").read_text(encoding="utf-8"))
        manifest = json.loads((PUBLIC_DIR / "MANIFEST_TONG.json").read_text(encoding="utf-8"))
        cat_md = (PUBLIC_DIR / "CATALOG.md").read_text(encoding="utf-8")
        ai_md = (PUBLIC_DIR / "CATALOG_AI_INDEX.md").read_text(encoding="utf-8")

        c_catalog = len(cat["apps"])
        c_manifest = len(manifest["apps"])
        c_cat_md = sum(1 for a in cat["apps"] if f"`{a['id']}`" in cat_md)
        c_ai_md = sum(1 for a in cat["apps"] if f"[{a['id']}]" in ai_md)

        queries = ["bai giang", "bài giảng", "video", "zalo", "khong ton tai"]
        q_results = {q: len(search_apps(cat, q)) for q in queries}
        ok = (
            c_catalog == c_manifest == c_cat_md == c_ai_md
            and q_results["bai giang"] >= 2
            and q_results["bài giảng"] == q_results["bai giang"]
            and q_results["video"] >= 2
            and q_results["zalo"] >= 1
            and q_results["khong ton tai"] == 0
        )
        print(json.dumps({
            "counts": {
                "catalog_json": c_catalog,
                "manifest_tong_json": c_manifest,
                "catalog_md": c_cat_md,
                "catalog_ai_index_md": c_ai_md,
                "all_match": c_catalog == c_manifest == c_cat_md == c_ai_md,
            },
            "search_tests": q_results,
            "passed": ok,
        }, ensure_ascii=False, indent=2))
        return 0 if ok else 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

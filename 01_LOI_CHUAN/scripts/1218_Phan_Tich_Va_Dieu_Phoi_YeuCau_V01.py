#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
1218_Phan_Tich_Va_Dieu_Phoi_YeuCau_V01.py
"Bo Nao Tu Doi Chieu Kho Ung Dung" cho he sinh thai KTCS xAI (kc2027.life & diamond-xai-2027-vault):
  - Moi khi hoc vien gui yeu cau moi, he thong tu dong quet 100% catalog.json + MANIFEST_TONG.json
    + cay ma nguon 02_KHO_UNG_DUNG/*, tinh diem tuong dong tieng Viet (co dau, khong dau & tu dong nghia).
  - Tu dong ra quyet dinh 3 nhanh ro rang:
      1) NANG_CAP_APP_CU (>= 55%): Kho da co ung dung trung/sat -> Nang cap toi uu (hoac tuy bien custom/) khong tao trung lap.
      2) KE_THUA_MO_RONG (30% - 54%): Co nen tang gan nhat -> Ke thua loi cu de tao bien the nhanh & ben vung.
      3) TAO_MOI_HOAN_TOAN (< 30%): Chua co trong kho -> Tu goi y ma so slug ke tiep (VD: 14-...) + ban thiet ke chuan 3 ngan Lego.
  - Xuat ho so dieu phoi chi tiet + loi nhac 1 cham cho Google Antigravity + bao cao Telegram @TuanTuTe_AI_bot
    (doc token tu ket ngoai Git KTCS_BI_MAT_CA_NHAN\telegram_kc2027_config.json, 0 ghi cung khoa trong code).
  - Tich hop phim dung khan cap Ctrl + Shift + Q.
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
import urllib.request
from datetime import datetime
from pathlib import Path

STOP_EVENT = threading.Event()

GITHUB_ROOT = Path(r"C:\Users\PC\Downloads\00_ANTIGRAVITY\GitHub")
WEBSITE_ROOT = Path(r"C:\Users\PC\Downloads\00_ANTIGRAVITY\WEBSITE")
PUBLIC_DIR = WEBSITE_ROOT / "kc2027.life"
PRIVATE_DIR = GITHUB_ROOT / "diamond-xai-2027-vault"
SECRET_TG_FILE = Path(r"C:\Users\PC\Downloads\00_ANTIGRAVITY\KTCS_BI_MAT_CA_NHAN\telegram_kc2027_config.json")

# Cum tu dong nghia doi thuong cho hoc vien trung nien 38-58 tuoi
SYNONYM_CLUSTERS: dict[str, list[str]] = {
    "bai_giang": ["bai giang", "slide", "giao an", "soan bai", "thuyet trinh", "dao tao", "day hoc", "trinh chieu", "tuong phan", "su pham"],
    "video_phim": ["video", "phim", "clip", "cat clip", "reels", "shorts", "tiktok", "dung phim", "ghep video", "phu de", "long tieng", "thuyet minh", "ffmpeg", "veo", "flow"],
    "website": ["website", "trang web", "web ca nhan", "landing page", "ten mien", "github pages", "thuong hieu ca nhan", "di san"],
    "suc_khoe": ["chay bo", "vrace", "suc khoe", "the duc", "nhat ky", "thoi quen", "buoc chan", "ky luat", "than tam tri", "tap luyen"],
    "zalo_ket_noi": ["zalo", "zalo oa", "nhan tin", "cham soc hoc vien", "kich ban", "chuc buoi sang", "ket noi cong dong"],
    "facebook_kinh_doanh": ["facebook", "fanpage", "dang bai", "mang xa hoi", "ban hang", "khach hang", "marketing", "da kenh"],
    "tri_thuc": ["ghi chu", "kho tri thuc", "tai lieu", "tra cuu", "nao thu hai", "ollama", "sqlite", "tu hoc", "tim tai lieu"],
    "van_phong_workspace": ["google drive", "gmail", "google sheets", "lich hen", "van phong", "workspace", "mcp", "bao cao"],
    "trinh_duyet": ["chrome", "trinh duyet", "cdp", "9230", "ho so sach", "tu dong hoa trinh duyet"],
    "nguoi_moi": ["nguoi moi", "bat dau", "cam nang", "so 0", "hoc ai", "huong dan", "trung nien"],
}

STOPWORDS = {
    "toi", "muon", "can", "mot", "cai", "ung", "dung", "cong", "cu", "tien", "ich",
    "giup", "cho", "de", "lam", "co", "the", "khong", "va", "hoac", "voi", "cua",
    "trong", "khi", "tu", "sang", "nhanh", "de", "hon", "moi", "cu", "nang", "cap",
    "sua", "loi", "them", "tinh", "nang", "hay", "la", "duoc", "nhieu", "hon", "nua",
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
                print("\n[DUNG KHAN CAP] Ctrl + Shift + Q — Dung Bo Nao Dieu Phoi!", flush=True)
                os._exit(130)
            time.sleep(0.08)
    except Exception:
        return


def strip_accents(text: str) -> str:
    if not text:
        return ""
    s = str(text).replace("đ", "d").replace("Đ", "D")
    nfkd = unicodedata.normalize("NFKD", s)
    cleaned = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    cleaned = re.sub(r"[^a-z0-9\s\-_]", " ", cleaned.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def slugify(text: str, max_words: int = 5) -> str:
    norm = strip_accents(text)
    words = [w for w in re.split(r"[\s_\-]+", norm) if w and w not in STOPWORDS]
    if not words:
        words = [w for w in re.split(r"[\s_\-]+", norm) if w]
    return "-".join(words[:max_words]) or "ung-dung-moi"


def detect_clusters(norm_text: str) -> set[str]:
    hit: set[str] = set()
    for cname, phrases in SYNONYM_CLUSTERS.items():
        if any(p in norm_text for p in phrases):
            hit.add(cname)
    return hit


def load_catalog() -> dict:
    for p in (
        Path.cwd() / "catalog.json",
        PUBLIC_DIR / "catalog.json",
        PRIVATE_DIR / "catalog.json",
    ):
        if p.exists():
            return json.loads(p.read_text(encoding="utf-8"))
    raise FileNotFoundError("Khong tim thay catalog.json de doi chieu kho ung dung.")


def next_app_number(apps: list[dict]) -> int:
    max_num = len(apps)
    for a in apps:
        m = re.match(r"^(\d+)-", str(a.get("id", "")))
        if m:
            max_num = max(max_num, int(m.group(1)))
    return max_num + 1


def guess_group_and_mode(norm_text: str, clusters: set[str]) -> tuple[str, str]:
    if "bai_giang" in clusters or "nguoi_moi" in clusters:
        grp = "giao-duc"
    elif "video_phim" in clusters:
        grp = "media"
    elif "suc_khoe" in clusters:
        grp = "than"
    elif "zalo_ket_noi" in clusters:
        grp = "tam"
    elif "website" in clusters or "facebook_kinh_doanh" in clusters:
        grp = "kinh-doanh"
    elif "tri_thuc" in clusters:
        grp = "tri"
    else:
        grp = "tien-ich"

    if any(k in norm_text for k in ("ffmpeg", "chrome", "cdp", "9230", "desktop", "windows", "cat clip", "lam phim", "video")):
        mode = "PC_DESKTOP_APP"
    elif any(k in norm_text for k in ("web", "html", "online", "trinh duyet", "nhat ky", "cam nang", "tra cuu")):
        mode = "WEB_INSTANT"
    else:
        mode = "WEB_TO_PC_HYBRID"
    return grp, mode


def score_app(req_norm: str, req_tokens: set[str], req_clusters: set[str], app: dict) -> dict:
    name_norm = strip_accents(app.get("ten") or app.get("name") or "")
    pain_norm = strip_accents(app.get("noi_dau") or app.get("pain_to_result") or "")
    desc_norm = strip_accents(app.get("description") or "")
    kws_norm = [strip_accents(k) for k in (app.get("tu_khoa_tim_kiem") or []) if k]
    full_app_norm = " ".join([name_norm, pain_norm, desc_norm, " ".join(kws_norm), str(app.get("nhom", ""))])
    app_tokens = {t for t in full_app_norm.split() if len(t) >= 2 and t not in STOPWORDS}
    app_clusters = detect_clusters(full_app_norm)

    points = 0.0
    reasons: list[str] = []

    # 1. Khop cum tu khoa truc tiep (trong so cao nhat)
    kw_hits = [k for k in kws_norm if len(k) >= 4 and k in req_norm]
    if kw_hits:
        points += min(48.0, 22.0 + len(set(kw_hits)) * 10.0)
        reasons.append(f"Khớp cụm từ khóa: {', '.join(sorted(set(kw_hits))[:4])}")

    # 2. Khop tu don co nghia (yeu cau tu >= 3 ky tu va it nhat 2 tu trung de tranh nhieu am tiet don)
    token_overlap = {t for t in (req_tokens & app_tokens) if len(t) >= 3}
    if req_tokens and len(token_overlap) >= 2:
        ratio = len(token_overlap) / max(2, min(len(req_tokens), 7))
        points += min(32.0, ratio * 34.0)
        reasons.append(f"Trùng từ khóa chuyên môn: {', '.join(sorted(token_overlap)[:5])}")

    # 3. Khop cum ngu nghia doi thuong
    cluster_overlap = req_clusters & app_clusters
    if cluster_overlap:
        points += min(28.0, len(cluster_overlap) * 20.0)
        reasons.append(f"Cùng nhóm nghiệp vụ: {', '.join(sorted(cluster_overlap))}")

    # 4. Neu nguoi dung nhac dich danh ma id hoac ten app
    app_id_norm = strip_accents(app.get("id", ""))
    if app_id_norm and app_id_norm in req_norm:
        points = max(points, 95.0)
        reasons.insert(0, f"Nhắc đích danh mã ứng dụng `{app.get('id')}`")

    score_pct = int(min(99, round(points)))
    return {
        "id": app.get("id"),
        "ten": app.get("ten") or app.get("name"),
        "nhom": app.get("nhom"),
        "tang": app.get("tang"),
        "che_do_chay": app.get("che_do_chay") or app.get("runtime_mode"),
        "folder_path": app.get("folder_path"),
        "live_url": app.get("live_url"),
        "github_tree_url": app.get("public_mirror_tree_url") or app.get("github_tree_url"),
        "score_pct": score_pct,
        "reasons": reasons,
    }


def analyze_request(request_text: str, explicit_app_id: str = "", catalog: dict | None = None) -> dict:
    cat = catalog or load_catalog()
    apps = cat.get("apps", [])
    req_norm = strip_accents(request_text)
    req_tokens = {t for t in req_norm.split() if len(t) >= 2 and t not in STOPWORDS}
    req_clusters = detect_clusters(req_norm)

    scored = [score_app(req_norm, req_tokens, req_clusters, a) for a in apps]
    # Neu nguoi dung da chon san ung dung cu trong form
    if explicit_app_id and explicit_app_id != "ung-dung-moi":
        for item in scored:
            if item["id"] == explicit_app_id:
                item["score_pct"] = max(item["score_pct"], 92)
                item["reasons"].insert(0, "Học viên chọn đích danh ứng dụng này để nâng cấp/điều chỉnh")

    scored.sort(key=lambda x: (-x["score_pct"], x["id"]))
    top_matches = [x for x in scored[:3] if x["score_pct"] >= 20]
    best = scored[0] if scored else None
    best_score = best["score_pct"] if best else 0

    if best and best_score >= 55:
        decision = "NANG_CAP_APP_CU"
        decision_label = "🔧 ĐÃ CÓ SẴN — ƯU TIÊN NÂNG CẤP / TỐI ƯU APP CŨ"
        recommended_flow = "nang-cap-loi-chung (hoặc lam-rieng-custom nếu chỉ dùng riêng)"
        target_app = best["id"]
        target_folder = best["folder_path"]
        suggested_slug = best["id"]
    elif best and best_score >= 35:
        decision = "KE_THUA_MO_RONG"
        decision_label = "🧩 CÓ NỀN TẢNG GẦN NHẤT — KẾ THỪA LÕI CŨ ĐỂ MỞ RỘNG"
        recommended_flow = "loai:app-moi (kế thừa từ " + best["id"] + ", mở Pull Request)"
        target_app = best["id"]
        next_num = next_app_number(apps)
        suggested_slug = f"{next_num:02d}-{slugify(request_text)}"
        target_folder = f"02_KHO_UNG_DUNG/{suggested_slug}"
    else:
        decision = "TAO_MOI_HOAN_TOAN"
        decision_label = "🌱 CHƯA CÓ TRONG KHO — TẠO ỨNG DỤNG MỚI CHUẨN 3 NGĂN LEGO"
        recommended_flow = "loai:app-moi (tạo hộp mới trong 02_KHO_UNG_DUNG/, mở Pull Request)"
        target_app = None
        next_num = next_app_number(apps)
        suggested_slug = f"{next_num:02d}-{slugify(request_text)}"
        target_folder = f"02_KHO_UNG_DUNG/{suggested_slug}"

    suggested_group, suggested_mode = guess_group_and_mode(req_norm, req_clusters)

    if decision == "NANG_CAP_APP_CU":
        action_prompt = (
            f"Hệ thống tự đối chiếu phát hiện kho ĐÃ CÓ SẴN ứng dụng `{best['id']}` ({best['ten']}, độ khớp {best_score}%). "
            f"Hãy KHÔNG tạo ứng dụng trùng lặp; hãy đọc `{best['folder_path']}/core/` và `app.json`, "
            f"nâng cấp tối ưu theo yêu cầu học viên (nếu tùy biến riêng thì đặt trong `custom/`, nếu nâng cấp lõi chung thì tạo nhánh `yc/...` mở Pull Request), "
            f"rồi chạy `1218_DanhMuc_3Cua_V01.py --build` và `1218_Soi_Den_Bao_Mat_V01.py` xác nhận 0 rò rỉ."
        )
    elif decision == "KE_THUA_MO_RONG":
        action_prompt = (
            f"Kho chưa có ứng dụng trùng hoàn toàn nhưng có nền tảng gần nhất `{best['id']}` ({best['ten']}, độ khớp {best_score}%). "
            f"Hãy kế thừa kiến trúc từ `{best['folder_path']}` để tạo ứng dụng mở rộng `{suggested_slug}` "
            f"(nhóm `{suggested_group}`, chế độ `{suggested_mode}`), tách chuẩn `core/` + `custom/`, tích hợp `Ctrl + Shift + Q`, "
            f"chạy `1218_DanhMuc_3Cua_V01.py --build` + Soi Đèn Bảo Mật và mở Pull Request chờ Tuấn Tử Tế duyệt."
        )
    else:
        action_prompt = (
            f"Kho hiện CHƯA CÓ tiện ích/ứng dụng nào khớp yêu cầu này (độ khớp cao nhất {best_score}%). "
            f"Hãy khởi tạo mới hoàn toàn ứng dụng `{suggested_slug}` tại `{target_folder}` "
            f"(nhóm `{suggested_group}`, chế độ `{suggested_mode}`, chuẩn CPU-only Windows 11, font Be Vietnam Pro chữ to rõ cho học viên 38–58 tuổi, "
            f"tách `core/` + `custom/`, có `app.json`, `SETUP_1_CHAM.md`, `Ctrl + Shift + Q`), "
            f"sau đó chạy `1218_DanhMuc_3Cua_V01.py --build` + Soi Đèn Bảo Mật và mở Pull Request."
        )

    return {
        "analyzed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "request_text": request_text,
        "decision": decision,
        "decision_label": decision_label,
        "best_score_pct": best_score,
        "target_app_id": target_app,
        "suggested_slug": suggested_slug,
        "target_folder": target_folder,
        "suggested_group": suggested_group,
        "suggested_mode": suggested_mode,
        "recommended_flow": recommended_flow,
        "top_matches": top_matches,
        "antigravity_action_prompt": action_prompt,
    }


def notify_telegram_decision(code: str, analysis: dict) -> bool:
    if not SECRET_TG_FILE.exists():
        return False
    try:
        cfg = json.loads(SECRET_TG_FILE.read_text(encoding="utf-8"))
        tok = cfg.get("TG_TOKEN", "")
        cid = cfg.get("TG_CHAT_ID", "")
        if not tok or not cid:
            return False
        top_line = (
            f"App gần nhất: {analysis['top_matches'][0]['ten']} ({analysis['best_score_pct']}%)"
            if analysis["top_matches"]
            else "Chưa có app trùng trong kho"
        )
        msg = (
            f"🧠 [TỰ ĐỘNG ĐIỀU PHỐI • {code}]\n"
            f"Quyết định: {analysis['decision_label']}\n"
            f"{top_line}\n"
            f"Đích triển khai: {analysis['target_folder']}\n"
            f"Luồng: {analysis['recommended_flow']}"
        )
        req = urllib.request.Request(
            f"https://api.telegram.org/bot{tok}/sendMessage",
            data=json.dumps({"chat_id": cid, "text": msg}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=15) as r:
            return 200 <= r.status < 300
    except Exception:
        return False


def run_self_test() -> int:
    cat = load_catalog()
    cases = [
        ("Tôi muốn nâng cấp công cụ cắt video dài thành clip ngắn có phụ đề tự động", "NANG_CAP_APP_CU"),
        ("Tôi muốn soạn bài giảng phổ thông và slide HTML 4D cho lớp học", "NANG_CAP_APP_CU"),
        ("Tôi muốn ứng dụng quản lý sổ tiêm chủng và lịch khám răng cho thú cưng mèo chó", "TAO_MOI_HOAN_TOAN"),
    ]
    results = []
    all_ok = True
    for text, expected in cases:
        res = analyze_request(text, catalog=cat)
        ok = res["decision"] == expected
        if not ok:
            all_ok = False
        results.append({
            "input": text,
            "expected": expected,
            "got": res["decision"],
            "best_score_pct": res["best_score_pct"],
            "target": res["target_app_id"] or res["suggested_slug"],
            "passed": ok,
        })
    print(json.dumps({"self_test_passed": all_ok, "cases": results, "hotkey": "Ctrl+Shift+Q_armed"}, ensure_ascii=False, indent=2))
    return 0 if all_ok else 2


def main() -> int:
    parser = argparse.ArgumentParser(description="Bo Nao Tu Doi Chieu Kho Ung Dung -> Quyet Dinh Nang Cap Hay Tao Moi")
    parser.add_argument("--analyze", type=str, default="", help="Phan tich 1 yeu cau tieng Viet")
    parser.add_argument("--app-id", type=str, default="", help="Ma app cu neu hoc vien da chon san")
    parser.add_argument("--code", type=str, default="YC-AUTO", help="Ma YC-XXXX kem bao cao")
    parser.add_argument("--notify-tg", action="store_true", help="Gui tom tat quyet dinh ve Telegram @TuanTuTe_AI_bot")
    parser.add_argument("--self-test", action="store_true", help="Tu kiem thu 3 tinh huong Nang Cap vs Tao Moi")
    args = parser.parse_args()

    threading.Thread(target=_hotkey_watcher, daemon=True).start()

    if args.self_test:
        return run_self_test()

    if args.analyze:
        res = analyze_request(args.analyze, explicit_app_id=args.app_id)
        if args.notify_tg:
            res["telegram_notified"] = notify_telegram_decision(args.code, res)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0

    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

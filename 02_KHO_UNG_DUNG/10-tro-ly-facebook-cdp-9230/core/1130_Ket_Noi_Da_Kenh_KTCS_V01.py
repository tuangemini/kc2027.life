# -*- coding: utf-8 -*-
r"""
1130_Ket_Noi_Da_Kenh_KTCS_V01.py
Cau noi da kenh tu hanh an toan cho Tuan Tu Te - KTCS xAI:
  1. Facebook Reels & Binh Luan:
     - Tu dong quet video Reel / Video ngan thanh pham moi nhat tu D:\Video\KTCS_xAI_Moi_San_Xuat\
       (uu tien Video_Reels va Video_Ngan\KTCSxAI), doi chieu chong trung lap SQLite + thu muc '00 Done'.
     - Sinh caption & cau tra loi binh luan am ap, phep doi 'tu... sang...' tiet kiem tin dung.
     - Quet CDP cong 9230+ thuan DOM/Selector; neu chua dang nhap hoac gap checkpoint thi dung an toan.
  2. Zalo OA (+8493333369 / 0935836868):
     - Ket noi truc tiep cong 7893 (/api/health, /api/match, /api/reminders/dry-run),
       kiem tra 5 tu khoa cot loi (VRACE, LICHHOC, AI, THANTAMTRI, DISAN) va chong gui trung lap.
  3. Website Ca Nhan & Cong Cu Soan Bai Giang Pho Thong VN:
     - Kiem tra kho WEBSITE (00_ANTIGRAVITY\WEBSITE, Tu_C_Goc\WEBSITE) va cong 7895 (1125_Giao_An_Pho_Thong_V01.py).
  4. Google Workspace MCP (8765) & Tri Tue Ca Nhan Hoa + Luong Tam Thoi (Ephemeral):
     - Goi JSON-RPC 2.0 POST http://127.0.0.1:8765/mcp (tools/list) va kiem chung tach bach
       Personal Intelligence (ghi nho) vs Ephemeral (0 dong ghi moi vao SQLite).
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

# Nap module loi 1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01
_CORE_PATH = Path(__file__).resolve().parent / "1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01.py"
_SPEC = importlib.util.spec_from_file_location("ktcs_core_1130", _CORE_PATH)
assert _SPEC and _SPEC.loader
core = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(core)

FB_READY_DIR = core.BASE_DIR / "facebook_reels_ready"
FB_DONE_DIR = FB_READY_DIR / "00 Done"
CDP_PORTS = [9230, 9231, 9232, 9233, 9235, 9236, 9226, 9222]


def _http_json(url: str, method: str = "GET", body: dict[str, Any] | None = None, timeout: float = 3.0) -> dict[str, Any]:
    data = json.dumps(body).encode("utf-8") if body is not None else None
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="ignore")
        return {"status": int(resp.status), "json": json.loads(raw) if raw.strip().startswith("{") else raw}


def scan_facebook_reels_queue(limit: int = 5) -> dict[str, Any]:
    """Quet video Reel / ngan thanh pham tren D:\\Video va kiem tra trung lap + CDP Facebook."""
    candidates: list[Path] = []
    # Quet nhanh cac thu muc ngay gan nhat (tranh quet hang nghin tep cu gay cham dashboard)
    date_dirs = sorted(
        [d for d in core.D_VIDEO_OUT.iterdir() if d.is_dir() and d.name.isdigit()],
        key=lambda p: p.name,
        reverse=True,
    )
    for d in date_dirs[:10]:
        for sub in [d / "Video_Ngan" / "KTCSxAI", d / "Video_Reels"]:
            if sub.exists():
                candidates.extend(sorted(sub.glob("*.mp4"), key=lambda p: p.stat().st_mtime, reverse=True)[:10])
        if len(candidates) >= limit * 2:
            break

    done_names = {p.name for p in FB_DONE_DIR.glob("*.mp4")} if FB_DONE_DIR.exists() else set()
    unique_items: list[dict[str, Any]] = []
    seen_paths: set[str] = set()

    with core.get_conn() as conn:
        for mp4 in candidates:
            s_path = str(mp4)
            if s_path in seen_paths or mp4.stat().st_size < 100_000:
                continue
            seen_paths.add(s_path)
            dup_row = conn.execute(
                "SELECT id, status FROM multichannel_actions WHERE channel='facebook' AND dedup_key=?",
                (mp4.name,),
            ).fetchone()
            already_done = mp4.name in done_names or dup_row is not None
            unique_items.append(
                {
                    "filename": mp4.name,
                    "path": s_path,
                    "size_mb": round(mp4.stat().st_size / (1024 * 1024), 2),
                    "already_processed": already_done,
                }
            )
            if len(unique_items) >= limit:
                break

    # Sinh caption chuan 38-58 tuoi khong dot tin dung
    sample_caption = core.smart_generate_text(
        "Viết caption ngắn 2 câu cho video Reel KTCSxAI giúp người 38-58 tuổi khỏe Thân, an Tâm, sáng Trí.",
        mode="personalized",
        fallback_text=(
            "Từ mệt mỏi bộn bề tuổi trung niên sang nhịp sống khỏe Thân, an Tâm và làm chủ AI sáng Trí mỗi ngày. "
            "Đồng hành cùng Tuấn Tử Tế tại Kiến Tạo Cuộc Sống KTCSxAI để gieo di sản bền vững."
        ),
        use_ollama=False,
    )["text"]

    # Quet CDP cong 9230+ tim tab Facebook (thuan DOM, khong toa do tinh)
    fb_tabs: list[dict[str, Any]] = []
    auth_blocked = False
    for port in CDP_PORTS:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=0.5) as resp:
                tabs = json.loads(resp.read().decode("utf-8", errors="ignore"))
                for t in tabs:
                    u = (t.get("url") or "").lower()
                    tl = (t.get("title") or "").lower()
                    if "facebook.com" in u:
                        if "login" in u or "checkpoint" in u or "đăng nhập" in tl:
                            auth_blocked = True
                        fb_tabs.append({"port": port, "title": t.get("title"), "url": t.get("url")})
        except Exception:
            continue

    # Ghi nhan dry-run an toan chong trung theo ngay
    if unique_items:
        top_item = unique_items[0]
        core.register_multichannel_action(
            channel="facebook",
            action_type="reel_dry_run",
            dedup_key=f"20261130:{top_item['filename']}",
            status="ready_dry_run",
            payload={"file": top_item["path"], "caption": sample_caption},
        )

    return {
        "ok": True,
        "queue_count": len(unique_items),
        "queue": unique_items,
        "sample_caption": sample_caption,
        "sample_caption_valid": core.validate_ktcs_copy(sample_caption)["ok"],
        "cdp_facebook_tabs": fb_tabs,
        "auth_required": auth_blocked or len(fb_tabs) == 0,
        "safe_mode": "dry_run_cdp_dom_only",
    }


def check_zalo_oa_7893() -> dict[str, Any]:
    """Doi soat Zalo OA (+8493333369) qua http://127.0.0.1:7893."""
    health = _http_json("http://127.0.0.1:7893/api/health", timeout=2.5)
    keywords_tests = ["VRACE", "LICHHOC", "AI", "THANTAMTRI", "DISAN"]
    matched: list[dict[str, Any]] = []
    for kw in keywords_tests:
        res = _http_json(
            "http://127.0.0.1:7893/api/match",
            method="POST",
            body={"text": kw, "learner_id": "self_test_1130", "use_ollama": False, "dry_run": True},
            timeout=3.0,
        )
        j = res["json"]
        reply = j.get("reply_text", "") if isinstance(j, dict) else ""
        matched.append(
            {
                "keyword": kw,
                "group": j.get("group") if isinstance(j, dict) else "",
                "copy_valid": core.validate_ktcs_copy(reply)["ok"],
                "reply_preview": reply[:90],
            }
        )

    rem_dry = _http_json("http://127.0.0.1:7893/api/reminders/dry-run", method="POST", body={}, timeout=3.0)
    core.register_multichannel_action(
        channel="zalo_oa",
        action_type="keywords_and_reminder_dry_run",
        dedup_key=f"20261130:{datetime.now().strftime('%H')}",
        status="verified_200",
        payload={"matched_count": len(matched)},
    )
    return {
        "ok": health["status"] == 200 and all(m["copy_valid"] for m in matched),
        "health_status": health["status"],
        "zalo_oa": health["json"].get("zalo_oa") if isinstance(health["json"], dict) else "+8493333369",
        "keywords_verified": matched,
        "reminders_dry_run_ok": rem_dry["status"] == 200,
    }


def check_website_and_giao_an() -> dict[str, Any]:
    """Kiem tra he thong Website ca nhan (GitHub) va Soan Bai Giang Pho Thong 7895."""
    giao_an_health = _http_json("http://127.0.0.1:7895/api/health", timeout=2.0)
    site_main_ok = (core.ANTIGRAVITY_ROOT / "WEBSITE" / "index.html").exists()
    site_tucgoc_ok = (core.TU_C_GOC_WEBSITE / "index.html").exists()
    web_7890 = core.check_http_status("http://127.0.0.1:7890/", timeout=1.5)
    return {
        "ok": giao_an_health["status"] == 200 and site_main_ok and site_tucgoc_ok,
        "giao_an_7895_status": giao_an_health["status"],
        "website_00_antigravity_index": site_main_ok,
        "website_tu_c_goc_index": site_tucgoc_ok,
        "website_7890_online": web_7890["online"],
    }


def check_workspace_mcp_8765() -> dict[str, Any]:
    """Kiem tra Google Workspace MCP (8765) va tach bach Personal Intelligence vs Ephemeral."""
    health = _http_json("http://127.0.0.1:8765/api/health", timeout=2.5)
    rpc = _http_json(
        "http://127.0.0.1:8765/mcp",
        method="POST",
        body={"jsonrpc": "2.0", "id": 1130, "method": "tools/list", "params": {}},
        timeout=3.0,
    )
    tools = []
    if isinstance(rpc["json"], dict):
        tools = rpc["json"].get("result", {}).get("tools", [])

    # Xac nhan luong tam thoi (ephemeral) khong ghi bat ky dong nao vao SQLite
    with core.get_conn() as conn:
        before_rows = conn.execute("SELECT COUNT(*) FROM credit_budget_ledger").fetchone()[0]
    eph = core.smart_generate_text("Gợi ý lịch chạy bộ ngắn không lưu lịch sử", mode="ephemeral", use_ollama=False)
    with core.get_conn() as conn:
        after_rows = conn.execute("SELECT COUNT(*) FROM credit_budget_ledger").fetchone()[0]

    pers = core.smart_generate_text("Gợi ý bài giảng Thân Tâm Trí cho học viên 45 tuổi", mode="personalized", use_ollama=False)

    return {
        "ok": health["status"] == 200 and len(tools) >= 10 and (after_rows == before_rows),
        "health": health["json"],
        "mcp_tools_count": len(tools),
        "ephemeral_row_delta": after_rows - before_rows,
        "ephemeral_persisted": eph["persisted_to_sqlite"],
        "personalized_persisted": pers["persisted_to_sqlite"],
    }


def run_all_dry_run() -> dict[str, Any]:
    """Chay doi soat an toan toan bo da kenh KTCS xAI."""
    stopper = core.EmergencyStopController()
    stopper.raise_if_stopped()
    core.init_db()
    fb = scan_facebook_reels_queue()
    zalo = check_zalo_oa_7893()
    web = check_website_and_giao_an()
    mcp = check_workspace_mcp_8765()

    all_ok = fb["ok"] and zalo["ok"] and web["ok"] and mcp["ok"]
    return {
        "ok": all_ok,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "facebook_reels_dry_run": fb,
        "zalo_oa_7893": zalo,
        "website_and_giao_an_7895": web,
        "workspace_mcp_8765": mcp,
        "budget_guard": core.get_budget_summary(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="KTCS xAI Multichannel Safe Bridge V01")
    parser.add_argument("--dry-run", action="store_true", help="Chay kiem thu doi soat an toan toan he thong")
    args = parser.parse_args()

    res = run_all_dry_run()
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())

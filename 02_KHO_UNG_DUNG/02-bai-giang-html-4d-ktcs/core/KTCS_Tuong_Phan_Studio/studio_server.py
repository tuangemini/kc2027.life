# -*- coding: utf-8 -*-
"""
studio_server.py
KTCS Contrast Studio — Ứng Dụng Tạo Bài Giảng Tương Phản Thị Giác (VnExpress Style + Google Flow Đa Tài Khoản)
Chạy tại: http://127.0.0.1:7895/
"""
from __future__ import annotations

import asyncio
import hashlib
import io
import json
import os
import re
import threading
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, Response

from contrast_generator import (
    PRESET_DECKS,
    build_lecture_bundle,
    export_antv_infographic_spec,
    generate_contrast_deck,
)
from flow_contrast_engine import inspect_flow_ports, render_batch_via_flow

HERE = Path(__file__).resolve().parent
TRAINERS_ROOT = HERE.parent
STUDIO_UI = HERE / "studio_ui.html"
PORT = 7895

# Load local .env if present (for optional GEMINI_API_KEY)
for env_candidate in (TRAINERS_ROOT / ".env", HERE / ".env"):
    if env_candidate.is_file():
        for line in env_candidate.read_text(encoding="utf-8", errors="ignore").splitlines():
            m = re.match(r"\s*([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$", line)
            if m and not m.group(1).startswith("#"):
                os.environ.setdefault(m.group(1), m.group(2).strip("\"'"))

app = FastAPI(title="KTCS Contrast Studio xAI")

RENDER_JOBS: dict[str, dict[str, Any]] = {}
JOBS_LOCK = threading.Lock()


def slugify_vi(text: str) -> str:
    s = text.strip().lower()
    for a, b in (("đ", "d"), ("á|à|ả|ã|ạ|ă|ắ|ằ|ẳ|ẵ|ặ|â|ấ|ầ|ẩ|ẫ|ậ", "a"),
                 ("é|è|ẻ|ẽ|ẹ|ê|ế|ề|ể|ễ|ệ", "e"), ("í|ì|ỉ|ĩ|ị", "i"),
                 ("ó|ò|ỏ|õ|ọ|ô|ố|ồ|ổ|ỗ|ộ|ơ|ớ|ờ|ở|ỡ|ợ", "o"),
                 ("ú|ù|ủ|ũ|ụ|ư|ứ|ừ|ử|ữ|ự", "u"), ("ý|ỳ|ỷ|ỹ|ỵ", "y")):
        s = re.sub(a, b, s)
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    return s[:56] or "bai-giang-tuong-phan"


def _normalize_tts(text: str) -> str:
    s = str(text or "").replace("==>", " trở thành ")
    s = re.sub(r"\bKTCS[\s\-]*xAI\b", "Kiến Tạo Cuộc Sống ích Ây ai", s, flags=re.IGNORECASE)
    s = re.sub(r"(?<![A-Za-z0-9])xAI(?![A-Za-z0-9])", "ích ây ai", s, flags=re.IGNORECASE)
    return s


async def _synth_tts(text: str, voice_key: str) -> bytes:
    import edge_tts
    voice = "vi-VN-NamMinhNeural" if "nam" in voice_key.lower() else "vi-VN-HoaiMyNeural"
    norm = _normalize_tts(text)
    cache_dir = HERE / "_tts_cache"
    cache_dir.mkdir(exist_ok=True)
    key = hashlib.sha1(f"{voice}|{norm}".encode("utf-8")).hexdigest()
    cp = cache_dir / f"{key}.mp3"
    if cp.is_file() and cp.stat().st_size > 1000:
        return cp.read_bytes()
    comm = edge_tts.Communicate(norm, voice, connect_timeout=4, receive_timeout=8)
    buf = io.BytesIO()
    async for ch in comm.stream():
        if ch["type"] == "audio":
            buf.write(ch["data"])
    data = buf.getvalue()
    if len(data) > 500:
        cp.write_bytes(data)
    return data


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return STUDIO_UI.read_text(encoding="utf-8")


@app.get("/favicon.ico")
def favicon() -> Response:
    return Response(status_code=204)


@app.get("/api/health")
def health() -> dict[str, Any]:
    return {"ok": True, "port": PORT, "studio": "KTCS_Tuong_Phan_Studio"}


@app.get("/api/flow-ports")
def api_flow_ports() -> dict[str, Any]:
    ports = inspect_flow_ports()
    ready_count = sum(1 for p in ports if p.get("flow_ready"))
    return {"ready_count": ready_count, "total_checked": len(ports), "ports": ports}


@app.get("/api/presets")
def api_presets() -> dict[str, Any]:
    return {
        "presets": [
            {"id": pid, "title": p["title"], "subtitle": p["subtitle"], "count": len(p["items"])}
            for pid, p in PRESET_DECKS.items()
        ]
    }


@app.get("/api/lectures")
def api_lectures() -> list[dict[str, Any]]:
    items = []
    for d in sorted(TRAINERS_ROOT.iterdir(), key=lambda x: x.stat().st_mtime, reverse=True):
        if not d.is_dir():
            continue
        deck_file = d / "_build" / "contrast_deck.json"
        html_file = d / "01_Bai_Giang_HTML_4D" / "index.html"
        if deck_file.is_file() and html_file.is_file():
            try:
                deck = json.loads(deck_file.read_text(encoding="utf-8"))
                img_dir = d / "02_Anh_Tuong_Phan_Flow"
                img_cnt = len(list(img_dir.glob("contrast_*.webp"))) if img_dir.is_dir() else 0
                items.append({
                    "slug": d.name,
                    "title": deck.get("title", d.name),
                    "count": len(deck.get("items", [])),
                    "images_rendered": img_cnt,
                    "studio_url": f"/lectures/{d.name}/01_Bai_Giang_HTML_4D/index.html",
                    "hub_url": f"http://127.0.0.1:7892/{d.name}/01_Bai_Giang_HTML_4D/index.html",
                    "folder": str(d),
                })
            except Exception:
                pass
    return items


@app.post("/api/draft")
def api_draft(payload: dict[str, Any]) -> dict[str, Any]:
    topic = str(payload.get("topic") or "").strip()
    preset_id = str(payload.get("preset_id") or "").strip()
    count = int(payload.get("count") or 17)
    raw_notes = str(payload.get("raw_notes") or "").strip()
    use_gemini = bool(payload.get("use_gemini", True))
    deck = generate_contrast_deck(
        topic=topic, preset_id=preset_id, count=count, raw_notes=raw_notes, use_gemini=use_gemini
    )
    return {"ok": True, "deck": deck, "antv_spec": export_antv_infographic_spec(deck)}


@app.post("/api/build-and-render")
def api_build_and_render(payload: dict[str, Any]) -> dict[str, Any]:
    deck = payload.get("deck")
    if not isinstance(deck, dict) or not deck.get("items"):
        raise HTTPException(400, "Thiếu dữ liệu deck các cặp tương phản.")
    flow_style = str(payload.get("flow_style") or "vnexpress_editorial")
    render_flow = bool(payload.get("render_flow", True))
    custom_slug = str(payload.get("slug") or "").strip()
    slug = slugify_vi(custom_slug or deck.get("title") or "bai-giang-tuong-phan")
    if not slug.startswith("ktcs"):
        slug = "ktcs-tuong-phan-" + slug
    out_dir = TRAINERS_ROOT / slug

    out_html = build_lecture_bundle(deck, out_dir, flow_style=flow_style)
    _register_in_catalog(slug, deck)

    job_id = f"job_{int(time.time()*1000)}"
    items = deck["items"]
    with JOBS_LOCK:
        RENDER_JOBS[job_id] = {
            "job_id": job_id,
            "slug": slug,
            "status": "done" if not render_flow else "running",
            "total": len(items),
            "completed": 0,
            "ok_count": 0,
            "results": [],
            "studio_url": f"/lectures/{slug}/01_Bai_Giang_HTML_4D/index.html",
            "hub_url": f"http://127.0.0.1:7892/{slug}/01_Bai_Giang_HTML_4D/index.html",
            "output_html": str(out_html),
        }

    if render_flow:
        def _bg():
            img_dir = out_dir / "02_Anh_Tuong_Phan_Flow"
            def _on_prog(r: dict):
                with JOBS_LOCK:
                    j = RENDER_JOBS[job_id]
                    j["results"].append(r)
                    j["completed"] = len(j["results"])
                    if r.get("status") in ("ok", "cached"):
                        j["ok_count"] += 1
            try:
                render_batch_via_flow(items, img_dir, style_key=flow_style, max_workers=5, on_progress=_on_prog)
                # Rebuild HTML so image_webp paths are injected!
                build_lecture_bundle(deck, out_dir, flow_style=flow_style)
                with JOBS_LOCK:
                    RENDER_JOBS[job_id]["status"] = "done"
            except Exception as exc:
                with JOBS_LOCK:
                    RENDER_JOBS[job_id]["status"] = "error"
                    RENDER_JOBS[job_id]["error"] = str(exc)

        threading.Thread(target=_bg, daemon=True).start()

    return {"ok": True, **RENDER_JOBS[job_id]}


@app.get("/api/jobs/{job_id}")
def api_job_status(job_id: str) -> dict[str, Any]:
    with JOBS_LOCK:
        j = RENDER_JOBS.get(job_id)
        if not j:
            raise HTTPException(404, "Không tìm thấy tiến trình render.")
        return dict(j)


@app.get("/api/edge-tts")
async def api_edge_tts(text: str = "", voice: str = "hoaimy") -> Response:
    if not text.strip():
        raise HTTPException(400, "Thiếu nội dung đọc.")
    data = await _synth_tts(text, voice)
    return Response(content=data, media_type="audio/mpeg")


@app.get("/lectures/{slug}/{asset_path:path}")
def serve_lecture(slug: str, asset_path: str = "01_Bai_Giang_HTML_4D/index.html") -> FileResponse:
    base = (TRAINERS_ROOT / slug).resolve()
    target = (base / (asset_path or "01_Bai_Giang_HTML_4D/index.html")).resolve()
    if (base not in target.parents and target != base) or not target.is_file():
        raise HTTPException(404, "Không tìm thấy tệp bài giảng.")
    return FileResponse(target)


def _register_in_catalog(slug: str, deck: dict[str, Any]) -> None:
    cat_path = TRAINERS_ROOT / "lectures-catalog.json"
    try:
        items = json.loads(cat_path.read_text(encoding="utf-8")) if cat_path.is_file() else []
    except Exception:
        items = []
    entry = {
        "id": slug,
        "title": deck.get("title", slug),
        "date": datetime.now().strftime("%d/%m/%Y"),
        "group": "Tương Phản Thị Giác xAI",
        "slides": len(deck.get("items", [])),
        "path": f"/{slug}/01_Bai_Giang_HTML_4D/index.html",
    }
    items = [it for it in items if it.get("id") != slug]
    items.insert(0, entry)
    cat_path.write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
    try:
        from versions_archive_manager import sync_all_versions_archive
        sync_all_versions_archive()
    except Exception:
        pass


if __name__ == "__main__":
    print(f"KTCS Contrast Studio running at http://127.0.0.1:{PORT}/", flush=True)
    uvicorn.run(app, host="127.0.0.1", port=PORT)

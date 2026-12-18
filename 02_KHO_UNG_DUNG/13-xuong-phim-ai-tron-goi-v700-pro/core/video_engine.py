# -*- coding: utf-8 -*-
"""
KTCS AI FILM STUDIO V700 — Multi-Channel Video Generation Engine
Supports:
  1. Vertex AI `gemini-omni-1.2-flash` with parallel cluster workers, 3-turn seamless extension,
     per-scene reference avatar consistency, smart resume & automatic retry.
  2. Chrome CDP Google Flow Bridge (auto-discovers open debug ports 9222-9230, copies prompts,
     and watches ~/Downloads for newly rendered Flow clips).
"""
import os
import json
import time
import base64
import shutil
import subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed

from config import STUDIO_DIR, get_genai_client, discover_cdp_browsers, find_default_avatar, find_avatar_references


def probe_duration(path: Path) -> float:
    if not path or not path.exists():
        return 0.0
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1",
        str(path),
    ]
    try:
        res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=True)
        return float(res.stdout.strip())
    except Exception:
        return 0.0


def _save_video_from_interaction(inter, output_path: Path) -> bool:
    ov = getattr(inter, "output_video", None)
    if ov and getattr(ov, "data", None):
        data = base64.b64decode(ov.data)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "wb") as f:
            f.write(data)
        return True

    for step in (getattr(inter, "steps", None) or []):
        for item in (getattr(step, "content", None) or []):
            if getattr(item, "type", None) == "video" and getattr(item, "data", None):
                data = base64.b64decode(item.data)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                with open(output_path, "wb") as f:
                    f.write(data)
                return True
    return False


def _load_avatar_refs_b64(avatar_paths: list[Path] | Path | None) -> list[tuple[str, str, str]]:
    if avatar_paths is None:
        return []
    if isinstance(avatar_paths, Path):
        avatar_paths = [avatar_paths]
    out = []
    for p in avatar_paths:
        if p and p.exists():
            ext = p.suffix.lower()
            mime = "image/png" if ext == ".png" else ("image/webp" if ext == ".webp" else "image/jpeg")
            with open(p, "rb") as f:
                b64 = base64.b64encode(f.read()).decode("utf-8")
            out.append((b64, mime, p.name))
    return out


def generate_single_cluster(
    cluster: dict,
    clips_dir: Path,
    aspect_ratio: str = "16:9",
    resolution: str = "720p",
    avatar_refs: list[tuple[str, str, str]] | None = None,
    log_cb=None,
) -> dict:
    """Generate a cluster (up to 3 seamless 10s turns = 30s continuous video) with smart resume."""
    def log(msg):
        if log_cb:
            log_cb(msg)
        else:
            print(msg, flush=True)

    cid = int(cluster["cluster_id"])
    cname = cluster.get("cluster_name", f"Cluster_{cid}")
    scenes = cluster.get("scenes", [])[:3]
    num_turns = len(scenes)
    final_turn_path = clips_dir / f"cluster_{cid:02d}_turn_{num_turns}_{resolution}.mp4"

    # Smart resume across all Omni extension patterns (30s / 20+10 / 10+20 / 10+10+10)
    t1_path = clips_dir / f"cluster_{cid:02d}_turn_1_{resolution}.mp4"
    t2_path = clips_dir / f"cluster_{cid:02d}_turn_2_{resolution}.mp4"
    t3_path = clips_dir / f"cluster_{cid:02d}_turn_3_{resolution}.mp4"
    d1 = probe_duration(t1_path) if t1_path.exists() else 0.0
    d2 = probe_duration(t2_path) if t2_path.exists() else 0.0
    d3 = probe_duration(t3_path) if t3_path.exists() else 0.0
    dur_final = probe_duration(final_turn_path) if final_turn_path.exists() else 0.0

    total_avail = 0.0
    if dur_final >= max(8.0, num_turns * 9.0):
        total_avail = dur_final
    elif num_turns >= 3:
        if d2 >= 18.0 and d3 >= 8.0:
            total_avail = d2 + d3
        elif d1 >= 8.0 and d3 >= 18.0:
            total_avail = d1 + d3
        elif d1 >= 8.0 and d2 >= 8.0 and d3 >= 8.0:
            total_avail = d1 + d2 + d3

    if total_avail >= 25.0 or (num_turns < 3 and dur_final >= max(8.0, num_turns * 9.0)):
        total_avail = total_avail or dur_final
        log(f"[RESUME] Cụm {cid:02d} ({cname}) đã có sẵn video {total_avail:.1f}s -> Bỏ qua tạo lại.")
        return {
            "cluster_id": cid,
            "cluster_name": cname,
            "final_clip": str(final_turn_path),
            "duration_sec": round(total_avail, 2),
            "resumed": True,
            "success": True,
        }

    client = get_genai_client()
    target_model = "gemini-omni-1.2-flash"
    avatar_refs = avatar_refs or []
    prev_interaction_id = None
    last_good_path = None
    turns_meta = []

    for idx, scene in enumerate(scenes, start=1):
        v_prompt = scene.get("visual_prompt", "").strip()
        a_prompt = scene.get("audio_prompt", "").strip()
        use_avatar = bool(scene.get("use_avatar", False)) and bool(avatar_refs)
        custom_ref = scene.get("ref_image")
        custom_ref_b64 = []
        if custom_ref:
            ref_p = Path(custom_ref)
            if not ref_p.is_absolute():
                ref_p = STUDIO_DIR / custom_ref
            custom_ref_b64 = _load_avatar_refs_b64([ref_p])
        dur_sec = int(scene.get("duration_sec", 10))

        full_prompt = (
            f"{v_prompt}\n"
            f"Audio atmosphere: {a_prompt}\n"
            f"Cinematic {aspect_ratio} widescreen film look, natural motion, photorealistic lighting, "
            f"strictly NO text, NO subtitles, NO watermarks, NO logos."
        )
        if use_avatar:
            full_prompt += (
                "\nCRITICAL LIKENESS: Maintain 100% exact facial identity, eye shape, eyebrows, nose bridge, "
                "warm calm smile, short neat black hair, and tailored navy blue suit / crisp white shirt / "
                "light blue diagonal striped tie consistency with the provided reference avatar photos."
            )
            input_content = [
                {"type": "image", "data": b64, "mime_type": mime}
                for (b64, mime, _) in avatar_refs
            ] + [{"type": "text", "text": full_prompt}]
        elif custom_ref_b64:
            full_prompt += (
                "\nCRITICAL SUBJECT LIKENESS: Match the exact appearance, youthful faces, vibrant smiles, "
                "and blue-to-lime gradient marathon jerseys/running attire of the young Vietnamese women "
                "shown in the provided reference photograph."
            )
            input_content = [
                {"type": "image", "data": b64, "mime_type": mime}
                for (b64, mime, _) in custom_ref_b64
            ] + [{"type": "text", "text": full_prompt}]
        else:
            input_content = full_prompt

        resp_format = {
            "type": "video",
            "duration": f"{dur_sec}s",
            "aspect_ratio": aspect_ratio,
            "resolution": resolution,
        }

        clip_path = clips_dir / f"cluster_{cid:02d}_turn_{idx}_{resolution}.mp4"
        ok = False
        last_err = None

        for attempt in range(1, 3):
            t0 = time.time()
            try:
                log(f"[Cụm {cid:02d} | Turn {idx}/{num_turns}] Đang dựng cảnh ({resolution}, {aspect_ratio}, avatar={use_avatar})...")
                kwargs = dict(
                    model=target_model,
                    input=input_content,
                    response_format=resp_format,
                    timeout=360.0,
                )
                if prev_interaction_id is not None and idx > 1:
                    kwargs["previous_interaction_id"] = prev_interaction_id

                inter = client.interactions.create(**kwargs)
                elapsed = time.time() - t0
                saved = _save_video_from_interaction(inter, clip_path)
                if saved:
                    prev_interaction_id = inter.id
                    last_good_path = clip_path
                    clip_dur = probe_duration(clip_path)
                    log(f"[OK] Cụm {cid:02d} Turn {idx}/{num_turns} xong sau {elapsed:.1f}s ({clip_dur:.1f}s) -> {clip_path.name}")
                    turns_meta.append({
                        "turn": idx,
                        "interaction_id": inter.id,
                        "elapsed_sec": round(elapsed, 2),
                        "duration_sec": round(clip_dur, 2),
                        "file": str(clip_path),
                        "success": True,
                    })
                    ok = True
                    break
                else:
                    last_err = "API did not return video bytes"
            except Exception as exc:
                last_err = f"{type(exc).__name__}: {exc}"
                log(f"[WARN] Cụm {cid:02d} Turn {idx} lần {attempt} lỗi: {last_err}")
                time.sleep(4 * attempt)

        if not ok:
            turns_meta.append({"turn": idx, "error": last_err, "success": False})
            # If turn 2 or 3 fails with previous_interaction_id, break cluster gracefully using last good turn
            break

    final_dur = probe_duration(last_good_path) if last_good_path else 0.0
    return {
        "cluster_id": cid,
        "cluster_name": cname,
        "final_clip": str(last_good_path) if last_good_path else None,
        "duration_sec": round(final_dur, 2),
        "turns": turns_meta,
        "success": last_good_path is not None and final_dur > 5.0,
    }


def generate_all_clusters(
    plan: dict,
    project_dir: Path,
    resolution: str = "720p",
    avatar_path: Path | None = None,
    max_workers: int = 4,
    log_cb=None,
) -> dict:
    """Generate all clusters in parallel using ThreadPoolExecutor."""
    clips_dir = project_dir / "clips"
    logs_dir = project_dir / "logs"
    clips_dir.mkdir(parents=True, exist_ok=True)
    logs_dir.mkdir(parents=True, exist_ok=True)

    aspect_ratio = plan.get("aspect_ratio", "16:9")
    if avatar_path is None:
        avatar_paths = find_avatar_references(max_refs=3)
    elif isinstance(avatar_path, list):
        avatar_paths = avatar_path
    else:
        avatar_paths = [avatar_path]
        for extra in find_avatar_references(max_refs=3):
            if extra not in avatar_paths:
                avatar_paths.append(extra)
        avatar_paths = avatar_paths[:3]
    avatar_refs = _load_avatar_refs_b64(avatar_paths)

    clusters = plan.get("clusters", [])
    results = []
    t_start = time.time()

    with ThreadPoolExecutor(max_workers=max(1, min(max_workers, len(clusters)))) as pool:
        future_map = {
            pool.submit(
                generate_single_cluster,
                cl,
                clips_dir,
                aspect_ratio,
                resolution,
                avatar_refs,
                log_cb,
            ): cl["cluster_id"]
            for cl in clusters
        }
        for fut in as_completed(future_map):
            results.append(fut.result())

    results.sort(key=lambda r: r["cluster_id"])
    summary = {
        "project_title": plan.get("project_title", ""),
        "resolution": resolution,
        "aspect_ratio": aspect_ratio,
        "total_elapsed_sec": round(time.time() - t_start, 1),
        "clusters": results,
    }
    meta_path = logs_dir / f"generation_metadata_{resolution}.json"
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    return summary


def pull_flow_downloads_to_project(project_dir: Path, hours: float = 2.0) -> list[Path]:
    """Import newly downloaded Google Flow MP4 clips from ~/Downloads into project/clips_flow/."""
    dl_dir = Path.home() / "Downloads"
    dest_dir = project_dir / "clips_flow"
    dest_dir.mkdir(parents=True, exist_ok=True)
    if not dl_dir.exists():
        return []

    cutoff = time.time() - hours * 3600.0
    imported = []
    for p in sorted(dl_dir.glob("*.mp4"), key=lambda x: x.stat().st_mtime):
        if p.stat().st_mtime >= cutoff and p.stat().st_size > 50_000:
            target = dest_dir / p.name
            if not target.exists():
                shutil.copy2(p, target)
                imported.append(target)
    return imported


def get_cdp_status_report() -> str:
    """Human-readable summary of open Chrome CDP ports & Google Flow tabs."""
    browsers = discover_cdp_browsers()
    if not browsers:
        return "Chưa phát hiện trình duyệt Chrome mở cổng Debug (9222-9230)."
    lines = []
    for b in browsers:
        flow_n = len(b["flow_tabs"])
        gem_n = len(b["gemini_tabs"])
        lines.append(f"• Port {b['port']}: {b['total_tabs']} tab (Google Flow: {flow_n} | Gemini: {gem_n})")
    return "\n".join(lines)

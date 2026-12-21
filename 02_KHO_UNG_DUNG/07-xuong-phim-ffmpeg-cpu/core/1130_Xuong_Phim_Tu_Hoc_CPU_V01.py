# -*- coding: utf-8 -*-
r"""
1130_Xuong_Phim_Tu_Hoc_CPU_V01.py
Xuong Phim Chuyen Dong Tu Hoc CPU-Only (Tach Lop Co Cache) cho Tuan Tu Te - KTCS xAI.

Tinh nang cot loi:
  1. Ket noi Google Flow qua CDP 9230+ thuan DOM/Selector (tu dung neu gap AUTH_REQUIRED),
     kem ho so nhat quan Tuan Tu Te (Avatar_TuanTuTe_Master_V700.jpg + avatar_refs\).
  2. Khi CDP dong, su dung kho clip chuyen dong that da kiem chung tren o C:\ va D:\,
     khoa chong trung MD5 100%, dam bao source_duration >= speech_duration (KHONG -stream_loop -1).
  3. Tang toc FFmpeg CPU-only bang tach lop co cache (bg_layer, audio_layer, sub_layer) trong SQLite.
  4. Long tieng song thoai Edge-TTS (rate='+0%' + FFmpeg atempo) + nhac nen 432Hz diu em,
     chot chuan Quadro M4000: H.264 High@L4.1, yuv420p, CRF 18, maxrate 8M, AAC 48000Hz Stereo 192k, +faststart,
     xuat song song WebM (VP8 + Opus) va Poster cho Phong Chieu.
  5. Ghi bai hoc, thong so ffprobe va thoi gian cache vao 1130_Kho_Tri_Thuc_Tu_Hoc_V01.db,
     dong thoi dong bo shortcut theo ngay sang Video_Da_Xuat_O_D\20261130\.
"""
from __future__ import annotations

import argparse
import asyncio
import importlib.util
import json
import os
import subprocess
import time
import urllib.request
from datetime import datetime
from pathlib import Path
from typing import Any

import edge_tts

# Nap module loi 1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01
_CORE_PATH = Path(__file__).resolve().parent / "1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01.py"
_SPEC = importlib.util.spec_from_file_location("ktcs_core_1130", _CORE_PATH)
assert _SPEC and _SPEC.loader
core = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(core)

TODAY_STR = "20261130"
OUT_DIR = core.D_VIDEO_OUT / TODAY_STR / "Video_Ngan" / "KTCSxAI"
SYNC_SCRIPT = core.ANTIGRAVITY_ROOT / "_Scripts" / "20261125_Dong_Bo_Shortcut_Video_Dai_V01.py"
CDP_PORTS = [9230, 9231, 9232, 9233, 9235, 9236, 9226, 9222]

OUT_BASENAME = f"{TODAY_STR}_KTCSxAI_He_Sinh_Thai_Tu_Hanh_TuanTuTe_V01"
OUT_MP4 = OUT_DIR / f"{OUT_BASENAME}.mp4"
OUT_WEBM = OUT_DIR / f"{OUT_BASENAME}.webm"
OUT_POSTER = OUT_DIR / f"{OUT_BASENAME}_poster.jpg"

# 5 phan canh chuyen dong that doc lap (MD5 rieng biet, 0% lap clip, cham tam ly 38-58 tuoi)
SCENE_PLAN: list[dict[str, Any]] = [
    {
        "scene_id": 1,
        "pillar": "Than - Khoi dau Vrace",
        "voice": "vi-VN-HoaiMyNeural",
        "atempo": 1.12,
        "clip": core.D_VIDEO_OUT / "20261123" / "Video_Ngan" / "Phim_Studio" / "cluster_01_turn_1_720p.mp4",
        "subtitle": "Từ mỏi mệt tuổi trung niên, ta chọn nhịp bước sáng sớm Vrace.",
        "tts": "Từ mỏi mệt tuổi trung niên, ta chọn nhịp bước sáng sớm Vây rây.",
    },
    {
        "scene_id": 2,
        "pillar": "Tam - An nhien ben bi",
        "voice": "vi-VN-NamMinhNeural",
        "atempo": 1.08,
        "clip": core.BASE_DIR / "xuong_phim_tu_dong" / "flow_clips_1126" / "flow_9226_vrace_runners.mp4",
        "subtitle": "Bước chân bền bỉ khỏe Thân, chuyển lo âu sang an Tâm nhẹ lòng.",
        "tts": "Bước chân bền bỉ khỏe Thân, chuyển lo âu sang an Tâm nhẹ lòng.",
    },
    {
        "scene_id": 3,
        "pillar": "Tuan Tu Te & KTCSxAI",
        "voice": "vi-VN-HoaiMyNeural",
        "atempo": 1.12,
        "clip": core.BASE_DIR / "xuong_phim_tu_dong" / "flow_clips_1126" / "flow_9230_tuantute_studio.mp4",
        "subtitle": "Tuấn Tử Tế đồng hành cùng KTCSxAI, mở lối công nghệ giản đơn.",
        "tts": "Tuấn Tử Tế đồng hành cùng Kiến Tạo Cuộc Sống ích ây ai, mở lối công nghệ giản đơn.",
    },
    {
        "scene_id": 4,
        "pillar": "Tri - Lam chu AI nhan than",
        "voice": "vi-VN-NamMinhNeural",
        "atempo": 1.08,
        "clip": core.D_VIDEO_OUT / "20261123" / "Video_Ngan" / "Phim_Studio" / "cluster_02_turn_1_720p.mp4",
        "subtitle": "Từ e ngại máy móc sang làm chủ AI sáng Trí, nhàn thân mỗi ngày.",
        "tts": "Từ e ngại máy móc sang làm chủ ây ai sáng Trí, nhàn thân mỗi ngày.",
    },
    {
        "scene_id": 5,
        "pillar": "Di san nhieu the he",
        "voice": "vi-VN-HoaiMyNeural",
        "atempo": 1.12,
        "clip": core.BASE_DIR / "xuong_phim_tu_dong" / "flow_clips_1126" / "flow_9235_garden_ai.mp4",
        "subtitle": "Khỏe mạnh, hạnh phúc, giàu có bền lâu, gieo di sản cho mai sau.",
        "tts": "Khỏe mạnh, hạnh phúc, giàu có bền lâu, gieo di sản cho mai sau.",
    },
]


def probe_media(path: Path) -> dict[str, Any]:
    """Kiem tra chi tiet luong hinh, am thanh, do phan giai va thoi luong bang ffprobe."""
    cmd = [
        str(core.FFPROBE_EXE),
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    info = json.loads(proc.stdout or "{}")
    fmt = info.get("format", {})
    streams = info.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), {})
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), {})
    return {
        "exists": path.exists(),
        "size_bytes": path.stat().st_size if path.exists() else 0,
        "duration": round(float(fmt.get("duration", 0) or 0), 3),
        "video_codec": v_stream.get("codec_name", ""),
        "video_profile": v_stream.get("profile", ""),
        "pix_fmt": v_stream.get("pix_fmt", ""),
        "width": int(v_stream.get("width", 0) or 0),
        "height": int(v_stream.get("height", 0) or 0),
        "audio_codec": a_stream.get("codec_name", ""),
        "sample_rate": int(a_stream.get("sample_rate", 0) or 0),
        "channels": int(a_stream.get("channels", 0) or 0),
    }


def probe_google_flow_cdp(ports: list[int] | None = None) -> dict[str, Any]:
    """Do tim cong Chrome CDP 9230+ da mo Google Flow va dung an toan neu gap dang nhap."""
    target_ports = ports or CDP_PORTS
    found_tabs: list[dict[str, Any]] = []
    auth_blocked = False
    for port in target_ports:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json", timeout=0.6) as resp:
                tabs = json.loads(resp.read().decode("utf-8", errors="ignore"))
                for t in tabs:
                    url = (t.get("url") or "").lower()
                    title = (t.get("title") or "").lower()
                    if ("accounts.google.com" in url and "rotatecookiespage" not in url) or "sign in" in title or "đăng nhập" in title:
                        auth_blocked = True
                    if ("flow.google.com" in url or "labs.google" in url) and "rotatecookiespage" not in url:
                        found_tabs.append({"port": port, "title": t.get("title"), "url": t.get("url")})
        except Exception:
            continue

    avatar_refs = []
    if core.AVATAR_REFS_DIR.exists():
        avatar_refs = [str(p) for p in sorted(core.AVATAR_REFS_DIR.glob("*")) if p.is_file()][:6]

    return {
        "cdp_flow_ready": len(found_tabs) > 0 and not auth_blocked,
        "auth_required": auth_blocked,
        "flow_tabs": found_tabs,
        "avatar_master": str(core.AVATAR_MASTER),
        "avatar_master_exists": core.AVATAR_MASTER.exists(),
        "avatar_refs_count": len(avatar_refs),
        "mode": "live_flow_cdp" if (found_tabs and not auth_blocked) else "verified_motion_clips_fallback",
    }


async def _synth_edge_tts(text: str, voice: str, raw_mp3: Path) -> None:
    comm = edge_tts.Communicate(text=text, voice=voice, rate="+0%")
    await comm.save(str(raw_mp3))


def prepare_audio_layer(scene: dict[str, Any], audio_cache_dir: Path, stopper: core.EmergencyStopController) -> tuple[Path, float, bool]:
    """Tao lop am thanh thoai chuan 48kHz Stereo co cache theo MD5 noi dung."""
    stopper.raise_if_stopped()
    tts_clean = core.to_tts_speech(scene["tts"])
    check = core.validate_ktcs_copy(scene["subtitle"])
    if not check["ok"]:
        raise ValueError(f"Noi dung canh {scene['scene_id']} khong dat chuan: {check['issues']}")

    key_raw = f"{scene['voice']}|{scene['atempo']}|{tts_clean}".encode("utf-8")
    import hashlib
    key = hashlib.md5(key_raw).hexdigest()[:16]
    wav_path = audio_cache_dir / f"aud_s{scene['scene_id']}_{key}.wav"

    if wav_path.exists() and wav_path.stat().st_size > 8000:
        dur = probe_media(wav_path)["duration"]
        return wav_path, dur, True

    raw_mp3 = audio_cache_dir / f"raw_s{scene['scene_id']}_{key}.mp3"
    asyncio.run(_synth_edge_tts(tts_clean, scene["voice"], raw_mp3))

    atempo = float(scene.get("atempo", 1.1))
    cmd = [
        str(core.FFMPEG_EXE),
        "-y",
        "-i",
        str(raw_mp3),
        "-af",
        f"atempo={atempo},apad=pad_dur=0.45,aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo",
        "-ar",
        "48000",
        "-ac",
        "2",
        "-c:a",
        "pcm_s16le",
        str(wav_path),
    ]
    subprocess.run(cmd, capture_output=True, check=True)
    dur = probe_media(wav_path)["duration"]
    return wav_path, dur, False


def prepare_bg_layer(
    scene: dict[str, Any],
    target_dur: float,
    bg_cache_dir: Path,
    threads: int,
    stopper: core.EmergencyStopController,
) -> tuple[Path, str, bool]:
    """Chuan hoa lop nen video 1280x720 24fps yuv420p co cache SQLite, khong bao gio lap clip."""
    stopper.raise_if_stopped()
    clip_path: Path = scene["clip"]
    if not clip_path.exists():
        raise FileNotFoundError(f"Khong tim thay clip chuyen dong that: {clip_path}")

    src_info = probe_media(clip_path)
    if src_info["duration"] < target_dur:
        raise ValueError(
            f"Clip {clip_path.name} dai {src_info['duration']}s < thoai {target_dur}s (cam -stream_loop -1)."
        )

    src_md5 = core.compute_md5(clip_path)
    cache_key = f"bg_s{scene['scene_id']}_{src_md5[:12]}_{target_dur:.2f}_720p24"
    out_seg = bg_cache_dir / f"{cache_key}.mp4"

    if out_seg.exists() and out_seg.stat().st_size > 30000:
        with core.get_conn() as conn:
            conn.execute(
                "UPDATE ffmpeg_layer_cache SET hits = hits + 1, last_used_at = ? WHERE cache_key = ?",
                (datetime.now().isoformat(timespec="seconds"), cache_key),
            )
            conn.commit()
        return out_seg, src_md5, True

    vf = (
        "scale=1280:720:force_original_aspect_ratio=decrease,"
        "pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,fps=24,format=yuv420p"
    )
    cmd = [
        str(core.FFMPEG_EXE),
        "-y",
        "-i",
        str(clip_path),
        "-t",
        f"{target_dur:.3f}",
        "-an",
        "-vf",
        vf,
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "16",
        "-threads",
        str(threads),
        str(out_seg),
    ]
    subprocess.run(cmd, capture_output=True, check=True)

    now = datetime.now().isoformat(timespec="seconds")
    with core.get_conn() as conn:
        conn.execute(
            """
            INSERT INTO ffmpeg_layer_cache
                (cache_key, layer_type, source_path, source_md5, output_path, duration_sec, size_bytes, hits, created_at, last_used_at)
            VALUES (?, 'bg_layer', ?, ?, ?, ?, ?, 1, ?, ?)
            ON CONFLICT(cache_key) DO UPDATE SET
                output_path=excluded.output_path,
                duration_sec=excluded.duration_sec,
                size_bytes=excluded.size_bytes,
                last_used_at=excluded.last_used_at
            """,
            (cache_key, str(clip_path), src_md5, str(out_seg), target_dur, out_seg.stat().st_size, now, now),
        )
        conn.commit()
    return out_seg, src_md5, False


def _ass_time(sec: float) -> str:
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        cs = 99
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_sub_layer(timeline: list[dict[str, Any]], sub_path: Path) -> Path:
    """Tao tep phu de ASS UTF-8 co chu to ro 54px (1280x720), mau Vang Kem Am #FFF3D6."""
    header = "\n".join(
        [
            "[Script Info]",
            "Title: KTCS xAI Tuan Tu Te 1130",
            "ScriptType: v4.00+",
            "PlayResX: 1280",
            "PlayResY: 720",
            "WrapStyle: 2",
            "ScaledBorderAndShadow: yes",
            "",
            "[V4+ Styles]",
            "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
            "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
            "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
            "Style: HeroTitle,Segoe UI,40,&H0082E0FF,&H000000FF,&H00121824,&HA0000000,-1,0,0,0,100,100,0.4,0,1,3,2,7,48,48,26,1",
            "Style: CinemaSub,Segoe UI,50,&H00D6F3FF,&H000000FF,&H00121824,&HA0000000,-1,0,0,0,100,100,0.2,0,1,3.5,2,2,54,54,36,1",
            "",
            "[Events]",
            "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        ]
    )
    events: list[str] = []
    # Tieu de dau phim khoa tu mo coi
    hero = core.lock_orphan_words("KTCSxAI • Tuấn Tử Tế • Thân Tâm Trí")
    events.append(f"Dialogue: 1,{_ass_time(0.2)},{_ass_time(4.2)},HeroTitle,,0,0,0,,{hero}")

    for item in timeline:
        st = _ass_time(item["start"] + 0.08)
        ed = _ass_time(max(item["start"] + 0.4, item["end"] - 0.10))
        sub_txt = core.lock_orphan_words(item["subtitle"])
        # Ngat 2 dong nhip nhang neu dai > 42 ky tu
        if len(sub_txt) > 42 and "," in sub_txt:
            sub_txt = sub_txt.replace(",", ",\\N", 1)
        events.append(f"Dialogue: 0,{st},{ed},CinemaSub,,0,0,0,,{sub_txt}")

    sub_path.write_text(header + "\n" + "\n".join(events) + "\n", encoding="utf-8")
    return sub_path


def render_film(verify_cache_note: str = "production") -> dict[str, Any]:
    """Chay quy trinh dung phim 3 lop co cache CPU-only va xuat MP4 + WebM + Poster."""
    t0 = time.perf_counter()
    core.init_db()
    stopper = core.EmergencyStopController()
    stopper.raise_if_stopped()

    hw = core.audit_system_cpu_display()
    threads = int(hw["recommended_ffmpeg_threads"])
    flow_status = probe_google_flow_cdp()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    bg_cache_dir = core.CACHE_DIR / "bg_layer"
    aud_cache_dir = core.CACHE_DIR / "audio_layer"
    sub_cache_dir = core.CACHE_DIR / "sub_layer"
    for d in (bg_cache_dir, aud_cache_dir, sub_cache_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Lop 2: Am thanh tung canh (de biet thoi luong chinh xac tung canh)
    timeline: list[dict[str, Any]] = []
    audio_hits = 0
    bg_hits = 0
    seen_md5: set[str] = set()
    cur_t = 0.0

    for sc in SCENE_PLAN:
        wav_path, dur, aud_cached = prepare_audio_layer(sc, aud_cache_dir, stopper)
        if aud_cached:
            audio_hits += 1
        bg_seg, src_md5, bg_cached = prepare_bg_layer(sc, dur, bg_cache_dir, threads, stopper)
        if bg_cached:
            bg_hits += 1
        if src_md5 in seen_md5:
            raise RuntimeError(f"Phat hien trung MD5 clip nguon o canh {sc['scene_id']}: {src_md5}")
        seen_md5.add(src_md5)

        timeline.append(
            {
                "scene_id": sc["scene_id"],
                "pillar": sc["pillar"],
                "start": round(cur_t, 3),
                "end": round(cur_t + dur, 3),
                "duration": dur,
                "wav": wav_path,
                "bg_seg": bg_seg,
                "src_md5": src_md5,
                "subtitle": sc["subtitle"],
            }
        )
        cur_t += dur

    total_dur = round(cur_t, 3)

    # Ghep Lop 1 (bg concat) va Lop 2 (audio concat + 432Hz gentle pad + 48000Hz fltp asetnsamples=1024)
    bg_list = sub_cache_dir / "bg_concat.txt"
    bg_list.write_text(
        "\n".join(f"file '{it['bg_seg'].as_posix()}'" for it in timeline) + "\n",
        encoding="utf-8",
    )
    bg_merged = sub_cache_dir / "bg_merged.mp4"
    subprocess.run(
        [str(core.FFMPEG_EXE), "-y", "-f", "concat", "-safe", "0", "-i", str(bg_list), "-c", "copy", str(bg_merged)],
        capture_output=True,
        check=True,
    )

    aud_list = sub_cache_dir / "aud_concat.txt"
    aud_list.write_text(
        "\n".join(f"file '{it['wav'].as_posix()}'" for it in timeline) + "\n",
        encoding="utf-8",
    )
    voice_merged = sub_cache_dir / "voice_merged.wav"
    subprocess.run(
        [str(core.FFMPEG_EXE), "-y", "-f", "concat", "-safe", "0", "-i", str(aud_list), "-c", "copy", str(voice_merged)],
        capture_output=True,
        check=True,
    )

    # Hoa tron nhac nen 432Hz am ap rat nhe va chot chuan 48000Hz Stereo
    audio_final = sub_cache_dir / "audio_final_48k.wav"
    subprocess.run(
        [
            str(core.FFMPEG_EXE),
            "-y",
            "-i",
            str(voice_merged),
            "-f",
            "lavfi",
            "-i",
            f"sine=frequency=432:sample_rate=48000:duration={total_dur:.3f}",
            "-filter_complex",
            "[1:a]lowpass=f=700,volume=0.025[bgm];[0:a][bgm]amix=inputs=2:duration=first:dropout_transition=0,"
            "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-c:a",
            "pcm_s16le",
            str(audio_final),
        ],
        capture_output=True,
        check=True,
    )

    # Lop 3: Phu de ASS
    sub_ass = build_sub_layer(timeline, sub_cache_dir / "subtitles.ass")

    stopper.raise_if_stopped()

    # Xuat MP4 chuan pho quat Quadro M4000 (chong tran 0x800705AA, chay cwd=sub_cache_dir de filter ass an toan 100%)
    vf_final = f"ass={sub_ass.name},fade=t=in:st=0:d=0.6,fade=t=out:st={max(0.0, total_dur - 1.0):.2f}:d=1.0"
    subprocess.run(
        [
            str(core.FFMPEG_EXE),
            "-y",
            "-i",
            str(bg_merged),
            "-i",
            str(audio_final),
            "-vf",
            vf_final,
            "-af",
            "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetnsamples=n=1024:p=0",
            "-c:v",
            "libx264",
            "-profile:v",
            "high",
            "-level:v",
            "4.1",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "18",
            "-maxrate",
            "8M",
            "-bufsize",
            "16M",
            "-preset",
            "medium",
            "-threads",
            str(threads),
            "-c:a",
            "aac",
            "-b:a",
            "192k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-shortest",
            "-movflags",
            "+faststart",
            str(OUT_MP4),
        ],
        cwd=str(sub_cache_dir),
        capture_output=True,
        check=True,
    )

    # Xuat WebM song song (VP8 + Opus) cho trinh duyet Phong Chieu
    subprocess.run(
        [
            str(core.FFMPEG_EXE),
            "-y",
            "-i",
            str(bg_merged),
            "-i",
            str(audio_final),
            "-vf",
            vf_final,
            "-c:v",
            "libvpx",
            "-b:v",
            "2M",
            "-crf",
            "24",
            "-deadline",
            "realtime",
            "-cpu-used",
            "4",
            "-threads",
            str(threads),
            "-c:a",
            "libopus",
            "-b:a",
            "128k",
            "-ar",
            "48000",
            "-ac",
            "2",
            "-shortest",
            str(OUT_WEBM),
        ],
        cwd=str(sub_cache_dir),
        capture_output=True,
        check=True,
    )

    # Trich poster frame giua phim (tranh khung den)
    subprocess.run(
        [
            str(core.FFMPEG_EXE),
            "-y",
            "-ss",
            f"{min(3.0, total_dur * 0.4):.2f}",
            "-i",
            str(OUT_MP4),
            "-frames:v",
            "1",
            "-q:v",
            "2",
            str(OUT_POSTER),
        ],
        capture_output=True,
        check=True,
    )

    # Dong bo shortcut theo ngay sang C:\ (Video_Da_Xuat_O_D\20261130\)
    sync_ok = False
    if SYNC_SCRIPT.exists():
        r_sync = subprocess.run(
            [r"C:\Program Files\Python312\python.exe", str(SYNC_SCRIPT), "--sync-all"],
            capture_output=True,
            text=True,
            check=False,
        )
        sync_ok = r_sync.returncode == 0

    mp4_probe = probe_media(OUT_MP4)
    webm_probe = probe_media(OUT_WEBM)
    elapsed = round(time.perf_counter() - t0, 2)

    # Tu hoc ghi bai hoc vao SQLite
    core.record_lesson(
        category="film_render_telemetry",
        title=f"Render {OUT_BASENAME} ({verify_cache_note})",
        lesson=(
            f"Render {len(timeline)} canh doc lap ({len(seen_md5)} MD5 rieng biet) trong {elapsed}s "
            f"(bg_cache_hits={bg_hits}, audio_cache_hits={audio_hits}); MP4 {mp4_probe['width']}x{mp4_probe['height']} "
            f"{mp4_probe['video_codec']} {mp4_probe['audio_codec']}@{mp4_probe['sample_rate']}Hz, {mp4_probe['size_bytes']} bytes."
        ),
        source="1130_Xuong_Phim_Tu_Hoc_CPU_V01",
        priority=9,
    )
    core.log_budget_usage(
        tier="tier1_2_local",
        provider="ffmpeg_cpu_only+edge_tts",
        reason=f"render_film:{OUT_BASENAME}",
        estimated_usd=0.0,
        cloud_300_unlocked=False,
    )

    return {
        "ok": (
            mp4_probe["exists"]
            and mp4_probe["video_codec"] == "h264"
            and mp4_probe["sample_rate"] == 48000
            and webm_probe["exists"]
            and len(seen_md5) == len(SCENE_PLAN)
        ),
        "elapsed_sec": elapsed,
        "flow_cdp": flow_status,
        "scenes_count": len(timeline),
        "unique_source_md5_count": len(seen_md5),
        "bg_cache_hits": bg_hits,
        "audio_cache_hits": audio_hits,
        "out_mp4": str(OUT_MP4),
        "out_webm": str(OUT_WEBM),
        "out_poster": str(OUT_POSTER),
        "mp4_probe": mp4_probe,
        "webm_probe": webm_probe,
        "shortcut_synced": sync_ok,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="KTCS xAI Self-Learning CPU-Only Film Factory V01")
    parser.add_argument("--render", action="store_true", help="Dung phim chuyen dong 5 canh + cache SQLite")
    parser.add_argument("--verify-cache", action="store_true", help="Danh dau lan chay kiem chung tang toc cache")
    parser.add_argument("--probe-cdp", action="store_true", help="Chi quet Google Flow CDP 9230+")
    args = parser.parse_args()

    if args.probe_cdp:
        print(json.dumps(probe_google_flow_cdp(), ensure_ascii=False, indent=2))
        return 0
    if args.render:
        note = "cache_hit_run" if args.verify_cache else "first_render"
        res = render_film(verify_cache_note=note)
        print(json.dumps(res, ensure_ascii=False, indent=2))
        return 0 if res["ok"] else 1

    print(json.dumps({"ok": True, "flow_cdp": probe_google_flow_cdp(), "out_mp4": str(OUT_MP4)}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

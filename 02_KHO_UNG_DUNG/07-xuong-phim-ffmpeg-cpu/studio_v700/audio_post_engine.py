# -*- coding: utf-8 -*-
"""
KTCS AI FILM STUDIO V700 — Vietnamese Voiceover, Emotional Soundtrack & Cinema Mastering Engine
Features:
  - Dual-voice / Multi-tone Vietnamese narration via Edge-TTS (vi-VN-NamMinhNeural & vi-VN-HoaiMyNeural)
    with real Microphone .wav override per scene.
  - Lush stereo multi-act emotional cinematic BGM synthesizer (warm orchestral pads, piano arpeggios,
    gentle chimes, dynamic emotional crescendo matching each act's mood) or custom user BGM.
  - Exact audio-video pacing sync (gentle setpts adjustment so Vietnamese narration never clips or rushes).
  - Automatic audio ducking (BGM dips smoothly underneath narration, rises during breathing pauses).
  - Cinema-grade Vietnamese .ass subtitles + Opening Title Card + Act Headers + Closing Legacy Card.
  - Smooth xfade dissolve transitions between acts -> crisp 16:9 / 9:16 H.264 MP4 with faststart.
"""
import os
import math
import wave
import json
import struct
import asyncio
import subprocess
from pathlib import Path
import edge_tts

from video_engine import probe_duration
from config import SUBTITLE_COLOR_PRESETS, DEFAULT_SUBTITLE_SCALE_PCT, DEFAULT_SUBTITLE_COLOR_KEY


# Musical chord progressions (Hz) mapped to psychological act moods
MOOD_CHORDS = {
    "contemplative": [(220.00, 261.63, 329.63, 392.00), (174.61, 220.00, 261.63, 329.63)],  # Am7 -> Fmaj7
    "warm":          [(261.63, 329.63, 392.00, 493.88), (196.00, 246.94, 293.66, 392.00)],  # Cmaj7 -> G
    "empathetic":    [(174.61, 220.00, 261.63, 349.23), (220.00, 261.63, 329.63, 440.00)],  # F -> Am
    "energetic":     [(293.66, 369.99, 440.00, 587.33), (246.94, 293.66, 369.99, 493.88)],  # D -> Bm
    "heartfelt":     [(196.00, 246.94, 293.66, 392.00), (220.00, 261.63, 329.63, 440.00)],  # G -> Am
    "joyful":        [(261.63, 329.63, 392.00, 523.25), (293.66, 369.99, 440.00, 587.33)],  # C -> D
    "triumphant":    [(261.63, 329.63, 392.00, 523.25), (329.63, 392.00, 493.88, 659.25)],  # C -> Em/G soaring
}


def synthesize_cinematic_bgm(out_wav: Path, total_duration: float, act_moods: list[tuple[float, float, str]], sr: int = 24000):
    """
    Generate a lush stereo inspirational cinematic soundtrack (warm string pads + gentle acoustic piano arpeggio
    + subtle harmonic shimmer) that evolves dynamically with each act's psychological mood.
    """
    n_samples = int(math.ceil(total_duration * sr))
    two_pi = 2.0 * math.pi
    buf = bytearray()

    def get_mood_at(t: float) -> tuple[str, float]:
        for start_t, end_t, mood in act_moods:
            if start_t <= t < end_t:
                progress = (t - start_t) / max(0.1, end_t - start_t)
                return mood, progress
        return "triumphant", 1.0

    # Pre-render in blocks for clean performance
    for i in range(n_samples):
        t = i / sr
        mood, prog = get_mood_at(t)
        chords = MOOD_CHORDS.get(mood, MOOD_CHORDS["warm"])
        bar_len = 6.0
        chord = chords[int(t / bar_len) % len(chords)]
        bar_phase = (t % bar_len) / bar_len

        # Warm breathing pad envelope
        pad_env = 0.65 + 0.35 * math.sin(math.pi * bar_phase)
        # Dynamic emotional build across the entire film (softer opening -> richer finale)
        global_arc = 0.72 + 0.28 * min(1.0, t / max(1.0, total_duration * 0.85))
        # Master fade-in (2.5s) and fade-out (4.0s)
        master_env = min(1.0, t / 2.5, max(0.0, (total_duration - t) / 4.0))

        # Deep warm bass root (one octave below)
        bass = 0.26 * math.sin(two_pi * (chord[0] * 0.5) * t)

        # Stereo detuned string pad
        pad_l = (
            0.22 * math.sin(two_pi * chord[0] * t)
            + 0.17 * math.sin(two_pi * chord[1] * 1.0015 * t)
            + 0.14 * math.sin(two_pi * chord[2] * 0.9985 * t)
            + 0.10 * math.sin(two_pi * chord[3] * t)
        ) * pad_env

        pad_r = (
            0.22 * math.sin(two_pi * chord[0] * 0.999 * t)
            + 0.17 * math.sin(two_pi * chord[1] * 0.9985 * t)
            + 0.14 * math.sin(two_pi * chord[2] * 1.0015 * t)
            + 0.10 * math.sin(two_pi * chord[3] * 1.001 * t)
        ) * pad_env

        # Gentle piano-like arpeggio note every 1.5s
        arp_step = 1.5
        arp_idx = int(t / arp_step) % 4
        arp_local = t % arp_step
        arp_env = math.exp(-arp_local * 2.6) * (1.0 - math.exp(-arp_local * 45.0))
        arp_freq = chord[arp_idx] * 2.0
        arp = (0.16 * math.sin(two_pi * arp_freq * t) + 0.05 * math.sin(two_pi * arp_freq * 2.0 * t)) * arp_env

        left = (bass + pad_l + arp * 0.85) * global_arc * master_env
        right = (bass + pad_r + arp * 1.15) * global_arc * master_env

        l_i16 = int(max(-32767, min(32767, left * 12500)))
        r_i16 = int(max(-32767, min(32767, right * 12500)))
        buf += struct.pack("<hh", l_i16, r_i16)

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(buf))
    return out_wav


def normalize_vietnamese_tts_text(text: str) -> str:
    """
    Enforce KTCSxAI supreme pronunciation rules for EVERY video and Vietnamese narration:
    - 'KTCS' MUST ALWAYS be read as 'Kiến Tạo Cuộc Sống'.
    - 'xAI' MUST ALWAYS be read separately as 'ích, ây ai' (never 'xai').
    - 'KTCSxAI' -> 'Kiến Tạo Cuộc Sống ích, ây ai'.
    - Standalone 'AI' -> 'ây ai'.
    """
    import re
    t = text.replace("—", ", ").replace("–", ", ").replace(":", ", ").strip()
    t = re.sub(r"Kiến\s*Tạo\s*Cuộc\s*Sống\s*x\s*AI", "Kiến Tạo Cuộc Sống ích, ây ai", t, flags=re.I)
    t = re.sub(r"\bKTCS\s*x\s*AI\b", "Kiến Tạo Cuộc Sống ích, ây ai", t, flags=re.I)
    t = re.sub(r"\bKTCS\b", "Kiến Tạo Cuộc Sống", t, flags=re.I)
    t = re.sub(r"\bx\s*AI\b", "ích, ây ai", t, flags=re.I)
    t = re.sub(r"\bAI\b", "ây ai", t)
    return t


async def _tts_one(text: str, voice: str, rate: str, pitch: str, out_mp3: Path):
    """Synthesize pure Vietnamese Edge-TTS speech via unified engine (never silently poisons with slow gTTS)."""
    from ktcs_unified_tts import synth_pure_edge_tts_bytes, is_slow_gtts_mp3

    data = await synth_pure_edge_tts_bytes(text=text, voice=voice, rate=rate, max_attempts=8)
    out_mp3.write_bytes(data)
    if is_slow_gtts_mp3(out_mp3):
        raise RuntimeError(f"Unexpected slow gTTS output for {out_mp3.name}")


def generate_voiceovers_for_plan(plan: dict, project_dir: Path, mic_overrides: dict | None = None, log_cb=None) -> dict:
    """
    Generate studio-clean Vietnamese voiceover MP3s for every scene in the plan.
    Returns mapping {(cluster_id, scene_index): {"path": Path, "duration": float}}.
    """
    def log(msg):
        if log_cb:
            log_cb(msg)
        else:
            print(msg, flush=True)

    audio_dir = project_dir / "audio"
    audio_dir.mkdir(parents=True, exist_ok=True)
    mic_overrides = mic_overrides or {}
    voice_map = {}

    async def _run_all():
        for cl in plan.get("clusters", []):
            cid = int(cl["cluster_id"])
            for sc in cl.get("scenes", []):
                sidx = int(sc["scene_index"])
                key = (cid, sidx)
                override_path = mic_overrides.get(f"{cid}_{sidx}")
                if override_path and Path(override_path).exists():
                    out_p = Path(override_path)
                    dur = probe_duration(out_p)
                    voice_map[key] = {"path": out_p, "duration": dur}
                    log(f"[MIC] Cụm {cid:02d} Cảnh {sidx}: dùng bản thu thật ({dur:.2f}s)")
                    continue

                out_mp3 = audio_dir / f"vo_c{cid:02d}_s{sidx:02d}.mp3"
                text = (sc.get("voiceover_vi") or "").strip()
                voice = sc.get("voice_id", "vi-VN-NamMinhNeural")
                rate = sc.get("voice_rate", "-6%")
                pitch = sc.get("voice_pitch", "+0Hz")
                if text:
                    from ktcs_unified_tts import is_slow_gtts_mp3
                    if out_mp3.exists() and probe_duration(out_mp3) > 1.0 and not is_slow_gtts_mp3(out_mp3):
                        dur = probe_duration(out_mp3)
                        voice_map[key] = {"path": out_mp3, "duration": dur}
                        log(f"[RESUME TTS] Cụm {cid:02d} Cảnh {sidx}: {dur:.2f}s")
                    else:
                        if out_mp3.exists() and is_slow_gtts_mp3(out_mp3):
                            log(f"[HEAL TTS] Thay thế bản gTTS chậm ở Cụm {cid:02d} Cảnh {sidx} bằng Edge-TTS chuẩn")
                            out_mp3.unlink(missing_ok=True)
                        await _tts_one(text, voice, rate, pitch, out_mp3)
                        dur = probe_duration(out_mp3)
                        voice_map[key] = {"path": out_mp3, "duration": dur}
                        log(f"[TTS] Cụm {cid:02d} Cảnh {sidx} ({voice}): {dur:.2f}s")
                        await asyncio.sleep(0.8)
                else:
                    voice_map[key] = {"path": None, "duration": 0.0}

    asyncio.run(_run_all())
    return voice_map


def _fmt_ass_time(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        cs = 0
        s += 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_cinema_ass(
    plan: dict,
    timeline_events: list[dict],
    total_duration: float,
    ass_path: Path,
    subtitle_scale_pct: int = DEFAULT_SUBTITLE_SCALE_PCT,
    subtitle_color_key: str = DEFAULT_SUBTITLE_COLOR_KEY,
):
    """Build crisp, cinema-safe Vietnamese .ass subtitle file for 16:9 (1280x720) or 9:16 (1080x1920).
    Defaults to 200% ultra-legible U40-U60 size and signature Warm Cream (Kem Ấm) color.
    """
    aspect = plan.get("aspect_ratio", "16:9")
    scale_mul = max(0.8, min(2.5, float(subtitle_scale_pct) / 100.0))
    color_cfg = SUBTITLE_COLOR_PRESETS.get(subtitle_color_key, SUBTITLE_COLOR_PRESETS["kem_am"])
    sub_primary = color_cfg["ass_primary"]
    sub_outline = color_cfg["ass_outline"]

    if aspect == "9:16":
        res_x, res_y = 1080, 1920
        title_sz, act_sz = 58, 42
        sub_sz = int(round(38 * scale_mul))  # 76px at 200% on 1080x1920
        margin_v, margin_h = 310, 60
    else:
        res_x, res_y = 1280, 720
        title_sz, act_sz = 50, 30
        sub_sz = int(round(28 * scale_mul))  # 56px at 200% on 1280x720 (true 2x size, clean 2-line wrap)
        margin_v, margin_h = 34, 60

    outline_w = round(2.2 + 0.9 * scale_mul, 1)
    shadow_d = round(1.5 + 0.6 * scale_mul, 1)

    header = f"""[Script Info]
Title: {plan.get('project_title', 'KTCSxAI Film')}
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
PlayResX: {res_x}
PlayResY: {res_y}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HeroTitle,Segoe UI,{title_sz},{sub_primary},&H000000FF,{sub_outline},&HA0000000,-1,0,0,0,100,100,1.2,0,1,3.5,2.2,5,{margin_h},{margin_h},40,1
Style: ActHeader,Segoe UI,{act_sz},{sub_primary},&H000000FF,{sub_outline},&H90000000,-1,0,0,0,100,100,0.8,0,1,2.4,1.4,7,48,48,28,1
Style: CinemaSub,Segoe UI,{sub_sz},{sub_primary},&H000000FF,{sub_outline},&HA6000000,-1,0,0,0,100,100,0.3,0,1,{outline_w},{shadow_d},2,{margin_h},{margin_h},{margin_v},1
Style: ClosingCard,Segoe UI,{title_sz - 8},{sub_primary},&H000000FF,{sub_outline},&HA8000000,-1,0,0,0,100,100,0.8,0,1,3.4,2.0,2,{margin_h},{margin_h},44,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = []

    # Opening Hero Title (0.4s -> 4.6s)
    title = plan.get("project_title", "NGƯỜI CẦM LÁI ÁNH SÁNG")
    tagline = plan.get("subtitle_tagline", "Kiến Tạo Cuộc Sống xAI • 9 Chuyên Cơ Cùng Cất Cánh")
    lines.append(
        f"Dialogue: 2,0:00:00.40,0:00:04.60,HeroTitle,,0,0,0,,"
        f"{{\\fad(500,600)}}{title}\\N{{\\fs{max(24, title_sz - 20)}\\c&H00F2F2F2&\\b0}}{tagline}"
    )

    def _wrap_for_large_sub(text: str, max_chars: int = 38) -> str:
        """Balance long Vietnamese lines cleanly into 2 harmonious lines when subtitle size is 200%."""
        t = text.strip()
        if "\\N" in t or len(t) <= max_chars:
            return t
        words = t.split()
        if len(words) < 5:
            return t
        mid_char = len(t) // 2
        best_i = len(words) // 2
        best_diff = 999
        cur = 0
        for i in range(1, len(words)):
            cur += len(words[i - 1]) + (1 if i > 1 else 0)
            diff = abs(cur - mid_char)
            if diff < best_diff:
                best_diff = diff
                best_i = i
        return " ".join(words[:best_i]) + "\\N" + " ".join(words[best_i:])

    max_line_chars = 36 if scale_mul >= 1.7 else 52

    # Act Headers & Scene Subtitles
    for ev in timeline_events:
        if ev["kind"] == "act":
            t0 = _fmt_ass_time(ev["start"])
            t1 = _fmt_ass_time(ev["end"])
            lines.append(f"Dialogue: 1,{t0},{t1},ActHeader,,0,0,0,,{{\\fad(400,450)}}{ev['text']}")
        elif ev["kind"] == "sub":
            t0 = _fmt_ass_time(ev["start"])
            t1 = _fmt_ass_time(ev["end"])
            wrapped = _wrap_for_large_sub(ev["text"], max_chars=max_line_chars)
            lines.append(f"Dialogue: 0,{t0},{t1},CinemaSub,,0,0,0,,{{\\fad(160,160)}}{wrapped}")

    # Closing Legacy Message (last 5.5s)
    closing = plan.get("closing_message", "KIẾN TẠO CUỘC SỐNG xAI\\NHẹn gặp các Cơ Trưởng & Cơ Phó mỗi 2 tuần • Thứ Hai 19h30")
    c_start = _fmt_ass_time(max(0.0, total_duration - 5.5))
    c_end = _fmt_ass_time(max(0.5, total_duration - 0.3))
    lines.append(
        f"Dialogue: 2,{c_start},{c_end},ClosingCard,,0,0,0,,{{\\fad(600,600)}}{closing}"
    )

    ass_path.parent.mkdir(parents=True, exist_ok=True)
    with open(ass_path, "w", encoding="utf-8") as f:
        f.write(header + "\n".join(lines) + "\n")
    return ass_path


def master_cinema_film(
    plan: dict,
    project_dir: Path,
    resolution: str = "720p",
    custom_bgm_path: Path | None = None,
    mic_overrides: dict | None = None,
    subtitle_scale_pct: int = DEFAULT_SUBTITLE_SCALE_PCT,
    subtitle_color_key: str = DEFAULT_SUBTITLE_COLOR_KEY,
    log_cb=None,
) -> Path:
    """
    Full automated cinema mastering pipeline:
      1. Generate Vietnamese voiceovers for all scenes.
      2. Prepare & time-align every cluster video clip to its combined Vietnamese narration + natural pauses.
      3. Concatenate video clusters with smooth crossfades (xfade) & normalize to 1280x720 (or 1920x1080) 30fps.
      4. Build master voiceover track (exact timestamps), synthesize/load multi-act BGM, mix with auto-ducking + subtle clip ambient audio.
      5. Burn cinema Vietnamese subtitles & titles -> final MP4 ready for Zoom / Cinema playback!
    """
    def log(msg):
        if log_cb:
            log_cb(msg)
        else:
            print(msg, flush=True)

    clips_dir = project_dir / "clips"
    work_dir = project_dir / "work"
    out_dir = project_dir / "output"
    work_dir.mkdir(parents=True, exist_ok=True)
    out_dir.mkdir(parents=True, exist_ok=True)

    aspect = plan.get("aspect_ratio", "16:9")
    if aspect == "9:16":
        target_w, target_h = (1080, 1920) if resolution == "1080p" else (720, 1280)
    else:
        target_w, target_h = (1920, 1080) if resolution == "1080p" else (1280, 720)

    log("=== BƯỚC 1/5: TẠO GIỌNG ĐỌC TIẾNG VIỆT TRUYỀN CẢM ===")
    voice_map = generate_voiceovers_for_plan(plan, project_dir, mic_overrides=mic_overrides, log_cb=log)

    log("=== BƯỚC 2/5: ĐỒNG BỘ NHỊP HÌNH ẢNH & LỜI BÌNH CHO TỪNG HỒI ===")
    clusters = plan.get("clusters", [])
    prepared_clusters = []
    timeline_events = []
    act_moods = []
    voice_placements = []  # (global_start_sec, mp3_path)

    xfade_sec = 0.65
    current_global_t = 0.0

    for idx_c, cl in enumerate(clusters):
        cid = int(cl["cluster_id"])
        scenes = cl.get("scenes", [])
        num_turns = len(scenes)

        # Find best available cluster video clip across all Omni extension patterns (30s / 20+10 / 10+20 / 10+10+10)
        src_clip = None
        t1 = clips_dir / f"cluster_{cid:02d}_turn_1_{resolution}.mp4"
        t2 = clips_dir / f"cluster_{cid:02d}_turn_2_{resolution}.mp4"
        t3 = clips_dir / f"cluster_{cid:02d}_turn_3_{resolution}.mp4"
        d1 = probe_duration(t1) if t1.exists() else 0.0
        d2 = probe_duration(t2) if t2.exists() else 0.0
        d3 = probe_duration(t3) if t3.exists() else 0.0

        concat_parts = None
        if num_turns >= 3:
            if d3 >= 25.0:
                src_clip = t3
            elif d2 >= 18.0 and d3 >= 8.0:
                concat_parts = [t2, t3]
            elif d1 >= 8.0 and d3 >= 18.0:
                concat_parts = [t1, t3]
            elif d1 >= 8.0 and d2 >= 8.0 and d3 >= 8.0:
                concat_parts = [t1, t2, t3]

        if concat_parts:
            merged_turn = work_dir / f"concat_c{cid:02d}_{resolution}.mp4"
            concat_txt = work_dir / f"concat_c{cid:02d}_{resolution}.txt"
            with open(concat_txt, "w", encoding="utf-8") as cf:
                for cp in concat_parts:
                    cf.write(f"file '{str(cp).replace(chr(92), '/')}'\n")
            subprocess.run(
                ["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(merged_turn)],
                stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True
            )
            concat_txt.unlink(missing_ok=True)
            src_clip = merged_turn
        elif src_clip is None:
            for t_try in range(num_turns, 0, -1):
                cand = clips_dir / f"cluster_{cid:02d}_turn_{t_try}_{resolution}.mp4"
                if cand.exists() and probe_duration(cand) > 3.0:
                    src_clip = cand
                    break
        if src_clip is None:
            raise FileNotFoundError(f"Không tìm thấy clip video cho Cụm {cid:02d} ({resolution}) trong {clips_dir}")

        raw_dur = probe_duration(src_clip)

        # Compute narration layout inside this cluster
        lead_in = 2.6 if idx_c == 0 else 1.2
        inter_gap = 1.05
        tail_out = 4.8 if idx_c == len(clusters) - 1 else 1.1

        local_t = lead_in
        scene_slots = []
        for sc in scenes:
            sidx = int(sc["scene_index"])
            vinfo = voice_map.get((cid, sidx), {"path": None, "duration": 0.0})
            vdur = vinfo["duration"] if vinfo["duration"] > 0 else 8.5
            scene_slots.append((sc, vinfo["path"], local_t, vdur))
            local_t += vdur + inter_gap

        needed_dur = local_t - inter_gap + tail_out
        # Keep video duration >= raw_dur*0.85 and smoothly stretch if needed so narration always fits comfortably
        target_dur = max(raw_dur, needed_dur)
        pts_factor = target_dur / max(1.0, raw_dur)

        # Normalize clip to exact resolution, 30fps, stereo 48kHz audio, gentle speed fit
        norm_clip = work_dir / f"norm_cluster_{cid:02d}.mp4"
        vf = (
            f"setpts={pts_factor:.5f}*PTS,"
            f"scale={target_w}:{target_h}:force_original_aspect_ratio=increase,"
            f"crop={target_w}:{target_h},fps=30,format=yuv420p"
        )
        # Handle original clip audio safely (atempo between 0.5 and 2.0)
        atempo = max(0.5, min(2.0, 1.0 / pts_factor))
        cmd_norm = [
            "ffmpeg", "-y", "-i", str(src_clip),
            "-vf", vf,
            "-af", f"atempo={atempo:.5f},aresample=48000,volume=0.16",
            "-t", f"{target_dur:.3f}",
            "-c:v", "libx264", "-preset", "fast", "-crf", "19",
            "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000",
            str(norm_clip),
        ]
        res_n = subprocess.run(cmd_norm, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        if res_n.returncode != 0:
            # Fallback if clip has no audio stream
            cmd_norm_noa = [
                "ffmpeg", "-y", "-i", str(src_clip),
                "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                "-map", "0:v:0", "-map", "1:a:0",
                "-vf", vf,
                "-t", f"{target_dur:.3f}",
                "-c:v", "libx264", "-preset", "fast", "-crf", "19",
                "-c:a", "aac", "-b:a", "192k",
                str(norm_clip),
            ]
            subprocess.run(cmd_norm_noa, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

        actual_dur = probe_duration(norm_clip)
        prepared_clusters.append((norm_clip, actual_dur))

        # Record global timeline timestamps for act header, subtitles, voiceovers, and mood
        act_start = current_global_t
        act_end = current_global_t + actual_dur
        act_moods.append((act_start, act_end, cl.get("mood", "warm")))

        act_title = cl.get("act_title", "").strip()
        if act_title:
            hdr_start = act_start + (4.9 if idx_c == 0 else 0.7)
            hdr_end = min(act_end - 0.8, hdr_start + 5.0)
            timeline_events.append({"kind": "act", "start": hdr_start, "end": hdr_end, "text": act_title})

        for sc, vpath, l_start, vdur in scene_slots:
            g_start = act_start + l_start
            if vpath:
                voice_placements.append((g_start, vpath))
            sub_lines = sc.get("subtitle_lines") or []
            if not sub_lines and sc.get("voiceover_vi"):
                # Auto-split Vietnamese text into 2 balanced subtitle lines
                words = sc["voiceover_vi"].split()
                mid = len(words) // 2
                sub_lines = [" ".join(words[:mid]), " ".join(words[mid:])]
            if sub_lines:
                seg_dur = vdur / len(sub_lines)
                for j, stxt in enumerate(sub_lines):
                    timeline_events.append({
                        "kind": "sub",
                        "start": g_start + j * seg_dur,
                        "end": g_start + (j + 1) * seg_dur - 0.06,
                        "text": stxt.strip(),
                    })

        log(f"[SYNC] Hồi {cid:02d}: clip gốc {raw_dur:.1f}s -> chuẩn hóa {actual_dur:.1f}s (từ {act_start:.1f}s đến {act_end:.1f}s)")
        current_global_t += actual_dur - (xfade_sec if idx_c < len(clusters) - 1 else 0.0)

    total_video_dur = current_global_t
    log(f"=== BƯỚC 3/5: GHÉP CHUYỂN CẢNH ĐIỆN ẢNH XFADE (TỔNG {total_video_dur:.1f}s = {total_video_dur/60:.2f} PHÚT) ===")

    merged_video = work_dir / "merged_xfade.mp4"
    if len(prepared_clusters) == 1:
        merged_video = prepared_clusters[0][0]
    else:
        inputs = []
        for p, _ in prepared_clusters:
            inputs += ["-i", str(p)]

        v_chains = []
        a_chains = []
        offset = prepared_clusters[0][1] - xfade_sec
        prev_v = "[0:v]"
        prev_a = "[0:a]"
        for i in range(1, len(prepared_clusters)):
            out_v = f"[v{i}]" if i < len(prepared_clusters) - 1 else "[vout]"
            out_a = f"[a{i}]" if i < len(prepared_clusters) - 1 else "[aout]"
            v_chains.append(f"{prev_v}[{i}:v]xfade=transition=fade:duration={xfade_sec:.2f}:offset={offset:.3f}{out_v}")
            a_chains.append(f"{prev_a}[{i}:a]acrossfade=d={xfade_sec:.2f}{out_a}")
            prev_v = out_v
            prev_a = out_a
            offset += prepared_clusters[i][1] - xfade_sec

        filter_complex = ";".join(v_chains + a_chains)
        cmd_xfade = [
            "ffmpeg", "-y", *inputs,
            "-filter_complex", filter_complex,
            "-map", "[vout]", "-map", "[aout]",
            "-c:v", "libx264", "-preset", "fast", "-crf", "18",
            "-c:a", "aac", "-b:a", "192k",
            str(merged_video),
        ]
        subprocess.run(cmd_xfade, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

    total_video_dur = probe_duration(merged_video)

    log("=== BƯỚC 4/5: HÒA ÂM GIỌNG VIỆT + NHẠC NỀN CẢM XÚC + AUTO-DUCKING ===")
    # 4a. Build master narration track aligned to exact millisecond timestamps
    vo_master = work_dir / "master_voiceover.wav"
    vo_inputs = ["-f", "lavfi", "-t", f"{total_video_dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
    vo_filters = []
    mix_labels = ["[0:a]"]
    for idx_v, (start_s, vpath) in enumerate(voice_placements, start=1):
        vo_inputs += ["-i", str(vpath)]
        delay_ms = int(round(start_s * 1000))
        vo_filters.append(
            f"[{idx_v}:a]aresample=48000,aformat=channel_layouts=stereo,"
            f"adelay={delay_ms}|{delay_ms},volume=1.35[vo{idx_v}]"
        )
        mix_labels.append(f"[vo{idx_v}]")

    vo_fc = ";".join(vo_filters) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:duration=first:dropout_transition=0:normalize=0[vomaster]"
    cmd_vo = [
        "ffmpeg", "-y", *vo_inputs,
        "-filter_complex", vo_fc,
        "-map", "[vomaster]",
        "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2",
        str(vo_master),
    ]
    subprocess.run(cmd_vo, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

    # 4b. Synthesize or use custom BGM
    if custom_bgm_path and custom_bgm_path.exists():
        bgm_file = custom_bgm_path
        log(f"[BGM] Sử dụng nhạc nền tùy chọn: {bgm_file.name}")
    else:
        bgm_file = work_dir / "cinematic_emotional_bgm.wav"
        log("[BGM] Đang tổng hợp nhạc nền giao hưởng 7 hồi cảm xúc...")
        synthesize_cinematic_bgm(bgm_file, total_video_dur + 2.0, act_moods)

    # 4c. Mix Voiceover + Auto-Ducked BGM + Original Clip Ambient Audio
    final_audio = work_dir / "master_cinema_mix.m4a"
    mix_fc = (
        "[0:a]aresample=48000,volume=0.85[amb];"
        "[1:a]aresample=48000,asplit=2[vo_main][vo_sc];"
        f"[2:a]aresample=48000,aloop=loop=-1:size=2e+09,atrim=0:{total_video_dur:.3f},volume=0.34[bgm_raw];"
        "[bgm_raw][vo_sc]sidechaincompress=threshold=0.02:ratio=5:attack=120:release=650[bgm_duck];"
        "[vo_main][bgm_duck][amb]amix=inputs=3:duration=first:normalize=0,"
        f"afade=t=out:st={max(0.0, total_video_dur - 3.0):.2f}:d=3.0,"
        "loudnorm=I=-15:TP=-1.5:LRA=11[finala]"
    )
    cmd_mix = [
        "ffmpeg", "-y",
        "-i", str(merged_video),
        "-i", str(vo_master),
        "-i", str(bgm_file),
        "-filter_complex", mix_fc,
        "-map", "[finala]",
        "-c:a", "aac", "-b:a", "224k",
        str(final_audio),
    ]
    subprocess.run(cmd_mix, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

    log(f"=== BƯỚC 5/5: GHI PHỤ ĐỀ ĐIỆN ẢNH TIẾNG VIỆT ({subtitle_scale_pct}% • {subtitle_color_key}) & XUẤT PHIM HOÀN CHỈNH ===")
    ass_path = out_dir / f"subtitles_{resolution}.ass"
    build_cinema_ass(
        plan,
        timeline_events,
        total_video_dur,
        ass_path,
        subtitle_scale_pct=subtitle_scale_pct,
        subtitle_color_key=subtitle_color_key,
    )

    safe_slug = "".join(c if c.isalnum() or c in ("_", "-") else "_" for c in plan.get("project_title", "KTCS_Film"))[:45].strip("_")
    final_mp4 = out_dir / f"{safe_slug}_{resolution}_FINAL.mp4"

    escaped_ass = str(ass_path).replace("\\", "/").replace(":", "\\:")
    vf_final = (
        f"ass='{escaped_ass}',"
        f"fade=t=in:st=0:d=0.9,"
        f"fade=t=out:st={max(0.0, total_video_dur - 1.6):.2f}:d=1.6"
    )
    cmd_final = [
        "ffmpeg", "-y",
        "-i", str(merged_video),
        "-i", str(final_audio),
        "-map", "0:v:0", "-map", "1:a:0",
        "-vf", vf_final,
        "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "copy",
        "-movflags", "+faststart",
        str(final_mp4),
    ]
    subprocess.run(cmd_final, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
    log(f"[SUCCESS] ĐÃ XUẤT BẢN PHIM HOÀN CHỈNH: {final_mp4} ({probe_duration(final_mp4):.1f}s | {final_mp4.stat().st_size/(1024*1024):.2f} MB)")
    return final_mp4

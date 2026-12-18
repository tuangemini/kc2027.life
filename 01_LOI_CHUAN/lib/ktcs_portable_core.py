#!/usr/bin/env python3
# -*- coding: utf-8 -*-
r"""
ktcs_portable_core.py
Thu vien dung chung chuan hoa cho he sinh thai KTCS xAI - Diamond xAI 2027:
  - Phim dung khan cap Ctrl + Shift + Q
  - Duong dan dong Portable (Windows CPU-only, khong le thuoc o C:\ co dinh)
  - Cau hinh FFmpeg CPU-only chuan H.264 High@L4.1 + AAC 48kHz Stereo
  - Khoa tu mo coi tieng Viet (\u00a0) & loc ky hieu suy luan tho
"""

from __future__ import annotations

import ctypes
import os
import re
import threading
import time
from pathlib import Path

STOP_EVENT = threading.Event()


def _hotkey_loop() -> None:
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
                print("\n[DUNG KHAN CAP] Ctrl + Shift + Q — Dung tac vu an toan ngay lap tuc!", flush=True)
                os._exit(130)
            time.sleep(0.08)
    except Exception:
        return


def start_hotkey_listener() -> None:
    """Bat luong theo doi to hop phim dung khan cap Ctrl + Shift + Q."""
    t = threading.Thread(target=_hotkey_loop, daemon=True, name="KTCSCtrlShiftQ")
    t.start()


def get_ktcs_paths(caller_file: str | Path | None = None) -> dict[str, Path]:
    """Tra ve bo duong dan dong chay muot tren moi may Windows."""
    here = Path(caller_file).resolve().parent if caller_file else Path(__file__).resolve().parent
    repo_root = Path(os.environ.get("KTCS_BASE_DIR", str(here)))
    for parent in [here] + list(here.parents):
        if (parent / "01_LOI_CHUAN").exists() and (parent / "02_KHO_UNG_DUNG").exists():
            repo_root = parent
            break

    default_video = Path(r"D:\Video") if Path(r"D:\Video").exists() else (Path.home() / "Videos" / "KTCS_Video")
    video_root = Path(os.environ.get("KTCS_VIDEO_DIR", str(default_video)))
    secret_root = Path(os.environ.get("KTCS_SECRET_DIR", str(repo_root.parent / "KTCS_BI_MAT_CA_NHAN")))

    return {
        "repo_root": repo_root,
        "core_dir": repo_root / "01_LOI_CHUAN",
        "apps_dir": repo_root / "02_KHO_UNG_DUNG",
        "my_lab_dir": repo_root / "03_SANG_TAO_CUA_TOI",
        "video_root": video_root,
        "secret_root": secret_root,
    }


def enforce_cpu_only_env() -> dict[str, str]:
    """Ep moi truong chay CPU-only an toan cho may tinh khong co GPU roi NVIDIA."""
    os.environ.setdefault("OLLAMA_LLM_LIBRARY", "cpu")
    os.environ.setdefault("OLLAMA_VULKAN", "false")
    os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
    return {
        "OLLAMA_LLM_LIBRARY": os.environ["OLLAMA_LLM_LIBRARY"],
        "OLLAMA_VULKAN": os.environ["OLLAMA_VULKAN"],
        "CUDA_VISIBLE_DEVICES": os.environ["CUDA_VISIBLE_DEVICES"],
    }


def build_ffmpeg_cpu_cmd(
    input_video: str | Path,
    output_video: str | Path,
    input_audio: str | Path | None = None,
    crf: int = 18,
) -> list[str]:
    """Sinh lenh FFmpeg CPU-only chuan tuong thich cao: H.264 High@L4.1 + AAC 48kHz Stereo."""
    cmd = ["ffmpeg", "-y", "-i", str(input_video)]
    if input_audio is not None:
        cmd.extend(["-i", str(input_audio)])
    cmd.extend([
        "-c:v", "libx264",
        "-profile:v", "high",
        "-level", "4.1",
        "-pix_fmt", "yuv420p",
        "-crf", str(crf),
        "-maxrate", "8M",
        "-bufsize", "16M",
        "-preset", "medium",
        "-af", "aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetnsamples=n=1024:p=0",
        "-c:a", "aac",
        "-ar", "48000",
        "-ac", "2",
        "-b:a", "192k",
        "-movflags", "+faststart",
        "-shortest",
        str(output_video),
    ])
    return cmd


def lock_vietnamese_orphans(text: str, use_html_entity: bool = False) -> str:
    """Khoa 2 tu cuoi cua dong tieng Viet bang khoang trang khong ngat de tranh rot tu mo coi."""
    cleaned = " ".join((text or "").strip().split())
    words = cleaned.split(" ")
    if len(words) < 4:
        return cleaned
    joiner = "&nbsp;" if use_html_entity else "\u00a0"
    return " ".join(words[:-2]) + " " + words[-2] + joiner + words[-1]


def clean_speech_text(text: str) -> str:
    """Lam sach van ban truoc khi doc TTS de khong bao gio doc ten dau suy luan tho."""
    s = text or ""
    s = s.replace("==>", " chuyển sang ").replace("-->", " chuyển sang ").replace("->", " sang ")
    s = re.sub(r"[<>•●▪▸▹★☆]+", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return s

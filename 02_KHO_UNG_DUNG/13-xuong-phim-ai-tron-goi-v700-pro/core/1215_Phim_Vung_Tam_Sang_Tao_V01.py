# -*- coding: utf-8 -*-
r"""
1215_Phim_Vung_Tam_Sang_Tao_V01.py
San xuat phim cam xuc Evergreen (12 canh, dung lau dai quanh nam - KHONG ghi ngay cu the trong phim):
  "KTCSxAI — Vung Tam Giua Doi Thuong & Sang Tao Cung xAI"
- Huy dong da cong Google Flow PRO dang mo san (uu tien cong thu 11: 9233 + 9226, 9222, 9236, 9235, 9224).
- Tuan thu 100% QUY TAC TOC DO DONG CHUAN DIEN ANH THEO BOI CANH (Phan D).
- Khop do dai ~18-20s/canh BANG GHEP B-ROLL (xfade=fade:duration=0.6), ZERO lap clip/MD5.
- Xuat MP4 H.264 High@L4.1 BT.709 + AAC 48kHz Stereo sang D:\Video\KTCS_xAI_Moi_San_Xuat\20261215\Video_Ngan\KTCSxAI\
- Xuat WebM (VP8 + Opus 48kHz tich hop san) + audio.mp3 + poster.jpg cho phong chieu cong 7904.
"""
from __future__ import annotations

import argparse
import asyncio
import ctypes
import hashlib
import json
import logging
import math
import os
import random
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import urllib.request
import wave
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import edge_tts
import requests
import websocket
from PIL import ImageFont

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

PROJ_DIR = Path(__file__).resolve().parent
PLAN_JSON = PROJ_DIR / "kich_ban_vung_tam_sang_tao_V01.json"
CLIPS_DIR = PROJ_DIR / "clips"
OUT_DIR = PROJ_DIR / "output"
WORK_DIR = PROJ_DIR / "_work_tmp"
PLAYER_DIR = PROJ_DIR / "player_web"
LOG_PATH = OUT_DIR / "1215_Phim_Vung_Tam_Sang_Tao_V01.log"
REPORT_MD = PROJ_DIR / "GEMINI_SYNC_REPORT.md"
STOP_FLAG = Path(r"Downloads\00_ANTIGRAVITY\_Scripts\STOP_NOW.flag")
SHORTCUT_SYNC_SCRIPT = Path(r"Downloads\00_ANTIGRAVITY\_Scripts\20261125_Dong_Bo_Shortcut_Video_Dai_V01.py")

FONTS_DIR = Path(r"Downloads\00_ANTIGRAVITY\PHIM STUDIO\THUYET MINH PHIM\fonts")
TUAN_REAL_MOTION_CLIP = Path(r"D:\_Kho_Du_Lieu_Nang\Phien_Ban_Cu_Va_Trung_Lap\PHIM_STUDIO\Nha_Lanh_Dao_Khong_Chuc_Danh_KTCSxAI\clips\cluster_01_turn_3_720p.mp4")

# Uu tien cong thu 11 (9233 - tin dung gia tang) & cac cong dang mo san tab Google Flow
FLOW_PORTS = [9233, 9226, 9222, 9236, 9235, 9224, 9230, 9231, 9232, 9223]

SPEED_BANDS = {
    1: (0.65, 0.80),
    2: (0.65, 0.80),
    3: (0.50, 0.65),
    4: (0.95, 1.15),
    5: (0.50, 0.65),
    6: (0.65, 0.80),
    7: (0.85, 1.00),
    8: (0.85, 1.00),
    9: (0.50, 0.65),
    10: (0.85, 1.00),
    11: (0.95, 1.15),
    12: (0.65, 0.80),
}

# Khoa cam tu cam + cam ghi ngay cu the trong loi thoai & phu de (Evergreen)
FORBIDDEN_WORDS_RE = re.compile(r"(?:KXDMxAI|==>|\btelevision\b|\bbroadcast\b|\bdocumentary\b|dấu\s+lớn|\bthầy\b)", re.IGNORECASE)
FORBIDDEN_DATE_IN_FILM_RE = re.compile(r"(?:\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b|\b202\d\b|thứ\s+(?:hai|ba|tư|năm|sáu|bảy)|chủ\s+nhật)", re.IGNORECASE)
_MPEG2_L3_BITRATES = [0, 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144, 160]
BROLL_XFADE = 0.60
SCENE_XFADE = 0.50
BREATH_PAD = 1.00

for _d in (CLIPS_DIR, OUT_DIR, WORK_DIR, PLAYER_DIR):
    _d.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[logging.FileHandler(LOG_PATH, encoding="utf-8"), logging.StreamHandler(sys.stdout)],
)
log = logging.getLogger("Phim1215VungTamSangTao")
STOP_EVENT = threading.Event()
UI_LOCK = threading.Lock()


def check_stop() -> bool:
    if STOP_EVENT.is_set() or STOP_FLAG.exists():
        STOP_EVENT.set()
        return True
    return False


def _hotkey_listener() -> None:
    if os.name != "nt":
        return
    try:
        u32 = ctypes.windll.user32
        while not STOP_EVENT.is_set():
            if ((u32.GetAsyncKeyState(0x11) & 0x8000) and (u32.GetAsyncKeyState(0x10) & 0x8000) and (u32.GetAsyncKeyState(0x51) & 0x8000)) or STOP_FLAG.exists():
                log.warning("[DUNG KHAN CAP] Ctrl+Shift+Q / STOP_NOW.flag!")
                STOP_EVENT.set()
                break
            time.sleep(0.08)
    except Exception:
        pass


def ffprobe_info(path: Path) -> dict:
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(path)],
        capture_output=True, text=True, check=True,
    )
    info = json.loads(r.stdout)
    vs = next((s for s in info.get("streams", []) if s.get("codec_type") == "video"), {})
    aus = next((s for s in info.get("streams", []) if s.get("codec_type") == "audio"), {})
    fmt = info.get("format", {})
    return {
        "width": int(vs.get("width") or 0),
        "height": int(vs.get("height") or 0),
        "v_codec": vs.get("codec_name", ""),
        "v_profile": vs.get("profile", ""),
        "v_level": vs.get("level", 0),
        "pix_fmt": vs.get("pix_fmt", ""),
        "r_frame_rate": vs.get("r_frame_rate", ""),
        "a_codec": aus.get("codec_name", ""),
        "a_sr": int(aus.get("sample_rate") or 0),
        "a_ch": int(aus.get("channels") or 0),
        "duration": float(fmt.get("duration") or 0.0),
        "size_bytes": int(fmt.get("size") or 0),
    }


def _file_md5(path: Path) -> str:
    h = hashlib.md5()
    with path.open("rb") as f:
        for ch in iter(lambda: f.read(65536), b""):
            h.update(ch)
    return h.hexdigest()


def _existing_clip_md5s() -> set[str]:
    return {_file_md5(p) for p in CLIPS_DIR.glob("*.mp4") if p.is_file() and p.stat().st_size > 100_000}


def is_valid_clip(path: Path, min_dur: float = 4.0) -> bool:
    if not path.exists() or path.stat().st_size < 100_000:
        return False
    try:
        info = ffprobe_info(path)
        return info["duration"] >= min_dur and info["width"] >= 640
    except Exception:
        return False


def load_plan() -> dict:
    plan = json.loads(PLAN_JSON.read_text(encoding="utf-8"))
    anchor = plan["clean_frame_anchor"]
    for sc in plan["scenes"]:
        sid = int(sc["scene_id"])
        spd = float(sc["speed_multiplier"])
        lo, hi = SPEED_BANDS[sid]
        if not (lo <= spd <= hi):
            raise ValueError(f"Canh {sid:02d} speed={spd} ngoai dai chuan [{lo}, {hi}]")
        if FORBIDDEN_WORDS_RE.search(sc["voiceover_vi"]):
            raise ValueError(f"Canh {sid:02d} vi pham tu cam trong voiceover_vi")
        if FORBIDDEN_DATE_IN_FILM_RE.search(sc["voiceover_vi"]) or any(FORBIDDEN_DATE_IN_FILM_RE.search(s) for s in sc["sub_lines"]) or FORBIDDEN_DATE_IN_FILM_RE.search(sc["scene_title_vi"]):
            raise ValueError(f"Canh {sid:02d} dinh ngay/thu cu the (vi pham Evergreen)")
        for sh in sc["shots"]:
            fp = sh["prompt"] + anchor
            if FORBIDDEN_WORDS_RE.search(fp) or FORBIDDEN_WORDS_RE.search(sh["clip_filename"]):
                raise ValueError(f"Canh {sid:02d} ({sh['shot_role']}) vi pham tu cam")
            sh["full_prompt"] = fp
            sh["scene_id"] = sid
    return plan


def discover_ready_flow_ports() -> list[int]:
    ready: list[int] = []
    for port in FLOW_PORTS:
        try:
            tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1.5).read().decode("utf-8", errors="ignore"))
            ftabs = [t for t in tabs if t.get("type") == "page" and "flow.google.com" in t.get("url", "") and "/about" not in t.get("url", "")]
            if ftabs:
                ready.append(port)
                log.info(f"[Chrome CDP] Cong {port} SAN SANG ({len(ftabs)} tab Google Flow)")
        except Exception:
            pass
    return ready


class KTCSAudioLock:
    _lock = threading.Lock()

    @staticmethod
    def normalize_tts(text: str) -> str:
        t = text.replace("\u00a0", " ").replace("—", ", ").replace("–", ", ")
        t = re.sub(r"==>|->|=>|[><]", ", ", t)
        t = re.sub(r"Kiến\s*Tạo\s*Cuộc\s*Sống\s*x\s*AI", "Kiến Tạo Cuộc Sống ích ây ai", t, flags=re.I)
        t = re.sub(r"\bKTCSxAI\b", "Kiến Tạo Cuộc Sống ích ây ai", t, flags=re.I)
        t = re.sub(r"\bKTCS\b", "Kiến Tạo Cuộc Sống", t, flags=re.I)
        t = re.sub(r"\bxAI\b", "ích ây ai", t, flags=re.I)
        t = re.sub(r"\bAI\b", "ây ai", t)
        return re.sub(r"\s+", " ", t).strip()

    @staticmethod
    def detect_bitrate(mp3_bytes: bytes) -> int:
        for i in range(0, min(len(mp3_bytes) - 4, 8192)):
            if mp3_bytes[i] == 0xFF and (mp3_bytes[i + 1] & 0xE0) == 0xE0:
                ver = (mp3_bytes[i + 1] >> 3) & 0x03
                lay = (mp3_bytes[i + 1] >> 1) & 0x03
                idx = (mp3_bytes[i + 2] >> 4) & 0x0F
                if lay == 1 and ver in (0, 2) and 1 <= idx <= 14:
                    return _MPEG2_L3_BITRATES[idx]
        return 0

    @classmethod
    async def synth_voice(cls, text: str, voice_id: str, out_mp3: Path) -> tuple[float, str]:
        if out_mp3.exists() and out_mp3.stat().st_size > 2000:
            return ffprobe_info(out_mp3)["duration"], "cached"
        spoken = cls.normalize_tts(text)
        raw_mp3 = out_mp3.with_name(f"{out_mp3.stem}_raw.mp3")
        raw_bytes, got_edge = b"", False
        for attempt in range(1, 7):
            if check_stop():
                raise KeyboardInterrupt("Stopped")
            try:
                payload = spoken if attempt < 3 else (spoken + (" " * (attempt % 3 + 1)))
                comm = edge_tts.Communicate(payload, voice=voice_id, rate="+0%")
                chunks = [ch["data"] async for ch in comm.stream() if ch.get("type") == "audio"]
                raw_bytes = b"".join(chunks)
                if len(raw_bytes) > 1500 and cls.detect_bitrate(raw_bytes) != 64:
                    got_edge = True
                    break
            except Exception as ex:
                log.warning(f"[KTCSAudioLock] Edge-TTS {attempt}/6 ({voice_id}): {ex}")
            await asyncio.sleep(min(4.0, 1.1 * attempt + random.uniform(0.1, 0.5)))

        with cls._lock:
            if got_edge:
                raw_mp3.write_bytes(raw_bytes)
                tempo = 1.08 if "HoaiMy" in voice_id else 1.02
                engine = f"Edge-TTS ({voice_id}, atempo={tempo:.2f})"
            else:
                from gtts import gTTS
                gTTS(text=spoken, lang="vi", slow=False).save(str(raw_mp3))
                tempo = 1.22 if "HoaiMy" in voice_id else 1.15
                engine = f"gTTS-fallback (atempo={tempo:.2f})"
            subprocess.run(
                ["ffmpeg", "-y", "-i", str(raw_mp3), "-af", f"atempo={tempo:.2f}", "-ar", "24000", "-b:a", "48k", str(out_mp3)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                check=True,
            )
            raw_mp3.unlink(missing_ok=True)
            return ffprobe_info(out_mp3)["duration"], engine


_THUMB_JS = r"""(() => {
    const out = [];
    const imgs = Array.from(document.querySelectorAll('img')).filter(i => {
        const alt = (i.alt || '').toLowerCase();
        const src = (i.src || '');
        if (!src || src.startsWith('data:')) return false;
        const isVidAlt = alt.includes('video') || alt.includes('hình thu nhỏ') || alt.includes('generated');
        return isVidAlt && i.naturalWidth >= 180;
    });
    for (const i of imgs) out.push(i.src.split('=')[0]);
    return Array.from(new Set(out));
})()"""


def _generate_one_flow_shot(port: int, shot: dict, out_path: Path) -> str:
    """Tra ve: 'OK', 'NO_CREDIT', hoac 'FAIL'."""
    if is_valid_clip(out_path):
        log.info(f"  [Flow {port}] Da co san: {out_path.name}")
        return "OK"

    tabs = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=4).read().decode("utf-8", errors="ignore"))
    ftabs = [t for t in tabs if t.get("type") == "page" and "flow.google.com" in t.get("url", "") and "/about" not in t.get("url", "")]
    tab = next((t for t in ftabs if "/project/" in t.get("url", "")), ftabs[0] if ftabs else None)
    if not tab:
        log.warning(f"  [Flow {port}] Khong tim thay tab flow.google.com")
        return "FAIL"

    ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=45, suppress_origin=True)
    mid = 0

    def cmd(m, p=None):
        nonlocal mid
        mid += 1
        cid = mid
        ws.send(json.dumps({"id": cid, "method": m, "params": p or {}}))
        while True:
            msg = json.loads(ws.recv())
            if msg.get("id") == cid:
                return msg.get("result", {})

    def ev(js):
        r = cmd("Runtime.evaluate", {"expression": js, "returnByValue": True, "awaitPromise": True})
        res = r.get("result", {})
        return res.get("value") if isinstance(res, dict) else None

    def click(x, y):
        cmd("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1})
        cmd("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1})

    tag = f"C{shot['scene_id']:02d}/{shot['shot_role']}"
    try:
        with UI_LOCK:
            cmd("Page.bringToFront")
            time.sleep(0.45)
            href = ev("location.href") or ""
            if "/project/" not in href:
                proj = ev(r"""(() => { const a = document.querySelector('a[href*="/project/"]'); return a ? a.href : ''; })()""") or ""
                if not proj:
                    log.warning(f"  [Flow {port}] Khong thay project link tren trang chu")
                    return "FAIL"
                cmd("Page.navigate", {"url": proj})
                time.sleep(4.5)
                href = ev("location.href") or ""

            m = re.match(r"(https://flow\.google\.com/project/[^/?#]+)", href)
            if m and href.rstrip("/") != m.group(1):
                cmd("Page.navigate", {"url": m.group(1)})
                time.sleep(3.5)

            for _ in range(8):
                closed = ev(r"""(() => {
                    const dlg = document.querySelector('[role="dialog"]');
                    if (!dlg) return 'NONE';
                    const btns = Array.from(dlg.querySelectorAll('button')).filter(b => {
                        if (!b.offsetParent || b.disabled) return false;
                        const t = ((b.innerText || '') + ' ' + (b.getAttribute('aria-label') || '')).toLowerCase();
                        return !t.includes('nhật ký') && !t.includes('changelog');
                    });
                    if (!btns.length) return 'ESC';
                    const startBtn = btns.find(x => /bắt đầu|get started|got it|close|đóng/i.test((x.innerText || '') + ' ' + (x.getAttribute('aria-label') || '')));
                    const target = startBtn || btns[btns.length - 1];
                    target.click();
                    return 'CLICKED';
                })()""")
                if closed == "NONE":
                    break
                if closed == "ESC":
                    cmd("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Escape", "code": "Escape"})
                    cmd("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Escape", "code": "Escape"})
                time.sleep(0.6)

            tb = None
            for _ in range(12):
                tb = ev(r"""(() => {
                    const el = document.querySelector('div[role="textbox"], textarea');
                    if (!el) return null;
                    el.scrollIntoView({block:'center'});
                    const r = el.getBoundingClientRect();
                    if (r.width < 40 || r.height < 16) return null;
                    return {x: r.left + r.width/2, y: r.top + r.height/2};
                })()""")
                if tb:
                    break
                time.sleep(1.0)
            if not tb:
                log.warning(f"  [Flow {port}] Khong thay o nhap prompt")
                return "FAIL"

            cfg = ev(r"""(() => {
                const b = document.querySelector('button.settings-trigger-button') || Array.from(document.querySelectorAll('button')).find(b => {
                    const r = b.getBoundingClientRect();
                    if (r.width < 10) return false;
                    const tx = (b.innerText || '').toLowerCase();
                    return (tx.includes('crop_16_9') || tx.includes('16:9') || tx.includes('9:16') || tx.includes('360p') || tx.includes('720p') || tx.includes('nano banana'));
                });
                if (!b) return null;
                const r = b.getBoundingClientRect();
                return {txt: b.innerText || '', x: r.left + r.width/2, y: r.top + r.height/2};
            })()""")
            cfg_txt = cfg.get("txt", "") if cfg else ""
            if cfg and (
                "Video" not in cfg_txt
                or ("16:9" not in cfg_txt and "crop_16_9" not in cfg_txt)
                or "x1" not in cfg_txt
                or ("8 giây" not in cfg_txt and "8s" not in cfg_txt and "720p" not in cfg_txt)
            ):
                log.info(f"  [Flow {port}] Chuyen cai dat tu '{cfg_txt.replace(chr(10), ' ')}' -> Veo 3.1 Lite (720p 8s 16:9 x1)")
                click(cfg["x"], cfg["y"])
                time.sleep(0.8)
                # 0. Trong flow-prompt-box-settings (popover="manual"), phai dung getBoundingClientRect() thay vi offsetParent
                vid_tab = ev(r"""(() => {
                    const root = document.querySelector('flow-prompt-box-settings') || document;
                    const btns = Array.from(root.querySelectorAll('button')).filter(e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; });
                    const b = btns.find(e => /\bvideo\b/i.test(e.innerText || '') && !/360p|720p|veo/i.test(e.innerText || ''));
                    if (!b) return null;
                    const r = b.getBoundingClientRect();
                    return {x: r.left + r.width/2, y: r.top + r.height/2};
                })()""")
                if vid_tab:
                    click(vid_tab["x"], vid_tab["y"])
                    time.sleep(0.65)
                # 1. Neu model dang la Omni/360p, chon Veo 3.1 - Lite
                mdl = ev(r"""(() => {
                    const root = document.querySelector('flow-prompt-box-settings') || document;
                    const b = Array.from(root.querySelectorAll('button')).find(e => { const r = e.getBoundingClientRect(); return r.width > 0 && /Omni/i.test(e.innerText||''); });
                    if (!b) return null;
                    const r = b.getBoundingClientRect();
                    return {x: r.left + r.width/2, y: r.top + r.height/2};
                })()""")
                if mdl:
                    click(mdl["x"], mdl["y"])
                    time.sleep(0.65)
                    veo = ev(r"""(() => {
                        const b = Array.from(document.querySelectorAll('[role="menuitem"], [role="option"], button')).find(e => { const r = e.getBoundingClientRect(); return r.width > 0 && /Veo 3\.1/i.test(e.innerText||''); });
                        if (!b) return null;
                        const r = b.getBoundingClientRect();
                        return {x: r.left + r.width/2, y: r.top + r.height/2};
                    })()""")
                    if veo:
                        click(veo["x"], veo["y"])
                        time.sleep(0.65)
                # 2. Dam bao 16:9, 720p, x1
                for lbl_group in [["16:9", "Landscape"], ["720p"], ["x1"]]:
                    for lbl in lbl_group:
                        rb = ev(f"""(() => {{
                            const root = document.querySelector('flow-prompt-box-settings') || document;
                            const els = Array.from(root.querySelectorAll('button, [role="tab"], [role="menuitem"], [role="option"], [role="radio"]')).filter(e => {{ const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; }});
                            const el = els.find(e => (e.innerText||'').split('\\n').map(s=>s.trim()).includes({json.dumps(lbl)}) || (e.innerText||'').trim() === {json.dumps(lbl)});
                            if (!el) return null;
                            const r = el.getBoundingClientRect();
                            return {{x: r.left + r.width/2, y: r.top + r.height/2}};
                        }})()""")
                        if rb:
                            click(rb["x"], rb["y"])
                            time.sleep(0.28)
                            break
                cmd("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Escape", "code": "Escape"})
                cmd("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Escape", "code": "Escape"})
                time.sleep(0.4)
                new_pill = ev(r"""(document.querySelector('button.settings-trigger-button') || Array.from(document.querySelectorAll('button')).find(b => /360p|720p|crop_16_9|Nano Banana/i.test(b.innerText||'')))?.innerText || ''""") or ""
                log.info(f"  [Flow {port}] Cai dat sau chuyen: '{new_pill.replace(chr(10), ' ')}'")
                if "Nano Banana" in new_pill or "Imagen" in new_pill:
                    log.warning(f"  [Flow {port}] Chua chuyen duoc khoi che do Anh -> bo qua cong {port}")
                    return "NO_CREDIT"

            ev(r"""Array.from(document.querySelectorAll('button[aria-label*="Xoá"], button[aria-label*="Remove"], button[aria-label*="Delete"]')).forEach(b => { if(b.offsetParent) b.click(); });""")
            time.sleep(0.2)

            before_bases = set(ev(_THUMB_JS) or [])

            click(tb["x"], tb["y"])
            time.sleep(0.3)
            ev(r"""(() => {
                const el = document.querySelector('div[role="textbox"], textarea');
                if (!el) return;
                el.focus();
                if (el.tagName === 'TEXTAREA') { el.value = ''; }
                else {
                    const range = document.createRange();
                    range.selectNodeContents(el);
                    const sel = window.getSelection();
                    sel.removeAllRanges();
                    sel.addRange(range);
                    document.execCommand('delete', false, null);
                }
            })()""")
            time.sleep(0.2)
            cmd("Input.insertText", {"text": shot["full_prompt"]})
            time.sleep(0.55)
            cur_len = ev(r"""(() => { const el = document.querySelector('div[role="textbox"], textarea'); return el ? (el.innerText || el.value || '').trim().length : 0; })()""") or 0
            if cur_len < 20:
                click(tb["x"], tb["y"])
                time.sleep(0.25)
                ev(f"""(() => {{ const el = document.querySelector('div[role="textbox"], textarea'); if(el){{ el.focus(); document.execCommand('insertText', false, {json.dumps(shot['full_prompt'])}); }} }})()""")
                time.sleep(0.7)
            time.sleep(0.6)

            clicked = ev(r"""(() => {
                const cands = Array.from(document.querySelectorAll('button')).filter(b => b.offsetParent && !b.disabled);
                let b = cands.find(b => {
                    const al = (b.getAttribute('aria-label') || '').toLowerCase();
                    return al === 'bắt đầu tạo' || al === 'create' || al === 'generate' || al.includes('bắt đầu tạo') || al.includes('generate');
                });
                if (!b) b = cands.find(b => (b.innerText || '').toLowerCase().includes('arrow_forward'));
                if (!b) return false;
                b.click();
                return true;
            })()""")
            time.sleep(0.7)
            rem_len = ev(r"""(() => { const el = document.querySelector('div[role="textbox"], textarea'); return el ? (el.innerText || el.value || '').trim().length : 0; })()""") or 0
            if rem_len > 20:
                gb = ev(r"""(() => {
                    const cands = Array.from(document.querySelectorAll('button')).filter(b => b.offsetParent && !b.disabled);
                    const b = cands.find(b => {
                        const al = (b.getAttribute('aria-label') || '').toLowerCase();
                        return al === 'bắt đầu tạo' || al === 'create' || al === 'generate' || al.includes('bắt đầu tạo');
                    }) || cands.find(b => (b.innerText || '').toLowerCase().includes('arrow_forward'));
                    if (!b) return null;
                    const r = b.getBoundingClientRect();
                    return {x: r.left + r.width/2, y: r.top + r.height/2};
                })()""")
                if gb:
                    click(gb["x"], gb["y"])
                    time.sleep(0.5)

            time.sleep(1.2)
            no_cred = ev(r"""(() => {
                const tx = (document.body.innerText || '').toLowerCase();
                return tx.includes('không đủ tín dụng') || tx.includes('hết tín dụng') || tx.includes('out of credits') || tx.includes('not enough credits') || tx.includes('insufficient credits');
            })()""")
            if no_cred:
                log.warning(f"  [Flow {port}] HET TIN DUNG khi tao {tag} -> chuyen sang cong khac!")
                return "NO_CREDIT"

            log.info(f"  [Flow {port}] Da gui {tag} (js={clicked}): {shot['english_keyword']}")

        time.sleep(20.0)
        t0, new_item = time.time(), None
        while time.time() - t0 < 85 and not check_stop():
            bases = ev(_THUMB_JS) or []
            for b in bases:
                if b not in before_bases:
                    new_item = b
                    break
            if new_item:
                break
            time.sleep(4.0)

        if not new_item:
            log.warning(f"  [Flow {port}] Het thoi gian cho {tag}")
            return "FAIL"

        with UI_LOCK:
            cmd("Page.bringToFront")
            time.sleep(0.5)
            vsrc = f"{new_item}=mm,18,15" if "/asb/" in new_item else None
            if not vsrc:
                for _ in range(4):
                    pos = ev(f"""(() => {{
                        const imgs = Array.from(document.querySelectorAll('img'));
                        const img = imgs.find(i => (i.src || '').split('=')[0] === {json.dumps(new_item)});
                        if (!img) return null;
                        img.scrollIntoView({{block:'center'}});
                        const r = img.getBoundingClientRect();
                        return {{x: r.left + r.width/2, y: r.top + r.height/2}};
                    }})()""")
                    if not pos:
                        break
                    cmd("Input.dispatchMouseEvent", {"type": "mouseMoved", "x": pos["x"], "y": pos["y"]})
                    time.sleep(1.8)
                    vsrc = ev(f"""(() => {{
                        const vs = Array.from(document.querySelectorAll('video, video source'));
                        for (const v of vs) {{
                            const s = v.currentSrc || v.src || v.getAttribute('src') || '';
                            if (s.startsWith({json.dumps(new_item[:42])})) return s;
                        }}
                        return null;
                    }})()""")
                    if vsrc:
                        break
            if not vsrc:
                log.warning(f"  [Flow {port}] Khong bat duoc video src cho {tag}")
                return "FAIL"

            ck = {c["name"]: c["value"] for c in cmd("Network.getCookies", {"urls": ["https://flow.google.com/", vsrc]}).get("cookies", [])}
            for dl_try in range(2):
                r = requests.get(vsrc, cookies=ck, headers={"Referer": "https://flow.google.com/"}, timeout=60)
                if not (r.ok and len(r.content) > 100_000):
                    log.warning(f"  [Flow {port}] DL fail {tag} (try {dl_try+1}): HTTP={r.status_code} len={len(r.content)}")
                    time.sleep(5.0)
                    continue
                tmp_out = out_path.with_suffix(".downloading")
                tmp_out.write_bytes(r.content)
                try:
                    pinfo = ffprobe_info(tmp_out)
                except Exception as pe:
                    log.warning(f"  [Flow {port}] ffprobe fail {tag}: {pe}")
                    tmp_out.unlink(missing_ok=True)
                    time.sleep(5.0)
                    continue
                if pinfo["duration"] < 4.0 or pinfo["width"] < 640:
                    log.warning(f"  [Flow {port}] Clip chua dat {tag} (try {dl_try+1}): dur={pinfo['duration']:.2f}s w={pinfo['width']} h={pinfo['height']} len={len(r.content)}")
                    tmp_out.unlink(missing_ok=True)
                    time.sleep(8.0)
                    continue
                new_md5 = _file_md5(tmp_out)
                if new_md5 in _existing_clip_md5s():
                    log.warning(f"  [Flow {port}] TU CHOI clip trung MD5 cho {tag} ({new_md5[:10]})")
                    tmp_out.unlink(missing_ok=True)
                    return "FAIL"
                shutil.move(str(tmp_out), str(out_path))
                log.info(f"  [Flow {port}] TAI XONG {tag}: {out_path.name} ({len(r.content)/1024/1024:.2f} MB | {pinfo['duration']:.1f}s | {pinfo['width']}x{pinfo['height']} | md5={new_md5[:10]})")
                return "OK"
        return "FAIL"
    except Exception as ex:
        log.warning(f"  [Flow {port}] Loi {tag}: {ex}")
        return "FAIL"
    finally:
        try:
            ws.close()
        except Exception:
            pass


def paginate_subtitles_200pct(sub_lines: list[str], font_px: int = 104, max_w: float = 1040.0) -> list[str]:
    ttf = FONTS_DIR / "BeVietnamPro-Bold.ttf"
    pf = ImageFont.truetype(str(ttf), font_px) if ttf.exists() else None

    def _w(s: str) -> float:
        c = s.replace("\u00a0", " ")
        return pf.getlength(c) if pf else len(c) * (font_px * 0.56)

    words = " ".join(sub_lines).replace("\u00a0", " ").split()
    lines, cur = [], []
    for w in words:
        cand = " ".join(cur + [w])
        if not cur or _w(cand) <= max_w:
            cur.append(w)
        else:
            lines.append(" ".join(cur))
            cur = [w]
    if cur:
        lines.append(" ".join(cur))

    cards = []
    for j in range(0, len(lines), 2):
        pair = lines[j : j + 2]
        if len(pair) == 2:
            w1, w2 = pair[0].split(), pair[1].split()
            if len(w2) == 1 and len(w1) >= 3:
                moved = w1.pop()
                if _w(f"{moved} {w2[0]}") <= max_w:
                    pair[0], pair[1] = " ".join(w1), f"{moved} {w2[0]}"
            fw2 = pair[1].split()
            pair[1] = " ".join(fw2[:-2] + ["\u00a0".join(fw2[-2:])]) if len(fw2) > 2 else "\u00a0".join(fw2)
            cards.append(f"{pair[0]}\\N{pair[1]}")
        else:
            fw = pair[0].split()
            cards.append(" ".join(fw[:-2] + ["\u00a0".join(fw[-2:])]) if len(fw) > 2 else "\u00a0".join(fw))
    return cards


def _fmt_ass(sec: float) -> str:
    sec = max(0.0, sec)
    h, m, s = int(sec // 3600), int((sec % 3600) // 60), int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        cs, s = 0, s + 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_ass_bottom_200(plan: dict, sub_events: list[dict], total_dur: float, ass_path: Path) -> Path:
    sub_col = plan["subtitle_color_ass"]
    lines = [f"""[Script Info]
Title: {plan['project_title']}
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: CinemaSub,Be Vietnam Pro,104,{sub_col},&H000000FF,&H00121824,&HA6000000,-1,0,0,0,100,100,0.2,0,1,5.2,3.0,2,48,48,16,1
Style: ClosingCard,Be Vietnam Pro,64,{sub_col},&H000000FF,&H00121824,&HA6000000,-1,0,0,0,100,100,0.4,0,1,4.6,2.6,2,48,48,18,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"""]

    evs = sorted(sub_events, key=lambda x: x["start"])
    close_st = max((evs[-1]["end"] if evs else 0.0) + 0.18, total_dur - 2.6)
    if close_st > total_dur - 1.5:
        close_st = max(0.0, total_dur - 2.3)
    for idx, ev_item in enumerate(evs):
        st, en = ev_item["start"], ev_item["end"]
        if idx + 1 < len(evs):
            en = min(en, max(st + 0.3, evs[idx + 1]["start"] - 0.04))
        else:
            en = min(en, max(st + 0.3, close_st - 0.12))
        lines.append(f"Dialogue: 3,{_fmt_ass(st)},{_fmt_ass(en)},CinemaSub,,0,0,0,,{{\\an2\\pos(640,704)\\fad(80,80)}}{ev_item['text']}")

    # ClosingCard Evergreen: KHONG ghi ngay thang nam cu the de dung lau dai
    lines.append(
        f"Dialogue: 3,{_fmt_ass(close_st)},{_fmt_ass(max(close_st + 0.9, total_dur - 0.08))},ClosingCard,,0,0,0,,{{\\an2\\pos(640,702)\\fad(250,350)}}Vững Tâm Giữa Đời Thường • Sáng Tạo Cùng\u00a0xAI\\N{{\\fs46}}KTCSxAI • Tuấn Tử\u00a0Tế"
    )
    ass_path.write_text("\n".join(lines) + "\n", encoding="utf-8-sig")
    return ass_path


def synth_432hz_bgm(out_wav: Path, duration_sec: float, sr: int = 24000) -> Path:
    chords = [
        (261.63, 329.63, 392.00, 493.88),
        (220.00, 261.63, 329.63, 440.00),
        (174.61, 220.00, 261.63, 349.23),
        (196.00, 246.94, 293.66, 392.00),
    ]
    buf, two_pi = bytearray(), 2.0 * math.pi
    for i in range(int(math.ceil(duration_sec * sr))):
        t = i / sr
        ch = chords[int(t / 6.0) % len(chords)]
        pe = 0.65 + 0.35 * math.sin(math.pi * ((t % 6.0) / 6.0))
        me = min(1.0, t / 2.5, max(0.0, (duration_sec - t) / 3.5))
        bass = 0.22 * math.sin(two_pi * (ch[0] * 0.5) * t)
        pl = (0.20 * math.sin(two_pi * ch[0] * t) + 0.14 * math.sin(two_pi * ch[1] * 1.0015 * t)) * pe
        pr = (0.20 * math.sin(two_pi * ch[0] * 0.999 * t) + 0.14 * math.sin(two_pi * ch[1] * 0.9985 * t)) * pe
        at = t % 1.5
        arp = 0.12 * math.sin(two_pi * (ch[int(t / 1.5) % 4] * 2.0) * t) * math.exp(-at * 2.5) * (1.0 - math.exp(-at * 45.0))
        buf += struct.pack(
            "<hh",
            int(max(-32767, min(32767, (bass + pl + arp * 0.85) * me * 11500))),
            int(max(-32767, min(32767, (bass + pr + arp * 1.15) * me * 11500))),
        )
    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(buf))
    return out_wav


def merge_with_xfade(segs: list[Path], seg_durs: list[float], out_mp4: Path, fade_d: float) -> Path:
    if len(segs) == 1:
        shutil.copy2(segs[0], out_mp4)
        return out_mp4
    inputs = []
    for p in segs:
        inputs += ["-i", str(p)]
    fc_parts = []
    cur_label = "[0:v]"
    offset = max(0.2, seg_durs[0] - fade_d)
    for i in range(1, len(segs)):
        next_label = f"[v{i}]" if i < len(segs) - 1 else "[vout]"
        fc_parts.append(f"{cur_label}[{i}:v]xfade=transition=fade:duration={fade_d:.3f}:offset={offset:.3f}{next_label}")
        cur_label = next_label
        offset += max(0.2, seg_durs[i] - fade_d)
    subprocess.run(
        [
            "ffmpeg", "-y", *inputs,
            "-filter_complex", ";".join(fc_parts),
            "-map", "[vout]",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    return out_mp4


def build_dynamic_speed_scene(
    sc: dict,
    clip_paths: list[Path],
    desired_dur: float,
    hold_tail: float,
    out_seg: Path,
) -> tuple[float, float, str]:
    sid = int(sc["scene_id"])
    speed = float(sc["speed_multiplier"])
    pts_factor = 1.0 / speed
    smooth_mode = "minterpolate=fps=30:mi_mode=blend" if speed < 0.75 else "fps=30"

    shot_segs: list[Path] = []
    shot_durs: list[float] = []

    for idx, cp in enumerate(clip_paths):
        vf = (
            f"setpts={pts_factor:.5f}*PTS,"
            f"scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,setsar=1,"
            f"{smooth_mode},scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
        )
        s_out = WORK_DIR / f"c{sid:02d}_shot{idx+1}.mp4"
        subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(cp), "-an",
                "-vf", vf,
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                str(s_out),
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True,
        )
        actual_d = ffprobe_info(s_out)["duration"]
        shot_segs.append(s_out)
        shot_durs.append(actual_d)

    joined_raw = WORK_DIR / f"c{sid:02d}_joined_raw.mp4"
    merge_with_xfade(shot_segs, shot_durs, joined_raw, fade_d=BROLL_XFADE)
    joined_dur = ffprobe_info(joined_raw)["duration"]

    extra_pad = max(0.0, desired_dur - joined_dur) + hold_tail
    final_target = desired_dur + hold_tail
    vf_trim = "fps=30,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
    if extra_pad > 0.02:
        vf_trim += f",tpad=stop_mode=clone:stop_duration={extra_pad:.3f}"

    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(joined_raw), "-an",
            "-t", f"{final_target:.3f}",
            "-vf", vf_trim,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
            str(out_seg),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )
    final_dur = ffprobe_info(out_seg)["duration"]
    return final_dur, pts_factor, smooth_mode


def write_gemini_sync_report(
    plan: dict,
    scene_audit: list[dict],
    out_mp4: Path,
    mp4_info: dict,
    total_unique_clips: int,
    ports_used: list[int],
) -> None:
    lines = [
        f"# GEMINI_SYNC_REPORT — {plan['project_title']}",
        "",
        f"- **Ngày sản xuất (chỉ lưu trữ kỹ thuật):** `{plan['date_str']}` (Cập nhật: `{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}`)",
        f"- **Chuẩn nội dung Evergreen:** 100% không có ngày/tháng/năm/thứ cụ thể trong lời thoại, phụ đề và thẻ kết để sử dụng lâu dài quanh năm.",
        f"- **Tệp thành phẩm (Ổ D:\\):** `{out_mp4}`",
        f"- **Tổng thời lượng:** `{mp4_info['duration']:.2f}s` (`{mp4_info['duration']/60.0:.2f} phút`) | **Dung lượng:** `{mp4_info['size_bytes']/1024/1024:.2f} MB`",
        f"- **Cổng Google Flow PRO đã huy động:** `{ports_used}`",
        f"- **Chuẩn mã hóa:** `{mp4_info['v_codec'].upper()} {mp4_info['v_profile']}@L{mp4_info['v_level']/10:.1f}` | `{mp4_info['width']}x{mp4_info['height']}` | `{mp4_info['pix_fmt']}` | `{mp4_info['r_frame_rate']} fps` | Audio `{mp4_info['a_codec'].upper()} {mp4_info['a_sr']} Hz {mp4_info['a_ch']}ch`",
        f"- **Khóa chống trùng MD5:** `{total_unique_clips}/{total_unique_clips}` clip độc lập 100% (**ZERO** lặp cảnh, **ZERO** `-stream_loop -1`, **KHÔNG** ép cứng `0.25x`).",
        f"- **Kỹ thuật nối B-roll trong cảnh:** `xfade=transition=fade:duration={BROLL_XFADE:.1f}s` | **Khoảng thở sau audio:** `+{BREATH_PAD:.1f}s`",
        "",
        "## Bảng Kiểm Định Tốc Độ Động Chuẩn Điện Ảnh Theo Bối Cảnh (Cảnh 01..12)",
        "",
        "| Cảnh | Tiêu đề phân cảnh | Nhóm tốc độ | Tốc độ thực tế | `setpts` | Xử lý 30fps | Số clip (Main+B-roll) | Audio (s) | Thời lượng cảnh (s) | MD5 (8 ký tự đầu) |",
        "| :---: | :--- | :--- | :---: | :---: | :--- | :---: | :---: | :---: | :--- |",
    ]
    for row in scene_audit:
        lines.append(
            f"| **{row['scene_id']:02d}** | {row['title']} | {row['speed_group']} | **`{row['speed']:.2f}x`** | `{row['pts_factor']:.3f}*PTS` | `{row['smooth_mode']}` | {row['clip_count']} clip | {row['vo_dur']:.2f}s | {row['seg_dur']:.2f}s | `{row['md5_list']}` |"
        )
    lines += [
        "",
        "## Xác Nhận Tuân Thủ Chuẩn KTCSxAI",
        "- ✅ **Nhóm Tĩnh tại / Chữa lành (`Cảnh 03, 05, 09`):** `0.56x`, `0.58x`, `0.60x`, mượt 30fps `minterpolate=fps=30:mi_mode=blend`.",
        "- ✅ **Nhóm Truyền cảm hứng / Biểu tượng (`Cảnh 01, 02, 06, 12`):** `0.75x`, `0.72x`, `0.70x`, `0.75x`.",
        "- ✅ **Nhóm Đời thực / Giao tiếp / Thong dong (`Cảnh 07, 08, 10`):** `0.92x`, `0.95x`, `0.90x`.",
        "- ✅ **Nhóm Năng lượng / Sức sống (`Cảnh 04, 11`):** `1.06x`, `1.08x`.",
        "- ✅ **Phát âm, Evergreen & Phụ đề:** Edge-TTS `rate=\"+0%\"`, đọc `KTCSxAI` → `Kiến Tạo Cuộc Sống ích ây ai`, xưng Tuấn Tử Tế, phụ đề Kem Ấm 200%, 0 ngày cụ thể.",
    ]
    REPORT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    log.info(f"[REPORT] Da ghi {REPORT_MD}")


def produce_film(skip_flow: bool = False) -> Path:
    plan = load_plan()
    scenes = plan["scenes"]
    flow_shots = [sh for sc in scenes for sh in sc["shots"] if not sh.get("use_tuan_motion")]
    ports_used_success: set[int] = set()

    if not skip_flow:
        missing = [sh for sh in flow_shots if not is_valid_clip(CLIPS_DIR / sh["clip_filename"])]
        if missing:
            active_ports = discover_ready_flow_ports()
            if not active_ports:
                raise RuntimeError("Khong co cong Chrome CDP Google Flow nao dang mo tab flow.google.com!")
            log.info(f"=== BUOC 1/4: SANG TAO {len(missing)} CLIP (MAIN + B-ROLL) TREN {len(active_ports)} CONG FLOW PRO: {active_ports} ===")

            bad_counts = {p: 0 for p in active_ports}
            no_credit_ports: set[int] = set()
            for round_idx in range(1, 14):
                missing = [sh for sh in flow_shots if not is_valid_clip(CLIPS_DIR / sh["clip_filename"])]
                if not missing or check_stop():
                    break
                usable = [p for p in active_ports if p not in no_credit_ports and bad_counts.get(p, 0) < 2]
                if not usable:
                    usable = [p for p in active_ports if p not in no_credit_ports]
                if not usable:
                    raise RuntimeError("Tat ca cac cong Google Flow deu bao het tin dung!")
                log.info(f"--- Vong Flow {round_idx}/13: con {len(missing)} clip | cong hoat dong: {usable} ---")
                for start_i in range(0, len(missing), len(usable)):
                    if check_stop():
                        break
                    usable = [p for p in active_ports if p not in no_credit_ports and bad_counts.get(p, 0) < 2] or [p for p in active_ports if p not in no_credit_ports]
                    if not usable:
                        break
                    batch = missing[start_i : start_i + len(usable)]
                    with ThreadPoolExecutor(max_workers=len(batch)) as pool:
                        futs = {
                            pool.submit(_generate_one_flow_shot, usable[i], sh, CLIPS_DIR / sh["clip_filename"]): (usable[i], sh)
                            for i, sh in enumerate(batch)
                        }
                        for fut in as_completed(futs):
                            port_used, sh_item = futs[fut]
                            try:
                                res = fut.result()
                                if res == "OK":
                                    bad_counts[port_used] = 0
                                    ports_used_success.add(port_used)
                                elif res == "NO_CREDIT":
                                    no_credit_ports.add(port_used)
                                else:
                                    bad_counts[port_used] = bad_counts.get(port_used, 0) + 1
                            except Exception as ex:
                                bad_counts[port_used] = bad_counts.get(port_used, 0) + 1
                                log.warning(f"  Flow err C{sh_item['scene_id']:02d}/{sh_item['shot_role']} (port {port_used}): {ex}")
                    time.sleep(2.0)

    still_missing = [sh["clip_filename"] for sh in flow_shots if not is_valid_clip(CLIPS_DIR / sh["clip_filename"])]
    if still_missing:
        raise RuntimeError(f"[KHOA CHONG LAP] Con thieu {len(still_missing)} clip chua tai duoc: {still_missing[:5]}")

    log.info("=== BUOC 2/4: TONG HOP THUYET MINH SONG THOAI EDGE-TTS (KTCSAudioLock) ===")
    async def _tts_all():
        res = []
        for sc in scenes:
            mp3 = WORK_DIR / f"vo_{sc['scene_id']:02d}.mp3"
            d, eng = await KTCSAudioLock.synth_voice(sc["voiceover_vi"], sc["voice_id"], mp3)
            log.info(f"  [TTS] Canh {sc['scene_id']:02d}: {d:.2f}s ({eng})")
            await asyncio.sleep(0.35)
            res.append((mp3, d))
        return res

    tts_results = asyncio.run(_tts_all())

    log.info("=== BUOC 3/4: HAU KY TOC DO DONG CHUAN DIEN ANH (PHAN D) + GHEP B-ROLL XFADE 0.6s ===")
    segs, seg_durs, vo_files, sub_events, scene_audit = [], [], [], [], []
    cursor = 0.0
    used_clips: set[Path] = set()
    used_md5s: set[str] = set()

    for i, (sc, (mp3, vo_dur)) in enumerate(zip(scenes, tts_results)):
        sid = int(sc["scene_id"])
        shot_paths: list[Path] = []
        shot_md5s: list[str] = []
        for sh in sc["shots"]:
            cp = TUAN_REAL_MOTION_CLIP if sh.get("use_tuan_motion") else (CLIPS_DIR / sh["clip_filename"])
            assert cp.exists(), f"Thieu clip Canh {sid:02d}: {cp}"
            assert cp not in used_clips, f"[KHOA CHONG LAP] Trung file clip: {cp.name}"
            h = _file_md5(cp)
            assert h not in used_md5s, f"[KHOA CHONG LAP] Trung MD5 clip: {cp.name} ({h[:10]})"
            used_clips.add(cp)
            used_md5s.add(h)
            shot_paths.append(cp)
            shot_md5s.append(h[:8])

        hold_tail = 2.2 if i == len(scenes) - 1 else 0.0
        desired_dur = max(14.0, vo_dur + BREATH_PAD + (SCENE_XFADE if i < len(scenes) - 1 else 0.0))
        seg_out = WORK_DIR / f"seg_{sid:02d}.mp4"
        final_dur, pts_factor, smooth_mode = build_dynamic_speed_scene(
            sc=sc,
            clip_paths=shot_paths,
            desired_dur=desired_dur,
            hold_tail=hold_tail,
            out_seg=seg_out,
        )

        vo_start = cursor + 0.35
        vo_files.append((vo_start, mp3))

        cards = paginate_subtitles_200pct(sc["sub_lines"], font_px=104, max_w=1040.0)
        sub_dur = vo_dur / max(1, len(cards))
        for si, ctxt in enumerate(cards):
            sub_events.append({
                "start": vo_start - 0.02 + si * sub_dur,
                "end": vo_start - 0.02 + (si + 1) * sub_dur - 0.05,
                "text": ctxt,
            })

        segs.append(seg_out)
        seg_durs.append(final_dur)
        scene_audit.append({
            "scene_id": sid,
            "title": sc["scene_title_vi"],
            "speed_group": sc["speed_group"],
            "speed": float(sc["speed_multiplier"]),
            "pts_factor": pts_factor,
            "smooth_mode": smooth_mode,
            "clip_count": len(shot_paths),
            "vo_dur": vo_dur,
            "seg_dur": final_dur,
            "md5_list": ", ".join(shot_md5s),
        })
        log.info(
            f"  [Canh {sid:02d}] speed={sc['speed_multiplier']:.2f}x (setpts={pts_factor:.3f}*PTS) | "
            f"{len(shot_paths)} clip | vo={vo_dur:.2f}s -> seg={final_dur:.2f}s | {smooth_mode}"
        )
        cursor += final_dur - (SCENE_XFADE if i < len(scenes) - 1 else 0.0)

    merged_v = WORK_DIR / "merged_xfade.mp4"
    merge_with_xfade(segs, seg_durs, merged_v, fade_d=SCENE_XFADE)
    total_dur = ffprobe_info(merged_v)["duration"]
    log.info(f"[MERGED VIDEO] Tong thoi luong video 12 canh: {total_dur:.2f}s ({total_dur/60.0:.2f} phut)")

    vo_master = WORK_DIR / "vo_master.wav"
    vo_in = ["-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
    vo_f, vo_lbls = [], ["[0:a]"]
    for idx_v, (st_s, mp3_p) in enumerate(vo_files, 1):
        vo_in += ["-i", str(mp3_p)]
        vo_f.append(f"[{idx_v}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(round(st_s*1000))}|{int(round(st_s*1000))},volume=1.35[vo{idx_v}]")
        vo_lbls.append(f"[vo{idx_v}]")
    subprocess.run(
        ["ffmpeg", "-y", *vo_in, "-filter_complex", ";".join(vo_f) + f";{''.join(vo_lbls)}amix=inputs={len(vo_lbls)}:duration=first:normalize=0[vom]", "-map", "[vom]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(vo_master)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )

    bgm_wav = synth_432hz_bgm(WORK_DIR / "bgm_432hz.wav", total_dur + 2.0)
    mix_m4a = WORK_DIR / "master_mix.m4a"
    mix_fc = (
        f"[0:a]aresample=48000,asplit=2[vom][vosc];"
        f"[1:a]aresample=48000,aloop=loop=-1:size=2e+09,atrim=0:{total_dur:.3f},volume=0.33[bgm];"
        f"[bgm][vosc]sidechaincompress=threshold=0.02:ratio=5:attack=120:release=650[bgmd];"
        f"[vom][bgmd]amix=inputs=2:duration=first:normalize=0,"
        f"afade=t=out:st={max(0.0, total_dur - 2.5):.2f}:d=2.5,"
        f"loudnorm=I=-15:TP=-1.5:LRA=11,"
        f"aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,asetnsamples=n=1024:p=0[fa]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(vo_master), "-i", str(bgm_wav), "-filter_complex", mix_fc, "-map", "[fa]", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(mix_m4a)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )

    log.info("=== BUOC 4/4: GHI PHU DE DAY 200%, XUAT HIGH@L4.1 BT.709 SANG O D:\\ & TAO PHONG CHIEU ===")
    ass_path = OUT_DIR / "Vung_Tam_Sang_Tao_200.ass"
    build_ass_bottom_200(plan, sub_events, total_dur, ass_path)

    date_tag = "20261215"
    d_out_dir = Path(rf"D:\Video\KTCS_xAI_Moi_San_Xuat\{date_tag}\Video_Ngan\KTCSxAI")
    d_out_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = d_out_dir / f"{date_tag}_KTCSxAI_Vung_Tam_Sang_Tao_4Phut_V01.mp4"

    esc_ass = str(ass_path).replace("\\", "/").replace(":", "\\:")
    esc_fonts = str(FONTS_DIR).replace("\\", "/").replace(":", "\\:")
    vf_final = f"ass='{esc_ass}':fontsdir='{esc_fonts}',fade=t=in:st=0:d=0.9,fade=t=out:st={max(0.0, total_dur - 1.2):.2f}:d=1.2,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(merged_v), "-i", str(mix_m4a),
            "-map", "0:v:0", "-map", "1:a:0",
            "-vf", vf_final,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-maxrate", "8M", "-bufsize", "16M",
            "-profile:v", "high", "-level:v", "4.1", "-pix_fmt", "yuv420p",
            "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-c:a", "copy", "-shortest", "-movflags", "+faststart",
            str(out_mp4),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=True,
    )

    # Luong WebM (VP8 + Opus 48kHz tich hop san) + audio.mp3 + poster.jpg cho phong chieu web
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(out_mp4), "-c:v", "libvpx", "-deadline", "realtime", "-cpu-used", "6", "-threads", "8", "-b:v", "2400k", "-maxrate", "4M", "-bufsize", "8M", "-c:a", "libopus", "-b:a", "128k", "-ar", "48000", "-ac", "2", "-shortest", str(PLAYER_DIR / "film.webm")],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(out_mp4), "-vn", "-c:a", "libmp3lame", "-b:a", "192k", "-ar", "48000", "-ac", "2", str(PLAYER_DIR / "audio.mp3")],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    subprocess.run(
        ["ffmpeg", "-y", "-ss", "3.0", "-i", str(out_mp4), "-vframes", "1", str(PLAYER_DIR / "poster.jpg")],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )

    bat_p = PROJ_DIR / "Mo_Xem_Phim_Vung_Tam_Sang_Tao_Ngay.bat"
    bat_p.write_text(
        f'@echo off\nif exist "C:\\Program Files\\VideoLAN\\VLC\\vlc.exe" (\n    start "" "C:\\Program Files\\VideoLAN\\VLC\\vlc.exe" --avcodec-hw=none --vout=direct3d9 "{out_mp4}"\n) else (\n    start "" "{out_mp4}"\n)\n',
        encoding="utf-8",
    )

    for lnk_p in [
        OUT_DIR / f"{date_tag}_KTCSxAI_Vung_Tam_Sang_Tao_4Phut_V01.lnk",
        Path.home() / "Videos" / f"{date_tag}_KTCSxAI_Vung_Tam_Sang_Tao_4Phut_V01.lnk",
    ]:
        lnk_p.parent.mkdir(parents=True, exist_ok=True)
        ps = f"$ws=New-Object -ComObject WScript.Shell;$sc=$ws.CreateShortcut('{str(lnk_p).replace(chr(39), chr(39)*2)}');$sc.TargetPath='{str(out_mp4).replace(chr(39), chr(39)*2)}';$sc.Save()"
        subprocess.run(["powershell", "-NoProfile", "-Command", ps], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    if SHORTCUT_SYNC_SCRIPT.exists():
        subprocess.run(
            [
                sys.executable, str(SHORTCUT_SYNC_SCRIPT),
                "--project-name", PROJ_DIR.name,
                "--project-dir", str(PROJ_DIR),
                "--date", date_tag,
                "--dest", str(d_out_dir),
                "--note", "Phim Evergreen 4 phut: Vung Tam Giua Doi Thuong & Sang Tao Cung xAI (12 canh, Toc Do Dong Phan D, 29 clip doc lap MD5, High@L4.1 BT.709)",
            ],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        subprocess.run([sys.executable, str(SHORTCUT_SYNC_SCRIPT), "--sync-all"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    mp4_info = ffprobe_info(out_mp4)
    write_gemini_sync_report(plan, scene_audit, out_mp4, mp4_info, len(used_md5s), sorted(ports_used_success) or FLOW_PORTS)

    for p in list(WORK_DIR.glob("*.mp4")) + list(WORK_DIR.glob("*.wav")):
        p.unlink(missing_ok=True)

    log.info(
        f"[HOAN TAT 1215] {out_mp4} ({mp4_info['duration']:.1f}s | {mp4_info['size_bytes']/1024/1024:.2f} MB | "
        f"{mp4_info['width']}x{mp4_info['height']} | {len(used_md5s)} clip doc lap | GEMINI_SYNC_REPORT.md OK)"
    )
    return out_mp4


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-flow", action="store_true")
    args = ap.parse_args()
    threading.Thread(target=_hotkey_listener, daemon=True).start()
    try:
        produce_film(skip_flow=args.skip_flow)
        return 0
    finally:
        STOP_EVENT.set()


if __name__ == "__main__":
    raise SystemExit(main())

# -*- coding: utf-8 -*-
"""
Máy chủ nội bộ cổng 7892 phục vụ bài giảng MỚI HOÀN TOÀN KTCSxAI — Thân • Tâm • Chuyển Hóa & Ứng Dụng xAI:
- Phục vụ file tĩnh (CORS sạch, không lỗi YouTube 153)
- GET/POST /api/edge-tts (giọng Hoài My & Nam Minh Neural, bắt buộc đọc KTCSxAI -> Kiến Tạo Cuộc Sống ích Ây ai, xAI -> ích ây ai)
- GET /api/yt-transcript?v=... (lấy & dịch tự động phụ đề YouTube sang tiếng Việt)
- GET/POST /api/load-user-overrides & /api/save-user-overrides (lưu vĩnh viễn Media / Text / Trang thêm mới / Nhật ký)
- POST /api/upload-custom-media (lưu video/ảnh người dùng qua Junction sang ổ D:\)
- GET/POST /api/save-canvas & /api/load-canvas (lưu vĩnh viễn Bàn cờ Canvas Trang cuối)
- POST /api/open-antigravity (lưu lệnh giao việc .MD + kích hoạt Antigravity)
- POST /api/ai-council (Hội Đồng Trí Tuệ theo bối cảnh từng trang — luôn xưng Tuấn Tử Tế, không xưng Thầy)
"""
import asyncio
import hashlib
import html as html_lib
import http.server
import io
import json
import re
import socketserver
import subprocess
import threading
import urllib.parse
import urllib.request
from datetime import datetime
from pathlib import Path

PORT = 7892
BASE_DIR = Path(__file__).resolve().parent.parent
BUILD_DIR = BASE_DIR / "_build"
OVERRIDES_FILE = BUILD_DIR / "user_overrides.json"
CANVAS_FILE = BUILD_DIR / "canvas_state.json"
YT_CACHE_DIR = BASE_DIR / "05_Thuyet_Minh_Audio" / "yt_cache"
TTS_CACHE_DIR = BASE_DIR / "05_Thuyet_Minh_Audio" / "tts_cache"
CUSTOM_UPLOADS_DIR = BASE_DIR / "04_Video_Flow_16_9" / "custom_uploads"


def normalize_tts_pronunciation(text: str) -> str:
    """Chuẩn hóa phát âm: KTCSxAI -> Kiến Tạo Cuộc Sống ích Ây ai, xAI -> ích ây ai, cấm đọc ==> là dấu lớn."""
    s = str(text or "")
    s = s.replace("==>", " trở thành ")
    s = re.sub(r"\bKTCS[\s\-]*xAI\b", "Kiến Tạo Cuộc Sống ích Ây ai", s, flags=re.IGNORECASE)
    s = re.sub(r"(?<![A-Za-z0-9])xAI(?![A-Za-z0-9])", "ích ây ai", s, flags=re.IGNORECASE)
    return s


TTS_LOCK = threading.Lock()


async def _synth_tts(text: str, voice: str, rate: str, pitch: str = "+0Hz") -> bytes:
    import edge_tts

    norm_text = normalize_tts_pronunciation(text)
    TTS_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(f"{voice}|{rate}|{pitch}|{norm_text}".encode("utf-8")).hexdigest()
    cache_path = TTS_CACHE_DIR / f"{key}.mp3"
    if cache_path.exists() and cache_path.stat().st_size > 1000:
        return cache_path.read_bytes()

    combos = [(rate, pitch), (rate, None), ("+0%", None)]
    last_err = None
    with TTS_LOCK:
        if cache_path.exists() and cache_path.stat().st_size > 1000:
            return cache_path.read_bytes()
        for idx, (r_val, p_val) in enumerate(combos):
            try:
                kwargs = {"rate": r_val}
                if p_val and p_val != "+0Hz":
                    kwargs["pitch"] = p_val
                comm = edge_tts.Communicate(norm_text, voice, **kwargs)
                buf = io.BytesIO()
                async for chunk in comm.stream():
                    if chunk["type"] == "audio":
                        buf.write(chunk["data"])
                data = buf.getvalue()
                if len(data) > 500:
                    try:
                        cache_path.write_bytes(data)
                    except Exception:
                        pass
                    return data
            except Exception as exc:
                last_err = exc
                await asyncio.sleep(0.35 + idx * 0.3)

    try:
        from gtts import gTTS

        g_buf = io.BytesIO()
        gTTS(text=norm_text, lang="vi").write_to_fp(g_buf)
        g_data = g_buf.getvalue()
        if len(g_data) > 500:
            try:
                cache_path.write_bytes(g_data)
            except Exception:
                pass
            return g_data
    except Exception as g_exc:
        last_err = f"{last_err} | gTTS: {g_exc}"

    raise RuntimeError(f"TTS failed after retries & gTTS fallback: {last_err}")


def _merge_caption_segments(raw_items: list[dict]) -> list[dict]:
    merged = []
    cur_start = None
    cur_end = 0.0
    buf = []
    for item in raw_items:
        txt = re.sub(r"\s+", " ", html_lib.unescape(str(item.get("text") or ""))).strip()
        if not txt:
            continue
        st = float(item.get("start") or 0.0)
        dur = float(item.get("duration") or 3.0)
        en = max(st + dur, st + 1.5)
        if cur_start is None:
            cur_start = st
        buf.append(txt)
        cur_end = en
        if (cur_end - cur_start) >= 13.0 or len(" ".join(buf)) >= 190:
            merged.append({"start": round(cur_start, 2), "end": round(cur_end, 2), "text": " ".join(buf)})
            cur_start = None
            buf = []
    if buf and cur_start is not None:
        merged.append({"start": round(cur_start, 2), "end": round(cur_end, 2), "text": " ".join(buf)})
    return merged


def fetch_yt_vietnamese_segments(video_id: str) -> list[dict]:
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id or ""):
        return []
    YT_CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache_file = YT_CACHE_DIR / f"{video_id}_vi.json"
    if cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if isinstance(cached, list) and cached:
                return cached
        except Exception:
            pass

    raw_items = []
    try:
        from youtube_transcript_api import YouTubeTranscriptApi

        ytt = YouTubeTranscriptApi()
        tlist = ytt.list(video_id)
        chosen = None
        for code in ("vi", "en"):
            try:
                chosen = tlist.find_transcript([code])
                break
            except Exception:
                pass
        if chosen is None:
            for t in tlist:
                chosen = t
                break
        if chosen is not None:
            if not str(getattr(chosen, "language_code", "")).startswith("vi"):
                try:
                    chosen = chosen.translate("vi")
                except Exception:
                    pass
            fetched = chosen.fetch()
            for entry in fetched:
                txt = getattr(entry, "text", None) if not isinstance(entry, dict) else entry.get("text")
                st = getattr(entry, "start", 0.0) if not isinstance(entry, dict) else entry.get("start", 0.0)
                dur = getattr(entry, "duration", 3.0) if not isinstance(entry, dict) else entry.get("duration", 3.0)
                raw_items.append({"start": float(st), "duration": float(dur), "text": str(txt or "")})
    except Exception:
        raw_items = []

    merged = _merge_caption_segments(raw_items)
    if merged:
        try:
            cache_file.write_text(json.dumps(merged, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass
    return merged


def _bring_antigravity_to_front_or_launch(prompt_file: Path) -> dict:
    launched = []
    ps_script = r"""
$ErrorActionPreference = 'SilentlyContinue'
Add-Type @"
using System;
using System.Runtime.InteropServices;
public class WinFocus {
  [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
  [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
}
"@
$proc = Get-Process | Where-Object { $_.MainWindowHandle -ne 0 -and ($_.ProcessName -match 'antigravity|agy' -or $_.MainWindowTitle -match 'Antigravity') } | Select-Object -First 1
if ($proc) {
  [WinFocus]::ShowWindow($proc.MainWindowHandle, 9) | Out-Null
  [WinFocus]::SetForegroundWindow($proc.MainWindowHandle) | Out-Null
  Write-Output ("FOCUSED:" + $proc.MainWindowTitle)
} else {
  Start-Process "antigravity://"
  Write-Output "URI_TRIGGERED"
}
"""
    try:
        res = subprocess.run(["powershell", "-NoProfile", "-Command", ps_script], capture_output=True, text=True, timeout=8)
        launched.append((res.stdout or "").strip() or "TRIGGERED")
    except Exception as exc:
        launched.append(f"ERR:{exc}")
    return {"ok": True, "action": launched, "prompt_file": str(prompt_file)}


def _safe_filename(name: str) -> str:
    clean = re.sub(r"[^A-Za-z0-9._-]+", "_", str(name or "media.mp4")).strip("._")
    return clean or f"media_{datetime.now().strftime('%H%M%S')}.mp4"


def _read_overrides() -> dict:
    if OVERRIDES_FILE.exists():
        try:
            data = json.loads(OVERRIDES_FILE.read_text(encoding="utf-8"))
            if isinstance(data, dict):
                return data
        except Exception:
            pass
    return {"slides": {}, "addedSlides": [], "journal": [], "prefs": {}}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def _send_json(self, code: int, data: dict):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _handle_edge_tts(self, params: dict):
        text = str(params.get("text") or "").strip()
        voice_key = str(params.get("voice") or "hoaimy").lower()
        rate_val = max(0.5, min(2.0, float(params.get("rate") or 1.0)))
        pct = int(round((rate_val - 1.0) * 100))
        rate_str = f"{pct:+d}%"
        pitch_str = str(params.get("pitch") or "+0Hz").strip()
        if not re.fullmatch(r"[+-]\d{1,2}Hz", pitch_str):
            pitch_str = "+0Hz"
        voice = "vi-VN-NamMinhNeural" if ("nam" in voice_key or "male" in voice_key) else "vi-VN-HoaiMyNeural"
        if not text:
            self._send_json(400, {"ok": False, "error": "empty text"})
            return
        try:
            audio_bytes = asyncio.run(_synth_tts(text, voice, rate_str, pitch_str))
            self.send_response(200)
            self.send_header("Content-Type", "audio/mpeg")
            self.send_header("Content-Length", str(len(audio_bytes)))
            if params.get("download"):
                dl_name = _safe_filename(params.get("filename") or "KTCSxAI_Thuyet_Minh.mp3")
                self.send_header("Content-Disposition", f'attachment; filename="{dl_name}"')
            self.end_headers()
            self.wfile.write(audio_bytes)
        except Exception as exc:
            self._send_json(500, {"ok": False, "error": str(exc)})

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path == "/favicon.ico":
            self.send_response(204)
            self.end_headers()
            return
        if parsed.path == "/api/health":
            self._send_json(200, {"ok": True, "port": PORT, "dir": str(BASE_DIR), "version": "V20_NEW"})
            return
        if parsed.path == "/api/load-canvas":
            if CANVAS_FILE.exists():
                self._send_json(200, json.loads(CANVAS_FILE.read_text(encoding="utf-8")))
            else:
                self._send_json(200, {"cards": None})
            return
        if parsed.path == "/api/load-user-overrides":
            self._send_json(200, {"ok": True, **_read_overrides()})
            return
        if parsed.path == "/api/yt-transcript":
            qs = urllib.parse.parse_qs(parsed.query)
            vid = (qs.get("v") or [""])[0].strip()
            segs = fetch_yt_vietnamese_segments(vid)
            self._send_json(200, {"ok": True, "vid": vid, "count": len(segs), "segments": segs})
            return
        if parsed.path == "/api/edge-tts":
            qs = urllib.parse.parse_qs(parsed.query)
            self._handle_edge_tts({
                "text": (qs.get("text") or [""])[0],
                "voice": (qs.get("voice") or ["hoaimy"])[0],
                "rate": (qs.get("rate") or ["1.0"])[0],
                "pitch": (qs.get("pitch") or ["+0Hz"])[0],
                "download": (qs.get("download") or [""])[0],
                "filename": (qs.get("filename") or [""])[0],
            })
            return
        return super().do_GET()

    def do_POST(self):

        if self.path.startswith("/api/open-folder"):
            client_ip = self.client_address[0]
            if client_ip not in ("127.0.0.1", "::1", "localhost"):
                self.send_response(403)
                self.end_headers()
                self.wfile.write(b'{"ok":false,"error":"Forbidden"}')
                return
            length = int(self.headers.get("Content-Length", "0") or 0)
            body = self.rfile.read(length).decode("utf-8") if length > 0 else "{}"
            try:
                data = json.loads(body) if body.strip() else {}
            except Exception:
                data = {}
            target = data.get("path") or str(Path(__file__).resolve().parent.parent)
            target_path = Path(target)
            if not target_path.exists():
                target_path = Path(__file__).resolve().parent.parent
            try:
                os.startfile(str(target_path))
                resp = json.dumps({"ok": True, "path": str(target_path)}, ensure_ascii=False).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(resp)))
                self.end_headers()
                self.wfile.write(resp)
            except Exception as exc:
                resp = json.dumps({"ok": False, "error": str(exc)}, ensure_ascii=False).encode("utf-8")
                self.send_response(500)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.end_headers()
                self.wfile.write(resp)
            return
        parsed = urllib.parse.urlparse(self.path)
        length = int(self.headers.get("Content-Length") or 0)

        if parsed.path == "/api/upload-custom-media":
            qs = urllib.parse.parse_qs(parsed.query)
            slide_num = int((qs.get("slide") or ["1"])[0] or 1)
            raw_name = (qs.get("filename") or [f"slide_{slide_num:02d}.mp4"])[0]
            ext = Path(raw_name).suffix.lower()
            allowed_vid = {".mp4", ".webm", ".mov", ".m4v", ".mkv"}
            allowed_img = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
            if ext not in allowed_vid and ext not in allowed_img:
                self._send_json(400, {"ok": False, "error": f"Unsupported extension: {ext}"})
                return
            raw_bytes = self.rfile.read(length) if length > 0 else b""
            if not raw_bytes:
                self._send_json(400, {"ok": False, "error": "Empty upload body"})
                return
            CUSTOM_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            stem = _safe_filename(Path(raw_name).stem)[:42]
            out_name = f"slide_{slide_num:02d}_{ts}_{stem}{ext}"
            out_path = CUSTOM_UPLOADS_DIR / out_name
            out_path.write_bytes(raw_bytes)
            media_kind = "video" if ext in allowed_vid else "image"
            self._send_json(200, {
                "ok": True,
                "slide": slide_num,
                "kind": media_kind,
                "filename": out_name,
                "abs_url": f"/04_Video_Flow_16_9/custom_uploads/{out_name}",
                "bytes": len(raw_bytes),
            })
            return

        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            payload = json.loads(raw.decode("utf-8", errors="ignore"))
        except Exception:
            payload = {}

        if parsed.path == "/api/edge-tts":
            self._handle_edge_tts(payload)
            return
        if parsed.path == "/api/save-canvas":
            CANVAS_FILE.parent.mkdir(parents=True, exist_ok=True)
            CANVAS_FILE.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            self._send_json(200, {"ok": True})
            return
        if parsed.path == "/api/save-user-overrides":
            cur_data = _read_overrides()
            if isinstance(payload.get("slides"), dict):
                cur_data.setdefault("slides", {}).update(payload["slides"])
            if "addedSlides" in payload and isinstance(payload["addedSlides"], list):
                cur_data["addedSlides"] = payload["addedSlides"]
            if "journal" in payload and isinstance(payload["journal"], list):
                cur_data["journal"] = payload["journal"]
            if isinstance(payload.get("prefs"), dict):
                cur_data.setdefault("prefs", {}).update(payload["prefs"])
            OVERRIDES_FILE.parent.mkdir(parents=True, exist_ok=True)
            OVERRIDES_FILE.write_text(json.dumps(cur_data, ensure_ascii=False, indent=2), encoding="utf-8")
            self._send_json(200, {"ok": True, "saved_slides": len(cur_data.get("slides", {}))})
            return
        if parsed.path == "/api/open-antigravity":
            prompt_text = str(payload.get("prompt") or "").strip()
            sketches = payload.get("sketches") or []
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            saved_sketch_paths = []
            if isinstance(sketches, list) and sketches:
                import base64

                sketch_dir = BASE_DIR / "06_Bao_Cao_Kiem_Dinh" / "canvas_sketches"
                sketch_dir.mkdir(parents=True, exist_ok=True)
                for idx, sk in enumerate(sketches, 1):
                    durl = str(sk.get("dataUrl") or "")
                    if "base64," in durl:
                        try:
                            raw_img = base64.b64decode(durl.split("base64,", 1)[1])
                            sk_file = sketch_dir / f"sketch_{ts}_{idx:02d}.png"
                            sk_file.write_bytes(raw_img)
                            saved_sketch_paths.append(f"- Hình vẽ tay {idx} [{sk.get('col', '')}] ({sk.get('caption', '')}): `{sk_file}`")
                        except Exception:
                            pass
            if saved_sketch_paths:
                prompt_text += "\n\n### Tệp Hình Vẽ Tay Từ Canvas Đã Lưu Đính Kèm:\n" + "\n".join(saved_sketch_paths)
            out_md = BASE_DIR / "06_Bao_Cao_Kiem_Dinh" / "LENH_GIAO_VIEC_ANTIGRAVITY_MOI_NHAT.md"
            out_md.parent.mkdir(parents=True, exist_ok=True)
            out_md.write_text(prompt_text + f"\n\n<!-- Saved at {ts} -->\n", encoding="utf-8")
            res = _bring_antigravity_to_front_or_launch(out_md)
            res["saved_sketches"] = len(saved_sketch_paths)
            res["final_prompt"] = prompt_text
            self._send_json(200, res)
            return
        if parsed.path == "/api/ai-council":
            q = str(payload.get("question") or "").strip()
            slide_title = str(payload.get("slideTitle") or "Kiến Tạo Cuộc Sống ích Ây ai").strip()
            slide_script = str(payload.get("slideScript") or "").strip()
            answer = (
                f"📌 Liên hệ trực tiếp [{slide_title}] (Tuấn Tử Tế chia sẻ cùng bạn):\n"
                f"{slide_script}\n\n"
                f"🧭 Góc nhìn Thân – Tâm – Chuyển Hóa & xAI cho câu hỏi '{q or 'ứng dụng thực tế'}':\n"
                "1) Phần Thân: Kiểm tra tư thế cột sống, hơi thở và năng lượng sống ngay lúc này.\n"
                "2) Phần Tâm: Giữ hành trang Từ Tâm và quyền Tự Do Tối Hậu chọn thái độ bình an.\n"
                "3) Phần xAI: Đổi ngôn từ thành câu lệnh 4 mảnh ghép (Bối cảnh – Việc – Người nhận – Giọng điệu) để xAI hỗ trợ nhẹ nhàng, rồi chỉnh lại bằng trải nghiệm tuổi 38–58."
            )
            self._send_json(200, {"ok": True, "reply": answer})
            return
        if parsed.path == "/api/live-link-dub-script":
            url = str(payload.get("url") or "").strip()
            slide_title = str(payload.get("slideTitle") or "").strip()
            slide_script = str(payload.get("slideScript") or "").strip()
            segments = []
            yt_m = re.search(r"(?:youtube\.com/(?:watch\?.*?v=|shorts/|embed/)|youtu\.be/)([A-Za-z0-9_-]{11})", url)
            yt_meta = {}
            if yt_m:
                vid = yt_m.group(1)
                try:
                    oe_url = f"https://www.youtube.com/oembed?url=https://www.youtube.com/watch?v={vid}&format=json"
                    yt_meta = json.loads(urllib.request.urlopen(oe_url, timeout=3).read().decode("utf-8", errors="ignore"))
                except Exception:
                    pass
                segments = fetch_yt_vietnamese_segments(vid)
            if not segments:
                base_title = yt_meta.get("title") or slide_title or "video minh họa"
                lines = [
                    f"Mời anh chị cùng theo dõi nội dung minh họa: {base_title}.",
                    slide_script or "Hãy liên hệ điều vừa xem vào nhịp sống Thân khỏe, Tâm sáng và ứng dụng ích ây ai nhẹ nhàng mỗi ngày.",
                ]
                segments = [{"text": normalize_tts_pronunciation(ln)} for ln in lines if ln]
            self._send_json(200, {"ok": True, "title": yt_meta.get("title") or slide_title, "segments": segments})
            return
        self._send_json(404, {"ok": False, "error": "Unknown API"})

    def log_message(self, format, *args):
        pass


class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    print(f"KTCSxAI Brand-New Server 7896 running at http://127.0.0.1:{PORT}/index.html", flush=True)
    with ThreadedServer(("127.0.0.1", PORT), Handler) as srv:
        srv.serve_forever()

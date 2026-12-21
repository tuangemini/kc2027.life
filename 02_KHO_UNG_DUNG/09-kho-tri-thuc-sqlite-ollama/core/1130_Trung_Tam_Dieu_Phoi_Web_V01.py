# -*- coding: utf-8 -*-
r"""
1130_Trung_Tam_Dieu_Phoi_Web_V01.py
Trung Tam Dieu Phoi He Sinh Thai Tu Hanh KTCS xAI (Cong 7897) & Phong Chieu 2-Luong.

Kien truc chuan Quyet dinh #5:
  - ThreadingHTTPServer (allow_reuse_address = True)
  - Day du GET, HEAD, CORS, Range 206 byte-range streaming cho MP4 va WebM, Cache-Control: no-store
  - Giao dien HTML5 UTF-8 de doc tren dien thoai lan may chieu, khoa tu mo coi (\u00a0 + text-wrap: balance)
  - Phong Chieu song song WebM (VP8 + Opus) + MP4 (H.264 High@L4.1 + AAC 48kHz) + Poster
  - O thu nghiem Tri Tue Ca Nhan Hoa (Personalized) vs Luong Tam Thoi (Ephemeral)
  - Tich hop dung khan cap Ctrl + Shift + Q va co STOP_NOW.flag
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import mimetypes
import os
import re
import threading
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

# Nap cac module 1130
_DIR = Path(__file__).resolve().parent


def _load_mod(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, _DIR / filename)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


core = _load_mod("ktcs_core_1130", "1130_Kho_Tri_Thuc_Va_Dieu_Phoi_V01.py")
film = _load_mod("ktcs_film_1130", "1130_Xuong_Phim_Tu_Hoc_CPU_V01.py")
bridge = _load_mod("ktcs_bridge_1130", "1130_Ket_Noi_Da_Kenh_KTCS_V01.py")

MEDIA_MAP: dict[str, Path] = {
    film.OUT_MP4.name: film.OUT_MP4,
    film.OUT_WEBM.name: film.OUT_WEBM,
    film.OUT_POSTER.name: film.OUT_POSTER,
}

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>KTCS xAI • Trung Tâm Hệ Sinh Thái Tự Hành • Tuấn Tử Tế</title>
  <style>
    :root {
      --bg: #0b111e;
      --card: #121c30;
      --border: #243554;
      --text: #f5f7fb;
      --muted: #b6c3da;
      --gold: #ffe082;
      --cream: #fff3d6;
      --mint: #4ade80;
      --sky: #38bdf8;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0; padding: 18px;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: radial-gradient(circle at top, #15223d 0%, var(--bg) 65%);
      color: var(--text); line-height: 1.55;
    }
    .wrap { max-width: 1120px; margin: 0 auto; }
    header {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 16px; padding: 20px 24px; margin-bottom: 18px;
    }
    h1 {
      margin: 0 0 8px 0; font-size: clamp(22px, 3vw, 32px);
      color: var(--gold); text-wrap: balance;
    }
    .sub { margin: 0; color: var(--cream); font-size: 16px; }
    .quick-links {
      display: flex; flex-wrap: wrap; gap: 10px; margin-top: 14px;
    }
    .btn {
      display: inline-flex; align-items: center; gap: 8px;
      padding: 10px 16px; border-radius: 10px; text-decoration: none;
      font-weight: 600; font-size: 15px; border: 1px solid var(--border);
      background: #1a2844; color: var(--text); cursor: pointer;
    }
    .btn:hover { background: #23375d; border-color: var(--sky); }
    .btn.primary { background: #14532d; border-color: var(--mint); color: #ecfdf5; }
    .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px; }
    .card {
      background: var(--card); border: 1px solid var(--border);
      border-radius: 14px; padding: 18px;
    }
    .card h2 { margin: 0 0 10px 0; font-size: 19px; color: var(--gold); text-wrap: balance; }
    .badge {
      display: inline-block; padding: 3px 9px; border-radius: 999px;
      font-size: 12px; font-weight: 700; background: #14532d; color: #bbf7d0;
    }
    .badge.warn { background: #78350f; color: #fde68a; }
    video {
      width: 100%; max-width: 854px; aspect-ratio: 16 / 9;
      display: block; margin: 0 auto; border-radius: 12px; background: #000;
      border: 1px solid var(--border);
    }
    .row { display: flex; justify-content: space-between; gap: 8px; padding: 6px 0; border-bottom: 1px dashed #22304c; font-size: 14px; }
    .row:last-child { border-bottom: none; }
    textarea, select {
      width: 100%; background: #0d1526; color: var(--text);
      border: 1px solid var(--border); border-radius: 10px; padding: 10px;
      font-family: inherit; font-size: 15px; margin-bottom: 10px;
    }
    pre {
      background: #0a101d; border: 1px solid #1e2c47; border-radius: 10px;
      padding: 12px; white-space: pre-wrap; word-break: break-word; font-size: 14px; color: var(--cream);
    }
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <h1>Hệ Sinh Thái Tự Hành KTCSxAI • Tuấn Tử&nbsp;Tế</h1>
      <p class="sub">Dành cho học viên 38–58 tuổi: Từ áp lực lo toan sang khỏe Thân (Vrace 05:30), an Tâm &amp; sáng Trí làm chủ AI nhàn&nbsp;thân.</p>
      <div class="quick-links">
        <a class="btn primary" href="http://127.0.0.1:8765/" target="_blank">Workspace MCP (8765)</a>
        <a class="btn" href="http://127.0.0.1:7893/" target="_blank">Zalo OA +8493333369 (7893)</a>
        <a class="btn" href="http://127.0.0.1:7895/" target="_blank">Soạn Bài Giảng Phổ Thông (7895)</a>
        <a class="btn" href="http://127.0.0.1:7890/" target="_blank">Website KTCS xAI (7890)</a>
        <a class="btn" href="/api/health" target="_blank">Kiểm Tra Health JSON</a>
      </div>
    </header>

    <div class="card" style="margin-bottom: 16px;">
      <h2>Phòng Chiếu Phim Tự Học CPU-Only (2 Luồng WebM &amp; MP4)</h2>
      <video id="player" controls preload="metadata" playsinline poster="/media/__POSTER__?v=1130">
        <source src="/media/__WEBM__?v=1130" type="video/webm">
        <source src="/media/__MP4__?v=1130" type="video/mp4">
      </video>
      <div style="margin-top:10px; display:flex; flex-wrap:wrap; gap:10px; align-items:center;">
        <button class="btn" onclick="seekTo(2)">Tua 02s (Cảnh 1)</button>
        <button class="btn" onclick="seekTo(12)">Tua 12s (Tuấn Tử Tế)</button>
        <button class="btn" onclick="seekTo(22)">Tua 22s (Di sản KTCSxAI)</button>
        <a class="btn" href="/media/__MP4__?v=1130" target="_blank">Mở Thẳng MP4 (High@L4.1)</a>
        <span id="vidMeta" style="color:var(--muted); font-size:14px;">Đang tải thông tin video...</span>
      </div>
    </div>

    <div class="grid">
      <div class="card">
        <h2>Cấu Hình CPU-Only &amp; Quỹ $300 Cloud</h2>
        <div id="hwPanel">Đang tải...</div>
      </div>

      <div class="card">
        <h2>Kho Tri Thức Tự Học SQLite</h2>
        <div id="lessonsPanel">Đang tải...</div>
      </div>

      <div class="card">
        <h2>Đa Kênh An Toàn (Facebook / Zalo / MCP)</h2>
        <div id="channelsPanel">Đang tải...</div>
      </div>
    </div>

    <div class="card" style="margin-top: 16px;">
      <h2>Thử Nghiệm Trí Tuệ Cá Nhân Hóa vs. Luồng Tạm Thời (Ephemeral)</h2>
      <select id="chatMode">
        <option value="personalized">Luồng Cá Nhân Hóa (Đọc bối cảnh SQLite + Ghi log 0$)</option>
        <option value="ephemeral">Luồng Tạm Thời Riêng Tư (Không đọc/lưu vào SQLite)</option>
      </select>
      <textarea id="chatPrompt" rows="2">Gợi ý lời nhắn động viên học viên 45 tuổi chạy bộ sáng Vrace 05:30 và học AI tối thứ Tư.</textarea>
      <button class="btn primary" onclick="sendChat()">Gửi Yêu Cầu (CPU-Only)</button>
      <pre id="chatOut">Kết quả sẽ hiển thị tại đây...</pre>
    </div>
  </div>

  <script>
    const v = document.getElementById('player');
    function seekTo(sec) {
      if (!isNaN(v.duration)) {
        v.currentTime = Math.min(sec, Math.max(0, v.duration - 0.5));
        v.play().catch(() => {});
      }
    }
    v.addEventListener('loadedmetadata', () => {
      document.getElementById('vidMeta').textContent =
        `Sẵn sàng: ${v.videoWidth}x${v.videoHeight} • Thời lượng ${v.duration.toFixed(1)}s`;
    });

    async function loadDashboard() {
      const [hRes, lRes, dRes] = await Promise.all([
        fetch('/api/health').then(r => r.json()),
        fetch('/api/lessons').then(r => r.json()),
        fetch('/api/dryrun').then(r => r.json())
      ]);
      const hw = hRes.hardware || {};
      const bg = hRes.budget || {};
      document.getElementById('hwPanel').innerHTML = `
        <div class="row"><span>CPU / Luồng FFmpeg</span><strong>${hw.cpu_logical_threads} luồng (${hw.recommended_ffmpeg_threads} FFmpeg)</strong></div>
        <div class="row"><span>RAM / Màn hình</span><strong>${hw.ram_gb} GB • ${hw.display_resolution}</strong></div>
        <div class="row"><span>Ollama CPU-Only</span><span class="badge">${hw.ollama_online ? hw.ollama_model : 'Offline'}</span></div>
        <div class="row"><span>Tín dụng $300 Cloud</span><span class="badge">Đã dùng $${bg.spent_usd} (Còn $${bg.remaining_usd})</span></div>
      `;
      const ls = (lRes.lessons || []).slice(0, 4).map(it =>
        `<div class="row"><span><b>${it.title}</b><br><small style="color:var(--muted)">${it.lesson.slice(0,95)}...</small></span></div>`
      ).join('');
      document.getElementById('lessonsPanel').innerHTML = ls;

      const fb = dRes.facebook_reels_dry_run || {};
      const za = dRes.zalo_oa_7893 || {};
      const mc = dRes.workspace_mcp_8765 || {};
      document.getElementById('channelsPanel').innerHTML = `
        <div class="row"><span>Facebook Reels Dry-Run</span><span class="badge">${fb.queue_count || 0} clip sẵn sàng</span></div>
        <div class="row"><span>Zalo OA (+8493333369)</span><span class="badge">HTTP ${za.health_status || 0} • ${(za.keywords_verified||[]).length} từ khóa</span></div>
        <div class="row"><span>Workspace MCP (8765)</span><span class="badge">${mc.mcp_tools_count || 0} tools • Ephemeral Δ=${mc.ephemeral_row_delta}</span></div>
        <div class="row"><span>Giáo Án Phổ Thông (7895)</span><span class="badge">HTTP ${(dRes.website_and_giao_an_7895||{}).giao_an_7895_status || 0}</span></div>
      `;
    }

    async function sendChat() {
      const mode = document.getElementById('chatMode').value;
      const prompt = document.getElementById('chatPrompt').value;
      document.getElementById('chatOut').textContent = 'Đang xử lý...';
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({mode, prompt})
      }).then(r => r.json());
      document.getElementById('chatOut').textContent = JSON.stringify(res, null, 2);
    }

    loadDashboard().catch(err => console.error(err));
  </script>
</body>
</html>
"""


class KTCSHubHandler(BaseHTTPRequestHandler):
    """HTTP Handler ho tro GET, HEAD, CORS, Range 206 va Cache-Control: no-store."""

    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_common_headers(self, content_type: str, content_length: int, extra: dict[str, str] | None = None) -> None:
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(content_length))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, Range")
        self.send_header("Cache-Control", "no-store, no-cache, must-revalidate, max-age=0")
        self.send_header("Accept-Ranges", "bytes")
        if extra:
            for k, v in extra.items():
                self.send_header(k, v)

    def _send_json(self, code: int, payload: Any, head_only: bool = False) -> None:
        body = json.dumps(payload, ensure_ascii=False, indent=2).encode("utf-8")
        self.send_response(code)
        self._send_common_headers("application/json; charset=utf-8", len(body))
        self.end_headers()
        if not head_only:
            self.wfile.write(body)

    def _serve_media(self, filename: str, head_only: bool = False) -> None:
        file_path = MEDIA_MAP.get(filename)
        if not file_path or not file_path.exists():
            self._send_json(404, {"ok": False, "error": f"Media not found: {filename}"}, head_only=head_only)
            return

        total = file_path.stat().st_size
        ctype, _ = mimetypes.guess_type(str(file_path))
        if filename.endswith(".webm"):
            ctype = "video/webm"
        elif filename.endswith(".mp4"):
            ctype = "video/mp4"
        elif not ctype:
            ctype = "application/octet-stream"

        range_header = self.headers.get("Range")
        if range_header:
            m = re.match(r"bytes=(\d*)-(\d*)", range_header.strip())
            if not m:
                self.send_response(416)
                self._send_common_headers("text/plain", 0, {"Content-Range": f"bytes */{total}"})
                self.end_headers()
                return
            start = int(m.group(1)) if m.group(1) else 0
            end = int(m.group(2)) if m.group(2) else min(total - 1, start + 1024 * 1024 - 1)
            if start >= total or end < start:
                self.send_response(416)
                self._send_common_headers("text/plain", 0, {"Content-Range": f"bytes */{total}"})
                self.end_headers()
                return
            end = min(end, total - 1)
            length = end - start + 1
            self.send_response(206)
            self._send_common_headers(ctype, length, {"Content-Range": f"bytes {start}-{end}/{total}"})
            self.end_headers()
            if not head_only:
                with open(file_path, "rb") as f:
                    f.seek(start)
                    remaining = length
                    while remaining > 0:
                        chunk = f.read(min(65536, remaining))
                        if not chunk:
                            break
                        self.wfile.write(chunk)
                        remaining -= len(chunk)
            return

        self.send_response(200)
        self._send_common_headers(ctype, total)
        self.end_headers()
        if not head_only:
            with open(file_path, "rb") as f:
                for chunk in iter(lambda: f.read(65536), b""):
                    self.wfile.write(chunk)

    def do_OPTIONS(self) -> None:
        self.send_response(204)
        self._send_common_headers("text/plain", 0)
        self.end_headers()

    def _handle_get_head(self, head_only: bool) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path

        if path == "/" or path == "/index.html":
            html = (
                HTML_PAGE.replace("__MP4__", film.OUT_MP4.name)
                .replace("__WEBM__", film.OUT_WEBM.name)
                .replace("__POSTER__", film.OUT_POSTER.name)
            ).encode("utf-8")
            self.send_response(200)
            self._send_common_headers("text/html; charset=utf-8", len(html))
            self.end_headers()
            if not head_only:
                self.wfile.write(html)
            return

        if path == "/api/health":
            projects = core.sync_ecosystem_registry()
            payload = {
                "ok": True,
                "server": "ktcs-trung-tam-he-sinh-thai-v01",
                "port": 7897,
                "hardware": core.audit_system_cpu_display(),
                "budget": core.get_budget_summary(),
                "ecosystem_online": sum(1 for p in projects if str(p["service_status"]).startswith("http_2")),
                "ecosystem_disk_ok": sum(1 for p in projects if p["exists_on_disk"]),
                "film_mp4_ready": film.OUT_MP4.exists(),
                "film_webm_ready": film.OUT_WEBM.exists(),
            }
            self._send_json(200, payload, head_only=head_only)
            return

        if path == "/api/lessons":
            self._send_json(200, {"ok": True, "lessons": core.query_lessons("", limit=12)}, head_only=head_only)
            return

        if path == "/api/dryrun":
            self._send_json(200, bridge.run_all_dry_run(), head_only=head_only)
            return

        if path.startswith("/media/"):
            fname = urllib.parse.unquote(path[len("/media/") :])
            self._serve_media(fname, head_only=head_only)
            return

        self._send_json(404, {"ok": False, "error": "Not found"}, head_only=head_only)

    def do_GET(self) -> None:
        self._handle_get_head(head_only=False)

    def do_HEAD(self) -> None:
        self._handle_get_head(head_only=True)

    def do_POST(self) -> None:
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/api/chat":
            self._send_json(404, {"ok": False, "error": "Not found"})
            return
        clen = int(self.headers.get("Content-Length", "0") or 0)
        raw = self.rfile.read(clen).decode("utf-8", errors="ignore") if clen > 0 else "{}"
        try:
            body = json.loads(raw)
        except Exception:
            self._send_json(400, {"ok": False, "error": "Invalid JSON"})
            return
        mode = str(body.get("mode", "personalized"))
        prompt = str(body.get("prompt", "")).strip() or "Gợi ý nhẹ nhàng cho người 45 tuổi."
        res = core.smart_generate_text(prompt, mode=mode)
        self._send_json(200, res)


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def serve(host: str = "127.0.0.1", port: int = 7897) -> None:
    core.init_db()
    stopper = core.EmergencyStopController()
    httpd = ReusableThreadingHTTPServer((host, port), KTCSHubHandler)
    httpd.timeout = 1.0
    print(f"[KTCS Hub 7897] Dang phuc vu tai http://{host}:{port}/ (Ctrl+Shift+Q hoac Ctrl+C de dung)", flush=True)

    def watch_stop() -> None:
        while True:
            stopped, reason = stopper.check()
            if stopped:
                print(f"[STOP] {reason}", flush=True)
                httpd.shutdown()
                break
            threading.Event().wait(0.8)

    t = threading.Thread(target=watch_stop, daemon=True)
    t.start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


def main() -> int:
    parser = argparse.ArgumentParser(description="KTCS xAI Web Master Hub & Dual-Stream Cinema (Port 7897)")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=7897)
    args = parser.parse_args()
    serve(args.host, args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

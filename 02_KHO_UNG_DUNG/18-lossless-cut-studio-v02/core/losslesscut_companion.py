# -*- coding: utf-8 -*-
"""
losslesscut_companion.py — KTCS LosslessCut Companion V02 (Cong 8105)
Bao toan 100% loi goc LosslessCut.exe v3.70.2 (chinh hang, khong sua app.asar),
dong thoi boc ao Kien Truc Tang Bang Troi 2 Che Do voi:
- Nut mo thang LosslessCut.exe Desktop Portable
- 5 Preset FFmpeg Lossless thuc chien (xuat mac dinh ve D:\\Video\\)
- Che do Chuyen Sau: ffprobe soi codec/track, cat -ss/-to, remux, tach am thanh, xoay metadata,
  phat hien khoang lang, chup thumbnail, copy lenh FFmpeg that
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

# === KTCS PORTABLE PATHS V3 (Khong hardcode duong dan may chu so huu) ===
from pathlib import Path as _KTCSPath
_KTCS_CORE_DIR = _KTCSPath(__file__).resolve().parent
_KTCS_APP_DIR = _KTCS_CORE_DIR.parent
if os.environ.get("KTCS_SECRET_DIR"):
    _KTCS_SECRET_BASE = _KTCSPath(os.environ["KTCS_SECRET_DIR"])
elif _KTCS_APP_DIR.parent.name == "02_KHO_UNG_DUNG":
    _KTCS_SECRET_BASE = _KTCS_APP_DIR.parent.parent.parent / "KTCS_BI_MAT_CA_NHAN"
else:
    _KTCS_SECRET_BASE = _KTCS_APP_DIR.parent / "KTCS_BI_MAT_CA_NHAN"
_KTCS_SECRET_BASE.mkdir(parents=True, exist_ok=True)
_KTCS_VIDEO_DIR = _KTCSPath(os.environ["KTCS_VIDEO_DIR"]) if os.environ.get("KTCS_VIDEO_DIR") else (_KTCSPath(str(_KTCS_VIDEO_DIR)) if _KTCSPath("D:/").exists() else (_KTCSPath.home() / "Videos" / "KTCS_Video"))
_KTCS_VIDEO_DIR.mkdir(parents=True, exist_ok=True)
ROOT = str(_KTCS_APP_DIR)
sys.path.insert(0, str(_KTCS_CORE_DIR))
from ktcs_iceberg_shared import ICEBERG_CSS, build_shared_js, build_topbar_html

PORT = int(os.environ.get("KTCS_PORT", "8105"))
LC_DIR = str(_KTCS_APP_DIR / "portable_bin")
LC_EXE = os.path.join(LC_DIR, "LosslessCut.exe")
FFMPEG_BIN = os.path.join(LC_DIR, "resources", "ffmpeg.exe")
FFPROBE_BIN = os.path.join(LC_DIR, "resources", "ffprobe.exe")
if not os.path.exists(FFMPEG_BIN):
    FFMPEG_BIN = "ffmpeg"
if not os.path.exists(FFPROBE_BIN):
    FFPROBE_BIN = "ffprobe"
OUT_DIR = str(_KTCS_VIDEO_DIR)
os.makedirs(OUT_DIR, exist_ok=True)

TOPBAR = build_topbar_html(
    "losslesscut",
    "🎬 LosslessCut Studio V02",
    "Bản gốc v3.70.2 Portable + 5 Preset FFmpeg Lossless • Cổng 8105",
)
SHARED_JS = build_shared_js(
    "losslesscut",
    "❓ Hướng Dẫn 60 Giây — LosslessCut Studio",
    [
        "Bấm nút lớn <b>🚀 Mở LosslessCut Desktop Chính Hãng (v3.70.2)</b> để dùng trọn bộ 100% giao diện timeline gốc của tác giả mifi.",
        "Ở <b>🟢 Chế Độ Nhàn Thân</b>, dùng <b>5 Preset nấu sẵn</b> để cắt giữ nét 100%, chuyển vỏ MKV→MP4, tách MP3, chụp thumbnail hoặc mở thẳng thư mục xuất <code>D:\\Video\\</code>.",
        "Bật <b>⚙️ Chuyên Sâu</b> để soi thông số <code>ffprobe</code>, cắt theo giây chính xác <code>-ss / -to</code>, xoay video không render lại, phát hiện khoảng lặng và copy câu lệnh FFmpeg thật.",
    ],
    "Chào mừng bạn đến với LosslessCut Studio bản đầy đủ. Toàn bộ lõi gốc phiên bản ba chấm bảy mươi chấm hai được giữ nguyên một trăm phần trăm. Bạn có thể bấm mở thẳng ứng dụng desktop chính hãng, hoặc dùng năm mẫu cắt ghép không giảm chất lượng ngay trên trình duyệt, mọi video thành phẩm tự động lưu gọn vào ổ D thư mục Video.",
)

PAGE_HTML = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>KTCS LosslessCut Studio V02 — Cắt Video Không Giảm Nét (8105)</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' fill='%23143a75'/><text x='32' y='44' text-anchor='middle' font-size='34'>🎬</text></svg>">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>
{ICEBERG_CSS}
pre.cmd-box {{ background:#0f2342; color:#fde68a; padding:0.9rem; border-radius:12px; overflow-x:auto; font-size:0.86rem; white-space:pre-wrap; }}
</style>
</head>
<body>
{TOPBAR}
<div class="ktcs-wrap">
  <section class="ktcs-hero">
    <h1>Cắt Ghép Video Siêu Tốc — Giữ&nbsp;100% Độ Nét&nbsp;Gốc</h1>
    <p>Lõi chính hãng <strong>LosslessCut v3.70.2 Portable</strong> (<code>ffmpeg.exe</code> + <code>ffprobe.exe</code> tích hợp). Mọi đầu ra mặc định lưu sang <strong>D:\\Video\\</strong> an toàn cho ổ C:\\!</p>
    <div style="display:flex;justify-content:center;gap:0.7rem;flex-wrap:wrap;margin-top:0.85rem;">
      <button class="ktcs-btn" onclick="launchLC()">🚀 Mở LosslessCut Desktop Chính Hãng (v3.70.2)</button>
      <button class="ktcs-btn ktcs-btn-emerald" onclick="openDir('D:\\\\Video')">📂 Mở Thư Mục Xuất D:\\Video\\</button>
      <button class="ktcs-btn ktcs-btn-sec" onclick="openDir('D:\\\\Google Antigravity\\\\KTCS_6_Tinh_Hoa_Toan_Cau\\\\01_LOI_CHUAN\\\\core\\\\lossless-cut')">📁 Mở Thư Mục Lõi Gốc</button>
    </div>
  </section>

  <!-- 5 PRESET MÓN ĂN NẤU SẴN -->
  <section class="ktcs-presets">
    <article class="ktcs-preset"><span class="ktcs-badge">Preset 1 • Cắt nhanh</span><h3>✂️ Cắt Đoạn Giữ Nét 100%</h3><p>Sinh sẵn câu lệnh &amp; chạy FFmpeg <code>-c copy</code> cắt đúng đoạn bạn chọn không render lại.</p><button class="ktcs-btn" onclick="usePreset('cut')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset"><span class="ktcs-badge">Preset 2 • Đổi vỏ</span><h3>🔄 Chuyển MKV / MOV → MP4</h3><p>Đổi định dạng gửi Zalo/YouTube trong 2 giây giữ nguyên chất lượng gốc.</p><button class="ktcs-btn" onclick="usePreset('remux')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset"><span class="ktcs-badge">Preset 3 • Âm thanh</span><h3>🎵 Tách Riêng Audio MP3</h3><p>Tách sạch giọng giảng từ video Zoom để nghe lại khi đi bộ buổi sáng.</p><button class="ktcs-btn" onclick="usePreset('audio')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset only-pro"><span class="ktcs-badge ktcs-badge-gold">Preset 5 • Thumbnail</span><h3>🖼️ Chụp Khung Hình Đẹp JPG</h3><p>Lấy ảnh sắc nét làm bìa YouTube / Facebook ngay tại giây bạn chọn.</p><button class="ktcs-btn" onclick="usePreset('snap')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset only-pro"><span class="ktcs-badge ktcs-badge-gold">Preset 6 • Tự động</span><h3>🔇 Phát Hiện Khoảng Lặng</h3><p>Tự quét mốc thời gian im lặng để cắt gọn bài giảng Zoom dài.</p><button class="ktcs-btn" onclick="usePreset('silence')">✨ Chạy Thử Mẫu Ngay</button></article>
  </section>

  <!-- CHUYÊN SÂU: FFPROBE + THỰC THI FFMPEG THẬT -->
  <section class="ktcs-card">
    <h2>⚙️ Bàn Điều Khiển FFmpeg / FFprobe Lossless (Xuất về D:\\Video\\)</h2>
    <div class="ktcs-row">
      <div><label class="ktcs-lbl">Đường dẫn video nguồn trên máy tính:</label><input class="ktcs-in" id="vPath" placeholder="VD: D:\\Video\\bai_giang.mp4"></div>
      <div><label class="ktcs-lbl">Thao tác:</label>
        <select class="ktcs-in" id="vOp" onchange="buildCmd()">
          <option value="cut">✂️ Cắt đoạn (-ss / -to, -c copy)</option>
          <option value="remux">🔄 Đổi vỏ sang MP4 (Remux)</option>
          <option value="audio">🎵 Tách âm thanh MP3</option>
          <option value="strip_audio">🔇 Tắt âm thanh (Mute copy)</option>
          <option value="rotate90">🔄 Xoay metadata 90°</option>
          <option value="snap">🖼️ Chụp khung hình JPG</option>
          <option value="silence">🔇 Phát hiện khoảng lặng</option>
        </select>
      </div>
      <div><label class="ktcs-lbl">Từ giây (Start, VD: 00:00:10):</label><input class="ktcs-in" id="vStart" value="00:00:05" oninput="buildCmd()"></div>
      <div><label class="ktcs-lbl">Đến giây (End, VD: 00:01:00):</label><input class="ktcs-in" id="vEnd" value="00:00:35" oninput="buildCmd()"></div>
    </div>
    <div style="display:flex;gap:0.6rem;flex-wrap:wrap;margin-top:0.8rem;">
      <button class="ktcs-btn" onclick="runOp()">⚡ Thực Thi Thật Tại Máy</button>
      <button class="ktcs-btn ktcs-btn-sec only-pro" onclick="probeVideo()">🔍 Soi Codec (ffprobe)</button>
      <button class="ktcs-btn ktcs-btn-sec only-pro" onclick="copyCmd()">📋 Copy Lệnh FFmpeg</button>
    </div>
    <pre class="cmd-box only-pro" id="cmdPreview"></pre>
    <div id="lcStatus" class="ktcs-status"></div>
    <pre class="cmd-box" id="probeOut" style="display:none;max-height:340px;overflow:auto;"></pre>
  </section>
</div>

{SHARED_JS}
<script>
function showSt(m, err=false){{ const el=document.getElementById('lcStatus'); el.style.display='block'; el.className='ktcs-status'+(err?' err':''); el.textContent=m; }}
function buildCmd() {{
  const p = document.getElementById('vPath').value.trim() || 'D:\\\\Video\\\\input.mp4';
  const op = document.getElementById('vOp').value;
  const s = document.getElementById('vStart').value.trim() || '00:00:00';
  const e = document.getElementById('vEnd').value.trim() || '00:00:30';
  const map = {{
    cut: `ffmpeg -i "${{p}}" -ss ${{s}} -to ${{e}} -c copy "D:\\\\Video\\\\KTCS_Cut.mp4"`,
    remux: `ffmpeg -i "${{p}}" -c copy -movflags +faststart "D:\\\\Video\\\\KTCS_Remux.mp4"`,
    audio: `ffmpeg -i "${{p}}" -vn -acodec libmp3lame -q:a 2 "D:\\\\Video\\\\KTCS_Audio.mp3"`,
    strip_audio: `ffmpeg -i "${{p}}" -c:v copy -an "D:\\\\Video\\\\KTCS_Muted.mp4"`,
    rotate90: `ffmpeg -i "${{p}}" -c copy -metadata:s:v:0 rotate=90 "D:\\\\Video\\\\KTCS_Rotate90.mp4"`,
    snap: `ffmpeg -ss ${{s}} -i "${{p}}" -frames:v 1 -q:v 2 "D:\\\\Video\\\\KTCS_Thumbnail.jpg"`,
    silence: `ffmpeg -i "${{p}}" -af silencedetect=noise=-30dB:d=1.2 -f null -`
  }};
  document.getElementById('cmdPreview').textContent = map[op] || '';
}}
function usePreset(op) {{
  document.getElementById('vOp').value = op;
  buildCmd();
  window.ktcsToast('✨ Đã nạp Preset "' + op + '" — nhập đường dẫn video hoặc bấm Mở LosslessCut Desktop!');
}}
function copyCmd() {{ navigator.clipboard.writeText(document.getElementById('cmdPreview').textContent); window.ktcsToast('📋 Đã copy lệnh FFmpeg thật!'); }}
async function launchLC() {{
  const d = await (await fetch('/api/launch', {{method:'POST'}})).json();
  showSt(d.ok ? '🚀 Đã mở LosslessCut v3.70.2 Desktop chính hãng!' : '❌ '+d.error, !d.ok);
}}
async function openDir(path) {{
  await fetch('/api/open-folder', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify({{path}})}});
}}
async function probeVideo() {{
  const path = document.getElementById('vPath').value.trim();
  if(!path) return showSt('Hãy nhập đường dẫn file video trên máy tính (VD: D:\\\\Video\\\\demo.mp4).', true);
  const d = await (await fetch('/api/probe', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify({{path}})}})).json();
  if(!d.ok) return showSt('❌ ' + d.error, true);
  const out = document.getElementById('probeOut'); out.style.display='block'; out.textContent = d.output;
  showSt('✅ Đã soi xong thông số kỹ thuật ffprobe!');
}}
async function runOp() {{
  const path = document.getElementById('vPath').value.trim();
  if(!path) return showSt('Hãy nhập đường dẫn video nguồn (hoặc dùng nút Mở LosslessCut Desktop để kéo thả file trực tiếp).', true);
  const d = await (await fetch('/api/run', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify({{
    path, op:document.getElementById('vOp').value, start:document.getElementById('vStart').value, end:document.getElementById('vEnd').value
  }})}})).json();
  showSt(d.message || d.error, !d.ok);
  if(d.output) {{ const o=document.getElementById('probeOut'); o.style.display='block'; o.textContent=d.output; }}
}}
buildCmd();
</script>
</body>
</html>
"""


class LosslessCutV02Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_HEAD(self):
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()

    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/favicon.ico":
            self.send_response(204); self.end_headers(); return
        if p in ("/api/health", "/health"):
            return self._send_json({"ok": True, "app": "KTCS LosslessCut Studio V02", "port": PORT, "exe_ready": os.path.exists(LC_EXE), "iceberg": True})
        raw = PAGE_HTML.encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        d = json.loads(self.rfile.read(length).decode("utf-8")) if length else {}
        p = urlparse(self.path).path
        if p == "/api/launch":
            if os.path.exists(LC_EXE):
                subprocess.Popen([LC_EXE], cwd=LC_DIR)
                return self._send_json({"ok": True})
            return self._send_json({"ok": False, "error": "Không tìm thấy LosslessCut.exe"}, 404)
        if p == "/api/open-folder":
            t = d.get("path", OUT_DIR)
            if os.path.exists(t):
                subprocess.Popen(["explorer.exe", os.path.normpath(t)])
                return self._send_json({"ok": True})
            return self._send_json({"ok": False, "error": "Không tìm thấy thư mục"}, 404)
        if p == "/api/probe":
            src = d.get("path", "")
            if not os.path.exists(src):
                return self._send_json({"ok": False, "error": "Tệp video không tồn tại: " + src}, 404)
            r = subprocess.run([FFPROBE_BIN, "-v", "quiet", "-print_format", "json", "-show_format", "-show_streams", src], capture_output=True, text=True, timeout=20)
            return self._send_json({"ok": r.returncode == 0, "output": r.stdout or r.stderr})
        if p == "/api/run":
            src = d.get("path", "")
            if not os.path.exists(src):
                return self._send_json({"ok": False, "error": "Tệp video không tồn tại: " + src}, 404)
            op = d.get("op", "cut"); s = d.get("start", "00:00:00"); e = d.get("end", "00:00:30")
            base = os.path.splitext(os.path.basename(src))[0]
            if op == "cut":
                out = os.path.join(OUT_DIR, f"{base}_KTCS_Cut.mp4"); cmd = [FFMPEG_BIN, "-y", "-i", src, "-ss", s, "-to", e, "-c", "copy", out]
            elif op == "remux":
                out = os.path.join(OUT_DIR, f"{base}_KTCS_Remux.mp4"); cmd = [FFMPEG_BIN, "-y", "-i", src, "-c", "copy", "-movflags", "+faststart", out]
            elif op == "audio":
                out = os.path.join(OUT_DIR, f"{base}_KTCS_Audio.mp3"); cmd = [FFMPEG_BIN, "-y", "-i", src, "-vn", "-acodec", "libmp3lame", "-q:a", "2", out]
            elif op == "strip_audio":
                out = os.path.join(OUT_DIR, f"{base}_KTCS_Muted.mp4"); cmd = [FFMPEG_BIN, "-y", "-i", src, "-c:v", "copy", "-an", out]
            elif op == "rotate90":
                out = os.path.join(OUT_DIR, f"{base}_KTCS_Rot90.mp4"); cmd = [FFMPEG_BIN, "-y", "-i", src, "-c", "copy", "-metadata:s:v:0", "rotate=90", out]
            elif op == "snap":
                out = os.path.join(OUT_DIR, f"{base}_KTCS_Thumb.jpg"); cmd = [FFMPEG_BIN, "-y", "-ss", s, "-i", src, "-frames:v", "1", "-q:v", "2", out]
            else:
                out = ""; cmd = [FFMPEG_BIN, "-i", src, "-af", "silencedetect=noise=-30dB:d=1.2", "-f", "null", "-"]
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
            return self._send_json({"ok": r.returncode == 0, "message": f"✅ Hoàn tất! Đầu ra: {out}" if r.returncode == 0 and out else ("✅ Đã quét khoảng lặng!" if r.returncode == 0 else "Lỗi FFmpeg"), "output": (r.stderr or r.stdout)[-2500:]})
        return self._send_json({"error": "Not found"}, 404)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), LosslessCutV02Handler)
    print(f"KTCS LosslessCut Companion V02 running at http://127.0.0.1:{PORT}")
    server.serve_forever()

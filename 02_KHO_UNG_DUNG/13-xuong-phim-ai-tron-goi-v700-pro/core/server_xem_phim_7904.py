# -*- coding: utf-8 -*-
import http.server
import os
import re
import socketserver
import subprocess
import urllib.parse
from pathlib import Path

PORT = 7904
BASE_DIR = Path(__file__).resolve().parent / "player_web"
MP4_PATH = Path(r"D:\Video\KTCS_xAI_Moi_San_Xuat\20261215\Video_Ngan\KTCSxAI\20261215_KTCSxAI_Vung_Tam_Sang_Tao_4Phut_V01.mp4")


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(BASE_DIR), **kwargs)

    def log_message(self, fmt, *args):
        pass

    def end_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, HEAD, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Range, Content-Type")
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def do_OPTIONS(self):
        self.send_response(204)
        self.end_headers()

    def _serve_range(self, fpath: Path, ctype: str, head_only: bool = False):
        if not fpath.exists():
            self.send_error(404)
            return
        size = fpath.stat().st_size
        rng = self.headers.get("Range")
        start, end, status = 0, size - 1, 200
        if rng:
            m = re.match(r"bytes=(\d+)-(\d*)", rng)
            if m:
                start = int(m.group(1))
                if m.group(2):
                    end = min(int(m.group(2)), size - 1)
                status = 206
        length = end - start + 1
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(length))
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.end_headers()
        if head_only:
            return
        with fpath.open("rb") as f:
            f.seek(start)
            rem = length
            while rem > 0:
                chunk = f.read(min(262144, rem))
                if not chunk:
                    break
                try:
                    self.wfile.write(chunk)
                except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError, OSError):
                    break
                rem -= len(chunk)

    def do_HEAD(self):
        p = urllib.parse.urlparse(self.path).path
        if p == "/film.webm":
            self._serve_range(BASE_DIR / "film.webm", "video/webm", head_only=True)
            return
        if p == "/film.mp4":
            self._serve_range(MP4_PATH, "video/mp4", head_only=True)
            return
        if p == "/audio.mp3":
            self._serve_range(BASE_DIR / "audio.mp3", "audio/mpeg", head_only=True)
            return
        super().do_HEAD()

    def do_GET(self):
        p = urllib.parse.urlparse(self.path).path
        if p == "/api/open-folder":
            import subprocess as _sp
            qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query)
            req_path = (qs.get("path") or [""])[0].strip()
            target = Path(req_path) if req_path else MP4_PATH
            if req_path == "PROJECT_DIR":
                target = BASE_DIR.parent
            if target.exists():
                if target.is_file():
                    _sp.Popen(["explorer.exe", f"/select,{target}"])
                else:
                    _sp.Popen(["explorer.exe", str(target)])
            body = b'{"opened_folder":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if p == "/api/pick-and-open":
            import subprocess as _sp
            ps_cmd = (
                "Add-Type -AssemblyName System.Windows.Forms;"
                "$d = New-Object System.Windows.Forms.OpenFileDialog;"
                "$d.Title = 'Chon file bat ky de mo thu muc chua file do';"
                "$d.CheckFileExists = $false; $d.ValidateNames = $false;"
                "$d.FileName = 'Chon_Thu_Muc_Hoac_File';"
                "if ($d.ShowDialog() -eq 'OK') { Write-Output $d.FileName }"
            )
            def _pick():
                r = _sp.run(["powershell", "-NoProfile", "-STA", "-Command", ps_cmd], capture_output=True, text=True)
                chosen = (r.stdout or "").strip()
                if chosen:
                    cp = Path(chosen)
                    if cp.name == "Chon_Thu_Muc_Hoac_File":
                        cp = cp.parent
                    if cp.exists():
                        if cp.is_file():
                            _sp.Popen(["explorer.exe", f"/select,{cp}"])
                        else:
                            _sp.Popen(["explorer.exe", str(cp)])
            import threading as _th
            _th.Thread(target=_pick, daemon=True).start()
            body = b'{"picking":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if p == "/api/health":
            body = b'{"ok":true,"port":7904}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if p == "/api/open-vlc":
            if MP4_PATH.exists():
                vlc = r"C:\Program Files\VideoLAN\VLC\vlc.exe"
                if os.path.exists(vlc):
                    subprocess.Popen([vlc, "--avcodec-hw=none", "--vout=direct3d9", str(MP4_PATH)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                else:
                    os.startfile(str(MP4_PATH))
            body = b'{"opened_vlc":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if p == "/api/open-chrome":
            chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
            if os.path.exists(chrome):
                subprocess.Popen([chrome, f"http://127.0.0.1:{PORT}/index.html?v=evergreen"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            body = b'{"opened_chrome":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if p == "/film.webm":
            self._serve_range(BASE_DIR / "film.webm", "video/webm", head_only=False)
            return
        if p == "/film.mp4":
            self._serve_range(MP4_PATH, "video/mp4", head_only=False)
            return
        if p == "/audio.mp3":
            self._serve_range(BASE_DIR / "audio.mp3", "audio/mpeg", head_only=False)
            return
        super().do_GET()


class ThreadedServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


if __name__ == "__main__":
    with ThreadedServer(("127.0.0.1", PORT), Handler) as srv:
        srv.serve_forever()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""ktcs_hub_server.py — KTCS Hub 6 Tinh Hoa Toan Cau V02 (Ban Di Dong — Cong 8100)."""
import json, os, subprocess, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

CORE_DIR = Path(__file__).resolve().parent
APP_DIR = CORE_DIR.parent
APPS_ROOT = APP_DIR.parent
PORT = int(os.environ.get("KTCS_PORT", "8100"))
OFFSET = PORT - 8100

if os.environ.get("KTCS_SECRET_DIR"):
    SECRET_BASE = Path(os.environ["KTCS_SECRET_DIR"])
elif APPS_ROOT.name == "02_KHO_UNG_DUNG":
    SECRET_BASE = APPS_ROOT.parent / "KTCS_BI_MAT_CA_NHAN"
else:
    SECRET_BASE = APP_DIR.parent / "KTCS_BI_MAT_CA_NHAN"
SECRET_BASE.mkdir(parents=True, exist_ok=True)
VIDEO_DIR = Path(os.environ["KTCS_VIDEO_DIR"]) if os.environ.get("KTCS_VIDEO_DIR") else (Path(r"D:\Video") if Path("D:/").exists() else (Path.home() / "Videos" / "KTCS_Video"))
VIDEO_DIR.mkdir(parents=True, exist_ok=True)
HUB_HTML = CORE_DIR / "KTCS_Hub_6_Ung_Dung.html"

def check_http(url: str, timeout: float = 0.7) -> bool:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as r:
            return r.status == 200
    except Exception:
        return False

class HubHandler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        return
    def _send(self, code: int, body: bytes, ctype: str):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)
    def do_HEAD(self):
        self.do_GET()
    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/favicon.ico":
            return self._send(204, b"", "image/x-icon")
        if p in ("/", "/index.html", "/KTCS_Hub_6_Ung_Dung.html"):
            if HUB_HTML.exists():
                return self._send(200, HUB_HTML.read_bytes(), "text/html; charset=utf-8")
            return self._send(404, b"Missing KTCS_Hub_6_Ung_Dung.html", "text/plain")
        if p == "/api/health":
            return self._send(200, json.dumps({"ok": True, "app": "KTCS Hub V02", "port": PORT}).encode("utf-8"), "application/json")
        if p == "/api/status":
            status = {
                "stirling": check_http(f"http://127.0.0.1:{8101 + OFFSET}/api/health"),
                "actual": check_http(f"http://127.0.0.1:{8102 + OFFSET}/api/health"),
                "memos": check_http(f"http://127.0.0.1:{8103 + OFFSET}/api/health"),
                "excalidraw": check_http(f"http://127.0.0.1:{8104 + OFFSET}/api/health"),
                "losslesscut": check_http(f"http://127.0.0.1:{8105 + OFFSET}/api/health"),
                "habit": check_http(f"http://127.0.0.1:{8106 + OFFSET}/api/health"),
            }
            return self._send(200, json.dumps({"ok": True, "port": PORT, "services": status}).encode("utf-8"), "application/json")
        return self._send(404, b"Not found", "text/plain")
    def do_POST(self):
        p = urlparse(self.path).path
        length = int(self.headers.get("Content-Length", "0") or "0")
        raw = self.rfile.read(length) if length > 0 else b"{}"
        try:
            body = json.loads(raw.decode("utf-8"))
        except Exception:
            body = {}
        if p == "/api/open-folder":
            target = body.get("path", "") or str(APPS_ROOT)
            if target == "VIDEO": target = str(VIDEO_DIR)
            elif target == "SECRET": target = str(SECRET_BASE)
            if os.name == "nt" and os.path.exists(target):
                subprocess.Popen(["explorer", target])
            return self._send(200, json.dumps({"ok": True, "path": target}).encode("utf-8"), "application/json")
        if p == "/api/emergency-stop":
            return self._send(200, json.dumps({"ok": True, "msg": "Dung bang dung_toan_bo.bat hoac Ctrl+C"}).encode("utf-8"), "application/json")
        return self._send(404, b"Not found", "application/json")

class ReusableServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

if __name__ == "__main__":
    print(f"[KTCS Hub V02] http://127.0.0.1:{PORT}/KTCS_Hub_6_Ung_Dung.html", flush=True)
    with ReusableServer(("127.0.0.1", PORT), HubHandler) as srv:
        srv.serve_forever()

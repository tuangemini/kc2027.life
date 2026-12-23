#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Máy chủ cục bộ 1 chạm cho KC2027.life
Tác giả & chữ ký duy nhất: XUÂN HOÀ XE ĐẦU KÉO
- Cổng mặc định: 127.0.0.1:8207
- Endpoint kiểm tra sức khỏe: /api/health -> HTTP 200 OK
- Hỗ trợ phím dừng khẩn cấp: Ctrl + Shift + Q
- Không chạm Chrome User Data, Cookies, Login Data hay API key thật.
"""

from __future__ import annotations

import ctypes
import functools
import json
import os
import threading
import time
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
HOST = "127.0.0.1"
PORT = int(os.environ.get("KC2027_PORT", "8207"))
STOP_EVENT = threading.Event()


def _hotkey_watcher() -> None:
    if os.name != "nt":
        return
    try:
        user32 = ctypes.windll.user32
        while not STOP_EVENT.is_set():
            ctrl = (user32.GetAsyncKeyState(0x11) & 0x8000) != 0
            shift = (user32.GetAsyncKeyState(0x10) & 0x8000) != 0
            key_q = (user32.GetAsyncKeyState(0x51) & 0x8000) != 0
            if ctrl and shift and key_q:
                STOP_EVENT.set()
                print("\n[DUNG KHAN CAP] Ctrl + Shift + Q — Dang dung may chu KC2027.life!", flush=True)
                os._exit(0)
            time.sleep(0.1)
    except Exception:
        return


class KC2027Handler(SimpleHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path.split("?", 1)[0] == "/api/health":
            payload = json.dumps(
                {
                    "status": "ok",
                    "service": "kc2027.life-local",
                    "author": "XUÂN HOÀ XE ĐẦU KÉO",
                    "port": PORT,
                    "emergency_stop": "Ctrl + Shift + Q",
                },
                ensure_ascii=False,
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(payload)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(payload)
            return
        super().do_GET()

    def log_message(self, format: str, *args) -> None:
        print(f"[KC2027:{PORT}] {self.address_string()} - {format % args}", flush=True)


def main() -> int:
    threading.Thread(target=_hotkey_watcher, daemon=True, name="KC2027CtrlShiftQ").start()
    handler = functools.partial(KC2027Handler, directory=str(ROOT_DIR))
    server = ThreadingHTTPServer((HOST, PORT), handler)
    print(f"====================================================================", flush=True)
    print(f"  KC2027.life LOCAL SERVER — XUÂN HOÀ XE ĐẦU KÉO", flush=True)
    print(f"  Dia chi mo 1 chạm: http://{HOST}:{PORT}/", flush=True)
    print(f"  Kiem tra health  : http://{HOST}:{PORT}/api/health", flush=True)
    print(f"  Dung khan cap    : Ctrl + Shift + Q (hoac Ctrl + C)", flush=True)
    print(f"====================================================================", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[THONG BAO] Da dung may chu an toan.", flush=True)
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

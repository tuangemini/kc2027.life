# -*- coding: utf-8 -*-
"""
flow_contrast_engine.py
Động cơ tạo ảnh minh họa TƯƠNG PHẢN (Split-Panel VnExpress Style & Dual-View)
qua Google Flow CDP Đa Tài Khoản (song song trên các cổng 9222..9236).
- Tự động quét cổng Chrome CDP đang mở & kiểm tra tab flow.google.com/project/
- Tự động cấu hình chế độ Hình ảnh + 16:9 + Chất lượng Cao + x1 (Nano Banana 2.1)
- Chống trùng thẻ & chống trùng MD5 tuyệt đối (scrollTop=0, !beforeSet.has(base))
- Tự động xoay vòng sang tài khoản khác nếu gặp lỗi hết tín dụng / quota
- Tự động tối ưu hóa ảnh .png + .webp (1280x720) phục vụ bài giảng HTML siêu mượt
"""
from __future__ import annotations

import hashlib
import io
import json
import os
import re
import socket
import sys
import threading
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Callable

import requests
import websocket
from PIL import Image

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

CANDIDATE_FLOW_PORTS = [9222, 9223, 9224, 9226, 9230, 9231, 9232, 9233, 9235, 9236]

STYLE_PRESETS = {
    "vnexpress_editorial": (
        "Clean flat editorial vector cartoon illustration in modern BrightSide / VnExpress infographic style, "
        "bold crisp outlines, expressive character poses, clear visual storytelling metaphor, "
        "vertical split-screen composition down the exact center: "
        "LEFT HALF cool muted slate-gray and desaturated dusty-blue tones showing struggle, stress, or limiting habit; "
        "RIGHT HALF vibrant warm golden-amber, emerald-teal, and sunlit sky-blue tones showing calm mastery, abundance, and joy. "
        "Strictly NO text, NO words, NO letters, NO numbers, NO watermarks anywhere in the image, 16:9 widescreen."
    ),
    "pixar_warm_contrast": (
        "3D Pixar-inspired cinematic animated storytelling illustration, expressive Vietnamese adult characters aged 40-55, "
        "vertical split-screen contrast down the exact center: "
        "LEFT HALF dim overcast cool blue-gray lighting showing exhaustion or fixed mindset; "
        "RIGHT HALF radiant warm golden-hour sunlight and lush greenery showing vitality, teamwork, and wisdom. "
        "Strictly NO text, NO letters, NO numbers, NO subtitles anywhere in the image, 16:9 widescreen."
    ),
    "minimalist_gold_slate": (
        "Modern minimalist luxury editorial illustration, clean geometric shapes with rich texture, "
        "vertical split-screen composition down the exact center: "
        "LEFT HALF dark charcoal and muted steel-gray atmosphere symbolizing scarcity and hesitation; "
        "RIGHT HALF luminous warm gold, ivory, and deep royal emerald symbolizing clarity, leverage, and prosperity. "
        "Strictly NO text, NO letters, NO numbers anywhere in the image, 16:9 widescreen."
    ),
    "vietnamese_watercolor": (
        "Hand-painted contemporary Vietnamese gouache and ink editorial illustration, warm human emotion, "
        "vertical split-screen contrast down the exact center: "
        "LEFT HALF cool stormy indigo wash showing heaviness and isolation; "
        "RIGHT HALF bright sunrise amber and lotus-green wash showing peace, running energy, and family warmth. "
        "Strictly NO text, NO letters, NO numbers anywhere in the image, 16:9 widescreen."
    ),
    "above_below_line": (
        "Clean flat editorial vector cartoon illustration in modern BrightSide / VnExpress infographic style, "
        "bold crisp outlines, expressive Vietnamese adult characters aged 40-55, "
        "HORIZONTAL split-screen composition divided cleanly across the middle by a glowing golden horizontal line: "
        "TOP HALF (ABOVE THE LINE) radiant warm golden sunlight, emerald sky, confident energetic person taking ownership, clarity and uplifting triumph; "
        "BOTTOM HALF (BELOW THE LINE) dim dark slate-blue fog and heavy shadows, slumped stressed person trapped in excuses or blame. "
        "Strictly NO text, NO words, NO letters, NO numbers, NO watermarks anywhere in the image, 16:9 widescreen."
    ),
}


def port_is_open(port: int) -> bool:
    s = socket.socket()
    s.settimeout(0.35)
    try:
        s.connect(("127.0.0.1", port))
        s.close()
        return True
    except Exception:
        return False


def inspect_flow_ports(ports: list[int] | None = None) -> list[dict]:
    """Scan active Chrome CDP ports and inspect Google Flow tab readiness."""
    ports = ports or CANDIDATE_FLOW_PORTS
    results = []
    for port in ports:
        info = {"port": port, "online": False, "flow_ready": False, "url": "", "credits": None, "status": "offline"}
        if not port_is_open(port):
            results.append(info)
            continue
        info["online"] = True
        try:
            tabs = json.loads(
                urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1.5).read().decode("utf-8", "ignore")
            )
            pages = [t for t in tabs if t.get("type") == "page"]
            ft = next((t for t in pages if "flow.google.com/project/" in (t.get("url") or "")), None)
            if not ft:
                ft = next((t for t in pages if "flow.google.com" in (t.get("url") or "")), None)
            if not ft:
                info["status"] = "no_flow_tab"
                results.append(info)
                continue
            info["url"] = ft.get("url", "")
            ws = websocket.create_connection(ft["webSocketDebuggerUrl"], timeout=5, suppress_origin=True)
            try:
                ws.send(json.dumps({
                    "id": 1,
                    "method": "Runtime.evaluate",
                    "params": {
                        "expression": r"""(() => {
                            const href = location.href;
                            const txt = (document.body.innerText || '').slice(0, 700);
                            const auth = href.includes('accounts.google.com') || /sign in|đăng nhập/i.test(txt.slice(0, 180));
                            const tb = !!document.querySelector('div[role="textbox"]');
                            const cm = txt.match(/(\d{1,6})\s*(tín dụng|credits?)/i);
                            const exhausted = /hết tín dụng|không đủ tín dụng|out of credits|insufficient credits|\b0\s*tín dụng/i.test(txt);
                            return {href, auth, tb, credits: cm ? parseInt(cm[1], 10) : null, exhausted};
                        })()""",
                        "returnByValue": True,
                    },
                }))
                val = json.loads(ws.recv()).get("result", {}).get("result", {}).get("value") or {}
                info["credits"] = val.get("credits")
                if val.get("auth"):
                    info["status"] = "needs_login"
                elif val.get("exhausted"):
                    info["status"] = "exhausted"
                elif val.get("tb") and "/project/" in (val.get("href") or ""):
                    info["flow_ready"] = True
                    info["status"] = "ready"
                else:
                    info["status"] = "not_in_project"
            finally:
                ws.close()
        except Exception as exc:
            info["status"] = f"error:{type(exc).__name__}"
        results.append(info)
    return results


class FlowImageError(RuntimeError):
    pass


class FlowQuotaError(FlowImageError):
    pass


class FlowImageClient:
    """Thread-safe per-port Google Flow CDP client for 16:9 Nano Banana image generation."""

    def __init__(self, port: int):
        self.port = port
        tabs = json.loads(
            urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=3.0).read().decode("utf-8", "ignore")
        )
        pages = [t for t in tabs if t.get("type") == "page"]
        ft = next((t for t in pages if "flow.google.com/project/" in (t.get("url") or "")), None)
        if not ft:
            raise FlowImageError(f"Port {port}: không có tab flow.google.com/project/")
        self.ws = websocket.create_connection(ft["webSocketDebuggerUrl"], timeout=35, suppress_origin=True)
        self.mid = 0

    def cmd(self, method: str, params: dict | None = None) -> dict:
        self.mid += 1
        cid = self.mid
        self.ws.send(json.dumps({"id": cid, "method": method, "params": params or {}}))
        while True:
            msg = json.loads(self.ws.recv())
            if msg.get("id") == cid:
                return msg.get("result", {})

    def ev(self, js: str):
        r = self.cmd("Runtime.evaluate", {"expression": js, "returnByValue": True, "awaitPromise": True})
        return r.get("result", {}).get("value")

    def click(self, x: float, y: float):
        self.cmd("Input.dispatchMouseEvent", {"type": "mousePressed", "x": x, "y": y, "button": "left", "clickCount": 1})
        self.cmd("Input.dispatchMouseEvent", {"type": "mouseReleased", "x": x, "y": y, "button": "left", "clickCount": 1})

    def esc(self):
        self.cmd("Input.dispatchKeyEvent", {"type": "keyDown", "key": "Escape", "code": "Escape"})
        self.cmd("Input.dispatchKeyEvent", {"type": "keyUp", "key": "Escape", "code": "Escape"})

    def close(self):
        try:
            self.ws.close()
        except Exception:
            pass

    def ensure_project_root_if_edit(self):
        """If tab is stuck in /edit/... detail view, click back or navigate to project root."""
        href = self.ev("location.href") or ""
        if "/edit/" in href:
            m = re.match(r"(https://flow\.google\.com/project/[^/?#]+)", href)
            if m:
                self.cmd("Page.navigate", {"url": m.group(1)})
                time.sleep(3.5)

    def configure_image_mode(self):
        self.ensure_project_root_if_edit()
        self.esc()
        time.sleep(0.2)
        st = self.ev(r"""(() => {
            const href = location.href;
            const txt = (document.body.innerText || '').slice(0, 400);
            const auth = href.includes('accounts.google.com') || /sign in|đăng nhập/i.test(txt.slice(0, 150));
            const tb = !!document.querySelector('div[role="textbox"]');
            return {auth, tb};
        })()""") or {}
        if st.get("auth") or not st.get("tb"):
            raise FlowQuotaError(f"Port {self.port}: chưa sẵn sàng hoặc cần đăng nhập")

        # Clear any attached asset chips
        self.ev(r"""Array.from(document.querySelectorAll('button[aria-label*="Xoá"], button[aria-label*="Remove"]')).forEach(b => b.click());""")
        time.sleep(0.15)

        cfg = self.ev(r"""(() => {
            const b = document.querySelector('[aria-label="Điều kiện kích hoạt cài đặt"]')
                   || document.querySelector('[aria-label*="Settings"]')
                   || document.querySelector('[aria-label*="cài đặt"]');
            if (!b) return null;
            const r = b.getBoundingClientRect();
            return {x: r.left + r.width / 2, y: r.top + r.height / 2, txt: (b.innerText || '')};
        })()""")
        if not cfg:
            raise FlowImageError(f"Port {self.port}: không thấy nút cài đặt Flow")

        # Check if already in Image + 16:9 + x1 mode? Still open once to guarantee Cao + Image + 16:9 + x1
        self.click(cfg["x"], cfg["y"])
        time.sleep(0.45)

        for lbl in ("Hình ảnh", "16:9", "Cao", "x1"):
            pt = self.ev(f"""(() => {{
                const rs = Array.from(document.querySelectorAll('[role="radio"]')).filter(e => e.offsetParent);
                const el = rs.find(e => {{
                    const t = (e.innerText || '').trim();
                    if ({json.dumps(lbl)} === 'x1') return t === 'x1';
                    if ({json.dumps(lbl)} === 'Hình ảnh') return t.includes('Hình ảnh') || t.includes('Image');
                    if ({json.dumps(lbl)} === 'Cao') return t === 'Cao' || t === 'High';
                    return t.includes({json.dumps(lbl)});
                }});
                if (!el) return null;
                const r = el.getBoundingClientRect();
                return {{x: r.left + r.width / 2, y: r.top + r.height / 2, checked: el.getAttribute('aria-checked')}};
            }})()""")
            if pt and pt.get("checked") != "true":
                self.click(pt["x"], pt["y"])
                time.sleep(0.32)

        self.esc()
        time.sleep(0.25)

    def generate_image(self, prompt: str, max_wait: int = 120) -> bytes:
        self.ev(r"""(() => {
            window.scrollTo(0, 0);
            document.querySelectorAll('[style*="overflow"], main, [role="main"]').forEach(el => {
                try { el.scrollTop = 0; } catch(e) {}
            });
        })()""")
        time.sleep(0.2)

        before_bases = set(
            self.ev(r"""Array.from(document.querySelectorAll('img')).map(i => (i.src || '').split('=')[0]).filter(s => s.includes('flow.google.com/asb/'))""")
            or []
        )

        tb = self.ev(r"""(() => {
            const el = document.querySelector('div[role="textbox"]');
            if (!el) return null;
            el.scrollIntoView({block: 'center'});
            const r = el.getBoundingClientRect();
            return {x: r.left + r.width / 2, y: r.top + r.height / 2};
        })()""")
        if not tb:
            raise FlowImageError(f"Port {self.port}: không thấy ô nhập prompt")

        self.click(tb["x"], tb["y"])
        time.sleep(0.18)
        self.ev(r"""(() => {
            const el = document.querySelector('div[role="textbox"]');
            if (el) {
                el.focus();
                document.execCommand('selectAll', false, null);
                document.execCommand('delete', false, null);
            }
        })()""")
        time.sleep(0.12)
        self.ev(f"""(() => {{
            const el = document.querySelector('div[role="textbox"]');
            if (el) {{
                el.focus();
                document.execCommand('insertText', false, {json.dumps(prompt)});
            }}
        }})()""")
        time.sleep(0.35)

        cur_len = self.ev(r"""(document.querySelector('div[role="textbox"]')?.innerText || '').trim().length""") or 0
        if cur_len < 10:
            raise FlowImageError(f"Port {self.port}: không nhập được prompt")

        gen = self.ev(r"""(() => {
            const b = document.querySelector('[aria-label="Bắt đầu tạo"]')
                   || document.querySelector('[aria-label*="Create"]')
                   || document.querySelector('[aria-label*="Generate"]');
            if (!b || b.disabled) return null;
            const r = b.getBoundingClientRect();
            return {x: r.left + r.width / 2, y: r.top + r.height / 2};
        })()""")
        if not gen:
            raise FlowQuotaError(f"Port {self.port}: nút Tạo bị khóa hoặc hết tín dụng")

        self.click(gen["x"], gen["y"])
        time.sleep(0.7)

        t0 = time.time()
        src_url = None
        while time.time() - t0 < max_wait:
            time.sleep(2.5)
            res = self.ev(f"""(() => {{
                const beforeSet = new Set({json.dumps(list(before_bases))});
                const txt = (document.body.innerText || '').slice(0, 700);
                if (/không đủ tín dụng|hết lượt|hết tín dụng|insufficient credits|quota exceeded|daily limit/i.test(txt)) {{
                    return {{status: 'quota', msg: txt.slice(0, 150)}};
                }}
                const fresh = Array.from(document.querySelectorAll('img')).filter(i =>
                    i.naturalWidth >= 600
                    && (i.src || '').includes('flow.google.com/asb/')
                    && !beforeSet.has((i.src || '').split('=')[0])
                );
                for (const img of fresh) {{
                    let p = img;
                    let pending = null, failed = null;
                    for (let d = 0; d < 4 && p; d++) {{
                        if (p.querySelectorAll('img').length >= 2) break;
                        const pt = p.innerText || '';
                        const pm = pt.match(/\\b(\\d{{1,3}})%/);
                        if (pm && parseInt(pm[1], 10) < 100) pending = pm[0];
                        if (/Thử lại|không thành công|Failed/i.test(pt) || p.querySelector('button[aria-label*="Thử lại"]')) {{
                            failed = pt.slice(0, 100);
                        }}
                        p = p.parentElement;
                    }}
                    if (pending) return {{status: 'pending', pct: pending}};
                    if (failed) return {{status: 'failed', msg: failed}};
                    return {{status: 'ready', src: img.src, w: img.naturalWidth, h: img.naturalHeight}};
                }}
                return {{status: 'waiting'}};
            }})()""") or {"status": "waiting"}

            st = res.get("status")
            if st == "quota":
                raise FlowQuotaError(res.get("msg", "Hết tín dụng"))
            if st == "failed":
                raise FlowImageError(f"Port {self.port}: Flow báo lỗi tạo ảnh ({res.get('msg')})")
            if st == "ready" and res.get("src"):
                src_url = res["src"]
                break

        if not src_url:
            raise FlowImageError(f"Port {self.port}: hết thời gian chờ ảnh ({max_wait}s)")

        cookies = {
            c["name"]: c["value"]
            for c in self.cmd("Network.getCookies", {"urls": ["https://flow.google.com/", src_url]}).get("cookies", [])
        }
        resp = requests.get(src_url, cookies=cookies, headers={"Referer": "https://flow.google.com/"}, timeout=35)
        if not resp.ok or len(resp.content) < 30_000:
            raise FlowImageError(f"Port {self.port}: tải ảnh thất bại (status={resp.status_code}, bytes={len(resp.content)})")
        return resp.content


def save_png_and_webp(raw_bytes: bytes, png_path: Path, webp_path: Path) -> str:
    """Save crisp PNG + 1280x720 WebP and return MD5 hex."""
    png_path.parent.mkdir(parents=True, exist_ok=True)
    webp_path.parent.mkdir(parents=True, exist_ok=True)
    img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
    img.save(png_path, format="PNG", optimize=True)
    img_webp = img.resize((1280, 720), Image.Resampling.LANCZOS)
    img_webp.save(webp_path, format="WEBP", quality=88)
    return hashlib.md5(png_path.read_bytes()).hexdigest()


def build_contrast_prompt(item: dict, style_key: str = "vnexpress_editorial") -> str:
    """Compose an optimized visual prompt for Google Flow Nano Banana 2.1."""
    style_desc = STYLE_PRESETS.get(style_key, STYLE_PRESETS["vnexpress_editorial"])
    scene = (item.get("flow_scene") or "").strip()
    if scene:
        return f"{style_desc} Scene: {scene}"
    left_vis = item.get("left_visual", "tired stressed person trapped by old habit")
    right_vis = item.get("right_visual", "energetic joyful person thriving with clarity and modern leverage")
    if style_key == "above_below_line":
        return f"{style_desc} TOP HALF (ABOVE THE LINE) depicts: {right_vis}. BOTTOM HALF (BELOW THE LINE) depicts: {left_vis}."
    return f"{style_desc} LEFT PANEL depicts: {left_vis}. RIGHT PANEL depicts: {right_vis}."


def render_batch_via_flow(
    items: list[dict],
    out_dir: Path,
    style_key: str = "vnexpress_editorial",
    ports: list[int] | None = None,
    max_workers: int = 5,
    on_progress: Callable[[dict], None] | None = None,
) -> list[dict]:
    """
    Render contrast illustrations in parallel across all healthy Google Flow Chrome CDP accounts.
    Each item expects `index` (1-based) and contrast fields.
    Saves `contrast_XX.png` & `contrast_XX.webp` in `out_dir`.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    port_infos = inspect_flow_ports(ports)
    ready_ports = [p["port"] for p in port_infos if p.get("flow_ready")]
    if not ready_ports:
        raise RuntimeError("Không có cổng Chrome CDP Google Flow nào đang mở dự án sẵn sàng (9222..9236).")

    md5_lock = threading.Lock()
    seen_md5s: dict[str, str] = {}
    for existing in out_dir.glob("contrast_*.png"):
        if existing.stat().st_size > 30_000:
            seen_md5s[hashlib.md5(existing.read_bytes()).hexdigest()] = existing.name

    port_locks = {p: threading.Lock() for p in ready_ports}
    exhausted_ports: set[int] = set()
    port_idx = [0]
    port_pick_lock = threading.Lock()

    def pick_port(exclude: set[int]) -> int | None:
        with port_pick_lock:
            avail = [p for p in ready_ports if p not in exhausted_ports and p not in exclude]
            if not avail:
                return None
            p = avail[port_idx[0] % len(avail)]
            port_idx[0] += 1
            return p

    def process_item(item: dict) -> dict:
        idx = int(item["index"])
        png_path = out_dir / f"contrast_{idx:02d}.png"
        webp_path = out_dir / f"contrast_{idx:02d}.webp"
        if png_path.exists() and png_path.stat().st_size > 40_000 and webp_path.exists() and webp_path.stat().st_size > 15_000:
            res = {"index": idx, "status": "cached", "png": png_path.name, "webp": webp_path.name}
            if on_progress:
                on_progress(res)
            return res

        prompt = build_contrast_prompt(item, style_key)
        tried: set[int] = set()
        last_err = "no port"
        for attempt in range(min(4, len(ready_ports) + 1)):
            port = pick_port(tried)
            if port is None:
                break
            tried.add(port)
            try:
                with port_locks[port]:
                    client = FlowImageClient(port)
                    try:
                        client.configure_image_mode()
                        raw = client.generate_image(prompt, max_wait=125)
                    finally:
                        client.close()
                h = hashlib.md5(raw).hexdigest()
                with md5_lock:
                    if h in seen_md5s and seen_md5s[h] != png_path.name:
                        raise FlowImageError(f"Trùng MD5 với {seen_md5s[h]}")
                    seen_md5s[h] = png_path.name
                save_png_and_webp(raw, png_path, webp_path)
                res = {"index": idx, "status": "ok", "port": port, "png": png_path.name, "webp": webp_path.name}
                if on_progress:
                    on_progress(res)
                return res
            except FlowQuotaError as qe:
                exhausted_ports.add(port)
                last_err = f"Port {port} quota: {qe}"
            except Exception as exc:
                last_err = f"Port {port}: {exc}"
                time.sleep(1.5)

        res = {"index": idx, "status": "error", "error": last_err}
        if on_progress:
            on_progress(res)
        return res

    workers = min(max_workers, len(ready_ports), max(1, len(items)))
    results = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        futs = [ex.submit(process_item, it) for it in items]
        for fut in as_completed(futs):
            results.append(fut.result())
    results.sort(key=lambda x: x["index"])
    return results

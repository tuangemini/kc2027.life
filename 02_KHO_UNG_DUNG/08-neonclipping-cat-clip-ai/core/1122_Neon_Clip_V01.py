"""
1122_Neon_Clip_V01.py - Script dieu phoi NeonClipping toi uu cho CPU (Safe Zone: REMOTE CHROME)
- Goi truc tiep API noi bo FastAPI cua NeonClipping (127.0.0.1:8770).
- Mac dinh: Ollama qwen2.5:1.5b, Fast mode (uu tien phu de YouTube san co), 3 clip 9:16 (1080x1920), kieu chu Clean.
- Tich hop phim dung khan cap: Ctrl + Shift + Q.
"""
import argparse
import ctypes
import json
import logging
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
DATA_DIR = ROOT / "data"
LOG_FILE = ROOT / "1122_Neon_Clip_V01.log"
PORT = int(os.environ.get("NEONCLIPPING_PORT", "8770"))
BASE_URL = f"http://127.0.0.1:{PORT}"
OLLAMA_URL = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen2.5:1.5b"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("NeonClipV01")

STOP_EVENT = threading.Event()


def _hotkey_listener(on_trigger):
    """Lang nghe to hop phim dung khan cap Ctrl + Shift + Q tren Windows."""
    user32 = ctypes.windll.user32
    VK_CONTROL = 0x11
    VK_SHIFT = 0x10
    VK_Q = 0x51
    while not STOP_EVENT.is_set():
        ctrl = (user32.GetAsyncKeyState(VK_CONTROL) & 0x8000) != 0
        shift = (user32.GetAsyncKeyState(VK_SHIFT) & 0x8000) != 0
        q_key = (user32.GetAsyncKeyState(VK_Q) & 0x8000) != 0
        if ctrl and shift and q_key:
            log.warning("[DUNG KHAN CAP] Phat hien Ctrl + Shift + Q! Dang dung an toan...")
            STOP_EVENT.set()
            on_trigger()
            break
        time.sleep(0.08)


def find_ollama_exe() -> str | None:
    candidates = [
        Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe",
        Path("C:/Program Files/Ollama/ollama.exe"),
    ]
    for p in candidates:
        if p.is_file():
            return str(p)
    return "ollama"


def ensure_ollama() -> bool:
    try:
        r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=2)
        if r.ok:
            models = [m.get("name", "") for m in r.json().get("models", [])]
            log.info(f"Ollama dang chay. Models san co: {models}")
            return any(DEFAULT_MODEL in m for m in models)
    except Exception:
        pass

    exe = find_ollama_exe()
    log.info(f"Khoi dong dich vu Ollama ({exe})...")
    try:
        subprocess.Popen(
            [exe, "serve"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        for _ in range(20):
            if STOP_EVENT.is_set():
                return False
            try:
                r = requests.get(f"{OLLAMA_URL}/api/tags", timeout=1.5)
                if r.ok:
                    models = [m.get("name", "") for m in r.json().get("models", [])]
                    log.info(f"Ollama da san sang. Models: {models}")
                    return any(DEFAULT_MODEL in m for m in models)
            except Exception:
                time.sleep(0.5)
    except Exception as e:
        log.warning(f"Khong the tu khoi dong Ollama: {e}")
    return False


def server_ready(timeout: float = 1.5) -> bool:
    try:
        r = requests.get(f"{BASE_URL}/healthz", timeout=timeout)
        return r.ok and r.json().get("ok") is True
    except Exception:
        return False


def ensure_server() -> subprocess.Popen | None:
    if server_ready():
        log.info(f"NeonClipping server da san sang tai {BASE_URL}")
        return None

    py = ROOT / ".venv" / "Scripts" / "python.exe"
    if not py.exists():
        py = Path(sys.executable)

    env = os.environ.copy()
    env["NEONCLIPPING_PORT"] = str(PORT)
    env["NEONCLIPPING_CPU"] = "1"

    deno_dir = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Links"
    if deno_dir.is_dir() and str(deno_dir) not in env.get("PATH", ""):
        env["PATH"] = f"{deno_dir};{env.get('PATH', '')}"
    pkg_root = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
    if pkg_root.is_dir():
        for d in pkg_root.glob("DenoLand.Deno*"):
            if d.is_dir() and str(d) not in env.get("PATH", ""):
                env["PATH"] = f"{d};{env.get('PATH', '')}"

    log.info(f"Dang khoi dong NeonClipping server (CPU mode) tai {BASE_URL}...")
    proc = subprocess.Popen(
        [str(py), str(ROOT / "app.py")],
        cwd=str(ROOT),
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for _ in range(40):
        if STOP_EVENT.is_set():
            proc.terminate()
            raise KeyboardInterrupt("Dung khan cap boi Ctrl + Shift + Q")
        if server_ready(1.0):
            log.info("NeonClipping server da khoi dong thanh cong.")
            return proc
        if proc.poll() is not None:
            raise RuntimeError("NeonClipping server thoat dot ngot khi khoi dong.")
        time.sleep(0.5)

    proc.terminate()
    raise RuntimeError("NeonClipping server khoi dong qua thoi gian cho.")


def verify_readiness():
    r = requests.get(f"{BASE_URL}/readiness", timeout=10)
    r.raise_for_status()
    data = r.json()
    log.info("Trang thai /readiness: %s", json.dumps(data, ensure_ascii=False))
    return data


def run_clip_job(
    source: str,
    count: int = 3,
    min_len: float = 15,
    max_len: float = 45,
    layout: str = "blur",
    caption_style: str = "clean",
    mode: str = "fast",
) -> list[Path]:
    src = source.strip().strip('"').strip("'")
    local_file = Path(src)

    payload = {
        "count": count,
        "min_len": min_len,
        "max_len": max_len,
        "layout": layout,
        "aspect": "vertical",
        "resolution": 1080,
        "caption_style": caption_style,
        "mode": mode,
        "accurate": "fast",
    }

    if local_file.is_file():
        log.info(f"Dang tai file MP4 noi bo len server: {local_file}")
        with local_file.open("rb") as f:
            up = requests.post(
                f"{BASE_URL}/upload",
                files={"file": (local_file.name, f, "video/mp4")},
                timeout=300,
            )
        up.raise_for_status()
        payload["id"] = up.json()["id"]
    else:
        log.info(f"Dang gui link YouTube/Video toi /make: {src}")
        payload["url"] = src

    t0 = time.monotonic()
    res = requests.post(f"{BASE_URL}/make", json=payload, timeout=30)
    res.raise_for_status()
    job_id = res.json()["job"]
    log.info(f"Da tao Job ID: {job_id} (che do: {mode}, layout: {layout}, chu: {caption_style}, 9:16)")

    last_stage = ""
    while not STOP_EVENT.is_set():
        st = requests.get(f"{BASE_URL}/make/{job_id}", timeout=15).json()
        status = st.get("status")
        stage = st.get("stage", "")
        pct = int(float(st.get("progress", 0)) * 100)
        line = f"[{pct:3d}%] {stage}"
        if line != last_stage:
            log.info(line)
            last_stage = line

        if status == "done":
            elapsed = round(time.monotonic() - t0, 1)
            clips = st.get("clips") or []
            log.info(f"Hoan tat sau {elapsed}s! So clip xuat ra: {len(clips)}")
            outputs: list[Path] = []
            for idx, c in enumerate(clips, 1):
                fid = c.get("file")
                title = c.get("title", f"Clip {idx}")
                err = c.get("error")
                mp4_path = DATA_DIR / f"{fid}.mp4"
                if err:
                    log.error(f"  Clip {idx} ({title}) bi loi: {err}")
                elif mp4_path.is_file():
                    size_mb = round(mp4_path.stat().st_size / (1024 * 1024), 2)
                    log.info(f"  Clip {idx}: {title} | {mp4_path} ({size_mb} MB)")
                    outputs.append(mp4_path)
                else:
                    log.warning(f"  Clip {idx}: Khong tim thay file {mp4_path}")
            return outputs

        if status == "error":
            raise RuntimeError(f"Job loi: {st.get('error', 'Khong ro nguyen nhan')}")

        time.sleep(2.5)

    raise KeyboardInterrupt("Da dung khan cap boi Ctrl + Shift + Q")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="1122_Neon_Clip_V01 - Xuat 3 clip doc 9:16 toi uu CPU (Ctrl+Shift+Q de dung khan cap)"
    )
    parser.add_argument("source", nargs="?", help="Link YouTube hoac duong dan file MP4")
    parser.add_argument("--count", type=int, default=3, help="So clip (mac dinh: 3)")
    parser.add_argument("--min-len", type=float, default=15, help="Do dai toi thieu (giay)")
    parser.add_argument("--max-len", type=float, default=45, help="Do dai toi da (giay)")
    parser.add_argument("--layout", default="blur", help="Bo cuc (mac dinh: blur)")
    parser.add_argument("--style", default="clean", help="Kieu chu (mac dinh: clean)")
    parser.add_argument("--mode", default="fast", choices=["fast", "deep"], help="Che do (mac dinh: fast)")
    args = parser.parse_args()

    source = args.source
    if not source:
        source = input("Dan link YouTube hoac keo tha file MP4 vao day roi nhan Enter: ").strip()
    if not source:
        log.error("Chua cung cap link YouTube hoac duong dan file MP4.")
        return 1

    server_proc_holder: list[subprocess.Popen | None] = [None]

    def emergency_stop():
        proc = server_proc_holder[0]
        if proc is not None and proc.poll() is None:
            proc.terminate()

    hk_thread = threading.Thread(target=_hotkey_listener, args=(emergency_stop,), daemon=True)
    hk_thread.start()

    try:
        ensure_ollama()
        server_proc_holder[0] = ensure_server()
        verify_readiness()
        outputs = run_clip_job(
            source=source,
            count=args.count,
            min_len=args.min_len,
            max_len=args.max_len,
            layout=args.layout,
            caption_style=args.style,
            mode=args.mode,
        )
        if not outputs:
            log.warning("Khong co file MP4 nao duoc xuat.")
            return 1
        return 0
    except KeyboardInterrupt as ke:
        log.warning(f"Da dung chuong trinh: {ke}")
        return 130
    except Exception as e:
        log.exception(f"Loi thuc thi: {e}")
        return 1
    finally:
        STOP_EVENT.set()
        proc = server_proc_holder[0]
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except Exception:
                proc.kill()


if __name__ == "__main__":
    raise SystemExit(main())

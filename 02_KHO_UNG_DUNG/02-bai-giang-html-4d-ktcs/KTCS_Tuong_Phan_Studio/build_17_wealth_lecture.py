# -*- coding: utf-8 -*-
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from contrast_generator import build_lecture_bundle, generate_contrast_deck
from flow_contrast_engine import render_batch_via_flow
from studio_server import _register_in_catalog

TRAINERS_ROOT = HERE.parent
OUT_DIR = TRAINERS_ROOT / "KTCSxAI_17_Khac_Biet_Tu_Duy_Thinh_Vuong"
IMG_DIR = OUT_DIR / "02_Anh_Tuong_Phan_Flow"
IMG_DIR.mkdir(parents=True, exist_ok=True)

# Reuse verified contrast_01 if available
test_png = Path(r"%USERPROFILE%\.gemini\antigravity\brain\6073dff2-81f2-470c-8abd-7547d0b88b0e\scratch\test_flow\contrast_01.png")
test_webp = Path(r"%USERPROFILE%\.gemini\antigravity\brain\6073dff2-81f2-470c-8abd-7547d0b88b0e\scratch\test_flow\contrast_01.webp")
if test_png.is_file() and not (IMG_DIR / "contrast_01.png").is_file():
    shutil.copy2(test_png, IMG_DIR / "contrast_01.png")
if test_webp.is_file() and not (IMG_DIR / "contrast_01.webp").is_file():
    shutil.copy2(test_webp, IMG_DIR / "contrast_01.webp")

deck = generate_contrast_deck(preset_id="17_wealth_xai")
build_lecture_bundle(deck, OUT_DIR, flow_style="vnexpress_editorial")

def on_prog(r):
    print(f"[Flow] Slide {r['index']:02d}: {r.get('status')} (port={r.get('port', '-')}) {r.get('error', '')}", flush=True)

results = render_batch_via_flow(
    deck["items"],
    IMG_DIR,
    style_key="vnexpress_editorial",
    max_workers=6,
    on_progress=on_prog,
)

# Rebuild final HTML with all rendered image_webp paths
out_html = build_lecture_bundle(deck, OUT_DIR, flow_style="vnexpress_editorial")
_register_in_catalog(OUT_DIR.name, deck)

ok_cnt = sum(1 for r in results if r.get("status") in ("ok", "cached"))
print(f"COMPLETED: {ok_cnt}/{len(results)} illustrations | HTML: {out_html}", flush=True)

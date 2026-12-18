# -*- coding: utf-8 -*-
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from contrast_generator import build_lecture_bundle, generate_contrast_deck
from flow_contrast_engine import render_batch_via_flow
from studio_server import _register_in_catalog

TRAINERS_ROOT = HERE.parent

# 1. Also refresh 17-contrast HTML so it gets the new Vertical & Horizontal mouse-wheel scroll modes!
deck17 = generate_contrast_deck(preset_id="17_wealth_xai")
build_lecture_bundle(deck17, TRAINERS_ROOT / "KTCSxAI_17_Khac_Biet_Tu_Duy_Thinh_Vuong", flow_style="vnexpress_editorial")
print("[Updated] 17-contrast lecture HTML upgraded with vertical & horizontal mouse-wheel scroll!", flush=True)

# 2. Build & Render 12-page Above/Below the Line lecture
OUT_DIR = TRAINERS_ROOT / "KTCSxAI_Tren_Dong_Ke_Va_Duoi_Dong_Ke"
IMG_DIR = OUT_DIR / "02_Anh_Tuong_Phan_Flow"
IMG_DIR.mkdir(parents=True, exist_ok=True)

deck = generate_contrast_deck(preset_id="12_above_below_line")
build_lecture_bundle(deck, OUT_DIR, flow_style="above_below_line")

def on_prog(r):
    print(f"[Flow] Slide {r['index']:02d}: {r.get('status')} (port={r.get('port', '-')}) {r.get('error', '')}", flush=True)

results = render_batch_via_flow(
    deck["items"],
    IMG_DIR,
    style_key="above_below_line",
    max_workers=6,
    on_progress=on_prog,
)

out_html = build_lecture_bundle(deck, OUT_DIR, flow_style="above_below_line")
_register_in_catalog(OUT_DIR.name, deck)

ok_cnt = sum(1 for r in results if r.get("status") in ("ok", "cached"))
print(f"COMPLETED: {ok_cnt}/{len(results)} illustrations | HTML: {out_html}", flush=True)

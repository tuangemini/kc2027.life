# -*- coding: utf-8 -*-
r"""
KTCS_ENGINE_V11_LOCKED — CỔNG KIỂM ĐỊNH THÉP TỰ ĐỘNG 8/8 TIÊU CHÍ
Cách dùng:
    python "D:\Google Antigravity\KTCS_ENGINE_V10_LOCKED\audit_lecture.py" "<thu_muc_bai_giang>"
Chỉ trả về exit code 0 khi ĐẠT 8/8 TIÊU CHÍ THÉP.
"""
import hashlib
import json
import subprocess
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ENGINE_DIR = Path(r"D:\Google Antigravity\KTCS_ENGINE_V10_LOCKED")
LECTURE_DIR = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(r"D:\Google Antigravity\ktcs-muc-tieu-smart-ma-tran-4-o-diamond-xai-2027-22-trang")
HTML_DIR = LECTURE_DIR / "01_Bai_Giang_HTML_4D"
ART_DIR = LECTURE_DIR / "02_Anh_Ve_Tay_16_9"
CIN_DIR = LECTURE_DIR / "03_Anh_AI_Dien_Anh_16_9"
VID_DIR = LECTURE_DIR / "04_Video_Flow_16_9"
AUD_DIR = LECTURE_DIR / "05_Thuyet_Minh_Audio"
TMP_DIR = LECTURE_DIR / "_tmp_audit_steel"
TMP_DIR.mkdir(exist_ok=True)


def md5_file(p: Path) -> str:
    return hashlib.md5(p.read_bytes()).hexdigest()


def load_slides():
    sj = HTML_DIR / "slides_data.json"
    if sj.exists():
        return json.loads(sj.read_text(encoding="utf-8"))
    raise FileNotFoundError(f"Thiếu slides_data.json tại {sj}")


def probe_video(vp: Path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags=encoder:stream=codec_type,width,height", "-of", "json", str(vp)],
        text=True, timeout=15
    )
    d = json.loads(out)
    dur = float(d.get("format", {}).get("duration", 0))
    enc = d.get("format", {}).get("tags", {}).get("encoder", "")
    v = next((st for st in d.get("streams", []) if st.get("codec_type") == "video"), {})
    return dur, int(v.get("width", 0)), enc


def extract_frame(vp: Path, ts: float, out_jpg: Path):
    subprocess.run(
        ["ffmpeg", "-y", "-ss", f"{ts:.2f}", "-i", str(vp), "-vframes", "1", "-vf", "scale=320:180", "-q:v", "4", str(out_jpg)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL
    )
    if out_jpg.exists():
        arr = np.asarray(Image.open(out_jpg).convert("RGB"), dtype=np.float32)
        out_jpg.unlink(missing_ok=True)
        return arr
    return None


def zoom_comp_diff(f0: np.ndarray, f1: np.ndarray) -> float:
    h, w, _ = f0.shape
    best = float(np.mean(np.abs(f1 - f0)))
    im0 = Image.fromarray(f0.astype(np.uint8))
    for z in [1.02, 1.04, 1.06, 1.08, 1.10, 1.12, 1.14, 1.16, 1.18, 1.20]:
        cw, ch = int(round(w / z)), int(round(h / z))
        x0, y0 = (w - cw) // 2, (h - ch) // 2
        crop = im0.crop((x0, y0, x0 + cw, y0 + ch)).resize((w, h), Image.BILINEAR)
        diff = float(np.mean(np.abs(f1 - np.asarray(crop, dtype=np.float32))))
        if diff < best:
            best = diff
    return best


def check_1_inherit_engine_clean(page_results: dict):
    idx = HTML_DIR / "index.html"
    if not idx.exists():
        return False, "Missing index.html"
    txt = idx.read_text(encoding="utf-8")
    uses_engine = ("ktcs_engine.css" in txt) and ("ktcs_engine.js" in txt) and ("slides_data.json" in txt)
    manifest = json.loads((ENGINE_DIR / "engine_manifest.json").read_text(encoding="utf-8"))
    css_ok = md5_file(ENGINE_DIR / "ktcs_engine.css") == manifest["ktcs_engine.css"]
    js_ok = md5_file(ENGINE_DIR / "ktcs_engine.js") == manifest["ktcs_engine.js"]
    local_css = HTML_DIR / "ktcs_engine.css"
    local_js = HTML_DIR / "ktcs_engine.js"
    if local_css.exists():
        css_ok = css_ok and (md5_file(local_css) == manifest["ktcs_engine.css"])
    if local_js.exists():
        js_ok = js_ok and (md5_file(local_js) == manifest["ktcs_engine.js"])
    errs = page_results.get("js_errors", [])
    h404 = page_results.get("http_404", [])
    slides_loaded = page_results.get("slides_loaded", 0)
    ok = uses_engine and css_ok and js_ok and len(errs) == 0 and len(h404) == 0 and slides_loaded == 22
    return ok, f"engine_locked={css_ok and js_ok}, slides={slides_loaded}, js_err={len(errs)}, http_404={len(h404)}" + (f" | {errs[:2]} {h404[:2]}" if not ok else "")


def check_2_real_motion(slides):
    fails = []
    for s in slides:
        vp = VID_DIR / s["video_filename"]
        if not vp.exists():
            fails.append(f"Slide {s['slide_number']:02d}: MISSING")
            continue
        dur, w, enc = probe_video(vp)
        if dur < 1.5 or w < 320:
            fails.append(f"Slide {s['slide_number']:02d}: INVALID")
            continue
        frames = [extract_frame(vp, dur * r, TMP_DIR / f"f{i}.jpg") for i, r in enumerate((0.10, 0.35, 0.65, 0.90))]
        if any(f is None for f in frames):
            fails.append(f"Slide {s['slide_number']:02d}: FRAME_ERR")
            continue
        mean_raw = sum(float(np.mean(np.abs(frames[i + 1] - frames[i]))) for i in range(3)) / 3.0
        z_res = zoom_comp_diff(frames[0], frames[3])
        if mean_raw < 2.2 or z_res < 7.5 or ("Lavf" in enc and z_res < 16.0):
            fails.append(f"Slide {s['slide_number']:02d}: STATIC_FAKE(raw={mean_raw:.1f},zres={z_res:.1f})")
    return len(fails) == 0, f"{len(slides)-len(fails)}/{len(slides)} REAL_MOTION" + (f" | FAIL: {', '.join(fails[:6])}" if fails else "")


def check_3_matrix_4q_hd():
    f6 = CIN_DIR / "slide_06_ma_tran_4_o.png"
    f7 = CIN_DIR / "slide_07_o2_kim_cuong.png"
    fails = []
    for f in (f6, f7):
        if not f.exists():
            fails.append(f"MISSING:{f.name}")
            continue
        im = Image.open(f)
        if im.size != (1920, 1080) or f.stat().st_size < 150000:
            fails.append(f"BAD_SIZE:{f.name}={im.size}")
    return len(fails) == 0, "slide_06_ma_tran_4_o.png & slide_07_o2_kim_cuong.png = 1920x1080 HD" if not fails else " | ".join(fails)


def check_4_map_and_dual_voice(slides):
    fails = []
    vh, ch, ah = set(), set(), set()
    for s in slides:
        n = f"{s['slide_number']:02d}"
        vp = VID_DIR / s["video_filename"]
        cp = CIN_DIR / f"slide_{n}.png"
        ap = ART_DIR / f"slide_{n}.png"
        fn = AUD_DIR / f"slide_{n}_nam.mp3"
        fu = AUD_DIR / f"slide_{n}_nu.mp3"
        if not (f"Cảnh {n}" in s["video_filename"] and vp.exists() and cp.exists() and ap.exists()):
            fails.append(f"Slide {n}: media_missing")
            continue
        if not (fn.exists() and fu.exists() and fn.stat().st_size > 10000 and fu.stat().st_size > 10000):
            fails.append(f"Slide {n}: audio_missing")
            continue
        if md5_file(fn) == md5_file(fu):
            fails.append(f"Slide {n}: audio_identical")
        m_v, m_c, m_a = md5_file(vp), md5_file(cp), md5_file(ap)
        if m_v in vh or m_c in ch or m_a in ah:
            fails.append(f"Slide {n}: duplicate_media_md5")
        vh.add(m_v); ch.add(m_c); ah.add(m_a)
    return len(fails) == 0, f"{len(slides)-len(fails)}/{len(slides)} 1-to-1 media & 44 distinct MP3" + (f" | {fails[:5]}" if fails else "")


def check_5_youtube_oembed_and_sync(slides, page_results: dict):
    oembed_fails = []
    for s in slides:
        url = s.get("youtube_url", "")
        try:
            q = urllib.parse.urlencode({"url": url, "format": "json"})
            req = urllib.request.Request(f"https://www.youtube.com/oembed?{q}", headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=8) as r:
                if r.status != 200:
                    oembed_fails.append(f"S{s['slide_number']:02d}")
        except Exception:
            oembed_fails.append(f"S{s['slide_number']:02d}")
    sync_ok = page_results.get("yt_vn_sync_ok", False)
    sync_detail = page_results.get("yt_vn_sync_detail", "")
    ok = len(oembed_fails) == 0 and sync_ok
    return ok, f"oEmbed={22-len(oembed_fails)}/22, {sync_detail}" + (f" | oEmbed_FAIL={oembed_fails[:4]}" if oembed_fails else "")


def run_browser_checks():
    slug = LECTURE_DIR.name
    url = f"http://127.0.0.1:7892/{slug}/01_Bai_Giang_HTML_4D/index.html"
    res = {
        "js_errors": [],
        "http_404": [],
        "slides_loaded": 0,
        "yt_vn_sync_ok": False,
        "yt_vn_sync_detail": "",
        "no_top_hover_ok": False,
        "esc_fs_ok": False,
        "timing_11s_ok": False,
        "cards_right_drag_ok": False,
        "cards_detail": "",
    }
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, channel="chrome")
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: res["js_errors"].append(str(e)))
        pg.on("response", lambda r: res["http_404"].append(f"{r.status}:{r.url}") if r.status >= 400 and "127.0.0.1:7892" in r.url else None)
        pg.goto(url, wait_until="domcontentloaded")
        pg.wait_for_timeout(1800)

        res["slides_loaded"] = pg.evaluate("() => (window.SLIDES || []).length")

        # 6. NO_TOP_HOVER & ESC_FULLSCREEN
        has_sensor = pg.evaluate("() => !!document.getElementById('fsTopHoverSensor')")
        pg.mouse.move(720, 2)
        pg.wait_for_timeout(350)
        menu_opened_on_hover = pg.evaluate("() => document.documentElement.getAttribute('data-menu-open') === '1'")
        res["no_top_hover_ok"] = (not has_sensor) and (not menu_opened_on_hover)

        pg.evaluate("() => { goToSlide(4); document.body.classList.add('header-collapsed'); }")
        pg.wait_for_timeout(300)
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(250)
        esc_state = pg.evaluate("() => ({ cur: typeof cur !== 'undefined' ? cur : -1, collapsed: document.body.classList.contains('header-collapsed') })")
        res["esc_fs_ok"] = (esc_state["cur"] == 4) and (not esc_state["collapsed"])

        # 7. MEDIA_TIMING_11S & renderMediaLayerOnly isolation
        timing = pg.evaluate("""() => {
            const d = window.KTCS_CYCLE_DURATIONS || {};
            const beforeCount = window.__ktcsRenderSlideCount || 0;
            const b = document.querySelector('.bullet-item');
            if (b) b.classList.add('line-completed');
            window.renderMediaLayerOnly(1);
            const afterCount = window.__ktcsRenderSlideCount || 0;
            const stillCompleted = b ? b.classList.contains('line-completed') : true;
            return {
                flow: d.flow_image_ms, img: d.image_ms, yt: d.youtube_ms,
                noRenderSlide: beforeCount === afterCount, stillCompleted
            };
        }""")
        res["timing_11s_ok"] = (
            timing["flow"] == 11000 and timing["img"] == 11000 and timing["yt"] == 11000
            and timing["noRenderSlide"] and timing["stillCompleted"]
        )

        # 5. YT_VN_BIDIRECTIONAL_SYNC
        sync = pg.evaluate("""() => {
            const slider = document.getElementById('yt-vn-tts-speed');
            const beforeCount = window.__ktcsRenderSlideCount || 0;
            window.renderMediaLayerOnly(3);
            const modeAfter = document.querySelector('.cycle-dot-btn[data-layer="youtube"]')?.classList.contains('cycle-active');
            window.syncYouTubeAndNarrationSpeed(1.5, 'vn-tts');
            const dir1 = { vn: window.ktcsVnDubSpeed, yt: window.ktcsVideoSpeed };
            window.syncYouTubeAndNarrationSpeed(0.25, 'youtube');
            const dir2 = { vn: window.ktcsVnDubSpeed, yt: window.ktcsVideoSpeed, pause: window.ktcsVnSlowPauseMs };
            const afterCount = window.__ktcsRenderSlideCount || 0;
            return {
                hasSlider: !!slider,
                modeAfter: !!modeAfter,
                noReset: beforeCount === afterCount,
                dir1Ok: Math.abs(dir1.vn - 1.5) < 0.01 && Math.abs(dir1.yt - 1.5) < 0.01,
                dir2Ok: Math.abs(dir2.vn - 0.5) < 0.01 && Math.abs(dir2.yt - 0.25) < 0.01 && dir2.pause > 0
            };
        }""")
        res["yt_vn_sync_ok"] = all(sync.values())
        res["yt_vn_sync_detail"] = f"slider={sync['hasSlider']}, ytLayer={sync['modeAfter']}, dir1={sync['dir1Ok']}, dir2={sync['dir2Ok']}"

        # 8. CARD_RIGHT_WITH_MEDIA & PORTAL FOCUS SHARP & REAL POINTER DRAG
        cards_modes = pg.evaluate("""() => {
            const seen = new Set();
            for (let i = 0; i < 4; i++) {
                window.ktcsCycleCardsPlacement();
                seen.add(window.ktcsCardsPlacement);
            }
            while (window.ktcsCardsPlacement !== 'media-cards-right') window.ktcsCycleCardsPlacement();
            const hasModeClass = document.querySelector('.slide-body-grid')?.classList.contains('media-cards-right-mode');
            const inUnderSlot = !!document.querySelector('#underVideoCardsSlot .flip-deck-grid');
            // Đưa về chế độ right mặc định để test Focus & Drag rõ nét trên toàn màn hình
            while (window.ktcsCardsPlacement !== 'right') window.ktcsCycleCardsPlacement();
            return { modes: seen.size, hasModeClass: !!hasModeClass, inUnderSlot };
        }""")
        pg.wait_for_timeout(300)

        # 8A. Test Focus Sắc Nét (Portal #ktcs-focus-stage)
        pg.locator(".flip-deck-grid .flip-card-4d .ktcs-card-focus-btn").first.click()
        pg.wait_for_timeout(350)
        focus_check = pg.evaluate("""() => {
            const fc = document.getElementById('ktcsActiveFocusCard');
            if (!fc) return { open: false, sharp: false, noBlurAncestor: false };
            const cs = getComputedStyle(fc);
            let ancestorBlur = false;
            let p = fc.parentElement;
            while (p && p !== document.documentElement) {
                const pcs = getComputedStyle(p);
                if ((pcs.filter || '').includes('blur')) ancestorBlur = true;
                p = p.parentElement;
            }
            return {
                open: true,
                inPortal: fc.parentElement?.id === 'ktcs-focus-stage',
                sharp: cs.filter === 'none' && cs.transform === 'none',
                noBlurAncestor: !ancestorBlur
            };
        }""")
        rpt_dir = LECTURE_DIR / "06_Bao_Cao_Kiem_Dinh"
        rpt_dir.mkdir(parents=True, exist_ok=True)
        pg.screenshot(path=str(rpt_dir / "verify_focus_sharp.png"))

        # Test Esc closes Focus first and keeps slide
        pg.keyboard.press("Escape")
        pg.wait_for_timeout(250)
        focus_closed = pg.evaluate("() => !window.ktcsIsFocusOpen()")

        # 8B. Test Kéo Thả Thật bằng Pointer Events (+240px, +120px hoặc trong viewport)
        pg.locator("#btnKtcsFreeDragCards").click()
        pg.wait_for_timeout(200)
        drag_before = pg.evaluate("""() => {
            const c = document.querySelector('.flip-deck-grid .flip-card-4d');
            const r = c.getBoundingClientRect();
            return { x: r.left, y: r.top, cx: r.left + r.width / 2, cy: r.top + r.height / 2 };
        }""")
        # Kéo tâm thẻ 1 sang trái/phải +240px và xuống/lên +120px (tính toán vừa trong 1440x900)
        target_dx = 240 if drag_before["cx"] + 240 < 1380 else -240
        target_dy = 120 if drag_before["cy"] + 120 < 840 else -120
        pg.mouse.move(drag_before["cx"], drag_before["cy"])
        pg.mouse.down()
        pg.mouse.move(drag_before["cx"] + target_dx * 0.5, drag_before["cy"] + target_dy * 0.5, steps=6)
        pg.mouse.move(drag_before["cx"] + target_dx, drag_before["cy"] + target_dy, steps=6)
        pg.mouse.up()
        pg.wait_for_timeout(250)

        drag_after = pg.evaluate("""() => {
            const c = document.querySelector('#ktcs-floating-cards-layer .flip-card-4d.ktcs-card-floating');
            if (!c) return { inPortal: false, x: 0, y: 0 };
            const r = c.getBoundingClientRect();
            return { inPortal: true, x: r.left, y: r.top };
        }""")
        pg.screenshot(path=str(rpt_dir / "verify_drag_card.png"))

        moved_dx = abs(drag_after["x"] - drag_before["x"])
        moved_dy = abs(drag_after["y"] - drag_before["y"])
        drag_moved_ok = drag_after["inPortal"] and moved_dx >= 150 and moved_dy >= 60

        # Click Khôi phục thẻ
        pg.locator("#btnKtcsResetCards").click()
        pg.wait_for_timeout(250)
        reset_ok = pg.evaluate("""() => {
            const floating = document.querySelectorAll('#ktcs-floating-cards-layer .flip-card-4d').length;
            const inGrid = document.querySelectorAll('.flip-deck-grid .flip-card-4d').length;
            return floating === 0 && inGrid === 3;
        }""")

        res["cards_right_drag_ok"] = (
            cards_modes["modes"] == 4 and cards_modes["hasModeClass"] and cards_modes["inUnderSlot"]
            and focus_check["open"] and focus_check["inPortal"] and focus_check["sharp"] and focus_check["noBlurAncestor"]
            and focus_closed and drag_moved_ok and reset_ok
        )
        res["cards_detail"] = (
            f"modes={cards_modes['modes']}/4, focusSharp={focus_check['sharp'] and focus_check['noBlurAncestor']}, "
            f"dragPortal={drag_after['inPortal']}(dx={moved_dx:.0f},dy={moved_dy:.0f}), reset={reset_ok}"
        )

        browser.close()
    return res


def main():
    slides = load_slides()
    page_results = run_browser_checks()
    checks = [
        ("1. INHERIT_ENGINE_CLEAN", check_1_inherit_engine_clean(page_results)),
        ("2. REAL_MOTION", check_2_real_motion(slides)),
        ("3. MATRIX_4Q_HD", check_3_matrix_4q_hd()),
        ("4. MAP_1_TO_1 & DUAL_VOICE", check_4_map_and_dual_voice(slides)),
        ("5. YOUTUBE_OEMBED & SYNC", check_5_youtube_oembed_and_sync(slides, page_results)),
        ("6. NO_TOP_HOVER & ESC_FS", (page_results["no_top_hover_ok"] and page_results["esc_fs_ok"], f"noTopHover={page_results['no_top_hover_ok']}, escKeepSlide={page_results['esc_fs_ok']}")),
        ("7. MEDIA_TIMING_11S", (page_results["timing_11s_ok"], f"11.0s_and_isolated={page_results['timing_11s_ok']}")),
        ("8. CARD_RIGHT & FREE_DRAG", (page_results["cards_right_drag_ok"], page_results["cards_detail"])),
    ]
    if TMP_DIR.exists():
        for f in TMP_DIR.glob("*"):
            f.unlink(missing_ok=True)
        TMP_DIR.rmdir()

    passed = 0
    print("=" * 100)
    print(f"KTCS STEEL AUDIT 8/8 REPORT -> {LECTURE_DIR.name}")
    print("=" * 100)
    for name, (ok, detail) in checks:
        if ok:
            passed += 1
        print(f"  [{'PASS' if ok else 'FAIL'}] {name:<28} : {detail}")
    print("=" * 100)
    print(f"FINAL SCORE: {passed}/8 {'==> STEEL GATE 8/8 PASSED!' if passed == 8 else '==> BLOCKED (FIX FAILS BEFORE DELIVERY)'}")
    sys.exit(0 if passed == 8 else 1)


if __name__ == "__main__":
    main()

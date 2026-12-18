# -*- coding: utf-8 -*-
"""
versions_archive_manager.py
Tự động tạo & đồng bộ thư mục trung tâm `00_KHO_TAT_CA_PHIEN_BAN_BAI_GIANG`
chứa toàn bộ các phiên bản bài giảng (Tương Phản Thị Giác xAI + HTML 4D)
gồm:
  1) Trang web Kho Phiên Bản `index.html` (chạy được cả qua Hub 7892 lẫn mở file trực tiếp)
  2) Các Shortcut Windows `.lnk` trỏ thẳng đến từng thư mục bài giảng (không nhân bản file nặng)
  3) Tệp `MO_KHO_TAT_CA_PHIEN_BAN.bat` mở 1-click
  4) Bảng danh mục `DANH_SACH_PHIEN_BAN.json`
"""
from __future__ import annotations

import json
import re
import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
TRAINERS_ROOT = HERE.parent
ARCHIVE_DIR = TRAINERS_ROOT / "00_KHO_TAT_CA_PHIEN_BAN_BAI_GIANG"
CATALOG_PATH = TRAINERS_ROOT / "lectures-catalog.json"


def _safe_filename(name: str, max_len: int = 72) -> str:
    cleaned = re.sub(r'[\\/:*?"<>|]+', " ", name)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned[:max_len].strip()


def _parse_date_key(date_str: str) -> str:
    m = re.match(r"(\d{1,2})/(\d{1,2})/(\d{4})", str(date_str or "").strip())
    if m:
        d, mo, y = m.groups()
        return f"{y}{int(mo):02d}{int(d):02d}"
    return "20260101"


def _find_preview_image(slug: str) -> str:
    proj = TRAINERS_ROOT / slug
    candidates = [
        proj / "02_Anh_Tuong_Phan_Flow" / "contrast_01.webp",
        proj / "02_Anh_Tuong_Phan_Flow" / "contrast_01.png",
        proj / "02_Anh_Minh_Hoa_AI" / "slide_01.webp",
        proj / "02_Anh_Minh_Hoa_AI" / "slide_01.png",
        proj / "media" / "slide_01.jpg",
        proj / "media" / "slide_01.png",
    ]
    for c in candidates:
        if c.is_file():
            rel = c.relative_to(TRAINERS_ROOT).as_posix()
            return f"../{rel}"
    return ""


def _create_windows_shortcuts(entries: list[dict[str, Any]]) -> int:
    """Create/refresh Windows .lnk shortcuts inside ARCHIVE_DIR pointing to each lecture folder."""
    # Remove stale .lnk files so ordering stays clean and accurate
    for old_lnk in ARCHIVE_DIR.glob("*.lnk"):
        try:
            old_lnk.unlink()
        except Exception:
            pass

    lines = ["$ws = New-Object -ComObject WScript.Shell"]
    count = 0
    for idx, item in enumerate(entries, 1):
        slug = item.get("id", "")
        target_dir = TRAINERS_ROOT / slug
        if not slug or not target_dir.is_dir():
            continue
        date_key = _parse_date_key(item.get("date", ""))
        group_tag = "TuongPhan" if "Tương Phản" in str(item.get("group", "")) else "HTML4D"
        short_name = _safe_filename(f"{idx:02d}_{date_key}_{group_tag} - {slug}", max_len=88)
        lnk_path = ARCHIVE_DIR / f"{short_name}.lnk"
        t_esc = str(target_dir).replace("'", "''")
        l_esc = str(lnk_path).replace("'", "''")
        desc_esc = str(item.get("title", slug)).replace("'", "''")[:180]
        lines.append(
            f"$s = $ws.CreateShortcut('{l_esc}'); "
            f"$s.TargetPath = '{t_esc}'; "
            f"$s.Description = '{desc_esc}'; "
            f"$s.Save()"
        )
        count += 1

    if count > 0:
        ps_script = "\n".join(lines)
        subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
            check=False,
            capture_output=True,
            text=True,
        )
    return count


def _build_archive_html(entries: list[dict[str, Any]]) -> str:
    safe_json = json.dumps(entries, ensure_ascii=False).replace("</", "<\\/")
    updated_at = datetime.now().strftime("%d/%m/%Y %H:%M")
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Kho Tất Cả Phiên Bản Bài Giảng • KTCS xAI (Tuấn Tử Tế)</title>
  <style>
    :root {{
      --bg: #070b14;
      --panel: #111827;
      --border: rgba(148, 163, 184, 0.22);
      --gold: #f59e0b;
      --emerald: #10b981;
      --text: #f8fafc;
      --muted: #94a3b8;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
      background: radial-gradient(circle at top right, rgba(245,158,11,0.12), transparent 35%),
                  radial-gradient(circle at bottom left, rgba(16,185,129,0.10), transparent 35%),
                  var(--bg);
      color: var(--text);
      min-height: 100vh;
      padding: 28px 24px 60px;
    }}
    .wrap {{ max-width: 1320px; margin: 0 auto; }}
    .hero {{
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      padding: 24px 28px;
      background: linear-gradient(135deg, rgba(17,24,39,0.92), rgba(30,41,59,0.78));
      border: 1px solid rgba(245,158,11,0.35);
      border-radius: 20px;
      margin-bottom: 22px;
      box-shadow: 0 20px 50px rgba(0,0,0,0.45);
    }}
    .hero h1 {{
      font-size: clamp(1.4rem, 2.5vw, 2.05rem);
      background: linear-gradient(90deg, #fef08a, #f59e0b, #34d399);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin-bottom: 6px;
    }}
    .hero p {{ color: #cbd5e1; font-size: 0.95rem; }}
    .hero-meta {{
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      align-items: center;
    }}
    .pill-stat {{
      padding: 8px 14px;
      border-radius: 999px;
      background: rgba(245,158,11,0.14);
      border: 1px solid rgba(245,158,11,0.4);
      color: #fde68a;
      font-weight: 700;
      font-size: 0.85rem;
    }}
    .btn-studio {{
      text-decoration: none;
      padding: 9px 16px;
      border-radius: 999px;
      background: linear-gradient(135deg, #f59e0b, #10b981);
      color: #020617;
      font-weight: 800;
      font-size: 0.86rem;
    }}
    .controls {{
      display: flex;
      flex-wrap: wrap;
      gap: 12px;
      align-items: center;
      justify-content: space-between;
      margin-bottom: 22px;
    }}
    .tabs {{
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .tab-btn {{
      border: 1px solid var(--border);
      background: rgba(15,23,42,0.85);
      color: #cbd5e1;
      padding: 8px 15px;
      border-radius: 999px;
      font-size: 0.86rem;
      font-weight: 700;
      cursor: pointer;
      transition: all 0.18s ease;
    }}
    .tab-btn.active, .tab-btn:hover {{
      background: rgba(245,158,11,0.2);
      border-color: #f59e0b;
      color: #fef08a;
    }}
    .search-box {{
      min-width: 260px;
      flex: 0 1 340px;
      padding: 10px 15px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: rgba(15,23,42,0.9);
      color: #f8fafc;
      font-size: 0.9rem;
      outline: none;
    }}
    .search-box:focus {{ border-color: #f59e0b; }}
    .grid {{
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(340px, 1fr));
      gap: 18px;
    }}
    .card {{
      background: rgba(17,24,39,0.88);
      border: 1px solid var(--border);
      border-radius: 18px;
      overflow: hidden;
      display: flex;
      flex-direction: column;
      transition: transform 0.18s ease, border-color 0.18s ease;
    }}
    .card:hover {{
      transform: translateY(-3px);
      border-color: rgba(245,158,11,0.55);
    }}
    .thumb {{
      position: relative;
      aspect-ratio: 16 / 9;
      background: linear-gradient(135deg, #0f172a, #1e293b);
      overflow: hidden;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .thumb img {{
      width: 100%;
      height: 100%;
      object-fit: cover;
      display: block;
    }}
    .thumb-placeholder {{
      font-size: 2.2rem;
      font-weight: 900;
      color: rgba(251,191,36,0.45);
      text-align: center;
      padding: 16px;
    }}
    .badge-group {{
      position: absolute;
      top: 10px;
      left: 10px;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 0.74rem;
      font-weight: 800;
      background: rgba(2,6,23,0.82);
      color: #fde68a;
      border: 1px solid rgba(245,158,11,0.45);
      backdrop-filter: blur(6px);
    }}
    .badge-date {{
      position: absolute;
      top: 10px;
      right: 10px;
      padding: 4px 10px;
      border-radius: 999px;
      font-size: 0.74rem;
      font-weight: 700;
      background: rgba(2,6,23,0.82);
      color: #cbd5e1;
      border: 1px solid rgba(148,163,184,0.35);
    }}
    .card-body {{
      padding: 16px 18px 18px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      flex: 1;
    }}
    .card-title {{
      font-size: 1.04rem;
      font-weight: 800;
      line-height: 1.4;
      color: #f8fafc;
    }}
    .card-meta {{
      font-size: 0.82rem;
      color: var(--muted);
      display: flex;
      gap: 12px;
      flex-wrap: wrap;
    }}
    .card-folder {{
      font-size: 0.75rem;
      color: #94a3b8;
      background: rgba(2,6,23,0.55);
      padding: 6px 10px;
      border-radius: 8px;
      word-break: break-all;
      font-family: Consolas, monospace;
    }}
    .card-actions {{
      margin-top: auto;
      padding-top: 8px;
      display: flex;
      gap: 8px;
    }}
    .btn-open {{
      flex: 1;
      text-align: center;
      text-decoration: none;
      padding: 10px 14px;
      border-radius: 10px;
      background: linear-gradient(135deg, #f59e0b, #fbbf24);
      color: #020617;
      font-weight: 800;
      font-size: 0.88rem;
    }}
    .btn-open:hover {{ filter: brightness(1.08); }}
    .footer-note {{
      margin-top: 32px;
      text-align: center;
      color: var(--muted);
      font-size: 0.84rem;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header class="hero">
      <div>
        <h1>📚 Kho Tất Cả Phiên Bản Bài Giảng KTCS xAI</h1>
        <p>Lưu trữ đầy đủ mọi bài giảng Tương Phản Thị Giác &amp; HTML 4D để xem lại nhanh chỉ với 1 lần bấm • Cập nhật: {updated_at}</p>
      </div>
      <div class="hero-meta">
        <span class="pill-stat" id="totalCountBadge">Tổng: 0 phiên bản</span>
        <a class="btn-studio" href="http://127.0.0.1:7895/" target="_blank">🎨 Mở Contrast Studio</a>
      </div>
    </header>

    <div class="controls">
      <div class="tabs" id="groupTabs"></div>
      <input class="search-box" id="searchInput" type="search" placeholder="🔍 Tìm tên bài giảng hoặc chủ đề..." />
    </div>

    <section class="grid" id="lectureGrid"></section>

    <p class="footer-note">
      Thư mục máy tính: Downloads\\00_ANTIGRAVITY\\TRAIN THE TRAINERS\\00_KHO_TAT_CA_PHIEN_BAN_BAI_GIANG
    </p>
  </div>

  <script>
    const ALL_LECTURES = {safe_json};
    let activeGroup = 'ALL';
    let searchTerm = '';

    function resolveHref(item) {{
      const p = String(item.path || '');
      if (location.protocol === 'file:') {{
        return '..' + (p.startsWith('/') ? p : '/' + p);
      }}
      return p.startsWith('/') ? p : '/' + p;
    }}

    function resolveThumb(item) {{
      const t = String(item.preview_image || '');
      if (!t) return '';
      if (location.protocol === 'file:') return t;
      return t.replace(/^\\.\\.\\//, '/');
    }}

    function renderTabs() {{
      const counts = {{ ALL: ALL_LECTURES.length }};
      ALL_LECTURES.forEach(it => {{
        const g = it.group || 'Khác';
        counts[g] = (counts[g] || 0) + 1;
      }});
      const groups = ['ALL', ...Object.keys(counts).filter(k => k !== 'ALL')];
      const box = document.getElementById('groupTabs');
      box.innerHTML = groups.map(g => {{
        const label = g === 'ALL' ? `Tất Cả (${{counts[g]}})` : `${{g}} (${{counts[g]}})`;
        const cls = g === activeGroup ? 'tab-btn active' : 'tab-btn';
        return `<button class="${{cls}}" data-group="${{g}}">${{label}}</button>`;
      }}).join('');
      box.querySelectorAll('button').forEach(btn => {{
        btn.addEventListener('click', () => {{
          activeGroup = btn.getAttribute('data-group');
          renderTabs();
          renderGrid();
        }});
      }});
    }}

    function renderGrid() {{
      const q = searchTerm.trim().toLowerCase();
      const list = ALL_LECTURES.filter(it => {{
        const okGroup = activeGroup === 'ALL' || (it.group || 'Khác') === activeGroup;
        const okSearch = !q || (it.title || '').toLowerCase().includes(q) || (it.id || '').toLowerCase().includes(q) || (it.group || '').toLowerCase().includes(q);
        return okGroup && okSearch;
      }});
      document.getElementById('totalCountBadge').textContent = `Hiển thị: ${{list.length}} / ${{ALL_LECTURES.length}} phiên bản`;
      const grid = document.getElementById('lectureGrid');
      grid.innerHTML = list.map((it, idx) => {{
        const href = resolveHref(it);
        const thumb = resolveThumb(it);
        const thumbHtml = thumb
          ? `<img src="${{thumb}}" alt="${{(it.title || '').replace(/"/g, '&quot;')}}" loading="lazy" />`
          : `<div class="thumb-placeholder">KTCS xAI<br/>${{it.slides || ''}} Trang</div>`;
        return `
          <article class="card">
            <div class="thumb">
              ${{thumbHtml}}
              <span class="badge-group">${{it.group || 'KTCS xAI'}}</span>
              <span class="badge-date">📅 ${{it.date || ''}}</span>
            </div>
            <div class="card-body">
              <h2 class="card-title">${{it.title || it.id}}</h2>
              <div class="card-meta">
                <span>📑 ${{it.slides || 0}} trang</span>
                <span>🔖 Phiên bản #${{ALL_LECTURES.length - idx}}</span>
              </div>
              <div class="card-folder">📂 ${{it.id}}</div>
              <div class="card-actions">
                <a class="btn-open" href="${{href}}">👉 Mở Bài Giảng</a>
              </div>
            </div>
          </article>
        `;
      }}).join('');
    }}

    document.getElementById('searchInput').addEventListener('input', (e) => {{
      searchTerm = e.target.value || '';
      renderGrid();
    }});

    renderTabs();
    renderGrid();
  </script>
</body>
</html>
"""


def sync_all_versions_archive() -> dict[str, Any]:
    """Synchronize `00_KHO_TAT_CA_PHIEN_BAN_BAI_GIANG` from `lectures-catalog.json`."""
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    if CATALOG_PATH.is_file():
        raw_items = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    else:
        raw_items = []

    enriched: list[dict[str, Any]] = []
    for it in raw_items:
        slug = it.get("id", "")
        entry = dict(it)
        entry["preview_image"] = _find_preview_image(slug)
        entry["folder_path"] = str(TRAINERS_ROOT / slug)
        enriched.append(entry)

    # 1. Write HTML index
    html_path = ARCHIVE_DIR / "index.html"
    html_path.write_text(_build_archive_html(enriched), encoding="utf-8")

    # 2. Write JSON manifest
    manifest_path = ARCHIVE_DIR / "DANH_SACH_PHIEN_BAN.json"
    manifest_path.write_text(json.dumps(enriched, ensure_ascii=False, indent=2), encoding="utf-8")

    # 3. Write 1-click BAT launcher
    bat_path = ARCHIVE_DIR / "MO_KHO_TAT_CA_PHIEN_BAN.bat"
    bat_path.write_text(
        "@echo off\n"
        "chcp 65001 >nul\n"
        "title KTCS xAI - Kho Tat Ca Phien Ban Bai Giang\n"
        'powershell -NoProfile -Command "try { Invoke-WebRequest -Uri \'http://127.0.0.1:7892/api/health\' -TimeoutSec 2 -UseBasicParsing | Out-Null; exit 0 } catch { exit 1 }"\n'
        "if errorlevel 1 (\n"
        '    start "" /min python "Downloads\\00_ANTIGRAVITY\\TRAIN THE TRAINERS\\server_hub_7892.py"\n'
        "    timeout /t 2 /nobreak >nul\n"
        ")\n"
        'start "" "http://127.0.0.1:7892/00_KHO_TAT_CA_PHIEN_BAN_BAI_GIANG/index.html"\n',
        encoding="utf-8",
    )

    # 4. Create/refresh Windows shortcuts (.lnk) to every lecture folder
    shortcut_count = _create_windows_shortcuts(enriched)

    return {
        "archive_dir": str(ARCHIVE_DIR),
        "index_html": str(html_path),
        "total_versions": len(enriched),
        "shortcuts_created": shortcut_count,
    }


if __name__ == "__main__":
    res = sync_all_versions_archive()
    print(json.dumps(res, ensure_ascii=False, indent=2))

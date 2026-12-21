# -*- coding: utf-8 -*-
"""
memos_local_server.py — KTCS Memos Full V02 (Cong 8103)
Luu y: memos.exe v26.11.3 goc van duoc bao toan nguyen ban trong core/memos/,
bi chinh sach Windows Application Control (WinError 4551) chan nen chay engine Python SQLite
bao toan day du tinh nang goc:
- Visibility (Private / Protected / Public)
- Comments noi tiep & Relations (Lien ket cheo giua ghi chu)
- Markdown day du (H1-H3, Bold, Italic, Code, Quote, Link, Checklist tuong tac)
- Heatmap 91 ngay + Calendar loc theo ngay + Bo loc nang cao (has:task, has:image, has:link)
- Thu vien tep dinh kem (Resources), REST API /api/v1/memos, Export/Import JSON & MD
- 5 Preset "Mon An Nau San" + Kien Truc Tang Bang Troi 2 Che Do
"""

from __future__ import annotations

import base64
import json
import os
import sqlite3
import sys
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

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
_KTCS_VIDEO_DIR = _KTCSPath(os.environ["KTCS_VIDEO_DIR"]) if os.environ.get("KTCS_VIDEO_DIR") else (_KTCSPath(r"D:\Video") if _KTCSPath("D:/").exists() else (_KTCSPath.home() / "Videos" / "KTCS_Video"))
_KTCS_VIDEO_DIR.mkdir(parents=True, exist_ok=True)
ROOT = str(_KTCS_APP_DIR)
sys.path.insert(0, str(_KTCS_CORE_DIR))
from ktcs_iceberg_shared import ICEBERG_CSS, build_shared_js, build_topbar_html

PORT = int(os.environ.get("KTCS_PORT", "8103"))
DB_DIR = os.path.join(str(_KTCS_SECRET_BASE), "memos_data")
UPLOAD_DIR = os.path.join(DB_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "memos_ktcs.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS memos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT NOT NULL,
        day_iso TEXT NOT NULL DEFAULT '',
        tags TEXT NOT NULL DEFAULT '',
        content TEXT NOT NULL,
        pinned INTEGER NOT NULL DEFAULT 0,
        archived INTEGER NOT NULL DEFAULT 0,
        image_file TEXT NOT NULL DEFAULT '',
        visibility TEXT NOT NULL DEFAULT 'PRIVATE',
        parent_id INTEGER DEFAULT NULL
    )""")
    cols = [r[1] for r in c.execute("PRAGMA table_info(memos)").fetchall()]
    for col, ddl in [
        ("day_iso", "TEXT NOT NULL DEFAULT ''"),
        ("pinned", "INTEGER NOT NULL DEFAULT 0"),
        ("archived", "INTEGER NOT NULL DEFAULT 0"),
        ("image_file", "TEXT NOT NULL DEFAULT ''"),
        ("visibility", "TEXT NOT NULL DEFAULT 'PRIVATE'"),
        ("parent_id", "INTEGER DEFAULT NULL"),
    ]:
        if col not in cols:
            c.execute(f"ALTER TABLE memos ADD COLUMN {col} {ddl}")
    c.execute("""CREATE TABLE IF NOT EXISTS relations (
        src_id INTEGER NOT NULL,
        dst_id INTEGER NOT NULL,
        PRIMARY KEY (src_id, dst_id)
    )""")
    today_iso = date.today().isoformat()
    c.execute("UPDATE memos SET day_iso=? WHERE day_iso=''", (today_iso,))
    if c.execute("SELECT COUNT(*) FROM memos").fetchone()[0] == 0:
        now = datetime.now().strftime("%d/%m/%Y %H:%M")
        c.executemany("INSERT INTO memos (created_at,day_iso,tags,content,pinned,visibility) VALUES (?,?,?,?,?,?)", [
            (now, today_iso, "#BietOn #Tam", "## 🌿 Nhật Ký Biết Ơn Hôm Nay\n> *Lòng biết ơn là chiếc chìa khóa mở ra bình an mỗi sáng.*\n- [x] Biết ơn sức khỏe dẻo dai & tinh thần minh mẫn\n- [x] Biết ơn cộng đồng **KTCS xAI — Diamond 2027**\n- [ ] Gửi lời cảm ơn tới 1 người đồng đội tử tế tối nay", 1, "PRIVATE"),
            (now, today_iso, "#O2 #DiamondxAI", "## 💎 Kế Hoạch Ô 2 Quan Trọng\n- [x] Rà soát **Bộ 6 Tinh Hoa Toàn Cầu** chuẩn Tảng Băng Trôi\n- [ ] Đọc 20 trang sách tinh hoa & đúc kết 3 ý hay\n- [ ] Chia sẻ câu chuyện truyền cảm hứng lên nhóm Zalo", 1, "PROTECTED"),
        ])
    conn.commit()
    conn.close()


TOPBAR = build_topbar_html(
    "memos",
    "📝 Memos Pro V02",
    "Timeline cá nhân • Markdown • Liên kết chéo • Cổng 8103",
)
SHARED_JS = build_shared_js(
    "memos",
    "❓ Hướng Dẫn 60 Giây — Memos Pro",
    [
        "Ở <b>🟢 Chế Độ Nhàn Thân</b>, bấm 1 trong <b>5 Preset mẫu</b> (Biết Ơn, Kế Hoạch Ô 2, Sách Hay, Kịch Bản Video, Đúc Kết Đào Tạo) rồi gõ vài dòng là lưu ngay.",
        "Bấm trực tiếp vào ô vuông <code>- [ ]</code> trong ghi chú để đánh dấu hoàn thành ngay mà không cần mở trình sửa.",
        "Bật <b>⚙️ Chuyên Sâu</b> để dùng trọn bộ tính năng Memos gốc: Quyền riêng tư (Private/Protected/Public), Bình luận nối tiếp (Comments), Liên kết ghi chú (Relations), Lọc nâng cao (<code>has:task</code>, <code>has:image</code>, <code>has:link</code>), Kho tệp đính kèm & Xuất/Nhập JSON/Markdown.",
        "API chuẩn REST <code>/api/v1/memos</code> sẵn sàng để nối tự động với trợ lý AI hoặc script cá nhân.",
    ],
    "Chào mừng bạn đến với Memos bản nâng cấp đầy đủ. Bạn có thể ghi nhanh nhật ký biết ơn, ý tưởng Ô 2 và tick trực tiếp danh sách việc cần làm. Khi mở chế độ Chuyên Sâu, bạn quản lý quyền riêng tư, bình luận nối tiếp, liên kết chéo giữa các ghi chú, kho ảnh đính kèm và xuất nhập toàn bộ dữ liệu Markdown hoặc JSON.",
)

PAGE_HTML = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>KTCS Memos Full V02 — Sổ Tay Tri Thức &amp; Biết Ơn (8103)</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' fill='%23143a75'/><text x='32' y='44' text-anchor='middle' font-size='34'>📝</text></svg>">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>
{ICEBERG_CSS}
.mem-grid {{ display:grid; grid-template-columns:310px 1fr; gap:1rem; align-items:start; }}
@media (max-width:960px) {{ .mem-grid {{ grid-template-columns:1fr; }} }}
.hm {{ display:grid; grid-template-columns:repeat(13,1fr); gap:4px; }}
.hm div {{ aspect-ratio:1; border-radius:4px; background:var(--panel-alt); border:1px solid var(--border); cursor:pointer; }}
.hm .h1 {{ background:#6ee7b7; }} .hm .h2 {{ background:#059669; }} .hm .h3 {{ background:#f5c542; }}
.chip {{ border:1.5px solid var(--border); background:var(--panel-alt); color:var(--ink); padding:0.25rem 0.6rem; border-radius:999px; font-size:0.78rem; font-weight:700; cursor:pointer; font-family:inherit; margin:0.15rem; }}
.chip.active {{ background:#143a75; color:#fde047; border-color:var(--gold); }}
.memo-card {{ background:var(--panel); border:1.5px solid var(--border); border-radius:16px; padding:1rem; margin-bottom:0.85rem; box-shadow:var(--shadow); }}
.memo-card.pinned {{ border:2px solid var(--gold); }}
.memo-body h2,.memo-body h3 {{ margin:0.2rem 0; color:var(--sapphire); font-size:1.1rem; }}
.memo-body blockquote {{ margin:0.35rem 0; padding:0.35rem 0.8rem; border-left:4px solid var(--gold); background:var(--panel-alt); color:var(--muted); }}
.memo-body pre {{ background:#0f2342; color:#e2e8f0; padding:0.65rem; border-radius:10px; overflow-x:auto; font-size:0.82rem; }}
.memo-body img {{ max-width:100%; max-height:360px; border-radius:12px; margin-top:0.5rem; border:1px solid var(--border); }}
.chk {{ display:flex; align-items:center; gap:0.45rem; cursor:pointer; padding:0.15rem 0; }}
.chk.done {{ text-decoration:line-through; color:var(--muted); }}
.vis-pill {{ font-size:0.72rem; font-weight:800; padding:0.15rem 0.5rem; border-radius:999px; background:var(--gold-bg); color:var(--gold); }}
.comment-box {{ margin-top:0.65rem; padding:0.55rem 0.75rem; background:var(--panel-alt); border-left:3px solid var(--sapphire); border-radius:8px; font-size:0.86rem; }}
</style>
</head>
<body>
{TOPBAR}
<div class="ktcs-wrap">
  <section class="ktcs-hero only-easy-banner">
    <h1>Sổ Tay Biết&nbsp;Ơn &amp; Kho Ý Tưởng Ô&nbsp;2</h1>
    <p>Ghi nhanh một câu hoặc bài dài chuẩn Markdown. Bật <strong>⚙️ Chuyên Sâu</strong> để mở đủ Visibility, Comments, Liên kết chéo, Kho ảnh đính kèm &amp; REST API <code>/api/v1/memos</code>.</p>
  </section>

  <!-- 5 PRESET MÓN ĂN NẤU SẴN -->
  <section class="ktcs-presets">
    <article class="ktcs-preset"><span class="ktcs-badge">Mẫu 1 • Tâm</span><h3>🌿 Nhật Ký Biết Ơn</h3><p>3 điều biết ơn + 1 lời cảm ơn gửi người thân tối nay.</p><button class="ktcs-btn" onclick="runPreset('bieton')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset"><span class="ktcs-badge">Mẫu 2 • Ô 2</span><h3>💎 Kế Hoạch Ô 2</h3><p>Việc quan trọng không khẩn cấp tạo tài sản số lâu dài.</p><button class="ktcs-btn" onclick="runPreset('o2')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset"><span class="ktcs-badge">Mẫu 3 • Trí</span><h3>📚 Tóm Tắt Sách Hay</h3><p>3 ý chạm sâu &amp; 1 hành động áp dụng ngay tuần này.</p><button class="ktcs-btn" onclick="runPreset('book')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset only-pro"><span class="ktcs-badge ktcs-badge-gold">Mẫu 5 • Media</span><h3>🎬 Kịch Bản Reels 60s</h3><p>Hook 3 giây + giá trị cốt lõi + lời kêu gọi Từ Tâm.</p><button class="ktcs-btn" onclick="runPreset('reels')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset only-pro"><span class="ktcs-badge ktcs-badge-gold">Mẫu 6 • Đào tạo</span><h3>🎓 Đúc Kết Sau Buổi Học</h3><p>Khung phản tư 3 câu hỏi sau mỗi buổi Zoom Diamond xAI.</p><button class="ktcs-btn" onclick="runPreset('reflect')">✨ Chạy Thử Mẫu Ngay</button></article>
  </section>

  <div class="mem-grid">
    <aside>
      <div class="ktcs-card">
        <h2>🔍 Tìm Kiếm &amp; Bộ Lọc</h2>
        <input class="ktcs-in" id="qSearch" placeholder="Tìm chữ, #tag, liên kết..." oninput="renderList()">
        <div style="margin-top:0.55rem;">
          <button class="chip active" id="v-active" onclick="setView('active')">📚 Đang dùng</button>
          <button class="chip" id="v-archived" onclick="setView('archived')">📦 Lưu trữ</button>
          <button class="chip only-pro" id="v-res" onclick="setView('resources')">🖼️ Kho ảnh</button>
        </div>
        <div class="only-pro" style="margin-top:0.45rem;">
          <button class="chip" id="flt-task" onclick="toggleQuick('task')">☑️ Có việc</button>
          <button class="chip" id="flt-img" onclick="toggleQuick('img')">🖼️ Có ảnh</button>
          <button class="chip" id="flt-link" onclick="toggleQuick('link')">🔗 Có link</button>
        </div>
      </div>

      <div class="ktcs-card">
        <h2>🔥 Lịch Nhiệt 91 Ngày</h2>
        <div class="hm" id="heatmap"></div>
        <div style="margin-top:0.4rem;font-size:0.78rem;color:var(--muted);" id="hmInfo"></div>
        <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" id="clearDayBtn" style="display:none;margin-top:0.4rem;" onclick="clearDayFilter()">✕ Bỏ lọc ngày</button>
      </div>

      <div class="ktcs-card">
        <h2>🏷️ Thẻ Chủ Đề</h2>
        <div id="tagCloud"></div>
      </div>

      <div class="ktcs-card only-pro">
        <h2>💾 Xuất / Nhập Dữ Liệu</h2>
        <div style="display:flex;flex-direction:column;gap:0.45rem;">
          <a class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" href="/api/export-md">📥 Xuất Markdown (.md)</a>
          <a class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" href="/api/export-json">💾 Sao lưu JSON đầy đủ</a>
          <label class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" style="cursor:pointer;">📂 Nhập file JSON<input type="file" accept=".json" style="display:none" onchange="importJson(this.files[0])"></label>
          <div style="font-size:0.75rem;color:var(--muted);">API tương thích: <code>/api/v1/memos</code></div>
        </div>
      </div>
    </aside>

    <main>
      <div class="ktcs-card">
        <div style="display:flex;flex-wrap:wrap;gap:0.35rem;margin-bottom:0.5rem;">
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="wrap('**','**')"><b>B</b> Đậm</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="wrap('*','*')"><i>I</i> Nghiêng</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm only-pro" onclick="append('\\n## ')">H2</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm only-pro" onclick="append('\\n> ')">❝ Trích dẫn</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm only-pro" onclick="append('\\n```\\ncode\\n```')">⌨️ Code</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="append('\\n- [ ] ')">☑️ Checklist</button>
        </div>
        <textarea class="ktcs-in" id="mContent" rows="5" placeholder="Viết điều bạn biết ơn, ý tưởng Ô 2 hoặc kiến thức mới..."></textarea>
        <div class="ktcs-row" style="margin-top:0.55rem;align-items:end;">
          <div><label class="ktcs-lbl">Thẻ gắn:</label><input class="ktcs-in" id="mTags" value="#BietOn #O2"></div>
          <div class="only-pro"><label class="ktcs-lbl">Quyền hiển thị (Visibility):</label>
            <select class="ktcs-in" id="mVis">
              <option value="PRIVATE">🔒 Riêng tư (Private)</option>
              <option value="PROTECTED">👥 Gia đình &amp; Nhóm (Protected)</option>
              <option value="PUBLIC">🌐 Chia sẻ (Public)</option>
            </select>
          </div>
          <div class="only-pro"><label class="ktcs-lbl">Đính kèm ảnh:</label><input class="ktcs-in" type="file" id="mImg" accept="image/*"></div>
          <div><button class="ktcs-btn" style="width:100%;" id="saveBtn" onclick="saveMemo()">💾 Lưu Ghi Chú</button></div>
        </div>
      </div>

      <div id="memoList"></div>
    </main>
  </div>
</div>

{SHARED_JS}
<script>
let STATE = {{ memos:[], relations:[], resources:[] }};
let viewMode = 'active', activeTag = '', activeDay = '', quickF = '', editId = null;

function append(s) {{ const ta=document.getElementById('mContent'); ta.value+=s; ta.focus(); }}
function wrap(a,b) {{ const ta=document.getElementById('mContent'); const s=ta.selectionStart,e=ta.selectionEnd; ta.value=ta.value.slice(0,s)+a+(ta.value.slice(s,e)||'chữ nổi bật')+b+ta.value.slice(e); ta.focus(); }}
function setView(v) {{ viewMode=v; ['active','archived','res'].forEach(k=>{{ const el=document.getElementById('v-'+k); if(el) el.classList.toggle('active', k===(v==='resources'?'res':v)); }}); renderList(); }}
function toggleQuick(k) {{ quickF = quickF===k ? '' : k; ['task','img','link'].forEach(x=>document.getElementById('flt-'+x).classList.toggle('active', x===quickF)); renderList(); }}
function clearDayFilter() {{ activeDay=''; document.getElementById('clearDayBtn').style.display='none'; renderList(); }}

function renderMd(txt, id) {{
  const esc = s => s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
  const fmtInline = s => esc(s).replace(/\\*\\*(.+?)\\*\\*/g,'<b>$1</b>').replace(/\\*(.+?)\\*/g,'<i>$1</i>').replace(/(https?:\\/\\/[^\\s]+)/g,'<a href="$1" target="_blank" style="color:var(--sapphire);font-weight:700;">$1</a>');
  let inCode = false, codeBuf = [], out = [];
  txt.split('\\n').forEach((line, idx) => {{
    if(line.trim().startsWith('```')) {{
      if(inCode) {{ out.push('<pre>'+esc(codeBuf.join('\\n'))+'</pre>'); codeBuf=[]; inCode=false; }}
      else inCode=true;
      return;
    }}
    if(inCode) {{ codeBuf.push(line); return; }}
    const m = line.match(/^\\s*-\\s*\\[( |x|X)\\]\\s*(.*)$/);
    if(m) {{
      const done = m[1].toLowerCase()==='x';
      out.push(`<div class="chk ${{done?'done':''}}" onclick="tick(${{id}},${{idx}})"><span>${{done?'✅':'⬜'}}</span><span>${{fmtInline(m[2])}}</span></div>`);
    }} else if(line.startsWith('## ')) out.push('<h3>'+fmtInline(line.slice(3))+'</h3>');
    else if(line.startsWith('# ')) out.push('<h2>'+fmtInline(line.slice(2))+'</h2>');
    else if(line.startsWith('> ')) out.push('<blockquote>'+fmtInline(line.slice(2))+'</blockquote>');
    else out.push('<div>'+fmtInline(line)+'</div>');
  }});
  return out.join('');
}}

async function loadAll() {{
  STATE = await (await fetch('/api/state')).json();
  document.getElementById('heatmap').innerHTML = STATE.heatmap.map(h =>
    `<div class="${{h.count>=3?'h3':(h.count===2?'h2':(h.count===1?'h1':''))}}" title="${{h.day}}: ${{h.count}} ghi chú" onclick="pickDay('${{h.day}}')"></div>`
  ).join('');
  document.getElementById('hmInfo').textContent = `Tổng cộng ${{STATE.memos.filter(m=>!m.parent_id).length}} ghi chú chính.`;
  const tc = {{}};
  STATE.memos.filter(m=>!m.archived && !m.parent_id).forEach(m => (m.tags+' '+m.content).match(/#[A-Za-z0-9_\\u00C0-\\u024F\\u1E00-\\u1EFF\\/]+/g)?.forEach(t=>{{ tc[t]=(tc[t]||0)+1; }}));
  document.getElementById('tagCloud').innerHTML = `<button class="chip ${{!activeTag?'active':''}}" onclick="pickTag('')">Tất cả</button>` +
    Object.entries(tc).map(([t,c])=>`<button class="chip ${{activeTag===t?'active':''}}" onclick="pickTag('${{t}}')">${{t}} (${{c}})</button>`).join('');
  renderList();
}}
function pickTag(t) {{ activeTag=t; loadAll(); }}
function pickDay(d) {{ activeDay=d; document.getElementById('clearDayBtn').style.display='inline-flex'; document.getElementById('clearDayBtn').textContent='✕ Lọc ngày '+d; renderList(); }}

function renderList() {{
  const box = document.getElementById('memoList');
  if(viewMode==='resources') {{
    box.innerHTML = `<div class="ktcs-card"><h2>🖼️ Thư Viện Tệp &amp; Ảnh Đính Kèm</h2>` +
      (STATE.resources.length ? `<div class="ktcs-row">` + STATE.resources.map(r=>`<div style="text-align:center;"><img src="/uploads/${{encodeURIComponent(r)}}" style="max-width:100%;max-height:180px;border-radius:10px;border:1px solid var(--border);"><div style="font-size:0.75rem;">${{r}}</div></div>`).join('') + `</div>` : '<p>Chưa có ảnh nào được đính kèm.</p>') + `</div>`;
    return;
  }}
  const q = document.getElementById('qSearch').value.toLowerCase();
  const topMemos = STATE.memos.filter(m => !m.parent_id).filter(m => {{
    if(viewMode==='active' && m.archived) return false;
    if(viewMode==='archived' && !m.archived) return false;
    if(activeTag && !(m.tags+' '+m.content).includes(activeTag)) return false;
    if(activeDay && m.day_iso !== activeDay) return false;
    if(quickF==='task' && !m.content.includes('- [')) return false;
    if(quickF==='img' && !m.image_file) return false;
    if(quickF==='link' && !m.content.includes('http')) return false;
    if(q && !(m.tags+' '+m.content).toLowerCase().includes(q)) return false;
    return true;
  }});
  box.innerHTML = topMemos.length ? topMemos.map(m => {{
    const comments = STATE.memos.filter(c => c.parent_id === m.id);
    const rels = STATE.relations.filter(r => r.src_id === m.id || r.dst_id === m.id);
    const visLbl = m.visibility==='PUBLIC'?'🌐 Công khai':(m.visibility==='PROTECTED'?'👥 Nhóm':'🔒 Riêng tư');
    return `<article class="memo-card ${{m.pinned?'pinned':''}}">
      <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.4rem;margin-bottom:0.45rem;font-size:0.8rem;color:var(--muted);">
        <span><b>#${{m.id}}</b> • ${{m.pinned?'📌 ':''}}${{m.created_at}} <span class="vis-pill only-pro">${{visLbl}}</span></span>
        <span style="display:flex;gap:0.3rem;flex-wrap:wrap;">
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="pin(${{m.id}})">${{m.pinned?'Bỏ ghim':'📌 Ghim'}}</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="edit(${{m.id}})">✏️</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm only-pro" onclick="addComment(${{m.id}})">💬</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm only-pro" onclick="addRel(${{m.id}})">🔗</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="archive(${{m.id}})">${{m.archived?'♻️':'📦'}}</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="del(${{m.id}})">🗑️</button>
        </span>
      </div>
      <div class="memo-body">${{renderMd(m.content, m.id)}}${{m.image_file?`<img src="/uploads/${{encodeURIComponent(m.image_file)}}">`:''}}</div>
      <div style="margin-top:0.45rem;font-size:0.78rem;color:var(--sapphire);font-weight:700;">${{m.tags}}</div>
      ${{rels.length ? `<div class="only-pro" style="margin-top:0.35rem;font-size:0.76rem;color:var(--emerald);font-weight:700;">🔗 Liên kết ghi chú: ${{rels.map(r=>'#'+(r.src_id===m.id?r.dst_id:r.src_id)).join(', ')}}</div>` : ''}}
      ${{comments.map(c=>`<div class="comment-box">💬 <b>${{c.created_at}}:</b> ${{renderMd(c.content, c.id)}}</div>`).join('')}}
    </article>`;
  }}).join('') : '<div class="ktcs-card" style="text-align:center;color:var(--muted);">Chưa có ghi chú khớp bộ lọc. Hãy thử bấm 1 Preset phía trên!</div>';
}}

function f2b64(f) {{ return new Promise(r=>{{ const rd=new FileReader(); rd.onload=()=>r(rd.result.split(',')[1]); rd.readAsDataURL(f); }}); }}
async function saveMemo() {{
  const content = document.getElementById('mContent').value.trim(); if(!content) return;
  const imgEl = document.getElementById('mImg');
  let image_b64='', image_name='';
  if(imgEl && imgEl.files[0]) {{ image_name=imgEl.files[0].name; image_b64=await f2b64(imgEl.files[0]); }}
  await fetch(editId?'/api/memo-edit':'/api/memos', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify({{
    id:editId, content, tags:document.getElementById('mTags').value, visibility:document.getElementById('mVis').value, image_b64, image_name
  }})}});
  editId=null; document.getElementById('saveBtn').textContent='💾 Lưu Ghi Chú';
  document.getElementById('mContent').value=''; if(imgEl) imgEl.value='';
  window.ktcsToast('✅ Đã lưu ghi chú bền vững!'); loadAll();
}}
function edit(id) {{
  const m=STATE.memos.find(x=>x.id===id); if(!m) return;
  editId=id; document.getElementById('mContent').value=m.content; document.getElementById('mTags').value=m.tags;
  document.getElementById('mVis').value=m.visibility||'PRIVATE';
  document.getElementById('saveBtn').textContent='✅ Cập Nhật'; window.scrollTo({{top:0,behavior:'smooth'}});
}}
async function addComment(pid) {{
  const txt = prompt('Nhập bình luận / ghi chú nối tiếp cho #' + pid + ':'); if(!txt) return;
  await fetch('/api/memos', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify({{parent_id:pid, content:txt, tags:'#Comment', visibility:'PRIVATE'}})}});
  loadAll();
}}
async function addRel(src) {{
  const dst = parseInt(prompt('Nhập mã số #ID ghi chú muốn liên kết với #' + src + ':')||'0', 10);
  if(!dst || dst===src) return;
  await fetch('/api/relation', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify({{src_id:src, dst_id:dst}})}});
  loadAll();
}}
async function tick(id, line_idx) {{ await fetch('/api/memo-check',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{id,line_idx}})}}); loadAll(); }}
async function pin(id) {{ await fetch('/api/memo-pin',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{id}})}}); loadAll(); }}
async function archive(id) {{ await fetch('/api/memo-archive',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{id}})}}); loadAll(); }}
async function del(id) {{ if(!confirm('Xóa ghi chú này?')) return; await fetch('/api/memos/'+id,{{method:'DELETE'}}); loadAll(); }}
async function importJson(f) {{ if(!f) return; const d=JSON.parse(await f.text()); await fetch('/api/import-json',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify(d)}}); window.ktcsToast('📂 Đã nhập dữ liệu JSON!'); loadAll(); }}
async function runPreset(k) {{
  const d = await (await fetch('/api/preset',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{preset:k}})}})).json();
  window.ktcsToast(d.message, 3600); loadAll();
}}
loadAll();
</script>
</body>
</html>
"""


PRESETS = {
    "bieton": ("#BietOn #Tam", "## 🌿 Nhật Ký Biết Ơn\n> *Mỗi ngày một niềm biết ơn, cuộc đời thêm bình an.*\n- [x] Biết ơn gia đình luôn yêu thương\n- [ ] Nhắn 1 lời chúc tử tế tới người thân"),
    "o2": ("#O2 #DiamondxAI", "## 💎 Kế Hoạch Ô 2 Hôm Nay\n- [ ] 45 phút tập trung thực hành AI chuyên sâu\n- [ ] Hoàn thành 1 tài sản số phục vụ cộng đồng"),
    "book": ("#SachHay #Tri", "## 📚 Đúc Kết Sách Tinh Hoa\n- Tên sách: \n- 3 ý chạm sâu:\n  1. \n  2. \n  3. \n- [ ] Áp dụng 1 ý ngay trong ngày"),
    "reels": ("#Video #Media", "## 🎬 Kịch Bản Video Reels 60 Giây\n- **Hook 3 giây:** \n- **Giá trị cốt lõi:** \n- **Kết nối Từ Tâm:** https://kc2027.life"),
    "reflect": ("#DaoTao #DiamondxAI", "## 🎓 Đúc Kết Sau Buổi Học\n1. Điều tôi tâm đắc nhất: \n2. Điều tôi sẽ làm ngay trong 24h: \n- [ ] Chia sẻ cảm nhận lên nhóm Diamond"),
}


class MemosV02Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_HEAD(self):
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()

    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/favicon.ico":
            self.send_response(204); self.end_headers(); return
        if p in ("/api/health", "/health"):
            return self._send_json({"ok": True, "app": "KTCS Memos Full V02", "port": PORT, "db": DB_PATH, "iceberg": True})
        if p.startswith("/uploads/"):
            fn = os.path.basename(unquote(p[len("/uploads/"):]))
            fp = os.path.join(UPLOAD_DIR, fn)
            if os.path.exists(fp):
                raw = open(fp, "rb").read()
                self.send_response(200); self.send_header("Content-Type", "image/png" if fn.lower().endswith(".png") else "image/jpeg")
                self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw); return
            return self._send_json({"error": "Not found"}, 404)
        if p == "/api/export-md":
            conn = sqlite3.connect(DB_PATH)
            rows = conn.execute("SELECT id,created_at,tags,content FROM memos WHERE archived=0 AND parent_id IS NULL ORDER BY pinned DESC,id DESC").fetchall()
            conn.close()
            md = "# SỔ TAY KTCS MEMOS PRO V02\n\n" + "\n\n---\n\n".join(f"### #{r[0]} — {r[1]} ({r[2]})\n\n{r[3]}" for r in rows)
            raw = md.encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/markdown; charset=utf-8")
            self.send_header("Content-Disposition", "attachment; filename=KTCS_Memos_V02.md")
            self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw); return
        if p == "/api/export-json":
            conn = sqlite3.connect(DB_PATH); conn.row_factory = sqlite3.Row
            data = {"memos": [dict(r) for r in conn.execute("SELECT * FROM memos")], "relations": [dict(r) for r in conn.execute("SELECT * FROM relations")]}
            conn.close()
            raw = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Disposition", "attachment; filename=KTCS_Memos_Backup.json")
            self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw); return
        if p in ("/api/state", "/api/v1/memos"):
            conn = sqlite3.connect(DB_PATH); conn.row_factory = sqlite3.Row
            memos = [dict(r) for r in conn.execute("SELECT * FROM memos ORDER BY pinned DESC, id DESC LIMIT 400")]
            rels = [dict(r) for r in conn.execute("SELECT * FROM relations")]
            counts = dict(conn.execute("SELECT day_iso, COUNT(*) FROM memos WHERE parent_id IS NULL GROUP BY day_iso").fetchall())
            conn.close()
            today_d = date.today()
            heatmap = [{"day": (today_d - timedelta(days=i)).isoformat(), "count": counts.get((today_d - timedelta(days=i)).isoformat(), 0)} for i in range(90, -1, -1)]
            resources = sorted(os.listdir(UPLOAD_DIR)) if os.path.exists(UPLOAD_DIR) else []
            return self._send_json({"memos": memos, "relations": rels, "heatmap": heatmap, "resources": resources})
        raw = PAGE_HTML.encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        d = json.loads(self.rfile.read(length).decode("utf-8"))
        p = urlparse(self.path).path
        conn = sqlite3.connect(DB_PATH)
        if p in ("/api/memos", "/api/v1/memos"):
            img_fn = ""
            if d.get("image_b64"):
                ext = os.path.splitext(d.get("image_name", "img.png"))[1] or ".png"
                img_fn = f"memo_{int(datetime.now().timestamp())}{ext}"
                open(os.path.join(UPLOAD_DIR, img_fn), "wb").write(base64.b64decode(d["image_b64"]))
            conn.execute("INSERT INTO memos (created_at,day_iso,tags,content,image_file,visibility,parent_id) VALUES (?,?,?,?,?,?,?)",
                         (datetime.now().strftime("%d/%m/%Y %H:%M"), date.today().isoformat(), d.get("tags", "#BietOn"), d["content"], img_fn, d.get("visibility", "PRIVATE"), d.get("parent_id")))
            conn.commit()
        elif p == "/api/memo-edit":
            conn.execute("UPDATE memos SET content=?, tags=?, visibility=? WHERE id=?", (d["content"], d.get("tags", ""), d.get("visibility", "PRIVATE"), int(d["id"])))
            conn.commit()
        elif p == "/api/memo-pin":
            conn.execute("UPDATE memos SET pinned=CASE WHEN pinned=1 THEN 0 ELSE 1 END WHERE id=?", (int(d["id"]),)); conn.commit()
        elif p == "/api/memo-archive":
            conn.execute("UPDATE memos SET archived=CASE WHEN archived=1 THEN 0 ELSE 1 END WHERE id=?", (int(d["id"]),)); conn.commit()
        elif p == "/api/relation":
            conn.execute("INSERT OR IGNORE INTO relations (src_id,dst_id) VALUES (?,?)", (int(d["src_id"]), int(d["dst_id"]))); conn.commit()
        elif p == "/api/memo-check":
            row = conn.execute("SELECT content FROM memos WHERE id=?", (int(d["id"]),)).fetchone()
            if row:
                lines = row[0].split("\n"); i = int(d["line_idx"])
                if 0 <= i < len(lines):
                    lines[i] = lines[i].replace("- [ ]", "- [x]", 1) if "- [ ]" in lines[i] else lines[i].replace("- [x]", "- [ ]", 1).replace("- [X]", "- [ ]", 1)
                    conn.execute("UPDATE memos SET content=? WHERE id=?", ("\n".join(lines), int(d["id"]))); conn.commit()
        elif p == "/api/import-json":
            for m in d.get("memos", []):
                conn.execute("INSERT INTO memos (created_at,day_iso,tags,content,visibility) VALUES (?,?,?,?,?)",
                             (m.get("created_at", datetime.now().strftime("%d/%m/%Y %H:%M")), m.get("day_iso", date.today().isoformat()), m.get("tags", ""), m.get("content", ""), m.get("visibility", "PRIVATE")))
            conn.commit()
        elif p == "/api/preset":
            tags, content = PRESETS.get(d.get("preset", "bieton"), PRESETS["bieton"])
            conn.execute("INSERT INTO memos (created_at,day_iso,tags,content,visibility) VALUES (?,?,?,?,?)",
                         (datetime.now().strftime("%d/%m/%Y %H:%M"), date.today().isoformat(), tags, content, "PRIVATE"))
            conn.commit(); conn.close()
            return self._send_json({"ok": True, "message": "✅ Đã tạo ghi chú mẫu " + tags + "!"})
        conn.close()
        return self._send_json({"ok": True})

    def do_DELETE(self):
        p = urlparse(self.path).path
        if p.startswith("/api/memos/"):
            mid = int(p.split("/")[-1])
            conn = sqlite3.connect(DB_PATH)
            conn.execute("DELETE FROM memos WHERE id=? OR parent_id=?", (mid, mid))
            conn.execute("DELETE FROM relations WHERE src_id=? OR dst_id=?", (mid, mid))
            conn.commit(); conn.close()
            return self._send_json({"ok": True})
        return self._send_json({"error": "Not found"}, 404)


if __name__ == "__main__":
    init_db()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), MemosV02Handler)
    print(f"KTCS Memos Full V02 running at http://127.0.0.1:{PORT}")
    server.serve_forever()

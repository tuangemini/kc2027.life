# -*- coding: utf-8 -*-
"""
excalidraw_studio_server.py — KTCS Excalidraw Studio Full V02 (Cong 8104)
Khoi phuc day du tinh nang goc Excalidraw v2 + 5 Mau KTCSxAI + 8 Icon Offline:
- Infinite Canvas (Pan/Zoom), Hand-drawn Roughness, Line/Arrow Label, Eraser, Sticky, Frame, Image Drop
- Layers (Front/Back), Lock/Unlock, Opacity, Stroke Style (Solid/Dashed/Dotted), Light/Dark Canvas, Snap Grid
- Command Palette & Scene Search (Ctrl+K), Minimap, Mermaid -> Diagram, CSV -> Bar Chart
- Export .excalidraw JSON, SVG Vector, Clipboard Image, PNG kem chu ky Tuan Tu Te Tu Tam
- Kien Truc Tang Bang Troi 2 Che Do (Nhan Than <-> Chuyen Sau)
"""

from __future__ import annotations

import base64
import json
import os
import sys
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

PORT = int(os.environ.get("KTCS_PORT", "8104"))
TPL_DIR = str(_KTCS_CORE_DIR / "excalidraw_templates")
ICON_DIR = str(_KTCS_CORE_DIR / "excalidraw_icons")
SAVE_DIR = os.path.join(str(_KTCS_SECRET_BASE), "excalidraw_saves")
os.makedirs(SAVE_DIR, exist_ok=True)

TOPBAR = build_topbar_html(
    "excalidraw",
    "🎨 Excalidraw Studio V02",
    "5 Mẫu KTCSxAI • Mermaid • SVG • Laser Zoom • Cổng 8104",
)
SHARED_JS = build_shared_js(
    "excalidraw",
    "❓ Hướng Dẫn 60 Giây — Excalidraw Studio Pro",
    [
        "Ở <b>🟢 Chế Độ Nhàn Thân</b>, bấm chọn 1 trong <b>5 Mẫu sơ đồ nấu sẵn</b> bên trái, bấm thả 8 icon offline (Zalo, Messenger, YouTube, Gemini, AI, Drive, Kim cương) rồi bấm <b>📸 Xuất PNG Ký Tên</b>!",
        "<b>Double-click</b> vào bất kỳ khung hay chữ nào để sửa nội dung trực tiếp. Kéo ô vuông góc dưới phải để phóng to/thu nhỏ.",
        "Bật <b>⚙️ Chuyên Sâu</b> để mở trọn bộ tính năng Excalidraw gốc: <b>Hình thoi/Elip/Đường thẳng/Mũi tên có nhãn/Tẩy/Frame trình chiếu/Chèn ảnh từ máy/Nét vẽ tay/Layers Lên-Xuống/Lock/Minimap/Tìm chữ Ctrl+K/Mermaid → Sơ đồ/Biểu đồ CSV &amp; Xuất SVG</b>.",
        "Khi dạy Zoom, bấm <b>🔴 Laser</b> để chỉ bài với tia đỏ tự tan rất chuyên nghiệp.",
    ],
    "Chào mừng bạn đến với KTCS Excalidraw Studio bản đầy đủ. Ở chế độ Nhàn Thân, bạn chọn ngay một trong năm mẫu sơ đồ giảng dạy có sẵn, thả biểu tượng Zalo, Facebook, YouTube, Gemini hoặc Kim cương rồi xuất ảnh PNG kèm chữ ký Tuấn Tử Tế Từ Tâm. Khi bật chế độ Chuyên Sâu, bạn có toàn bộ tính năng bảng vẽ gốc gồm vẽ tay, cục tẩy, khung trình chiếu, chèn ảnh, sơ đồ Mermaid, biểu đồ từ CSV, bản đồ thu nhỏ Minimap, tìm nhanh bằng phím Control K và xuất file vector SVG.",
)

PAGE_HTML = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>KTCS Excalidraw Studio Full V02 — Bảng Vẽ Demo Zoom (8104)</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' fill='%23143a75'/><text x='32' y='44' text-anchor='middle' font-size='34'>🎨</text></svg>">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>
{ICEBERG_CSS}
body {{ display:flex; flex-direction:column; height:100vh; overflow:hidden; }}
.drawbar {{ background:var(--panel); border-bottom:1.5px solid var(--border); padding:0.4rem 0.7rem; display:flex; flex-wrap:wrap; gap:0.35rem; align-items:center; }}
.db {{ border:1.5px solid var(--border); background:var(--panel-alt); color:var(--ink); padding:0.32rem 0.58rem; border-radius:9px; font-family:inherit; font-size:0.78rem; font-weight:700; cursor:pointer; white-space:nowrap; }}
.db:hover, .db.active {{ background:#143a75; color:#fde047; border-color:var(--gold); }}
.db-gold {{ background:var(--gold-btn); color:#0b1b36; border:none; }}
.db-laser {{ background:#dc2626; color:#fff; border:none; }}
.main {{ flex:1; display:flex; overflow:hidden; position:relative; }}
aside.side {{ width:245px; background:var(--panel); border-right:1.5px solid var(--border); padding:0.65rem; overflow-y:auto; display:flex; flex-direction:column; gap:0.75rem; }}
.stitle {{ font-size:0.72rem; font-weight:800; color:var(--sapphire); text-transform:uppercase; margin-bottom:0.3rem; letter-spacing:0.04em; }}
.tbtn {{ width:100%; text-align:left; border:1.5px solid var(--border); background:var(--panel-alt); color:var(--ink); padding:0.42rem 0.55rem; border-radius:9px; font-family:inherit; font-size:0.78rem; font-weight:700; cursor:pointer; margin-bottom:0.3rem; }}
.tbtn:hover, .tbtn.active {{ border-color:var(--gold); background:#143a75; color:#fde047; }}
.igrid {{ display:grid; grid-template-columns:repeat(2,1fr); gap:0.35rem; }}
.icard {{ border:1.5px solid var(--border); background:var(--panel-alt); border-radius:9px; padding:0.35rem; display:flex; flex-direction:column; align-items:center; gap:2px; cursor:pointer; font-size:0.7rem; font-weight:700; }}
.icard:hover {{ border-color:var(--gold); transform:translateY(-1px); }}
.icard img {{ width:28px; height:28px; }}
.stage {{ flex:1; position:relative; overflow:hidden; background:#f8fafc; }}
canvas#board {{ width:100%; height:100%; display:block; }}
canvas#minimap {{ position:absolute; right:12px; bottom:12px; width:170px; height:105px; border:2px solid var(--gold); border-radius:10px; background:rgba(15,35,66,0.82); }}
.sw {{ width:19px; height:19px; border-radius:50%; border:2px solid var(--border); cursor:pointer; display:inline-block; vertical-align:middle; }}
.hint {{ position:absolute; left:10px; bottom:10px; background:rgba(15,35,66,0.86); color:#fde68a; padding:0.3rem 0.65rem; border-radius:8px; font-size:0.72rem; pointer-events:none; }}
</style>
</head>
<body>
{TOPBAR}
<div class="drawbar">
  <button class="db active" id="t-select" onclick="setTool('select')">🖱️ Chọn</button>
  <button class="db" id="t-pan" onclick="setTool('pan')">✋ Kéo bảng</button>
  <button class="db" id="t-rectangle" onclick="setTool('rectangle')">▭ Khung</button>
  <button class="db only-pro" id="t-diamond" onclick="setTool('diamond')">◇ Thoi</button>
  <button class="db only-pro" id="t-ellipse" onclick="setTool('ellipse')">◯ Tròn</button>
  <button class="db only-pro" id="t-line" onclick="setTool('line')">／ Thẳng</button>
  <button class="db" id="t-arrow" onclick="setTool('arrow')">↗ Mũi tên</button>
  <button class="db" id="t-sticky" onclick="setTool('sticky')">🗒️ Sticky</button>
  <button class="db only-pro" id="t-frame" onclick="setTool('frame')">🎞️ Frame</button>
  <button class="db" id="t-freedraw" onclick="setTool('freedraw')">✏️ Bút</button>
  <button class="db only-pro" id="t-eraser" onclick="setTool('eraser')">🧽 Tẩy</button>
  <button class="db" id="t-text" onclick="setTool('text')">🔤 Chữ</button>
  <button class="db" onclick="toggleHighlight()">✨ Tô Nổi Bật</button>
  <button class="db db-laser" id="t-laser" onclick="setTool('laser')">🔴 Laser</button>
  <button class="db" onclick="saveDraft()">💾 Lưu</button>
  <button class="db db-gold" onclick="exportPng()">📸 Xuất PNG Ký Tên</button>
  <button class="db only-pro" onclick="exportSvg()">📐 Xuất SVG</button>
  <button class="db only-pro" onclick="copyClipboard()">📋 Copy Ảnh</button>
</div>
<div class="drawbar only-pro" style="font-size:0.74rem;">
  <span>Màu viền:</span><span id="swStroke"></span>
  <span style="margin-left:6px;">Nền:</span><span id="swBg"></span>
  <label style="margin-left:6px;">Nét:
    <select id="lineStyle" class="db" onchange="applyProp('strokeStyle',this.value)"><option value="solid">Liền</option><option value="dashed">Đứt</option><option value="dotted">Chấm</option></select>
  </label>
  <label>Vẽ tay: <input type="checkbox" id="chkRough" checked onchange="render()"></label>
  <label>Lưới Snap: <input type="checkbox" id="chkSnap"></label>
  <label>Độ mờ: <input type="range" id="opRange" min="25" max="100" value="100" style="width:65px;" onchange="applyProp('opacity',+this.value)"></label>
  <button class="db" onclick="layerMove(1)">⬆ Lên trên</button>
  <button class="db" onclick="layerMove(-1)">⬇ Xuống dưới</button>
  <button class="db" onclick="toggleLock()">🔒 Khóa</button>
  <button class="db" onclick="dupSel()">📋 Nhân bản</button>
  <button class="db" onclick="delSel()">🗑️</button>
  <button class="db" onclick="undo()">↩</button>
  <button class="db" onclick="redo()">↪</button>
  <button class="db" onclick="openMermaid()">🧜 Mermaid</button>
  <button class="db" onclick="openChart()">📊 Chart CSV</button>
  <button class="db" onclick="openCmd()">🔍 Ctrl+K</button>
  <label class="db" style="cursor:pointer;">🖼️ Chèn ảnh<input type="file" accept="image/*" style="display:none" onchange="insertImage(this.files[0])"></label>
  <label class="db" style="cursor:pointer;">📂 Mở file<input type="file" accept=".excalidraw,.json" style="display:none" onchange="importFile(this.files[0])"></label>
  <button class="db" onclick="downloadJson()">⬇️ .excalidraw</button>
  <button class="db" onclick="zoomBy(-0.15)">-</button><span id="zLbl">100%</span><button class="db" onclick="zoomBy(0.15)">+</button>
  <button class="db" onclick="resetCam()">🎯</button>
</div>

<div class="main">
  <aside class="side">
    <div>
      <div class="stitle">📐 5 Mẫu Sơ Đồ KTCSxAI</div>
      <div id="tplList"></div>
    </div>
    <div>
      <div class="stitle">🧩 8 Icon Offline (Bấm Thả)</div>
      <div class="igrid" id="iconGrid"></div>
    </div>
    <div class="only-pro">
      <div class="stitle">💾 Nháp Đã Lưu (Két Riêng)</div>
      <div id="saveList"><small style="color:var(--muted);">Chưa có nháp</small></div>
    </div>
  </aside>
  <div class="stage">
    <canvas id="board"></canvas>
    <canvas id="minimap" class="only-pro" width="170" height="105"></canvas>
    <div class="hint">💡 Double-click để sửa chữ • Kéo ô xanh góc dưới phải để phóng to/thu nhỏ • Bấm ⚙️ Chuyên Sâu mở Mermaid, Chart CSV, SVG &amp; Ctrl+K!</div>
  </div>
</div>

<!-- MODAL EDIT TEXT / MERMAID / CHART / CMD -->
<div class="ktcs-modal-bg" id="dlgBg" onclick="if(event.target===this) closeDlg()">
  <div class="ktcs-modal">
    <h2 id="dlgTitle">✏️ Chỉnh sửa</h2>
    <textarea class="ktcs-in" id="dlgArea" rows="6"></textarea>
    <div style="display:flex;justify-content:flex-end;gap:0.5rem;margin-top:0.8rem;">
      <button class="ktcs-btn ktcs-btn-sec" onclick="closeDlg()">Hủy</button>
      <button class="ktcs-btn" onclick="commitDlg()">✅ Áp Dụng</button>
    </div>
  </div>
</div>

{SHARED_JS}
<script>
const canvas = document.getElementById('board'), ctx = canvas.getContext('2d');
const mini = document.getElementById('minimap'), mctx = mini.getContext('2d');
let elements = [], hist = [], redoStack = [];
let tool = 'select', selectedId = null, mode = null;
let cam = {{x:0, y:0, zoom:1}}, dragOff={{x:0,y:0}}, panStart={{x:0,y:0}};
let drawEl = null, curTitle = '01_Ma_Tran_4_O_Diamond_xAI';
let iconImgs = {{}}, customImgs = {{}}, laserPts = [], hlBrush = false;
let aStroke = '#143a75', aBg = '#e0f2fe', dlgMode = null, editTarget = null;

const STROKES = ['#143a75','#c9920e','#059669','#dc2626','#7c3aed','#ffffff'];
const BGS = ['#e0f2fe','#d1fae5','#fef3c7','#fee2e2','#143a75','transparent'];
document.getElementById('swStroke').innerHTML = STROKES.map(c=>`<span class="sw" style="background:${{c}}" onclick="aStroke='${{c}}';applyProp('strokeColor','${{c}}')"></span>`).join('');
document.getElementById('swBg').innerHTML = BGS.map(c=>`<span class="sw" style="background:${{c==='transparent'?'#fff':c}}" onclick="aBg='${{c}}';applyProp('backgroundColor','${{c}}')"></span>`).join('');

function isDark() {{ return (document.documentElement.getAttribute('data-ktcs-theme')||'light') === 'dark'; }}
window.onKtcsThemeChange = () => render();
function resize() {{ const r=canvas.parentElement.getBoundingClientRect(); canvas.width=r.width*devicePixelRatio; canvas.height=r.height*devicePixelRatio; render(); }}
window.addEventListener('resize', resize);
function toW(cx,cy) {{ const r=canvas.getBoundingClientRect(); return {{x:(cx-r.left-cam.x)/cam.zoom, y:(cy-r.top-cam.y)/cam.zoom}}; }}
function snap(v) {{ return document.getElementById('chkSnap')?.checked ? Math.round(v/20)*20 : v; }}
function zoomBy(d) {{ cam.zoom=Math.max(0.4,Math.min(2.4,+(cam.zoom+d).toFixed(2))); document.getElementById('zLbl').textContent=Math.round(cam.zoom*100)+'%'; render(); }}
function resetCam() {{ cam={{x:0,y:0,zoom:1}}; document.getElementById('zLbl').textContent='100%'; render(); }}
function pushH() {{ hist.push(JSON.stringify(elements)); if(hist.length>40) hist.shift(); redoStack=[]; }}
function undo() {{ if(!hist.length) return; redoStack.push(JSON.stringify(elements)); elements=JSON.parse(hist.pop()); selectedId=null; render(); }}
function redo() {{ if(!redoStack.length) return; hist.push(JSON.stringify(elements)); elements=JSON.parse(redoStack.pop()); selectedId=null; render(); }}
function setTool(t) {{ tool=t; hlBrush=false; document.querySelectorAll('.drawbar .db').forEach(b=>b.classList.remove('active')); document.getElementById('t-'+t)?.classList.add('active'); canvas.style.cursor=t==='pan'?'grab':(t==='select'?'default':'crosshair'); }}
function applyProp(p,v) {{ if(!selectedId) return; const el=elements.find(e=>e.id===selectedId); if(!el||el.locked) return; pushH(); el[p]=v; render(); }}
function layerMove(dir) {{ if(!selectedId) return; const i=elements.findIndex(e=>e.id===selectedId); if(i<0) return; pushH(); const [el]=elements.splice(i,1); const ni=dir>0?elements.length:0; elements.splice(ni,0,el); render(); }}
function toggleLock() {{ if(!selectedId) return; const el=elements.find(e=>e.id===selectedId); if(el){{ el.locked=!el.locked; window.ktcsToast(el.locked?'🔒 Đã khóa phần tử':'🔓 Đã mở khóa'); render(); }} }}
function delSel() {{ if(!selectedId) return; pushH(); elements=elements.filter(e=>e.id!==selectedId && e.containerId!==selectedId); selectedId=null; render(); }}
function dupSel() {{ if(!selectedId) return; const el=elements.find(e=>e.id===selectedId); if(!el) return; pushH(); const c=JSON.parse(JSON.stringify(el)); c.id=el.type+'_'+Date.now(); c.x+=24; c.y+=24; elements.push(c); elements.filter(k=>k.containerId===el.id).forEach(t=>{{ const tc=JSON.parse(JSON.stringify(t)); tc.id='t_'+Date.now()+Math.random(); tc.containerId=c.id; tc.x+=24; tc.y+=24; elements.push(tc); }}); selectedId=c.id; render(); }}
function toggleHighlight() {{
  if(selectedId) {{ const el=elements.find(e=>e.id===selectedId); if(el){{ pushH(); el.customData=el.customData||{{}}; el.customData.highlighted=!el.customData.highlighted; render(); return window.ktcsToast('✨ Đã bật/tắt Tô Nổi Bật!'); }} }}
  setTool('freedraw'); hlBrush=true; window.ktcsToast('✨ Bút dạ quang vàng đã bật!');
}}

function drawScene(c, w, h, withSig=false) {{
  const dark = isDark();
  c.save();
  c.fillStyle = dark ? '#0b162c' : '#f4f7fc'; c.fillRect(0,0,w,h);
  if(!withSig) {{ c.translate(cam.x,cam.y); c.scale(cam.zoom,cam.zoom); }}
  c.strokeStyle = dark ? 'rgba(148,163,184,0.1)' : 'rgba(20,58,117,0.07)'; c.lineWidth=1;
  for(let gx=-400;gx<2200;gx+=28){{ c.beginPath(); c.moveTo(gx,-400); c.lineTo(gx,1500); c.stroke(); }}
  for(let gy=-400;gy<1500;gy+=28){{ c.beginPath(); c.moveTo(-400,gy); c.lineTo(2200,gy); c.stroke(); }}

  const rough = document.getElementById('chkRough')?.checked;
  for(const el of elements) {{
    if(el.isDeleted) continue;
    c.save();
    c.globalAlpha = (el.opacity ?? 100)/100;
    if(el.strokeStyle==='dashed') c.setLineDash([10,6]);
    else if(el.strokeStyle==='dotted') c.setLineDash([3,5]);
    const isHL = el.customData && el.customData.highlighted;
    if(isHL) {{ c.shadowColor='#f5c542'; c.shadowBlur=22; }}

    if(el.type==='rectangle' || el.type==='sticky' || el.type==='frame') {{
      c.beginPath(); c.roundRect(el.x, el.y, el.width, el.height, el.type==='sticky'?4:12);
      if(el.type==='frame') {{
        c.fillStyle = dark?'rgba(255,255,255,0.04)':'rgba(20,58,117,0.04)'; c.fill();
        c.setLineDash([8,5]); c.strokeStyle='#64748b'; c.lineWidth=2; c.stroke();
        c.setLineDash([]); c.fillStyle='#64748b'; c.font='700 13px Be Vietnam Pro'; c.fillText(el.name||'Slide Frame', el.x+8, el.y-8);
      }} else {{
        c.fillStyle = el.backgroundColor || (el.type==='sticky'?'#fef08a':'#e0f2fe');
        if(c.fillStyle!=='transparent') c.fill();
        c.strokeStyle = isHL?'#f59e0b':(el.strokeColor||'#143a75');
        c.lineWidth = isHL?4:(el.strokeWidth||2); c.stroke();
        if(rough && el.type!=='sticky') {{ c.strokeRect(el.x+1.5, el.y+1.2, el.width-2, el.height-2); }}
      }}
    }} else if(el.type==='diamond') {{
      const cx=el.x+el.width/2, cy=el.y+el.height/2;
      c.beginPath(); c.moveTo(cx,el.y); c.lineTo(el.x+el.width,cy); c.lineTo(cx,el.y+el.height); c.lineTo(el.x,cy); c.closePath();
      c.fillStyle=el.backgroundColor||'#fef3c7'; if(c.fillStyle!=='transparent') c.fill();
      c.strokeStyle=el.strokeColor||'#c9920e'; c.lineWidth=2.5; c.stroke();
    }} else if(el.type==='ellipse') {{
      c.beginPath(); c.ellipse(el.x+el.width/2,el.y+el.height/2,el.width/2,el.height/2,0,0,Math.PI*2);
      c.fillStyle=el.backgroundColor||'#d1fae5'; if(c.fillStyle!=='transparent') c.fill();
      c.strokeStyle=el.strokeColor||'#059669'; c.lineWidth=2.5; c.stroke();
    }} else if(el.type==='line' || el.type==='arrow') {{
      const pts=el.points||[[0,0],[el.width,el.height]];
      const x1=el.x+pts[0][0], y1=el.y+pts[0][1], x2=el.x+pts[pts.length-1][0], y2=el.y+pts[pts.length-1][1];
      c.strokeStyle=el.strokeColor||'#143a75'; c.lineWidth=el.strokeWidth||3;
      c.beginPath(); c.moveTo(x1,y1); c.lineTo(x2,y2); c.stroke();
      if(el.type==='arrow') {{
        const a=Math.atan2(y2-y1,x2-x1); c.setLineDash([]);
        c.beginPath(); c.moveTo(x2,y2); c.lineTo(x2-13*Math.cos(a-0.45),y2-13*Math.sin(a-0.45)); c.lineTo(x2-13*Math.cos(a+0.45),y2-13*Math.sin(a+0.45)); c.closePath();
        c.fillStyle=el.strokeColor||'#143a75'; c.fill();
      }}
      if(el.label) {{ c.fillStyle=dark?'#fde047':'#143a75'; c.font='700 13px Be Vietnam Pro'; c.textAlign='center'; c.fillText(el.label, (x1+x2)/2, (y1+y2)/2-8); }}
    }} else if(el.type==='freedraw') {{
      const pts=el.points||[]; if(pts.length>1){{ c.strokeStyle=el.strokeColor||'#143a75'; c.lineWidth=el.strokeWidth||4; c.lineCap='round'; c.beginPath(); c.moveTo(el.x+pts[0][0],el.y+pts[0][1]); for(let i=1;i<pts.length;i++) c.lineTo(el.x+pts[i][0],el.y+pts[i][1]); c.stroke(); }}
    }} else if(el.type==='text') {{
      let tcol = el.strokeColor || (dark?'#f8fafc':'#0f2342');
      if(!dark && !el.containerId && (tcol.toLowerCase()==='#f5c542' || tcol.toLowerCase()==='#fde047' || tcol.toLowerCase()==='#ffffff')) tcol = '#143a75';
      c.fillStyle = tcol;
      const fs = el.fontSize||18; c.font=`700 ${{fs}}px "Be Vietnam Pro", Arial, sans-serif`; c.textAlign='center'; c.textBaseline='middle';
      const lines=(el.text||'').split('\\n'), lh=fs*1.4;
      const cx=el.x+(el.width||200)/2, sy=el.y+(el.height||lh*lines.length)/2-((lines.length-1)*lh)/2;
      lines.forEach((l,i)=>c.fillText(l,cx,sy+i*lh));
    }} else if(el.type==='ktcs_icon') {{
      const im=iconImgs[el.iconId]; if(im&&im.complete) c.drawImage(im,el.x,el.y,el.width,el.height);
      c.fillStyle=dark?'#fde68a':'#143a75'; c.font='700 12.5px Be Vietnam Pro'; c.textAlign='center'; c.fillText(el.label||'',el.x+el.width/2,el.y+el.height+15);
    }} else if(el.type==='image') {{
      const im=customImgs[el.id]; if(im&&im.complete) c.drawImage(im,el.x,el.y,el.width,el.height);
    }}
    if(!withSig && el.id===selectedId) {{
      c.setLineDash([5,4]); c.strokeStyle='#0ea5e9'; c.lineWidth=2;
      const ew=el.width||60, eh=el.height||60;
      c.strokeRect(el.x-4,el.y-4,ew+8,eh+8);
      c.setLineDash([]); c.fillStyle='#0ea5e9'; c.fillRect(el.x+ew-2,el.y+eh-2,12,12);
    }}
    c.restore();
  }}
  if(!withSig && laserPts.length>1) {{
    const now=Date.now();
    for(let i=1;i<laserPts.length;i++) {{
      const age=(now-laserPts[i].t)/1300; if(age>=1) continue;
      c.save(); c.strokeStyle=`rgba(239,68,68,${{1-age}})`; c.shadowColor='#ef4444'; c.shadowBlur=14; c.lineWidth=(1-age)*7+2; c.lineCap='round';
      c.beginPath(); c.moveTo(laserPts[i-1].x,laserPts[i-1].y); c.lineTo(laserPts[i].x,laserPts[i].y); c.stroke(); c.restore();
    }}
  }}
  c.restore();

  if(withSig) {{
    const bh=52; c.fillStyle='#0f2342'; c.fillRect(0,h-bh,w,bh);
    c.strokeStyle='#f5c542'; c.lineWidth=2; c.beginPath(); c.moveTo(0,h-bh); c.lineTo(w,h-bh); c.stroke();
    c.fillStyle='#f5c542'; c.font='800 18px Be Vietnam Pro'; c.textAlign='left';
    c.fillText('✍️ Tuấn Tử Tế — Từ Tâm   •   Kiến Tạo Cuộc Sống xAI   •   Diamond xAI 2027', 22, h-18);
    c.fillStyle='#bae6fd'; c.font='600 14px Be Vietnam Pro'; c.textAlign='right';
    c.fillText('https://kc2027.life  •  ' + new Date().toLocaleDateString('vi-VN'), w-22, h-19);
  }}
}}

function renderMinimap() {{
  if(!mini) return;
  mctx.clearRect(0,0,170,105); mctx.fillStyle='rgba(15,35,66,0.9)'; mctx.fillRect(0,0,170,105);
  elements.forEach(e=>{{ if(e.isDeleted||e.type==='text') return; mctx.fillStyle='#f5c542'; mctx.fillRect((e.x||0)*0.12+10, (e.y||0)*0.12+10, Math.max(4,(e.width||20)*0.12), Math.max(3,(e.height||20)*0.12)); }});
}}
function render() {{
  const r=canvas.parentElement.getBoundingClientRect();
  ctx.setTransform(devicePixelRatio,0,0,devicePixelRatio,0,0);
  drawScene(ctx, r.width, r.height, false);
  renderMinimap();
}}
setInterval(()=>{{ if(laserPts.length){{ laserPts=laserPts.filter(p=>Date.now()-p.t<1300); render(); }} }}, 45);
function hit(x,y) {{ for(let i=elements.length-1;i>=0;i--){{ const e=elements[i]; if(e.containerId) continue; const w=Math.max(e.width||40,40), h=Math.max(e.height||40,40); if(x>=e.x-8&&x<=e.x+w+8&&y>=e.y-8&&y<=e.y+h+8) return e; }} return null; }}

canvas.addEventListener('mousedown', e=>{{
  const w=toW(e.clientX,e.clientY);
  if(tool==='pan'){{ mode='pan'; panStart={{x:e.clientX-cam.x,y:e.clientY-cam.y}}; return; }}
  if(tool==='laser'){{ mode='laser'; laserPts.push({{x:w.x,y:w.y,t:Date.now()}}); return; }}
  if(tool==='eraser'){{ const h=hit(w.x,w.y); if(h&&!h.locked){{ pushH(); elements=elements.filter(i=>i.id!==h.id&&i.containerId!==h.id); render(); }} return; }}
  if(tool==='select'){{
    if(selectedId){{ const s=elements.find(i=>i.id===selectedId); if(s&&!s.locked&&w.x>=s.x+(s.width||60)-8&&w.x<=s.x+(s.width||60)+16&&w.y>=s.y+(s.height||60)-8&&w.y<=s.y+(s.height||60)+16){{ mode='resize'; pushH(); return; }} }}
    const h=hit(w.x,w.y); selectedId=h?h.id:null; if(h&&!h.locked){{ mode='drag'; dragOff={{x:w.x-h.x,y:w.y-h.y}}; pushH(); }} render(); return;
  }}
  if(tool==='text'){{ const t=prompt('Nhập chữ:','Ý tưởng mới'); if(t){{ pushH(); elements.push({{id:'tx_'+Date.now(),type:'text',x:snap(w.x),y:snap(w.y),width:220,height:42,text:t,fontSize:20,strokeColor:aStroke}}); render(); }} setTool('select'); return; }}
  if(tool==='sticky'){{ const t=prompt('Nội dung Sticky Note:','Điểm nhấn Ô 2'); if(t){{ pushH(); const sid='st_'+Date.now(); elements.push({{id:sid,type:'sticky',x:snap(w.x),y:snap(w.y),width:200,height:140,backgroundColor:'#fef08a',strokeColor:'#d97706'}}); elements.push({{id:'t_'+Date.now(),type:'text',x:snap(w.x)+10,y:snap(w.y)+10,width:180,height:120,text:t,fontSize:16,strokeColor:'#0f172a',containerId:sid}}); render(); }} setTool('select'); return; }}
  mode='draw'; pushH();
  if(['rectangle','diamond','ellipse','frame'].includes(tool)) drawEl={{id:tool+'_'+Date.now(),type:tool,x:snap(w.x),y:snap(w.y),width:20,height:20,strokeColor:aStroke,backgroundColor:aBg,name:tool==='frame'?'Khung Trình Chiếu':''}};
  else if(tool==='arrow'||tool==='line') drawEl={{id:tool+'_'+Date.now(),type:tool,x:w.x,y:w.y,width:0,height:0,points:[[0,0],[1,1]],strokeColor:aStroke,strokeWidth:3}};
  else if(tool==='freedraw') drawEl={{id:'p_'+Date.now(),type:'freedraw',x:w.x,y:w.y,width:10,height:10,points:[[0,0]],strokeColor:hlBrush?'#facc15':aStroke,strokeWidth:hlBrush?18:4,opacity:hlBrush?45:100}};
  if(drawEl) elements.push(drawEl);
}});
canvas.addEventListener('mousemove', e=>{{
  const w=toW(e.clientX,e.clientY);
  if(mode==='pan'){{ cam.x=e.clientX-panStart.x; cam.y=e.clientY-panStart.y; render(); return; }}
  if(mode==='laser'){{ laserPts.push({{x:w.x,y:w.y,t:Date.now()}}); render(); return; }}
  if(mode==='drag'&&selectedId){{ const el=elements.find(i=>i.id===selectedId); if(el){{ const dx=snap(w.x-dragOff.x)-el.x, dy=snap(w.y-dragOff.y)-el.y; el.x+=dx; el.y+=dy; elements.filter(c=>c.containerId===el.id).forEach(c=>{{c.x+=dx;c.y+=dy;}}); render(); }} }}
  else if(mode==='resize'&&selectedId){{ const el=elements.find(i=>i.id===selectedId); if(el){{ el.width=Math.max(40,snap(w.x-el.x)); el.height=Math.max(40,snap(w.y-el.y)); elements.filter(c=>c.containerId===el.id).forEach(c=>{{c.width=el.width-20;c.height=el.height-20;}}); render(); }} }}
  else if(mode==='draw'&&drawEl){{ if(['rectangle','diamond','ellipse','frame'].includes(drawEl.type)){{ drawEl.width=Math.max(24,snap(w.x-drawEl.x)); drawEl.height=Math.max(24,snap(w.y-drawEl.y)); }} else if(drawEl.type==='arrow'||drawEl.type==='line'){{ drawEl.points[1]=[w.x-drawEl.x,w.y-drawEl.y]; drawEl.width=Math.abs(w.x-drawEl.x); drawEl.height=Math.abs(w.y-drawEl.y); }} else if(drawEl.type==='freedraw'){{ drawEl.points.push([w.x-drawEl.x,w.y-drawEl.y]); }} render(); }}
}});
window.addEventListener('mouseup', ()=>{{ mode=null; drawEl=null; render(); }});

canvas.addEventListener('dblclick', e=>{{
  const h=hit(toW(e.clientX,e.clientY).x,toW(e.clientX,e.clientY).y); if(!h) return;
  let t=h.type==='text'?h:elements.find(c=>c.containerId===h.id);
  if(h.type==='arrow'){{ const lb=prompt('Nhãn chữ trên mũi tên:',h.label||''); if(lb!==null){{ h.label=lb; render(); }} return; }}
  if(!t && ['rectangle','diamond','ellipse','sticky'].includes(h.type)){{ t={{id:'t_'+Date.now(),type:'text',x:h.x+10,y:h.y+10,width:h.width-20,height:h.height-20,text:'',fontSize:17,strokeColor:'#0f2342',containerId:h.id}}; elements.push(t); }}
  if(t){{ editTarget=t; dlgMode='text'; document.getElementById('dlgTitle').textContent='✏️ Sửa Nội Dung Chữ'; document.getElementById('dlgArea').value=t.text||''; document.getElementById('dlgBg').style.display='flex'; }}
}});
function openMermaid(){{ dlgMode='mermaid'; document.getElementById('dlgTitle').textContent='🧜 Sinh Sơ Đồ Từ Mã Mermaid'; document.getElementById('dlgArea').value='Ý tưởng -> AI xAI -> Bài giảng -> Lan tỏa Zalo'; document.getElementById('dlgBg').style.display='flex'; }}
function openChart(){{ dlgMode='chart'; document.getElementById('dlgTitle').textContent='📊 Sinh Biểu Đồ Cột Từ Số Liệu CSV'; document.getElementById('dlgArea').value='Thân,85\\nTâm,90\\nTrí,78\\nAI Ô 2,95'; document.getElementById('dlgBg').style.display='flex'; }}
function openCmd(){{ dlgMode='search'; document.getElementById('dlgTitle').textContent='🔍 Tìm Nhanh Chữ Trong Sơ Đồ (Ctrl+K)'; document.getElementById('dlgArea').value=''; document.getElementById('dlgBg').style.display='flex'; }}
function closeDlg(){{ document.getElementById('dlgBg').style.display='none'; }}
function commitDlg(){{
  const val=document.getElementById('dlgArea').value.trim();
  if(dlgMode==='text'&&editTarget){{ pushH(); editTarget.text=document.getElementById('dlgArea').value; }}
  else if(dlgMode==='mermaid'&&val){{
    pushH(); const nodes=val.split(/->|-->/).map(s=>s.trim()).filter(Boolean);
    nodes.forEach((lb,i)=>{{ const x=60+i*220, y=220, rid='m_'+Date.now()+'_'+i; elements.push({{id:rid,type:'rectangle',x,y,width:170,height:80,strokeColor:'#143a75',backgroundColor:'#e0f2fe'}}); elements.push({{id:'mt_'+Date.now()+'_'+i,type:'text',x:x+10,y:y+10,width:150,height:60,text:lb,fontSize:16,strokeColor:'#0f2342',containerId:rid}}); if(i>0) elements.push({{id:'ma_'+Date.now()+'_'+i,type:'arrow',x:x-45,y:y+40,width:40,height:0,points:[[0,0],[40,0]],strokeColor:'#c9920e',strokeWidth:3}}); }});
    window.ktcsToast('🧜 Đã sinh sơ đồ Mermaid gồm '+nodes.length+' bước!');
  }}
  else if(dlgMode==='chart'&&val){{
    pushH(); const rows=val.split('\\n').map(l=>l.split(',')).filter(r=>r.length>=2);
    rows.forEach((r,i)=>{{ const v=Math.max(10,parseFloat(r[1])||0), h=v*2, x=140+i*120, y=420-h; elements.push({{id:'bc_'+Date.now()+'_'+i,type:'rectangle',x,y,width:76,height:h,strokeColor:'#047857',backgroundColor:'#34d399'}}); elements.push({{id:'bt_'+Date.now()+'_'+i,type:'text',x:x-10,y:430,width:96,height:26,text:r[0].trim()+' ('+v+')',fontSize:14,strokeColor:'#0f2342'}}); }});
    window.ktcsToast('📊 Đã sinh biểu đồ cột từ số liệu CSV!');
  }}
  else if(dlgMode==='search'&&val){{
    const hit=elements.find(e=>e.text&&e.text.toLowerCase().includes(val.toLowerCase()));
    if(hit){{ selectedId=hit.containerId||hit.id; window.ktcsToast('🔍 Đã chọn phần tử chứa "'+val+'"!'); }} else window.ktcsToast('Không tìm thấy "'+val+'"');
  }}
  closeDlg(); render();
}}
window.addEventListener('keydown', e=>{{
  if(e.ctrlKey&&e.key.toLowerCase()==='k'){{ e.preventDefault(); openCmd(); }}
  if(document.getElementById('dlgBg').style.display==='flex') return;
  if(e.ctrlKey&&e.key.toLowerCase()==='z'){{ e.preventDefault(); undo(); }}
  if(e.ctrlKey&&e.key.toLowerCase()==='y'){{ e.preventDefault(); redo(); }}
  if(e.ctrlKey&&e.key.toLowerCase()==='d'){{ e.preventDefault(); dupSel(); }}
  if(e.key==='Delete') delSel();
}});

function insertImage(f){{ if(!f) return; const r=new FileReader(); r.onload=()=>{{ const id='img_'+Date.now(); const im=new Image(); im.onload=()=>{{ customImgs[id]=im; pushH(); elements.push({{id,type:'image',x:120,y:120,width:Math.min(320,im.width),height:Math.min(240,im.height)}}); selectedId=id; render(); }}; im.src=r.result; }}; r.readAsDataURL(f); }}
async function loadTemplates(){{ const list=await (await fetch('/api/templates')).json(); document.getElementById('tplList').innerHTML=list.map((f,i)=>`<button class="tbtn ${{i===0?'active':''}}" onclick="openTpl('${{f.file}}',this)">${{f.label}}</button>`).join(''); if(list.length) openTpl(list[0].file, document.querySelector('.tbtn')); }}
async function openTpl(file,btn){{ document.querySelectorAll('.tbtn').forEach(b=>b.classList.remove('active')); if(btn) btn.classList.add('active'); const d=await (await fetch('/api/template/'+encodeURIComponent(file))).json(); elements=d.elements||[]; curTitle=file.replace('.excalidraw',''); selectedId=null; resetCam(); }}
async function loadIcons(){{ const icons=await (await fetch('/api/icons')).json(); icons.forEach(ic=>{{ const im=new Image(); im.src='/icons/'+ic.file; iconImgs[ic.id]=im; }}); document.getElementById('iconGrid').innerHTML=icons.map(ic=>`<div class="icard" onclick="dropIcon('${{ic.id}}','${{ic.label}}')"><img src="/icons/${{ic.file}}"><span>${{ic.label}}</span></div>`).join(''); }}
function dropIcon(id,label){{ pushH(); const r=canvas.parentElement.getBoundingClientRect(); const el={{id:'ic_'+Date.now(),type:'ktcs_icon',iconId:id,label,x:Math.round(r.width*0.4),y:Math.round(r.height*0.4),width:64,height:64}}; elements.push(el); selectedId=el.id; setTool('select'); render(); }}
async function saveDraft(){{ const n=prompt('Tên bản nháp:',curTitle+'_V02'); if(!n) return; const d=await (await fetch('/api/save',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{name:n,doc:{{type:'excalidraw',version:2,elements}}}})}})).json(); window.ktcsToast('💾 Đã lưu: '+d.file); loadSaves(); }}
async function loadSaves(){{ const l=await (await fetch('/api/saves')).json(); if(!l.length) return; document.getElementById('saveList').innerHTML=l.map(f=>`<button class="tbtn" onclick="openSave('${{f}}')">📄 ${{f}}</button>`).join(''); }}
async function openSave(f){{ const d=await (await fetch('/api/save/'+encodeURIComponent(f))).json(); elements=d.elements||[]; curTitle=f.replace('.excalidraw',''); resetCam(); }}
function downloadJson(){{ const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([JSON.stringify({{type:'excalidraw',version:2,elements}},null,2)],{{type:'application/json'}})); a.download=curTitle+'.excalidraw'; a.click(); }}
function importFile(f){{ if(!f) return; f.text().then(t=>{{ const d=JSON.parse(t); elements=d.elements||[]; resetCam(); window.ktcsToast('📂 Đã mở '+f.name); }}); }}
function exportSvg(){{
  const body = elements.map(e=>{{ if(e.type==='rectangle'||e.type==='sticky') return `<rect x="${{e.x}}" y="${{e.y}}" width="${{e.width}}" height="${{e.height}}" rx="10" fill="${{e.backgroundColor||'#e0f2fe'}}" stroke="${{e.strokeColor||'#143a75'}}" stroke-width="2"/>`; if(e.type==='text') return `<text x="${{e.x+(e.width||100)/2}}" y="${{e.y+(e.height||30)/2}}" text-anchor="middle" font-family="Be Vietnam Pro" font-size="${{e.fontSize||18}}" fill="${{e.strokeColor||'#0f2342'}}">${{(e.text||'').replace(/&/g,'&amp;')}}</text>`; return ''; }}).join('');
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="680">${{body}}</svg>`;
  const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([svg],{{type:'image/svg+xml'}})); a.download=curTitle+'.svg'; a.click(); window.ktcsToast('📐 Đã xuất vector SVG!');
}}
async function copyClipboard(){{
  const off=document.createElement('canvas'); off.width=1280; off.height=720; drawScene(off.getContext('2d'),1280,720,true);
  off.toBlob(async b=>{{ try{{ await navigator.clipboard.write([new ClipboardItem({{'image/png':b}})]); window.ktcsToast('📋 Đã copy ảnh bảng vẽ vào Clipboard!'); }}catch(e){{ window.ktcsToast('Dùng nút Xuất PNG nếu trình duyệt chặn Clipboard.'); }} }});
}}
async function exportPng(){{
  const off=document.createElement('canvas'); off.width=1366; off.height=768; drawScene(off.getContext('2d'),1366,768,true);
  const url=off.toDataURL('image/png'); const a=document.createElement('a'); a.href=url; a.download=curTitle+'_TuanTuTe_TuTam.png'; a.click();
  await fetch('/api/export-png',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{name:curTitle+'_TuanTuTe_TuTam.png',data_url:url}})}});
  window.ktcsToast('📸 Đã xuất PNG kèm chữ ký Tuấn Tử Tế Từ Tâm!');
}}
resize(); loadIcons(); loadTemplates(); loadSaves();
</script>
</body>
</html>
"""


class ExcalidrawV02Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def do_HEAD(self):
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()

    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/favicon.ico":
            self.send_response(204); self.end_headers(); return
        if p in ("/api/health", "/health"):
            tpls = [f for f in os.listdir(TPL_DIR) if f.endswith(".excalidraw")] if os.path.exists(TPL_DIR) else []
            return self._send_json({"ok": True, "app": "KTCS Excalidraw Studio Full V02", "port": PORT, "templates": len(tpls), "iceberg": True})
        if p == "/api/templates":
            labels = {
                "01_Ma_Tran_4_O_Diamond_xAI.excalidraw": "1. Ma Trận Diamond xAI",
                "02_Kien_Truc_3_Ngan_Lego_GitHub.excalidraw": "2. Kiến Trúc 3 Ngăn Lego",
                "03_Dong_Chay_Noi_Dung_1_Cham.excalidraw": "3. Dòng Chảy Nội Dung",
                "04_Ban_Do_SMART_90_Ngay.excalidraw": "5. Bản Đồ SMART 90 Ngày",
                "05_Ban_Do_Than_Tam_Tri_AI.excalidraw": "6. Thân – Tâm – Trí + AI",
            }
            files = sorted([f for f in os.listdir(TPL_DIR) if f.endswith(".excalidraw")])
            return self._send_json([{"file": f, "label": labels.get(f, f)} for f in files])
        if p.startswith("/api/template/"):
            fp = os.path.join(TPL_DIR, os.path.basename(unquote(p[len("/api/template/"):])))
            return self._send_json(json.load(open(fp, encoding="utf-8"))) if os.path.exists(fp) else self._send_json({"error": "Not found"}, 404)
        if p == "/api/icons":
            return self._send_json(json.load(open(os.path.join(ICON_DIR, "icons_manifest.json"), encoding="utf-8")))
        if p.startswith("/icons/"):
            fp = os.path.join(ICON_DIR, os.path.basename(unquote(p[len("/icons/"):])))
            if os.path.exists(fp):
                raw = open(fp, "rb").read()
                self.send_response(200); self.send_header("Content-Type", "image/svg+xml")
                self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw); return
            return self._send_json({"error": "Not found"}, 404)
        if p == "/api/saves":
            return self._send_json(sorted([f for f in os.listdir(SAVE_DIR) if f.endswith(".excalidraw")], reverse=True))
        if p.startswith("/api/save/"):
            fp = os.path.join(SAVE_DIR, os.path.basename(unquote(p[len("/api/save/"):])))
            return self._send_json(json.load(open(fp, encoding="utf-8"))) if os.path.exists(fp) else self._send_json({"error": "Not found"}, 404)
        raw = PAGE_HTML.encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        d = json.loads(self.rfile.read(length).decode("utf-8"))
        p = urlparse(self.path).path
        if p == "/api/save":
            safe = "".join(c for c in d.get("name", "nhap") if c.isalnum() or c in ("_", "-")) or "nhap"
            fn = f"{safe}.excalidraw"
            json.dump(d["doc"], open(os.path.join(SAVE_DIR, fn), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
            return self._send_json({"ok": True, "file": fn})
        if p == "/api/export-png":
            safe = "".join(c for c in d.get("name", "out.png") if c.isalnum() or c in ("_", "-", "."))
            open(os.path.join(SAVE_DIR, safe), "wb").write(base64.b64decode(d["data_url"].split(",", 1)[1]))
            return self._send_json({"ok": True, "file": safe})
        return self._send_json({"error": "Not found"}, 404)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), ExcalidrawV02Handler)
    print(f"KTCS Excalidraw Studio Full V02 running at http://127.0.0.1:{PORT}")
    server.serve_forever()

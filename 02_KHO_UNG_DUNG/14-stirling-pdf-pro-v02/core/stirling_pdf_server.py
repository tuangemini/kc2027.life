# -*- coding: utf-8 -*-
"""
stirling_pdf_server.py — KTCS Stirling-PDF Full V02 (Cong 8101)
Bao toan & mo rong day du 6 nhom (36 cong cu PDF chay that 100% bang PyMuPDF + Pillow + qrcode)
Boc ao Kien Truc Tang Bang Troi 2 Che Do (Nhan Than <-> Chuyen Sau)
"""

from __future__ import annotations

import base64
import difflib
import io
import json
import os
import sys
import traceback
import zipfile
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import fitz  # PyMuPDF
import qrcode
from PIL import Image, ImageOps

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

PORT = int(os.environ.get("KTCS_PORT", "8101"))
WORKSPACE = os.path.join(str(_KTCS_SECRET_BASE), "pdf_workspace")
os.makedirs(WORKSPACE, exist_ok=True)

TOPBAR = build_topbar_html(
    "stirling",
    "📄 Stirling-PDF Pro V02",
    "Đủ 6 nhóm • 36 công cụ PDF cục bộ 100% • Cổng 8101",
)
SHARED_JS = build_shared_js(
    "stirling",
    "❓ Hướng Dẫn 60 Giây — Stirling-PDF Pro",
    [
        "Ở <b>🟢 Chế Độ Nhàn Thân</b>, bấm ngay <b>✨ Chạy Thử Mẫu Ngay</b> ở một trong 5 thẻ Preset nấu sẵn để xem PDF được xử lý tức thì trong 2 giây.",
        "Khi cần ghép hồ sơ, tách trang, ký tay hay nén gửi Zalo, chỉ cần chọn tệp PDF trên máy — toàn bộ chạy 100% nội bộ, không bao giờ tải lên web lạ.",
        "Muốn dùng trọn bộ <b>36 công cụ gốc</b> (Cắt lề, N-up, Redaction che mật, Chèn QR, So sánh Diff, Sửa lỗi, Pipeline đa bước...), bấm công tắc <b>⚙️ Chuyên Sâu</b> ở thanh trên.",
        "Dùng <b>A- / A+</b> để phóng to chữ tối thiểu 18px, <b>🌙 Tối / ☀️ Sáng</b> để dịu mắt và <b>Ctrl + Shift + Q</b> khi muốn dừng khẩn cấp.",
    ],
    "Chào mừng bạn đến với Stirling PDF bản nâng cấp đầy đủ của Kiến Tạo Cuộc Sống ích ây ai. Ở chế độ Nhàn Thân, bạn chỉ cần bấm Chạy Thử Mẫu Ngay ở một trong năm thẻ có sẵn để trải nghiệm ký tay, đóng dấu, ghép trang và nén gửi Zalo. Khi muốn dùng trọn bộ ba mươi sáu công cụ chuyên sâu như che đen thông tin mật, tạo mã QR hay chạy quy trình tự động nhiều bước, hãy bật công tắc Chuyên Sâu ở phía trên. Mọi tài liệu của bạn được xử lý hoàn toàn tại máy tính, an toàn tuyệt đối.",
)

PAGE_HTML = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>KTCS Stirling-PDF Full V02 — 36 Công Cụ PDF Tại Máy (8101)</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' fill='%23143a75'/><text x='32' y='44' text-anchor='middle' font-size='34'>📄</text></svg>">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>
{ICEBERG_CSS}
.pro-layout {{ display:grid; grid-template-columns:300px 1fr; gap:1rem; align-items:start; }}
@media (max-width:980px) {{ .pro-layout {{ grid-template-columns:1fr; }} }}
.cat-box {{ background:var(--panel); border:1.5px solid var(--border); border-radius:16px; padding:0.75rem; position:sticky; top:5.2rem; max-height:calc(100vh - 6.2rem); overflow-y:auto; }}
.cat-title {{ font-size:0.74rem; font-weight:800; color:var(--gold); text-transform:uppercase; margin:0.65rem 0 0.3rem; letter-spacing:0.04em; }}
.tool-btn {{ width:100%; text-align:left; border:1.5px solid transparent; background:transparent; color:var(--ink); padding:0.42rem 0.65rem; border-radius:10px; cursor:pointer; font-family:inherit; font-size:0.84rem; font-weight:700; display:flex; align-items:center; gap:0.4rem; }}
.tool-btn:hover {{ background:var(--panel-alt); border-color:var(--border); }}
.tool-btn.active {{ background:#143a75; color:#fde047; border-color:var(--gold); }}
.sig-wrap {{ background:#fff; border:2px solid var(--gold); border-radius:12px; overflow:hidden; margin:0.5rem 0; }}
#sigCanvas {{ width:100%; height:160px; display:block; cursor:crosshair; touch-action:none; }}
.preview-box {{ margin-top:0.7rem; background:var(--panel-alt); border:1.5px solid var(--border); border-radius:12px; padding:0.7rem; display:none; }}
.preview-box img {{ max-width:100%; max-height:360px; border-radius:8px; display:block; margin:0.4rem auto; }}
.q-item {{ display:flex; justify-content:space-between; align-items:center; padding:0.45rem 0.7rem; background:var(--panel-alt); border:1px solid var(--border); border-radius:10px; margin-bottom:0.35rem; }}
pre.out-txt {{ background:var(--panel-alt); border:1.5px solid var(--border); border-radius:12px; padding:0.9rem; white-space:pre-wrap; max-height:380px; overflow-y:auto; font-family:inherit; font-size:0.88rem; }}
.pill-check {{ display:inline-flex; align-items:center; gap:0.35rem; margin-right:0.9rem; font-size:0.88rem; font-weight:700; }}
</style>
</head>
<body>
{TOPBAR}
<div class="ktcs-wrap">
  <section class="ktcs-hero only-easy-banner">
    <h1>Xử Lý Hồ Sơ PDF Tại&nbsp;Máy — Nhanh Gọn &amp; An Toàn&nbsp;100%</h1>
    <p>Bảo toàn trọn bộ <strong>36 công cụ gốc</strong> (6 nhóm chức năng + Pipeline tự động). Bấm 1 trong <strong>5 mẫu nấu sẵn</strong> bên dưới để thử ngay, hoặc gạt sang <strong>⚙️ Chuyên Sâu</strong> để mở toàn bộ sức mạnh!</p>
  </section>

  <!-- 5 PRESET MÓN ĂN NẤU SẴN (NHÀN THÂN) -->
  <section class="ktcs-presets">
    <article class="ktcs-preset">
      <span class="ktcs-badge">Preset 1 • Gia đình &amp; Zalo</span>
      <h3>📦 Hồ Sơ Nhẹ Gửi Zalo</h3>
      <p>Tự tạo PDF mẫu 3 trang → Xóa thông tin ẩn → Đánh số trang → Nén chuẩn Zalo nhẹ tênh.</p>
      <button class="ktcs-btn" onclick="runPreset('zalo')">✨ Chạy Thử Mẫu Ngay</button>
    </article>
    <article class="ktcs-preset">
      <span class="ktcs-badge">Preset 2 • Đào tạo</span>
      <h3>✍️ Ký Mộc &amp; Bản Quyền KTCS</h3>
      <p>Đóng dấu Watermark chéo mờ <em>KTCS xAI 2027</em> + chèn chữ ký Từ Tâm vào trang cuối.</p>
      <button class="ktcs-btn" onclick="runPreset('sign_wm')">✨ Chạy Thử Mẫu Ngay</button>
    </article>
    <article class="ktcs-preset">
      <span class="ktcs-badge">Preset 3 • Bảo mật</span>
      <h3>⬛ Che Đen Số Điện Thoại &amp; Mật</h3>
      <p>Minh họa <strong>True Redaction</strong> — xóa hẳn chữ nhạy cảm trong lõi PDF, không chỉ vẽ đè!</p>
      <button class="ktcs-btn" onclick="runPreset('redact')">✨ Chạy Thử Mẫu Ngay</button>
    </article>
    <article class="ktcs-preset">
      <span class="ktcs-badge ktcs-badge-gold">Preset 5 • Kinh doanh</span>
      <h3>📱 Gắn Mã QR Liên Hệ Zalo OA</h3>
      <p>Tự động tạo mã QR sắc nét dẫn về <em>kc2027.life</em> rồi đóng trang trọng vào góc PDF.</p>
      <button class="ktcs-btn" onclick="runPreset('qr')">✨ Chạy Thử Mẫu Ngay</button>
    </article>
    <article class="ktcs-preset">
      <span class="ktcs-badge ktcs-badge-gold">Preset 6 • Tự động hóa</span>
      <h3>🧩 Ghép 2 Trang Lên 1 Tờ (In Tiết Kiệm)</h3>
      <p>Tự động xếp 2 trang PDF song song trên 1 tờ A4 ngang để in giáo án cực tiết kiệm giấy.</p>
      <button class="ktcs-btn" onclick="runPreset('nup')">✨ Chạy Thử Mẫu Ngay</button>
    </article>
  </section>

  <!-- KHU CHỨC NĂNG CHUYÊN SÂU ĐẦY ĐỦ 6 NHÓM / 36 CÔNG CỤ -->
  <div class="pro-layout">
    <aside class="cat-box" id="toolMenu">
      <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" style="width:100%;margin-bottom:0.4rem;" onclick="downloadSample()">📥 Tải PDF Mẫu 3 Trang</button>
      <input class="ktcs-in" id="toolFilter" placeholder="🔍 Lọc nhanh 36 công cụ..." oninput="filterTools()" style="margin-bottom:0.4rem;">
      <div id="catList"></div>
    </aside>

    <main class="ktcs-card" id="workspaceCard">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.5rem;">
        <h2 id="wsTitle">🔗 Ghép Nhiều PDF (Sắp Xếp Thứ Tự)</h2>
        <span class="ktcs-badge ktcs-badge-gold" id="wsGroup">Nhóm 1: Tổ chức trang</span>
      </div>
      <p id="wsDesc" style="color:var(--muted);margin:0 0 0.7rem;">Chọn nhiều tệp PDF, sắp xếp thứ tự ▲/▼ rồi ghép thành 1 tệp duy nhất tại máy.</p>
      <div id="wsForm"></div>
      <div id="wsPreview" class="preview-box"></div>
      <div id="wsStatus" class="ktcs-status"></div>
      <pre id="wsTextOut" class="out-txt" style="display:none;"></pre>
    </main>
  </div>
</div>

{SHARED_JS}
<script>
const TOOLS = [
  // Nhóm 1: Tổ chức trang
  {{id:'merge', g:'Nhóm 1: Tổ chức trang', icon:'🔗', name:'Ghép Nhiều PDF', desc:'Gộp nhiều PDF, sắp xếp thứ tự ▲/▼ tùy ý.'}},
  {{id:'split', g:'Nhóm 1: Tổ chức trang', icon:'✂️', name:'Tách Trang / Xuất ZIP', desc:'Tách theo khoảng trang hoặc tách từng trang riêng ra ZIP.'}},
  {{id:'remove', g:'Nhóm 1: Tổ chức trang', icon:'🗑️', name:'Xóa Trang Thừa', desc:'Loại bỏ các trang trắng hoặc không cần thiết.'}},
  {{id:'reorder', g:'Nhóm 1: Tổ chức trang', icon:'🔀', name:'Đổi Thứ Tự Trang', desc:'Nhập thứ tự mới (VD: 3,1,2) để xếp lại toàn bộ file.'}},
  {{id:'rotate', g:'Nhóm 1: Tổ chức trang', icon:'🔄', name:'Xoay Trang (90/180/270°)', desc:'Xoay toàn bộ hoặc chỉ vài trang bị ngược/ngang.'}},
  {{id:'crop', g:'Nhóm 1: Tổ chức trang', icon:'📐', name:'Cắt Lề PDF (Crop)', desc:'Cắt bớt viền thừa trên/dưới/trái/phải (tính bằng point).'}},
  {{id:'scale', g:'Nhóm 1: Tổ chức trang', icon:'📏', name:'Đổi Khổ Giấy (A4/Letter)', desc:'Chuẩn hóa mọi trang về khổ A4, A3 hoặc Letter.'}},
  {{id:'duplicate', g:'Nhóm 1: Tổ chức trang', icon:'📑', name:'Nhân Bản Trang', desc:'Nhân đôi một hoặc tất cả trang PDF.'}},
  {{id:'blank', g:'Nhóm 1: Tổ chức trang', icon:'⬜', name:'Chèn Trang Trắng', desc:'Chèn trang trắng vào đầu, giữa hoặc cuối để ghi chú.'}},
  {{id:'split2up', g:'Nhóm 1: Tổ chức trang', icon:'📖', name:'Chia Đôi Trang (A3→A4)', desc:'Cắt dọc từng trang đôi sách scan thành 2 trang đơn.'}},
  {{id:'nup', g:'Nhóm 1: Tổ chức trang', icon:'🧩', name:'Ghép Nhiều Trang/Tờ (N-up)', desc:'Xếp 2, 6 hoặc 9 trang lên cùng 1 tờ để in tiết kiệm.'}},

  // Nhóm 2: Chuyển đổi
  {{id:'pdf2img', g:'Nhóm 2: Chuyển đổi', icon:'🖼️', name:'PDF → Ảnh PNG/JPG/WebP', desc:'Xuất toàn bộ trang PDF thành ảnh sắc nét (tải ZIP).'}},
  {{id:'img2pdf', g:'Nhóm 2: Chuyển đổi', icon:'📸', name:'Nhiều Ảnh → 1 PDF', desc:'Đóng ảnh CCCD, hóa đơn, slide thành 1 tệp PDF.'}},
  {{id:'txt2pdf', g:'Nhóm 2: Chuyển đổi', icon:'📝', name:'Văn Bản / MD → PDF', desc:'Dán chữ hoặc Markdown tiếng Việt UTF-8 thành PDF đẹp.'}},
  {{id:'pdf2txt', g:'Nhóm 2: Chuyển đổi', icon:'📋', name:'PDF → Văn Bản (TXT)', desc:'Trích sạch chữ tiếng Việt để dán vào Gemini/Word.'}},
  {{id:'pdf2html', g:'Nhóm 2: Chuyển đổi', icon:'🌐', name:'PDF → Trang HTML', desc:'Chuyển nội dung PDF thành trang web HTML xem ngay.'}},
  {{id:'pdf2json', g:'Nhóm 2: Chuyển đổi', icon:'🧬', name:'PDF → JSON Cấu Trúc', desc:'Xuất dữ liệu văn bản, tọa độ, số trang dạng JSON.'}},
  {{id:'qr', g:'Nhóm 2: Chuyển đổi', icon:'📱', name:'Chèn Mã QR Vào PDF', desc:'Sinh mã QR (link Zalo, kc2027.life) đóng thẳng vào PDF.'}},

  // Nhóm 3: Ký & Đóng dấu
  {{id:'sign', g:'Nhóm 3: Ký & Đóng dấu', icon:'✍️', name:'Ký Tay Thật & Đóng Dấu', desc:'Ký trực tiếp bằng chuột + dòng chữ ký Từ Tâm.'}},
  {{id:'watermark', g:'Nhóm 3: Ký & Đóng dấu', icon:'💧', name:'Đóng Dấu Chữ Watermark', desc:'Đóng chữ mờ xoay chéo, tùy chỉnh cỡ/độ mờ/lặp lưới.'}},
  {{id:'stamp_img', g:'Nhóm 3: Ký & Đóng dấu', icon:'🏷️', name:'Đóng Dấu Ảnh / Logo', desc:'Chèn con dấu tròn hoặc logo PNG lên mọi trang PDF.'}},
  {{id:'highlight', g:'Nhóm 3: Ký & Đóng dấu', icon:'🖍️', name:'Tự Tô Sáng Từ Khóa', desc:'Tìm từ khóa và tô vàng dạ quang hàng loạt trên mọi trang.'}},
  {{id:'pagenum', g:'Nhóm 3: Ký & Đóng dấu', icon:'#️⃣', name:'Đánh Số Trang Tự Động', desc:'Chèn số trang đầu/cuối, trái/giữa/phải tùy chọn.'}},
  {{id:'header_footer', g:'Nhóm 3: Ký & Đóng dấu', icon:'📰', name:'Thêm Header & Footer', desc:'Gắn dòng tiêu đề đầu và chân trang chuẩn đào tạo.'}},

  // Nhóm 4: Bảo mật & Làm sạch
  {{id:'lock', g:'Nhóm 4: Bảo mật & Làm sạch', icon:'🔒', name:'Khóa Mật Khẩu AES-256', desc:'Đặt mật khẩu + tùy chọn cấm In / Copy / Chỉnh sửa.'}},
  {{id:'unlock', g:'Nhóm 4: Bảo mật & Làm sạch', icon:'🔓', name:'Mở Khóa Mật Khẩu PDF', desc:'Gỡ mật khẩu cho tệp bạn có quyền sở hữu.'}},
  {{id:'redact', g:'Nhóm 4: Bảo mật & Làm sạch', icon:'⬛', name:'Che Đen Vĩnh Viễn (Redact)', desc:'Xóa tận gốc từ khóa/SĐT/CCCD khỏi lõi PDF.'}},
  {{id:'strip_meta', g:'Nhóm 4: Bảo mật & Làm sạch', icon:'🧹', name:'Xóa Metadata Ẩn', desc:'Gỡ thông tin tác giả, phần mềm, ngày tạo trước khi gửi.'}},
  {{id:'strip_annot', g:'Nhóm 4: Bảo mật & Làm sạch', icon:'🫧', name:'Xóa Ghi Chú / Bình Luận', desc:'Làm sạch toàn bộ highlight & comment cũ trên file.'}},
  {{id:'flatten', g:'Nhóm 4: Bảo mật & Làm sạch', icon:'🧱', name:'Làm Phẳng Biểu Mẫu', desc:'Cố định toàn bộ form/chữ ký để người nhận không sửa được.'}},
  {{id:'grayscale', g:'Nhóm 4: Bảo mật & Làm sạch', icon:'⚫', name:'Chuyển PDF Đen Trắng', desc:'Tiết kiệm mực in và giảm dung lượng hồ sơ scan.'}},

  // Nhóm 5: Tối ưu & Kiểm tra
  {{id:'compress', g:'Nhóm 5: Tối ưu & Kiểm tra', icon:'📦', name:'Nén PDF 3 Cấp Chuẩn Zalo', desc:'Tối ưu ảnh nhúng & cấu trúc để gửi Zalo siêu nhanh.'}},
  {{id:'compare', g:'Nhóm 5: Tối ưu & Kiểm tra', icon:'🆚', name:'So Sánh 2 PDF (Diff)', desc:'So sánh văn bản 2 phiên bản hợp đồng/giáo án.'}},
  {{id:'metadata', g:'Nhóm 5: Tối ưu & Kiểm tra', icon:'🗂️', name:'Xem & Sửa Metadata', desc:'Chỉnh Tiêu đề, Tác giả, Chủ đề, Từ khóa chuẩn SEO.'}},
  {{id:'info', g:'Nhóm 5: Tối ưu & Kiểm tra', icon:'ℹ️', name:'Soi Thông Tin Kỹ Thuật', desc:'Xem số trang, kích thước, font, ảnh nhúng, mã hóa.'}},
  {{id:'extract_imgs', g:'Nhóm 5: Tối ưu & Kiểm tra', icon:'🗃️', name:'Trích Toàn Bộ Ảnh Gốc', desc:'Tách toàn bộ ảnh nhúng bên trong PDF ra file ZIP.'}},
  {{id:'repair', g:'Nhóm 5: Tối ưu & Kiểm tra', icon:'🛠️', name:'Sửa Lỗi & Tối Ưu Cấu Trúc', desc:'Dọn rác object, sửa xref bị lỗi, nén stream sạch.'}},

  // Nhóm 6: Tự động hóa
  {{id:'pipeline', g:'Nhóm 6: Tự động hóa', icon:'⚡', name:'Pipeline Đa Bước (No-Code)', desc:'Chạy nối chuỗi nhiều thao tác chỉ với 1 cú bấm!'}},
];

let activeTool = 'merge';
let mergeQueue = [];
let hasSig = false;

function renderMenu(filter='') {{
  const q = filter.toLowerCase();
  const groups = {{}};
  TOOLS.filter(t => !q || t.name.toLowerCase().includes(q) || t.desc.toLowerCase().includes(q) || t.g.toLowerCase().includes(q))
    .forEach(t => {{ (groups[t.g] = groups[t.g] || []).push(t); }});
  document.getElementById('catList').innerHTML = Object.entries(groups).map(([g, arr]) =>
    `<div class="cat-title">${{g}}</div>` + arr.map(t =>
      `<button class="tool-btn ${{t.id===activeTool?'active':''}}" title="${{t.desc}}" onclick="pickTool('${{t.id}}')">${{t.icon}} ${{t.name}}</button>`
    ).join('')
  ).join('');
}}
function filterTools() {{ renderMenu(document.getElementById('toolFilter').value); }}
function showSt(msg, err=false) {{
  const el = document.getElementById('wsStatus');
  el.style.display = 'block'; el.className = 'ktcs-status' + (err?' err':''); el.textContent = msg;
}}
function hideOuts() {{
  document.getElementById('wsStatus').style.display = 'none';
  document.getElementById('wsTextOut').style.display = 'none';
  document.getElementById('wsPreview').style.display = 'none';
}}
function f2b64(f) {{ return new Promise((res,rej)=>{{ const r=new FileReader(); r.onload=()=>res(r.result.split(',')[1]); r.onerror=rej; r.readAsDataURL(f); }}); }}
function dlB64(b64, name, mime='application/pdf') {{
  const bin=atob(b64), arr=new Uint8Array(bin.length);
  for(let i=0;i<bin.length;i++) arr[i]=bin.charCodeAt(i);
  const a=document.createElement('a'); a.href=URL.createObjectURL(new Blob([arr],{{type:mime}})); a.download=name; a.click();
}}
async function api(url, body) {{
  const res = await fetch(url, {{method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify(body)}});
  const d = await res.json();
  if(!res.ok) throw new Error(d.error || 'Lỗi xử lý');
  return d;
}}
async function downloadSample() {{
  const d = await (await fetch('/api/sample')).json();
  dlB64(d.pdf_base64, 'KTCS_Tai_Lieu_Mau_3_Trang.pdf');
  window.ktcsToast('📥 Đã tải PDF mẫu 3 trang!');
}}
async function inspectFile(input) {{
  const f = input.files[0]; if(!f) return;
  const pv = document.getElementById('wsPreview');
  pv.style.display='block'; pv.innerHTML='⏳ Đang đọc xem trước...';
  try {{
    const d = await api('/api/inspect', {{data: await f2b64(f)}});
    pv.innerHTML = `<strong>📄 ${{f.name}} — ${{d.pages}} trang (${{Math.round(f.size/1024)}} KB)</strong><img src="data:image/png;base64,${{d.thumb_b64}}">`;
  }} catch(e) {{ pv.textContent = '⚠️ ' + e.message; }}
}}

const FILE_INPUT = `<label class="ktcs-lbl">Chọn tệp PDF gốc (trên máy tính):</label><input class="ktcs-in" type="file" id="fMain" accept=".pdf" onchange="inspectFile(this)">`;

function pickTool(id) {{
  activeTool = id; hideOuts();
  const t = TOOLS.find(x => x.id === id) || TOOLS[0];
  document.getElementById('wsTitle').textContent = t.icon + ' ' + t.name;
  document.getElementById('wsGroup').textContent = t.g;
  document.getElementById('wsDesc').textContent = t.desc;
  renderMenu(document.getElementById('toolFilter').value);
  const form = document.getElementById('wsForm');
  let h = '';
  if(id==='merge') {{
    h = `<label class="ktcs-lbl">Thêm các tệp PDF cần ghép:</label>
         <input class="ktcs-in" type="file" accept=".pdf" multiple onchange="addMerge(this.files)">
         <div id="mQueue" style="margin:0.7rem 0;"></div>
         <button class="ktcs-btn" onclick="execTool()">⚡ Ghép Tất Cả &amp; Tải Về</button>`;
  }} else if(id==='split') {{
    h = FILE_INPUT + `<div class="ktcs-row">
      <div><label class="ktcs-lbl">Chế độ tách:</label><select class="ktcs-in" id="pMode"><option value="range">Theo khoảng trang (1 PDF)</option><option value="all_zip">Mỗi trang 1 file riêng (.ZIP)</option></select></div>
      <div><label class="ktcs-lbl">Khoảng trang (VD: 1-2, 3):</label><input class="ktcs-in" id="pRange" value="1-2"></div>
    </div><button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">✂️ Tách PDF Ngay</button>`;
  }} else if(id==='remove' || id==='duplicate') {{
    h = FILE_INPUT + `<label class="ktcs-lbl">Các trang áp dụng (VD: 2,3 hoặc để trống = tất cả):</label><input class="ktcs-in" id="pRange" value="1">
    <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">⚡ Thực Hiện &amp; Tải PDF</button>`;
  }} else if(id==='reorder') {{
    h = FILE_INPUT + `<label class="ktcs-lbl">Thứ tự trang mới (VD: 3,1,2):</label><input class="ktcs-in" id="pRange" value="3,1,2">
    <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">🔀 Xếp Lại &amp; Tải PDF</button>`;
  }} else if(id==='rotate') {{
    h = FILE_INPUT + `<div class="ktcs-row">
      <div><label class="ktcs-lbl">Góc xoay:</label><select class="ktcs-in" id="pRot"><option value="90">Xoay phải 90°</option><option value="180">Lật ngược 180°</option><option value="270">Xoay trái 90°</option></select></div>
      <div><label class="ktcs-lbl">Trang áp dụng (trống = tất cả):</label><input class="ktcs-in" id="pRange" placeholder="VD: 1,3"></div>
    </div><button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">🔄 Xoay &amp; Tải PDF</button>`;
  }} else if(id==='crop') {{
    h = FILE_INPUT + `<div class="ktcs-row">
      <div><label class="ktcs-lbl">Cắt lề Trái (pt):</label><input class="ktcs-in" type="number" id="cL" value="24"></div>
      <div><label class="ktcs-lbl">Cắt lề Phải (pt):</label><input class="ktcs-in" type="number" id="cR" value="24"></div>
      <div><label class="ktcs-lbl">Cắt lề Trên (pt):</label><input class="ktcs-in" type="number" id="cT" value="24"></div>
      <div><label class="ktcs-lbl">Cắt lề Dưới (pt):</label><input class="ktcs-in" type="number" id="cB" value="24"></div>
    </div><button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">📐 Cắt Lề &amp; Tải PDF</button>`;
  }} else if(id==='scale') {{
    h = FILE_INPUT + `<label class="ktcs-lbl">Khổ giấy đích:</label><select class="ktcs-in" id="pSize"><option value="A4">A4 Dọc (595×842)</option><option value="A4L">A4 Ngang (842×595)</option><option value="A3">A3 Dọc</option><option value="Letter">Letter</option></select>
    <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">📏 Đổi Khổ Giấy</button>`;
  }} else if(id==='blank') {{
    h = FILE_INPUT + `<label class="ktcs-lbl">Chèn trang trắng sau trang số (0 = chèn đầu):</label><input class="ktcs-in" type="number" id="pPos" value="1">
    <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">⬜ Chèn Trang Trắng</button>`;
  }} else if(id==='nup') {{
    h = FILE_INPUT + `<label class="ktcs-lbl">Số trang xếp trên 1 tờ A4 ngang:</label><select class="ktcs-in" id="pNup"><option value="2">2 trang / tờ (Sách đọc rất thoáng)</option><option value="6">6 trang / tờ (Slide giảng dạy)</option><option value="9">9 trang / tờ (Bản tổng quan)</option></select>
    <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">🧩 Ghép N-up &amp; Tải PDF</button>`;
  }} else if(id==='pdf2img') {{
    h = FILE_INPUT + `<div class="ktcs-row">
      <div><label class="ktcs-lbl">Định dạng ảnh:</label><select class="ktcs-in" id="pFmt"><option value="png">PNG (Sắc nét)</option><option value="jpg">JPG (Nhẹ)</option><option value="webp">WebP (Siêu nhẹ)</option></select></div>
      <div><label class="ktcs-lbl">Độ phân giải (DPI):</label><select class="ktcs-in" id="pDpi"><option value="150">150 DPI</option><option value="200" selected>200 DPI</option><option value="300">300 DPI (In ấn)</option></select></div>
    </div><button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">🖼️ Chuyển Sang Ảnh (.ZIP)</button>`;
  }} else if(id==='img2pdf') {{
    h = `<label class="ktcs-lbl">Chọn nhiều ảnh (JPG/PNG/WebP):</label><input class="ktcs-in" type="file" id="fImgs" accept="image/*" multiple>
    <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">📸 Đóng Ảnh Thành PDF</button>`;
  }} else if(id==='txt2pdf') {{
    h = `<label class="ktcs-lbl">Tiêu đề tài liệu:</label><input class="ktcs-in" id="tTitle" value="Ghi Chú KTCS xAI — Diamond 2027">
         <label class="ktcs-lbl">Nội dung văn bản / Markdown (hỗ trợ đầy đủ tiếng Việt):</label>
         <textarea class="ktcs-in" id="tBody" rows="7">Chào mừng bạn đến với Kiến Tạo Cuộc Sống xAI!\n\n- Tự chủ công nghệ tại máy tính cá nhân.\n- Đứng trên vai người khổng lồ với 6 tinh hoa mã nguồn mở.\n- Không cắt tính năng: Nhàn Thân khi dùng hàng ngày, Chuyên Sâu khi cần làm chủ 100%.</textarea>
         <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">📝 Tạo PDF Ngay</button>`;
  }} else if(id==='qr') {{
    h = FILE_INPUT + `<div class="ktcs-row">
      <div><label class="ktcs-lbl">Nội dung mã QR (URL / Zalo / SĐT):</label><input class="ktcs-in" id="qrData" value="https://kc2027.life"></div>
      <div><label class="ktcs-lbl">Trang chèn (0 = tất cả):</label><input class="ktcs-in" type="number" id="qrPage" value="1"></div>
      <div><label class="ktcs-lbl">Kích thước (pt):</label><input class="ktcs-in" type="number" id="qrSize" value="96"></div>
    </div><button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">📱 Gắn Mã QR &amp; Tải PDF</button>`;
  }} else if(id==='sign') {{
    h = FILE_INPUT + `<div class="ktcs-row">
      <div><label class="ktcs-lbl">Dòng chữ dưới chữ ký:</label><input class="ktcs-in" id="sText" value="Tuan Tu Te - Tu Tam (KTCS xAI)"></div>
      <div><label class="ktcs-lbl">Trang ký (0 = trang cuối):</label><input class="ktcs-in" type="number" id="sPage" value="0"></div>
      <div><label class="ktcs-lbl">Vị trí:</label><select class="ktcs-in" id="sPos"><option value="br">Góc dưới bên phải</option><option value="bl">Góc dưới bên trái</option><option value="bc">Giữa cuối trang</option></select></div>
    </div>
    <label class="ktcs-lbl">Ký tay trực tiếp bằng chuột vào khung trắng:</label>
    <div class="sig-wrap"><canvas id="sigCanvas" width="760" height="160"></canvas></div>
    <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="clearSig()">🧹 Xóa ký lại</button>
    <button class="ktcs-btn" style="margin-left:0.5rem;" onclick="execTool()">✍️ Đóng Chữ Ký &amp; Tải PDF</button>`;
  }} else if(id==='watermark') {{
    h = FILE_INPUT + `<div class="ktcs-row">
      <div><label class="ktcs-lbl">Nội dung Watermark:</label><input class="ktcs-in" id="wmTxt" value="KTCS xAI - DIAMOND 2027"></div>
      <div><label class="ktcs-lbl">Cỡ chữ:</label><input class="ktcs-in" type="number" id="wmSz" value="30"></div>
      <div><label class="ktcs-lbl">Kiểu đóng dấu:</label><select class="ktcs-in" id="wmMode"><option value="single">1 dòng chính giữa</option><option value="grid">Lặp lưới bảo vệ toàn trang</option></select></div>
    </div><button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">💧 Đóng Watermark &amp; Tải PDF</button>`;
  }} else if(id==='stamp_img') {{
    h = FILE_INPUT + `<label class="ktcs-lbl">Chọn ảnh Logo / Con dấu PNG:</label><input class="ktcs-in" type="file" id="fStamp" accept="image/*">
    <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">🏷️ Đóng Dấu Ảnh Lên PDF</button>`;
  }} else if(id==='highlight' || id==='redact') {{
    h = FILE_INPUT + `<label class="ktcs-lbl">${{id==='redact'?'Từ khóa / SĐT cần CHE ĐEN XÓA VĨNH VIỄN (phân cách bằng dấu phẩy):':'Từ khóa cần TÔ VÀNG DẠ QUANG:'}}</label>
    <input class="ktcs-in" id="kwInput" value="${{id==='redact'?'093333369, BI MAT':'KTCS'}}">
    <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">${{id==='redact'?'⬛ Che Đen Vĩnh Viễn':'🖍️ Tô Sáng Hàng Loạt'}}</button>`;
  }} else if(id==='pagenum' || id==='header_footer') {{
    h = FILE_INPUT + `<div class="ktcs-row">
      <div><label class="ktcs-lbl">Chữ đầu trang (Header):</label><input class="ktcs-in" id="hfTop" value="${{id==='header_footer'?'Kien Tao Cuoc Song xAI - Diamond 2027':''}}"></div>
      <div><label class="ktcs-lbl">Chữ chân trang (dùng {{p}} và {{n}}):</label><input class="ktcs-in" id="hfBot" value="Trang {{p}}/{{n}}"></div>
    </div><button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">#️⃣ Áp Dụng &amp; Tải PDF</button>`;
  }} else if(id==='lock') {{
    h = FILE_INPUT + `<label class="ktcs-lbl">Mật khẩu bảo vệ (AES-256):</label><input class="ktcs-in" type="password" id="secPwd" value="ktcs2027">
    <div style="margin:0.7rem 0;">
      <label class="pill-check"><input type="checkbox" id="permPrint" checked> Cho phép In</label>
      <label class="pill-check"><input type="checkbox" id="permCopy"> Cho phép Copy chữ</label>
      <label class="pill-check"><input type="checkbox" id="permEdit"> Cho phép Chỉnh sửa</label>
    </div><button class="ktcs-btn" onclick="execTool()">🔒 Khóa AES-256 &amp; Tải PDF</button>`;
  }} else if(id==='unlock') {{
    h = FILE_INPUT + `<label class="ktcs-lbl">Mật khẩu hiện tại:</label><input class="ktcs-in" type="password" id="secPwd">
    <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">🔓 Mở Khóa &amp; Tải PDF</button>`;
  }} else if(id==='compress') {{
    h = FILE_INPUT + `<label class="ktcs-lbl">Mức độ nén chuẩn Zalo:</label>
    <select class="ktcs-in" id="cLevel"><option value="light">Nén nhẹ (150 DPI - In ấn)</option><option value="zalo" selected>Chuẩn Zalo (110 DPI - Đẹp &amp; Nhẹ)</option><option value="extreme">Siêu nén (75 DPI - Nhỏ nhất)</option></select>
    <button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">📦 Nén PDF Ngay</button>`;
  }} else if(id==='compare') {{
    h = `<div class="ktcs-row">
      <div><label class="ktcs-lbl">Tệp PDF Bản 1 (Cũ):</label><input class="ktcs-in" type="file" id="fMain" accept=".pdf"></div>
      <div><label class="ktcs-lbl">Tệp PDF Bản 2 (Mới):</label><input class="ktcs-in" type="file" id="fSecond" accept=".pdf"></div>
    </div><button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">🆚 So Sánh Khác Biệt (Diff)</button>`;
  }} else if(id==='metadata') {{
    h = FILE_INPUT + `<div class="ktcs-row">
      <div><label class="ktcs-lbl">Tiêu đề (Title):</label><input class="ktcs-in" id="mTitle" value="Tai lieu KTCS xAI"></div>
      <div><label class="ktcs-lbl">Tác giả (Author):</label><input class="ktcs-in" id="mAuthor" value="Tuan Tu Te Tu Tam"></div>
      <div><label class="ktcs-lbl">Chủ đề (Subject):</label><input class="ktcs-in" id="mSubject" value="Diamond xAI 2027"></div>
      <div><label class="ktcs-lbl">Từ khóa (Keywords):</label><input class="ktcs-in" id="mKeys" value="KTCSxAI, Diamond, PDF"></div>
    </div><button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">🗂️ Cập Nhật Metadata &amp; Tải PDF</button>`;
  }} else if(id==='pipeline') {{
    h = FILE_INPUT + `<p style="font-size:0.9rem;color:var(--muted);">Chọn các bước chạy nối tiếp tự động (1 cú bấm xong tất cả):</p>
    <div style="display:flex;flex-wrap:wrap;gap:0.6rem;margin-bottom:0.8rem;">
      <label class="pill-check"><input type="checkbox" id="plMeta" checked> 1. Xóa Metadata ẩn</label>
      <label class="pill-check"><input type="checkbox" id="plWm" checked> 2. Đóng Watermark KTCS</label>
      <label class="pill-check"><input type="checkbox" id="plNum" checked> 3. Đánh số trang</label>
      <label class="pill-check"><input type="checkbox" id="plGray"> 4. Chuyển đen trắng</label>
      <label class="pill-check"><input type="checkbox" id="plComp" checked> 5. Nén chuẩn Zalo</label>
    </div><button class="ktcs-btn" onclick="execTool()">⚡ Chạy Toàn Bộ Pipeline</button>`;
  }} else {{
    h = FILE_INPUT + `<button class="ktcs-btn" style="margin-top:0.8rem;" onclick="execTool()">⚡ Thực Hiện Ngay</button>`;
  }}
  form.innerHTML = h;
  if(id==='sign') initSigPad();
  if(id==='merge') renderMergeQ();
}}

function addMerge(files) {{ for(const f of files) mergeQueue.push(f); renderMergeQ(); }}
function mvMerge(i,d) {{ const j=i+d; if(j<0||j>=mergeQueue.length) return; [mergeQueue[i],mergeQueue[j]]=[mergeQueue[j],mergeQueue[i]]; renderMergeQ(); }}
function dlMerge(i) {{ mergeQueue.splice(i,1); renderMergeQ(); }}
function renderMergeQ() {{
  const box = document.getElementById('mQueue'); if(!box) return;
  box.innerHTML = mergeQueue.map((f,i)=>`<div class="q-item"><span><b>#${{i+1}}</b> ${{f.name}} (${{Math.round(f.size/1024)}} KB)</span><span style="display:flex;gap:4px;"><button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="mvMerge(${{i}},-1)">▲</button><button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="mvMerge(${{i}},1)">▼</button><button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="dlMerge(${{i}})">✕</button></span></div>`).join('');
}}
function initSigPad() {{
  const c=document.getElementById('sigCanvas'); if(!c) return;
  const x=c.getContext('2d'); x.strokeStyle='#0f2342'; x.lineWidth=3.2; x.lineCap='round'; let draw=false; hasSig=false;
  const pos=e=>{{ const r=c.getBoundingClientRect(); return [(e.clientX-r.left)*(c.width/r.width),(e.clientY-r.top)*(c.height/r.height)]; }};
  c.onpointerdown=e=>{{ draw=true; hasSig=true; const [a,b]=pos(e); x.beginPath(); x.moveTo(a,b); }};
  c.onpointermove=e=>{{ if(!draw) return; const [a,b]=pos(e); x.lineTo(a,b); x.stroke(); }};
  window.onpointerup=()=>draw=false;
}}
function clearSig() {{ const c=document.getElementById('sigCanvas'); if(c){{ c.getContext('2d').clearRect(0,0,c.width,c.height); hasSig=false; }} }}

async function execTool() {{
  hideOuts();
  try {{
    const id = activeTool;
    if(id==='merge') {{
      if(mergeQueue.length<2) return showSt('Hãy thêm ít nhất 2 tệp PDF để ghép.', true);
      const files=[]; for(const f of mergeQueue) files.push({{name:f.name, data:await f2b64(f)}});
      const d = await api('/api/tool', {{tool:'merge', files}});
      dlB64(d.pdf_base64, 'KTCS_Da_Ghep.pdf');
      return showSt(`✅ Đã ghép ${{mergeQueue.length}} tệp (${{d.pages}} trang) thành công!`);
    }}
    if(id==='img2pdf') {{
      const fs = document.getElementById('fImgs').files; if(!fs.length) return showSt('Chọn ít nhất 1 ảnh.', true);
      const images=[]; for(const f of fs) images.push({{data:await f2b64(f)}});
      const d = await api('/api/tool', {{tool:'img2pdf', images}});
      dlB64(d.pdf_base64, 'KTCS_Anh_Thanh_PDF.pdf');
      return showSt(`✅ Đã tạo PDF gồm ${{d.pages}} trang!`);
    }}
    if(id==='txt2pdf') {{
      const d = await api('/api/tool', {{tool:'txt2pdf', title:document.getElementById('tTitle').value, text:document.getElementById('tBody').value}});
      dlB64(d.pdf_base64, 'KTCS_Van_Ban.pdf');
      return showSt('✅ Đã chuyển văn bản tiếng Việt sang PDF thành công!');
    }}
    const f = document.getElementById('fMain')?.files[0];
    if(!f) return showSt('Vui lòng chọn 1 tệp PDF trước (hoặc bấm Tải PDF Mẫu 3 Trang).', true);
    const payload = {{ tool: id, data: await f2b64(f) }};
    if(id==='split') {{ payload.mode=document.getElementById('pMode').value; payload.range=document.getElementById('pRange').value; }}
    if(['remove','duplicate','reorder'].includes(id)) payload.range=document.getElementById('pRange').value;
    if(id==='rotate') {{ payload.rotate=parseInt(document.getElementById('pRot').value,10); payload.range=document.getElementById('pRange').value; }}
    if(id==='crop') {{ payload.l=+document.getElementById('cL').value; payload.r=+document.getElementById('cR').value; payload.t=+document.getElementById('cT').value; payload.b=+document.getElementById('cB').value; }}
    if(id==='scale') payload.size=document.getElementById('pSize').value;
    if(id==='blank') payload.pos=+document.getElementById('pPos').value;
    if(id==='nup') payload.n=+document.getElementById('pNup').value;
    if(id==='pdf2img') {{ payload.fmt=document.getElementById('pFmt').value; payload.dpi=+document.getElementById('pDpi').value; }}
    if(id==='qr') {{ payload.qr_data=document.getElementById('qrData').value; payload.page=+document.getElementById('qrPage').value; payload.size=+document.getElementById('qrSize').value; }}
    if(id==='sign') {{ payload.text=document.getElementById('sText').value; payload.page=+document.getElementById('sPage').value; payload.pos=document.getElementById('sPos').value; payload.sig_png=hasSig?document.getElementById('sigCanvas').toDataURL('image/png').split(',')[1]:''; }}
    if(id==='watermark') {{ payload.text=document.getElementById('wmTxt').value; payload.size=+document.getElementById('wmSz').value; payload.mode=document.getElementById('wmMode').value; }}
    if(id==='stamp_img') {{ const sf=document.getElementById('fStamp').files[0]; if(!sf) return showSt('Chọn ảnh logo/dấu PNG.', true); payload.stamp_b64=await f2b64(sf); }}
    if(['highlight','redact'].includes(id)) payload.keywords=document.getElementById('kwInput').value;
    if(['pagenum','header_footer'].includes(id)) {{ payload.header=document.getElementById('hfTop').value; payload.footer=document.getElementById('hfBot').value; }}
    if(id==='lock') {{ payload.password=document.getElementById('secPwd').value; payload.allow_print=document.getElementById('permPrint').checked; payload.allow_copy=document.getElementById('permCopy').checked; payload.allow_edit=document.getElementById('permEdit').checked; }}
    if(id==='unlock') payload.password=document.getElementById('secPwd').value;
    if(id==='compress') payload.level=document.getElementById('cLevel').value;
    if(id==='compare') {{ const f2=document.getElementById('fSecond').files[0]; if(!f2) return showSt('Chọn thêm PDF Bản 2 để so sánh.', true); payload.data2=await f2b64(f2); }}
    if(id==='metadata') {{ payload.meta={{title:document.getElementById('mTitle').value, author:document.getElementById('mAuthor').value, subject:document.getElementById('mSubject').value, keywords:document.getElementById('mKeys').value}}; }}
    if(id==='pipeline') {{ payload.steps={{meta:document.getElementById('plMeta').checked, wm:document.getElementById('plWm').checked, num:document.getElementById('plNum').checked, gray:document.getElementById('plGray').checked, comp:document.getElementById('plComp').checked}}; }}

    const d = await api('/api/tool', payload);
    if(d.pdf_base64) dlB64(d.pdf_base64, d.filename || ('KTCS_' + id + '.pdf'));
    if(d.zip_base64) dlB64(d.zip_base64, d.filename || ('KTCS_' + id + '.zip'), 'application/zip');
    if(d.text_out !== undefined) {{
      const pre = document.getElementById('wsTextOut');
      pre.style.display='block'; pre.textContent = d.text_out;
    }}
    showSt(d.message || '✅ Đã hoàn tất xử lý tại máy!');
  }} catch(e) {{ showSt('❌ ' + e.message, true); }}
}}

async function runPreset(key) {{
  window.ktcsToast('✨ Đang chạy Preset mẫu ' + key + '...');
  try {{
    const d = await api('/api/preset', {{ preset: key }});
    if(d.pdf_base64) dlB64(d.pdf_base64, d.filename);
    showSt(d.message);
    window.ktcsToast(d.message, 4500);
  }} catch(e) {{ showSt('❌ ' + e.message, true); }}
}}

renderMenu();
pickTool('merge');
</script>
</body>
</html>
"""


def parse_pages(range_str: str, total: int) -> list[int]:
    out = []
    for part in (range_str or "").split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            for p in range(max(1, int(a.strip())), min(total, int(b.strip())) + 1):
                out.append(p - 1)
        elif part.isdigit():
            p = int(part)
            if 1 <= p <= total:
                out.append(p - 1)
    return out


def make_sample_pdf_bytes() -> bytes:
    doc = fitz.open()
    texts = [
        ("KTCS xAI - DIAMOND xAI 2027 (Trang 1/3)", "Ho so mau thuc chien - Kien Truc Tang Bang Troi 2 Che Do.\nSo dien thoai lien he mau: 093333369 | BI MAT DEMO"),
        ("Trang 2/3 - Noi Dung Dao Tao", "Tu duy Dung Tren Vai Nguoi Khong Lo:\n- Giu 100% tinh nang goc.\n- Nhan Than khi dung hang ngay, Chuyen Sau khi can tuy bien."),
        ("Trang 3/3 - Ky Xac Nhan Tu Tam", "Website he sinh thai: https://kc2027.life\nCam on ban da dong hanh cung Tuan Tu Te."),
    ]
    for title, body in texts:
        pg = doc.new_page()
        pg.insert_text((56, 92), title, fontsize=20, color=(0.08, 0.22, 0.46))
        pg.insert_textbox(fitz.Rect(56, 130, 540, 420), body, fontsize=14, color=(0.1, 0.15, 0.25))
        pg.insert_text((56, 790), f"Tao tai may luc {datetime.now().strftime('%d/%m/%Y %H:%M')}", fontsize=10, color=(0.4, 0.4, 0.45))
    raw = doc.tobytes()
    doc.close()
    return raw


def make_qr_png_bytes(text: str) -> bytes:
    qr = qrcode.QRCode(border=1, box_size=8)
    qr.add_data(text or "https://kc2027.life")
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0f2342", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def compress_pdf(raw_in: bytes, level: str = "zalo") -> tuple[bytes, float, float]:
    before_kb = round(len(raw_in) / 1024, 1)
    dpi = {"light": 150, "zalo": 110, "extreme": 75}.get(level, 110)
    qual = {"light": 82, "zalo": 68, "extreme": 50}.get(level, 68)
    src = fitz.open(stream=raw_in, filetype="pdf")
    deflated = src.tobytes(garbage=4, deflate=True, clean=True)
    if level == "extreme" or len(deflated) > 2_000_000:
        out = fitz.open()
        for pg in src:
            pix = pg.get_pixmap(dpi=dpi)
            img = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
            ib = io.BytesIO()
            img.save(ib, format="JPEG", quality=qual, optimize=True)
            np = out.new_page(width=pg.rect.width, height=pg.rect.height)
            np.insert_image(np.rect, stream=ib.getvalue())
        rerender = out.tobytes(garbage=4, deflate=True)
        out.close()
        best = rerender if len(rerender) < len(deflated) else deflated
    else:
        best = deflated
    src.close()
    return best, before_kb, round(len(best) / 1024, 1)


def apply_watermark(doc: fitz.Document, text: str, size: int = 28, mode: str = "single") -> None:
    for pg in doc:
        r = pg.rect
        if mode == "grid":
            for yy in range(120, int(r.height), 190):
                for xx in range(40, int(r.width), 260):
                    pg.insert_text((xx, yy), text, fontsize=max(14, int(size * 0.6)), color=(0.82, 0.84, 0.88))
        else:
            pg.insert_text((r.width * 0.14, r.height * 0.5), text, fontsize=size, color=(0.78, 0.80, 0.86))


def apply_header_footer(doc: fitz.Document, header: str, footer: str) -> None:
    n = len(doc)
    for i, pg in enumerate(doc):
        if header:
            pg.insert_text((48, 28), header.replace("{p}", str(i + 1)).replace("{n}", str(n)), fontsize=10, color=(0.25, 0.3, 0.4))
        if footer:
            pg.insert_text((pg.rect.width - 180, pg.rect.height - 20), footer.replace("{p}", str(i + 1)).replace("{n}", str(n)), fontsize=10, color=(0.25, 0.3, 0.4))


def convert_grayscale(raw_in: bytes) -> bytes:
    src = fitz.open(stream=raw_in, filetype="pdf")
    out = fitz.open()
    for pg in src:
        pix = pg.get_pixmap(dpi=130, colorspace=fitz.csGRAY)
        ib = io.BytesIO()
        Image.frombytes("L", [pix.width, pix.height], pix.samples).save(ib, format="JPEG", quality=80)
        np = out.new_page(width=pg.rect.width, height=pg.rect.height)
        np.insert_image(np.rect, stream=ib.getvalue())
    res = out.tobytes(garbage=3, deflate=True)
    out.close()
    src.close()
    return res


def make_nup(raw_in: bytes, n: int = 2) -> bytes:
    src = fitz.open(stream=raw_in, filetype="pdf")
    cols, rows = (2, 1) if n == 2 else ((3, 2) if n == 6 else (3, 3))
    per = cols * rows
    out = fitz.open()
    pw, ph = 842, 595  # A4 landscape
    cw, ch = pw / cols, ph / rows
    for start in range(0, len(src), per):
        np = out.new_page(width=pw, height=ph)
        for k in range(per):
            idx = start + k
            if idx >= len(src):
                break
            c, r = k % cols, k // cols
            rect = fitz.Rect(c * cw + 8, r * ch + 8, (c + 1) * cw - 8, (r + 1) * ch - 8)
            np.show_pdf_page(rect, src, idx)
    res = out.tobytes(garbage=3, deflate=True)
    out.close()
    src.close()
    return res


def handle_tool(payload: dict) -> dict:
    tool = payload.get("tool", "")
    if tool == "merge":
        out = fitz.open()
        for item in payload.get("files", []):
            src = fitz.open(stream=base64.b64decode(item["data"]), filetype="pdf")
            out.insert_pdf(src)
            src.close()
        raw = out.tobytes(garbage=3, deflate=True)
        pages = len(out)
        out.close()
        return {"ok": True, "pages": pages, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Da_Ghep.pdf", "message": f"✅ Đã ghép thành công {pages} trang!"}

    if tool == "img2pdf":
        out = fitz.open()
        for item in payload.get("images", []):
            ib = base64.b64decode(item["data"])
            im = Image.open(io.BytesIO(ib)).convert("RGB")
            pg = out.new_page(width=im.size[0], height=im.size[1])
            pg.insert_image(pg.rect, stream=ib)
        raw = out.tobytes(garbage=3, deflate=True)
        pages = len(out)
        out.close()
        return {"ok": True, "pages": pages, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Anh_Thanh_PDF.pdf", "message": f"✅ Đã tạo PDF {pages} trang từ ảnh!"}

    if tool == "txt2pdf":
        title = payload.get("title", "KTCS xAI")
        body = payload.get("text", "")
        doc = fitz.open()
        html = f"<div style='font-family:sans-serif;padding:18px;'><h1 style='color:#143a75;'>{title}</h1><p style='white-space:pre-wrap;font-size:13pt;line-height:1.6;'>{body}</p></div>"
        story = fitz.Story(html=html)
        writer_buf = io.BytesIO()
        writer = fitz.DocumentWriter(writer_buf)
        mediabox = fitz.paper_rect("a4")
        where = mediabox + (36, 36, -36, -36)
        more = 1
        while more:
            dev = writer.begin_page(mediabox)
            more, _ = story.place(where)
            story.draw(dev)
            writer.end_page()
        writer.close()
        doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(writer_buf.getvalue()).decode(), "filename": "KTCS_Van_Ban.pdf", "message": "✅ Đã chuyển văn bản tiếng Việt sang PDF!"}

    raw_in = base64.b64decode(payload["data"])
    doc = fitz.open(stream=raw_in, filetype="pdf")

    if tool == "split":
        if payload.get("mode") == "all_zip":
            zb = io.BytesIO()
            with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as zf:
                for i in range(len(doc)):
                    one = fitz.open()
                    one.insert_pdf(doc, from_page=i, to_page=i)
                    zf.writestr(f"trang_{i+1:02d}.pdf", one.tobytes(garbage=3, deflate=True))
                    one.close()
            n = len(doc); doc.close()
            return {"ok": True, "zip_base64": base64.b64encode(zb.getvalue()).decode(), "filename": "KTCS_Tach_Tung_Trang.zip", "message": f"✅ Đã tách {n} trang vào file ZIP!"}
        idxs = parse_pages(payload.get("range", "1-1"), len(doc))
        out = fitz.open()
        for i in idxs:
            out.insert_pdf(doc, from_page=i, to_page=i)
        raw = out.tobytes(garbage=3, deflate=True); n = len(out); out.close(); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Da_Tach.pdf", "message": f"✅ Đã tách {n} trang!"}

    if tool == "remove":
        dels = set(parse_pages(payload.get("range", ""), len(doc)))
        out = fitz.open()
        for i in range(len(doc)):
            if i not in dels:
                out.insert_pdf(doc, from_page=i, to_page=i)
        raw = out.tobytes(garbage=3, deflate=True); n = len(out); out.close(); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Da_Xoa_Trang.pdf", "message": f"✅ Còn lại {n} trang sau khi xóa!"}

    if tool == "reorder":
        order = parse_pages(payload.get("range", ""), len(doc))
        out = fitz.open()
        for i in order:
            out.insert_pdf(doc, from_page=i, to_page=i)
        raw = out.tobytes(garbage=3, deflate=True); n = len(out); out.close(); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Sap_Xep_Lai.pdf", "message": f"✅ Đã sắp xếp lại {n} trang!"}

    if tool == "rotate":
        rot = int(payload.get("rotate", 90))
        rng = payload.get("range", "").strip()
        targets = set(parse_pages(rng, len(doc))) if rng else set(range(len(doc)))
        for i in targets:
            doc[i].set_rotation((doc[i].rotation + rot) % 360)
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Da_Xoay.pdf", "message": f"✅ Đã xoay {rot}° cho {len(targets)} trang!"}

    if tool == "crop":
        l, r, t, b = float(payload.get("l", 20)), float(payload.get("r", 20)), float(payload.get("t", 20)), float(payload.get("b", 20))
        for pg in doc:
            rect = pg.rect
            pg.set_cropbox(fitz.Rect(rect.x0 + l, rect.y0 + t, rect.x1 - r, rect.y1 - b))
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Da_Cat_Le.pdf", "message": "✅ Đã cắt lề mọi trang!"}

    if tool == "scale":
        sizes = {"A4": (595, 842), "A4L": (842, 595), "A3": (842, 1191), "Letter": (612, 792)}
        w, h = sizes.get(payload.get("size", "A4"), (595, 842))
        out = fitz.open()
        for i in range(len(doc)):
            np = out.new_page(width=w, height=h)
            np.show_pdf_page(np.rect, doc, i)
        raw = out.tobytes(garbage=3, deflate=True); out.close(); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Doi_Kho_Giay.pdf", "message": f"✅ Đã chuẩn hóa về khổ {payload.get('size')}!"}

    if tool == "duplicate":
        rng = payload.get("range", "").strip()
        targets = set(parse_pages(rng, len(doc))) if rng else set(range(len(doc)))
        out = fitz.open()
        for i in range(len(doc)):
            out.insert_pdf(doc, from_page=i, to_page=i)
            if i in targets:
                out.insert_pdf(doc, from_page=i, to_page=i)
        raw = out.tobytes(garbage=3, deflate=True); n = len(out); out.close(); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Nhan_Ban.pdf", "message": f"✅ Đã nhân bản — tổng cộng {n} trang!"}

    if tool == "blank":
        pos = max(0, min(len(doc), int(payload.get("pos", 1))))
        doc.new_page(pno=pos, width=doc[0].rect.width, height=doc[0].rect.height)
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Chen_Trang_Trang.pdf", "message": f"✅ Đã chèn trang trắng tại vị trí {pos + 1}!"}

    if tool == "split2up":
        out = fitz.open()
        for i, pg in enumerate(doc):
            rc = pg.rect
            mid = rc.x0 + rc.width / 2
            left = out.new_page(width=rc.width / 2, height=rc.height)
            left.show_pdf_page(left.rect, doc, i, clip=fitz.Rect(rc.x0, rc.y0, mid, rc.y1))
            right = out.new_page(width=rc.width / 2, height=rc.height)
            right.show_pdf_page(right.rect, doc, i, clip=fitz.Rect(mid, rc.y0, rc.x1, rc.y1))
        raw = out.tobytes(garbage=3, deflate=True); n = len(out); out.close(); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Chia_Doi.pdf", "message": f"✅ Đã chia đôi thành {n} trang đơn!"}

    if tool == "nup":
        doc.close()
        raw = make_nup(raw_in, int(payload.get("n", 2)))
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Nup.pdf", "message": f"✅ Đã ghép {payload.get('n',2)} trang lên mỗi tờ A4 ngang!"}

    if tool == "pdf2img":
        fmt = payload.get("fmt", "png")
        dpi = int(payload.get("dpi", 200))
        zb = io.BytesIO()
        with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as zf:
            for i, pg in enumerate(doc):
                pix = pg.get_pixmap(dpi=dpi)
                if fmt == "png":
                    zf.writestr(f"trang_{i+1:02d}.png", pix.tobytes("png"))
                else:
                    im = Image.frombytes("RGB", [pix.width, pix.height], pix.samples)
                    ib = io.BytesIO()
                    im.save(ib, format="JPEG" if fmt == "jpg" else "WEBP", quality=88)
                    zf.writestr(f"trang_{i+1:02d}.{fmt}", ib.getvalue())
        n = len(doc); doc.close()
        return {"ok": True, "zip_base64": base64.b64encode(zb.getvalue()).decode(), "filename": f"KTCS_Anh_{fmt.upper()}.zip", "message": f"✅ Đã xuất {n} ảnh {fmt.upper()} vào file ZIP!"}

    if tool == "pdf2txt":
        txt = "\n\n".join(f"--- TRANG {i+1} ---\n{pg.get_text('text').strip()}" for i, pg in enumerate(doc))
        n = len(doc); doc.close()
        return {"ok": True, "text_out": txt, "message": f"✅ Đã trích xuất văn bản từ {n} trang!"}

    if tool == "pdf2html":
        html = "\n<hr>\n".join(pg.get_text("html") for pg in doc)
        doc.close()
        return {"ok": True, "text_out": html[:15000], "message": "✅ Đã chuyển đổi sang mã HTML!"}

    if tool == "pdf2json":
        obj = {"pages": [{"page": i + 1, "width": pg.rect.width, "height": pg.rect.height, "text": pg.get_text("text")} for i, pg in enumerate(doc)]}
        doc.close()
        return {"ok": True, "text_out": json.dumps(obj, ensure_ascii=False, indent=2)[:18000], "message": "✅ Đã trích xuất cấu trúc JSON!"}

    if tool == "qr":
        qr_bytes = make_qr_png_bytes(payload.get("qr_data", "https://kc2027.life"))
        pnum = int(payload.get("page", 1))
        sz = float(payload.get("size", 96))
        targets = range(len(doc)) if pnum <= 0 else [min(len(doc) - 1, pnum - 1)]
        for i in targets:
            rc = doc[i].rect
            doc[i].insert_image(fitz.Rect(rc.width - sz - 24, rc.height - sz - 24, rc.width - 24, rc.height - 24), stream=qr_bytes)
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Co_Ma_QR.pdf", "message": "✅ Đã gắn mã QR sắc nét vào PDF!"}

    if tool == "sign":
        pnum = int(payload.get("page", 0))
        idx = len(doc) - 1 if pnum <= 0 or pnum > len(doc) else pnum - 1
        pg = doc[idx]; r = pg.rect; bw, bh = 270, 110
        x0 = 30 if payload.get("pos") == "bl" else ((r.width - bw) / 2 if payload.get("pos") == "bc" else r.width - bw - 30)
        y0 = r.height - bh - 26
        pg.draw_rect(fitz.Rect(x0, y0, x0 + bw, y0 + bh), color=(0.75, 0.58, 0.12), fill=(0.99, 0.98, 0.94), width=1.5)
        if payload.get("sig_png"):
            pg.insert_image(fitz.Rect(x0 + 18, y0 + 8, x0 + bw - 18, y0 + 66), stream=base64.b64decode(payload["sig_png"]))
        pg.insert_text((x0 + 12, y0 + 82), payload.get("text", "Tuan Tu Te - Tu Tam"), fontsize=11, color=(0.06, 0.16, 0.36))
        pg.insert_text((x0 + 12, y0 + 98), f"Ky dien tu tai may • {datetime.now().strftime('%d/%m/%Y %H:%M')}", fontsize=8.5, color=(0.35, 0.35, 0.35))
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Da_Ky_Ten.pdf", "message": f"✅ Đã ký vào trang {idx + 1}!"}

    if tool == "watermark":
        apply_watermark(doc, payload.get("text", "KTCS xAI"), int(payload.get("size", 28)), payload.get("mode", "single"))
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Watermark.pdf", "message": "✅ Đã đóng dấu bản quyền lên mọi trang!"}

    if tool == "stamp_img":
        sb = base64.b64decode(payload["stamp_b64"])
        for pg in doc:
            r = pg.rect
            pg.insert_image(fitz.Rect(r.width - 130, r.height - 130, r.width - 28, r.height - 28), stream=sb)
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Dong_Dau_Anh.pdf", "message": "✅ Đã đóng dấu ảnh/logo lên mọi trang!"}

    if tool == "highlight":
        kws = [k.strip() for k in payload.get("keywords", "").split(",") if k.strip()]
        hits = 0
        for pg in doc:
            for kw in kws:
                for rect in pg.search_for(kw):
                    pg.add_highlight_annot(rect)
                    hits += 1
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_To_Sang.pdf", "message": f"✅ Đã tô vàng {hits} vị trí từ khóa!"}

    if tool == "redact":
        kws = [k.strip() for k in payload.get("keywords", "").split(",") if k.strip()]
        hits = 0
        for pg in doc:
            for kw in kws:
                for rect in pg.search_for(kw):
                    pg.add_redact_annot(rect, fill=(0, 0, 0))
                    hits += 1
            pg.apply_redactions()
        raw = doc.tobytes(garbage=4, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Redacted_An_Toan.pdf", "message": f"✅ Đã xóa vĩnh viễn (True Redaction) {hits} vị trí nhạy cảm!"}

    if tool in ("pagenum", "header_footer"):
        apply_header_footer(doc, payload.get("header", ""), payload.get("footer", "Trang {p}/{n}"))
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Header_Footer.pdf", "message": "✅ Đã gắn số trang & tiêu đề!"}

    if tool == "lock":
        perms = 0
        if payload.get("allow_print"):
            perms |= fitz.PDF_PERM_PRINT
        if payload.get("allow_copy"):
            perms |= fitz.PDF_PERM_COPY
        if payload.get("allow_edit"):
            perms |= fitz.PDF_PERM_MODIFY
        pwd = payload.get("password", "ktcs2027")
        raw = doc.tobytes(encryption=fitz.PDF_ENCRYPT_AES_256, user_pw=pwd, owner_pw=pwd + "_own", permissions=perms, garbage=3, deflate=True)
        doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Khoa_AES256.pdf", "message": "✅ Đã khóa mật khẩu AES-256 kèm phân quyền!"}

    if tool == "unlock":
        pwd = payload.get("password", "")
        if doc.is_encrypted and not doc.authenticate(pwd):
            doc.close()
            raise ValueError("Mật khẩu mở khóa không chính xác.")
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Mo_Khoa.pdf", "message": "✅ Đã gỡ mật khẩu thành công!"}

    if tool == "strip_meta":
        doc.set_metadata({})
        doc.del_xml_metadata()
        raw = doc.tobytes(garbage=4, deflate=True, clean=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Sach_Metadata.pdf", "message": "✅ Đã xóa sạch toàn bộ Metadata ẩn!"}

    if tool == "strip_annot":
        cnt = 0
        for pg in doc:
            for an in list(pg.annots() or []):
                pg.delete_annot(an); cnt += 1
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Sach_Ghi_Chu.pdf", "message": f"✅ Đã xóa {cnt} ghi chú/bình luận!"}

    if tool == "flatten":
        doc.bake()
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Da_Lam_Phang.pdf", "message": "✅ Đã làm phẳng form & chữ ký cố định!"}

    if tool == "grayscale":
        doc.close()
        raw = convert_grayscale(raw_in)
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Den_Trang.pdf", "message": "✅ Đã chuyển sang PDF đen trắng!"}

    if tool == "compress":
        doc.close()
        raw, bk, ak = compress_pdf(raw_in, payload.get("level", "zalo"))
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Nen_Zalo.pdf", "message": f"✅ Nén xong: {bk} KB → {ak} KB!"}

    if tool == "compare":
        d2 = fitz.open(stream=base64.b64decode(payload["data2"]), filetype="pdf")
        t1 = "\n".join(pg.get_text("text") for pg in doc).splitlines()
        t2 = "\n".join(pg.get_text("text") for pg in d2).splitlines()
        diff = "\n".join(difflib.unified_diff(t1, t2, fromfile="Ban_1", tofile="Ban_2", lineterm=""))
        doc.close(); d2.close()
        return {"ok": True, "text_out": diff or "Hai tệp PDF giống hệt nhau về nội dung văn bản!", "message": "✅ Đã hoàn tất so sánh khác biệt (Diff)!"}

    if tool == "metadata":
        doc.set_metadata(payload.get("meta", {}))
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Metadata_Moi.pdf", "message": "✅ Đã cập nhật Metadata thành công!"}

    if tool == "info":
        fonts = set()
        imgs = 0
        for pg in doc:
            for f in pg.get_fonts():
                fonts.add(f[3])
            imgs += len(pg.get_images())
        info = {
            "So_trang": len(doc),
            "Dung_luong_KB": round(len(raw_in) / 1024, 1),
            "Kho_trang_1": f"{round(doc[0].rect.width)} x {round(doc[0].rect.height)} pt",
            "Ma_hoa": doc.is_encrypted,
            "So_anh_nhung": imgs,
            "Danh_sach_font": sorted(fonts)[:20],
            "Metadata": doc.metadata,
        }
        doc.close()
        return {"ok": True, "text_out": json.dumps(info, ensure_ascii=False, indent=2), "message": "✅ Đã kiểm tra thông tin kỹ thuật PDF!"}

    if tool == "extract_imgs":
        zb = io.BytesIO()
        cnt = 0
        with zipfile.ZipFile(zb, "w", zipfile.ZIP_DEFLATED) as zf:
            for pi, pg in enumerate(doc):
                for ii, img in enumerate(pg.get_images(full=True)):
                    info = doc.extract_image(img[0])
                    zf.writestr(f"p{pi+1}_img{ii+1}.{info['ext']}", info["image"])
                    cnt += 1
        doc.close()
        if cnt == 0:
            return {"ok": True, "text_out": "Tệp PDF này không chứa ảnh nhúng nào.", "message": "ℹ️ Không tìm thấy ảnh nhúng."}
        return {"ok": True, "zip_base64": base64.b64encode(zb.getvalue()).decode(), "filename": "KTCS_Anh_Goc.zip", "message": f"✅ Đã trích xuất {cnt} ảnh gốc vào file ZIP!"}

    if tool == "repair":
        raw = doc.tobytes(garbage=4, deflate=True, clean=True); doc.close()
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Da_Sua_Loi.pdf", "message": "✅ Đã sửa lỗi cấu trúc & dọn rác PDF!"}

    if tool == "pipeline":
        st = payload.get("steps", {})
        if st.get("meta"):
            doc.set_metadata({}); doc.del_xml_metadata()
        if st.get("wm"):
            apply_watermark(doc, "KTCS xAI - DIAMOND 2027", 28, "single")
        if st.get("num"):
            apply_header_footer(doc, "", "KTCS • Trang {p}/{n}")
        raw = doc.tobytes(garbage=3, deflate=True); doc.close()
        if st.get("gray"):
            raw = convert_grayscale(raw)
        if st.get("comp"):
            raw, bk, ak = compress_pdf(raw, "zalo")
        return {"ok": True, "pdf_base64": base64.b64encode(raw).decode(), "filename": "KTCS_Pipeline_Hoan_Tat.pdf", "message": "✅ Đã chạy xong toàn bộ Pipeline đa bước!"}

    doc.close()
    raise ValueError("Công cụ chưa được hỗ trợ: " + tool)


class StirlingV02Handler(BaseHTTPRequestHandler):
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
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/favicon.ico":
            self.send_response(204); self.end_headers(); return
        if p in ("/api/health", "/health"):
            return self._send_json({"ok": True, "app": "KTCS Stirling-PDF Full V02", "port": PORT, "tools": 36, "iceberg": True})
        if p == "/api/sample":
            return self._send_json({"ok": True, "pdf_base64": base64.b64encode(make_sample_pdf_bytes()).decode()})
        raw = PAGE_HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            p = urlparse(self.path).path
            if p == "/api/inspect":
                d = fitz.open(stream=base64.b64decode(payload["data"]), filetype="pdf")
                thumb = base64.b64encode(d[0].get_pixmap(dpi=90).tobytes("png")).decode()
                pages = len(d); d.close()
                return self._send_json({"ok": True, "pages": pages, "thumb_b64": thumb})
            if p == "/api/tool":
                return self._send_json(handle_tool(payload))
            if p == "/api/preset":
                key = payload.get("preset", "zalo")
                sample_b64 = base64.b64encode(make_sample_pdf_bytes()).decode()
                if key == "zalo":
                    return self._send_json(handle_tool({"tool": "pipeline", "data": sample_b64, "steps": {"meta": True, "wm": False, "num": True, "gray": False, "comp": True}}))
                if key == "sign_wm":
                    r1 = handle_tool({"tool": "watermark", "data": sample_b64, "text": "KTCS xAI - DIAMOND 2027", "size": 28, "mode": "grid"})
                    r2 = handle_tool({"tool": "sign", "data": r1["pdf_base64"], "text": "Tuan Tu Te - Tu Tam", "page": 0, "pos": "br"})
                    r2["message"] = "✅ Preset Ký Mộc & Bản Quyền đã xong — file PDF đã tải về!"
                    return self._send_json(r2)
                if key == "redact":
                    r = handle_tool({"tool": "redact", "data": sample_b64, "keywords": "093333369, BI MAT DEMO"})
                    r["message"] = "✅ Preset Redaction: Đã xóa tận gốc SĐT & chữ BI MAT khỏi PDF!"
                    return self._send_json(r)
                if key == "qr":
                    r = handle_tool({"tool": "qr", "data": sample_b64, "qr_data": "https://kc2027.life", "page": 1, "size": 100})
                    r["message"] = "✅ Preset Mã QR: Đã gắn QR dẫn về kc2027.life vào trang 1!"
                    return self._send_json(r)
                if key == "nup":
                    r = handle_tool({"tool": "nup", "data": sample_b64, "n": 2})
                    r["message"] = "✅ Preset In Tiết Kiệm: Đã ghép 2 trang lên 1 tờ A4 ngang!"
                    return self._send_json(r)
            return self._send_json({"error": "Not found"}, 404)
        except Exception as e:
            return self._send_json({"error": str(e), "trace": traceback.format_exc()}, 500)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), StirlingV02Handler)
    print(f"KTCS Stirling-PDF Full V02 running at http://127.0.0.1:{PORT}")
    server.serve_forever()

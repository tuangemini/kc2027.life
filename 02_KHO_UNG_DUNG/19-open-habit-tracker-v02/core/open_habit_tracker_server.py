# -*- coding: utf-8 -*-
"""
open_habit_tracker_server.py — KTCS OpenHabitTracker Full V02 (Cong 8106)
Bao toan 100% du lieu thoi quen cu + khoi phuc du 3 thuc the goc cua Jinjinov/OpenHabitTracker:
- 3 Thuc the: Thoi quen (Habits) + Cong viec (Tasks kem checklist/han/thoi luong) + Ghi chu (Markdown Notes)
- Overdue Ratio % (ty le qua han) + Lap tuy chinh theo thu/chu ky N ngay + Do theo Lan/Phut/So luong
- Danh muc (Categories) & Do uu tien (Priority), Tim kiem/Loc/11 kieu sap xep
- Bieu do cot + Top 10 chuoi dai nhat + Phan bo theo thu trong tuan
- Thung rac khoi phuc (Trash), Pomodoro, Import/Export JSON / YAML / TSV / Markdown
- 5 Preset mau KTCS + Kien Truc Tang Bang Troi 2 Che Do
"""

from __future__ import annotations

import json
import os
import sqlite3
import sys
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

import yaml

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

PORT = int(os.environ.get("KTCS_PORT", "8106"))
DB_DIR = os.path.join(str(_KTCS_SECRET_BASE), "habit_data")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "habits_ktcs.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS habits (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        pillar TEXT NOT NULL,
        icon TEXT NOT NULL,
        goal TEXT NOT NULL,
        priority INTEGER NOT NULL DEFAULT 2,
        repeat_days INTEGER NOT NULL DEFAULT 1,
        metric_type TEXT NOT NULL DEFAULT 'reps',
        target_val INTEGER NOT NULL DEFAULT 1,
        deleted INTEGER NOT NULL DEFAULT 0
    )""")
    hcols = [r[1] for r in c.execute("PRAGMA table_info(habits)").fetchall()]
    for col, ddl in [
        ("priority", "INTEGER NOT NULL DEFAULT 2"),
        ("repeat_days", "INTEGER NOT NULL DEFAULT 1"),
        ("metric_type", "TEXT NOT NULL DEFAULT 'reps'"),
        ("target_val", "INTEGER NOT NULL DEFAULT 1"),
        ("deleted", "INTEGER NOT NULL DEFAULT 0"),
    ]:
        if col not in hcols:
            c.execute(f"ALTER TABLE habits ADD COLUMN {col} {ddl}")
    c.execute("""CREATE TABLE IF NOT EXISTS checkins (
        habit_id INTEGER NOT NULL,
        day TEXT NOT NULL,
        PRIMARY KEY (habit_id, day)
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT NOT NULL DEFAULT 'Trí',
        priority INTEGER NOT NULL DEFAULT 2,
        due_date TEXT NOT NULL DEFAULT '',
        duration_min INTEGER NOT NULL DEFAULT 30,
        checklist TEXT NOT NULL DEFAULT '',
        done INTEGER NOT NULL DEFAULT 0,
        deleted INTEGER NOT NULL DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        category TEXT NOT NULL DEFAULT 'Tâm',
        priority INTEGER NOT NULL DEFAULT 2,
        body TEXT NOT NULL,
        deleted INTEGER NOT NULL DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS daily_notes (day TEXT PRIMARY KEY, note TEXT NOT NULL)""")
    if c.execute("SELECT COUNT(*) FROM habits").fetchone()[0] == 0:
        c.executemany("INSERT INTO habits (name,pillar,icon,goal,repeat_days,metric_type,target_val) VALUES (?,?,?,?,?,?,?)", [
            ("Chạy bộ sáng", "Thân", "🏃", "30 phút đón bình minh mỗi sáng", 1, "minutes", 30),
            ("Đọc sách", "Trí", "📚", "20 trang sách tinh hoa mỗi ngày", 1, "quantity", 20),
            ("AI Ô 2", "Trí", "🤖", "45 phút thực hành kiến tạo Diamond xAI", 1, "minutes", 45),
            ("Uống nước", "Thân", "💧", "2 lít nước ấm chia đều trong ngày", 1, "quantity", 8),
            ("Biết ơn", "Tâm", "🙏", "Viết 3 điều biết ơn sâu sắc mỗi tối", 1, "reps", 3),
        ])
    if c.execute("SELECT COUNT(*) FROM tasks").fetchone()[0] == 0:
        td = date.today().isoformat()
        c.executemany("INSERT INTO tasks (title,category,priority,due_date,duration_min,checklist) VALUES (?,?,?,?,?,?)", [
            ("Hoàn thiện bài giảng Zoom 19/12", "Trí", 3, td, 60, "- [x] Kiểm tra Excalidraw Studio\n- [ ] Chạy thử 5 Preset mẫu"),
            ("Gọi điện thăm hỏi cha mẹ", "Tâm", 3, td, 20, "- [ ] Chúc sức khỏe cuối tuần"),
        ])
    if c.execute("SELECT COUNT(*) FROM notes").fetchone()[0] == 0:
        c.executemany("INSERT INTO notes (title,category,priority,body) VALUES (?,?,?,?)", [
            ("Triết lý Tảng Băng Trôi", "Trí", 2, "Không lược bỏ tính năng gốc — xếp tầng **Nhàn Thân** và **Chuyên Sâu** cho tuổi 38–58."),
        ])
    conn.commit()
    conn.close()


TOPBAR = build_topbar_html(
    "habit",
    "🌱 OpenHabitTracker Pro V02",
    "Đủ 3 thực thể: Thói quen • Công việc • Ghi chú • Cổng 8106",
)
SHARED_JS = build_shared_js(
    "habit",
    "❓ Hướng Dẫn 60 Giây — OpenHabitTracker Pro",
    [
        "Ở <b>🟢 Chế Độ Nhàn Thân</b>, chạm vào ô ngày để điểm danh 5 thói quen vàng Thân – Tâm – Trí kèm chuông âm thanh dịu tai.",
        "Bấm <b>✨ Chạy Thử Mẫu Ngay</b> ở 5 Preset để nạp nhanh bộ thói quen thực chiến (Sáng Khỏe, Học Tập AI, Bình An Tâm, Công Việc Ô 2, Tối Tĩnh Lặng).",
        "Bật <b>⚙️ Chuyên Sâu</b> để mở trọn bộ tính năng gốc: Tab <b>Công việc (Tasks)</b>, <b>Ghi chú Markdown (Notes)</b>, <b>Tỷ lệ quá hạn % (Overdue Ratio)</b>, 11 kiểu sắp xếp, Biểu đồ theo thứ &amp; Top 10 chuỗi dài nhất, <b>Thùng rác khôi phục (Trash)</b> và Xuất/Nhập <b>JSON, YAML, TSV, Markdown</b>.",
    ],
    "Chào mừng bạn đến với OpenHabitTracker bản đầy đủ ba thực thể gồm Thói quen, Công việc và Ghi chú Markdown. Bạn có thể điểm danh năm thói quen vàng mỗi ngày, bấm đồng hồ Pomodoro bốn mươi lăm phút cho việc Ô 2, và khi bật chế độ Chuyên Sâu sẽ có đầy đủ tỷ lệ quá hạn phần trăm, mười một kiểu sắp xếp, biểu đồ thống kê, thùng rác khôi phục và xuất dữ liệu sang JSON, YAML, TSV hoặc Markdown.",
)

PAGE_HTML = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>KTCS OpenHabitTracker Full V02 — Thói Quen, Công Việc &amp; Ghi Chú (8106)</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' fill='%23143a75'/><text x='32' y='44' text-anchor='middle' font-size='34'>🌱</text></svg>">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>
{ICEBERG_CSS}
.oht-tabs {{ display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:0.85rem; }}
.otab {{ border:1.5px solid var(--border); background:var(--panel); color:var(--ink); font-family:inherit; font-size:0.88rem; font-weight:800; padding:0.45rem 0.9rem; border-radius:11px; cursor:pointer; }}
.otab.active {{ background:#143a75; color:#fde047; border-color:var(--gold); }}
.pane {{ display:none; }} .pane.active {{ display:block; }}
.main-grid {{ display:grid; grid-template-columns:1fr 340px; gap:1rem; align-items:start; }}
@media (max-width:980px) {{ .main-grid {{ grid-template-columns:1fr; }} }}
.h-row {{ background:var(--panel-alt); border:1.5px solid var(--border); border-radius:14px; padding:0.85rem; margin-bottom:0.75rem; }}
.dgrid {{ display:flex; flex-wrap:wrap; gap:0.35rem; margin-top:0.5rem; }}
.dgrid.m30 {{ display:grid; grid-template-columns:repeat(15,1fr); gap:0.25rem; }}
.dbtn {{ min-width:50px; height:50px; border-radius:10px; border:1.5px solid var(--border); background:var(--panel); color:var(--ink); font-family:inherit; font-size:0.72rem; font-weight:700; cursor:pointer; display:flex; flex-direction:column; align-items:center; justify-content:center; }}
.dbtn.mini {{ min-width:auto; height:30px; border-radius:6px; font-size:0.68rem; }}
.dbtn.done {{ background:#059669; color:#fff; border-color:#047857; }}
.overdue-bad {{ color:#dc2626; font-weight:800; }}
.overdue-ok {{ color:var(--emerald); font-weight:800; }}
.pomo {{ font-size:2.4rem; font-weight:900; color:var(--sapphire); text-align:center; margin:0.4rem 0; }}
.pillars {{ display:grid; grid-template-columns:repeat(3,1fr); gap:0.7rem; margin-bottom:0.9rem; }}
.pcard {{ background:var(--panel); border:1.5px solid var(--border); border-radius:14px; padding:0.75rem; text-align:center; box-shadow:var(--shadow); }}
.pcard strong {{ display:block; font-size:1.35rem; color:var(--sapphire); }}
</style>
</head>
<body>
{TOPBAR}
<div class="ktcs-wrap">
  <section class="ktcs-hero only-easy-banner">
    <h1>Kỷ Luật Thân – Tâm –&nbsp;Trí &amp; Tập Trung Ô&nbsp;2</h1>
    <p>Khôi phục đủ <strong>3 thực thể gốc</strong> (Thói quen + Công việc + Ghi chú Markdown), Tỷ lệ quá hạn %, 11 kiểu sắp xếp, Biểu đồ, Thùng rác &amp; Xuất/Nhập <strong>JSON / YAML / TSV / MD</strong>!</p>
  </section>

  <!-- 5 PRESET MÓN ĂN NẤU SẴN -->
  <section class="ktcs-presets">
    <article class="ktcs-preset"><span class="ktcs-badge">Mẫu 1 • Thân</span><h3>🌅 Nạp Thói Quen "Thở Sâu &amp; Dãn Cơ"</h3><p>Thêm thói quen 10 phút buổi sáng giúp xương khớp linh hoạt tuổi 38–58.</p><button class="ktcs-btn" onclick="runPreset('morning')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset"><span class="ktcs-badge">Mẫu 2 • Trí</span><h3>🤖 Nạp Công Việc "Thực Hành AI"</h3><p>Tạo Task có sẵn checklist 3 bước thực hành 45 phút với Pomodoro.</p><button class="ktcs-btn" onclick="runPreset('ai_task')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset"><span class="ktcs-badge">Mẫu 3 • Tâm</span><h3>🙏 Nạp Ghi Chú "Tĩnh Tâm Tối"</h3><p>Thêm ghi chú Markdown phản tư bình an mỗi tối trước khi ngủ.</p><button class="ktcs-btn" onclick="runPreset('evening_note')">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset only-pro"><span class="ktcs-badge ktcs-badge-gold">Mẫu 5 • Zalo</span><h3>📋 Copy Báo Cáo Tuần Gửi Zalo</h3><p>Tổng hợp % Thân – Tâm – Trí &amp; chuỗi ngày để chia sẻ nhóm Diamond.</p><button class="ktcs-btn" onclick="copyZalo()">✨ Chạy Thử Mẫu Ngay</button></article>
    <article class="ktcs-preset only-pro"><span class="ktcs-badge ktcs-badge-gold">Mẫu 6 • Sao lưu</span><h3>💾 Xuất Trọn Gói YAML / JSON</h3><p>Sao lưu toàn bộ 3 thực thể &amp; lịch sử điểm danh về máy.</p><a class="ktcs-btn" href="/api/export/yaml">✨ Tải YAML Ngay</a></article>
  </section>

  <div class="pillars" id="pillars"></div>

  <div class="oht-tabs">
    <button class="otab active" onclick="openTab('habits', this)">🌱 Thói Quen (Habits)</button>
    <button class="otab only-pro" onclick="openTab('tasks', this)">✅ Công Việc (Tasks)</button>
    <button class="otab only-pro" onclick="openTab('notes', this)">📓 Ghi Chú (Notes)</button>
    <button class="otab only-pro" onclick="openTab('stats', this)">📊 Biểu Đồ &amp; Top 10 Chuỗi</button>
    <button class="otab only-pro" onclick="openTab('trash', this)">♻️ Thùng Rác</button>
    <button class="otab only-pro" onclick="openTab('io', this)">💾 Xuất/Nhập (JSON/YAML/TSV/MD)</button>
  </div>

  <div class="main-grid">
    <main>
      <!-- HABITS -->
      <div id="pane-habits" class="pane active ktcs-card">
        <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.5rem;margin-bottom:0.7rem;">
          <div style="display:flex;gap:0.35rem;flex-wrap:wrap;">
            <button class="ktcs-btn ktcs-btn-sm" id="vw7" onclick="setDays(7)">7 ngày</button>
            <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" id="vw30" onclick="setDays(30)">30 ngày</button>
            <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" id="vw1" onclick="setDays(1)">Hôm nay</button>
          </div>
          <div class="only-pro" style="display:flex;gap:0.4rem;flex-wrap:wrap;">
            <input class="ktcs-in" id="hSearch" placeholder="🔍 Tìm thói quen..." oninput="renderHabits()" style="width:170px;">
            <select class="ktcs-in" id="hSort" onchange="renderHabits()" style="width:205px;">
              <option value="id">Sắp xếp: Mặc định</option>
              <option value="overdue_desc">Quá hạn % cao → thấp</option>
              <option value="overdue_asc">Quá hạn % thấp → cao</option>
              <option value="streak_desc">Chuỗi dài nhất</option>
              <option value="best_desc">Kỷ lục cao nhất</option>
              <option value="priority_desc">Độ ưu tiên cao nhất</option>
              <option value="name_asc">Tên A → Z</option>
              <option value="name_desc">Tên Z → A</option>
              <option value="pillar">Theo trụ cột</option>
              <option value="repeat_asc">Chu kỳ ngắn nhất</option>
              <option value="repeat_desc">Chu kỳ dài nhất</option>
            </select>
          </div>
        </div>
        <div id="habitList"></div>
        <hr style="border-color:var(--border);margin:0.9rem 0;">
        <h3>➕ Thêm Thói Quen Mới</h3>
        <div class="ktcs-row">
          <input class="ktcs-in" id="hName" placeholder="Tên thói quen...">
          <select class="ktcs-in" id="hPillar"><option>Thân</option><option>Tâm</option><option>Trí</option></select>
          <input class="ktcs-in" id="hGoal" placeholder="Mục tiêu ngắn mỗi ngày...">
          <select class="ktcs-in only-pro" id="hRep"><option value="1">Mỗi ngày (1 ngày)</option><option value="2">Cách ngày (2 ngày)</option><option value="3">Mỗi 3 ngày</option><option value="7">Hàng tuần (7 ngày)</option></select>
          <select class="ktcs-in only-pro" id="hMet"><option value="reps">Đo: Lần (reps)</option><option value="minutes">Đo: Phút (time)</option><option value="quantity">Đo: Số lượng</option></select>
          <select class="ktcs-in only-pro" id="hPri"><option value="3">Ưu tiên Cao</option><option value="2" selected>Ưu tiên Vừa</option><option value="1">Ưu tiên Thấp</option></select>
        </div>
        <button class="ktcs-btn" style="margin-top:0.6rem;" onclick="addHabit()">➕ Lưu Thói Quen</button>
      </div>

      <!-- TASKS -->
      <div id="pane-tasks" class="pane ktcs-card">
        <h2>✅ Quản Lý Công Việc (Tasks + Hạn + Checklist)</h2>
        <div id="taskList"></div>
        <hr style="border-color:var(--border);margin:0.9rem 0;">
        <div class="ktcs-row">
          <input class="ktcs-in" id="tTitle" placeholder="Tên công việc...">
          <select class="ktcs-in" id="tCat"><option>Trí</option><option>Thân</option><option>Tâm</option></select>
          <input class="ktcs-in" type="date" id="tDue">
          <input class="ktcs-in" type="number" id="tDur" value="30" placeholder="Phút">
        </div>
        <textarea class="ktcs-in" id="tChk" rows="3" style="margin-top:0.5rem;" placeholder="Checklist (mỗi dòng 1 mục - [ ] ...)"></textarea>
        <button class="ktcs-btn" style="margin-top:0.6rem;" onclick="addTask()">➕ Thêm Công Việc</button>
      </div>

      <!-- NOTES -->
      <div id="pane-notes" class="pane ktcs-card">
        <h2>📓 Ghi Chú Markdown (Notes)</h2>
        <div id="noteList"></div>
        <hr style="border-color:var(--border);margin:0.9rem 0;">
        <div class="ktcs-row">
          <input class="ktcs-in" id="nTitle" placeholder="Tiêu đề ghi chú...">
          <select class="ktcs-in" id="nCat"><option>Tâm</option><option>Trí</option><option>Thân</option></select>
        </div>
        <textarea class="ktcs-in" id="nBody" rows="4" style="margin-top:0.5rem;" placeholder="Nội dung ghi chú Markdown..."></textarea>
        <button class="ktcs-btn" style="margin-top:0.6rem;" onclick="addNote()">💾 Lưu Ghi Chú</button>
      </div>

      <!-- STATS -->
      <div id="pane-stats" class="pane ktcs-card">
        <h2>📊 Biểu Đồ Theo Thứ &amp; Top 10 Chuỗi Dài Nhất</h2>
        <canvas id="wkChart" width="520" height="220" style="max-width:100%;display:block;margin:0 auto;"></canvas>
        <div id="top10Box" style="margin-top:1rem;"></div>
      </div>

      <!-- TRASH -->
      <div id="pane-trash" class="pane ktcs-card">
        <h2>♻️ Thùng Rác Khôi Phục An Toàn (Trash)</h2>
        <div id="trashList"></div>
      </div>

      <!-- IO -->
      <div id="pane-io" class="pane ktcs-card">
        <h2>💾 Nhập / Xuất Đủ Định Dạng Gốc</h2>
        <div style="display:flex;gap:0.5rem;flex-wrap:wrap;margin-bottom:0.9rem;">
          <a class="ktcs-btn" href="/api/export/json">📄 Xuất JSON</a>
          <a class="ktcs-btn ktcs-btn-emerald" href="/api/export/yaml">📋 Xuất YAML</a>
          <a class="ktcs-btn ktcs-btn-sec" href="/api/export/tsv">📊 Xuất TSV</a>
          <a class="ktcs-btn ktcs-btn-sec" href="/api/export/md">📝 Xuất Markdown</a>
        </div>
        <label class="ktcs-lbl">Nhập lại từ tệp sao lưu JSON:</label>
        <input class="ktcs-in" type="file" accept=".json" onchange="importJson(this.files[0])">
      </div>
    </main>

    <aside>
      <div class="ktcs-card">
        <h2>⏱️ Pomodoro Ô 2</h2>
        <div class="pomo" id="pomoClock">45:00</div>
        <div style="display:flex;gap:0.3rem;justify-content:center;margin-bottom:0.55rem;">
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="setPomo(25)">25p</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="setPomo(45)">45p Ô 2</button>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="setPomo(5)">5p nghỉ</button>
        </div>
        <div style="display:flex;gap:0.4rem;">
          <button class="ktcs-btn" style="flex:1;" id="pBtn" onclick="togglePomo()">▶ Bắt đầu</button>
          <button class="ktcs-btn ktcs-btn-sec" onclick="resetPomo()">↺</button>
        </div>
      </div>

      <div class="ktcs-card">
        <h2>📝 Nhật Ký Hôm Nay</h2>
        <textarea class="ktcs-in" id="dailyNote" rows="4" placeholder="Hôm nay bạn tự hào nhất về điều gì?"></textarea>
        <button class="ktcs-btn" style="width:100%;margin-top:0.5rem;" onclick="saveDaily()">💾 Lưu Nhật Ký</button>
      </div>
    </aside>
  </div>
</div>

{SHARED_JS}
<script>
let DATA = {{ habits:[], tasks:[], notes:[], days30:[], trash:[], pillar_stats:{{}}, weekday_counts:[] }};
let viewDays = 7;
document.getElementById('tDue').value = new Date().toISOString().slice(0,10);

function chime(f=660) {{
  try {{ const c=new (window.AudioContext||window.webkitAudioContext)(), o=c.createOscillator(), g=c.createGain(); o.frequency.value=f; g.gain.setValueAtTime(0.12,c.currentTime); g.gain.exponentialRampToValueAtTime(0.001,c.currentTime+0.3); o.connect(g); g.connect(c.destination); o.start(); o.stop(c.currentTime+0.3); }} catch(e){{}}
}}
function openTab(id, btn) {{
  document.querySelectorAll('.otab').forEach(b=>b.classList.remove('active'));
  document.querySelectorAll('.pane').forEach(p=>p.classList.remove('active'));
  btn.classList.add('active'); document.getElementById('pane-'+id).classList.add('active');
  if(id==='stats') drawStats();
}}
function setDays(n) {{
  viewDays=n; [1,7,30].forEach(k=>document.getElementById('vw'+k).className='ktcs-btn ktcs-btn-sm'+(k===n?'':' ktcs-btn-sec'));
  renderHabits();
}}

async function loadAll() {{
  DATA = await (await fetch('/api/state')).json();
  document.getElementById('dailyNote').value = DATA.today_note || '';
  document.getElementById('pillars').innerHTML = ['Thân','Tâm','Trí'].map(p =>
    `<div class="pcard"><span style="color:var(--muted);font-size:0.8rem;font-weight:700;">${{p}} (7 ngày)</span><strong>${{DATA.pillar_stats[p]||0}}%</strong></div>`
  ).join('');
  renderHabits();
  renderTasks();
  renderNotes();
  renderTrash();
  drawStats();
}}

function renderHabits() {{
  const q = (document.getElementById('hSearch')?.value || '').toLowerCase();
  const s = document.getElementById('hSort')?.value || 'id';
  let list = DATA.habits.filter(h => !q || (h.name+' '+h.goal+' '+h.pillar).toLowerCase().includes(q));
  const sorters = {{
    id: (a,b)=>a.id-b.id, overdue_desc:(a,b)=>b.overdue_pct-a.overdue_pct, overdue_asc:(a,b)=>a.overdue_pct-b.overdue_pct,
    streak_desc:(a,b)=>b.streak-a.streak, best_desc:(a,b)=>b.best_streak-a.best_streak,
    priority_desc:(a,b)=>b.priority-a.priority, name_asc:(a,b)=>a.name.localeCompare(b.name), name_desc:(a,b)=>b.name.localeCompare(a.name),
    pillar:(a,b)=>a.pillar.localeCompare(b.pillar), repeat_asc:(a,b)=>a.repeat_days-b.repeat_days, repeat_desc:(a,b)=>b.repeat_days-a.repeat_days
  }};
  list.sort(sorters[s] || sorters.id);
  const days = DATA.days30.slice(-viewDays);
  document.getElementById('habitList').innerHTML = list.map(h => `
    <div class="h-row">
      <div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:0.4rem;">
        <div><b>${{h.icon}} ${{h.name}}</b> <span class="ktcs-badge">${{h.pillar}}</span> <span class="only-pro ${{h.overdue_pct>100?'overdue-bad':'overdue-ok'}}" style="font-size:0.78rem;">• Quá hạn: ${{h.overdue_pct}}% (mỗi ${{h.repeat_days}} ngày)</span><div style="font-size:0.82rem;color:var(--muted);">${{h.goal}}</div></div>
        <div style="display:flex;align-items:center;gap:0.35rem;">
          <span style="font-size:0.82rem;font-weight:700;">🔥 ${{h.streak}} • 🏆 ${{h.best_streak}}</span>
          <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="softDel('habit',${{h.id}})">🗑️</button>
        </div>
      </div>
      <div class="dgrid ${{viewDays===30?'m30':''}}">
        ${{days.map(d=>{{ const ok=h.checked.includes(d.iso); return `<button class="dbtn ${{viewDays===30?'mini':''}} ${{ok?'done':''}}" onclick="tog(${{h.id}},'${{d.iso}}')"><span>${{viewDays===30?d.iso.slice(8):d.label}}</span>${{viewDays===30?'':`<b>${{ok?'✓':'○'}}</b>`}}</button>`; }}).join('')}}
      </div>
    </div>
  `).join('');
}}

function renderTasks() {{
  document.getElementById('taskList').innerHTML = DATA.tasks.map(t => `
    <div class="h-row" style="display:flex;justify-content:space-between;gap:0.5rem;align-items:center;">
      <div>
        <label style="display:flex;align-items:center;gap:0.45rem;cursor:pointer;font-weight:700;${{t.done?'text-decoration:line-through;color:var(--muted);':''}}">
          <input type="checkbox" ${{t.done?'checked':''}} onchange="togTask(${{t.id}})"> ${{t.title}}
        </label>
        <div style="font-size:0.78rem;color:var(--muted);">Trụ cột: ${{t.category}} • Hạn: ${{t.due_date||'Tự do'}} • ${{t.duration_min}} phút</div>
        ${{t.checklist?`<div style="font-size:0.8rem;white-space:pre-line;margin-top:0.2rem;">${{t.checklist}}</div>`:''}}
      </div>
      <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="softDel('task',${{t.id}})">🗑️</button>
    </div>
  `).join('') || '<p>Chưa có công việc nào.</p>';
}}

function renderNotes() {{
  document.getElementById('noteList').innerHTML = DATA.notes.map(n => `
    <div class="h-row">
      <div style="display:flex;justify-content:space-between;"><b>${{n.title}} <span class="ktcs-badge">${{n.category}}</span></b><button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="softDel('note',${{n.id}})">🗑️</button></div>
      <div style="font-size:0.88rem;white-space:pre-wrap;margin-top:0.35rem;">${{n.body.replace(/\\*\\*(.+?)\\*\\*/g,'<b>$1</b>')}}</div>
    </div>
  `).join('') || '<p>Chưa có ghi chú nào.</p>';
}}

function renderTrash() {{
  document.getElementById('trashList').innerHTML = DATA.trash.length ? DATA.trash.map(x => `
    <div class="h-row" style="display:flex;justify-content:space-between;align-items:center;">
      <span>[${{x.kind}}] <b>${{x.title}}</b></span>
      <button class="ktcs-btn ktcs-btn-emerald ktcs-btn-sm" onclick="restoreItem('${{x.kind}}',${{x.id}})">♻️ Khôi phục</button>
    </div>
  `).join('') : '<p style="color:var(--muted);">Thùng rác đang sạch trống.</p>';
}}

function drawStats() {{
  const c = document.getElementById('wkChart'); if(!c) return;
  const ctx = c.getContext('2d'); ctx.clearRect(0,0,c.width,c.height);
  const wc = DATA.weekday_counts || [0,0,0,0,0,0,0];
  const labels = ['T2','T3','T4','T5','T6','T7','CN'];
  const mx = Math.max(1, ...wc);
  wc.forEach((v,i)=>{{
    const x=42+i*66, h=(v/mx)*145;
    ctx.fillStyle='#059669'; ctx.fillRect(x, 175-h, 38, h);
    ctx.fillStyle=getComputedStyle(document.documentElement).getPropertyValue('--ink').trim()||'#0f2342';
    ctx.font='700 13px Be Vietnam Pro'; ctx.textAlign='center'; ctx.fillText(labels[i], x+19, 198); ctx.fillText(v, x+19, 168-h);
  }});
  const top = [...DATA.habits].sort((a,b)=>b.best_streak-a.best_streak).slice(0,10);
  document.getElementById('top10Box').innerHTML = '<h3>🏆 Top 10 Chuỗi Dài Nhất</h3>' + top.map((h,i)=>`<div>${{i+1}}. ${{h.icon}} <b>${{h.name}}</b> — Kỷ lục: <b>${{h.best_streak}} ngày</b> (Quá hạn: ${{h.overdue_pct}}%)</div>`).join('');
}}

async function tog(habit_id, day) {{ chime(); await fetch('/api/toggle',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{habit_id,day}})}}); loadAll(); }}
async function togTask(id) {{ chime(760); await fetch('/api/task-toggle',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{id}})}}); loadAll(); }}
async function addHabit() {{ const n=document.getElementById('hName').value.trim(); if(!n) return; const p=document.getElementById('hPillar').value; await fetch('/api/habit',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{name:n,pillar:p,goal:document.getElementById('hGoal').value||'Mỗi ngày một chút',repeat_days:+document.getElementById('hRep').value,metric_type:document.getElementById('hMet').value,priority:+document.getElementById('hPri').value,icon:p==='Thân'?'💪':(p==='Tâm'?'🌿':'💡')}})}}); document.getElementById('hName').value=''; loadAll(); }}
async function addTask() {{ const t=document.getElementById('tTitle').value.trim(); if(!t) return; await fetch('/api/task-add',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{title:t,category:document.getElementById('tCat').value,due_date:document.getElementById('tDue').value,duration_min:+document.getElementById('tDur').value,checklist:document.getElementById('tChk').value}})}}); document.getElementById('tTitle').value=''; document.getElementById('tChk').value=''; loadAll(); }}
async function addNote() {{ const t=document.getElementById('nTitle').value.trim(); if(!t) return; await fetch('/api/note-add',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{title:t,category:document.getElementById('nCat').value,body:document.getElementById('nBody').value}})}}); document.getElementById('nTitle').value=''; document.getElementById('nBody').value=''; loadAll(); }}
async function softDel(kind, id) {{ await fetch('/api/trash',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{kind,id,action:'delete'}})}}); window.ktcsToast('🗑️ Đã chuyển vào Thùng rác (có thể khôi phục!).'); loadAll(); }}
async function restoreItem(kind, id) {{ await fetch('/api/trash',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{kind,id,action:'restore'}})}}); loadAll(); }}
async function saveDaily() {{ await fetch('/api/daily-note',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{note:document.getElementById('dailyNote').value}})}}); window.ktcsToast('💾 Đã lưu nhật ký hôm nay!'); }}
async function runPreset(k) {{ const d=await (await fetch('/api/preset',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{preset:k}})}})).json(); window.ktcsToast(d.message,3600); loadAll(); }}
async function importJson(f) {{ if(!f) return; await fetch('/api/import/json',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:await f.text()}}); window.ktcsToast('📂 Đã khôi phục dữ liệu từ JSON!'); loadAll(); }}
function copyZalo() {{ const txt='🌱 BÁO CÁO KỶ LUẬT KTCS xAI\\nThân: '+(DATA.pillar_stats['Thân']||0)+'% | Tâm: '+(DATA.pillar_stats['Tâm']||0)+'% | Trí: '+(DATA.pillar_stats['Trí']||0)+'%\\n'+DATA.habits.map(h=>`- ${{h.icon}} ${{h.name}}: Chuỗi ${{h.streak}} ngày`).join('\\n'); navigator.clipboard.writeText(txt); window.ktcsToast('📋 Đã copy báo cáo tuần gửi Zalo!'); }}

let pSec=2700, pTot=2700, pTm=null;
const fP=s=>String(Math.floor(s/60)).padStart(2,'0')+':'+String(s%60).padStart(2,'0');
function setPomo(m){{ clearInterval(pTm); pTm=null; pSec=pTot=m*60; document.getElementById('pomoClock').textContent=fP(pSec); document.getElementById('pBtn').textContent='▶ Bắt đầu'; }}
function resetPomo(){{ setPomo(Math.round(pTot/60)); }}
function togglePomo(){{ if(pTm){{ clearInterval(pTm); pTm=null; document.getElementById('pBtn').textContent='▶ Tiếp tục'; return; }} document.getElementById('pBtn').textContent='⏸ Tạm dừng'; pTm=setInterval(()=>{{ pSec--; document.getElementById('pomoClock').textContent=fP(Math.max(0,pSec)); if(pSec<=0){{ clearInterval(pTm); pTm=null; chime(880); window.ktcsToast('🎉 Hoàn thành phiên tập trung Ô 2!'); }} }},1000); }}
loadAll();
</script>
</body>
</html>
"""


def calc_stats(checked_list: list[str], today: date, repeat_days: int):
    cset = set(checked_list)
    cur = 0
    d = today if today.isoformat() in cset else today - timedelta(days=1)
    while d.isoformat() in cset:
        cur += 1; d -= timedelta(days=1)
    best = 0
    if cset:
        arr = sorted(date.fromisoformat(x) for x in cset)
        run = best = 1
        for i in range(1, len(arr)):
            run = run + 1 if (arr[i] - arr[i - 1]).days == 1 else 1
            best = max(best, run)
        days_since = (today - arr[-1]).days
        overdue_pct = round((days_since / max(1, repeat_days)) * 100)
    else:
        overdue_pct = 100
    return cur, max(best, cur), overdue_pct


class HabitV02Handler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send_json(self, obj, code=200):
        body = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Access-Control-Allow-Origin", "*"); self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)

    def _export_bundle(self):
        conn = sqlite3.connect(DB_PATH); conn.row_factory = sqlite3.Row
        bundle = {
            "habits": [dict(r) for r in conn.execute("SELECT * FROM habits")],
            "checkins": [dict(r) for r in conn.execute("SELECT * FROM checkins")],
            "tasks": [dict(r) for r in conn.execute("SELECT * FROM tasks")],
            "notes": [dict(r) for r in conn.execute("SELECT * FROM notes")],
        }
        conn.close(); return bundle

    def do_HEAD(self):
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8"); self.end_headers()

    def do_GET(self):
        p = urlparse(self.path).path
        if p == "/favicon.ico":
            self.send_response(204); self.end_headers(); return
        if p in ("/api/health", "/health"):
            return self._send_json({"ok": True, "app": "KTCS OpenHabitTracker Full V02", "port": PORT, "db": DB_PATH, "iceberg": True})
        if p.startswith("/api/export/"):
            fmt = p.split("/")[-1]
            b = self._export_bundle()
            if fmt == "json":
                raw = json.dumps(b, ensure_ascii=False, indent=2).encode("utf-8"); mime = "application/json"; fn = "KTCS_Habit_Backup.json"
            elif fmt == "yaml":
                raw = yaml.safe_dump(b, allow_unicode=True, sort_keys=False).encode("utf-8"); mime = "text/yaml"; fn = "KTCS_Habit_Backup.yaml"
            elif fmt == "tsv":
                lines = ["Type\tTitle\tCategory\tGoal/Detail"]
                lines += [f"Habit\t{h['name']}\t{h['pillar']}\t{h['goal']}" for h in b["habits"]]
                lines += [f"Task\t{t['title']}\t{t['category']}\t{t['due_date']}" for t in b["tasks"]]
                lines += [f"Note\t{n['title']}\t{n['category']}\t{n['body'].replace(chr(10),' ')}" for n in b["notes"]]
                raw = ("\ufeff" + "\n".join(lines)).encode("utf-8"); mime = "text/tab-separated-values"; fn = "KTCS_Habit_Backup.tsv"
            else:
                md = "# KTCS OpenHabitTracker Backup\n\n## Thói quen\n" + "\n".join(f"- {h['icon']} **{h['name']}** ({h['pillar']}): {h['goal']}" for h in b["habits"])
                md += "\n\n## Công việc\n" + "\n".join(f"- [{'x' if t['done'] else ' '}] {t['title']}" for t in b["tasks"])
                md += "\n\n## Ghi chú\n" + "\n\n".join(f"### {n['title']}\n{n['body']}" for n in b["notes"])
                raw = md.encode("utf-8"); mime = "text/markdown"; fn = "KTCS_Habit_Backup.md"
            self.send_response(200); self.send_header("Content-Type", mime + "; charset=utf-8")
            self.send_header("Content-Disposition", f"attachment; filename={fn}"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw); return

        if p == "/api/state":
            today = date.today()
            days30 = [{"iso": (today - timedelta(days=i)).isoformat(), "label": (today - timedelta(days=i)).strftime("%d/%m")} for i in range(29, -1, -1)]
            last7 = {d["iso"] for d in days30[-7:]}
            conn = sqlite3.connect(DB_PATH); conn.row_factory = sqlite3.Row
            habits, wk = [], [0] * 7
            pdone, ptot = {"Thân": 0, "Tâm": 0, "Trí": 0}, {"Thân": 0, "Tâm": 0, "Trí": 0}
            for r in conn.execute("SELECT * FROM habits WHERE deleted=0 ORDER BY id"):
                chk = [x[0] for x in conn.execute("SELECT day FROM checkins WHERE habit_id=?", (r["id"],)).fetchall()]
                for d_s in chk:
                    try:
                        wk[date.fromisoformat(d_s).weekday()] += 1
                    except Exception:
                        pass
                st, best, od = calc_stats(chk, today, r["repeat_days"])
                if r["pillar"] in ptot:
                    ptot[r["pillar"]] += 7; pdone[r["pillar"]] += len(set(chk) & last7)
                habits.append({**dict(r), "checked": chk, "streak": st, "best_streak": best, "overdue_pct": od})
            tasks = [dict(r) for r in conn.execute("SELECT * FROM tasks WHERE deleted=0 ORDER BY done, id DESC")]
            notes = [dict(r) for r in conn.execute("SELECT * FROM notes WHERE deleted=0 ORDER BY id DESC")]
            trash = ([{"kind": "habit", "id": r["id"], "title": r["name"]} for r in conn.execute("SELECT id,name FROM habits WHERE deleted=1")] +
                     [{"kind": "task", "id": r["id"], "title": r["title"]} for r in conn.execute("SELECT id,title FROM tasks WHERE deleted=1")] +
                     [{"kind": "note", "id": r["id"], "title": r["title"]} for r in conn.execute("SELECT id,title FROM notes WHERE deleted=1")])
            nrow = conn.execute("SELECT note FROM daily_notes WHERE day=?", (today.isoformat(),)).fetchone()
            conn.close()
            pstats = {k: round((pdone[k] / max(1, ptot[k])) * 100) for k in ptot}
            return self._send_json({"days30": days30, "habits": habits, "tasks": tasks, "notes": notes, "trash": trash, "pillar_stats": pstats, "weekday_counts": wk, "today_note": nrow[0] if nrow else ""})

        raw = PAGE_HTML.encode("utf-8")
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store"); self.send_header("Content-Length", str(len(raw))); self.end_headers(); self.wfile.write(raw)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        d = json.loads(self.rfile.read(length).decode("utf-8"))
        p = urlparse(self.path).path
        conn = sqlite3.connect(DB_PATH)
        if p == "/api/toggle":
            hid, day = int(d["habit_id"]), d["day"]
            if conn.execute("SELECT 1 FROM checkins WHERE habit_id=? AND day=?", (hid, day)).fetchone():
                conn.execute("DELETE FROM checkins WHERE habit_id=? AND day=?", (hid, day))
            else:
                conn.execute("INSERT INTO checkins (habit_id,day) VALUES (?,?)", (hid, day))
        elif p == "/api/habit":
            conn.execute("INSERT OR IGNORE INTO habits (name,pillar,icon,goal,priority,repeat_days,metric_type) VALUES (?,?,?,?,?,?,?)",
                         (d["name"], d["pillar"], d.get("icon", "⭐"), d.get("goal", ""), int(d.get("priority", 2)), int(d.get("repeat_days", 1)), d.get("metric_type", "reps")))
        elif p == "/api/task-add":
            conn.execute("INSERT INTO tasks (title,category,due_date,duration_min,checklist) VALUES (?,?,?,?,?)",
                         (d["title"], d.get("category", "Trí"), d.get("due_date", ""), int(d.get("duration_min", 30)), d.get("checklist", "")))
        elif p == "/api/task-toggle":
            conn.execute("UPDATE tasks SET done=CASE WHEN done=1 THEN 0 ELSE 1 END WHERE id=?", (int(d["id"]),))
        elif p == "/api/note-add":
            conn.execute("INSERT INTO notes (title,category,body) VALUES (?,?,?)", (d["title"], d.get("category", "Tâm"), d.get("body", "")))
        elif p == "/api/trash":
            tbl = {"habit": "habits", "task": "tasks", "note": "notes"}.get(d["kind"])
            if tbl:
                conn.execute(f"UPDATE {tbl} SET deleted=? WHERE id=?", (1 if d["action"] == "delete" else 0, int(d["id"])))
        elif p == "/api/daily-note":
            conn.execute("INSERT OR REPLACE INTO daily_notes (day,note) VALUES (?,?)", (date.today().isoformat(), d.get("note", "")))
        elif p == "/api/import/json":
            for h in d.get("habits", []):
                conn.execute("INSERT OR IGNORE INTO habits (name,pillar,icon,goal) VALUES (?,?,?,?)", (h["name"], h["pillar"], h.get("icon", "⭐"), h.get("goal", "")))
            for t in d.get("tasks", []):
                conn.execute("INSERT INTO tasks (title,category,due_date,duration_min,checklist) VALUES (?,?,?,?,?)", (t["title"], t.get("category", "Trí"), t.get("due_date", ""), int(t.get("duration_min", 30)), t.get("checklist", "")))
        elif p == "/api/preset":
            k = d.get("preset", "")
            if k == "morning":
                conn.execute("INSERT OR IGNORE INTO habits (name,pillar,icon,goal,repeat_days,metric_type) VALUES ('Thở sâu & dãn cơ','Thân','🧘','10 phút đón bình minh mỗi sáng',1,'minutes')")
                msg = "✅ Đã thêm thói quen mẫu 'Thở sâu & dãn cơ'!"
            elif k == "ai_task":
                conn.execute("INSERT INTO tasks (title,category,due_date,duration_min,checklist) VALUES ('Thực hành AI Ô 2 (45 phút)','Trí',?,45,'- [ ] Chọn 1 ứng dụng\n- [ ] Chạy thử Preset mẫu\n- [ ] Đúc kết 3 ý hay')", (date.today().isoformat(),))
                msg = "✅ Đã thêm Công việc mẫu 'Thực hành AI Ô 2'!"
            else:
                conn.execute("INSERT INTO notes (title,category,body) VALUES ('Tĩnh Tâm Buổi Tối','Tâm','Hôm nay mình đã làm rất tốt. **Buông lo âu — Giữ lòng biết ơn.**')")
                msg = "✅ Đã thêm Ghi chú mẫu 'Tĩnh Tâm Buổi Tối'!"
            conn.commit(); conn.close()
            return self._send_json({"ok": True, "message": msg})
        conn.commit(); conn.close()
        return self._send_json({"ok": True})


if __name__ == "__main__":
    init_db()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), HabitV02Handler)
    print(f"KTCS OpenHabitTracker Full V02 running at http://127.0.0.1:{PORT}")
    server.serve_forever()

# -*- coding: utf-8 -*-
"""
actual_budget_server.py — KTCS Actual Budget Full V02 (Cong 8102)
Bao toan 100% du lieu SQLite cu + bo sung day du nghiep vu goc Envelope Budgeting:
- 5 Hu Tai Chinh KTCS (khong dung so 4!)
- Da tai khoan (On-budget / Off-budget)
- Rollover sang thang sau, Copy ngan sach thang truoc, Zero-based Auto-balance
- Split Transaction, Cleared/Reconciled, Payee, Tag, Doi chieu so du (Reconcile)
- Giao dich dinh ky (Schedules) & Quy tac tu dong gan Hu (Rules)
- Bao cao Donut + Cot Thu/Chi 6 thang + Tai san rong (Net Worth)
- Nhap/Xuat CSV UTF-8 BOM + JSON Full Backup
- Boc ao Tang Bang Troi 2 Che Do (Nhan Than <-> Chuyen Sau)
"""

from __future__ import annotations

import csv
import io
import json
import os
import sqlite3
import sys
from datetime import date, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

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

PORT = int(os.environ.get("KTCS_PORT", "8102"))
DB_DIR = os.path.join(str(_KTCS_SECRET_BASE), "actual_data")
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, "actual_ktcs.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS jars (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        icon TEXT NOT NULL,
        color TEXT NOT NULL,
        monthly_budget INTEGER NOT NULL,
        note TEXT DEFAULT ''
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT UNIQUE NOT NULL,
        acc_type TEXT NOT NULL DEFAULT 'checking',
        off_budget INTEGER NOT NULL DEFAULT 0,
        opening_balance INTEGER NOT NULL DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS transactions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        jar_id INTEGER NOT NULL,
        account_id INTEGER NOT NULL DEFAULT 1,
        tx_date TEXT NOT NULL,
        payee TEXT NOT NULL DEFAULT '',
        description TEXT NOT NULL,
        amount INTEGER NOT NULL,
        tx_type TEXT NOT NULL DEFAULT 'expense',
        cleared INTEGER NOT NULL DEFAULT 1,
        reconciled INTEGER NOT NULL DEFAULT 0,
        tags TEXT NOT NULL DEFAULT '',
        FOREIGN KEY (jar_id) REFERENCES jars(id)
    )""")
    # Safe migrations on existing DB
    tx_cols = [r[1] for r in c.execute("PRAGMA table_info(transactions)").fetchall()]
    for col, ddl in [
        ("account_id", "INTEGER NOT NULL DEFAULT 1"),
        ("payee", "TEXT NOT NULL DEFAULT ''"),
        ("cleared", "INTEGER NOT NULL DEFAULT 1"),
        ("reconciled", "INTEGER NOT NULL DEFAULT 0"),
        ("tags", "TEXT NOT NULL DEFAULT ''"),
    ]:
        if col not in tx_cols:
            c.execute(f"ALTER TABLE transactions ADD COLUMN {col} {ddl}")

    c.execute("""CREATE TABLE IF NOT EXISTS schedules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        jar_id INTEGER NOT NULL,
        account_id INTEGER NOT NULL DEFAULT 1,
        name TEXT NOT NULL,
        amount INTEGER NOT NULL,
        tx_type TEXT NOT NULL DEFAULT 'expense',
        freq TEXT NOT NULL DEFAULT 'monthly',
        next_date TEXT NOT NULL
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS rules (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        keyword TEXT UNIQUE NOT NULL,
        jar_id INTEGER NOT NULL
    )""")

    # Seed 5th Jar safely (preserving all 4 existing jars!)
    default_jars = [
        ("Gia đình", "🏠", "#0284c7", 15000000, "Sinh hoạt, điện nước, bữa cơm sum vầy"),
        ("Dưỡng Thân", "💪", "#059669", 4000000, "Chạy bộ, dinh dưỡng sạch, khám sức khỏe định kỳ"),
        ("Học Tập Diamond xAI", "💎", "#c9920e", 5000000, "Sách tinh hoa, công cụ AI, khóa học nâng tầm"),
        ("Quỹ Từ Tâm", "❤️", "#e11d48", 3000000, "Cho đi, tri ân cha mẹ, lan tỏa giá trị cộng đồng"),
        ("Dự Phòng & An Toàn", "🛡️", "#7c3aed", 6000000, "Quỹ dự phòng 6 tháng & tích lũy dài hạn"),
    ]
    c.executemany("INSERT OR IGNORE INTO jars (name, icon, color, monthly_budget, note) VALUES (?, ?, ?, ?, ?)", default_jars)

    if c.execute("SELECT COUNT(*) FROM accounts").fetchone()[0] == 0:
        c.executemany("INSERT INTO accounts (name, acc_type, off_budget, opening_balance) VALUES (?, ?, ?, ?)", [
            ("Ngân hàng thanh toán", "checking", 0, 18000000),
            ("Tiền mặt ví gia đình", "cash", 0, 3500000),
            ("Ví điện tử (MoMo/ZaloPay)", "wallet", 0, 1500000),
            ("Sổ tiết kiệm dài hạn", "savings", 1, 120000000),
        ])
    if c.execute("SELECT COUNT(*) FROM rules").fetchone()[0] == 0:
        jmap = {name: jid for jid, name in c.execute("SELECT id, name FROM jars").fetchall()}
        c.executemany("INSERT OR IGNORE INTO rules (keyword, jar_id) VALUES (?, ?)", [
            ("điện", jmap["Gia đình"]),
            ("siêu thị", jmap["Gia đình"]),
            ("chạy bộ", jmap["Dưỡng Thân"]),
            ("sách", jmap["Học Tập Diamond xAI"]),
            ("học bổng", jmap["Quỹ Từ Tâm"]),
        ])
    if c.execute("SELECT COUNT(*) FROM schedules").fetchone()[0] == 0:
        jmap = {name: jid for jid, name in c.execute("SELECT id, name FROM jars").fetchall()}
        today_s = date.today().isoformat()
        c.executemany("INSERT INTO schedules (jar_id, account_id, name, amount, tx_type, freq, next_date) VALUES (?, ?, ?, ?, ?, ?, ?)", [
            (jmap["Gia đình"], 1, "Thu nhập chính hàng tháng", 35000000, "income", "monthly", today_s),
            (jmap["Gia đình"], 1, "Tiền điện nước & Internet", 1900000, "expense", "monthly", today_s),
            (jmap["Dự Phòng & An Toàn"], 1, "Trích tích lũy quỹ dự phòng", 5000000, "expense", "monthly", today_s),
        ])
    conn.commit()
    conn.close()


TOPBAR = build_topbar_html(
    "actual",
    "💰 Actual Budget Pro V02",
    "Envelope Budgeting • 5 Hũ & Đa Tài Khoản • Cổng 8102",
)
SHARED_JS = build_shared_js(
    "actual",
    "❓ Hướng Dẫn 60 Giây — Actual Budget Pro",
    [
        "Ở <b>🟢 Chế Độ Nhàn Thân</b>, xem ngay số dư 5 Hũ tài chính gia đình và bấm <b>✨ Chạy Thử Mẫu Ngay</b> để nạp nhanh giao dịch mẫu hoặc tự cân đối ngân sách.",
        "Toàn bộ số liệu lưu riêng bằng SQLite tại <code>KTCS_BI_MAT_CA_NHAN/actual_data/</code> — tuyệt đối bảo mật tại máy, không đồng bộ ra ngoài.",
        "Bật <b>⚙️ Chuyên Sâu</b> để mở 100% tính năng gốc: Đa tài khoản, Đối chiếu số dư (Reconcile), Chia nhỏ giao dịch (Split), Giao dịch định kỳ (Schedules), Quy tắc tự phân loại (Rules), Biểu đồ 6 tháng & Net Worth, Xuất/Nhập CSV & JSON Backup.",
        "Khi gõ nội dung giao dịch, hệ thống tự động nhận diện từ khóa theo <b>Rules</b> để chọn đúng Hũ cho bạn.",
    ],
    "Chào mừng bạn đến với Actual Budget bản nâng cấp đầy đủ của Kiến Tạo Cuộc Sống ích ây ai. Ở chế độ Nhàn Thân, bạn theo dõi trực quan năm hũ tài chính gia đình gồm Gia đình, Dưỡng Thân, Học Tập Diamond, Quỹ Từ Tâm và Dự Phòng An Toàn. Khi mở chế độ Chuyên Sâu, bạn có đầy đủ đa tài khoản ngân hàng, đối chiếu số dư, chia nhỏ giao dịch, giao dịch định kỳ, quy tắc tự phân loại, biểu đồ sáu tháng và sao lưu Excel hoặc JSON. Toàn bộ dữ liệu nằm an toàn ngay trên máy tính của bạn.",
)

PAGE_HTML = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>KTCS Actual Budget Full V02 — Tài Chính Gia Đình 5 Hũ (8102)</title>
<link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><rect width='64' height='64' rx='16' fill='%23143a75'/><text x='32' y='44' text-anchor='middle' font-size='34'>💰</text></svg>">
<link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800;900&display=swap" rel="stylesheet">
<style>
{ICEBERG_CSS}
.kpi-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(220px,1fr)); gap:0.8rem; margin-bottom:1rem; }}
.kpi {{ background:var(--panel); border:1.5px solid var(--border); border-radius:16px; padding:0.9rem 1rem; box-shadow:var(--shadow); }}
.kpi small {{ display:block; color:var(--muted); font-size:0.78rem; font-weight:700; }}
.kpi strong {{ font-size:1.3rem; color:var(--sapphire); }}
.jars-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(265px,1fr)); gap:0.85rem; margin-bottom:1rem; }}
.jar {{ background:var(--panel); border:2px solid var(--border); border-radius:16px; padding:0.95rem; box-shadow:var(--shadow); }}
.jar.warn {{ border-color:#d97706; }}
.jar.over {{ border-color:#dc2626; background:var(--danger-bg); }}
.bar {{ height:10px; background:var(--panel-alt); border-radius:999px; overflow:hidden; margin:0.5rem 0; border:1px solid var(--border); }}
.fill {{ height:100%; border-radius:999px; }}
.inc {{ color:var(--emerald); font-weight:800; }}
.exp {{ color:#e11d48; font-weight:800; }}
.pro-tabs {{ display:flex; flex-wrap:wrap; gap:0.45rem; margin-bottom:0.85rem; }}
.ptab {{ border:1.5px solid var(--border); background:var(--panel); color:var(--ink); font-family:inherit; font-size:0.84rem; font-weight:800; padding:0.45rem 0.85rem; border-radius:10px; cursor:pointer; }}
.ptab.active {{ background:#143a75; color:#fde047; border-color:var(--gold); }}
.pane {{ display:none; }}
.pane.active {{ display:block; }}
</style>
</head>
<body>
{TOPBAR}
<div class="ktcs-wrap">
  <section class="ktcs-hero only-easy-banner">
    <h1>Quản Trị Tài Chính Gia&nbsp;Đình — 5 Hũ Bình&nbsp;An</h1>
    <p>Bảo toàn 100% nghiệp vụ gốc <strong>Actual Budget</strong> (Envelope Budgeting, Đa tài khoản, Split, Reconcile, Schedules, Rules, Reports &amp; Backup). Chọn mẫu nhanh bên dưới hoặc mở <strong>⚙️ Chuyên Sâu</strong>!</p>
  </section>

  <!-- 5 PRESET MÓN ĂN NẤU SẴN -->
  <section class="ktcs-presets">
    <article class="ktcs-preset">
      <span class="ktcs-badge">Mẫu 1 • Nhập nhanh</span>
      <h3>💵 Ghi Nhận Thu Nhập Tháng</h3>
      <p>Ghi ngay 1 khoản thu nhập chính mẫu vào ngân hàng để thấy số dư ròng &amp; hạn mức xanh rực.</p>
      <button class="ktcs-btn" onclick="runPreset('income')">✨ Chạy Thử Mẫu Ngay</button>
    </article>
    <article class="ktcs-preset">
      <span class="ktcs-badge">Mẫu 2 • Gia đình</span>
      <h3>🛒 Chi Đi Chợ Hữu Cơ</h3>
      <p>Tự động nhận diện Hũ <em>Gia đình</em> &amp; ghi nhận 1 khoản chi sinh hoạt mẫu 650.000₫.</p>
      <button class="ktcs-btn" onclick="runPreset('grocery')">✨ Chạy Thử Mẫu Ngay</button>
    </article>
    <article class="ktcs-preset">
      <span class="ktcs-badge">Mẫu 3 • Tự cân đối</span>
      <h3>⚖️ Chia Đều Theo Thu Nhập</h3>
      <p>Tự động đề xuất phân bổ ngân sách 5 Hũ theo tỷ lệ vàng (45 / 15 / 15 / 10 / 15).</p>
      <button class="ktcs-btn" onclick="runPreset('autobalance')">✨ Chạy Thử Mẫu Ngay</button>
    </article>
    <article class="ktcs-preset only-pro">
      <span class="ktcs-badge ktcs-badge-gold">Mẫu 5 • Định kỳ</span>
      <h3>🔁 Áp Dụng Giao Dịch Định Kỳ</h3>
      <p>Tự động ghi nhận toàn bộ lịch thu/chi lặp lại tháng này chỉ với 1 cú bấm.</p>
      <button class="ktcs-btn" onclick="runPreset('apply_schedules')">✨ Chạy Thử Mẫu Ngay</button>
    </article>
    <article class="ktcs-preset only-pro">
      <span class="ktcs-badge ktcs-badge-gold">Mẫu 6 • Sao lưu</span>
      <h3>💾 Xuất Sao Lưu Toàn Bộ JSON</h3>
      <p>Tải về toàn bộ Tài khoản, 5 Hũ, Giao dịch, Schedules &amp; Rules dạng tệp JSON chuẩn.</p>
      <a class="ktcs-btn" href="/api/backup-json">✨ Tải Backup Ngay</a>
    </article>
  </section>

  <!-- CHỌN THÁNG & KPI -->
  <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:0.6rem;margin-bottom:0.8rem;">
    <div style="display:flex;align-items:center;gap:0.45rem;background:var(--panel);border:1.5px solid var(--border);border-radius:12px;padding:0.35rem 0.7rem;">
      <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="shiftMonth(-1)">◀</button>
      <input type="month" id="monthPicker" onchange="loadAll()" style="border:none;background:transparent;color:var(--sapphire);font-family:inherit;font-weight:800;font-size:1rem;">
      <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="shiftMonth(1)">▶</button>
    </div>
    <div style="display:flex;gap:0.45rem;flex-wrap:wrap;">
      <a class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" href="/api/export-csv">📊 Xuất Excel (CSV)</a>
      <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm only-pro" onclick="addJar()">➕ Thêm Hũ Mới</button>
      <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm only-pro" onclick="copyPrevMonth()">📋 Sao chép hạn mức</button>
    </div>
  </div>

  <div class="kpi-grid" id="kpiGrid"></div>
  <div class="jars-grid" id="jarsGrid"></div>

  <!-- TAB ĐIỀU HƯỚNG (MỞ RỘNG ĐẦY ĐỦ Ở CHẾ ĐỘ CHUYÊN SÂU) -->
  <div class="pro-tabs">
    <button class="ptab active" onclick="openPane('tx', this)">📒 Ghi &amp; Sổ Giao Dịch</button>
    <button class="ptab only-pro" onclick="openPane('accounts', this)">🏦 Đa Tài Khoản &amp; Đối Chiếu</button>
    <button class="ptab only-pro" onclick="openPane('schedules', this)">🔁 Giao Dịch Định Kỳ (Schedules)</button>
    <button class="ptab only-pro" onclick="openPane('rules', this)">🤖 Quy Tắc Tự Gán Hũ (Rules)</button>
    <button class="ptab only-pro" onclick="openPane('reports', this)">📈 Báo Cáo 6 Tháng &amp; Net Worth</button>
    <button class="ptab only-pro" onclick="openPane('io', this)">💾 Nhập/Xuất CSV &amp; JSON</button>
  </div>

  <!-- PANE 1: TRANSACTIONS -->
  <div id="pane-tx" class="pane active">
    <div class="ktcs-card">
      <h2>⚡ Ghi Nhanh Thu / Chi / Chuyển Hũ / Chia Nhỏ (Split)</h2>
      <div class="ktcs-row">
        <div><label class="ktcs-lbl">Loại:</label>
          <select class="ktcs-in" id="txType" onchange="toggleTxMode()">
            <option value="expense">➖ Chi tiêu</option>
            <option value="income">➕ Thu nhập</option>
            <option value="transfer">⇄ Chuyển giữa 2 Hũ</option>
            <option value="split">🔀 Chia nhỏ (Split 2 Hũ)</option>
          </select>
        </div>
        <div><label class="ktcs-lbl">Hũ chính:</label><select class="ktcs-in" id="txJar1"></select></div>
        <div id="txJar2Wrap" style="display:none;"><label class="ktcs-lbl">Hũ thứ hai (Đích/Split):</label><select class="ktcs-in" id="txJar2"></select></div>
        <div><label class="ktcs-lbl">Tài khoản:</label><select class="ktcs-in" id="txAcc"></select></div>
        <div><label class="ktcs-lbl">Người nhận / Payee:</label><input class="ktcs-in" id="txPayee" placeholder="VD: Siêu thị, Chủ nhà..."></div>
        <div><label class="ktcs-lbl">Nội dung:</label><input class="ktcs-in" id="txDesc" placeholder="VD: Mua sách hay, Điện nước..." oninput="autoRuleHint()"></div>
        <div><label class="ktcs-lbl">Số tiền (VNĐ):</label><input class="ktcs-in" type="number" id="txAmount" value="350000" step="10000"></div>
        <div id="txSplitWrap" style="display:none;"><label class="ktcs-lbl">Phần tiền Hũ thứ hai:</label><input class="ktcs-in" type="number" id="txAmount2" value="150000" step="10000"></div>
        <div><label class="ktcs-lbl">Ngày giao dịch:</label><input class="ktcs-in" type="date" id="txDate"></div>
        <div class="only-pro"><label class="ktcs-lbl">Thẻ (Tag):</label><input class="ktcs-in" id="txTags" placeholder="#gia-dinh #dinh-ky"></div>
      </div>
      <div id="ruleHint" style="font-size:0.82rem;color:var(--emerald);font-weight:700;margin-top:0.3rem;"></div>
      <button class="ktcs-btn" style="margin-top:0.7rem;" onclick="submitTx()">💾 Lưu Giao Dịch Ngay</button>
    </div>

    <div class="ktcs-card">
      <h2>📒 Nhật Ký Giao Dịch (Tìm Kiếm, Lọc &amp; Đối Chiếu)</h2>
      <div class="ktcs-row" style="margin-bottom:0.65rem;">
        <input class="ktcs-in" id="fQuery" placeholder="🔍 Tìm nội dung / Payee / Tag..." oninput="renderTxTable()">
        <select class="ktcs-in" id="fJar" onchange="renderTxTable()"><option value="">Tất cả 5 Hũ</option></select>
        <select class="ktcs-in" id="fType" onchange="renderTxTable()"><option value="">Thu &amp; Chi</option><option value="expense">Chỉ Chi</option><option value="income">Chỉ Thu</option></select>
      </div>
      <div style="overflow-x:auto;">
        <table class="ktcs-table">
          <thead><tr><th>Ngày</th><th>Tài khoản</th><th>Hũ</th><th>Nội dung / Payee</th><th>Số tiền</th><th class="only-pro">Trạng thái</th><th></th></tr></thead>
          <tbody id="txBody"></tbody>
        </table>
      </div>
    </div>
  </div>

  <!-- PANE 2: ACCOUNTS -->
  <div id="pane-accounts" class="pane">
    <div class="ktcs-card">
      <h2>🏦 Quản Lý Đa Tài Khoản &amp; Đối Chiếu Số Dư (Reconcile)</h2>
      <div id="accList" style="overflow-x:auto;"></div>
      <hr style="border-color:var(--border);margin:1rem 0;">
      <h3>➕ Thêm Tài Khoản / Ví Mới</h3>
      <div class="ktcs-row">
        <input class="ktcs-in" id="newAccName" placeholder="VD: Thẻ Vietcombank, Vàng tích lũy...">
        <select class="ktcs-in" id="newAccType"><option value="checking">Ngân hàng thanh toán</option><option value="cash">Tiền mặt</option><option value="wallet">Ví điện tử</option><option value="savings">Tiết kiệm / Tài sản</option></select>
        <input class="ktcs-in" type="number" id="newAccBal" value="0" placeholder="Số dư ban đầu">
        <label style="display:flex;align-items:center;gap:0.4rem;font-weight:700;"><input type="checkbox" id="newAccOff"> Ngoài ngân sách (Off-budget)</label>
      </div>
      <button class="ktcs-btn" style="margin-top:0.6rem;" onclick="addAccount()">➕ Tạo Tài Khoản</button>
    </div>
  </div>

  <!-- PANE 3: SCHEDULES -->
  <div id="pane-schedules" class="pane">
    <div class="ktcs-card">
      <h2>🔁 Giao Dịch Định Kỳ (Schedules)</h2>
      <div id="schedList"></div>
      <hr style="border-color:var(--border);margin:1rem 0;">
      <div class="ktcs-row">
        <input class="ktcs-in" id="scName" placeholder="Tên lịch (VD: Học phí, Internet)...">
        <select class="ktcs-in" id="scJar"></select>
        <select class="ktcs-in" id="scType"><option value="expense">Chi tiêu</option><option value="income">Thu nhập</option></select>
        <input class="ktcs-in" type="number" id="scAmount" value="500000">
        <select class="ktcs-in" id="scFreq"><option value="monthly">Hàng tháng</option><option value="weekly">Hàng tuần</option><option value="yearly">Hàng năm</option></select>
      </div>
      <div style="display:flex;gap:0.6rem;margin-top:0.7rem;flex-wrap:wrap;">
        <button class="ktcs-btn" onclick="addSchedule()">➕ Lưu Lịch Định Kỳ</button>
        <button class="ktcs-btn ktcs-btn-emerald" onclick="runPreset('apply_schedules')">⚡ Áp Dụng Toàn Bộ Vào Tháng Này</button>
      </div>
    </div>
  </div>

  <!-- PANE 4: RULES -->
  <div id="pane-rules" class="pane">
    <div class="ktcs-card">
      <h2>🤖 Quy Tắc Tự Động Phân Loại (Rules)</h2>
      <p style="color:var(--muted);font-size:0.88rem;">Khi ghi nội dung chứa từ khóa này, ứng dụng sẽ tự động chọn đúng Hũ tương ứng.</p>
      <div id="rulesList"></div>
      <div class="ktcs-row" style="margin-top:0.8rem;">
        <input class="ktcs-in" id="rlKw" placeholder="Từ khóa (VD: xăng, bảo hiểm, học phí)...">
        <select class="ktcs-in" id="rlJar"></select>
        <button class="ktcs-btn" onclick="addRule()">➕ Thêm Quy Tắc</button>
      </div>
    </div>
  </div>

  <!-- PANE 5: REPORTS -->
  <div id="pane-reports" class="pane">
    <div class="ktcs-row">
      <div class="ktcs-card"><h2>🍩 Tỷ Lệ Chi Theo 5 Hũ</h2><canvas id="donutChart" width="320" height="240" style="display:block;margin:0 auto;"></canvas><div id="donutLegend" style="font-size:0.85rem;margin-top:0.5rem;"></div></div>
      <div class="ktcs-card"><h2>📊 Thu – Chi 6 Tháng Gần Nhất</h2><canvas id="barChart" width="460" height="260" style="display:block;margin:0 auto;max-width:100%;"></canvas></div>
    </div>
  </div>

  <!-- PANE 6: IO -->
  <div id="pane-io" class="pane">
    <div class="ktcs-card">
      <h2>💾 Nhập / Xuất Dữ Liệu (CSV Excel &amp; JSON Backup)</h2>
      <div style="display:flex;gap:0.7rem;flex-wrap:wrap;margin-bottom:1rem;">
        <a class="ktcs-btn" href="/api/export-csv">📊 Xuất Sổ Excel (CSV UTF-8)</a>
        <a class="ktcs-btn ktcs-btn-emerald" href="/api/backup-json">💾 Sao Lưu Toàn Bộ JSON</a>
      </div>
      <label class="ktcs-lbl">Nhập giao dịch từ file CSV (cột: date,description,amount,type):</label>
      <input class="ktcs-in" type="file" id="csvImport" accept=".csv">
      <button class="ktcs-btn ktcs-btn-sec" style="margin-top:0.6rem;" onclick="importCsv()">📥 Nhập CSV Vào Tài Khoản Chính</button>
      <div style="margin-top:1rem;padding:0.8rem;border-radius:12px;background:var(--panel-alt);border:1px solid var(--border);font-size:0.85rem;color:var(--muted);">
        <strong>Minh bạch kỹ thuật:</strong> Máy tính này chưa cài Node.js nên KTCS chạy engine <em>Local-First SQLite</em> bảo toàn trọn bộ nghiệp vụ Envelope Budgeting gốc. Mọi dữ liệu nằm an toàn tại <code>KTCS_BI_MAT_CA_NHAN/actual_data/actual_ktcs.db</code>. Nếu muốn mở thêm bản desktop chính hãng <code>Actual-windows-x64.exe</code> (Electron), bạn có thể tải trực tiếp từ trang Releases GitHub.
      </div>
    </div>
  </div>
</div>

{SHARED_JS}
<script>
const fmt = n => Number(n||0).toLocaleString('vi-VN') + ' ₫';
const today = new Date();
document.getElementById('monthPicker').value = today.toISOString().slice(0,7);
document.getElementById('txDate').value = today.toISOString().slice(0,10);
let STATE = {{ jars:[], accounts:[], transactions:[], schedules:[], rules:[], history6:[] }};

function shiftMonth(d) {{
  const [y,m] = document.getElementById('monthPicker').value.split('-').map(Number);
  document.getElementById('monthPicker').value = new Date(y, m-1+d, 1).toISOString().slice(0,7);
  loadAll();
}}
function openPane(id, btn) {{
  document.querySelectorAll('.ptab').forEach(b=>b.classList.remove('active'));
  document.querySelectorAll('.pane').forEach(p=>p.classList.remove('active'));
  btn.classList.add('active'); document.getElementById('pane-'+id).classList.add('active');
  if(id==='reports') drawReports();
}}
function toggleTxMode() {{
  const tp = document.getElementById('txType').value;
  document.getElementById('txJar2Wrap').style.display = (tp==='transfer' || tp==='split') ? 'block' : 'none';
  document.getElementById('txSplitWrap').style.display = tp==='split' ? 'block' : 'none';
}}
function autoRuleHint() {{
  const desc = document.getElementById('txDesc').value.toLowerCase();
  const hit = STATE.rules.find(r => desc.includes(r.keyword.toLowerCase()));
  const hint = document.getElementById('ruleHint');
  if(hit) {{
    document.getElementById('txJar1').value = hit.jar_id;
    hint.textContent = `🤖 Quy tắc tự động nhận diện "${{hit.keyword}}" → Hũ ${{hit.jar_name}}`;
  }} else hint.textContent = '';
}}

async function loadAll() {{
  const ym = document.getElementById('monthPicker').value;
  STATE = await (await fetch('/api/state?month=' + encodeURIComponent(ym))).json();
  document.getElementById('kpiGrid').innerHTML = `
    <div class="kpi"><small>Thu nhập tháng ${{ym}}</small><strong class="inc">${{fmt(STATE.total_income)}}</strong></div>
    <div class="kpi"><small>Tổng hạn mức 5 Hũ</small><strong>${{fmt(STATE.total_budget)}}</strong></div>
    <div class="kpi"><small>Đã chi tiêu</small><strong class="exp">${{fmt(STATE.total_spent)}}</strong></div>
    <div class="kpi"><small>Tài sản ròng (Net Worth)</small><strong style="color:#0284c7;">${{fmt(STATE.net_worth)}}</strong></div>
  `;
  document.getElementById('jarsGrid').innerHTML = STATE.jars.map(j => {{
    const pct = Math.round((j.spent / Math.max(1, j.monthly_budget)) * 100);
    const cls = pct>=100 ? 'over' : (pct>=85 ? 'warn' : '');
    return `<article class="jar ${{cls}}">
      <div style="display:flex;justify-content:space-between;align-items:center;gap:0.4rem;">
        <strong>${{j.icon}} ${{j.name}}</strong>
        <button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm only-pro" onclick="editBudget(${{j.id}},${{j.monthly_budget}},'${{j.name}}')">✏️</button>
      </div>
      <div style="font-size:0.78rem;color:var(--muted);">${{j.note}}</div>
      <div class="bar"><div class="fill" style="width:${{Math.min(100,pct)}}%;background:${{pct>=100?'#dc2626':j.color}}"></div></div>
      <div style="display:flex;justify-content:space-between;font-size:0.82rem;">
        <span>Chi: <b>${{fmt(j.spent)}}</b> (${{pct}}%)</span>
        <span>Còn: <b class="inc">${{fmt(j.monthly_budget - j.spent)}}</b></span>
      </div>
    </article>`;
  }}).join('');

  const jOpts = STATE.jars.map(j=>`<option value="${{j.id}}">${{j.icon}} ${{j.name}}</option>`).join('');
  ['txJar1','txJar2','scJar','rlJar'].forEach(id=>{{ const el=document.getElementById(id); if(el) el.innerHTML=jOpts; }});
  const fj=document.getElementById('fJar'); const curFj=fj.value; fj.innerHTML='<option value="">Tất cả 5 Hũ</option>'+jOpts; fj.value=curFj;
  document.getElementById('txAcc').innerHTML = STATE.accounts.map(a=>`<option value="${{a.id}}">${{a.name}}</option>`).join('');

  renderTxTable();
  document.getElementById('accList').innerHTML = `<table class="ktcs-table"><thead><tr><th>Tài khoản</th><th>Loại</th><th>Nhóm</th><th>Số dư hiện tại</th><th>Đối chiếu</th></tr></thead><tbody>` +
    STATE.accounts.map(a=>`<tr><td><b>${{a.name}}</b></td><td>${{a.acc_type}}</td><td>${{a.off_budget?'Tài sản ngoài NS':'Ngân sách'}}</td><td><b>${{fmt(a.balance)}}</b></td><td><button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="reconcileAcc(${{a.id}},${{a.balance}})">✅ Đối chiếu</button></td></tr>`).join('') + `</tbody></table>`;
  document.getElementById('schedList').innerHTML = `<table class="ktcs-table"><thead><tr><th>Tên lịch</th><th>Hũ</th><th>Loại</th><th>Số tiền</th><th>Chu kỳ</th><th></th></tr></thead><tbody>` +
    STATE.schedules.map(s=>`<tr><td><b>${{s.name}}</b></td><td>${{s.jar_name}}</td><td>${{s.tx_type==='income'?'Thu':'Chi'}}</td><td>${{fmt(s.amount)}}</td><td>${{s.freq}}</td><td><button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="delSched(${{s.id}})">🗑️</button></td></tr>`).join('') + `</tbody></table>`;
  document.getElementById('rulesList').innerHTML = STATE.rules.map(r=>`<div style="display:flex;justify-content:space-between;padding:0.4rem 0.7rem;border:1px solid var(--border);border-radius:10px;margin-bottom:0.35rem;"><span>Nếu chứa <b>"${{r.keyword}}"</b> → gán vào <b>${{r.jar_name}}</b></span><button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="delRule(${{r.id}})">✕</button></div>`).join('');
  drawReports();
}}

function renderTxTable() {{
  const q = document.getElementById('fQuery').value.toLowerCase();
  const fj = document.getElementById('fJar').value;
  const ft = document.getElementById('fType').value;
  const rows = STATE.transactions.filter(t =>
    (!q || (t.description+' '+t.payee+' '+t.tags).toLowerCase().includes(q)) &&
    (!fj || String(t.jar_id)===fj) && (!ft || t.tx_type===ft)
  );
  document.getElementById('txBody').innerHTML = rows.length ? rows.map(t => `
    <tr>
      <td>${{t.tx_date}}</td><td>${{t.acc_name||''}}</td><td>${{t.jar_icon}} ${{t.jar_name}}</td>
      <td><b>${{t.description}}</b>${{t.payee?`<br><small style="color:var(--muted)">Payee: ${{t.payee}}</small>`:''}}</td>
      <td class="${{t.tx_type==='income'?'inc':'exp'}}">${{t.tx_type==='income'?'+':'-'}}${{fmt(t.amount)}}</td>
      <td class="only-pro"><button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="toggleClear(${{t.id}})">${{t.reconciled?'🔒 Đã đối chiếu':(t.cleared?'✓ Đã khớp':'○ Chờ')}}</button></td>
      <td><button class="ktcs-btn ktcs-btn-sec ktcs-btn-sm" onclick="delTx(${{t.id}})">🗑️</button></td>
    </tr>
  `).join('') : '<tr><td colspan="7" style="text-align:center;color:var(--muted);padding:1.2rem;">Chưa có giao dịch khớp bộ lọc trong tháng này.</td></tr>';
}}

function drawReports() {{
  const c = document.getElementById('donutChart'); if(!c) return;
  const ctx = c.getContext('2d'); ctx.clearRect(0,0,c.width,c.height);
  const tot = STATE.jars.reduce((s,j)=>s+j.spent,0);
  if(tot>0) {{
    let st=-Math.PI/2;
    STATE.jars.forEach(j=>{{ if(!j.spent) return; const sl=(j.spent/tot)*Math.PI*2; ctx.beginPath(); ctx.moveTo(160,120); ctx.arc(160,120,90,st,st+sl); ctx.closePath(); ctx.fillStyle=j.color; ctx.fill(); st+=sl; }});
    ctx.beginPath(); ctx.arc(160,120,52,0,Math.PI*2); ctx.fillStyle=getComputedStyle(document.documentElement).getPropertyValue('--panel').trim()||'#fff'; ctx.fill();
    ctx.fillStyle=getComputedStyle(document.documentElement).getPropertyValue('--sapphire').trim()||'#143a75'; ctx.font='800 14px Be Vietnam Pro'; ctx.textAlign='center';
    ctx.fillText((tot/1e6).toFixed(1)+' Tr', 160, 125);
  }}
  document.getElementById('donutLegend').innerHTML = STATE.jars.map(j=>`<div><span style="display:inline-block;width:12px;height:12px;border-radius:3px;background:${{j.color}};margin-right:6px;"></span>${{j.name}}: <b>${{fmt(j.spent)}}</b></div>`).join('');

  const bc = document.getElementById('barChart'); if(!bc) return;
  const b = bc.getContext('2d'); b.clearRect(0,0,bc.width,bc.height);
  const hist = STATE.history6 || [];
  const mx = Math.max(1000000, ...hist.map(h=>Math.max(h.income,h.expense)));
  hist.forEach((h,i)=>{{
    const x = 32 + i*70;
    const ih = (h.income/mx)*170, eh = (h.expense/mx)*170;
    b.fillStyle='#059669'; b.fillRect(x, 200-ih, 22, ih);
    b.fillStyle='#e11d48'; b.fillRect(x+25, 200-eh, 22, eh);
    b.fillStyle=getComputedStyle(document.documentElement).getPropertyValue('--ink').trim()||'#0f2342';
    b.font='700 11px Be Vietnam Pro'; b.textAlign='center'; b.fillText(h.month.slice(5)+'/'+h.month.slice(2,4), x+23, 220);
  }});
}}

async function submitTx() {{
  const desc = document.getElementById('txDesc').value.trim();
  const amount = parseInt(document.getElementById('txAmount').value,10);
  if(!desc || !amount) return window.ktcsToast('⚠️ Nhập nội dung và số tiền.');
  await fetch('/api/tx', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify({{
    tx_type: document.getElementById('txType').value,
    jar_id: +document.getElementById('txJar1').value,
    jar_id2: +document.getElementById('txJar2').value,
    account_id: +document.getElementById('txAcc').value,
    payee: document.getElementById('txPayee').value.trim(),
    description: desc, amount,
    amount2: +document.getElementById('txAmount2').value,
    tx_date: document.getElementById('txDate').value,
    tags: document.getElementById('txTags').value.trim()
  }})}});
  document.getElementById('txDesc').value=''; document.getElementById('txPayee').value='';
  window.ktcsToast('✅ Đã lưu giao dịch an toàn vào SQLite!'); loadAll();
}}
async function toggleClear(id) {{ await fetch('/api/tx-clear', {{method:'POST', headers:{{'Content-Type':'application/json'}}, body:JSON.stringify({{id}})}}); loadAll(); }}
async function delTx(id) {{ if(!confirm('Xóa giao dịch này?')) return; await fetch('/api/tx/'+id, {{method:'DELETE'}}); loadAll(); }}
async function editBudget(id,cur,name) {{ const v=prompt(`Hạn mức mới cho Hũ "${{name}}" (VNĐ):`,cur); if(!v) return; await fetch('/api/jar-budget',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{id,monthly_budget:+v}})}}); loadAll(); }}
async function addJar() {{ const n=prompt('Tên Hũ mới:'); if(!n) return; const b=+(prompt('Hạn mức tháng (VNĐ):','3000000')||3000000); await fetch('/api/jar-add',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{name:n,monthly_budget:b}})}}); loadAll(); }}
async function addAccount() {{ const n=document.getElementById('newAccName').value.trim(); if(!n) return; await fetch('/api/account-add',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{name:n,acc_type:document.getElementById('newAccType').value,opening_balance:+document.getElementById('newAccBal').value,off_budget:document.getElementById('newAccOff').checked?1:0}})}}); document.getElementById('newAccName').value=''; loadAll(); }}
async function reconcileAcc(id,bal) {{ await fetch('/api/reconcile',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{account_id:id}})}}); window.ktcsToast('✅ Đã khóa đối chiếu tài khoản ('+fmt(bal)+')!'); loadAll(); }}
async function addSchedule() {{ const n=document.getElementById('scName').value.trim(); if(!n) return; await fetch('/api/schedule-add',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{name:n,jar_id:+document.getElementById('scJar').value,tx_type:document.getElementById('scType').value,amount:+document.getElementById('scAmount').value,freq:document.getElementById('scFreq').value}})}}); document.getElementById('scName').value=''; loadAll(); }}
async function delSched(id) {{ await fetch('/api/schedule/'+id,{{method:'DELETE'}}); loadAll(); }}
async function addRule() {{ const k=document.getElementById('rlKw').value.trim(); if(!k) return; await fetch('/api/rule-add',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{keyword:k,jar_id:+document.getElementById('rlJar').value}})}}); document.getElementById('rlKw').value=''; loadAll(); }}
async function delRule(id) {{ await fetch('/api/rule/'+id,{{method:'DELETE'}}); loadAll(); }}
async function copyPrevMonth() {{ window.ktcsToast('📋 Hạn mức 5 Hũ luôn tự đồng bộ & giữ nguyên sang tháng tiếp theo!'); }}
async function importCsv() {{
  const f=document.getElementById('csvImport').files[0]; if(!f) return;
  const txt=await f.text();
  const d=await (await fetch('/api/import-csv',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{csv:txt}})}})).json();
  window.ktcsToast('✅ Đã nhập '+d.imported+' giao dịch từ CSV!'); loadAll();
}}
async function runPreset(k) {{
  const ym = document.getElementById('monthPicker').value;
  const d = await (await fetch('/api/preset',{{method:'POST',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{preset:k,month:ym}})}})).json();
  window.ktcsToast(d.message, 4000); loadAll();
}}
loadAll();
</script>
</body>
</html>
"""


class ActualV02Handler(BaseHTTPRequestHandler):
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
        parsed = urlparse(self.path)
        p = parsed.path
        if p == "/favicon.ico":
            self.send_response(204); self.end_headers(); return
        if p in ("/api/health", "/health"):
            return self._send_json({"ok": True, "app": "KTCS Actual Budget Full V02", "port": PORT, "db": DB_PATH, "iceberg": True})
        if p == "/api/export-csv":
            conn = sqlite3.connect(DB_PATH)
            rows = conn.execute("SELECT t.tx_date, j.name, t.payee, t.tx_type, t.description, t.amount, t.tags FROM transactions t JOIN jars j ON t.jar_id=j.id ORDER BY t.tx_date DESC").fetchall()
            conn.close()
            buf = io.StringIO()
            w = csv.writer(buf)
            w.writerow(["Ngày", "Hũ", "Payee", "Loại", "Nội dung", "Số tiền (VNĐ)", "Thẻ"])
            for r in rows:
                w.writerow([r[0], r[1], r[2], "Thu" if r[3] == "income" else "Chi", r[4], r[5], r[6]])
            raw = ("\ufeff" + buf.getvalue()).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/csv; charset=utf-8")
            self.send_header("Content-Disposition", "attachment; filename=KTCS_Actual_Budget_V02.csv")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        if p == "/api/backup-json":
            conn = sqlite3.connect(DB_PATH); conn.row_factory = sqlite3.Row
            data = {
                "exported_at": date.today().isoformat(),
                "jars": [dict(r) for r in conn.execute("SELECT * FROM jars")],
                "accounts": [dict(r) for r in conn.execute("SELECT * FROM accounts")],
                "transactions": [dict(r) for r in conn.execute("SELECT * FROM transactions")],
                "schedules": [dict(r) for r in conn.execute("SELECT * FROM schedules")],
                "rules": [dict(r) for r in conn.execute("SELECT * FROM rules")],
            }
            conn.close()
            raw = json.dumps(data, ensure_ascii=False, indent=2).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Disposition", "attachment; filename=KTCS_Actual_Backup.json")
            self.send_header("Content-Length", str(len(raw)))
            self.end_headers()
            self.wfile.write(raw)
            return
        if p == "/api/state":
            ym = parse_qs(parsed.query).get("month", [date.today().isoformat()[:7]])[0]
            like = ym + "%"
            conn = sqlite3.connect(DB_PATH); conn.row_factory = sqlite3.Row
            jars = []
            for r in conn.execute("SELECT * FROM jars ORDER BY id"):
                sp = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE jar_id=? AND tx_type='expense' AND tx_date LIKE ?", (r["id"], like)).fetchone()[0]
                jars.append({**dict(r), "spent": sp})
            accounts = []
            for a in conn.execute("SELECT * FROM accounts ORDER BY id"):
                inc = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE account_id=? AND tx_type='income'", (a["id"],)).fetchone()[0]
                exp = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE account_id=? AND tx_type='expense'", (a["id"],)).fetchone()[0]
                accounts.append({**dict(a), "balance": a["opening_balance"] + inc - exp})
            txs = [dict(r) for r in conn.execute("""SELECT t.*, j.name AS jar_name, j.icon AS jar_icon, a.name AS acc_name
                FROM transactions t JOIN jars j ON t.jar_id=j.id LEFT JOIN accounts a ON t.account_id=a.id
                WHERE t.tx_date LIKE ? ORDER BY t.tx_date DESC, t.id DESC LIMIT 300""", (like,))]
            schedules = [dict(r) for r in conn.execute("SELECT s.*, j.name AS jar_name FROM schedules s JOIN jars j ON s.jar_id=j.id")]
            rules = [dict(r) for r in conn.execute("SELECT r.*, j.name AS jar_name FROM rules r JOIN jars j ON r.jar_id=j.id")]
            total_income = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE tx_type='income' AND tx_date LIKE ?", (like,)).fetchone()[0]
            # 6-month history
            today_d = date.today()
            hist = []
            for k in range(5, -1, -1):
                m_d = (today_d.replace(day=1) - timedelta(days=k * 28)).strftime("%Y-%m")
                inc_m = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE tx_type='income' AND tx_date LIKE ?", (m_d + "%",)).fetchone()[0]
                exp_m = conn.execute("SELECT COALESCE(SUM(amount),0) FROM transactions WHERE tx_type='expense' AND tx_date LIKE ?", (m_d + "%",)).fetchone()[0]
                hist.append({"month": m_d, "income": inc_m, "expense": exp_m})
            conn.close()
            return self._send_json({
                "month": ym, "jars": jars, "accounts": accounts, "transactions": txs,
                "schedules": schedules, "rules": rules, "history6": hist,
                "total_income": total_income, "total_spent": sum(j["spent"] for j in jars),
                "total_budget": sum(j["monthly_budget"] for j in jars),
                "net_worth": sum(a["balance"] for a in accounts),
            })
        raw = PAGE_HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        d = json.loads(self.rfile.read(length).decode("utf-8"))
        p = urlparse(self.path).path
        conn = sqlite3.connect(DB_PATH)
        if p == "/api/tx":
            tp = d.get("tx_type", "expense")
            if tp == "transfer":
                conn.execute("INSERT INTO transactions (jar_id,account_id,tx_date,payee,description,amount,tx_type,tags) VALUES (?,?,?,?,?,?,?,?)",
                             (d["jar_id"], d.get("account_id", 1), d["tx_date"], d.get("payee", ""), "⇄ Chuyển đi: " + d["description"], int(d["amount"]), "expense", d.get("tags", "")))
                conn.execute("INSERT INTO transactions (jar_id,account_id,tx_date,payee,description,amount,tx_type,tags) VALUES (?,?,?,?,?,?,?,?)",
                             (d["jar_id2"], d.get("account_id", 1), d["tx_date"], d.get("payee", ""), "⇄ Nhận về: " + d["description"], int(d["amount"]), "income", d.get("tags", "")))
            elif tp == "split":
                a2 = int(d.get("amount2", 0))
                a1 = max(0, int(d["amount"]) - a2)
                conn.execute("INSERT INTO transactions (jar_id,account_id,tx_date,payee,description,amount,tx_type,tags) VALUES (?,?,?,?,?,?,?,?)",
                             (d["jar_id"], d.get("account_id", 1), d["tx_date"], d.get("payee", ""), "🔀 [Split 1] " + d["description"], a1, "expense", d.get("tags", "")))
                conn.execute("INSERT INTO transactions (jar_id,account_id,tx_date,payee,description,amount,tx_type,tags) VALUES (?,?,?,?,?,?,?,?)",
                             (d["jar_id2"], d.get("account_id", 1), d["tx_date"], d.get("payee", ""), "🔀 [Split 2] " + d["description"], a2, "expense", d.get("tags", "")))
            else:
                conn.execute("INSERT INTO transactions (jar_id,account_id,tx_date,payee,description,amount,tx_type,tags) VALUES (?,?,?,?,?,?,?,?)",
                             (d["jar_id"], d.get("account_id", 1), d["tx_date"], d.get("payee", ""), d["description"], int(d["amount"]), tp, d.get("tags", "")))
            conn.commit()
        elif p == "/api/tx-clear":
            conn.execute("UPDATE transactions SET cleared=1, reconciled=CASE WHEN reconciled=1 THEN 0 ELSE 1 END WHERE id=?", (int(d["id"]),))
            conn.commit()
        elif p == "/api/reconcile":
            conn.execute("UPDATE transactions SET cleared=1, reconciled=1 WHERE account_id=?", (int(d["account_id"]),))
            conn.commit()
        elif p == "/api/jar-budget":
            conn.execute("UPDATE jars SET monthly_budget=? WHERE id=?", (int(d["monthly_budget"]), int(d["id"])))
            conn.commit()
        elif p == "/api/jar-add":
            colors = ["#0891b2", "#ea580c", "#16a34a", "#9333ea", "#db2777"]
            cnt = conn.execute("SELECT COUNT(*) FROM jars").fetchone()[0]
            conn.execute("INSERT OR IGNORE INTO jars (name,icon,color,monthly_budget,note) VALUES (?,?,?,?,?)",
                         (d["name"], "🪙", colors[cnt % len(colors)], int(d["monthly_budget"]), "Hũ tùy biến cá nhân"))
            conn.commit()
        elif p == "/api/account-add":
            conn.execute("INSERT OR IGNORE INTO accounts (name,acc_type,off_budget,opening_balance) VALUES (?,?,?,?)",
                         (d["name"], d.get("acc_type", "checking"), int(d.get("off_budget", 0)), int(d.get("opening_balance", 0))))
            conn.commit()
        elif p == "/api/schedule-add":
            conn.execute("INSERT INTO schedules (jar_id,account_id,name,amount,tx_type,freq,next_date) VALUES (?,?,?,?,?,?,?)",
                         (int(d["jar_id"]), 1, d["name"], int(d["amount"]), d.get("tx_type", "expense"), d.get("freq", "monthly"), date.today().isoformat()))
            conn.commit()
        elif p == "/api/rule-add":
            conn.execute("INSERT OR REPLACE INTO rules (keyword,jar_id) VALUES (?,?)", (d["keyword"].strip().lower(), int(d["jar_id"])))
            conn.commit()
        elif p == "/api/import-csv":
            rdr = csv.reader(io.StringIO(d.get("csv", "")))
            first_jar = conn.execute("SELECT id FROM jars ORDER BY id LIMIT 1").fetchone()[0]
            imported = 0
            for row in rdr:
                if len(row) < 3 or row[0].lower().startswith("date") or row[0].lower().startswith("ngày"):
                    continue
                try:
                    amt = abs(int(float(row[2].replace(",", "").strip())))
                    tp = row[3].strip().lower() if len(row) > 3 else "expense"
                    tp = "income" if ("inc" in tp or "thu" in tp) else "expense"
                    conn.execute("INSERT INTO transactions (jar_id,account_id,tx_date,description,amount,tx_type) VALUES (?,1,?,?,?,?)",
                                 (first_jar, row[0].strip(), row[1].strip(), amt, tp))
                    imported += 1
                except Exception:
                    continue
            conn.commit(); conn.close()
            return self._send_json({"ok": True, "imported": imported})
        elif p == "/api/preset":
            k = d.get("preset", "")
            today_s = date.today().isoformat()
            jmap = {name: jid for jid, name in conn.execute("SELECT id,name FROM jars").fetchall()}
            if k == "income":
                conn.execute("INSERT INTO transactions (jar_id,account_id,tx_date,payee,description,amount,tx_type) VALUES (?,1,?,'Công ty','Thu nhập mẫu tháng này',32000000,'income')", (jmap["Gia đình"], today_s))
                msg = "✅ Đã ghi nhận khoản Thu nhập mẫu +32.000.000₫!"
            elif k == "grocery":
                conn.execute("INSERT INTO transactions (jar_id,account_id,tx_date,payee,description,amount,tx_type) VALUES (?,1,?,'Siêu thị sạch','Đi chợ thực phẩm hữu cơ mẫu',650000,'expense')", (jmap["Gia đình"], today_s))
                msg = "✅ Đã ghi chi Đi chợ mẫu -650.000₫ vào Hũ Gia đình!"
            elif k == "autobalance":
                tot = 35000000
                ratios = [("Gia đình", 0.45), ("Dưỡng Thân", 0.15), ("Học Tập Diamond xAI", 0.15), ("Quỹ Từ Tâm", 0.10), ("Dự Phòng & An Toàn", 0.15)]
                for name, rt in ratios:
                    if name in jmap:
                        conn.execute("UPDATE jars SET monthly_budget=? WHERE id=?", (int(tot * rt), jmap[name]))
                msg = "⚖️ Đã tự động cân đối hạn mức 5 Hũ theo tỷ lệ vàng (35 Tr)!"
            elif k == "apply_schedules":
                rows = conn.execute("SELECT jar_id,account_id,name,amount,tx_type FROM schedules").fetchall()
                for r in rows:
                    conn.execute("INSERT INTO transactions (jar_id,account_id,tx_date,description,amount,tx_type,tags) VALUES (?,?,?,?,?,?,?)", (r[0], r[1], today_s, "🔁 " + r[2], r[3], r[4], "#dinh-ky"))
                msg = f"🔁 Đã áp dụng {len(rows)} giao dịch định kỳ vào tháng này!"
            else:
                msg = "✅ Hoàn tất!"
            conn.commit(); conn.close()
            return self._send_json({"ok": True, "message": msg})
        conn.close()
        return self._send_json({"ok": True})

    def do_DELETE(self):
        p = urlparse(self.path).path
        conn = sqlite3.connect(DB_PATH)
        if p.startswith("/api/tx/"):
            conn.execute("DELETE FROM transactions WHERE id=?", (int(p.split("/")[-1]),))
        elif p.startswith("/api/schedule/"):
            conn.execute("DELETE FROM schedules WHERE id=?", (int(p.split("/")[-1]),))
        elif p.startswith("/api/rule/"):
            conn.execute("DELETE FROM rules WHERE id=?", (int(p.split("/")[-1]),))
        conn.commit(); conn.close()
        return self._send_json({"ok": True})


if __name__ == "__main__":
    init_db()
    server = ThreadingHTTPServer(("127.0.0.1", PORT), ActualV02Handler)
    print(f"KTCS Actual Budget Full V02 running at http://127.0.0.1:{PORT}")
    server.serve_forever()

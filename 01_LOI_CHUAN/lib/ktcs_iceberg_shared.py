# -*- coding: utf-8 -*-
"""
ktcs_iceberg_shared.py
Bo khung dung chung Kien Truc Tang Bang Troi 2 Che Do (Nhan Than <-> Chuyen Sau)
cho ca 6 Ung Dung Ma Nguon Mo & Hub 8100 (Tuan Tu Te — KTCSxAI / Diamond xAI 2027).
- Font Be Vietnam Pro, co chu toi thieu 18px, nut A- / A+
- Nut Huong Dan 60 Giay kem giong doc tieng Viet (vi-VN)
- Nut Khoi Phuc Mac Dinh
- Phim dung khan cap Ctrl + Shift + Q
- Che do Sang Diu Ngoc Trai (mac dinh sang mat cho tuoi 38-58) <-> Sapphire Dem
"""

from __future__ import annotations

import json

ICEBERG_CSS = r"""
:root {
  --ktcs-fs: 18px;
  --bg: #f1f5fb;
  --bg-grad: radial-gradient(circle at top right, #e2ecfb 0%, #f5f8fd 55%, #eef2f8 100%);
  --panel: #ffffff;
  --panel-alt: #f8fafd;
  --ink: #0f2342;
  --muted: #425875;
  --sapphire: #143a75;
  --gold: #c9920e;
  --gold-bg: #fef3c7;
  --gold-btn: linear-gradient(135deg, #f5c542, #e0a80e);
  --emerald: #047857;
  --emerald-bg: #d1fae5;
  --danger: #b91c1c;
  --danger-bg: #fee2e2;
  --border: #cbd8ea;
  --shadow: 0 8px 26px rgba(15, 35, 66, 0.08);
  --input-bg: #f8fafd;
}
html[data-ktcs-theme="dark"] {
  --bg: #081326;
  --bg-grad: radial-gradient(circle at top right, #163363 0%, #09162e 60%, #060e1f 100%);
  --panel: #102344;
  --panel-alt: #152e58;
  --ink: #f8fafc;
  --muted: #cbd5e1;
  --sapphire: #93c5fd;
  --gold: #f5c542;
  --gold-bg: rgba(245, 197, 66, 0.16);
  --emerald: #34d399;
  --emerald-bg: rgba(16, 185, 129, 0.18);
  --danger: #fca5a5;
  --danger-bg: rgba(239, 68, 68, 0.2);
  --border: rgba(245, 197, 66, 0.28);
  --shadow: 0 12px 30px rgba(0, 0, 0, 0.35);
  --input-bg: #0a1730;
}
* { box-sizing: border-box; }
html { font-size: var(--ktcs-fs); }
body {
  margin: 0;
  font-family: 'Be Vietnam Pro', system-ui, -apple-system, 'Segoe UI', Roboto, sans-serif;
  background: var(--bg-grad);
  background-color: var(--bg);
  color: var(--ink);
  font-size: 1rem;
  line-height: 1.55;
  min-height: 100vh;
}
.ktcs-topbar {
  position: sticky;
  top: 0;
  z-index: 900;
  background: var(--panel);
  border-bottom: 2px solid var(--border);
  box-shadow: var(--shadow);
  padding: 0.6rem 1rem;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.65rem;
}
.ktcs-brand {
  display: flex;
  align-items: center;
  gap: 0.55rem;
  font-size: 1.12rem;
  font-weight: 800;
  color: var(--sapphire);
  text-wrap: balance;
}
.ktcs-brand small {
  display: block;
  font-size: 0.72rem;
  font-weight: 600;
  color: var(--muted);
}
.ktcs-mode-switch {
  display: inline-flex;
  background: var(--panel-alt);
  border: 2px solid var(--border);
  border-radius: 999px;
  padding: 3px;
  gap: 3px;
}
.ktcs-mode-btn {
  border: none;
  background: transparent;
  color: var(--muted);
  font-family: inherit;
  font-size: 0.85rem;
  font-weight: 800;
  padding: 0.36rem 0.85rem;
  border-radius: 999px;
  cursor: pointer;
  transition: all .18s;
  white-space: nowrap;
}
.ktcs-mode-btn.active-easy {
  background: var(--emerald);
  color: #ffffff;
  box-shadow: 0 3px 10px rgba(4, 120, 87, 0.3);
}
.ktcs-mode-btn.active-pro {
  background: #143a75;
  color: #fde047;
  box-shadow: 0 3px 10px rgba(20, 58, 117, 0.35);
}
.ktcs-tools {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.38rem;
}
.ktcs-tbtn {
  border: 1.5px solid var(--border);
  background: var(--panel-alt);
  color: var(--ink);
  font-family: inherit;
  font-size: 0.8rem;
  font-weight: 700;
  padding: 0.35rem 0.65rem;
  border-radius: 10px;
  cursor: pointer;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  white-space: nowrap;
  transition: all .15s;
}
.ktcs-tbtn:hover { border-color: var(--gold); background: var(--gold-bg); }
.ktcs-tbtn-danger { border-color: rgba(185,28,28,0.45); background: var(--danger-bg); color: var(--danger); }
.ktcs-tbtn-danger:hover { background: #dc2626; color: #fff; border-color: #dc2626; }

/* Mode visibility hooks */
body[data-ktcs-mode="easy"] .only-pro { display: none !important; }
body[data-ktcs-mode="pro"] .only-easy-banner { display: none !important; }

.ktcs-wrap { max-width: 1420px; margin: 0 auto; padding: 1.1rem 1.1rem 3rem; }
.ktcs-hero {
  background: var(--panel);
  border: 2px solid var(--border);
  border-radius: 20px;
  padding: 1.2rem 1.4rem;
  margin-bottom: 1.1rem;
  box-shadow: var(--shadow);
  text-align: center;
}
.ktcs-hero h1 {
  margin: 0 0 0.4rem;
  font-size: 1.65rem;
  font-weight: 900;
  color: var(--sapphire);
  text-wrap: balance;
  line-height: 1.25;
}
.ktcs-hero p {
  margin: 0 auto;
  max-width: 68ch;
  color: var(--muted);
  font-size: 0.95rem;
  text-wrap: balance;
}
.ktcs-presets {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(260px, 1fr));
  gap: 0.85rem;
  margin: 0.9rem 0 1.2rem;
}
.ktcs-preset {
  background: var(--panel);
  border: 2px solid var(--border);
  border-radius: 16px;
  padding: 1rem;
  box-shadow: var(--shadow);
  display: flex;
  flex-direction: column;
  gap: 0.55rem;
  transition: transform .15s, border-color .15s;
}
.ktcs-preset:hover { transform: translateY(-2px); border-color: var(--gold); }
.ktcs-preset h3 { margin: 0; font-size: 1rem; font-weight: 800; color: var(--sapphire); text-wrap: balance; }
.ktcs-preset p { margin: 0; font-size: 0.85rem; color: var(--muted); flex: 1; }
.ktcs-badge {
  display: inline-block;
  align-self: flex-start;
  padding: 0.18rem 0.6rem;
  border-radius: 999px;
  font-size: 0.72rem;
  font-weight: 800;
  background: var(--emerald-bg);
  color: var(--emerald);
}
.ktcs-badge-gold { background: var(--gold-bg); color: var(--gold); }

.ktcs-btn {
  background: var(--gold-btn);
  color: #0b1b36;
  border: none;
  border-radius: 11px;
  padding: 0.58rem 1rem;
  font-family: inherit;
  font-size: 0.92rem;
  font-weight: 800;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 0.35rem;
  text-decoration: none;
  transition: filter .15s, transform .12s;
}
.ktcs-btn:hover { filter: brightness(1.05); transform: translateY(-1px); }
.ktcs-btn-sec {
  background: var(--panel-alt);
  color: var(--ink);
  border: 1.5px solid var(--border);
}
.ktcs-btn-emerald { background: var(--emerald); color: #fff; }
.ktcs-btn-sm { padding: 0.35rem 0.7rem; font-size: 0.8rem; border-radius: 8px; }

.ktcs-card {
  background: var(--panel);
  border: 1.5px solid var(--border);
  border-radius: 18px;
  padding: 1.15rem 1.25rem;
  box-shadow: var(--shadow);
  margin-bottom: 1rem;
}
.ktcs-card h2 {
  margin: 0 0 0.5rem;
  font-size: 1.2rem;
  font-weight: 800;
  color: var(--sapphire);
  text-wrap: balance;
}
label.ktcs-lbl {
  display: block;
  font-size: 0.85rem;
  font-weight: 700;
  color: var(--sapphire);
  margin: 0.55rem 0 0.25rem;
}
input.ktcs-in, select.ktcs-in, textarea.ktcs-in {
  width: 100%;
  padding: 0.55rem 0.75rem;
  border-radius: 10px;
  border: 1.5px solid var(--border);
  background: var(--input-bg);
  color: var(--ink);
  font-family: inherit;
  font-size: 0.92rem;
}
.ktcs-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 0.8rem;
}
.ktcs-status {
  margin-top: 0.8rem;
  padding: 0.7rem 0.95rem;
  border-radius: 12px;
  background: var(--emerald-bg);
  color: var(--emerald);
  border: 1.5px solid rgba(4,120,87,0.35);
  font-weight: 700;
  display: none;
}
.ktcs-status.err { background: var(--danger-bg); color: var(--danger); border-color: rgba(185,28,28,0.45); }

/* Guide Modal & Toast */
.ktcs-modal-bg {
  position: fixed;
  inset: 0;
  background: rgba(8, 19, 38, 0.68);
  display: none;
  align-items: center;
  justify-content: center;
  z-index: 9990;
  padding: 1rem;
}
.ktcs-modal {
  background: var(--panel);
  color: var(--ink);
  border: 2.5px solid var(--gold);
  border-radius: 20px;
  padding: 1.35rem 1.5rem;
  width: min(680px, 95vw);
  max-height: 88vh;
  overflow-y: auto;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
}
.ktcs-modal h2 { margin: 0 0 0.6rem; color: var(--sapphire); font-size: 1.25rem; }
.ktcs-modal ol { padding-left: 1.3rem; margin: 0.5rem 0 1rem; }
.ktcs-modal li { margin-bottom: 0.45rem; font-size: 0.95rem; }
.ktcs-toast {
  position: fixed;
  bottom: 1rem;
  right: 1rem;
  background: #0f2342;
  color: #fde68a;
  border: 2px solid #f5c542;
  padding: 0.65rem 1rem;
  border-radius: 12px;
  font-size: 0.9rem;
  font-weight: 700;
  box-shadow: 0 12px 30px rgba(0,0,0,0.42);
  display: none;
  z-index: 9999;
}
.ktcs-table { width: 100%; border-collapse: collapse; font-size: 0.88rem; }
.ktcs-table th, .ktcs-table td {
  padding: 0.55rem 0.5rem;
  border-bottom: 1px solid var(--border);
  text-align: left;
  vertical-align: top;
}
.ktcs-table th { color: var(--sapphire); font-weight: 800; background: var(--panel-alt); }
"""

def build_topbar_html(app_key: str, title: str, subtitle: str, show_hub_link: bool = True) -> str:
    hub_link = (
        '<a class="ktcs-tbtn" href="http://127.0.0.1:8100/KTCS_Hub_6_Ung_Dung.html" title="Quay về Trung tâm điều khiển KTCS Hub">🏠 Hub</a>'
        if show_hub_link
        else ""
    )
    return f"""
<div class="ktcs-topbar" data-app="{app_key}">
  <div class="ktcs-brand">
    <span>{title}<small>{subtitle}</small></span>
  </div>
  <div class="ktcs-mode-switch" role="group" aria-label="Chuyển chế độ Tảng Băng Trôi">
    <button class="ktcs-mode-btn active-easy" id="ktcsModeEasy" onclick="ktcsSetMode('easy')" title="Chế độ đơn giản, sáng mắt với 5 mẫu nấu sẵn">🟢 Nhàn Thân</button>
    <button class="ktcs-mode-btn" id="ktcsModePro" onclick="ktcsSetMode('pro')" title="Mở 100% tính năng và thông số nâng cao của bản GitHub gốc">⚙️ Chuyên Sâu</button>
  </div>
  <div class="ktcs-tools">
    <button class="ktcs-tbtn" onclick="ktcsAdjustFont(-1)" title="Thu nhỏ cỡ chữ (tối thiểu 18px)">A-</button>
    <button class="ktcs-tbtn" onclick="ktcsAdjustFont(1)" title="Phóng to cỡ chữ cho dễ đọc">A+</button>
    <button class="ktcs-tbtn" onclick="ktcsToggleTheme()" id="ktcsThemeBtn" title="Đổi giao diện Sáng Dịu / Sapphire Đêm">🌙 Tối</button>
    <button class="ktcs-tbtn" onclick="ktcsOpenGuide()" title="Mở hướng dẫn nhanh 60 giây kèm giọng đọc tiếng Việt">❓ Hướng Dẫn 60s</button>
    <button class="ktcs-tbtn" onclick="ktcsResetDefaults()" title="Khôi phục cỡ chữ, giao diện và chế độ mặc định">↩️ Mặc Định</button>
    {hub_link}
    <button class="ktcs-tbtn ktcs-tbtn-danger" onclick="ktcsEmergencyStop()" title="Phím tắt dừng khẩn cấp toàn hệ thống: Ctrl + Shift + Q">🛑 Dừng (Ctrl+Shift+Q)</button>
  </div>
</div>
<div class="ktcs-modal-bg" id="ktcsGuideModal" onclick="if(event.target===this) ktcsCloseGuide()">
  <div class="ktcs-modal">
    <h2 id="ktcsGuideTitle">❓ Hướng Dẫn Nhanh 60 Giây</h2>
    <div id="ktcsGuideBody"></div>
    <div style="display:flex;flex-wrap:wrap;gap:0.5rem;margin-top:0.9rem;">
      <button class="ktcs-btn ktcs-btn-emerald" onclick="ktcsSpeakGuide()">🔊 Nghe Giọng Đọc Tiếng Việt</button>
      <button class="ktcs-btn ktcs-btn-sec" onclick="ktcsStopSpeak()">⏹ Dừng Đọc</button>
      <button class="ktcs-btn ktcs-btn-sec" style="margin-left:auto;" onclick="ktcsCloseGuide()">Đóng</button>
    </div>
  </div>
</div>
<div class="ktcs-toast" id="ktcsToast"></div>
"""


def build_shared_js(app_key: str, guide_title: str, guide_steps: list[str], guide_speech: str, default_mode: str = "easy") -> str:
    cfg = json.dumps({
        "appKey": app_key,
        "guideTitle": guide_title,
        "guideSteps": guide_steps,
        "guideSpeech": guide_speech,
        "defaultMode": default_mode,
    }, ensure_ascii=False)
    return f"""
<script>
(function(){{
  const CFG = {cfg};
  const LS_MODE = 'ktcs_mode_' + CFG.appKey;
  const LS_FS = 'ktcs_fs_' + CFG.appKey;
  const LS_THEME = 'ktcs_theme_global';

  window.ktcsToast = function(msg, ms=3400){{
    const el = document.getElementById('ktcsToast');
    if(!el) return;
    el.textContent = msg;
    el.style.display = 'block';
    clearTimeout(window.__ktcsTT);
    window.__ktcsTT = setTimeout(() => el.style.display = 'none', ms);
  }};

  window.ktcsSetMode = function(mode){{
    document.body.setAttribute('data-ktcs-mode', mode);
    localStorage.setItem(LS_MODE, mode);
    const bE = document.getElementById('ktcsModeEasy');
    const bP = document.getElementById('ktcsModePro');
    if(bE && bP){{
      bE.className = 'ktcs-mode-btn' + (mode==='easy' ? ' active-easy' : '');
      bP.className = 'ktcs-mode-btn' + (mode==='pro' ? ' active-pro' : '');
    }}
    if(typeof window.onKtcsModeChange === 'function') window.onKtcsModeChange(mode);
    window.ktcsToast(mode==='easy' ? '🟢 Đã bật Chế Độ Nhàn Thân (gọn sáng, sẵn mẫu).' : '⚙️ Đã mở Chế Độ Chuyên Sâu (100% tính năng gốc!).', 2200);
  }};

  window.ktcsAdjustFont = function(delta){{
    let fs = parseInt(localStorage.getItem(LS_FS) || '18', 10);
    fs = Math.max(18, Math.min(28, fs + delta * 2));
    document.documentElement.style.setProperty('--ktcs-fs', fs + 'px');
    localStorage.setItem(LS_FS, String(fs));
    window.ktcsToast('🔠 Cỡ chữ hiện tại: ' + fs + 'px (tối thiểu 18px).', 1800);
  }};

  window.ktcsToggleTheme = function(){{
    const cur = document.documentElement.getAttribute('data-ktcs-theme') || 'light';
    const next = cur === 'dark' ? 'light' : 'dark';
    document.documentElement.setAttribute('data-ktcs-theme', next);
    localStorage.setItem(LS_THEME, next);
    const btn = document.getElementById('ktcsThemeBtn');
    if(btn) btn.textContent = next === 'dark' ? '☀️ Sáng' : '🌙 Tối';
    if(typeof window.onKtcsThemeChange === 'function') window.onKtcsThemeChange(next);
  }};

  window.ktcsOpenGuide = function(){{
    document.getElementById('ktcsGuideTitle').textContent = CFG.guideTitle;
    document.getElementById('ktcsGuideBody').innerHTML = '<ol>' + CFG.guideSteps.map(s => '<li>' + s + '</li>').join('') + '</ol>';
    document.getElementById('ktcsGuideModal').style.display = 'flex';
  }};
  window.ktcsCloseGuide = function(){{
    document.getElementById('ktcsGuideModal').style.display = 'none';
    window.ktcsStopSpeak();
  }};
  window.ktcsSpeakGuide = function(){{
    if(!('speechSynthesis' in window)) return window.ktcsToast('Trình duyệt chưa hỗ trợ đọc giọng nói.');
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(CFG.guideSpeech);
    u.lang = 'vi-VN'; u.rate = 0.96;
    const voices = window.speechSynthesis.getVoices();
    const vi = voices.find(v => (v.lang||'').toLowerCase().startsWith('vi'));
    if(vi) u.voice = vi;
    window.speechSynthesis.speak(u);
    window.ktcsToast('🔊 Đang đọc hướng dẫn tiếng Việt...');
  }};
  window.ktcsStopSpeak = function(){{
    if('speechSynthesis' in window) window.speechSynthesis.cancel();
  }};

  window.ktcsResetDefaults = function(){{
    if(!confirm('Khôi phục cài đặt giao diện mặc định (Chế độ Nhàn Thân, cỡ chữ 18px, Sáng dịu)? Dữ liệu cá nhân của bạn được giữ an toàn 100%.')) return;
    localStorage.removeItem(LS_MODE);
    localStorage.removeItem(LS_FS);
    localStorage.setItem(LS_THEME, 'light');
    document.documentElement.style.setProperty('--ktcs-fs', '18px');
    document.documentElement.setAttribute('data-ktcs-theme', 'light');
    const btn = document.getElementById('ktcsThemeBtn');
    if(btn) btn.textContent = '🌙 Tối';
    window.ktcsSetMode(CFG.defaultMode);
    if(typeof window.onKtcsReset === 'function') window.onKtcsReset();
    window.ktcsToast('↩️ Đã khôi phục mặc định an toàn!');
  }};

  window.ktcsEmergencyStop = async function(){{
    if(!confirm('🛑 DỪNG KHẨN CẤP (Ctrl + Shift + Q): Dừng an toàn toàn bộ 6 ứng dụng KTCS?')) return;
    window.ktcsToast('🛑 Đang dừng an toàn toàn bộ hệ thống...');
    try {{
      await fetch('http://127.0.0.1:8100/api/emergency-stop', {{ method: 'POST' }});
    }} catch(e) {{
      try {{ await fetch('/api/emergency-stop', {{ method: 'POST' }}); }} catch(e2) {{}}
    }}
  }};

  window.addEventListener('keydown', function(e){{
    if(e.ctrlKey && e.shiftKey && (e.key === 'Q' || e.key === 'q')){{
      e.preventDefault();
      window.ktcsEmergencyStop();
    }}
  }});

  // Apply persisted prefs on load
  const initFs = Math.max(18, parseInt(localStorage.getItem(LS_FS) || '18', 10));
  document.documentElement.style.setProperty('--ktcs-fs', initFs + 'px');
  const initTheme = localStorage.getItem(LS_THEME) || 'light';
  document.documentElement.setAttribute('data-ktcs-theme', initTheme);
  const tbtn = document.getElementById('ktcsThemeBtn');
  if(tbtn) tbtn.textContent = initTheme === 'dark' ? '☀️ Sáng' : '🌙 Tối';
  const initMode = localStorage.getItem(LS_MODE) || CFG.defaultMode;
  document.body.setAttribute('data-ktcs-mode', initMode);
  const bE = document.getElementById('ktcsModeEasy');
  const bP = document.getElementById('ktcsModePro');
  if(bE && bP){{
    bE.className = 'ktcs-mode-btn' + (initMode==='easy' ? ' active-easy' : '');
    bP.className = 'ktcs-mode-btn' + (initMode==='pro' ? ' active-pro' : '');
  }}
}})();
</script>
"""

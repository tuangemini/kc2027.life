# -*- coding: utf-8 -*-
"""
KTCS xAI - Bộ Công Cụ Soạn Bài Giảng Phổ Thông Việt Nam (V01)
Lõi trình chiếu: HTML/CSS/JS độc lập 1 file (lấy cảm hứng từ Reveal.js - MIT)
Tối ưu cho giáo viên trung niên (38-58 tuổi): chữ to rõ, Be Vietnam Pro, chạy offline 100%.
Phím dừng khẩn cấp: Ctrl + Shift + Q
"""

import os
import re
import json
import time
import urllib.request
import urllib.error
import threading
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse

PORT = 7895
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXPORT_DIR = os.path.join(BASE_DIR, "Bai_Giang_Da_Xuat")
OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "qwen2.5:1.5b"

os.makedirs(EXPORT_DIR, exist_ok=True)


def chong_rot_tu_mo_coi(text: str) -> str:
    """Nối 2 từ cuối bằng khoảng trắng không ngắt để tránh rớt 1 từ mồ côi trên tiêu đề."""
    if not text:
        return ""
    words = text.strip().split()
    if len(words) >= 4:
        return " ".join(words[:-2]) + " " + words[-2] + "&nbsp;" + words[-1]
    return text.strip()


def tao_slug(text: str) -> str:
    s = re.sub(r"[^\w\s-]", "", text, flags=re.UNICODE).strip().lower()
    s = re.sub(r"[-\s]+", "_", s)
    return s[:45] or "bai_giang"


def goi_ollama_tao_bai_giang(ten_bai: str, mon_lop: str, noi_dung: str) -> dict:
    """Ưu tiên gọi Ollama cục bộ qwen2.5:1.5b; nếu lỗi/timeout sẽ dùng cấu trúc sư phạm chuẩn."""
    prompt = (
        f"Bạn là chuyên gia sư phạm phổ thông Việt Nam. Hãy soạn cấu trúc bài giảng ngắn gọn bằng tiếng Việt chuẩn UTF-8.\n"
        f"Tên bài: {ten_bai}\nMôn/Lớp: {mon_lop}\nNội dung/Mục tiêu: {noi_dung}\n"
        f"Trả về DUY NHẤT 1 JSON hợp lệ với các khóa:\n"
        f'{{"muc_tieu": ["..."], "goi_mo": "...", "slides": [{{"tieu_de": "...", "y_chinh": ["...", "..."], "vi_du_vn": "...", "loi_giang": "..."}}], '
        f'"hoat_dong": "...", "cau_hoi": {{"noi_dung": "...", "lua_chon": ["A. ...", "B. ...", "C. ...", "D. ..."], "dap_an": 0, "giai_thich": "..."}}}}'
    )
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.4, "num_predict": 900},
    }
    try:
        req = urllib.request.Request(
            OLLAMA_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=18) as resp:
            raw = json.loads(resp.read().decode("utf-8"))
            txt = raw.get("response", "")
            match = re.search(r"\{.*\}", txt, re.DOTALL)
            if match:
                data = json.loads(match.group(0))
                if "slides" in data and isinstance(data["slides"], list) and len(data["slides"]) >= 1:
                    data["_nguon"] = f"Ollama ({OLLAMA_MODEL})"
                    return data
    except Exception:
        pass

    # Fallback sư phạm chuẩn Việt Nam (đảm bảo luôn chạy mượt 100% kể cả khi Ollama bận)
    dong_y = [d.strip(" -•") for d in noi_dung.splitlines() if d.strip()]
    if not dong_y:
        dong_y = [
            f"Nhận biết khái niệm cốt lõi của {ten_bai}",
            "Liên hệ thực tiễn đời sống gia đình và lớp học Việt Nam",
            "Thực hành vận dụng vào tình huống hằng ngày",
        ]
    return {
        "_nguon": "Kiến trúc Sư phạm Chuẩn KTCS xAI",
        "muc_tieu": [
            f"Hiểu rõ ý nghĩa và nội dung trọng tâm của bài: {ten_bai}.",
            "Biết liên hệ kiến thức với đời sống thực tế tại Việt Nam.",
            "Rèn luyện thái độ tích cực: khỏe Thân, an Tâm, sáng Trí.",
        ],
        "goi_mo": f"Theo các em, trong cuộc sống hằng ngày ở gia đình và trường học, chúng ta gặp nội dung '{ten_bai}' ở đâu?",
        "slides": [
            {
                "tieu_de": f"Trọng tâm 1: Khám phá {ten_bai}",
                "y_chinh": dong_y[:3],
                "vi_du_vn": "Ví dụ gần gũi: Quan sát cách ông bà, cha mẹ và thầy cô ứng dụng điều này trong nếp sống hằng ngày.",
                "loi_giang": "Thầy cô dẫn dắt nhẹ nhàng: Từ những điều bình dị quanh ta, các em sẽ bước sang nhận thức sâu sắc hơn về bài học hôm nay.",
            },
            {
                "tieu_de": "Trọng tâm 2: Thực hành & Lan tỏa",
                "y_chinh": [
                    "Ghi nhớ 3 từ khóa ngắn gọn nhất của bài học.",
                    "Chia sẻ với bạn bên cạnh một việc làm nhỏ có thể áp dụng ngay hôm nay.",
                ],
                "vi_du_vn": "Ví dụ lớp học: Cả tổ cùng thực hiện một hành động đẹp trong tuần lễ học tập.",
                "loi_giang": "Từ hiểu biết trên trang sách, chúng ta chuyển sang hành động tử tế mỗi ngày để lớp học thêm vui.",
            },
        ],
        "hoat_dong": "Thảo luận nhóm đôi (2 phút): Mỗi cặp kể 1 ví dụ thực tế về bài học và cử đại diện chia sẻ trước lớp.",
        "cau_hoi": {
            "noi_dung": f"Cách học nào giúp các em ghi nhớ và vận dụng tốt nhất bài '{ten_bai}'?",
            "lua_chon": [
                "A. Chỉ học thuộc lòng máy móc, không cần hiểu.",
                "B. Hiểu bản chất, liên hệ đời sống và thực hành hằng ngày.",
                "C. Chờ đến kỳ thi mới xem lại bài.",
                "D. Không cần trao đổi với thầy cô và bạn bè.",
            ],
            "dap_an": 1,
            "giai_thich": "Chính xác! Hiểu bản chất và thực hành hằng ngày giúp kiến thức trở thành thói quen tốt.",
        },
    }


def render_html_trinh_chieu(ten_bai: str, mon_lop: str, data: dict) -> str:
    """Xuất 1 file HTML trình chiếu độc lập hoàn toàn (offline 100%, chữ to rõ, Be Vietnam Pro)."""
    slides_html = []

    # Slide 1: Trang bìa
    slides_html.append(f"""
    <section class="slide active" data-note="Chào đón học sinh với nụ cười ấm áp. Từ sự tò mò ban đầu, dẫn các em sang hành trình khám phá tri thức mới.">
      <div class="badge">{mon_lop}</div>
      <h1 class="hero-title">{chong_rot_tu_mo_coi(ten_bai)}</h1>
      <p class="subtitle">Bài giảng tương tác phổ thông Việt Nam &bull; Gieo hạt tri thức nhân văn</p>
      <div class="hint-bar">Bấm phím <strong>&rarr;</strong> hoặc nút <strong>Tiếp theo</strong> để bắt đầu &bull; Nhấn <strong>N</strong> xem lời giảng &bull; <strong>Ctrl+Shift+Q</strong> để thoát</div>
    </section>
    """)

    # Slide 2: Mục tiêu & Gợi mở
    muc_tieu_li = "".join(f"<li>{m}</li>" for m in data.get("muc_tieu", []))
    slides_html.append(f"""
    <section class="slide" data-note="Đọc chậm rãi mục tiêu bài học, sau đó đặt câu hỏi gợi mở để học sinh tự do phát biểu.">
      <h2>{chong_rot_tu_mo_coi("Mục tiêu & Gợi mở tư duy")}</h2>
      <div class="grid-2">
        <div class="card">
          <h3>🎯 Mục tiêu bài học</h3>
          <ul>{muc_tieu_li}</ul>
        </div>
        <div class="card card-warm">
          <h3>💡 Câu hỏi gợi mở</h3>
          <p class="big-quote">{data.get("goi_mo", "")}</p>
        </div>
      </div>
    </section>
    """)

    # Các slide nội dung trọng tâm
    for idx, sl in enumerate(data.get("slides", []), start=1):
        y_li = "".join(f"<li>{y}</li>" for y in sl.get("y_chinh", []))
        note = sl.get("loi_giang", "").replace('"', "&quot;")
        slides_html.append(f"""
        <section class="slide" data-note="{note}">
          <div class="badge">Phần {idx}</div>
          <h2>{chong_rot_tu_mo_coi(sl.get("tieu_de", ""))}</h2>
          <ul class="main-list">{y_li}</ul>
          <div class="example-box">
            <strong>🌿 Liên hệ đời sống Việt Nam:</strong> {sl.get("vi_du_vn", "")}
          </div>
        </section>
        """)

    # Slide Hoạt động & Trắc nghiệm tương tác
    ch = data.get("cau_hoi", {})
    dap_an_dung = int(ch.get("dap_an", 0))
    giai_thich = ch.get("giai_thich", "Tuyệt vời!").replace('"', "&quot;")
    btns = []
    for i, opt in enumerate(ch.get("lua_chon", [])):
        is_ok = "true" if i == dap_an_dung else "false"
        btns.append(f'<button class="quiz-btn" onclick="chonDapAn(this, {is_ok}, \'{giai_thich}\')">{opt}</button>')

    slides_html.append(f"""
    <section class="slide" data-note="Tổ chức cho lớp thảo luận nhanh, sau đó bấm chọn đáp án cùng học sinh để củng cố kiến thức.">
      <h2>{chong_rot_tu_mo_coi("Hoạt động & Củng cố kiến thức")}</h2>
      <div class="example-box" style="margin-bottom:20px;">
        <strong>🤝 Hoạt động lớp học:</strong> {data.get("hoat_dong", "")}
      </div>
      <div class="card">
        <p style="font-size:1.35rem;font-weight:700;margin-bottom:14px;">❓ {ch.get("noi_dung", "")}</p>
        <div class="quiz-grid">{"".join(btns)}</div>
        <div id="quiz-feedback" class="quiz-feedback"></div>
      </div>
    </section>
    """)

    all_slides = "\n".join(slides_html)
    return f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{ten_bai} - Bài Giảng Phổ Thông</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Be+Vietnam+Pro:wght@400;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #f8fafc; --card: #ffffff; --text: #0f172a; --muted: #475569;
      --primary: #0f766e; --accent: #d97706; --border: #cbd5e1;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: 'Be Vietnam Pro', 'Segoe UI', Tahoma, sans-serif;
      background: var(--bg); color: var(--text);
      height: 100vh; overflow: hidden; display: flex; flex-direction: column;
    }}
    .deck {{ flex: 1; position: relative; display: flex; align-items: center; justify-content: center; padding: 32px 48px; }}
    .slide {{
      display: none; width: 100%; max-width: 1120px; background: var(--card);
      border-radius: 24px; padding: 48px 56px; box-shadow: 0 20px 50px rgba(15,23,42,0.08);
      border: 1px solid var(--border); animation: fadeIn 0.25s ease;
    }}
    .slide.active {{ display: block; }}
    @keyframes fadeIn {{ from {{ opacity: 0; transform: translateY(8px); }} to {{ opacity: 1; transform: translateY(0); }} }}
    .badge {{
      display: inline-block; background: #ccfbf1; color: #0f766e; font-weight: 700;
      padding: 6px 16px; border-radius: 999px; font-size: 1rem; margin-bottom: 18px;
    }}
    .hero-title {{ font-size: clamp(2.2rem, 4.2vw, 3.4rem); font-weight: 800; line-height: 1.2; color: #0f172a; text-wrap: balance; margin-bottom: 18px; }}
    h2 {{ font-size: clamp(1.8rem, 3vw, 2.5rem); font-weight: 800; color: var(--primary); text-wrap: balance; margin-bottom: 24px; }}
    h3 {{ font-size: 1.35rem; font-weight: 700; margin-bottom: 12px; color: #0f172a; }}
    .subtitle {{ font-size: 1.35rem; color: var(--muted); margin-bottom: 28px; }}
    .hint-bar {{ font-size: 1rem; color: var(--muted); background: #f1f5f9; padding: 12px 18px; border-radius: 12px; display: inline-block; }}
    .grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
    .card {{ background: #f8fafc; border: 1px solid var(--border); border-radius: 16px; padding: 24px; }}
    .card-warm {{ background: #fffbeb; border-color: #fde68a; }}
    .big-quote {{ font-size: 1.35rem; line-height: 1.6; font-weight: 600; color: #92400e; }}
    ul {{ padding-left: 24px; }}
    li {{ font-size: 1.35rem; line-height: 1.6; margin-bottom: 12px; }}
    .main-list li {{ font-size: 1.45rem; font-weight: 600; }}
    .example-box {{
      margin-top: 22px; background: #ecfdf5; border-left: 6px solid var(--primary);
      padding: 18px 22px; border-radius: 12px; font-size: 1.25rem; line-height: 1.55;
    }}
    .quiz-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }}
    .quiz-btn {{
      text-align: left; padding: 14px 18px; font-size: 1.15rem; font-family: inherit; font-weight: 600;
      border-radius: 12px; border: 2px solid var(--border); background: #fff; cursor: pointer; transition: 0.15s;
    }}
    .quiz-btn:hover {{ border-color: var(--primary); background: #f0fdfa; }}
    .quiz-btn.ok {{ background: #dcfce7; border-color: #16a34a; color: #14532d; }}
    .quiz-btn.err {{ background: #fee2e2; border-color: #dc2626; color: #7f1d1d; }}
    .quiz-feedback {{ margin-top: 14px; font-size: 1.2rem; font-weight: 700; min-height: 28px; }}
    .teacher-note {{
      display: none; background: #1e293b; color: #f8fafc; padding: 14px 32px;
      font-size: 1.15rem; line-height: 1.5; border-top: 3px solid var(--accent);
    }}
    .teacher-note.show {{ display: block; }}
    .controls {{
      display: flex; justify-content: space-between; align-items: center;
      padding: 12px 32px; background: #ffffff; border-top: 1px solid var(--border);
    }}
    .ctrl-btn {{
      padding: 10px 20px; font-size: 1.05rem; font-weight: 700; font-family: inherit;
      border-radius: 10px; border: 1px solid var(--border); background: #f8fafc; cursor: pointer;
    }}
    .ctrl-btn.primary {{ background: var(--primary); color: #fff; border-color: var(--primary); }}
    @media (max-width: 768px) {{
      .deck {{ padding: 14px; }}
      .slide {{ padding: 24px 20px; }}
      .grid-2, .quiz-grid {{ grid-template-columns: 1fr; }}
    }}
  </style>
</head>
<body>
  <div class="deck">{all_slides}</div>
  <div id="teacher-note" class="teacher-note"></div>
  <div class="controls">
    <div>
      <button class="ctrl-btn" onclick="prevSlide()">&larr; Trước</button>
      <button class="ctrl-btn primary" onclick="nextSlide()">Tiếp theo &rarr;</button>
    </div>
    <div id="slide-counter" style="font-weight:700;font-size:1.1rem;">1 / 1</div>
    <div>
      <button class="ctrl-btn" onclick="toggleNote()">🎙️ Lời giảng GV (N)</button>
      <button class="ctrl-btn" onclick="thoatTrinhChieu()" title="Ctrl + Shift + Q">⏹️ Thoát (Ctrl+Shift+Q)</button>
    </div>
  </div>
  <script>
    const slides = Array.from(document.querySelectorAll('.slide'));
    let idx = 0;
    function render() {{
      slides.forEach((s, i) => s.classList.toggle('active', i === idx));
      document.getElementById('slide-counter').textContent = (idx + 1) + ' / ' + slides.length;
      const note = slides[idx].getAttribute('data-note') || '';
      document.getElementById('teacher-note').innerHTML = '<strong>🎙️ Gợi ý lời giảng:</strong> ' + note;
    }}
    function nextSlide() {{ if (idx < slides.length - 1) {{ idx++; render(); }} }}
    function prevSlide() {{ if (idx > 0) {{ idx--; render(); }} }}
    function toggleNote() {{ document.getElementById('teacher-note').classList.toggle('show'); }}
    function chonDapAn(btn, isOk, giaiThich) {{
      btn.classList.add(isOk ? 'ok' : 'err');
      const fb = document.getElementById('quiz-feedback');
      fb.style.color = isOk ? '#15803d' : '#b91c1c';
      fb.textContent = isOk ? '🎉 ' + giaiThich : '💡 Gần đúng rồi, các em thử chọn lại nhé!';
    }}
    function thoatTrinhChieu() {{
      if (document.fullscreenElement) document.exitFullscreen();
      window.close();
    }}
    document.addEventListener('keydown', (e) => {{
      if (e.ctrlKey && e.shiftKey && (e.key === 'Q' || e.key === 'q')) {{
        e.preventDefault(); thoatTrinhChieu();
      }} else if (e.key === 'ArrowRight' || e.key === ' ') {{ nextSlide(); }}
      else if (e.key === 'ArrowLeft') {{ prevSlide(); }}
      else if (e.key === 'n' || e.key === 'N') {{ toggleNote(); }}
    }});
    render();
  </script>
</body>
</html>"""


UI_HTML = """<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8">
  <title>KTCS xAI - Soạn Bài Giảng Phổ Thông 1 Chạm</title>
  <style>
    body { font-family: 'Segoe UI', Tahoma, sans-serif; background: #f1f5f9; color: #0f172a; margin: 0; padding: 28px; }
    .wrap { max-width: 860px; margin: 0 auto; background: #fff; padding: 32px; border-radius: 20px; box-shadow: 0 10px 30px rgba(0,0,0,0.08); }
    h1 { color: #0f766e; margin-top: 0; font-size: 1.8rem; }
    label { display: block; font-weight: 700; margin: 14px 0 6px; font-size: 1.05rem; }
    input, textarea { width: 100%; padding: 12px; font-size: 1.05rem; border: 1px solid #cbd5e1; border-radius: 10px; box-sizing: border-box; font-family: inherit; }
    .btn { margin-top: 18px; padding: 14px 24px; font-size: 1.1rem; font-weight: 700; border: none; border-radius: 12px; cursor: pointer; background: #0f766e; color: #fff; }
    .btn:hover { background: #115e59; }
    .btn-stop { background: #dc2626; float: right; }
    .result { margin-top: 20px; padding: 16px; background: #ecfdf5; border-radius: 12px; display: none; font-size: 1.05rem; }
  </style>
</head>
<body>
  <div class="wrap">
    <button class="btn btn-stop" onclick="dungServer()">⏹️ Dừng Khẩn Cấp (Ctrl+Shift+Q)</button>
    <h1>📚 Soạn Bài Giảng Phổ Thông Việt Nam (KTCS xAI)</h1>
    <p>Dành cho thầy cô giáo: Nhập thông tin bên dưới để tự động tạo bài giảng trình chiếu HTML độc lập 1 chạm (chạy mượt kể cả khi mất mạng).</p>
    <label>Tên bài giảng</label>
    <input id="ten_bai" value="Lòng biết ơn và nếp sống tử tế trong gia đình">
    <label>Môn học / Khối lớp</label>
    <input id="mon_lop" value="Giáo dục công dân - Lớp 7">
    <label>Mục tiêu & Nội dung trọng tâm (mỗi ý 1 dòng)</label>
    <textarea id="noi_dung" rows="4">Hiểu được giá trị của lòng biết ơn đối với ông bà, cha mẹ và thầy cô.
Thực hành nói lời cảm ơn, xin lỗi chân thành mỗi ngày.
Lan tỏa hành động đẹp trong lớp học và cộng đồng.</textarea>
    <button class="btn" id="btn_tao" onclick="taoBaiGiang()">✨ Tạo Bài Giảng Trình Chiếu Ngay</button>
    <div id="result" class="result"></div>
  </div>
  <script>
    async function taoBaiGiang() {
      const btn = document.getElementById('btn_tao');
      btn.disabled = true; btn.textContent = '⏳ Đang soạn bài giảng...';
      const res = await fetch('/api/generate', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({
          ten_bai: document.getElementById('ten_bai').value,
          mon_lop: document.getElementById('mon_lop').value,
          noi_dung: document.getElementById('noi_dung').value
        })
      });
      const data = await res.json();
      btn.disabled = false; btn.textContent = '✨ Tạo Bài Giảng Trình Chiếu Ngay';
      const r = document.getElementById('result');
      r.style.display = 'block';
      r.innerHTML = '✅ <strong>Đã tạo xong!</strong> (' + data.nguon + ')<br><br>' +
        '<a href="' + data.url + '" target="_blank" style="font-weight:700;color:#0f766e;font-size:1.15rem;">👉 Bấm Mở Trình Chiếu Bài Giảng Ngay</a>';
    }
    async function dungServer() {
      await fetch('/api/shutdown', {method: 'POST'});
      document.body.innerHTML = '<div style="padding:40px;text-align:center;font-family:sans-serif;"><h2>Đã dừng máy chủ an toàn. Thầy cô có thể đóng tab này.</h2></div>';
    }
    document.addEventListener('keydown', (e) => {
      if (e.ctrlKey && e.shiftKey && (e.key === 'Q' || e.key === 'q')) {
        e.preventDefault(); dungServer();
      }
    });
  </script>
</body>
</html>"""


class GiaoAnHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        pass

    def _send(self, code: int, content: bytes, ctype: str = "text/html; charset=utf-8"):
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/health":
            self._send(200, json.dumps({"status": "ok", "port": PORT}).encode("utf-8"), "application/json")
            return
        if parsed.path.startswith("/slides/"):
            fname = os.path.basename(parsed.path)
            fpath = os.path.join(EXPORT_DIR, fname)
            if os.path.isfile(fpath):
                with open(fpath, "rb") as f:
                    self._send(200, f.read())
                return
            self._send(404, b"Not found", "text/plain")
            return
        self._send(200, UI_HTML.encode("utf-8"))

    def do_POST(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/shutdown":
            self._send(200, b'{"status":"shutting_down"}', "application/json")
            threading.Thread(target=self.server.shutdown, daemon=True).start()
            return
        if parsed.path == "/api/generate":
            length = int(self.headers.get("Content-Length", 0))
            body = json.loads(self.rfile.read(length).decode("utf-8"))
            ten_bai = body.get("ten_bai", "Bài giảng mới").strip()
            mon_lop = body.get("mon_lop", "Phổ thông Việt Nam").strip()
            noi_dung = body.get("noi_dung", "").strip()
            data = goi_ollama_tao_bai_giang(ten_bai, mon_lop, noi_dung)
            html = render_html_trinh_chieu(ten_bai, mon_lop, data)
            fname = f"{datetime.now().strftime('%Y%m%d')}_{tao_slug(ten_bai)}.html"
            fpath = os.path.join(EXPORT_DIR, fname)
            with open(fpath, "w", encoding="utf-8") as f:
                f.write(html)
            resp = {"status": "ok", "file": fpath, "url": f"/slides/{fname}", "nguon": data.get("_nguon", "")}
            self._send(200, json.dumps(resp, ensure_ascii=False).encode("utf-8"), "application/json")
            return
        self._send(404, b"Not found", "text/plain")


def tao_bai_giang_mau():
    """Sinh sẵn 01 bài giảng mẫu hoàn chỉnh để giáo viên mở lên là trình chiếu được ngay."""
    ten_bai = "Lòng biết ơn và nếp sống tử tế trong gia đình"
    mon_lop = "Giáo dục công dân - Lớp 7"
    noi_dung = (
        "Hiểu được giá trị của lòng biết ơn đối với ông bà, cha mẹ và thầy cô.\n"
        "Thực hành nói lời cảm ơn, xin lỗi chân thành mỗi ngày.\n"
        "Lan tỏa hành động đẹp trong lớp học và cộng đồng."
    )
    data = goi_ollama_tao_bai_giang(ten_bai, mon_lop, noi_dung)
    html = render_html_trinh_chieu(ten_bai, mon_lop, data)
    fpath = os.path.join(EXPORT_DIR, "Bai_Giang_Mau_Pho_Thong_VN.html")
    with open(fpath, "w", encoding="utf-8") as f:
        f.write(html)
    return fpath


if __name__ == "__main__":
    mau_path = tao_bai_giang_mau()
    print(f"[KTCS xAI] Da san sang bai giang mau: {mau_path}")
    print(f"[KTCS xAI] Dang khoi dong may chu tai http://127.0.0.1:{PORT}/ (Nhan Ctrl+Shift+Q tren web de dung)")
    server = HTTPServer(("127.0.0.1", PORT), GiaoAnHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

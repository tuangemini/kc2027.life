# -*- coding: utf-8 -*-
"""
KTCS AI FILM STUDIO V700 — Intelligent Vietnamese Film Creation Desktop App
Designed with high-contrast, large typography (U40–U60 friendly) and 4 intuitive steps:
  Tab 1: 🧠 Thấu Hiểu Tâm Lý & Kịch Bản AI
  Tab 2: 🎬 Tạo Cảnh Phim Đa Kênh (Vertex AI Omni + Chrome CDP Google Flow)
  Tab 3: 🎙️ Giọng Đọc Tiếng Việt & Nhạc Nền
  Tab 4: ✨ Hậu Kỳ Điện Ảnh & Xuất Phim MP4
"""
import os
import sys
import json
import threading
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox
import customtkinter as ctk

from config import AUDIENCE_PROFILES, PROJECTS_DIR, SUBTITLE_COLOR_PRESETS, find_default_avatar
from psychology_engine import generate_psychological_script
from video_engine import generate_all_clusters, get_cdp_status_report, pull_flow_downloads_to_project
from audio_post_engine import master_cinema_film

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


class KTCSFilmStudioV700(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("🎬 KTCS AI FILM STUDIO V700 — Ứng Dụng Dựng Phim Thông Minh Thấu Hiểu Tâm Lý (Tiếng Việt)")
        self.geometry("1220x820+40+20")
        self.minsize(1060, 720)

        self.current_project_dir: Path | None = None
        self.current_plan: dict | None = None
        self.avatar_path: Path | None = find_default_avatar()
        self.custom_bgm_path: Path | None = None
        self.is_busy = False

        self._build_ui()
        self._load_latest_project_if_any()

    def _font(self, size=15, bold=True):
        return ctk.CTkFont(family="Segoe UI", size=size, weight="bold" if bold else "normal")

    def log(self, msg: str):
        def _append():
            self.console.configure(state="normal")
            self.console.insert("end", msg + "\n")
            self.console.see("end")
            self.console.configure(state="disabled")
        self.after(0, _append)

    def _build_ui(self):
        # Top Header
        hdr = ctk.CTkFrame(self, fg_color="#0E1726", corner_radius=0, height=70)
        hdr.pack(fill="x")
        ctk.CTkLabel(
            hdr,
            text="🎬 KTCS AI FILM STUDIO V700",
            font=self._font(24, True),
            text_color="#F5C542",
        ).pack(side="left", padx=20, pady=14)
        ctk.CTkLabel(
            hdr,
            text="Thấu Hiểu Tâm Lý Con Người • Bối Cảnh Việt Nam • Tạo Cảnh Đa Kênh • Dựng Phim Điện Ảnh Tự Động",
            font=self._font(14, False),
            text_color="#CBD5E1",
        ).pack(side="left", padx=10)

        self.status_badge = ctk.CTkLabel(
            hdr,
            text="🟢 Sẵn sàng",
            font=self._font(14, True),
            text_color="#2ECC71",
        )
        self.status_badge.pack(side="right", padx=20)

        # Main Tabs
        self.tabs = ctk.CTkTabview(self, segmented_button_selected_color="#D97706", segmented_button_selected_hover_color="#B45309")
        self.tabs.pack(fill="both", expand=True, padx=16, pady=(10, 6))

        self.tab1 = self.tabs.add("🧠 1. Tâm Lý & Kịch Bản")
        self.tab2 = self.tabs.add("🎬 2. Tạo Cảnh Đa Kênh")
        self.tab3 = self.tabs.add("🎙️ 3. Giọng Việt & Nhạc")
        self.tab4 = self.tabs.add("✨ 4. Xuất Phim Điện Ảnh")

        self._build_tab1()
        self._build_tab2()
        self._build_tab3()
        self._build_tab4()

        # Shared Live Console
        c_frame = ctk.CTkFrame(self, fg_color="#0B1120", height=165)
        c_frame.pack(fill="x", padx=16, pady=(0, 12))
        ctk.CTkLabel(c_frame, text="📟 Nhật Ký Điều Phối AI (Trực Tiếp)", font=self._font(13, True), text_color="#94A3B8").pack(anchor="w", padx=10, pady=(4, 0))
        self.console = ctk.CTkTextbox(c_frame, height=130, font=("Consolas", 13), fg_color="#090D16", text_color="#E2E8F0")
        self.console.pack(fill="both", expand=True, padx=8, pady=6)
        self.console.configure(state="disabled")

    def _build_tab1(self):
        left = ctk.CTkFrame(self.tab1, fg_color="#111C2D")
        left.pack(side="left", fill="both", expand=True, padx=(4, 6), pady=6)

        ctk.CTkLabel(left, text="Chủ đề & Thông điệp bộ phim:", font=self._font(15)).pack(anchor="w", padx=14, pady=(12, 4))
        self.entry_topic = ctk.CTkEntry(left, height=40, font=self._font(14, False))
        self.entry_topic.insert(0, "Người Cầm Lái Ánh Sáng — Truyền cảm hứng cho Cơ Trưởng & Cơ Phó 9 Chuyên Cơ KTCSxAI")
        self.entry_topic.pack(fill="x", padx=14, pady=(0, 10))

        ctk.CTkLabel(left, text="Hồ sơ Tâm lý Đối tượng người xem:", font=self._font(15)).pack(anchor="w", padx=14, pady=(4, 4))
        self.audience_labels = {v["label"]: k for k, v in AUDIENCE_PROFILES.items()}
        self.var_audience = ctk.StringVar(value=list(self.audience_labels.keys())[0])
        ctk.CTkOptionMenu(left, variable=self.var_audience, values=list(self.audience_labels.keys()), height=38, font=self._font(14, False)).pack(fill="x", padx=14, pady=(0, 10))

        ctk.CTkLabel(left, text="Bối cảnh & Khung giờ chiếu phim:", font=self._font(15)).pack(anchor="w", padx=14, pady=(4, 4))
        self.entry_context = ctk.CTkEntry(left, height=38, font=self._font(14, False))
        self.entry_context.insert(0, "Buổi họp định kỳ mỗi 2 tuần vào tối Thứ Hai 19h30-20h00 (9 Chuyên Cơ KTCSxAI)")
        self.entry_context.pack(fill="x", padx=14, pady=(0, 10))

        row = ctk.CTkFrame(left, fg_color="transparent")
        row.pack(fill="x", padx=14, pady=6)
        ctk.CTkLabel(row, text="Thời lượng (phút):", font=self._font(14)).pack(side="left")
        self.var_duration = ctk.StringVar(value="3.5")
        ctk.CTkOptionMenu(row, variable=self.var_duration, values=["1.5", "2.5", "3.5", "4.0", "5.0"], width=100, height=36, font=self._font(14)).pack(side="left", padx=8)

        ctk.CTkLabel(row, text="Khung hình:", font=self._font(14)).pack(side="left", padx=(16, 0))
        self.var_aspect = ctk.StringVar(value="16:9")
        ctk.CTkOptionMenu(row, variable=self.var_aspect, values=["16:9", "9:16"], width=100, height=36, font=self._font(14)).pack(side="left", padx=8)

        ctk.CTkLabel(left, text="Ghi chú đạo diễn (nhân vật, câu chuyện riêng):", font=self._font(14)).pack(anchor="w", padx=14, pady=(8, 4))
        self.txt_notes = ctk.CTkTextbox(left, height=90, font=self._font(13, False))
        self.txt_notes.insert("1.0", "Nhấn mạnh 3 trụ cột Vrace - Zoom 20h00 - 3 bài Facebook, Vòng tròn an toàn cho học viên 38-58 tuổi, nghệ thuật HAIL, Hạnh phúc đi trước thành tích theo sau.")
        self.txt_notes.pack(fill="x", padx=14, pady=(0, 10))

        btns = ctk.CTkFrame(left, fg_color="transparent")
        btns.pack(fill="x", padx=14, pady=8)
        ctk.CTkButton(btns, text="🧠 AI PHÂN TÍCH TÂM LÝ & VIẾT KỊCH BẢN", height=46, font=self._font(15), fg_color="#D97706", hover_color="#B45309", command=self._on_generate_script).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkButton(btns, text="📂 Mở Kịch Bản JSON", height=46, width=180, font=self._font(14), fg_color="#1E3A5F", command=self._on_open_script).pack(side="left")

        right = ctk.CTkFrame(self.tab1, fg_color="#111C2D")
        right.pack(side="right", fill="both", expand=True, padx=(6, 4), pady=6)
        ctk.CTkLabel(right, text="📜 Kịch Bản & Nhịp Cảm Xúc 7 Hồi:", font=self._font(15), text_color="#F5C542").pack(anchor="w", padx=12, pady=(10, 4))
        self.txt_script_preview = ctk.CTkTextbox(right, font=("Segoe UI", 13), fg_color="#0B1320", text_color="#E2E8F0")
        self.txt_script_preview.pack(fill="both", expand=True, padx=12, pady=(0, 12))

    def _build_tab2(self):
        top = ctk.CTkFrame(self.tab2, fg_color="#111C2D")
        top.pack(fill="x", padx=8, pady=8)

        self.lbl_avatar = ctk.CTkLabel(top, text=f"👤 Ảnh nhân vật tham chiếu: {self.avatar_path.name if self.avatar_path else 'Chưa chọn'}", font=self._font(14), text_color="#38BDF8")
        self.lbl_avatar.pack(side="left", padx=14, pady=12)
        ctk.CTkButton(top, text="🖼️ Chọn Ảnh Avatar", height=36, font=self._font(13), command=self._on_pick_avatar).pack(side="left", padx=6)

        ctk.CTkLabel(top, text="Độ phân giải:", font=self._font(14)).pack(side="left", padx=(20, 6))
        self.var_res = ctk.StringVar(value="720p")
        ctk.CTkOptionMenu(top, variable=self.var_res, values=["360p", "720p", "1080p"], width=100, height=36, font=self._font(14)).pack(side="left")

        ctk.CTkButton(top, text="🚀 TẠO TOÀN BỘ CẢNH PHIM (VERTEX AI OMNI)", height=44, font=self._font(14), fg_color="#059669", hover_color="#047857", command=self._on_generate_videos).pack(side="right", padx=14, pady=10)

        cdp_box = ctk.CTkFrame(self.tab2, fg_color="#111C2D")
        cdp_box.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        ctk.CTkLabel(cdp_box, text="🌐 Cầu Nối Trình Duyệt Chrome CDP (Ports 9222–9230) & Google Flow:", font=self._font(15), text_color="#F5C542").pack(anchor="w", padx=14, pady=(12, 6))

        c_btns = ctk.CTkFrame(cdp_box, fg_color="transparent")
        c_btns.pack(fill="x", padx=14, pady=4)
        ctk.CTkButton(c_btns, text="🔍 Quét Các Cổng Trình Duyệt Đang Mở", height=38, font=self._font(13), command=self._on_scan_cdp).pack(side="left", padx=(0, 8))
        ctk.CTkButton(c_btns, text="🌐 Mở Google Flow", height=38, font=self._font(13), fg_color="#0E7490", command=lambda: webbrowser.open("https://flow.google.com")).pack(side="left", padx=(0, 8))
        ctk.CTkButton(c_btns, text="📥 Hút Video Mới Từ Downloads", height=38, font=self._font(13), fg_color="#B45309", command=self._on_pull_downloads).pack(side="left")

        self.txt_cdp = ctk.CTkTextbox(cdp_box, font=("Consolas", 13), fg_color="#0B1320")
        self.txt_cdp.pack(fill="both", expand=True, padx=14, pady=10)
        self._on_scan_cdp()

    def _build_tab3(self):
        box = ctk.CTkFrame(self.tab3, fg_color="#111C2D")
        box.pack(fill="both", expand=True, padx=8, pady=8)

        ctk.CTkLabel(box, text="🎙️ Cấu Hình Giọng Đọc Tiếng Việt & Nhạc Nền Điện Ảnh", font=self._font(17), text_color="#F5C542").pack(anchor="w", padx=16, pady=(16, 8))
        ctk.CTkLabel(
            box,
            text=(
                "• Hệ thống tự động phối 2 giọng chuẩn Việt truyền cảm: Nam Minh (trầm ấm, bản lĩnh) & Hoài My (dịu dàng, sâu lắng).\n"
                "• Tự động căn tốc độ hình ảnh khớp 100% độ dài lời bình tiếng Việt — không bao giờ bị hụt chữ hay im lặng vô duyên.\n"
                "• Tự động hòa âm Nhạc Nền Giao Hưởng 7 Hồi Cảm Xúc với kỹ thuật Auto-Ducking (nhạc dịu xuống khi có giọng đọc)."
            ),
            font=self._font(14, False),
            justify="left",
            text_color="#E2E8F0",
        ).pack(anchor="w", padx=16, pady=8)

        row = ctk.CTkFrame(box, fg_color="transparent")
        row.pack(fill="x", padx=16, pady=12)
        self.lbl_bgm = ctk.CTkLabel(row, text="🎼 Nhạc nền: Tự động tổng hợp 7 Hồi Cảm Xúc (Mặc định)", font=self._font(14), text_color="#38BDF8")
        self.lbl_bgm.pack(side="left")
        ctk.CTkButton(row, text="🎵 Chọn File Nhạc Riêng (.mp3/.wav)", height=38, font=self._font(13), command=self._on_pick_bgm).pack(side="right")

    def _build_tab4(self):
        box = ctk.CTkFrame(self.tab4, fg_color="#111C2D")
        box.pack(fill="both", expand=True, padx=8, pady=8)

        ctk.CTkLabel(box, text="✨ Hậu Kỳ Điện Ảnh & Xuất Bản Phim Hoàn Chỉnh (MP4)", font=self._font(18), text_color="#F5C542").pack(pady=(20, 8))
        ctk.CTkLabel(
            box,
            text="Một bấm tự động: Tạo giọng đọc Tiếng Việt → Đồng bộ nhịp cảnh → Chuyển cảnh XFade mượt mà\n→ Hòa âm Auto-Ducking → Ghi Phụ Đề 200% Kem Ấm & Tiêu Đề Hồi → Xuất file MP4 sẵn sàng chiếu Zoom & Rạp!",
            font=self._font(14, False),
            text_color="#CBD5E1",
        ).pack(pady=6)

        sub_row = ctk.CTkFrame(box, fg_color="#0B1320", corner_radius=10)
        sub_row.pack(fill="x", padx=40, pady=12)
        ctk.CTkLabel(sub_row, text="🔤 Cỡ chữ phụ đề:", font=self._font(14)).pack(side="left", padx=(16, 6), pady=12)
        self.var_sub_scale = ctk.StringVar(value="200% (Gấp đôi - Chuẩn U40-U60)")
        ctk.CTkOptionMenu(
            sub_row,
            variable=self.var_sub_scale,
            values=["200% (Gấp đôi - Chuẩn U40-U60)", "180% (To rõ)", "150% (Trung bình)", "220% (Siêu lớn)"],
            width=260,
            height=36,
            font=self._font(13),
        ).pack(side="left", padx=6, pady=12)

        ctk.CTkLabel(sub_row, text="🎨 Màu chữ phụ đề:", font=self._font(14)).pack(side="left", padx=(20, 6), pady=12)
        self.sub_color_labels = {v["label"]: k for k, v in SUBTITLE_COLOR_PRESETS.items()}
        self.var_sub_color = ctk.StringVar(value=list(self.sub_color_labels.keys())[0])
        ctk.CTkOptionMenu(
            sub_row,
            variable=self.var_sub_color,
            values=list(self.sub_color_labels.keys()),
            width=310,
            height=36,
            font=self._font(13),
        ).pack(side="left", padx=6, pady=12)

        ctk.CTkButton(
            box,
            text="🎬 DỰNG & XUẤT PHIM HOÀN CHỈNH NGAY",
            height=58,
            width=440,
            font=self._font(18, True),
            fg_color="#16A34A",
            hover_color="#15803D",
            command=self._on_master_film,
        ).pack(pady=20)

        self.lbl_output = ctk.CTkLabel(box, text="", font=self._font(14), text_color="#2ECC71")
        self.lbl_output.pack(pady=8)

    def _set_busy(self, busy: bool, label="🟢 Sẵn sàng"):
        self.is_busy = busy
        color = "#F59E0B" if busy else "#2ECC71"
        self.after(0, lambda: self.status_badge.configure(text=label, text_color=color))

    def _render_script_preview(self):
        self.txt_script_preview.delete("1.0", "end")
        if not self.current_plan:
            return
        p = self.current_plan
        lines = [
            f"🎬 {p.get('project_title', '')}",
            f"✨ {p.get('subtitle_tagline', '')}",
            f"📐 {p.get('aspect_ratio', '16:9')} | ⏱️ Mục tiêu: ~{p.get('target_duration_sec', 0)}s",
            "",
        ]
        psy = p.get("psychology_analysis") or {}
        if psy:
            lines.append(f"🧠 Tâm lý đối tượng: {psy.get('audience_insight', '')}")
            lines.append(f"💓 Nhịp cảm xúc: {psy.get('emotional_arc', '')}")
            lines.append("")
        for cl in p.get("clusters", []):
            lines.append(f"━━━ {cl.get('act_title', cl.get('cluster_name', ''))} (Mood: {cl.get('mood', '')}) ━━━")
            for sc in cl.get("scenes", []):
                v_tag = "👨 Nam Minh" if "NamMinh" in sc.get("voice_id", "") else "👩 Hoài My"
                av_tag = " [Avatar]" if sc.get("use_avatar") else ""
                lines.append(f"  Cảnh {sc['scene_index']} ({v_tag}{av_tag}): {sc.get('voiceover_vi', '')}")
            lines.append("")
        self.txt_script_preview.insert("1.0", "\n".join(lines))

    def _load_latest_project_if_any(self):
        plans = sorted(PROJECTS_DIR.glob("*/script_plan.json"), key=lambda x: x.stat().st_mtime, reverse=True)
        if plans:
            self.current_project_dir = plans[0].parent
            with open(plans[0], "r", encoding="utf-8") as f:
                self.current_plan = json.load(f)
            self._render_script_preview()
            self.log(f"[INFO] Đã nạp dự án gần nhất: {self.current_project_dir.name}")

    def _on_open_script(self):
        fp = filedialog.askopenfilename(initialdir=str(PROJECTS_DIR), filetypes=[("JSON Script", "*.json")])
        if not fp:
            return
        p = Path(fp)
        self.current_project_dir = p.parent
        with open(p, "r", encoding="utf-8") as f:
            self.current_plan = json.load(f)
        self._render_script_preview()
        self.log(f"[OK] Đã mở kịch bản: {p}")

    def _on_pick_avatar(self):
        fp = filedialog.askopenfilename(filetypes=[("Images", "*.jpg *.jpeg *.png *.webp")])
        if fp:
            self.avatar_path = Path(fp)
            self.lbl_avatar.configure(text=f"👤 Ảnh nhân vật tham chiếu: {self.avatar_path.name}")

    def _on_pick_bgm(self):
        fp = filedialog.askopenfilename(filetypes=[("Audio", "*.mp3 *.wav *.m4a")])
        if fp:
            self.custom_bgm_path = Path(fp)
            self.lbl_bgm.configure(text=f"🎼 Nhạc nền riêng: {self.custom_bgm_path.name}")

    def _on_scan_cdp(self):
        rep = get_cdp_status_report()
        self.txt_cdp.delete("1.0", "end")
        self.txt_cdp.insert("1.0", rep)

    def _on_pull_downloads(self):
        if not self.current_project_dir:
            messagebox.showinfo("Thông báo", "Hãy tạo hoặc mở một dự án kịch bản trước!")
            return
        imported = pull_flow_downloads_to_project(self.current_project_dir, hours=6.0)
        self.log(f"[FLOW] Đã nhập {len(imported)} video mới từ Downloads vào dự án.")

    def _on_generate_script(self):
        if self.is_busy:
            return
        topic = self.entry_topic.get().strip()
        aud_key = self.audience_labels[self.var_audience.get()]
        ctx = self.entry_context.get().strip()
        dur = float(self.var_duration.get())
        aspect = self.var_aspect.get()
        notes = self.txt_notes.get("1.0", "end").strip()

        slug = "".join(c if c.isalnum() else "_" for c in topic)[:32].strip("_") or "KTCS_Project"
        proj_dir = PROJECTS_DIR / slug
        proj_dir.mkdir(parents=True, exist_ok=True)
        plan_path = proj_dir / "script_plan.json"

        def _worker():
            self._set_busy(True, "🟡 AI đang phân tích tâm lý & viết kịch bản...")
            try:
                self.log("[AI] Đang phân tích tâm lý người xem & sáng tác kịch bản đa hồi...")
                plan = generate_psychological_script(
                    topic=topic,
                    audience_key=aud_key,
                    screening_context=ctx,
                    duration_minutes=dur,
                    aspect_ratio=aspect,
                    custom_notes=notes,
                    output_path=plan_path,
                )
                self.current_project_dir = proj_dir
                self.current_plan = plan
                self.after(0, self._render_script_preview)
                self.log(f"[OK] Đã tạo kịch bản hoàn chỉnh tại: {plan_path}")
            except Exception as e:
                self.log(f"[ERROR] Lỗi tạo kịch bản: {e}")
            finally:
                self._set_busy(False)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_generate_videos(self):
        if self.is_busy or not self.current_plan or not self.current_project_dir:
            messagebox.showwarning("Chú ý", "Hãy tạo hoặc mở kịch bản ở Tab 1 trước!")
            return
        res = self.var_res.get()

        def _worker():
            self._set_busy(True, f"🟡 Đang tạo cảnh phim {res} song song...")
            try:
                summary = generate_all_clusters(
                    plan=self.current_plan,
                    project_dir=self.current_project_dir,
                    resolution=res,
                    avatar_path=self.avatar_path,
                    max_workers=4,
                    log_cb=self.log,
                )
                ok_n = sum(1 for c in summary["clusters"] if c["success"])
                self.log(f"[SUCCESS] Hoàn tất tạo {ok_n}/{len(summary['clusters'])} cụm cảnh trong {summary['total_elapsed_sec']}s!")
            except Exception as e:
                self.log(f"[ERROR] Lỗi tạo video: {e}")
            finally:
                self._set_busy(False)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_master_film(self):
        if self.is_busy or not self.current_plan or not self.current_project_dir:
            messagebox.showwarning("Chú ý", "Hãy tạo kịch bản và cảnh phim trước!")
            return
        res = self.var_res.get()
        sub_scale = int(self.var_sub_scale.get().split("%")[0].strip())
        sub_color = self.sub_color_labels[self.var_sub_color.get()]

        def _worker():
            self._set_busy(True, "🟡 Đang hậu kỳ & xuất phim MP4...")
            try:
                out_mp4 = master_cinema_film(
                    plan=self.current_plan,
                    project_dir=self.current_project_dir,
                    resolution=res,
                    custom_bgm_path=self.custom_bgm_path,
                    subtitle_scale_pct=sub_scale,
                    subtitle_color_key=sub_color,
                    log_cb=self.log,
                )
                self.after(0, lambda: self.lbl_output.configure(text=f"✅ Thành phẩm: {out_mp4}"))
            except Exception as e:
                self.log(f"[ERROR] Lỗi hậu kỳ: {e}")
            finally:
                self._set_busy(False)

        threading.Thread(target=_worker, daemon=True).start()


if __name__ == "__main__":
    app = KTCSFilmStudioV700()
    app.mainloop()

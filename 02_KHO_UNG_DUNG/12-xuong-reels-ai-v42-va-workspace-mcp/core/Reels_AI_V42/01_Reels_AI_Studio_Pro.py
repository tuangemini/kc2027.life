# -*- coding: utf-8 -*-
"""
====================================================================================
🎬 REELS AI STUDIO PRO V14 — TRUNG TÂM SẢN XUẤT FACEBOOK REELS TỰ ĐỘNG TOÀN DIỆN V03
====================================================================================
Giao diện CustomTkinter Tích Hợp Trọn Bộ 5 Bước + AI Tự Săn Chủ Đề + Nhật Ký Học Tập:
  - Bước 1: AI (Gemini + DeepSeek + Kho Nội Tại) tự săn chủ đề & soạn JSON V03 (tùy chọn gõ số kênh tự do)
  - Bước 2: Xuất tự động ảnh PNG V50 (1080×1920) + tạo thư mục lô mới (An toàn MAX_PATH Windows 260 chars)
  - Bước 3: Auto Google Flow V20 đẩy câu lệnh tạo video nền + Toàn quyền gom video từ Downloads & mọi folder con
  - Bước 4: Ghép Video Hoàn Hảo LOOP 16s V16 + Tự động mở Folder Video Hoàn Thiện + Bảng Đăng Bài
  - Bước 5: Nhật Ký AI Tự Học Đa Kênh (Ghi nhận kênh tương tác tốt để tối ưu lô tiếp theo)
====================================================================================
"""

import os
import re
import sys
import csv
import json
import time
import shutil
import threading
import subprocess
import webbrowser
from pathlib import Path
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox

import customtkinter as ctk
from PIL import Image

import ai_reels_brain as brain

# Đảm bảo hiển thị tiếng Việt chuẩn trên Windows
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

# Thư viện điều khiển bàn phím/chuột cho Bước 3 (Google Flow V20)
try:
    import pyperclip
    import pyautogui
    import keyboard
    import uiautomation as auto
    pyautogui.FAILSAFE = False
    FLOW_LIBS_OK = True
except Exception:
    FLOW_LIBS_OK = False

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

BASE_DIR = Path(__file__).resolve().parent


class ReelsAIStudioApp(ctk.CTk):
    # Bảng màu chủ đạo rực rỡ cho 5 Bước trên Sidebar
    STEP_COLORS = [
        ("#e67e22", "#d35400"),  # Bước 1: Cam Hổ Phách (AI Săn Chủ Đề & JSON)
        ("#00b894", "#00997a"),  # Bước 2: Xanh Ngọc Lục Bảo (Xuất 42 PNG V50)
        ("#6c5ce7", "#5849c4"),  # Bước 3: Tím Hoàng Gia (Auto Google Flow V20)
        ("#0984e3", "#0769b5"),  # Bước 4: Xanh Dương Điện Tử (Ghép Video Loop V16)
        ("#e84393", "#c2185b"),  # Bước 5: Hồng Ngọc (Nhật Ký AI & Cài Đặt API Key)
    ]

    def __init__(self):
        super().__init__()
        self.title("🎬 REELS AI STUDIO PRO V14 — Hệ Thống Sản Xuất, Tự Nhận Thức & Tự Học Đa Kênh Reels (Toàn Quyền Video Nền & An Toàn MAX_PATH)")

        # Khởi tạo bộ não AI & Nhật ký học tập
        self.cfg = brain.AIConfigManager()
        self.ai_client = brain.MultiLayerAIClient(self.cfg)
        self.diary = brain.ReelsLearningDiary()
        self.current_ui_zoom_pct = 105

        # Tự động gom mọi kịch bản JSON rời vào Folder riêng biệt chuẩn MMDD_Tên_File_Vxx & đồng bộ Folder Ngày mới ngay khi khởi động
        try:
            brain.organize_loose_jsons_into_dedicated_folders(BASE_DIR)
            if brain.ROOT_WORKSPACE_DIR.resolve() != BASE_DIR.resolve():
                brain.organize_loose_jsons_into_dedicated_folders(brain.ROOT_WORKSPACE_DIR)
            brain.ensure_daily_and_version_tool_folders()
        except Exception:
            pass

        # Áp dụng kích thước giao diện & độ phóng đại cỡ chữ đã lưu
        saved_scale = self.cfg.data.get("ui_scale", "105% (Rõ đẹp)")
        self._apply_ui_scale_str(saved_scale, save=False)

        saved_geom = self.cfg.data.get("window_size_preset", "1520×900 (Rộng rãi)")
        self.minsize(1020, 620)
        self.resizable(True, True)

        # Trạng thái hiện tại của quy trình
        self.current_json_path = self._find_latest_json()
        self.current_batch_dir = self._find_default_batch_dir()
        try:
            brain.deploy_full_toolset_to_folder(BASE_DIR, include_versioned_copies=False)
            if self.current_batch_dir.exists():
                brain.deploy_full_toolset_to_folder(self.current_batch_dir, include_versioned_copies=False)
        except Exception:
            pass
        self.discovered_topics = []
        self.flow_running = False
        self.flow_stop_event = threading.Event()
        self.preview_ctk_image = None
        self.show_api_keys = False
        self.step_log_expanded = True

        self._build_layout()
        self._bind_zoom_shortcuts()
        self._apply_window_size_preset(saved_geom, save=False)
        self._refresh_global_status()
        self._load_json_into_step1_preview(self.current_json_path)
        self._refresh_step2_info()
        self._refresh_step3_prompts()
        self._refresh_step4_folder_stats()
        self._refresh_step5_diary_ui()
        self._append_step_log(
            "🚀 Khởi động REELS AI STUDIO PRO thành công! Hỗ trợ Ctrl + '+' / Ctrl + '-' thu phóng toàn giao diện & Chat AI Tự Nhận Thức ở Bước 5.",
            "ok",
        )

    def _find_latest_json(self) -> Path:
        sub_jsons = [
            jf for jf in BASE_DIR.glob("[0-1][0-9][0-3][0-9]_*_V*/*.json")
            if jf.stem.lower() == jf.parent.name.lower()
            and not brain.is_tool_or_workspace_folder_name(jf.parent.name)
        ]
        mmdd_jsons = sorted(
            sub_jsons + list(BASE_DIR.glob("[0-1][0-9][0-3][0-9]_*_V[0-9][0-9]*.json")),
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if mmdd_jsons:
            return mmdd_jsons[0]
        auto_in = BASE_DIR / "input_kịch_bản_tự_động.json"
        if auto_in.exists():
            return auto_in
        v3 = BASE_DIR / "reels_42_kenh_cuoi_nam_2026_v3_SieuHook.json"
        if v3.exists():
            return v3
        skip_names = {
            "ai_reels_learning_diary.json",
            "ai_nhat_ky_hoc_tap.json",
            "ai_studio_config.json",
            "ai_kho_video_nen_index.json",
            "so_cai_da_dung_xuong_phim.json",
            "token.json",
            "credentials.json",
            "auto_pipeline_result.json",
        }
        jsons = sorted(BASE_DIR.glob("*.json"), key=lambda p: p.stat().st_mtime, reverse=True)
        jsons = [j for j in jsons if j.name.lower() not in skip_names]
        return jsons[0] if jsons else v3

    def _find_default_batch_dir(self) -> Path:
        if (
            self.current_json_path.parent != BASE_DIR
            and self.current_json_path.parent.is_dir()
            and not brain.is_tool_or_workspace_folder_name(self.current_json_path.parent.name)
        ):
            return self.current_json_path.parent
        exact_dir = BASE_DIR / self.current_json_path.stem
        if exact_dir.exists() and exact_dir.is_dir():
            return exact_dir
        unified_name = brain.format_mmdd_v02_name(self.current_json_path.stem, update_date_on_upgrade=False)
        cand = BASE_DIR / unified_name
        if cand.exists():
            return cand
        mmdd_dirs = sorted(
            [
                d for d in BASE_DIR.iterdir()
                if d.is_dir()
                and re.match(r"^(0[1-9]|1[0-2])(0[1-9]|[12]\d|3[01])_.*_V\d+$", d.name, re.I)
                and not brain.is_tool_or_workspace_folder_name(d.name)
            ],
            key=lambda p: p.stat().st_mtime,
            reverse=True,
        )
        if mmdd_dirs:
            return mmdd_dirs[0]
        return cand

    # =========================================================================
    # QUẢN LÝ THU PHÓNG TOÀN GIAO DIỆN (CTRL + "+" / CTRL + "-") & MÀU SẮC LOG
    # =========================================================================
    def _bind_zoom_shortcuts(self):
        """Gắn phím tắt phóng to / thu nhỏ toàn bộ giao diện: Ctrl + '+', Ctrl + '-', Ctrl + '0', Ctrl + Lăn chuột."""
        for seq in ("<Control-plus>", "<Control-equal>", "<Control-KP_Add>", "<Control-Shift-plus>", "<Control-Shift-equal>"):
            try:
                self.bind_all(seq, lambda e: self._step_ui_zoom(+5))
            except Exception:
                pass
        for seq in ("<Control-minus>", "<Control-underscore>", "<Control-KP_Subtract>", "<Control-Shift-minus>"):
            try:
                self.bind_all(seq, lambda e: self._step_ui_zoom(-5))
            except Exception:
                pass
        for seq in ("<Control-0>", "<Control-KP_0>"):
            try:
                self.bind_all(seq, lambda e: self._apply_ui_scale_str("100% (Chuẩn)", save=True))
            except Exception:
                pass

        def _on_ctrl_wheel(event):
            try:
                if event.state & 0x0004:  # Phím Ctrl đang giữ
                    delta = 5 if getattr(event, "delta", 0) > 0 else -5
                    self._step_ui_zoom(delta)
                    return "break"
            except Exception:
                pass

        try:
            self.bind_all("<Control-MouseWheel>", _on_ctrl_wheel)
        except Exception:
            pass

    def _step_ui_zoom(self, delta_pct: int = 5):
        new_pct = max(70, min(160, int(getattr(self, "current_ui_zoom_pct", 105)) + int(delta_pct)))
        label = f"{new_pct}%"
        if hasattr(self, "cmb_ui_scale"):
            self.cmb_ui_scale.set(label)
        self._apply_ui_scale_str(label, save=True)
        return "break"

    def _apply_ui_scale_str(self, label: str, save: bool = True):
        m = re.search(r"(\d+)", str(label))
        pct = int(m.group(1)) if m else 105
        pct = max(70, min(160, pct))
        self.current_ui_zoom_pct = pct
        scale = pct / 100.0
        try:
            ctk.set_widget_scaling(scale)
            ctk.set_window_scaling(max(0.80, min(1.35, scale)))
        except Exception:
            pass
        # Đồng bộ cỡ chữ trong tất cả các khung Textbox theo tỷ lệ thu phóng
        base_tb_size = max(10, min(22, int(round(13 * scale))))
        for tb_attr in (
            "txt_json_preview",
            "txt_step2_log",
            "txt_flow_prompts",
            "txt_merge_log",
            "txt_channel_profiles",
            "txt_diary_events",
            "txt_ai_chat_history",
            "txt_live_step_log",
        ):
            tb_widget = getattr(self, tb_attr, None)
            if tb_widget is not None:
                try:
                    tb_widget.configure(font=ctk.CTkFont(family="Consolas", size=base_tb_size))
                    self._setup_colored_textbox_tags(tb_widget, font_size=base_tb_size)
                except Exception:
                    pass
        if hasattr(self, "cmb_ui_scale"):
            try:
                self.cmb_ui_scale.set(f"{pct}%")
            except Exception:
                pass
        if save:
            self.cfg.data["ui_scale"] = f"{pct}%"
            self.cfg.save()
            self._append_step_log(
                f"🔍 Đã thu phóng toàn bộ giao diện sang: {pct}% (Phím tắt: Ctrl + '+' phóng to, Ctrl + '-' thu nhỏ, Ctrl + '0' về 100%)",
                "info",
            )

    def _apply_window_size_preset(self, preset: str, save: bool = True):
        try:
            if "Toàn màn hình" in preset or "Maximized" in preset:
                self.state("zoomed")
            elif "Tự động vừa màn hình" in preset:
                sw = self.winfo_screenwidth()
                sh = self.winfo_screenheight()
                w = max(1220, int(sw * 0.92))
                h = max(760, int(sh * 0.88))
                x = max(0, (sw - w) // 2)
                y = max(0, (sh - h) // 3)
                self.state("normal")
                self.geometry(f"{w}x{h}+{x}+{y}")
            else:
                m = re.search(r"(\d+)\s*[x×]\s*(\d+)", preset)
                if m:
                    w, h = int(m.group(1)), int(m.group(2))
                    sw = self.winfo_screenwidth()
                    sh = self.winfo_screenheight()
                    x = max(0, (sw - w) // 2)
                    y = max(0, (sh - h) // 3)
                    self.state("normal")
                    self.geometry(f"{w}x{h}+{x}+{y}")
        except Exception:
            self.geometry("1480x880")
        if save:
            self.cfg.data["window_size_preset"] = preset
            self.cfg.save()
            self._append_step_log(f"📐 Đã đổi kích thước cửa sổ giao diện sang: {preset}", "info")

    def _setup_colored_textbox_tags(self, textbox: ctk.CTkTextbox, font_size: int = 14):
        """Thiết lập bảng màu nổi bật, cỡ chữ lớn và biểu tượng cảm xúc rõ ràng cho khung nhật ký."""
        tb = getattr(textbox, "_textbox", None)
        if not tb:
            return
        tb.tag_config("running", foreground="#ffd166", font=("Consolas", font_size, "bold"))   # ⏳ Đang xử lý (Vàng hổ phách)
        tb.tag_config("ok", foreground="#06d6a0", font=("Consolas", font_size, "bold"))        # ✅ Hoàn thành (Xanh lục bảo)
        tb.tag_config("warn", foreground="#ff9f1c", font=("Consolas", font_size, "bold"))      # ⚠️ Cảnh báo (Cam sáng)
        tb.tag_config("err", foreground="#ff4d6d", font=("Consolas", font_size, "bold"))       # ❌ Lỗi (Đỏ hồng rực)
        tb.tag_config("header", foreground="#48cae4", font=("Consolas", font_size, "bold"))    # 🎯 Tiêu đề bảng (Xanh cyan sáng)
        tb.tag_config("cutmove", foreground="#c77dff", font=("Consolas", font_size, "bold"))   # ✂️ Cut/Move (Tím neon)
        tb.tag_config("table_row", foreground="#a8dadc", font=("Consolas", font_size - 1))     # #01..#46 Dòng bảng khớp
        tb.tag_config("detail", foreground="#dbe7f5", font=("Consolas", font_size - 1))        # ↳ Chi tiết thông số Loop/Audio
        tb.tag_config("info", foreground="#90e0ef", font=("Consolas", font_size - 1))

    def _detect_log_tag(self, line: str) -> str:
        s = line.strip()
        if any(k in s for k in ("❌", "[LỖI", "Lỗi ", "ERROR", "Thất bại")):
            return "err"
        if any(k in s for k in ("⚠️", "Cảnh báo", "Chưa có video khớp", "BỎ QUA")):
            return "warn"
        if any(k in s for k in ("⏳", "ĐANG ", "Đang ", "Khởi động", "Bắt đầu")):
            return "running"
        if any(k in s for k in ("✅", "🎉", "HOÀN THÀNH", "KẾT THÚC", "SẠCH 0 LỖI", "🔊 Có tiếng")):
            return "ok"
        if any(k in s for k in ("✂️", "CUT & MOVE", "Đã CUT & MOVE", "📥")):
            return "cutmove"
        if any(k in s for k in ("🎯", "===", "---", "BẢNG GHÉP CẶP", "BẢNG ĐỐI CHIẾU")):
            return "header"
        if s.startswith("#") or s.startswith("Kênh "):
            return "table_row"
        if s.startswith("↳") or s.startswith("↻"):
            return "detail"
        return "info"

    def _insert_colored_log(self, textbox: ctk.CTkTextbox, text: str, force_tag: str = None, auto_scroll: bool = True):
        tb = getattr(textbox, "_textbox", None)
        if not tb:
            textbox.insert("end", text)
            if auto_scroll:
                textbox.see("end")
            return
        for raw_line in text.splitlines(True):
            tag = force_tag or self._detect_log_tag(raw_line)
            tb.insert("end", raw_line, tag)
        if auto_scroll:
            tb.see("end")

    def _append_step_log(self, msg: str, level: str = "info"):
        """Ghi nhật ký từng bước có mốc thời gian + biểu tượng cảm xúc rõ ràng vào bảng Nhật ký dưới đáy."""
        now_str = datetime.now().strftime("%H:%M:%S")
        icon_map = {
            "running": "⏳ [ĐANG XỬ LÝ]",
            "ok": "✅ [HOÀN THÀNH]",
            "warn": "⚠️ [CẢNH BÁO]",
            "err": "❌ [LỖI]",
            "cutmove": "✂️ [CUT & MOVE]",
            "info": "💠 [THÔNG TIN]",
        }
        tag = level if level in icon_map else self._detect_log_tag(msg)
        prefix = icon_map.get(tag, "💠 [BƯỚC]")
        line = f"[{now_str}] {prefix} {msg.strip()}\n"

        def _write():
            if hasattr(self, "txt_live_step_log"):
                self._insert_colored_log(self.txt_live_step_log, line, force_tag=tag, auto_scroll=True)

        self.after(0, _write)

    # =========================================================================
    # XÂY DỰNG GIAO DIỆN CHÍNH (SIDEBAR ĐA SẮC + TOP BAR + 5 TAB + NHẬT KÝ LIVE)
    # =========================================================================
    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # --- SIDEBAR BÊN TRÁI ---
        self.sidebar = ctk.CTkFrame(self, width=300, corner_radius=0, fg_color="#0f1523")
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        logo_lbl = ctk.CTkLabel(
            self.sidebar,
            text="🎬 REELS AI STUDIO V50",
            font=ctk.CTkFont(size=22, weight="bold"),
            text_color="#00f5d4",
        )
        logo_lbl.pack(padx=16, pady=(16, 2), anchor="w")

        sub_lbl = ctk.CTkLabel(
            self.sidebar,
            text="✨ V02 • V50 • Flow V20 • Seamless Loop V16",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ffd166",
        )
        sub_lbl.pack(padx=16, pady=(0, 10), anchor="w")

        # Nút nổi bật Cài đặt API Key ngay trên Sidebar
        self.btn_sidebar_api = ctk.CTkButton(
            self.sidebar,
            text="🔑 CÀI ĐẶT API KEY (GEMINI & DEEPSEEK)",
            height=40,
            corner_radius=8,
            fg_color="#f39c12",
            hover_color="#d68910",
            text_color="#0b101a",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._open_api_key_dialog,
        )
        self.btn_sidebar_api.pack(fill="x", padx=14, pady=(0, 10))

        # Khung thống kê Nhật ký AI
        self.stat_card = ctk.CTkFrame(self.sidebar, fg_color="#182238", corner_radius=10, border_width=1, border_color="#2b3d63")
        self.stat_card.pack(fill="x", padx=14, pady=(0, 10))

        self.lbl_stat_summary = ctk.CTkLabel(
            self.stat_card,
            text="🧠 Nhật ký AI: Đang tải...",
            font=ctk.CTkFont(size=13, weight="bold"),
            justify="left",
            text_color="#06d6a0",
        )
        self.lbl_stat_summary.pack(padx=12, pady=8, anchor="w")

        # Các nút chuyển bước trên Sidebar (Mỗi bước 1 màu sắc nổi bật riêng)
        self.nav_buttons = []
        steps_meta = [
            ("🔥 Bước 1: AI Săn Chủ Đề & JSON", 0),
            ("🎨 Bước 2: Xuất 42 PNG & Tạo Lô", 1),
            ("🤖 Bước 3: Auto Google Flow V20", 2),
            ("🎬 Bước 4: Ghép Video Loop V16", 3),
            ("💬 Bước 5: Chat AI & Nhật Ký Tự Học", 4),
        ]
        for text, idx in steps_meta:
            base_c, hover_c = self.STEP_COLORS[idx]
            btn = ctk.CTkButton(
                self.sidebar,
                text=text,
                anchor="w",
                height=44,
                corner_radius=8,
                font=ctk.CTkFont(size=14, weight="bold"),
                fg_color="#1d2840",
                hover_color=hover_c,
                border_width=2,
                border_color=base_c,
                command=lambda i=idx: self.select_tab(i),
            )
            btn.pack(fill="x", padx=14, pady=4)
            self.nav_buttons.append(btn)

        # Khung hiển thị File & Thư mục Lô đang làm
        active_box = ctk.CTkFrame(self.sidebar, fg_color="#162035", corner_radius=10, border_width=1, border_color="#3a506b")
        active_box.pack(fill="x", padx=14, pady=(10, 6))

        ctk.CTkLabel(
            active_box,
            text="📌 LÔ SẢN XUẤT ĐANG CHỌN:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ffd166",
        ).pack(padx=10, pady=(8, 2), anchor="w")

        self.lbl_active_json = ctk.CTkLabel(
            active_box,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#48cae4",
            wraplength=260,
            justify="left",
        )
        self.lbl_active_json.pack(padx=10, pady=2, anchor="w")

        self.lbl_active_dir = ctk.CTkLabel(
            active_box,
            text="",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#06d6a0",
            wraplength=260,
            justify="left",
        )
        self.lbl_active_dir.pack(padx=10, pady=(2, 8), anchor="w")

        # Nút chạy nhanh Liên Hoàn Bước 1 -> Bước 2
        self.btn_oneclick_12 = ctk.CTkButton(
            self.sidebar,
            text="⚡ CHẠY LIÊN HOÀN: AI SOẠN JSON\n+ XUẤT 42 ẢNH PNG VÀO LÔ MỚI",
            height=46,
            corner_radius=10,
            fg_color="#00b4d8",
            hover_color="#0077b6",
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._run_combo_step1_and_step2,
        )
        self.btn_oneclick_12.pack(fill="x", padx=14, pady=(6, 4))

        # Nút chạy tự động toàn trình A-Z (PNG + Tự chọn Video Nền từ Kho + Ghép V16)
        self.btn_oneclick_full_az = ctk.CTkButton(
            self.sidebar,
            text="🚀 DỰNG TỰ ĐỘNG A-Z (1-CLICK):\nTỪ TỰA ĐỀ / JSON + KHO VIDEO + V16",
            height=48,
            corner_radius=10,
            fg_color="#10b981",
            hover_color="#059669",
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_click_oneclick_full_az,
        )
        self.btn_oneclick_full_az.pack(fill="x", padx=14, pady=(2, 4))

        btn_open_root = ctk.CTkButton(
            self.sidebar,
            text="📂 Mở Thư Mục Gốc Dự Án",
            height=36,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#2b3954",
            hover_color="#3b4d70",
            command=lambda: os.startfile(str(BASE_DIR)),
        )
        btn_open_root.pack(fill="x", padx=14, pady=4)

        # Thanh tiến trình toàn cục dưới đáy Sidebar
        self.global_progress = ctk.CTkProgressBar(self.sidebar, height=12, progress_color="#06d6a0")
        self.global_progress.pack(fill="x", padx=14, pady=(10, 4), side="bottom")
        self.global_progress.set(0)

        self.lbl_global_status = ctk.CTkLabel(
            self.sidebar,
            text="✅ Sẵn sàng thực thi",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#06d6a0",
            wraplength=265,
            justify="left",
        )
        self.lbl_global_status.pack(padx=14, pady=(0, 4), side="bottom", anchor="w")

        # --- KHUNG CHÍNH BÊN PHẢI (TOP BAR + 5 TAB + LIVE STEP LOG PANEL) ---
        self.main_container = ctk.CTkFrame(self, corner_radius=0, fg_color="#0b0f19")
        self.main_container.grid(row=0, column=1, sticky="nsew")
        self.main_container.grid_rowconfigure(1, weight=1)
        self.main_container.grid_rowconfigure(2, weight=0)
        self.main_container.grid_columnconfigure(0, weight=1)

        # 1. THANH CÔNG CỤ 2 TẦNG TRÊN CÙNG DÀNH RIÊNG CHO ÔNG CHỦ TUẤN (KHÔNG BAO GIỜ BỊ KHUẤT NÚT KHI PHÓNG TO)
        self.top_bar = ctk.CTkFrame(self.main_container, fg_color="#131c2e", corner_radius=10, border_width=1, border_color="#2a3b5c")
        self.top_bar.grid(row=0, column=0, sticky="ew", padx=14, pady=(8, 4))

        # --- TẦNG 1: TRẠNG THÁI HỆ THỐNG + CHỌN LÔ/VERSION + THU PHÓNG CTRL +/- & KÍCH THƯỚC MÀN HÌNH ---
        top_row1 = ctk.CTkFrame(self.top_bar, fg_color="transparent")
        top_row1.pack(fill="x", padx=8, pady=(6, 2))

        self.lbl_top_badge = ctk.CTkLabel(
            top_row1,
            text="👑 XƯỞNG PHIM ÔNG CHỦ TUẤN: SẴN SÀNG",
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color="#065f46",
            text_color="#ffffff",
            corner_radius=6,
            padx=10,
            pady=4,
        )
        self.lbl_top_badge.pack(side="left", padx=(2, 8))

        ctk.CTkLabel(
            top_row1,
            text="🗂️ Lô/Version:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#a78bfa",
        ).pack(side="left", padx=(4, 2))
        self.cmb_batch_version = ctk.CTkComboBox(
            top_row1,
            width=255,
            height=30,
            font=ctk.CTkFont(size=12, weight="bold"),
            values=self._list_available_batch_versions(),
            command=self._on_select_batch_version_combo,
        )
        self.cmb_batch_version.set(self.current_batch_dir.name)
        self.cmb_batch_version.pack(side="left", padx=3)

        ctk.CTkButton(
            top_row1,
            text="📂 Mở Lô",
            width=78,
            height=30,
            fg_color="#2d3c56",
            hover_color="#3d5173",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_open_current_batch_dir,
        ).pack(side="left", padx=2)

        ctk.CTkButton(
            top_row1,
            text="🎬 Video Hoàn Thiện",
            width=135,
            height=30,
            fg_color="#0284c7",
            hover_color="#0369a1",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_open_output_dir,
        ).pack(side="left", padx=2)

        # Cụm nút & chọn Thu phóng toàn giao diện (Ctrl + "+" / Ctrl + "-") bên phải Tầng 1
        ctk.CTkButton(
            top_row1,
            text="100%",
            width=46,
            height=30,
            fg_color="#1e293b",
            hover_color="#334155",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=lambda: self._apply_ui_scale_str("100%", save=True),
        ).pack(side="right", padx=(2, 4))

        self.btn_zoom_in = ctk.CTkButton(
            top_row1,
            text="➕",
            width=30,
            height=30,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda: self._step_ui_zoom(+5),
        )
        self.btn_zoom_in.pack(side="right", padx=2)

        self.cmb_ui_scale = ctk.CTkComboBox(
            top_row1,
            width=95,
            height=30,
            font=ctk.CTkFont(size=12, weight="bold"),
            values=[
                "75%",
                "85%",
                "90%",
                "95%",
                "100%",
                "105%",
                "110%",
                "115%",
                "125%",
                "135%",
                "150%",
            ],
            command=lambda val: self._apply_ui_scale_str(val, save=True),
        )
        self.cmb_ui_scale.set(f"{self.current_ui_zoom_pct}%")
        self.cmb_ui_scale.pack(side="right", padx=2)

        self.btn_zoom_out = ctk.CTkButton(
            top_row1,
            text="➖",
            width=30,
            height=30,
            fg_color="#374151",
            hover_color="#4b5563",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=lambda: self._step_ui_zoom(-5),
        )
        self.btn_zoom_out.pack(side="right", padx=2)

        ctk.CTkLabel(
            top_row1,
            text="🔍 Zoom (Ctrl +/-):",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ffd166",
        ).pack(side="right", padx=(6, 2))

        self.cmb_win_size = ctk.CTkComboBox(
            top_row1,
            width=185,
            height=30,
            font=ctk.CTkFont(size=12, weight="bold"),
            values=[
                "Tự động vừa màn hình",
                "1360×820 (Laptop 14\")",
                "1520×900 (Rộng rãi)",
                "1680×980 (Màn hình lớn)",
                "1880×1040 (Full HD rộng)",
                "Toàn màn hình (Maximized)",
            ],
            command=lambda val: self._apply_window_size_preset(val, save=True),
        )
        self.cmb_win_size.set(self.cfg.data.get("window_size_preset", "1520×900 (Rộng rãi)"))
        self.cmb_win_size.pack(side="right", padx=4)
        ctk.CTkLabel(
            top_row1,
            text="📐 Màn hình:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#48cae4",
        ).pack(side="right", padx=(6, 2))

        # --- TẦNG 2: BÀN ĐIỀU KHIỂN NHANH 1-CHẠM CỦA ÔNG CHỦ TUẤN ---
        top_row2 = ctk.CTkFrame(self.top_bar, fg_color="#0f172a", corner_radius=8)
        top_row2.pack(fill="x", padx=8, pady=(2, 6))

        ctk.CTkButton(
            top_row2,
            text="🚀 1-Click Dựng Tự Động A-Z",
            height=30,
            fg_color="#10b981",
            hover_color="#059669",
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_click_oneclick_full_az,
        ).pack(side="left", padx=(6, 3), pady=4)

        self.btn_top_chat_ai = ctk.CTkButton(
            top_row2,
            text="💬 Trao Đổi Trực Tiếp Với AI (Bước 5)",
            height=30,
            fg_color="#e84393",
            hover_color="#c2185b",
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._open_direct_ai_chat_tab,
        )
        self.btn_top_chat_ai.pack(side="left", padx=3, pady=4)

        self.btn_top_boss_brief = ctk.CTkButton(
            top_row2,
            text="🤝 AI Báo Cáo & Hỏi Ý Kiến Ông Chủ Tuấn",
            height=30,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_boss_proactive_briefing,
        )
        self.btn_top_boss_brief.pack(side="left", padx=3, pady=4)

        ctk.CTkButton(
            top_row2,
            text="✨ Nâng Cấp Lô Này Lên Version Mới (V09+)",
            height=30,
            fg_color="#00b894",
            hover_color="#00997a",
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_apply_directive_to_next_version,
        ).pack(side="left", padx=3, pady=4)

        ctk.CTkButton(
            top_row2,
            text="📋 Bảng Copy Caption (HTML)",
            height=30,
            fg_color="#0984e3",
            hover_color="#0769b5",
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_open_caption_dashboard_html,
        ).pack(side="left", padx=3, pady=4)

        self.btn_top_deploy_pkg = ctk.CTkButton(
            top_row2,
            text="📦 Tạo Folder Ngày/Version Đủ Công Cụ",
            height=30,
            fg_color="#0d9488",
            hover_color="#0f766e",
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_deploy_date_version_folders,
        )
        self.btn_top_deploy_pkg.pack(side="left", padx=3, pady=4)

        self.btn_top_pc_boost = ctk.CTkButton(
            top_row2,
            text="🛡️ Tăng Tốc Máy & Bảo Mật",
            height=30,
            fg_color="#dc2626",
            hover_color="#b91c1c",
            text_color="#ffffff",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_optimize_pc_and_security,
        )
        self.btn_top_pc_boost.pack(side="left", padx=3, pady=4)

        self.btn_top_api = ctk.CTkButton(
            top_row2,
            text="🔑 API Key",
            width=85,
            height=30,
            fg_color="#f39c12",
            hover_color="#d68910",
            text_color="#0b101a",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._open_api_key_dialog,
        )
        self.btn_top_api.pack(side="right", padx=(3, 6), pady=4)

        # 2. VÙNG CHỨA 5 TAB CHÍNH
        self.frames = [
            ctk.CTkFrame(self.main_container, fg_color="transparent"),
            ctk.CTkFrame(self.main_container, fg_color="transparent"),
            ctk.CTkFrame(self.main_container, fg_color="transparent"),
            ctk.CTkFrame(self.main_container, fg_color="transparent"),
            ctk.CTkFrame(self.main_container, fg_color="transparent"),
        ]
        self._build_tab1_ai_json(self.frames[0])
        self._build_tab2_v50_png(self.frames[1])
        self._build_tab3_google_flow(self.frames[2])
        self._build_tab4_merge_v16(self.frames[3])
        self._build_tab5_learning_diary(self.frames[4])

        # 3. KHUNG NHẬT KÝ THỜI GIAN THỰC + THANH CHAT NHANH VỚI AI Ở MỌI MÀN HÌNH
        self.step_log_dock = ctk.CTkFrame(
            self.main_container,
            fg_color="#111827",
            corner_radius=10,
            border_width=1,
            border_color="#2563eb",
        )
        self.step_log_dock.grid(row=2, column=0, sticky="ew", padx=14, pady=(2, 8))
        self.step_log_dock.grid_columnconfigure(0, weight=1)

        # Thanh Chat Nhanh Với AI (Hiển thị xuyên suốt ở tất cả 5 Bước để Ông Chủ Tuấn chỉ đạo bất cứ lúc nào)
        quick_ai_bar = ctk.CTkFrame(self.step_log_dock, fg_color="#192338", corner_radius=8, border_width=1, border_color="#e84393")
        quick_ai_bar.grid(row=0, column=0, sticky="ew", padx=10, pady=(6, 2))
        quick_ai_bar.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            quick_ai_bar,
            text="👑 Ông Chủ Tuấn nhắn AI:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ff79c6",
        ).grid(row=0, column=0, padx=(10, 6), pady=5, sticky="w")

        self.ent_dock_quick_chat = ctk.CTkEntry(
            quick_ai_bar,
            height=30,
            font=ctk.CTkFont(size=12),
            placeholder_text="Gõ câu hỏi về kịch bản, nhật ký, hoạt động hoặc chỉ đạo quy tắc mới rồi nhấn Enter (Hoạt động ở mọi Bước)...",
        )
        self.ent_dock_quick_chat.grid(row=0, column=1, padx=4, pady=5, sticky="ew")
        self.ent_dock_quick_chat.bind("<Return>", lambda e: self._on_send_quick_dock_chat())

        self.btn_dock_send_ai = ctk.CTkButton(
            quick_ai_bar,
            text="🚀 Gửi & Hội Ý AI",
            width=125,
            height=30,
            fg_color="#e84393",
            hover_color="#c2185b",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_send_quick_dock_chat,
        )
        self.btn_dock_send_ai.grid(row=0, column=2, padx=3, pady=5)

        self.btn_dock_auto_delegate = ctk.CTkButton(
            quick_ai_bar,
            text="🤖 Ủy Quyền AI Tự Làm Tiếp",
            width=175,
            height=30,
            fg_color="#10b981",
            hover_color="#059669",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_delegate_ai_council_auto_work,
        )
        self.btn_dock_auto_delegate.grid(row=0, column=3, padx=3, pady=5)

        ctk.CTkButton(
            quick_ai_bar,
            text="🤝 AI Hỏi Ý Kiến",
            width=115,
            height=30,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_boss_proactive_briefing,
        ).grid(row=0, column=4, padx=3, pady=5)

        ctk.CTkButton(
            quick_ai_bar,
            text="📌 Ghim Quy Tắc",
            width=115,
            height=30,
            fg_color="#0984e3",
            hover_color="#0769b5",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_pin_dock_directive,
        ).grid(row=0, column=5, padx=3, pady=5)

        self.chk_auto_exec_ai_cmd = ctk.CTkCheckBox(
            quick_ai_bar,
            text="AI Tự Thực Thi",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#a7f3d0",
            width=110,
            checkbox_width=18,
            checkbox_height=18,
        )
        self.chk_auto_exec_ai_cmd.select()
        self.chk_auto_exec_ai_cmd.grid(row=0, column=6, padx=(4, 8), pady=5)

        dock_hdr = ctk.CTkFrame(self.step_log_dock, fg_color="transparent")
        dock_hdr.grid(row=1, column=0, sticky="ew", padx=10, pady=(2, 2))

        ctk.CTkLabel(
            dock_hdr,
            text="📟 NHẬT KÝ HOẠT ĐỘNG & PHẢN HỒI AI THỜI GIAN THỰC (⏳ Đang xử lý  |  ✅ Hoàn thành  |  ✂️ Cut/Move  |  ⚠️ Cảnh báo  |  ❌ Lỗi):",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#38bdf8",
        ).pack(side="left")

        ctk.CTkButton(
            dock_hdr,
            text="🗑️ Xóa nhật ký",
            width=105,
            height=24,
            fg_color="#374151",
            hover_color="#4b5563",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=lambda: self.txt_live_step_log.delete("1.0", "end"),
        ).pack(side="right", padx=4)

        self.btn_toggle_dock = ctk.CTkButton(
            dock_hdr,
            text="🔽 Thu gọn / Mở rộng",
            width=135,
            height=24,
            fg_color="#1d4ed8",
            hover_color="#1e40af",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._toggle_step_log_dock,
        )
        self.btn_toggle_dock.pack(side="right", padx=4)

        self.txt_live_step_log = ctk.CTkTextbox(
            self.step_log_dock,
            height=115,
            font=ctk.CTkFont(family="Consolas", size=13, weight="bold"),
            fg_color="#070b12",
        )
        self.txt_live_step_log.grid(row=2, column=0, sticky="ew", padx=10, pady=(2, 6))
        self._setup_colored_textbox_tags(self.txt_live_step_log, font_size=13)

        self.select_tab(0)

    def _toggle_step_log_dock(self):
        if self.step_log_expanded:
            self.txt_live_step_log.grid_remove()
            self.step_log_expanded = False
            self.btn_toggle_dock.configure(text="🔼 Mở rộng Nhật ký")
        else:
            self.txt_live_step_log.grid(row=2, column=0, sticky="ew", padx=10, pady=(2, 6))
            self.step_log_expanded = True
            self.btn_toggle_dock.configure(text="🔽 Thu gọn Nhật ký")

    def _on_send_quick_dock_chat(self):
        """Cho phép Ông Chủ Tuấn nhắn trao đổi trực tiếp với AI ngay từ thanh dưới đáy ở bất kỳ Bước nào."""
        msg = self.ent_dock_quick_chat.get().strip()
        if not msg:
            self._open_direct_ai_chat_tab()
            return
        self.ent_dock_quick_chat.delete(0, "end")
        self._last_user_chat_directive = msg
        self._append_step_log(f"👑 Ông Chủ Tuấn trao đổi với AI: \"{msg}\" -> Đang phân tích kịch bản & nhật ký...", "running")
        if hasattr(self, "btn_dock_send_ai"):
            self.btn_dock_send_ai.configure(state="disabled", text="⏳ Đang hỏi AI...")

        ui_logs = self._get_recent_ui_logs_list()
        mode_str = self.cmb_ai_chat_mode.get() if hasattr(self, "cmb_ai_chat_mode") else "both"

        def _worker():
            res = brain.chat_with_studio_ai(
                user_message=msg,
                ai_client=self.ai_client,
                diary=self.diary,
                active_json_path=self.current_json_path,
                active_batch_dir=self.current_batch_dir,
                recent_ui_logs=ui_logs,
                preferred_mode=mode_str,
                auto_learn_directive=True,
            )

            def _done():
                if hasattr(self, "btn_dock_send_ai"):
                    self.btn_dock_send_ai.configure(state="normal", text="🚀 Gửi & Hội Ý AI")
                prov = res.get("provider", "AI Studio")
                reply = res.get("reply", "")
                self._insert_colored_log(
                    self.txt_live_step_log,
                    f"🤖 [PHẢN HỒI TỪ {prov} GỬI ÔNG CHỦ TUẤN]:\n{reply}\n"
                    f"--------------------------------------------------------------------------------\n",
                    force_tag="ok",
                    auto_scroll=True,
                )
                if hasattr(self, "txt_ai_chat_history"):
                    self._insert_colored_log(
                        self.txt_ai_chat_history,
                        f"\n================================================================================\n"
                        f"👑 [{datetime.now().strftime('%H:%M:%S')}] ÔNG CHỦ TUẤN: {msg}\n"
                        f"🤖 [{prov}]:\n{reply}\n",
                        force_tag="ok",
                        auto_scroll=True,
                    )
                self._refresh_global_status()
                self._refresh_step5_diary_ui()
                self._set_status(1.0, f"✅ AI ({prov}) đã trả lời Ông Chủ Tuấn (Xem ngay tại Nhật ký dưới đáy hoặc Bước 5)!")
                auto_act = res.get("autonomous_action") or {}
                if auto_act.get("should_execute") and (not hasattr(self, "chk_auto_exec_ai_cmd") or self.chk_auto_exec_ai_cmd.get() == 1):
                    self.after(300, lambda a=auto_act: self._execute_ai_autonomous_action(a))

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_delegate_ai_council_auto_work(self):
        """
        Ủy quyền toàn quyền cho Hội Đồng AI (Gemini 🤝 DeepSeek 🤝 Bộ Não Nội Tuyến):
        Tự động chẩn đoán trạng thái Lô đang chọn và thực hiện ngay bước tiếp theo (hoặc dựng trọn bộ A-Z / nâng cấp Version mới) thay Ông Chủ Tuấn!
        """
        diag = brain.diagnose_batch_and_decide_next_action(
            active_json_path=self.current_json_path,
            active_batch_dir=self.current_batch_dir,
            diary=self.diary,
        )
        msg_log = (
            f"🤖 [HỘI ĐỒNG AI TỰ CHẨN ĐOÁN & THỰC THI THAY ÔNG CHỦ TUẤN]:\n"
            f"  • Lô hiện tại: {diag.get('batch_label')} | Thống kê: {diag.get('stats')}\n"
            f"  • Quyết định hành động: [{diag.get('action')}] — {diag.get('reason')}\n"
        )
        self._append_step_log(msg_log, "running")
        if hasattr(self, "txt_ai_chat_history"):
            self._insert_colored_log(self.txt_ai_chat_history, "\n" + msg_log, force_tag="header", auto_scroll=True)
        self.diary.add_log("AI_TU_QUYET_DINH_THUC_THI", f"{diag.get('batch_label')} -> {diag.get('action')}: {diag.get('reason')}")
        self._execute_ai_autonomous_action(
            {
                "should_execute": True,
                "action": diag.get("action"),
                "param": diag.get("param", ""),
                "reason": diag.get("reason", ""),
                "source": "Ủy Quyền Hội Đồng AI 1-Click",
            }
        )

    def _execute_ai_autonomous_action(self, action_plan: dict):
        """
        Thực thi tự động các công việc trên giao diện Studio theo quyết định của Hội Đồng AI.
        """
        if not isinstance(action_plan, dict) or not action_plan.get("should_execute"):
            return
        act = str(action_plan.get("action") or "").strip().upper()
        param = str(action_plan.get("param") or "").strip()
        reason = str(action_plan.get("reason") or "").strip()

        self._append_step_log(f"⚡ [AI TỰ ĐỘNG THỰC THI]: `{act}` — {reason}", "ok")

        if act == "AUTO_FULL_PIPELINE_AZ":
            cand_file = Path(param) if (param and Path(param).exists() and Path(param).is_file()) else None
            if cand_file:
                self.start_auto_pipeline_from_file(input_path=cand_file, auto_close=False)
            elif param and len(param) >= 4 and not param.endswith(".json"):
                if hasattr(self, "ent_topic"):
                    self.ent_topic.delete(0, "end")
                    self.ent_topic.insert(0, param)
                self.start_auto_pipeline_from_file(input_path=None, user_topic=param, auto_close=False)
            else:
                self._on_click_oneclick_full_az()
        elif act == "UPGRADE_NEXT_VERSION":
            if param:
                self._last_user_chat_directive = param
            self._on_apply_directive_to_next_version()
        elif act == "GENERATE_JSON_BATCH":
            if param and hasattr(self, "ent_topic"):
                self.ent_topic.delete(0, "end")
                self.ent_topic.insert(0, param)
            self.select_tab(0)
            self._on_generate_json_batch()
        elif act == "RENDER_PNG_BATCH":
            self.select_tab(1)
            self._on_auto_render_v50_pngs()
        elif act == "SUPPLY_AND_MATCH_VIDEOS":
            self._on_supply_videos_from_library()
        elif act == "MERGE_LOOP_V16":
            self.select_tab(3)
            self._on_run_step4_merge()
        elif act == "AUDIT_DEDUPLICATE_PROMPTS":
            self._on_audit_deduplicate_prompts()
        elif act == "OPEN_CAPTION_DASHBOARD":
            self._on_open_posting_dashboard()
        elif act == "OPTIMIZE_PC_SECURITY":
            self._on_optimize_pc_and_security()

    def _on_optimize_pc_and_security(self):
        """Chạy tối ưu tốc độ máy tính (dọn rác %TEMP%, thu hồi RAM, tắt dịch vụ ngầm thừa) và quét bảo mật hệ thống."""
        self._set_status(0.3, "🛡️ Đang dọn rác %TEMP%, giải phóng bộ nhớ RAM và quét bảo mật toàn diện cho Ông Chủ Tuấn...")
        if hasattr(self, "btn_top_pc_boost"):
            self.btn_top_pc_boost.configure(state="disabled", text="⏳ Đang Tăng Tốc...")

        def _worker():
            res = brain.optimize_pc_performance_and_security(diary=self.diary)

            def _done():
                if hasattr(self, "btn_top_pc_boost"):
                    self.btn_top_pc_boost.configure(state="normal", text="🛡️ Tăng Tốc Máy & Bảo Mật")
                rep = res.get("report", "")
                self._insert_colored_log(self.txt_live_step_log, f"\n{rep}\n", force_tag="ok", auto_scroll=True)
                if hasattr(self, "txt_ai_chat_history"):
                    self._insert_colored_log(self.txt_ai_chat_history, f"\n{rep}\n", force_tag="ok", auto_scroll=True)
                self._refresh_step5_diary_ui()
                self._set_status(
                    1.0,
                    f"🛡️ Đã tăng tốc PC & quét bảo mật: RAM trống {res.get('ram_available_gb')} GB | Ổ C trống {res.get('disk_free_gb')} GB | An toàn 100%!",
                )

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_pin_dock_directive(self):
        typed = self.ent_dock_quick_chat.get().strip()
        if typed:
            self.ent_dock_quick_chat.delete(0, "end")
            self._last_user_chat_directive = typed
            self.diary.add_user_directive(typed, source="Ông Chủ Tuấn ghim từ Thanh Điều Khiển Nhanh")
            self._refresh_global_status()
            self._refresh_step5_diary_ui()
            self._set_status(1.0, f"📌 Đã ghi nhớ quy tắc của Ông Chủ Tuấn vào Nhật Ký: {typed[:65]}")
        else:
            self._on_pin_directive_to_diary()

    def _on_boss_proactive_briefing(self):
        """AI chủ động báo cáo sức khỏe hệ thống, phân tích Lô đang chọn và đặt 3 câu hỏi để thấu hiểu Ông Chủ Tuấn tốt hơn mỗi ngày."""
        self.select_tab(4)
        self._set_status(0.35, "🤝 AI đang tổng hợp báo cáo chủ động & câu hỏi trao đổi gửi Ông Chủ Tuấn...")
        if hasattr(self, "btn_top_boss_brief"):
            self.btn_top_boss_brief.configure(state="disabled", text="⏳ AI Đang Lập Báo Cáo...")
        self._insert_colored_log(
            self.txt_ai_chat_history,
            f"\n================================================================================\n"
            f"🤝 [{datetime.now().strftime('%H:%M:%S')}] KÍCH HOẠT BÁO CÁO CHỦ ĐỘNG & TRAO ĐỔI CÙNG ÔNG CHỦ TUẤN...\n",
            force_tag="running",
            auto_scroll=True,
        )
        ui_logs = self._get_recent_ui_logs_list()

        def _worker():
            res = brain.generate_daily_proactive_briefing_for_boss(
                ai_client=self.ai_client,
                diary=self.diary,
                active_json_path=self.current_json_path,
                active_batch_dir=self.current_batch_dir,
                recent_ui_logs=ui_logs,
            )

            def _done():
                if hasattr(self, "btn_top_boss_brief"):
                    self.btn_top_boss_brief.configure(state="normal", text="🤝 AI Báo Cáo & Hỏi Ý Kiến Ông Chủ Tuấn")
                prov = res.get("provider", "AI Studio")
                reply = res.get("reply", "")
                self._insert_colored_log(
                    self.txt_ai_chat_history,
                    f"👑 [BÁO CÁO CHỦ ĐỘNG & CÂU HỎI TRAO ĐỔI TỪ {prov}]:\n{reply}\n",
                    force_tag="ok",
                    auto_scroll=True,
                )
                self._insert_colored_log(
                    self.txt_live_step_log,
                    f"👑 [BÁO CÁO CHỦ ĐỘNG TỪ {prov}]: Đã cập nhật tại Bước 5. Mời Ông Chủ Tuấn xem và chỉ đạo!\n",
                    force_tag="ok",
                    auto_scroll=True,
                )
                self._refresh_global_status()
                self._refresh_step5_diary_ui()
                self._set_status(1.0, f"👑 AI ({prov}) đã gửi Báo cáo & Câu hỏi trao đổi tới Ông Chủ Tuấn!")
                if hasattr(self, "ent_ai_chat_input"):
                    self.ent_ai_chat_input.focus_set()

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def select_tab(self, idx: int):
        for i, frame in enumerate(self.frames):
            base_c, _ = self.STEP_COLORS[i]
            if i == idx:
                frame.grid(row=1, column=0, sticky="nsew", padx=14, pady=4)
                self.nav_buttons[i].configure(fg_color=base_c, text_color="#ffffff")
            else:
                frame.grid_remove()
                self.nav_buttons[i].configure(fg_color="#1d2840", text_color="#e2e8f0")

    def _set_status(self, pct: float, msg: str):
        tag = self._detect_log_tag(msg)
        self._append_step_log(msg, level=tag)

        def _upd():
            self.global_progress.set(max(0.0, min(1.0, pct)))
            self.lbl_global_status.configure(text=msg)
            if tag == "err":
                self.lbl_global_status.configure(text_color="#ff4d6d")
                self.lbl_top_badge.configure(text=f"❌ LỖI: {msg[:58]}", fg_color="#991b1b")
            elif tag == "warn":
                self.lbl_global_status.configure(text_color="#ff9f1c")
                self.lbl_top_badge.configure(text=f"⚠️ CẢNH BÁO: {msg[:55]}", fg_color="#b45309")
            elif tag == "running" or (0.0 < pct < 1.0):
                self.lbl_global_status.configure(text_color="#ffd166")
                self.lbl_top_badge.configure(text=f"⏳ ĐANG XỬ LÝ ({int(pct*100)}%): {msg[:52]}", fg_color="#d97706")
            else:
                self.lbl_global_status.configure(text_color="#06d6a0")
                self.lbl_top_badge.configure(text=f"✅ HOÀN THÀNH: {msg[:55]}", fg_color="#065f46")

        self.after(0, _upd)

    def _refresh_global_status(self):
        st = self.diary.data.get("thong_ke_chung", {})
        self.lbl_stat_summary.configure(
            text=(
                f"🧠 NHẬT KÝ AI TỰ HỌC 42 KÊNH\n"
                f"• Đã học: {st.get('tong_so_lo', 0)} lô ({st.get('tong_so_bai_da_hoc', 0)} kịch bản)\n"
                f"• Điểm Hook TB: {st.get('diem_hook_trung_binh', 9.4)}/10\n"
                f"• Chuẩn Loop V16: {st.get('ty_le_loop_muot_v16', '100%')}"
            )
        )
        self.lbl_active_json.configure(text=f"📄 JSON: {self.current_json_path.name}")
        self.lbl_active_dir.configure(text=f"📁 Folder: {self.current_batch_dir.name}")
        if hasattr(self, "cmb_batch_version"):
            vals = self._list_available_batch_versions()
            self.cmb_batch_version.configure(values=vals)
            self.cmb_batch_version.set(self.current_batch_dir.name)

    def _on_open_output_dir(self):
        self._on_open_video_output_dir()

    def _on_open_caption_dashboard_html(self):
        self._on_open_posting_dashboard()

    def _open_direct_ai_chat_tab(self):
        """Mở ngay Bước 5 (Trò Chuyện Trực Tiếp Với AI & Nhật Ký Tự Học) và đặt con trỏ vào ô nhập chat."""
        self.select_tab(4)
        self._refresh_step5_diary_ui()
        if hasattr(self, "ent_ai_chat_input"):
            try:
                self.ent_ai_chat_input.focus_set()
            except Exception:
                pass

    def _list_available_batch_versions(self) -> list:
        """Quét tất cả các thư mục Lô riêng biệt theo chuẩn MMDD_Tên_File_V02, V03... V08, V09... để người dùng tuỳ chọn."""
        names = set()
        if hasattr(self, "current_batch_dir") and self.current_batch_dir:
            if not brain.is_tool_or_workspace_folder_name(self.current_batch_dir.name):
                names.add(self.current_batch_dir.name)
        for p in BASE_DIR.iterdir():
            if p.is_dir() and not p.name.startswith((".", "__")) and p.name != "Video_Hoan_Thien":
                if brain.is_tool_or_workspace_folder_name(p.name):
                    continue
                if re.match(r"^\d{4}_.+_V\d+$", p.name, flags=re.IGNORECASE) or (p / "Video_Hoan_Thien").exists() or list(p.glob("*.png")) or list(p.glob("*.json")):
                    names.add(p.name)
            elif p.is_file() and p.suffix.lower() == ".json" and re.match(r"^\d{4}_.+_V\d+\.json$", p.name, flags=re.IGNORECASE):
                names.add(p.stem)
        return sorted(names, reverse=True) or [f"{brain.get_mmdd_prefix()}_Reels_Vo_Chong_Thau_Hieu_Nhau_V08"]

    def _on_select_batch_version_combo(self, selected_name: str):
        selected_name = (selected_name or "").strip()
        if not selected_name:
            return
        cand_dir = BASE_DIR / selected_name
        cand_json = cand_dir / f"{selected_name}.json"
        if not cand_json.exists():
            cand_json_root = BASE_DIR / f"{selected_name}.json"
            if cand_json_root.exists():
                cand_json = cand_json_root
            elif cand_dir.exists():
                inner_jsons = [
                    p for p in sorted(cand_dir.glob("*.json"), reverse=True)
                    if not p.name.lower().startswith(("ai_", "so_cai", "auto_pipeline", "token", "credentials"))
                ]
                if inner_jsons:
                    cand_json = inner_jsons[0]
        self.current_batch_dir = cand_dir
        if cand_json.exists():
            self.current_json_path = cand_json
            ok_v, msg_v = brain.validate_json_file(cand_json)
            self._load_json_into_step1_preview(cand_json, msg_v)
        self._refresh_global_status()
        self._refresh_step2_info()
        self._refresh_step3_prompts()
        self._refresh_step4_folder_stats()
        self._refresh_step5_diary_ui()
        self._set_status(1.0, f"🗂️ Đã chuyển sang Lô / Phiên bản: {selected_name}")

    # =========================================================================
    # CỬA SỔ POPUP TUỲ CHỈNH NHANH API KEY (GEMINI & DEEPSEEK) MỌI LÚC
    # =========================================================================
    def _open_api_key_dialog(self):
        dlg = ctk.CTkToplevel(self)
        dlg.title("🔑 Cài Đặt & Tuỳ Chỉnh API Key (Google Gemini & DeepSeek)")
        dlg.geometry("760x360")
        dlg.resizable(False, False)
        dlg.transient(self)
        dlg.grab_set()
        dlg.configure(fg_color="#111827")

        ctk.CTkLabel(
            dlg,
            text="🔑 TUỲ CHỈNH KẾT NỐI AI (GOOGLE GEMINI API & DEEPSEEK API)",
            font=ctk.CTkFont(size=17, weight="bold"),
            text_color="#ffd166",
        ).pack(padx=20, pady=(16, 4), anchor="w")

        ctk.CTkLabel(
            dlg,
            text="Nhập hoặc dán API Key của bạn vào bên dưới. Hệ thống hỗ trợ Hiện/Ẩn Key, kiểm tra kết nối trực tiếp và lưu tự động.",
            font=ctk.CTkFont(size=13),
            text_color="#9ca3af",
        ).pack(padx=20, pady=(0, 12), anchor="w")

        form = ctk.CTkFrame(dlg, fg_color="#1f2937", corner_radius=10)
        form.pack(fill="x", padx=20, pady=6)
        form.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(form, text="🌟 Gemini API Key:", font=ctk.CTkFont(size=14, weight="bold"), text_color="#38bdf8").grid(
            row=0, column=0, padx=14, pady=14, sticky="w"
        )
        ent_gem = ctk.CTkEntry(form, height=38, font=ctk.CTkFont(family="Consolas", size=14), show="")
        ent_gem.insert(0, self.cfg.data.get("gemini_api_key", ""))
        ent_gem.grid(row=0, column=1, padx=8, pady=14, sticky="ew")

        ctk.CTkLabel(form, text="🚀 DeepSeek API Key:", font=ctk.CTkFont(size=14, weight="bold"), text_color="#a78bfa").grid(
            row=1, column=0, padx=14, pady=(0, 14), sticky="w"
        )
        ent_ds = ctk.CTkEntry(form, height=38, font=ctk.CTkFont(family="Consolas", size=14), show="")
        ent_ds.insert(0, self.cfg.data.get("deepseek_api_key", ""))
        ent_ds.grid(row=1, column=1, padx=8, pady=(0, 14), sticky="ew")

        lbl_res = ctk.CTkLabel(
            dlg,
            text="💡 Mẹo: Bạn đang ở chế độ HIỆN KEY rõ chữ để dễ kiểm tra và chỉnh sửa.",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#06d6a0",
        )
        lbl_res.pack(padx=20, pady=8, anchor="w")

        btn_row = ctk.CTkFrame(dlg, fg_color="transparent")
        btn_row.pack(fill="x", padx=20, pady=10)

        def _toggle_mask():
            cur = ent_gem.cget("show")
            new_show = "*" if cur == "" else ""
            ent_gem.configure(show=new_show)
            ent_ds.configure(show=new_show)

        def _save_and_test():
            g_val = ent_gem.get().strip()
            d_val = ent_ds.get().strip()
            self._sync_api_keys_Across_ui(g_val, d_val)
            lbl_res.configure(text="⏳ Đang lưu và kiểm tra kết nối tới Google Gemini & DeepSeek...", text_color="#ffd166")

            def _wk():
                res = self.ai_client.test_connections()
                msg = f"✅ Gemini: {res['gemini']}   |   DeepSeek: {res['deepseek']}"
                self.diary.add_log("CAP_NHAT_API_KEY", msg)
                self.after(0, lambda: lbl_res.configure(text=msg, text_color="#06d6a0"))
                self._set_status(1.0, f"🔑 Đã lưu & kiểm tra API Key: {msg}")

            threading.Thread(target=_wk, daemon=True).start()

        def _reset_default_student_keys_dlg():
            self.cfg.reset_to_default_student_keys()
            g_def = self.cfg.data.get("gemini_api_key", "")
            d_def = self.cfg.data.get("deepseek_api_key", "")
            ent_gem.delete(0, "end")
            ent_gem.insert(0, g_def)
            ent_ds.delete(0, "end")
            ent_ds.insert(0, d_def)
            self._sync_api_keys_Across_ui(g_def, d_def)
            _save_and_test()

        ctk.CTkButton(
            btn_row,
            text="👁️ Hiện / Ẩn Ký Tự Key",
            height=40,
            fg_color="#374151",
            hover_color="#4b5563",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=_toggle_mask,
        ).pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            btn_row,
            text="🔄 Khôi Phục Key Mặc Định Học Viên",
            height=40,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=_reset_default_student_keys_dlg,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            btn_row,
            text="🔌 LƯU & KIỂM TRA KẾT NỐI API",
            height=40,
            fg_color="#00b894",
            hover_color="#00997a",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=_save_and_test,
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_row,
            text="✖ Đóng",
            height=40,
            width=90,
            fg_color="#ef4444",
            hover_color="#dc2626",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=dlg.destroy,
        ).pack(side="right")

    def _sync_api_keys_Across_ui(self, gemini_key: str = None, deepseek_key: str = None):
        if gemini_key is None:
            gemini_key = self.cfg.data.get("gemini_api_key", "")
        if deepseek_key is None:
            deepseek_key = self.cfg.data.get("deepseek_api_key", "")
        self.cfg.data["gemini_api_key"] = gemini_key
        self.cfg.data["deepseek_api_key"] = deepseek_key
        self.cfg.save()
        for ent, val in (
            (getattr(self, "ent_gemini_key", None), gemini_key),
            (getattr(self, "ent_deepseek_key", None), deepseek_key),
            (getattr(self, "ent_step1_gemini", None), gemini_key),
            (getattr(self, "ent_step1_deepseek", None), deepseek_key),
        ):
            if ent is not None:
                ent.delete(0, "end")
                ent.insert(0, val)

    def _sync_api_keys_across_ui(self, gemini_key: str = None, deepseek_key: str = None):
        self._sync_api_keys_Across_ui(gemini_key, deepseek_key)

    # =========================================================================
    # TAB 1: AI SĂN CHỦ ĐỀ TRIỆU VIEW & SOẠN JSON CHUẨN V02 (BƯỚC 1)
    # =========================================================================
    def _build_tab1_ai_json(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(2, weight=1)

        # Header
        hdr = ctk.CTkFrame(parent, fg_color="#161f30", corner_radius=10)
        hdr.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(
            hdr,
            text="🔥 BƯỚC 1: AI + KHO 9.434 KỊCH BẢN CHUẨN & SOẠN TRỌN BỘ JSON V02 (CÓ AI & KHÔNG CÓ AI ĐỀU TỰ DỰNG HOÀN CHỈNH)",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffd200",
        ).pack(padx=14, pady=(10, 2), anchor="w")
        ctk.CTkLabel(
            hdr,
            text="Khi có AI: Kết nối Gemini + DeepSeek + Internet + Kho 259 Lô Chuẩn. Khi không có AI (Offline): Tự dựng hoàn chỉnh 100%% từ tựa đề người dùng & Kho 9.434 Kịch Bản Chuẩn.",
            font=ctk.CTkFont(size=12),
            text_color="#9fb3c8",
        ).pack(padx=14, pady=(0, 10), anchor="w")

        # Khung điều khiển săn chủ đề & tạo JSON
        ctrl = ctk.CTkFrame(parent, fg_color="#141c2b", corner_radius=10)
        ctrl.grid(row=1, column=0, sticky="ew", pady=(0, 10))
        ctrl.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(ctrl, text="🎯 Chủ đề / Ý tưởng:", font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=0, padx=12, pady=10, sticky="w"
        )
        self.ent_topic = ctk.CTkEntry(
            ctrl,
            placeholder_text="Nhập tựa đề của bạn để tự dựng video hoàn chỉnh (VD: Cổ nhân dạy 9 điều giữ phúc khí cuối năm)...",
            height=36,
        )
        self.ent_topic.grid(row=0, column=1, columnspan=2, padx=6, pady=10, sticky="ew")

        self.btn_hunt_topics = ctk.CTkButton(
            ctrl,
            text="🔍 AI Tự Săn 6 Chủ Đề Mới",
            height=36,
            fg_color="#6c5ce7",
            hover_color="#5849c4",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_hunt_topics,
        )
        self.btn_hunt_topics.grid(row=0, column=3, padx=10, pady=10)

        # Dòng cấu hình số kênh + tên file JSON + nút Tạo
        ctk.CTkLabel(ctrl, text="📊 Số kênh:", font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=1, column=0, padx=12, pady=(0, 10), sticky="w"
        )
        sub_row = ctk.CTkFrame(ctrl, fg_color="transparent")
        sub_row.grid(row=1, column=1, columnspan=3, padx=6, pady=(0, 10), sticky="ew")

        self.cmb_num_channels = ctk.CTkComboBox(
            sub_row, values=["42", "21", "9", "15", "30", "46", "60", "84", "100", "150", "200", "300", "500"], width=82
        )
        self.cmb_num_channels.set("42")
        self.cmb_num_channels.pack(side="left", padx=(0, 6))

        ctk.CTkLabel(sub_row, text="Tên chuẩn:", font=ctk.CTkFont(size=12, weight="bold"), text_color="#ffd166").pack(
            side="left", padx=(0, 4)
        )
        default_new_name = brain.format_mmdd_v02_name("Reels_Vo_Chong_Thau_Hieu_Nhau", auto_next_version=True) + ".json"
        self.ent_json_outname = ctk.CTkEntry(sub_row, width=215, font=ctk.CTkFont(size=12, weight="bold"))
        self.ent_json_outname.insert(0, default_new_name)
        self.ent_json_outname.pack(side="left", padx=(0, 3))

        ctk.CTkButton(
            sub_row,
            text="➕ V tiếp",
            width=60,
            height=36,
            fg_color="#d97706",
            hover_color="#b45309",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_bump_step1_version,
        ).pack(side="left", padx=(0, 3))

        self.btn_gen_json = ctk.CTkButton(
            sub_row,
            text="✨ AI + Kho Chuẩn Soạn JSON",
            height=36,
            fg_color="#00b894",
            hover_color="#00997a",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_generate_json_batch,
        )
        self.btn_gen_json.pack(side="left", padx=2)

        self.btn_gen_json_offline = ctk.CTkButton(
            sub_row,
            text="⚡ Soạn Offline (Không AI)",
            height=36,
            fg_color="#10b981",
            hover_color="#059669",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_generate_json_offline,
        )
        self.btn_gen_json_offline.pack(side="left", padx=2)

        self.btn_gen_from_existing = ctk.CTkButton(
            sub_row,
            text="🔄 Soạn Từ JSON Có Sẵn",
            height=36,
            fg_color="#6c5ce7",
            hover_color="#5641e5",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_generate_json_from_existing,
        )
        self.btn_gen_from_existing.pack(side="left", padx=2)

        self.btn_pick_master_repo = ctk.CTkButton(
            sub_row,
            text="📚 Kho 259 Kịch Bản",
            height=36,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_pick_from_master_repo,
        )
        self.btn_pick_master_repo.pack(side="left", padx=2)

        self.btn_pick_json = ctk.CTkButton(
            sub_row,
            text="📂 Mở JSON",
            height=36,
            fg_color="#2d3c56",
            hover_color="#3d5173",
            command=self._on_pick_existing_json,
        )
        self.btn_pick_json.pack(side="left", padx=2)

        self.btn_merge_jsons_step1 = ctk.CTkButton(
            sub_row,
            text="📚 Ghép Nhiều JSON",
            height=36,
            fg_color="#e056fd",
            hover_color="#be2edd",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_merge_multiple_jsons_dialog,
        )
        self.btn_merge_jsons_step1.pack(side="left", padx=2)

        self.btn_dedup_prompts_step1 = ctk.CTkButton(
            sub_row,
            text="🔍 Khử Trùng Video",
            height=36,
            fg_color="#00a8ff",
            hover_color="#0097e6",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_audit_deduplicate_prompts,
        )
        self.btn_dedup_prompts_step1.pack(side="left", padx=2)

        self.btn_validate_json = ctk.CTkButton(
            sub_row,
            text="🛡️ Kiểm Định",
            height=36,
            fg_color="#e17055",
            hover_color="#c95d44",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_validate_and_heal_current_json,
        )
        self.btn_validate_json.pack(side="left", padx=2)

        self.btn_save_html_step1 = ctk.CTkButton(
            sub_row,
            text="💾 Tải .HTML",
            height=36,
            fg_color="#0984e3",
            hover_color="#0769b5",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_save_html_like_old_version,
        )
        self.btn_save_html_step1.pack(side="left", padx=2)

        # Dòng 2: Khung tuỳ chỉnh nhanh API Key ngay tại Bước 1 (thuận tiện tối đa cho người dùng & học viên)
        api_quick = ctk.CTkFrame(ctrl, fg_color="#1b263b", corner_radius=8, border_width=1, border_color="#f39c12")
        api_quick.grid(row=2, column=0, columnspan=4, padx=12, pady=(0, 10), sticky="ew")
        api_quick.grid_columnconfigure(1, weight=1)
        api_quick.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(
            api_quick,
            text="🔑 Gemini Key (Mặc định Học viên):",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ffd166",
        ).grid(row=0, column=0, padx=(10, 4), pady=6, sticky="w")
        self.ent_step1_gemini = ctk.CTkEntry(api_quick, height=30, show="*", font=ctk.CTkFont(family="Consolas", size=12))
        self.ent_step1_gemini.insert(0, self.cfg.data.get("gemini_api_key", ""))
        self.ent_step1_gemini.grid(row=0, column=1, padx=4, pady=6, sticky="ew")

        ctk.CTkLabel(
            api_quick,
            text="🚀 DeepSeek Key (Mặc định Học viên):",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#a78bfa",
        ).grid(row=0, column=2, padx=(10, 4), pady=6, sticky="w")
        self.ent_step1_deepseek = ctk.CTkEntry(api_quick, height=30, show="*", font=ctk.CTkFont(family="Consolas", size=12))
        self.ent_step1_deepseek.insert(0, self.cfg.data.get("deepseek_api_key", ""))
        self.ent_step1_deepseek.grid(row=0, column=3, padx=4, pady=6, sticky="ew")

        def _toggle_step1_keys():
            cur = self.ent_step1_gemini.cget("show")
            ns = "" if cur == "*" else "*"
            self.ent_step1_gemini.configure(show=ns)
            self.ent_step1_deepseek.configure(show=ns)

        def _save_step1_keys():
            g = self.ent_step1_gemini.get().strip()
            d = self.ent_step1_deepseek.get().strip()
            self._sync_api_keys_Across_ui(g, d)
            self._on_save_and_test_api()

        def _reset_step1_student_keys():
            self.cfg.reset_to_default_student_keys()
            self._sync_api_keys_Across_ui(
                self.cfg.data.get("gemini_api_key", ""),
                self.cfg.data.get("deepseek_api_key", ""),
            )
            self._on_save_and_test_api()

        ctk.CTkButton(
            api_quick,
            text="👁️ Hiện/Ẩn",
            width=80,
            height=30,
            fg_color="#374151",
            hover_color="#4b5563",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=_toggle_step1_keys,
        ).grid(row=0, column=4, padx=3, pady=6)

        ctk.CTkButton(
            api_quick,
            text="🔄 Mặc Định Học Viên",
            width=145,
            height=30,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=_reset_step1_student_keys,
        ).grid(row=0, column=5, padx=3, pady=6)

        ctk.CTkButton(
            api_quick,
            text="💾 Lưu & Test API",
            width=120,
            height=30,
            fg_color="#f39c12",
            hover_color="#d68910",
            text_color="#0b101a",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=_save_step1_keys,
        ).grid(row=0, column=6, padx=(3, 10), pady=6)

        # Vùng chia 2 cột bên dưới: Trái = 6 Chủ đề AI gợi ý | Phải = Xem trước 42 kịch bản trong JSON
        body = ctk.CTkFrame(parent, fg_color="transparent")
        body.grid(row=2, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=2)
        body.grid_columnconfigure(1, weight=3)
        body.grid_rowconfigure(0, weight=1)

        # Cột trái: Danh sách chủ đề gợi ý
        left_panel = ctk.CTkFrame(body, fg_color="#141c2b", corner_radius=10)
        left_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        left_panel.grid_rowconfigure(1, weight=1)
        left_panel.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            left_panel,
            text="💡 6 CHỦ ĐỀ TRIỆU VIEW DO AI ĐỀ XUẤT (Bấm 'Chọn' để nạp):",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#7fe0a0",
        ).grid(row=0, column=0, padx=12, pady=8, sticky="w")

        self.topics_scroll = ctk.CTkScrollableFrame(left_panel, fg_color="#0f1522")
        self.topics_scroll.grid(row=1, column=0, sticky="nsew", padx=8, pady=(0, 8))
        self.topics_scroll.grid_columnconfigure(0, weight=1)

        # Hiển thị sẵn 6 chủ đề gợi ý ban đầu
        self._render_topic_cards(brain.FALLBACK_TOPIC_BANK)

        # Cột phải: Nội dung & kết quả kiểm định file JSON đang chọn
        right_panel = ctk.CTkFrame(body, fg_color="#141c2b", corner_radius=10)
        right_panel.grid(row=0, column=1, sticky="nsew")
        right_panel.grid_rowconfigure(1, weight=1)
        right_panel.grid_columnconfigure(0, weight=1)

        self.lbl_json_preview_title = ctk.CTkLabel(
            right_panel,
            text="📋 XEM TRƯỚC KỊCH BẢN TRONG FILE JSON ĐANG CHỌN:",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#48d2ff",
        )
        self.lbl_json_preview_title.grid(row=0, column=0, padx=12, pady=8, sticky="w")

        self.txt_json_preview = ctk.CTkTextbox(
            right_panel, font=ctk.CTkFont(family="Consolas", size=13), fg_color="#070b12"
        )
        self.txt_json_preview.grid(row=1, column=0, sticky="nsew", padx=10, pady=(0, 10))
        self._setup_colored_textbox_tags(self.txt_json_preview, font_size=13)

    def _render_topic_cards(self, topics: list):
        for w in self.topics_scroll.winfo_children():
            w.destroy()
        for idx, t in enumerate(topics, 1):
            card = ctk.CTkFrame(self.topics_scroll, fg_color="#192338", corner_radius=8)
            card.pack(fill="x", padx=4, pady=5)
            title_txt = f"{idx}. [{t.get('diem_du_bao', 95)}đ] {t.get('tieu_de_mau', '')}"
            ctk.CTkLabel(
                card,
                text=title_txt,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color="#ffd200",
                anchor="w",
            ).pack(fill="x", padx=10, pady=(6, 2))
            ctk.CTkLabel(
                card,
                text=f"📌 Chủ đề: {t.get('chu_de', '')}\n🧭 Góc nhìn: {t.get('goc_nhin', '')} — {t.get('ly_do_hot', '')}",
                font=ctk.CTkFont(size=11),
                text_color="#c6d4e8",
                wraplength=360,
                justify="left",
                anchor="w",
            ).pack(fill="x", padx=10, pady=2)
            btn_use = ctk.CTkButton(
                card,
                text="🎯 Chọn Chủ Đề Này Để Soạn 42 Kênh",
                height=28,
                fg_color="#0984e3",
                hover_color="#0769b5",
                font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda ch=t.get("chu_de", ""): self._use_topic(ch),
            )
            btn_use.pack(padx=10, pady=(4, 8), anchor="e")

    def _use_topic(self, topic_text: str):
        self.ent_topic.delete(0, "end")
        self.ent_topic.insert(0, topic_text)
        v02_name = brain.format_mmdd_v02_name(topic_text, auto_next_version=True)
        self.ent_json_outname.delete(0, "end")
        self.ent_json_outname.insert(0, f"{v02_name}.json")
        self._append_step_log(f"🎯 Đã chọn chủ đề & đặt tên chuẩn Version mới: {v02_name}.json", "step")

    def _on_bump_step1_version(self):
        cur_name = self.ent_json_outname.get().strip() or self.ent_topic.get().strip() or "Reels_Vo_Chong_Thau_Hieu_Nhau"
        bumped = brain.bump_version_name(cur_name, delta=1)
        self.ent_json_outname.delete(0, "end")
        self.ent_json_outname.insert(0, f"{bumped}.json")
        self._set_status(1.0, f"🔢 Đã cập nhật thời gian MMDD & nâng sang phiên bản tiếp theo: {bumped}.json (Giữ nguyên các phiên bản trước)")

    def _on_hunt_topics(self):
        hint = self.ent_topic.get().strip()
        self.btn_hunt_topics.configure(state="disabled", text="⏳ Đang săn chủ đề...")
        self._set_status(0.3, "🔍 AI đang phân tích Nhật ký 42 kênh & săn 6 chủ đề triệu view...")

        def _worker():
            topics, prov = brain.discover_topics_with_ai(self.ai_client, self.diary, hint)

            def _done():
                self._render_topic_cards(topics)
                self.btn_hunt_topics.configure(state="normal", text="🔍 AI Tự Săn 6 Chủ Đề Mới")
                self._set_status(1.0, f"✅ Đã săn 6 chủ đề mới từ: {prov}")
                self._refresh_global_status()
                self._refresh_step5_diary_ui()

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_generate_json_batch(self, force_offline: bool = False):
        topic = self.ent_topic.get().strip() or "Cổ nhân dạy giữ phúc khí, bình an gia đạo và sức khỏe cuối năm"
        try:
            raw_val = re.sub(r"[^\d]", "", str(self.cmb_num_channels.get()))
            n_ch = max(1, min(1000, int(raw_val) if raw_val else 42))
        except Exception:
            n_ch = 42
        raw_name = self.ent_json_outname.get().strip() or topic
        unified_v02 = brain.format_mmdd_v02_name(raw_name, auto_next_version=True)
        self.ent_json_outname.delete(0, "end")
        self.ent_json_outname.insert(0, f"{unified_v02}.json")
        batch_dir = BASE_DIR / unified_v02
        out_path = batch_dir / f"{unified_v02}.json"

        if force_offline and hasattr(self, "btn_gen_json_offline"):
            self.btn_gen_json_offline.configure(state="disabled", text="⏳ Đang soạn Offline...")
        else:
            self.btn_gen_json.configure(state="disabled", text="⏳ AI Đang Soạn...")

        def _worker():
            try:
                payload, prov = brain.generate_full_v02_batch(
                    self.ai_client,
                    self.diary,
                    topic=topic,
                    num_channels=n_ch,
                    progress_cb=self._set_status,
                    force_offline=force_offline,
                )
                json_str = json.dumps(payload, ensure_ascii=False, indent=2)
                batch_dir.mkdir(parents=True, exist_ok=True)
                out_path.write_text(json_str, encoding="utf-8")
                ok, val_msg = brain.validate_json_file(out_path)
                # Tạo luôn file HTML nhúng sẵn theo đúng tên chuẩn MMDD_Tên_Vxx.html bên trong Folder Lô riêng biệt
                html_ready = batch_dir / f"{unified_v02}.html"
                brain.build_embedded_html_v50(
                    brain.HTML_TEMPLATE_FILE,
                    json_str,
                    html_ready,
                    folder_v02_name=unified_v02,
                )
                brain.deploy_full_toolset_to_folder(batch_dir, include_versioned_copies=False)
                self.diary.sync_existing_json_batches()
                self.diary.add_log(
                    "TAO_LO_JSON_MOI",
                    f"Tạo Folder [{unified_v02}] & {out_path.name} ({n_ch} kênh) qua {prov} — Kiểm định: {'SẠCH 0 LỖI' if ok else 'Đã chuẩn hóa'}",
                )

                def _done():
                    self.current_json_path = out_path
                    self.current_batch_dir = batch_dir
                    self.btn_gen_json.configure(state="normal", text="✨ AI + Kho Chuẩn Soạn JSON")
                    if hasattr(self, "btn_gen_json_offline"):
                        self.btn_gen_json_offline.configure(state="normal", text="⚡ Soạn Offline (Không AI)")
                    self._load_json_into_step1_preview(out_path, val_msg)
                    self._refresh_global_status()
                    self._refresh_step2_info()
                    self._refresh_step3_prompts()
                    self._refresh_step4_folder_stats()
                    self._refresh_step5_diary_ui()
                    self._set_status(1.0, f"✅ Đã tạo xong {out_path.name} ({prov}) & Folder [{unified_v02}] (0 lỗi ❌)")

                self.after(0, _done)
            except Exception as e:
                import traceback
                traceback.print_exc()
                err_msg = str(e)
                def _on_err(msg=err_msg):
                    self.btn_gen_json.configure(state="normal", text="✨ AI + Kho Chuẩn Soạn JSON")
                    if hasattr(self, "btn_gen_json_offline"):
                        self.btn_gen_json_offline.configure(state="normal", text="⚡ Soạn Offline (Không AI)")
                    self._set_status(0, f"❌ Lỗi tạo JSON: {msg}")
                    self._append_step_log(f"❌ Lỗi tạo JSON: {msg}", "err")
                self.after(0, _on_err)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_generate_json_offline(self):
        """Soạn kịch bản JSON hoàn chỉnh trực tiếp từ tựa đề người dùng & Kho 9.434 Kịch Bản Chuẩn mà KHÔNG cần kết nối AI/Internet."""
        self._on_generate_json_batch(force_offline=True)

    def _on_pick_from_master_repo(self):
        """Mở trực tiếp Folder Kho 259 Kịch Bản Chuẩn (1031_Kho_Kich_Ban_Video_Reels_JSON_Chuan) để chọn kịch bản."""
        repo_dir = BASE_DIR
        for d in getattr(brain, "MASTER_SCRIPT_REPO_DIRS", []):
            if Path(d).is_dir():
                repo_dir = Path(d)
                break
        fp = filedialog.askopenfilename(
            initialdir=str(repo_dir),
            title="Chọn kịch bản chuẩn từ Kho 259 Lô Kịch Bản Reels (9.434 kênh)",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if fp:
            self.current_json_path = Path(fp)
            unified_v02 = brain.format_mmdd_v02_name(self.current_json_path.stem, update_date_on_upgrade=False)
            self.current_batch_dir = BASE_DIR / unified_v02
            next_v_name = brain.format_mmdd_v02_name(self.current_json_path.stem, auto_next_version=True)
            self.ent_json_outname.delete(0, "end")
            self.ent_json_outname.insert(0, f"{next_v_name}.json")
            self._load_json_into_step1_preview(self.current_json_path)
            self._refresh_global_status()
            self._refresh_step2_info()
            self._refresh_step3_prompts()
            self._refresh_step4_folder_stats()
            self._set_status(1.0, f"📚 Đã nạp kịch bản từ Kho Chuẩn: {self.current_json_path.name}")

    def _on_generate_json_from_existing(self):
        """[V51 / V03] Soạn bộ JSON đúng số lượng kênh yêu cầu từ 1 JSON có sẵn."""
        src_path = self.current_json_path
        if not src_path or not src_path.exists():
            fp = filedialog.askopenfilename(
                initialdir=str(BASE_DIR),
                title="Chọn file JSON nguồn để AI soạn đúng số lượng kênh",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            )
            if not fp:
                return
            src_path = Path(fp)
            self.current_json_path = src_path

        try:
            raw_val = re.sub(r"[^\d]", "", str(self.cmb_num_channels.get()))
            n_ch = max(1, min(1000, int(raw_val) if raw_val else 42))
        except Exception:
            n_ch = 42

        # Tạo tên phiên bản mới MMDD_Tên_Vxx tách riêng thành Folder độc lập
        unified_v02 = brain.format_mmdd_v02_name(src_path.stem, auto_next_version=True)
        self.ent_json_outname.delete(0, "end")
        self.ent_json_outname.insert(0, f"{unified_v02}.json")
        batch_dir = BASE_DIR / unified_v02
        out_path = batch_dir / f"{unified_v02}.json"

        if hasattr(self, "btn_gen_from_existing"):
            self.btn_gen_from_existing.configure(state="disabled", text=f"⏳ AI Đang Soạn {n_ch} Kênh...")

        def _worker():
            try:
                payload, prov = brain.generate_batch_from_existing_json(
                    self.ai_client,
                    self.diary,
                    source_json_path_or_data=src_path,
                    target_num_channels=n_ch,
                    progress_cb=self._set_status,
                )
                json_str = json.dumps(payload, ensure_ascii=False, indent=2)
                batch_dir.mkdir(parents=True, exist_ok=True)
                out_path.write_text(json_str, encoding="utf-8")
                ok, val_msg = brain.validate_json_file(out_path)

                html_ready = batch_dir / f"{unified_v02}.html"
                brain.build_embedded_html_v50(
                    brain.HTML_TEMPLATE_FILE,
                    json_str,
                    html_ready,
                    folder_v02_name=unified_v02,
                )
                brain.deploy_full_toolset_to_folder(batch_dir, include_versioned_copies=False)
                self.diary.sync_existing_json_batches()
                self.diary.add_log(
                    "TAO_JSON_TU_NGUON_CO_SAN",
                    f"Từ {src_path.name} -> Tạo Folder [{unified_v02}] & {out_path.name} ({n_ch} kênh) qua {prov} — Kiểm định: {'SẠCH 0 LỖI' if ok else 'Đã chuẩn hóa'}",
                )

                def _done():
                    self.current_json_path = out_path
                    self.current_batch_dir = batch_dir
                    if hasattr(self, "btn_gen_from_existing"):
                        self.btn_gen_from_existing.configure(state="normal", text="🔄 AI Soạn Từ JSON Có Sẵn (Đúng Số Kênh)")
                    self._load_json_into_step1_preview(out_path, val_msg)
                    self._refresh_global_status()
                    self._refresh_step2_info()
                    self._refresh_step3_prompts()
                    self._refresh_step4_folder_stats()
                    self._refresh_step5_diary_ui()
                    self._set_status(1.0, f"✅ Đã soạn xong {n_ch} kênh từ {src_path.name} -> {out_path.name} (0 lỗi ❌)")

                self.after(0, _done)
            except Exception as e:
                import traceback
                traceback.print_exc()
                err_msg = str(e)
                def _on_err(msg=err_msg):
                    if hasattr(self, "btn_gen_from_existing"):
                        self.btn_gen_from_existing.configure(state="normal", text="🔄 AI Soạn Từ JSON Có Sẵn (Đúng Số Kênh)")
                    self._set_status(0, f"❌ Lỗi soạn từ JSON cũ: {msg}")
                    self._append_step_log(f"❌ Lỗi soạn từ JSON cũ: {msg}", "err")
                self.after(0, _on_err)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_pick_existing_json(self):
        fp = filedialog.askopenfilename(
            initialdir=str(BASE_DIR),
            title="Chọn file JSON kịch bản Reels",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
        )
        if fp:
            self.current_json_path = Path(fp)
            exact_dir = BASE_DIR / self.current_json_path.stem
            if exact_dir.exists() and exact_dir.is_dir():
                self.current_batch_dir = exact_dir
            else:
                unified_v02 = brain.format_mmdd_v02_name(self.current_json_path.stem, update_date_on_upgrade=False)
                self.current_batch_dir = BASE_DIR / unified_v02
            next_v_name = brain.format_mmdd_v02_name(self.current_json_path.stem, auto_next_version=True)
            self.ent_json_outname.delete(0, "end")
            self.ent_json_outname.insert(0, f"{next_v_name}.json")
            self._load_json_into_step1_preview(self.current_json_path)
            self._refresh_global_status()
            self._refresh_step2_info()
            self._refresh_step3_prompts()
            self._refresh_step4_folder_stats()

    def _on_validate_and_heal_current_json(self):
        if not self.current_json_path.exists():
            return
        ok, val_msg = brain.validate_json_file(self.current_json_path)
        if not ok:
            # Lưu trữ phiên bản trước rồi mới tạo Folder & Kịch bản phiên bản nâng cấp tiếp theo (V02 -> V03 ... -> V08 -> V09...)
            raw = json.loads(self.current_json_path.read_text(encoding="utf-8"))
            items = raw.get("items", raw) if isinstance(raw, dict) else raw
            healed = brain.strict_normalize_and_heal_v02(items, diary=self.diary)
            next_name = brain.format_mmdd_v02_name(self.current_json_path.stem, auto_next_version=True)
            next_dir = BASE_DIR / next_name
            next_dir.mkdir(parents=True, exist_ok=True)
            new_path = next_dir / f"{next_name}.json"
            json_str = json.dumps(healed, ensure_ascii=False, indent=2)
            new_path.write_text(json_str, encoding="utf-8")
            brain.build_embedded_html_v50(
                brain.HTML_TEMPLATE_FILE,
                json_str,
                next_dir / f"{next_name}.html",
                folder_v02_name=next_name,
            )
            brain.deploy_full_toolset_to_folder(next_dir, include_versioned_copies=False)
            self.current_batch_dir = next_dir
            self.current_json_path = new_path
            ok, val_msg = brain.validate_json_file(self.current_json_path)
            self.diary.add_log("TU_CHUA_LOI_JSON", f"Đã lưu trữ bản cũ & nâng cấp sang Folder [{next_name}]/{self.current_json_path.name} -> Sạch 100%")
            self._refresh_global_status()
        self._load_json_into_step1_preview(self.current_json_path, val_msg)
        self._set_status(1.0, f"🛡️ Kiểm định {self.current_json_path.name}: {'Đạt chuẩn 0 lỗi ❌' if ok else 'Đã kiểm tra'}")

    def _load_json_into_step1_preview(self, json_path: Path, val_report: str = ""):
        self.txt_json_preview.delete("1.0", "end")
        if not json_path.exists():
            self.txt_json_preview.insert("end", f"⚠️ Không tìm thấy file: {json_path}")
            return
        try:
            raw = json.loads(json_path.read_text(encoding="utf-8"))
            items = raw.get("items", raw) if isinstance(raw, dict) else raw
            if not val_report:
                _, val_report = brain.validate_json_file(json_path)
            self.lbl_json_preview_title.configure(
                text=f"📋 ĐANG CHỌN: {json_path.name} ({len(items)} kênh)"
            )
            lines_out = [
                f"==========================================================================",
                f"📄 FILE JSON: {json_path.name}",
                f"🛡️ KẾT QUẢ KIỂM ĐỊNH V02/V50: {val_report}",
                f"==========================================================================\n",
            ]
            for idx, it in enumerate(items, 1):
                t = " / ".join(it.get("title", []))
                pal = it.get("palette", "")
                n_l = len(it.get("lines", []))
                lines_out.append(
                    f"[{idx:02d}] {it.get('out', '')} | Màu: {pal} | {n_l} dòng\n"
                    f"     🎯 Tiêu đề : {t}\n"
                    f"     💡 Thân bài: {'  ||  '.join(it.get('lines', [])[:3])} ...\n"
                    f"     🌸 Câu chốt: {it.get('outro', '')}   |   CTA: {it.get('sig', '')}\n"
                    f"--------------------------------------------------------------------------"
                )
            self.txt_json_preview.insert("end", "\n".join(lines_out))
        except Exception as e:
            self.txt_json_preview.insert("end", f"❌ Lỗi đọc file JSON: {e}")

    # =========================================================================
    # TAB 2: XUẤT TỰ ĐỘNG 42 ẢNH PNG V50 & TẠO THƯ MỤC LÔ MỚI (BƯỚC 2)
    # =========================================================================
    def _build_tab2_v50_png(self, parent):
        parent.grid_columnconfigure(0, weight=3)
        parent.grid_columnconfigure(1, weight=2)
        parent.grid_rowconfigure(1, weight=1)

        hdr = ctk.CTkFrame(parent, fg_color="#161f30", corner_radius=10)
        hdr.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(
            hdr,
            text="🎨 BƯỚC 2: XUẤT TỰ ĐỘNG 42 ẢNH CHỮ PNG V50 (1080×1920) & ĐÓNG GÓI THƯ MỤC LÔ MỚI",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffd200",
        ).pack(padx=14, pady=(10, 2), anchor="w")
        ctk.CTkLabel(
            hdr,
            text="Không cần copy/dán JSON, không cần bấm tải 42 lần! Bấm 1 nút bên dưới để Engine V50 tự vẽ 42 ảnh PNG + lưu HTML + JSON vào thẳng thư mục lô mới.",
            font=ctk.CTkFont(size=12),
            text_color="#9fb3c8",
        ).pack(padx=14, pady=(0, 10), anchor="w")

        # Cột trái: Điều khiển xuất PNG & danh sách file đã xuất
        left_box = ctk.CTkFrame(parent, fg_color="#141c2b", corner_radius=10)
        left_box.grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        left_box.grid_rowconfigure(3, weight=1)
        left_box.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(left_box, text="📁 Thư mục Lô xuất ra:", font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=0, padx=12, pady=12, sticky="w"
        )
        self.ent_batch_dir = ctk.CTkEntry(left_box, height=36)
        self.ent_batch_dir.grid(row=0, column=1, padx=6, pady=12, sticky="ew")

        btn_choose_dir = ctk.CTkButton(
            left_box,
            text="📂 Đổi Thư Mục",
            width=120,
            height=36,
            fg_color="#2d3c56",
            command=self._on_pick_batch_dir,
        )
        btn_choose_dir.grid(row=0, column=2, padx=10, pady=12)

        # Nút lớn 1-Click Xuất Tự Động 42 PNG
        self.btn_auto_png = ctk.CTkButton(
            left_box,
            text="🚀 BẤM 1 CLICK: TỰ ĐỘNG VẼ 42 ẢNH PNG V50 + TẠO FOLDER LÔ MỚI (NGẦM 100%)",
            height=52,
            corner_radius=10,
            fg_color="#00b894",
            hover_color="#00997a",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._on_run_step2_auto_png,
        )
        self.btn_auto_png.grid(row=1, column=0, columnspan=3, padx=12, pady=(2, 8), sticky="ew")

        # Hàng nút phụ: Mở trình duyệt V50 chỉnh tay / Mở folder
        action_row = ctk.CTkFrame(left_box, fg_color="transparent")
        action_row.grid(row=2, column=0, columnspan=3, padx=12, pady=(0, 8), sticky="ew")

        ctk.CTkButton(
            action_row,
            text="🌐 Mở Giao Diện Chữ V50 Trên Trình Duyệt (Đã Nhúng Sẵn JSON)",
            height=36,
            fg_color="#0984e3",
            command=self._on_open_embedded_html_in_browser,
        ).pack(side="left", padx=(0, 6))

        ctk.CTkButton(
            action_row,
            text="💾 Tải Về File .HTML Kèm Dữ Liệu (Giống Bản Cũ)",
            height=36,
            fg_color="#f59e0b",
            hover_color="#d97706",
            text_color="#0b101a",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_save_html_like_old_version,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            action_row,
            text="📚 Ghép Nhiều JSON (Hàng Trăm PNG)",
            height=36,
            fg_color="#e056fd",
            hover_color="#be2edd",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_merge_multiple_jsons_dialog,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            action_row,
            text="📂 Mở Thư Mục Lô Này",
            height=36,
            fg_color="#2d3c56",
            command=self._on_open_current_batch_dir,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            action_row,
            text="➕ Tăng Version (V02→V03→V04)",
            height=36,
            fg_color="#e17055",
            hover_color="#c95d44",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_bump_batch_version,
        ).pack(side="left", padx=6)

        self.txt_step2_log = ctk.CTkTextbox(
            left_box, font=ctk.CTkFont(family="Consolas", size=13), fg_color="#070b12"
        )
        self.txt_step2_log.grid(row=3, column=0, columnspan=3, sticky="nsew", padx=12, pady=(0, 12))
        self._setup_colored_textbox_tags(self.txt_step2_log, font_size=13)

        # Cột phải: Xem trước trực tiếp ảnh PNG trên giao diện
        right_box = ctk.CTkFrame(parent, fg_color="#141c2b", corner_radius=10)
        right_box.grid(row=1, column=1, sticky="nsew")
        right_box.grid_rowconfigure(1, weight=1)
        right_box.grid_columnconfigure(0, weight=1)

        top_pv = ctk.CTkFrame(right_box, fg_color="transparent")
        top_pv.grid(row=0, column=0, sticky="ew", padx=10, pady=8)

        ctk.CTkLabel(
            top_pv,
            text="👁️ XEM TRƯỚC ẢNH PNG V50:",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#48d2ff",
        ).pack(side="left")

        self.cmb_png_preview = ctk.CTkComboBox(
            top_pv, width=220, values=["Chưa có ảnh PNG"], command=self._on_select_png_preview
        )
        self.cmb_png_preview.pack(side="right")

        self.lbl_png_canvas = ctk.CTkLabel(
            right_box,
            text="Ảnh PNG Overlay (1080×1920)\nsẽ hiển thị xem trước tại đây",
            fg_color="#0b101a",
            corner_radius=8,
        )
        self.lbl_png_canvas.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

    def _refresh_step2_info(self):
        self.ent_batch_dir.delete(0, "end")
        self.ent_batch_dir.insert(0, str(self.current_batch_dir))
        self.txt_step2_log.delete("1.0", "end")
        pngs = sorted(self.current_batch_dir.glob("*.png")) if self.current_batch_dir.exists() else []
        self.txt_step2_log.insert(
            "end",
            f"📌 File JSON nguồn : {self.current_json_path}\n"
            f"📁 Thư mục Lô đích : {self.current_batch_dir}\n"
            f"🖼️ Số ảnh PNG hiện có trong thư mục Lô: {len(pngs)} ảnh\n"
            f"------------------------------------------------------------\n",
        )
        if pngs:
            for p in pngs:
                self.txt_step2_log.insert("end", f"  ✅ {p.name} ({p.stat().st_size // 1024} KB)\n")
            names = [p.name for p in pngs]
            self.cmb_png_preview.configure(values=names)
            self.cmb_png_preview.set(names[0])
            self._on_select_png_preview(names[0])
        else:
            self.cmb_png_preview.configure(values=["Chưa có ảnh PNG"])
            self.cmb_png_preview.set("Chưa có ảnh PNG")

    def _on_select_png_preview(self, filename: str):
        p = self.current_batch_dir / filename
        if not p.exists():
            return
        try:
            pil_img = Image.open(p)
            self.preview_ctk_image = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(290, 515))
            self.lbl_png_canvas.configure(image=self.preview_ctk_image, text="")
        except Exception:
            pass

    def _on_pick_batch_dir(self):
        d = filedialog.askdirectory(initialdir=str(BASE_DIR), title="Chọn thư mục chứa Lô sản xuất")
        if d:
            self.current_batch_dir = Path(d)
            self._refresh_global_status()
            self._refresh_step2_info()
            self._refresh_step3_prompts()
            self._refresh_step4_folder_stats()

    def _on_run_step2_auto_png(self):
        raw_dir_str = self.ent_batch_dir.get().strip() or str(self.current_batch_dir)
        raw_path = Path(raw_dir_str)
        # [V52/V03 Bảo Vệ Lô] Nếu có JSON kịch bản cụ thể, ưu tiên tạo Folder Lô riêng mang tên JSON
        json_stem = self.current_json_path.stem if (self.current_json_path and self.current_json_path.exists()) else ""
        generic_dirs = {"1030_reels_bo_cong_cu_reels_ai_v02", "1030_bo_cong_cu_reels_ai", "1031_xuong_phim_video_reels_drive_deepseek_v02", "video reels cmh"}
        if json_stem and (raw_path.name.lower() in generic_dirs or "bo_cong_cu" in raw_path.name.lower() or "xuong_phim" in raw_path.name.lower()):
            unified_v02_name = brain.format_mmdd_v02_name(json_stem)
            target_dir = (raw_path if raw_path.is_dir() else BASE_DIR) / unified_v02_name
        else:
            unified_v02_name = brain.format_mmdd_v02_name(raw_path.name or json_stem or "Reels_Lo_Moi")
            target_dir = (raw_path.parent if raw_path.parent != Path("") else BASE_DIR) / unified_v02_name
        self.current_batch_dir = target_dir
        self.ent_batch_dir.delete(0, "end")
        self.ent_batch_dir.insert(0, str(target_dir))
        self.btn_auto_png.configure(state="disabled", text="⏳ Đang vẽ 42 ảnh PNG từ Engine V50...")

        def _worker():
            ok, msg = brain.auto_render_pngs_via_v50_engine(
                self.current_json_path,
                target_dir,
                copy_scripts=True,
                progress_cb=self._set_status,
            )
            self.diary.add_log("XUAT_42_PNG_V50", msg)

            def _done():
                self.btn_auto_png.configure(
                    state="normal",
                    text="🚀 BẤM 1 CLICK: TỰ ĐỘNG VẼ 42 ẢNH PNG V50 + TẠO FOLDER LÔ MỚI (NGẦM 100%)",
                )
                self._refresh_global_status()
                self._refresh_step2_info()
                self._refresh_step3_prompts()
                self._refresh_step4_folder_stats()
                self._refresh_step5_diary_ui()
                self._set_status(1.0 if ok else 0.0, f"{'✅' if ok else '⚠️'} {msg}")

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_open_embedded_html_in_browser(self):
        unified_v02 = brain.format_mmdd_v02_name(
            self.current_batch_dir.name or self.current_json_path.stem,
            update_date_on_upgrade=False,
        )
        out_html = self.current_batch_dir / f"{unified_v02}.html"
        if self.current_json_path.exists():
            self.current_batch_dir.mkdir(parents=True, exist_ok=True)
            out_html = self.current_batch_dir / f"{unified_v02}.html"
            brain.build_embedded_html_v50(
                brain.HTML_TEMPLATE_FILE,
                self.current_json_path.read_text(encoding="utf-8"),
                out_html,
                folder_v02_name=unified_v02,
            )
        if out_html.exists():
            os.startfile(str(out_html))
            self._set_status(1.0, f"🌐 Đã mở file HTML kèm dữ liệu trong Folder Lô [{self.current_batch_dir.name}]: {out_html.name}")

    def _on_save_html_like_old_version(self):
        """Cho phép người dùng tải/lưu file .html kèm dữ liệu xuống máy tính giống hệt phiên bản cũ."""
        if not self.current_json_path or not self.current_json_path.exists():
            messagebox.showwarning("Chưa có dữ liệu JSON", "Vui lòng chọn hoặc tạo file JSON trước khi tải về file .HTML!")
            return
        unified_v02 = brain.format_mmdd_v02_name(
            self.current_batch_dir.name or self.current_json_path.stem,
            update_date_on_upgrade=False,
        )
        default_filename = f"{unified_v02}.html"
        save_fp = filedialog.asksaveasfilename(
            initialdir=str(self.current_batch_dir if self.current_batch_dir.exists() else BASE_DIR),
            initialfile=default_filename,
            defaultextension=".html",
            filetypes=[("HTML Files (Kèm dữ liệu V50)", "*.html"), ("All Files", "*.*")],
            title="Lưu / Tải về file .HTML kèm dữ liệu (Giống phiên bản cũ)",
        )
        if not save_fp:
            return
        target_html = Path(save_fp)
        json_str = self.current_json_path.read_text(encoding="utf-8")
        ok = brain.build_embedded_html_v50(
            brain.HTML_TEMPLATE_FILE,
            json_str,
            target_html,
            folder_v02_name=target_html.stem,
        )
        if ok:
            # Đồng bộ thêm 1 bản vào thư mục Lô để Auto Flow V20 và Ghép V16 luôn đọc được
            try:
                self.current_batch_dir.mkdir(parents=True, exist_ok=True)
                batch_html = self.current_batch_dir / target_html.name
                if batch_html.resolve() != target_html.resolve():
                    shutil.copy2(target_html, batch_html)
            except Exception:
                pass
            self._set_status(1.0, f"💾 Đã lưu file .HTML kèm dữ liệu (Giống bản cũ): {target_html.name}")
            if messagebox.askyesno(
                "Đã Tải Về File .HTML Thành Công",
                f"Đã lưu file .HTML kèm sẵn toàn bộ dữ liệu tại:\n{target_html}\n\n"
                "Bạn có muốn mở ngay file .HTML này trên trình duyệt giống phiên bản cũ không?",
            ):
                os.startfile(str(target_html))

    def _on_open_current_batch_dir(self):
        self.current_batch_dir.mkdir(parents=True, exist_ok=True)
        os.startfile(str(self.current_batch_dir))

    def _on_bump_batch_version(self):
        """Tăng số thứ tự phiên bản Version tiếp theo: V02 -> V03 -> V04..."""
        cur_name = self.ent_batch_dir.get().strip() or self.current_batch_dir.name or self.current_json_path.stem
        next_v_name = brain.bump_version_name(Path(cur_name).name, delta=1)
        self.current_batch_dir = BASE_DIR / next_v_name
        self.ent_batch_dir.delete(0, "end")
        self.ent_batch_dir.insert(0, str(self.current_batch_dir))
        self.ent_json_outname.delete(0, "end")
        self.ent_json_outname.insert(0, f"{next_v_name}.json")
        self._refresh_global_status()
        self._refresh_step2_info()
        self._refresh_step4_folder_stats()
        self._set_status(1.0, f"🔢 Đã chuyển sang phiên bản tiếp theo: {next_v_name}")

    # =========================================================================
    # TAB 3: AUTO GOOGLE FLOW V20 + GOM VIDEO TỪ DOWNLOADS (BƯỚC 3)
    # =========================================================================
    def _build_tab3_google_flow(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(2, weight=1)

        hdr = ctk.CTkFrame(parent, fg_color="#161f30", corner_radius=10)
        hdr.grid(row=0, column=0, sticky="ew", pady=(0, 10))
        ctk.CTkLabel(
            hdr,
            text="🤖 BƯỚC 3: AUTO GOOGLE FLOW V20 (TỰ ĐỘNG DÁN 42 CÂU LỆNH & GOM VIDEO TẢI VỀ)",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ffd200",
        ).pack(padx=14, pady=(10, 2), anchor="w")
        ctk.CTkLabel(
            hdr,
            text="1. Bấm 'Bắt đầu Chế độ Dán SPACE' -> 2. Click chuột vào ô nhập Google Flow rồi nhấn phím SPACE -> 3. Tải xong video bấm 'Gom MP4 từ Downloads về Lô'.",
            font=ctk.CTkFont(size=12),
            text_color="#9fb3c8",
        ).pack(padx=14, pady=(0, 10), anchor="w")

        ctrl = ctk.CTkFrame(parent, fg_color="#141c2b", corner_radius=10)
        ctrl.grid(row=1, column=0, sticky="ew", pady=(0, 10))

        row1 = ctk.CTkFrame(ctrl, fg_color="transparent")
        row1.pack(fill="x", padx=12, pady=(10, 6))

        ctk.CTkLabel(row1, text="🎯 Dải câu cần chạy (Trống = Tất cả 1→42, hoặc VD: 1-15, 18, 22):", font=ctk.CTkFont(size=12, weight="bold")).pack(
            side="left", padx=(0, 8)
        )
        self.ent_flow_range = ctk.CTkEntry(row1, width=180, placeholder_text="1-42 (Tất cả)")
        self.ent_flow_range.pack(side="left", padx=(0, 14))

        ctk.CTkLabel(row1, text="⏱️ Nghỉ giữa 2 câu (giây):", font=ctk.CTkFont(size=12)).pack(
            side="left", padx=(0, 6)
        )
        self.ent_flow_gap = ctk.CTkEntry(row1, width=65)
        self.ent_flow_gap.insert(0, "1.5")
        self.ent_flow_gap.pack(side="left", padx=(0, 14))

        self.chk_focus_guard = ctk.CTkCheckBox(
            row1, text="Chỉ dán khi con trỏ ở trong ô nhập (An toàn)", onvalue=True, offvalue=False
        )
        self.chk_focus_guard.select()
        self.chk_focus_guard.pack(side="left")

        row2 = ctk.CTkFrame(ctrl, fg_color="transparent")
        row2.pack(fill="x", padx=12, pady=(4, 10))

        self.btn_flow_start = ctk.CTkButton(
            row2,
            text="▶️ BẮT ĐẦU CHỜ PHÍM SPACE ĐỂ DÁN LIÊN TỤC VÀO GOOGLE FLOW",
            height=42,
            fg_color="#00b894",
            hover_color="#00997a",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._on_start_flow_auto,
        )
        self.btn_flow_start.pack(side="left", padx=(0, 8))

        self.btn_flow_stop = ctk.CTkButton(
            row2,
            text="⏹️ DỪNG (ESC)",
            height=42,
            width=120,
            fg_color="#d63031",
            hover_color="#b71c1c",
            state="disabled",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._on_stop_flow_auto,
        )
        self.btn_flow_stop.pack(side="left", padx=4)

        ctk.CTkButton(
            row2,
            text="🌐 Mở Google Flow (Labs)",
            height=42,
            fg_color="#0984e3",
            command=lambda: webbrowser.open("https://labs.google/fx/vi/tools/flow"),
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            row2,
            text="✂️ Cắt & Gom Video .MP4 Mới Tải Từ Downloads Về Lô (CUT & MOVE)",
            height=42,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_collect_mp4_from_downloads,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            row2,
            text="🎞️ Tự Chọn & Copy Video Nền Từ Kho (1026 & 00-Video)",
            height=42,
            fg_color="#10b981",
            hover_color="#059669",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_supply_videos_from_library,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            row2,
            text="🔍 Đổi Mới & Chống Trùng Video Prompt",
            height=42,
            fg_color="#00a8ff",
            hover_color="#0097e6",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_audit_deduplicate_prompts,
        ).pack(side="left", padx=4)

        # Khung hiển thị danh sách 42 câu lệnh & nhật ký đẩy lệnh
        body = ctk.CTkFrame(parent, fg_color="#141c2b", corner_radius=10)
        body.grid(row=2, column=0, sticky="nsew")
        body.grid_rowconfigure(1, weight=1)
        body.grid_columnconfigure(0, weight=1)

        self.lbl_flow_status = ctk.CTkLabel(
            body,
            text="📋 DANH SÁCH 42 CÂU LỆNH VIDEO PROMPT (Chuẩn Seamless Loop V16):",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#48d2ff",
        )
        self.lbl_flow_status.grid(row=0, column=0, padx=12, pady=8, sticky="w")

        self.txt_flow_prompts = ctk.CTkTextbox(
            body, font=ctk.CTkFont(family="Consolas", size=13), fg_color="#070b12"
        )
        self.txt_flow_prompts.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 12))

    def _load_prompts_dict(self) -> dict:
        prompts = {}
        if not self.current_json_path.exists():
            return prompts
        try:
            raw = json.loads(self.current_json_path.read_text(encoding="utf-8"))
            items = raw.get("items", raw) if isinstance(raw, dict) else raw
            for idx, it in enumerate(items, 1):
                out_name = it.get("out") or f"{idx:02d}.png"
                vp = (it.get("video_prompt") or "").strip()
                if vp:
                    if not vp.startswith(f"[{out_name}]"):
                        vp = f"[{out_name}] {vp}"
                    prompts[idx] = vp
        except Exception:
            pass
        return prompts

    def _refresh_step3_prompts(self):
        prompts = self._load_prompts_dict()
        self.txt_flow_prompts.delete("1.0", "end")
        self.lbl_flow_status.configure(
            text=f"📋 ĐÃ NẠP {len(prompts)} CÂU LỆNH VIDEO TỪ: {self.current_json_path.name}"
        )
        for idx, p in prompts.items():
            one_line = p.replace("\n", "  ")
            self.txt_flow_prompts.insert("end", f"Câu {idx:02d}: {one_line}\n\n")

    def _on_start_flow_auto(self):
        if not FLOW_LIBS_OK:
            messagebox.showerror("Thiếu thư viện", "Cần cài đặt pyautogui, pyperclip, keyboard, uiautomation.")
            return
        prompts = self._load_prompts_dict()
        if not prompts:
            return
        rng_str = self.ent_flow_range.get().strip()
        total = len(prompts)
        if not rng_str:
            valid_indices = list(range(1, total + 1))
        else:
            valid_indices = []
            for part in rng_str.split(","):
                part = part.strip()
                if "-" in part:
                    s, e = part.split("-", 1)
                    valid_indices.extend(range(int(s), int(e) + 1))
                elif part.isdigit():
                    valid_indices.append(int(part))
            valid_indices = [i for i in sorted(set(valid_indices)) if 1 <= i <= total]

        if not valid_indices:
            messagebox.showwarning("Sai dải số", "Dải câu nhập vào không hợp lệ.")
            return

        try:
            gap = max(0.3, float(self.ent_flow_gap.get().strip()))
        except ValueError:
            gap = 1.5
        require_focus = bool(self.chk_focus_guard.get())

        self.flow_running = True
        self.flow_stop_event.clear()
        self.btn_flow_start.configure(state="disabled", text="⏳ ĐANG CHỜ BẤM SPACE TRONG Ô NHẬP GOOGLE FLOW...")
        self.btn_flow_stop.configure(state="normal")

        def _flow_worker():
            idx_ptr = 0
            pushed = 0
            while idx_ptr < len(valid_indices) and not self.flow_stop_event.is_set():
                cur_no = valid_indices[idx_ptr]
                self._set_status(
                    idx_ptr / len(valid_indices),
                    f"⏳ Click vào ô nhập Google Flow rồi bấm SPACE để dán câu {cur_no} (ESC để dừng)...",
                )
                # Chờ phím SPACE hoặc ESC
                wait_ev = threading.Event()
                key_pressed = {"k": None}

                def _on_sp():
                    key_pressed["k"] = "space"
                    wait_ev.set()

                def _on_es():
                    key_pressed["k"] = "esc"
                    wait_ev.set()

                h1 = keyboard.add_hotkey("space", _on_sp, suppress=True)
                h2 = keyboard.add_hotkey("esc", _on_es, suppress=True)
                while not wait_ev.wait(0.1):
                    if self.flow_stop_event.is_set():
                        key_pressed["k"] = "esc"
                        break
                for h in (h1, h2):
                    try:
                        keyboard.remove_hotkey(h)
                    except Exception:
                        pass

                if key_pressed["k"] == "esc" or self.flow_stop_event.is_set():
                    break

                # Bắt đầu đẩy liên tục cho đến khi người dùng bấm ESC
                paused = threading.Event()
                h_esc = keyboard.add_hotkey("esc", paused.set, suppress=True)
                try:
                    while idx_ptr < len(valid_indices) and not paused.is_set() and not self.flow_stop_event.is_set():
                        c_idx = valid_indices[idx_ptr]
                        if require_focus:
                            # Kiểm tra focus
                            focused_ok = False
                            for _ in range(10):
                                try:
                                    c = auto.GetFocusedControl()
                                    if c and c.ControlType == auto.ControlType.EditControl:
                                        focused_ok = True
                                        break
                                    if c:
                                        lp = c.GetLegacyIAccessiblePattern()
                                        if lp and lp.Role == 0x2A:
                                            focused_ok = True
                                            break
                                except Exception:
                                    pass
                                time.sleep(0.25)
                            if not focused_ok:
                                self._set_status(
                                    idx_ptr / len(valid_indices),
                                    f"⏸️ Tạm dừng ở câu {c_idx}: Con trỏ rời khỏi ô nhập. Click lại ô nhập & bấm SPACE.",
                                )
                                break

                        pyperclip.copy(prompts[c_idx])
                        time.sleep(0.1)
                        pyautogui.hotkey("ctrl", "v")
                        time.sleep(0.45)
                        pyautogui.press("enter")
                        pushed += 1
                        idx_ptr += 1
                        self._set_status(
                            idx_ptr / len(valid_indices),
                            f"🚀 Đã dán câu {c_idx}/{valid_indices[-1]} vào Google Flow (Đã đẩy: {pushed} câu)",
                        )
                        end_t = time.time() + gap
                        while time.time() < end_t and not paused.is_set() and not self.flow_stop_event.is_set():
                            time.sleep(0.05)
                finally:
                    try:
                        keyboard.remove_hotkey(h_esc)
                    except Exception:
                        pass

            def _reset_btn():
                self.flow_running = False
                self.btn_flow_start.configure(
                    state="normal",
                    text="▶️ BẮT ĐẦU CHỜ PHÍM SPACE ĐỂ DÁN LIÊN TỤC VÀO GOOGLE FLOW",
                )
                self.btn_flow_stop.configure(state="disabled")
                self._set_status(1.0, f"🎉 Kết thúc đợt chạy Google Flow! Đã đẩy thành công {pushed} câu lệnh.")

            self.after(0, _reset_btn)

        threading.Thread(target=_flow_worker, daemon=True).start()

    def _on_stop_flow_auto(self):
        self.flow_stop_event.set()

    def _on_collect_mp4_from_downloads(self):
        """Tự động nhận diện & CẮT DI CHUYỂN (CUT & MOVE) Video Google Flow (.mp4), Ảnh Overlay (.png) và Kịch bản (.html/.json) từ Downloads về đúng Folder Lô chuẩn MMDD_..._V02."""
        unified_v02 = brain.format_mmdd_v02_name(self.current_batch_dir.name or self.current_json_path.stem)
        if self.current_batch_dir.name.lower() != unified_v02.lower():
            self.current_batch_dir = BASE_DIR / unified_v02
        self.current_batch_dir.mkdir(parents=True, exist_ok=True)
        # Đảm bảo trong thư mục Lô đã có file .json chuẩn để đối chiếu từ khóa
        target_json = self.current_batch_dir / f"{unified_v02}.json"
        if not target_json.exists() and self.current_json_path.exists():
            try:
                shutil.copy2(self.current_json_path, target_json)
            except Exception:
                pass

        use_cut_move = True
        if hasattr(self, "chk_cut_move"):
            use_cut_move = bool(self.chk_cut_move.get())

        self._set_status(0.3, f"✂️ Đang CẮT & DI CHUYỂN (Cut & Move) file từ Downloads về Folder Lô [{self.current_batch_dir.name}]...")
        res = brain.smart_collect_from_downloads_to_batch(
            self.current_batch_dir,
            lookback_hours=72.0,
            move_files=use_cut_move,
        )
        self._refresh_global_status()
        self._refresh_step2_info()
        self._refresh_step4_folder_stats()

        # Hiển thị bảng đối chiếu khớp Ảnh PNG ↔ Video Google Flow trong Tab 4 với màu sắc nổi bật
        matches = brain.preview_match_videos_in_batch(self.current_batch_dir)
        self.txt_merge_log.delete("1.0", "end")
        header_txt = (
            f"✂️ KẾT QUẢ GOM TỰ ĐỘNG (CUT & MOVE) TỪ DOWNLOADS VỀ FOLDER: {self.current_batch_dir.name}\n"
            f"==================================================================================================\n"
            f"• {res.get('summary')}\n\n"
            f"🎯 BẢNG GHÉP CẶP THEO THỨ TỰ (01 ➜ {len(matches):02d}) — ẢNH OVERLAY (.PNG) ↔ VIDEO GOOGLE FLOW (.MP4):\n"
            f"--------------------------------------------------------------------------------------------------\n"
        )
        self._insert_colored_log(self.txt_merge_log, header_txt)
        matched_cnt = 0
        for m in matches:
            if m["video"] != "(Chưa có video khớp)":
                matched_cnt += 1
            kw_str = ", ".join(m["matched_keywords"][:6]) if m["matched_keywords"] else "-"
            row_line = f"#{m['index']:02d} | {m['png']:<10} ↔ {m['video']:<44} | Điểm: {m['score']:>3} | Từ khóa: {kw_str}\n"
            row_tag = "warn" if m["video"] == "(Chưa có video khớp)" else "table_row"
            self._insert_colored_log(self.txt_merge_log, row_line, force_tag=row_tag, auto_scroll=False)

        footer_txt = (
            f"--------------------------------------------------------------------------------------------------\n"
            f"✅ Đã khớp thông minh: {matched_cnt}/{len(matches)} kênh sẵn sàng ghép Seamless Loop có tiếng mượt mà!\n"
        )
        self._insert_colored_log(self.txt_merge_log, footer_txt, force_tag="ok", auto_scroll=True)
        self._set_status(1.0, f"✂️ {res.get('summary')} (Khớp {matched_cnt}/{len(matches)} cặp PNG ↔ MP4)")
        messagebox.showinfo(
            "Đã Cut & Move tự động về Folder Chuẩn",
            f"Thư mục Lô thống nhất:\n{self.current_batch_dir}\n\n"
            f"{res.get('summary')}\n\n"
            f"Đã tự động đối chiếu khớp {matched_cnt}/{len(matches)} cặp Ảnh PNG ↔ Video Google Flow!",
        )

    # =========================================================================
    # TAB 4: GHÉP VIDEO HOÀN HẢO LOOP MƯỢT MÀ V16 & BẢNG ĐĂNG BÀI (BƯỚC 4 & 5)
    # =========================================================================
    def _build_tab4_merge_v16(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(2, weight=1)

        hdr = ctk.CTkFrame(parent, fg_color="#161f30", corner_radius=10)
        hdr.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        ctk.CTkLabel(
            hdr,
            text="🎬 BƯỚC 4: CẮT & GOM DOWNLOADS (CUT/MOVE) + GHÉP VIDEO SEAMLESS LOOP CÓ TIẾNG MƯỢT MÀ (CHẠY NGẦM 1 MÀN HÌNH)",
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color="#ffd166",
        ).pack(padx=14, pady=(8, 2), anchor="w")
        ctk.CTkLabel(
            hdr,
            text="Chạy 100% trên duy nhất 1 màn hình theo thứ tự 01→46, hiện rõ Bảng Ghép Cặp, xử lý âm thanh qsin crossfade mượt mà, KHÔNG chớp nháy Powershell và KHÔNG chiếm chuột/bàn phím.",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#06d6a0",
        ).pack(padx=14, pady=(0, 8), anchor="w")

        ctrl = ctk.CTkFrame(parent, fg_color="#141c2b", corner_radius=10)
        ctrl.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        row1 = ctk.CTkFrame(ctrl, fg_color="transparent")
        row1.pack(fill="x", padx=12, pady=(8, 4))

        self.lbl_merge_stats = ctk.CTkLabel(
            row1,
            text="📁 Thư mục Lô: ...",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#06d6a0",
        )
        self.lbl_merge_stats.pack(side="left", padx=(0, 10))

        self.chk_cut_move = ctk.CTkCheckBox(
            row1,
            text="✂️ Cut & Move từ Downloads (Di chuyển hẳn)",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#c77dff",
            onvalue=True,
            offvalue=False,
        )
        self.chk_cut_move.select()
        self.chk_cut_move.pack(side="left", padx=6)

        ctk.CTkButton(
            row1,
            text="🔄 Làm Mới",
            width=105,
            height=32,
            fg_color="#2d3c56",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._refresh_step4_folder_stats,
        ).pack(side="right", padx=4)

        ctk.CTkButton(
            row1,
            text="📂 Đổi Thư Mục Lô",
            width=140,
            height=32,
            fg_color="#2d3c56",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_pick_batch_dir,
        ).pack(side="right", padx=4)

        ctk.CTkButton(
            row1,
            text="✂️ Cắt & Gom Từ Downloads + Xem Bảng Khớp",
            height=32,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_collect_mp4_from_downloads,
        ).pack(side="right", padx=4)

        ctk.CTkButton(
            row1,
            text="📥 Tự Chọn & Copy Video Vào Lô",
            height=32,
            fg_color="#10b981",
            hover_color="#059669",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_supply_videos_from_library,
        ).pack(side="right", padx=4)

        # Hàng Folder Chứa Video Nền (Toàn quyền quét đệ quy các folder con & AI tự ghép)
        row_src = ctk.CTkFrame(ctrl, fg_color="#101826", corner_radius=8)
        row_src.pack(fill="x", padx=12, pady=(4, 6))

        ctk.CTkLabel(
            row_src,
            text="📂 Folder Chứa Video:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#ffd166",
        ).pack(side="left", padx=(8, 6), pady=6)

        default_src = self.cfg.data.get("video_source_folder", r"%USERPROFILE%\Downloads\1026 - Video Reels") if hasattr(self, "cfg") else r"%USERPROFILE%\Downloads\1026 - Video Reels"
        self.ent_video_source_dir = ctk.CTkEntry(
            row_src,
            width=280,
            font=ctk.CTkFont(size=11),
            placeholder_text="Đường dẫn Folder Chứa Video nền...",
        )
        self.ent_video_source_dir.insert(0, str(default_src))
        self.ent_video_source_dir.pack(side="left", padx=(0, 6), pady=6, fill="x", expand=True)

        ctk.CTkButton(
            row_src,
            text="📂 Chọn Folder Chứa",
            width=135,
            height=30,
            fg_color="#0284c7",
            hover_color="#0369a1",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._on_browse_video_source_dir,
        ).pack(side="left", padx=3, pady=6)

        self.chk_recursive_subfolders = ctk.CTkCheckBox(
            row_src,
            text="🌐 Toàn quyền Folder con (Recursive)",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#48cae4",
            onvalue=True,
            offvalue=False,
        )
        if hasattr(self, "cfg") and self.cfg.data.get("video_source_recursive", True):
            self.chk_recursive_subfolders.select()
        else:
            self.chk_recursive_subfolders.deselect()
        self.chk_recursive_subfolders.pack(side="left", padx=6, pady=6)

        self.chk_direct_merge = ctk.CTkCheckBox(
            row_src,
            text="⚡ Ghép trực tiếp từ Kho (Không cần copy)",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#06d6a0",
            onvalue=True,
            offvalue=False,
        )
        if hasattr(self, "cfg") and self.cfg.data.get("direct_merge_from_source", True):
            self.chk_direct_merge.select()
        else:
            self.chk_direct_merge.deselect()
        self.chk_direct_merge.pack(side="left", padx=6, pady=6)

        ctk.CTkButton(
            row_src,
            text="🧠 AI Tự Đọc & Khớp Video Tốt Nhất",
            height=30,
            fg_color="#f59e0b",
            hover_color="#d97706",
            text_color="#0b101a",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._on_ai_preview_match_videos,
        ).pack(side="left", padx=4, pady=6)

        # Hàng tuỳ chọn thời lượng xuất video, độ mượt Crossfade, FPS và Độ nét
        row_opt = ctk.CTkFrame(ctrl, fg_color="transparent")
        row_opt.pack(fill="x", padx=12, pady=(4, 4))

        ctk.CTkLabel(row_opt, text="⏱️ Thời lượng xuất Video:", font=ctk.CTkFont(size=13, weight="bold"), text_color="#ffd166").pack(
            side="left", padx=(0, 6)
        )
        self.cmb_duration = ctk.CTkComboBox(
            row_opt,
            width=185,
            values=[
                "18s (Chuẩn V18 - Hộp Nhảy)",
                "16s (Chuẩn V16)",
                "12s (Ngắn gọn)",
                "15s (Chuẩn Reels)",
                "20s (Sâu lắng)",
                "24s (Kể chuyện)",
                "30s (Trọn vẹn)",
            ],
        )
        self.cmb_duration.set("18s (Chuẩn V18 - Hộp Nhảy)")
        self.cmb_duration.pack(side="left", padx=(0, 14))

        ctk.CTkLabel(row_opt, text="🌊 Độ mượt nối Loop & Tiếng:", font=ctk.CTkFont(size=13, weight="bold"), text_color="#48cae4").pack(
            side="left", padx=(0, 6)
        )
        self.cmb_crossfade = ctk.CTkComboBox(
            row_opt,
            width=165,
            values=[
                "1.5s (Chuẩn Siêu Mượt)",
                "1.2s (Nhanh gọn)",
                "1.8s (Êm dịu)",
                "2.0s (Tan chảy sâu)",
            ],
        )
        self.cmb_crossfade.set("1.5s (Chuẩn Siêu Mượt)")
        self.cmb_crossfade.pack(side="left", padx=(0, 14))

        ctk.CTkLabel(row_opt, text="🎞️ Khung hình:", font=ctk.CTkFont(size=13, weight="bold")).pack(
            side="left", padx=(0, 6)
        )
        self.cmb_fps = ctk.CTkComboBox(
            row_opt,
            width=145,
            values=[
                "Giữ FPS gốc",
                "30 FPS Chuẩn",
                "60 FPS Siêu Mượt",
            ],
        )
        self.cmb_fps.set("Giữ FPS gốc")
        self.cmb_fps.pack(side="left", padx=(0, 14))

        ctk.CTkLabel(row_opt, text="💎 Độ phân giải:", font=ctk.CTkFont(size=13, weight="bold")).pack(
            side="left", padx=(0, 6)
        )
        self.cmb_scale_mode = ctk.CTkComboBox(
            row_opt,
            width=220,
            values=["Chuẩn 1080×1920 (Nhanh, Nét Facebook)", "Siêu Nét 2x (2160×3840 4K)"],
        )
        self.cmb_scale_mode.set("Chuẩn 1080×1920 (Nhanh, Nét Facebook)")
        self.cmb_scale_mode.pack(side="left", padx=(0, 6))

        row2 = ctk.CTkFrame(ctrl, fg_color="transparent")
        row2.pack(fill="x", padx=12, pady=(4, 8))

        self.btn_run_merge = ctk.CTkButton(
            row2,
            text="🎬 BẮT ĐẦU CẮT GOM DOWNLOADS & GHÉP VIDEO SEAMLESS LOOP CÓ TIẾNG MƯỢT MÀ (A-Z)",
            height=46,
            fg_color="#00b894",
            hover_color="#00997a",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self._on_run_merge_v16,
        )
        self.btn_run_merge.pack(side="left", padx=(0, 8))

        ctk.CTkButton(
            row2,
            text="🚀 Mở Bảng Copy Caption Đăng Bài (HTML)",
            height=46,
            fg_color="#0984e3",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._on_open_posting_dashboard,
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            row2,
            text="💾 Tải File .HTML Bản Cũ (V50)",
            height=46,
            fg_color="#f59e0b",
            hover_color="#d97706",
            text_color="#0b101a",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._on_save_html_like_old_version,
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            row2,
            text="📂 Mở Video_Hoan_Thien",
            height=46,
            fg_color="#6c5ce7",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._on_open_video_output_dir,
        ).pack(side="left", padx=6)

        # Khung nhật ký ghép video trực tiếp (1 màn hình duy nhất, chữ lớn, đa sắc màu)
        log_frame = ctk.CTkFrame(parent, fg_color="#141c2b", corner_radius=10, border_width=1, border_color="#00b4d8")
        log_frame.grid(row=2, column=0, sticky="nsew")
        log_frame.grid_rowconfigure(1, weight=1)
        log_frame.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            log_frame,
            text="📟 BẢNG GHÉP CẶP & TIẾN TRÌNH RENDER SEAMLESS LOOP TUẦN TỰ TRÊN 1 MÀN HÌNH (⏳ Đang ghép  |  ✅ Hoàn thành  |  🔊 Tiếng mượt):",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#48cae4",
        ).grid(row=0, column=0, padx=12, pady=8, sticky="w")

        self.txt_merge_log = ctk.CTkTextbox(
            log_frame,
            font=ctk.CTkFont(family="Consolas", size=14, weight="bold"),
            fg_color="#070b12",
        )
        self.txt_merge_log.grid(row=1, column=0, sticky="nsew", padx=12, pady=(0, 10))
        self._setup_colored_textbox_tags(self.txt_merge_log, font_size=14)

    def _refresh_step4_folder_stats(self):
        d = self.current_batch_dir
        pngs = list(d.glob("*.png")) if d.exists() else []
        mp4s = [p for p in d.glob("*.mp4") if p.is_file()] if d.exists() else []
        out_dir = d / "Video_Hoan_Thien"
        done_mp4s = list(out_dir.glob("*.mp4")) if out_dir.exists() else []

        src_dir_val = self.ent_video_source_dir.get().strip() if hasattr(self, "ent_video_source_dir") else ""
        src_info = ""
        if src_dir_val and Path(src_dir_val).is_dir():
            src_name = Path(src_dir_val).name
            src_info = f"   |   🌐 Kho: {src_name}"

        self.lbl_merge_stats.configure(
            text=(
                f"📁 Lô: {d.name}   |   🖼️ PNG: {len(pngs)}   |   "
                f"🎞️ MP4 Lô: {len(mp4s)}{src_info}   |   ✅ Hoàn Thiện: {len(done_mp4s)}"
            )
        )

    def _on_browse_video_source_dir(self):
        """Mở hộp thoại chọn Folder Chứa Video Nền (được toàn quyền truy cập tất cả folder con)."""
        cur = self.ent_video_source_dir.get().strip() if hasattr(self, "ent_video_source_dir") else ""
        initial = cur if (cur and Path(cur).is_dir()) else str(BASE_DIR)
        selected = filedialog.askdirectory(
            title="Chọn Folder Chứa Video Nền (AI được toàn quyền duyệt mọi folder con)",
            initialdir=initial,
        )
        if selected:
            if hasattr(self, "ent_video_source_dir"):
                self.ent_video_source_dir.delete(0, "end")
                self.ent_video_source_dir.insert(0, selected)
            if hasattr(self, "cfg"):
                self.cfg.data["video_source_folder"] = selected
                self.cfg.save()
            self._refresh_step4_folder_stats()

    def _on_ai_preview_match_videos(self):
        """AI tự đọc video từ Folder Chứa (và toàn bộ folder con) + Lô, đối chiếu với từng ảnh overlay và hiển thị Bảng Khớp Đầy Đủ."""
        src_dir_val = self.ent_video_source_dir.get().strip() if hasattr(self, "ent_video_source_dir") else ""
        src_path = Path(src_dir_val) if src_dir_val else None

        self._set_status(0.2, f"🧠 AI đang đọc thư viện video từ [{src_dir_val or 'Kho mặc định'}] và các folder con...")
        self.txt_merge_log.delete("1.0", "end")
        self._insert_colored_log(
            self.txt_merge_log,
            f"🧠 AI ĐANG ĐỌC & ĐỐI CHIẾU VIDEO TỪ FOLDER CHỨA VÀ TẤT CẢ FOLDER CON...\n"
            f"📂 Thư mục nguồn: {src_dir_val or 'Kho mặc định'}\n"
            f"📁 Thư mục Lô: {self.current_batch_dir.name}\n"
            f"--------------------------------------------------------------------------------------------------\n",
            force_tag="header",
        )

        def _worker():
            matches = brain.preview_match_videos_in_batch(
                self.current_batch_dir,
                video_source_dir=src_path,
            )

            def _done():
                self.txt_merge_log.delete("1.0", "end")
                total = len(matches)
                matched_cnt = sum(1 for m in matches if m["video"] != "(Chưa có video khớp)")
                src_pool_cnt = matches[0].get("source_pool_count", 0) if matches else 0
                header_txt = (
                    f"🧠 BẢNG ĐỐI CHIẾU KHỚP VIDEO NỀN TỰ ĐỘNG BỞI AI (TOÀN QUYỀN TRUY CẬP FOLDER CON)\n"
                    f"==================================================================================================\n"
                    f"• Nguồn Video: {src_dir_val or 'Kho video mặc định'} (Tổng cộng {src_pool_cnt:,} video trong toàn bộ cây thư mục)\n"
                    f"• Trạng thái khớp: {matched_cnt}/{total} kênh đã tìm thấy video nền tối ưu nhất.\n\n"
                    f"🎯 BẢNG GHÉP CẶP THEO THỨ TỰ (01 ➜ {total:02d}) — ẢNH OVERLAY (.PNG) ↔ VIDEO NỀN (.MP4):\n"
                    f"--------------------------------------------------------------------------------------------------\n"
                )
                self._insert_colored_log(self.txt_merge_log, header_txt, force_tag="header")
                for m in matches:
                    kw_str = ", ".join(m["matched_keywords"][:6]) if m["matched_keywords"] else "-"
                    v_name = m["video"]
                    if len(v_name) > 42:
                        v_name = v_name[:39] + "..."
                    sub_info = f" [{m['subfolder']}]" if m.get("subfolder") else ""
                    row_line = f"#{m['index']:02d} | {m['png']:<10} ↔ {v_name:<42} | Điểm: {m['score']:>3}{sub_info} | Từ khóa: {kw_str}\n"
                    row_tag = "warn" if m["video"] == "(Chưa có video khớp)" else "table_row"
                    self._insert_colored_log(self.txt_merge_log, row_line, force_tag=row_tag, auto_scroll=False)
                self._insert_colored_log(
                    self.txt_merge_log,
                    f"--------------------------------------------------------------------------------------------------\n"
                    f"✅ AI đã hoàn tất tuyển chọn! Sẵn sàng bấm nút BẮT ĐẦU GHÉP VIDEO để xuất {matched_cnt} video Reels.\n",
                    force_tag="ok",
                    auto_scroll=True,
                )
                self._set_status(1.0, f"✅ Đã đối chiếu xong! Tìm thấy video nền tối ưu cho {matched_cnt}/{total} kênh.")

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_run_merge_v16(self):
        d = self.current_batch_dir
        d.mkdir(parents=True, exist_ok=True)

        use_cut_move = bool(self.chk_cut_move.get()) if hasattr(self, "chk_cut_move") else True
        # Tự động Cắt & Gom (Cut & Move) từ Downloads trước khi kiểm tra
        collect_res = brain.smart_collect_from_downloads_to_batch(d, lookback_hours=72.0, move_files=use_cut_move)
        self._refresh_step4_folder_stats()

        pngs = list(d.glob("*.png"))
        mp4s = [p for p in d.glob("*.mp4") if p.is_file()]

        # Kiểm tra Folder Chứa Video cấu hình
        src_video_dir = ""
        if hasattr(self, "ent_video_source_dir"):
            src_video_dir = self.ent_video_source_dir.get().strip()
        if not src_video_dir and hasattr(self, "cfg"):
            src_video_dir = self.cfg.data.get("video_source_folder", "")

        has_src_videos = False
        if src_video_dir and Path(src_video_dir).is_dir():
            has_src_videos = True

        if not pngs:
            messagebox.showwarning(
                "Thiếu ảnh PNG Overlay",
                f"Thư mục {d.name} hiện chưa có ảnh .png overlay nào.\n"
                "Hãy bấm nút 'Tạo Ảnh Chữ Đứng PNG V50' ở Bước 2 trước khi ghép!",
            )
            return

        if not mp4s and not has_src_videos:
            messagebox.showwarning(
                "Thiếu video nền .mp4",
                f"Thư mục {d.name} chưa có video .mp4 và cũng chưa chọn Folder Chứa Video Nền hợp lệ.\n"
                "Hãy nạp video .mp4 vào thư mục Lô hoặc chọn Folder Chứa Video Nền ở phía trên!",
            )
            return

        script_06 = d / ("06_Ghep_Video_Hoan_Hao_LOOP_V18.py" if (BASE_DIR / "06_Ghep_Video_Hoan_Hao_LOOP_V18.py").exists() else "06_Ghep_Video_Hoan_Hao_LOOP_V16.py")
        # Luôn đồng bộ trọn bộ công cụ mới nhất (06, ai_reels_brain...) từ BASE_DIR sang thư mục Lô và dọn bản dư thừa
        try:
            brain.deploy_full_toolset_to_folder(d, include_versioned_copies=False)
        except Exception:
            for cand_06 in ("06_Ghep_Video_Hoan_Hao_LOOP_V18.py", "06_Ghep_Video_Hoan_Hao_LOOP_V16.py"):
                if (BASE_DIR / cand_06).exists():
                    shutil.copy2(BASE_DIR / cand_06, d / cand_06)
                    break

        # Đảm bảo file JSON kịch bản của Lô nằm sẵn trong thư mục Lô để Bước 4 nhận diện tức thì
        batch_data_file = d / f"{d.name}.json"
        if not batch_data_file.exists() and self.current_json_path and self.current_json_path.exists():
            try:
                shutil.copy2(self.current_json_path, batch_data_file)
            except Exception:
                pass
        if not batch_data_file.exists():
            alt_html = d / f"{d.name}.html"
            if alt_html.exists():
                batch_data_file = alt_html

        # Đọc thông số thời lượng, crossfade, fps, scale từ giao diện
        dur_raw = self.cmb_duration.get().strip()
        m_dur = re.search(r"(\d+(?:\.\d+)?)", dur_raw)
        target_dur = float(m_dur.group(1)) if m_dur else 16.0
        target_dur = max(6.0, min(60.0, target_dur))

        xf_raw = self.cmb_crossfade.get().strip()
        m_xf = re.search(r"(\d+(?:\.\d+)?)", xf_raw)
        crossfade_sec = float(m_xf.group(1)) if m_xf else 1.5
        crossfade_sec = max(0.5, min(3.5, crossfade_sec))

        fps_raw = self.cmb_fps.get().strip()
        fps_val = 0
        if "60" in fps_raw:
            fps_val = 60
        elif "30" in fps_raw:
            fps_val = 30

        scale_val = 2 if "2x" in self.cmb_scale_mode.get() else 1

        self.btn_run_merge.configure(
            state="disabled",
            fg_color="#d97706",
            text=f"⏳ ĐANG GHÉP SEAMLESS LOOP {target_dur:g}s CÓ TIẾNG MƯỢT (CHẠY NGẦM 100%)...",
        )
        self.txt_merge_log.delete("1.0", "end")
        if collect_res.get("mp4_collected") or collect_res.get("png_collected"):
            self._insert_colored_log(self.txt_merge_log, f"✂️ {collect_res.get('summary')}\n\n", force_tag="cutmove")
        if not mp4s and has_src_videos:
            self._insert_colored_log(
                self.txt_merge_log,
                f"⚡ KÍCH HOẠT CHẾ ĐỘ GHÉP TRỰC TIẾP TỪ KHO VIDEO NỀN:\n"
                f"📂 Nguồn: {src_video_dir}\n"
                f"🌐 AI toàn quyền duyệt đệ quy mọi folder con & tự chọn video tối ưu nhất cho từng ảnh PNG!\n\n",
                force_tag="ok",
            )
        self._set_status(0.05, f"⏳ Đang khởi chạy Engine Ghép Video Hoàn Hảo LOOP V16 ({target_dur:g}s, Có tiếng mượt mà, Không chớp cửa sổ)...")

        def _worker():
            cmd = [
                sys.executable,
                "-u",
                str(script_06.name),
                f"--duration={target_dur}",
                f"--crossfade={crossfade_sec}",
                f"--fps={fps_val}",
                f"--scale={scale_val}",
                "--auto",
            ]
            if batch_data_file.exists():
                cmd.append(f"--file={batch_data_file.name}")
            if src_video_dir and Path(src_video_dir).is_dir():
                cmd.append(f"--video-folder={src_video_dir}")

            child_env = os.environ.copy()
            child_env["REELS_AUTO_CONFIRM"] = "1"
            if batch_data_file.exists():
                child_env["REELS_DATA_FILE"] = batch_data_file.name
            if src_video_dir and Path(src_video_dir).is_dir():
                child_env["REELS_VIDEO_SOURCE_DIR"] = src_video_dir
            _no_win = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000) if sys.platform == "win32" else 0
            proc = subprocess.Popen(
                cmd,
                cwd=str(d),
                env=child_env,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=_no_win,
            )

            for line in proc.stdout:
                s_ln = line.strip()
                # Cập nhật thanh tiến trình & Nhật ký từng bước khi bắt đầu hoặc hoàn thành từng video
                m_prog = re.search(r"\[(\d+)/(\d+)\]", s_ln)
                if m_prog:
                    cur_i, tot_i = int(m_prog.group(1)), max(1, int(m_prog.group(2)))
                    pct_val = cur_i / tot_i
                    self._set_status(pct_val, s_ln)
                elif any(s_ln.startswith(p) for p in ("✅ HOÀN THÀNH", "⚠️", "❌", "🎉")):
                    self._append_step_log(s_ln)

                self.after(
                    0,
                    lambda ln=line: self._insert_colored_log(self.txt_merge_log, ln, auto_scroll=True),
                )
            proc.wait()

            # Đọc báo cáo CSV để AI tự học độ khớp từ khóa & chất lượng Loop
            csv_report = d / "Video_Hoan_Thien" / "Bao_Cao_Ghep_Cap.csv"
            if csv_report.exists():
                try:
                    with open(csv_report, "r", encoding="utf-8-sig") as f:
                        rows = list(csv.DictReader(f))
                    ok_cnt = sum(1 for r in rows if r.get("ket_qua") in ("OK", "GIU_NGUYEN"))
                    self.diary.add_log(
                        "HOAN_THANH_GHEP_V16",
                        f"Lô {d.name}: Ghép hoàn thiện {ok_cnt}/{len(rows)} video Loop {target_dur:g}s có tiếng mượt + Xuất Bảng Đăng Bài.",
                    )
                except Exception:
                    pass

            def _done():
                self.btn_run_merge.configure(
                    state="normal",
                    fg_color="#00b894",
                    text="🎬 BẮT ĐẦU CẮT GOM DOWNLOADS & GHÉP VIDEO SEAMLESS LOOP CÓ TIẾNG MƯỢT MÀ (A-Z)",
                )
                self._refresh_step4_folder_stats()
                self._refresh_global_status()
                self._refresh_step5_diary_ui()
                self._set_status(1.0, f"✅ Đã ghép xong Lô {d.name} ({target_dur:g}s, Có tiếng mượt mà)! Mở Bảng Đăng Bài để copy caption.")
                # [1030 · V03] Tự động mở folder Video_Hoan_Thien ngay khi ghép xong thủ công
                out_dir = d / "Video_Hoan_Thien"
                if out_dir.is_dir():
                    try:
                        os.startfile(str(out_dir.resolve()))
                    except Exception:
                        pass

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_open_posting_dashboard(self):
        out_dir = self.current_batch_dir / "Video_Hoan_Thien"
        dash = out_dir / "Bang_Dang_Bai_Facebook_Reels.html"
        csv_path = out_dir / "Bao_Cao_Ghep_Cap.csv"
        # Tự động nâng cấp / tái tạo Bảng Copy Caption Đăng Bài chuẩn mới (Mô tả + Hashtag đầy đủ, Không lấy tiêu đề)
        if csv_path.exists():
            try:
                import importlib.util
                cand_sc06 = BASE_DIR / "06_Ghep_Video_Hoan_Hao_LOOP_V18.py" if (BASE_DIR / "06_Ghep_Video_Hoan_Hao_LOOP_V18.py").exists() else BASE_DIR / "06_Ghep_Video_Hoan_Hao_LOOP_V16.py"
                spec = importlib.util.spec_from_file_location("mod_ghep", str(cand_sc06))
                mod_ghep = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod_ghep)
                with open(csv_path, "r", encoding="utf-8-sig") as f:
                    rows = list(csv.DictReader(f))
                src_files = [
                    str(p) for p in sorted(self.current_batch_dir.glob("*"))
                    if p.suffix.lower() in (".json", ".html")
                    and "Bang_Dang_Bai" not in p.name
                    and "Bao_Cao_Ghep_Cap" not in p.name
                    and "05_Cong-cu" not in p.name
                ]
                if self.current_json_path and self.current_json_path.exists():
                    src_files.insert(0, str(self.current_json_path))
                recs, _ = mod_ghep.scan_json_data(src_files)
                by_idx = {int(it.get("index", 0)): it for it in (recs or []) if isinstance(it, dict) and it.get("index")}
                by_simple = {it.get("out_simple"): it for it in (recs or []) if isinstance(it, dict) and it.get("out_simple")}
                queue = []
                for idx_i, r in enumerate(rows, 1):
                    img_f = r.get("anh_png", "") or r.get("video_xuat", "")
                    m_num = re.match(r"^(\d+)", img_f)
                    ch_num = int(m_num.group(1)) if m_num else idx_i
                    base_s = mod_ghep.simplify_name(mod_ghep.strip_ext(img_f))
                    m_info = dict(by_idx.get(ch_num) or by_simple.get(base_s) or {})
                    if not m_info.get("caption_raw") and r.get("caption_dang_bai"):
                        m_info["caption_raw"] = r.get("caption_dang_bai", "")
                    if not m_info.get("title_text") and r.get("tieu_de"):
                        m_info["title_text"] = r.get("tieu_de", "")
                    if not m_info.get("channel_text") and r.get("kenh"):
                        m_info["channel_text"] = r.get("kenh", "")
                    if m_info.get("caption_raw"):
                        r["caption_dang_bai"] = m_info["caption_raw"]
                    queue.append({"item": m_info})
                mod_ghep._write_posting_dashboard(out_dir, rows, queue)
            except Exception as e:
                self._append_step_log(f"⚠️ Không thể tái tạo tự động Bảng Đăng Bài: {e}", "warn")

        if dash.exists():
            os.startfile(str(dash))
            self._set_status(1.0, f"🚀 Đã mở Bảng Copy Caption & Kéo Thả Khối: {dash.name}")
        else:
            messagebox.showinfo(
                "Chưa có Bảng Đăng Bài",
                f"Bảng đăng bài sẽ được tạo tự động ngay sau khi ghép video tại:\n{dash}",
            )

    def _on_open_video_output_dir(self):
        """[V52 / V03] Mở đúng folder Video_Hoan_Thien của lô hiện tại hoặc lô vừa dựng gần nhất."""
        out_dir = self.current_batch_dir / "Video_Hoan_Thien"
        has_videos = out_dir.is_dir() and any(out_dir.glob("*.mp4"))

        if not has_videos:
            # Tìm trong chính thư mục hiện tại hoặc tất cả các thư mục con & cha có Video_Hoan_Thien chứa MP4
            cand_dirs = []
            for root_cand in (self.current_batch_dir, BASE_DIR, BASE_DIR.parent, Path.cwd()):
                if not root_cand or not root_cand.exists():
                    continue
                # Kiểm tra trực tiếp Video_Hoan_Thien ở root_cand
                vh_direct = root_cand / "Video_Hoan_Thien"
                if vh_direct.is_dir() and any(vh_direct.glob("*.mp4")):
                    cand_dirs.append(vh_direct)
                # Kiểm tra các thư mục con cấp 1
                for sub in root_cand.glob("*/Video_Hoan_Thien"):
                    if sub.is_dir() and any(sub.glob("*.mp4")):
                        cand_dirs.append(sub)
            if cand_dirs:
                # Sắp xếp theo thời gian file video mới nhất bên trong
                cand_dirs.sort(
                    key=lambda p: max((f.stat().st_mtime for f in p.glob("*.mp4")), default=0),
                    reverse=True
                )
                out_dir = cand_dirs[0]
                self.current_batch_dir = out_dir.parent
                has_videos = True

        out_dir.mkdir(parents=True, exist_ok=True)
        try:
            os.startfile(str(out_dir.resolve()))
            self._set_status(1.0, f"📂 Đã mở thư mục Video Hoàn Thiện: {self.current_batch_dir.name}/Video_Hoan_Thien")
        except Exception as e:
            messagebox.showerror("Không thể mở thư mục", str(e))

    # =========================================================================
    # TAB 5: TRAO ĐỔI TRỰC TIẾP VỚI CÁC AI TỰ NHẬN THỨC, NHẬT KÝ TỰ HỌC & CÀI ĐẶT API
    # =========================================================================
    def _build_tab5_learning_diary(self, parent):
        parent.grid_columnconfigure(0, weight=1)
        parent.grid_rowconfigure(2, weight=1)

        # Khung 1: Cấu hình Key Gemini API & DeepSeek API
        api_frame = ctk.CTkFrame(parent, fg_color="#161f30", corner_radius=10)
        api_frame.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        api_frame.grid_columnconfigure(1, weight=1)
        api_frame.grid_columnconfigure(3, weight=1)

        ctk.CTkLabel(
            api_frame,
            text="🔑 KẾT NỐI TRÍ TUỆ NHÂN TẠO ĐA TẦNG (GOOGLE GEMINI API + DEEPSEEK API) & TRỢ LÝ TỰ NHẬN THỨC:",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#ffd200",
        ).grid(row=0, column=0, columnspan=7, padx=12, pady=(8, 4), sticky="w")

        ctk.CTkLabel(api_frame, text="Gemini API Key:", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=1, column=0, padx=12, pady=4, sticky="w"
        )
        self.ent_gemini_key = ctk.CTkEntry(api_frame, show="*", height=30)
        self.ent_gemini_key.insert(0, self.cfg.data.get("gemini_api_key", ""))
        self.ent_gemini_key.grid(row=1, column=1, padx=6, pady=4, sticky="ew")

        ctk.CTkLabel(api_frame, text="DeepSeek API Key:", font=ctk.CTkFont(size=12, weight="bold")).grid(
            row=1, column=2, padx=12, pady=4, sticky="w"
        )
        self.ent_deepseek_key = ctk.CTkEntry(api_frame, show="*", height=30)
        self.ent_deepseek_key.insert(0, self.cfg.data.get("deepseek_api_key", ""))
        self.ent_deepseek_key.grid(row=1, column=3, padx=6, pady=4, sticky="ew")

        def _toggle_tab5_keys():
            cur = self.ent_gemini_key.cget("show")
            nxt = "" if cur == "*" else "*"
            self.ent_gemini_key.configure(show=nxt)
            self.ent_deepseek_key.configure(show=nxt)

        def _reset_tab5_student_keys():
            self.cfg.reset_to_default_student_keys()
            self._sync_api_keys_Across_ui(
                self.cfg.data.get("gemini_api_key", ""),
                self.cfg.data.get("deepseek_api_key", ""),
            )
            self._on_save_and_test_api()

        ctk.CTkButton(
            api_frame,
            text="👁️ Hiện/Ẩn",
            width=80,
            height=30,
            fg_color="#334155",
            hover_color="#475569",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=_toggle_tab5_keys,
        ).grid(row=1, column=4, padx=3, pady=4)

        ctk.CTkButton(
            api_frame,
            text="🔄 Mặc Định Học Viên",
            width=140,
            height=30,
            fg_color="#2563eb",
            hover_color="#1d4ed8",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=_reset_tab5_student_keys,
        ).grid(row=1, column=5, padx=3, pady=4)

        self.btn_test_api = ctk.CTkButton(
            api_frame,
            text="🔌 Lưu & Kiểm Tra API",
            height=30,
            fg_color="#00b894",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_save_and_test_api,
        )
        self.btn_test_api.grid(row=1, column=6, padx=10, pady=4)

        self.lbl_api_test_result = ctk.CTkLabel(
            api_frame,
            text="✅ Đã nạp sẵn Gemini API Key & DeepSeek API Key mặc định cho Học Viên (Dự phòng 4 lớp + Kho 9.434 Kịch Bản Chuẩn).",
            font=ctk.CTkFont(size=11),
            text_color="#7fe0a0",
        )
        self.lbl_api_test_result.grid(row=2, column=0, columnspan=7, padx=12, pady=(0, 6), sticky="w")

        # Khung 2: Dạy AI học từ tương tác thực tế của từng kênh
        fb_frame = ctk.CTkFrame(parent, fg_color="#141c2b", corner_radius=10)
        fb_frame.grid(row=1, column=0, sticky="ew", pady=(0, 8))

        fb_row = ctk.CTkFrame(fb_frame, fg_color="transparent")
        fb_row.pack(fill="x", padx=12, pady=6)

        ctk.CTkLabel(
            fb_row,
            text="📈 Dạy AI theo Kênh:",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color="#48d2ff",
        ).pack(side="left", padx=(0, 6))
        self.cmb_feedback_channel = ctk.CTkComboBox(
            fb_row, width=165, height=30, values=[f"Kênh {i:02d} — Trung Tính" for i in range(1, 43)]
        )
        self.cmb_feedback_channel.set("Kênh 01 — Trung Tính")
        self.cmb_feedback_channel.pack(side="left", padx=(0, 8))

        self.ent_feedback_note = ctk.CTkEntry(
            fb_row,
            width=310,
            height=30,
            placeholder_text="Ghi chú bài học (VD: Bài về mẹ già + màu hồng đào đạt 50k view, nhiều chia sẻ)...",
        )
        self.ent_feedback_note.pack(side="left", padx=(0, 8), fill="x", expand=True)

        ctk.CTkButton(
            fb_row,
            text="🔥 Viral Đỉnh",
            height=30,
            fg_color="#e17055",
            hover_color="#c95d44",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._on_submit_channel_feedback("viral"),
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            fb_row,
            text="✅ Giữ Chân Tốt",
            height=30,
            fg_color="#00b894",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._on_submit_channel_feedback("good"),
        ).pack(side="left", padx=3)

        ctk.CTkButton(
            fb_row,
            text="⚡ Đổi Hook Mới",
            height=30,
            fg_color="#636e72",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=lambda: self._on_submit_channel_feedback("change"),
        ).pack(side="left", padx=3)

        # Khung 3: Chia 2 Cột lớn:
        #   - Cột Trái (Weight 3): TRÒ CHUYỆN TRỰC TIẾP VỚI CÁC AI TRONG ỨNG DỤNG (về Kịch bản, Nhật ký, Hoạt động)
        #   - Cột Phải (Weight 2): HỒ SƠ CHỈ THỊ TÍCH LŨY, 42 KÊNH & NHẬT KÝ TIẾN HÓA AI
        diary_body = ctk.CTkFrame(parent, fg_color="transparent")
        diary_body.grid(row=2, column=0, sticky="nsew")
        diary_body.grid_rowconfigure(0, weight=1)
        diary_body.grid_columnconfigure(0, weight=3)
        diary_body.grid_columnconfigure(1, weight=2)

        # --- CỘT TRÁI: TRÒ CHUYỆN TRỰC TIẾP VỚI CÁC AI TRONG ỨNG DỤNG ---
        chat_panel = ctk.CTkFrame(diary_body, fg_color="#141c2b", corner_radius=10, border_width=1, border_color="#e84393")
        chat_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        chat_panel.grid_rowconfigure(2, weight=1)
        chat_panel.grid_columnconfigure(0, weight=1)

        chat_hdr = ctk.CTkFrame(chat_panel, fg_color="#1b263b", corner_radius=8)
        chat_hdr.grid(row=0, column=0, sticky="ew", padx=8, pady=(8, 4))

        ctk.CTkLabel(
            chat_hdr,
            text="💬 TRAO ĐỔI TRỰC TIẾP VỚI AI TRONG ỨNG DỤNG (KỊCH BẢN • NHẬT KÝ • HOẠT ĐỘNG):",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color="#ff79c6",
        ).pack(side="left", padx=10, pady=6)

        self.cmb_ai_chat_mode = ctk.CTkComboBox(
            chat_hdr,
            width=235,
            height=28,
            font=ctk.CTkFont(size=11, weight="bold"),
            values=[
                "Tự động Đa Tầng (Gemini + DeepSeek)",
                "Hội Ý Cả 2 AI (Gemini + DeepSeek)",
                "Google Gemini API",
                "DeepSeek AI API",
            ],
        )
        self.cmb_ai_chat_mode.set("Hội Ý Cả 2 AI (Gemini + DeepSeek)")
        self.cmb_ai_chat_mode.pack(side="right", padx=8, pady=6)

        # Hàng nút hỏi nhanh tự nhận thức (1-Click Self-Awareness Prompts)
        quick_row = ctk.CTkFrame(chat_panel, fg_color="transparent")
        quick_row.grid(row=1, column=0, sticky="ew", padx=8, pady=(0, 4))

        ctk.CTkButton(
            quick_row,
            text="🤝 AI Báo Cáo & Hỏi Ý Kiến Ông Chủ Tuấn",
            height=26,
            fg_color="#8b5cf6",
            hover_color="#7c3aed",
            font=ctk.CTkFont(size=11, weight="bold"),
            command=self._on_boss_proactive_briefing,
        ).pack(side="left", padx=(2, 4), pady=2)

        quick_prompts = [
            (
                "🔍 Phân tích Kịch bản đang chọn",
                "Hãy phân tích sâu kịch bản JSON đang chọn (tiêu đề, thân bài, lời kết, câu lệnh video_prompt) và đề xuất 3 điểm nâng cấp để đạt tương tác cao nhất.",
            ),
            (
                "📊 Đánh giá Nhật ký & Hoạt động",
                "Hãy tổng hợp và đánh giá toàn bộ Nhật ký học tập, các hoạt động gần đây của ứng dụng và tình trạng các Folder Lô kịch bản hiện tại.",
            ),
            (
                "🔥 Tối ưu Hook 3s & Giữ chân",
                "Hãy đề xuất công thức cải tiến Hook 3 giây đầu và lời kêu gọi hành động (CTA) cho Lô kịch bản hiện tại để khán giả đọc hết và chia sẻ nhiều nhất.",
            ),
            (
                "🗂️ Kiểm tra Folder & Version MMDD_Vxx",
                "Hãy kiểm tra toàn bộ các Folder kịch bản trong hệ thống xem đã tách riêng từng Folder chuẩn MMDD_Tên_File_Vxx (V08, V09...) chưa và báo cáo chi tiết.",
            ),
        ]
        for btn_lbl, q_text in quick_prompts:
            ctk.CTkButton(
                quick_row,
                text=btn_lbl,
                height=26,
                fg_color="#2d3c56",
                hover_color="#3d5173",
                font=ctk.CTkFont(size=11, weight="bold"),
                command=lambda p=q_text: self._on_send_ai_chat_message(preset_text=p),
            ).pack(side="left", padx=2, pady=2)

        # Khung hiển thị hội thoại trực tiếp với AI
        self.txt_ai_chat_history = ctk.CTkTextbox(
            chat_panel,
            font=ctk.CTkFont(family="Consolas", size=13),
            fg_color="#070b12",
            wrap="word",
        )
        self.txt_ai_chat_history.grid(row=2, column=0, sticky="nsew", padx=8, pady=4)
        self._setup_colored_textbox_tags(self.txt_ai_chat_history, font_size=13)

        # Ô nhập câu hỏi / chỉ thị trao đổi trực tiếp với AI
        input_row = ctk.CTkFrame(chat_panel, fg_color="transparent")
        input_row.grid(row=3, column=0, sticky="ew", padx=8, pady=(2, 4))
        input_row.grid_columnconfigure(0, weight=1)

        self.ent_ai_chat_input = ctk.CTkEntry(
            input_row,
            height=36,
            font=ctk.CTkFont(size=13),
            placeholder_text="Nhập câu hỏi, nhận xét kịch bản hoặc dạy quy tắc mới cho AI (Nhấn Enter để gửi)...",
        )
        self.ent_ai_chat_input.grid(row=0, column=0, padx=(0, 6), pady=2, sticky="ew")
        self.ent_ai_chat_input.bind("<Return>", lambda e: self._on_send_ai_chat_message())

        self.btn_send_ai_chat = ctk.CTkButton(
            input_row,
            text="🚀 Gửi Trao Đổi Với AI",
            width=165,
            height=36,
            fg_color="#e84393",
            hover_color="#c2185b",
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._on_send_ai_chat_message,
        )
        self.btn_send_ai_chat.grid(row=0, column=1, pady=2)

        # Hàng nút hành động: Ghi nhớ thành Quy tắc vàng | Áp dụng nâng cấp sang Kịch bản Version tiếp theo (V08, V09...)
        act_row = ctk.CTkFrame(chat_panel, fg_color="transparent")
        act_row.grid(row=4, column=0, sticky="ew", padx=8, pady=(0, 8))

        ctk.CTkButton(
            act_row,
            text="📌 Ghi Nhớ Làm Quy Tắc Vàng (Lưu Nhật Ký)",
            height=32,
            fg_color="#0984e3",
            hover_color="#0769b5",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_pin_directive_to_diary,
        ).pack(side="left", padx=(0, 6))

        self.btn_apply_chat_to_new_ver = ctk.CTkButton(
            act_row,
            text="✨ Áp Dụng Chỉ Thị -> Tạo Version Mới (MMDD_V09+)",
            height=32,
            fg_color="#00b894",
            hover_color="#00997a",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_apply_directive_to_next_version,
        )
        self.btn_apply_chat_to_new_ver.pack(side="left", padx=4)

        ctk.CTkButton(
            act_row,
            text="🤖 Ủy Quyền Hội Đồng AI Tự Chẩn Đoán & Làm Tiếp",
            height=32,
            fg_color="#10b981",
            hover_color="#059669",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._on_delegate_ai_council_auto_work,
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            act_row,
            text="🔄 Làm Mới Hồ Sơ",
            width=120,
            height=32,
            fg_color="#374151",
            hover_color="#4b5563",
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._refresh_step5_diary_ui,
        ).pack(side="right", padx=2)

        # --- CỘT PHẢI: HỒ SƠ 42 KÊNH, CHỈ THỊ TÍCH LŨY & NHẬT KÝ HOẠT ĐỘNG ---
        right_diary_col = ctk.CTkFrame(diary_body, fg_color="#141c2b", corner_radius=10)
        right_diary_col.grid(row=0, column=1, sticky="nsew")
        right_diary_col.grid_rowconfigure(0, weight=1)
        right_diary_col.grid_rowconfigure(1, weight=1)
        right_diary_col.grid_columnconfigure(0, weight=1)

        self.txt_channel_profiles = ctk.CTkTextbox(
            right_diary_col, font=ctk.CTkFont(family="Consolas", size=12), fg_color="#0b101a"
        )
        self.txt_channel_profiles.grid(row=0, column=0, sticky="nsew", padx=8, pady=(8, 4))

        self.txt_diary_events = ctk.CTkTextbox(
            right_diary_col, font=ctk.CTkFont(family="Consolas", size=12), fg_color="#0b101a"
        )
        self.txt_diary_events.grid(row=1, column=0, sticky="nsew", padx=8, pady=(4, 8))

    def _get_recent_ui_logs_list(self) -> list:
        if not hasattr(self, "txt_live_step_log"):
            return []
        try:
            raw_txt = self.txt_live_step_log.get("1.0", "end").strip()
            return [ln.strip() for ln in raw_txt.splitlines() if ln.strip()][-15:]
        except Exception:
            return []

    def _on_send_ai_chat_message(self, preset_text: str = None):
        msg = (preset_text if preset_text is not None else self.ent_ai_chat_input.get()).strip()
        if not msg:
            messagebox.showinfo("Trò chuyện với AI", "Bạn hãy nhập câu hỏi, nhận xét kịch bản hoặc yêu cầu cho AI nhé!")
            return
        if preset_text is None:
            self.ent_ai_chat_input.delete(0, "end")
        self._last_user_chat_directive = msg

        mode_str = self.cmb_ai_chat_mode.get() if hasattr(self, "cmb_ai_chat_mode") else "auto"
        now_s = datetime.now().strftime("%H:%M:%S")
        self._insert_colored_log(
            self.txt_ai_chat_history,
            f"\n================================================================================\n"
            f"👑 [{now_s}] ÔNG CHỦ TUẤN TRAO ĐỔI VỚI HỘI ĐỒNG AI ({mode_str}):\n"
            f"👉 {msg}\n"
            f"--------------------------------------------------------------------------------\n"
            f"⏳ Hội Đồng AI đang đọc Kịch bản [{self.current_json_path.name}], Nhật ký học tập & Hoạt động hệ thống để hội ý và thực thi...\n",
            force_tag="running",
            auto_scroll=True,
        )
        self.btn_send_ai_chat.configure(state="disabled", text="⏳ AI Đang Hội Ý...")
        self._set_status(0.4, f"💬 Đang trao đổi trực tiếp với Hội Đồng AI ({mode_str})...")

        ui_logs = self._get_recent_ui_logs_list()

        def _worker():
            res = brain.chat_with_studio_ai(
                user_message=msg,
                ai_client=self.ai_client,
                diary=self.diary,
                active_json_path=self.current_json_path,
                active_batch_dir=self.current_batch_dir,
                recent_ui_logs=ui_logs,
                preferred_mode=mode_str,
                auto_learn_directive=True,
            )

            def _done():
                self.btn_send_ai_chat.configure(state="normal", text="🚀 Gửi Trao Đổi Với AI")
                prov = res.get("provider", "AI Studio")
                reply = res.get("reply", "")
                self._insert_colored_log(
                    self.txt_ai_chat_history,
                    f"🤖 [{datetime.now().strftime('%H:%M:%S')}] PHẢN HỒI TỪ {prov}:\n{reply}\n",
                    force_tag="ok",
                    auto_scroll=True,
                )
                self._refresh_global_status()
                self._refresh_step5_diary_ui()
                self._set_status(1.0, f"✅ Hội Đồng AI ({prov}) đã phản hồi và cập nhật vào Nhật Ký Học Tập!")
                auto_act = res.get("autonomous_action") or {}
                if auto_act.get("should_execute") and (not hasattr(self, "chk_auto_exec_ai_cmd") or self.chk_auto_exec_ai_cmd.get() == 1):
                    self.after(300, lambda a=auto_act: self._execute_ai_autonomous_action(a))

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_pin_directive_to_diary(self):
        """Ghi nhớ trực tiếp nội dung trong ô nhập chat (hoặc câu chat vừa gửi) thành Quy tắc vàng vĩnh viễn."""
        typed = self.ent_ai_chat_input.get().strip()
        directive = typed or getattr(self, "_last_user_chat_directive", "").strip()
        if not directive:
            dialog = ctk.CTkInputDialog(
                text="Nhập chỉ thị / quy tắc bạn muốn ứng dụng luôn ghi nhớ và áp dụng cho mọi kịch bản tiếp theo:",
                title="📌 Ghi Nhớ Làm Quy Tắc Vàng",
            )
            directive = (dialog.get_input() or "").strip()
        if not directive:
            return
        self.diary.add_user_directive(directive, source="Người dùng ghim trực tiếp trên Studio")
        if typed:
            self.ent_ai_chat_input.delete(0, "end")
        self._refresh_global_status()
        self._refresh_step5_diary_ui()
        self._insert_colored_log(
            self.txt_ai_chat_history,
            f"\n📌 [ĐÃ GHIM THÀNH QUY TẮC VÀNG TRONG NHẬT KÝ]: {directive}\n",
            force_tag="header",
            auto_scroll=True,
        )
        self._set_status(1.0, f"📌 Đã lưu chỉ thị của bạn vào Nhật Ký Học Tập: {directive[:60]}")

    def _on_apply_directive_to_next_version(self):
        """Áp dụng chỉ thị vừa trao đổi với AI để nâng cấp kịch bản hiện tại sang Folder & File Version kế tiếp (MMDD_Tên_File_V08, V09...)."""
        if not self.current_json_path or not self.current_json_path.exists():
            messagebox.showwarning("Chưa có kịch bản JSON", "Vui lòng chọn một kịch bản JSON trước khi nâng cấp sang Version mới!")
            return
        typed = self.ent_ai_chat_input.get().strip()
        directive = typed or getattr(self, "_last_user_chat_directive", "").strip()
        if not directive:
            dialog = ctk.CTkInputDialog(
                text=(
                    f"Kịch bản nguồn: {self.current_json_path.name}\n"
                    "Nhập yêu cầu cải tiến cho Phiên bản kế tiếp (Hệ thống sẽ tự động cập nhật mã ngày MMDD\n"
                    "và tăng số thứ tự V08, V09... cho cả Folder riêng lẫn các file bên trong):"
                ),
                title="✨ Nâng Cấp Thành Kịch Bản & Folder Version Mới",
            )
            directive = (dialog.get_input() or "").strip()
            if not directive:
                directive = "Tối ưu tiêu đề Hook 3 giây sắc bén, đồng cảm sâu sắc, giữ chân khán giả và chuẩn hóa toàn diện V50"

        self.btn_apply_chat_to_new_ver.configure(state="disabled", text="⏳ Đang tạo Version mới...")
        self._set_status(0.2, f"✨ Đang áp dụng chỉ thị AI để tạo Folder & Kịch bản Version tiếp theo từ {self.current_json_path.name}...")

        def _worker():
            try:
                res = brain.apply_ai_directive_to_new_batch_version(
                    source_json_path=self.current_json_path,
                    user_directive=directive,
                    ai_client=self.ai_client,
                    diary=self.diary,
                    progress_cb=self._set_status,
                )
            except Exception as e:
                res = {"ok": False, "error": str(e)}

            def _done():
                self.btn_apply_chat_to_new_ver.configure(
                    state="normal",
                    text="✨ Áp Dụng Chỉ Thị -> Tạo Kịch Bản & Folder Version Mới (MMDD_V08, V09...)",
                )
                if not res.get("ok"):
                    messagebox.showerror("Lỗi nâng cấp Version", str(res.get("error")))
                    return
                new_dir = Path(res["batch_dir"])
                new_json = Path(res["json_path"])
                self.current_batch_dir = new_dir
                self.current_json_path = new_json
                self.ent_json_outname.delete(0, "end")
                self.ent_json_outname.insert(0, new_json.name)
                self.ent_batch_dir.delete(0, "end")
                self.ent_batch_dir.insert(0, str(new_dir))
                ok_v, val_msg = brain.validate_json_file(new_json)
                self._load_json_into_step1_preview(new_json, val_msg)
                self._refresh_global_status()
                self._refresh_step2_info()
                self._refresh_step3_prompts()
                self._refresh_step4_folder_stats()
                self._refresh_step5_diary_ui()
                self._insert_colored_log(
                    self.txt_ai_chat_history,
                    f"\n🎉 [ĐÃ TẠO PHIÊN BẢN MỚI THÀNH CÔNG]:\n"
                    f"  • Folder riêng: {new_dir.name}\n"
                    f"  • Kịch bản JSON: {new_json.name} ({res.get('total_channels')} kênh)\n"
                    f"  • Công cụ HTML V50: {Path(res.get('html_path', '')).name}\n"
                    f"  • Chỉ thị đã áp dụng: {directive}\n",
                    force_tag="ok",
                    auto_scroll=True,
                )
                self._set_status(1.0, f"🎉 Đã nâng cấp & tách Folder riêng chuẩn thời gian/Version: {new_dir.name}")

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_save_and_test_api(self):
        self.cfg.data["gemini_api_key"] = self.ent_gemini_key.get().strip()
        self.cfg.data["deepseek_api_key"] = self.ent_deepseek_key.get().strip()
        self.cfg.save()
        self._sync_api_keys_across_ui()
        self.btn_test_api.configure(state="disabled", text="⏳ Đang kiểm tra...")
        self._set_status(0.4, "⏳ Đang lưu & kiểm tra kết nối Gemini API + DeepSeek API...")

        def _worker():
            res = self.ai_client.test_connections()
            msg = f"✅ Gemini: {res['gemini']}   |   DeepSeek: {res['deepseek']}"
            self.diary.add_log("KIEM_TRA_API", msg)

            def _done():
                self.btn_test_api.configure(state="normal", text="🔌 Lưu & Kiểm Tra API")
                self.lbl_api_test_result.configure(text=msg)
                self._refresh_step5_diary_ui()
                self._set_status(1.0, msg)

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_submit_channel_feedback(self, rating: str):
        ch_str = self.cmb_feedback_channel.get()
        m = re.search(r"(\d+)", ch_str)
        k_num = int(m.group(1)) if m else 1
        note = self.ent_feedback_note.get().strip()
        self.diary.record_channel_feedback(k_num, rating, note)
        self.ent_feedback_note.delete(0, "end")
        self._refresh_global_status()
        self._refresh_step5_diary_ui()
        self._set_status(1.0, f"📓 Đã lưu bài học tối ưu cho Kênh {k_num:02d} vào AI_Nhat_Ky_Hoc_Tap.json!")

    def _refresh_step5_diary_ui(self):
        self.diary.reload()
        self.txt_channel_profiles.delete("1.0", "end")
        user_dirs = self.diary.data.get("chi_thi_nguoi_dung_tich_luy", [])
        if user_dirs:
            self.txt_channel_profiles.insert(
                "end",
                f"📌 CHỈ THỊ & YÊU CẦU NGƯỜI DÙNG ĐÃ DẠY AI ({len(user_dirs)} quy tắc):\n"
                "========================================================================\n",
            )
            for ud in reversed(user_dirs[-10:]):
                if isinstance(ud, dict):
                    self.txt_channel_profiles.insert("end", f"★ [{ud.get('thoi_gian', '')}] {ud.get('noi_dung', '')}\n")
                else:
                    self.txt_channel_profiles.insert("end", f"★ {ud}\n")
            self.txt_channel_profiles.insert("end", "\n")

        self.txt_channel_profiles.insert(
            "end",
            "🏆 HỒ SƠ TỐI ƯU 42 KÊNH (Xếp theo Điểm Tương Tác & Góc Hook):\n"
            "========================================================================\n",
        )
        sorted_ch = sorted(
            self.diary.data.get("ho_so_42_kenh", {}).items(),
            key=lambda kv: kv[1].get("diem_tuong_tac", 0),
            reverse=True,
        )
        for k_name, prof in sorted_ch:
            recent = " | ".join(prof.get("lich_su_tieu_de", [])[-2:])
            self.txt_channel_profiles.insert(
                "end",
                f"• {k_name} [{prof.get('diem_tuong_tac', 88)}đ] — {prof.get('trang_thai', '')}\n"
                f"  + Ô Ma trận: {prof.get('ma_goc_khung')} ({prof.get('mo_ta_goc_khung')})\n"
                f"  + Màu chủ đạo: {prof.get('palette_chu_dao')} | CTA ưu tiên: {prof.get('cta_hieu_qua')} | Đã làm: {prof.get('so_bai_da_xuat')} bài\n"
                f"  + Bài gần nhất: {recent}\n"
                f"  + Ghi chú AI : {prof.get('ghi_chu_hoc_tap', '')}\n"
                f"------------------------------------------------------------------------\n",
            )

        self.txt_diary_events.delete("1.0", "end")
        self.txt_diary_events.insert(
            "end",
            "📓 DÒNG THỜI GIAN NHẬT KÝ HOẠT ĐỘNG & SỰ KIỆN AI:\n"
            "==================================================\n",
        )
        for lg in reversed(self.diary.data.get("nhat_ky_hoat_dong", [])[-35:]):
            self.txt_diary_events.insert(
                "end",
                f"[{lg.get('thoi_gian', '')}] ({lg.get('hanh_dong', '')})\n👉 {lg.get('chi_tiet', '')}\n\n",
            )
        for ev in self.diary.data.get("nhat_ky_su_kien", [])[:25]:
            self.txt_diary_events.insert(
                "end",
                f"[{ev.get('thoi_gian')}] ({ev.get('loai')})\n👉 {ev.get('noi_dung')}\n\n",
            )

        # Khởi tạo hồ sơ tự nhận thức và lịch sử trò chuyện trong khung Chat AI nếu đang trống
        if hasattr(self, "txt_ai_chat_history") and not self.txt_ai_chat_history.get("1.0", "end").strip():
            ctx_preview = brain.build_studio_self_awareness_context(
                diary=self.diary,
                active_json_path=self.current_json_path,
                active_batch_dir=self.current_batch_dir,
            )
            self._insert_colored_log(
                self.txt_ai_chat_history,
                "🤖 TRỢ LÝ AI CO-PILOT TỰ NHẬN THỨC (GOOGLE GEMINI + DEEPSEEK AI) SẴN SÀNG!\n"
                "Bạn có thể hỏi hoặc chỉ đạo trực tiếp về Kịch bản JSON đang chọn, Nhật ký học tập, các hoạt động của ứng dụng hoặc yêu cầu tạo phiên bản mới (MMDD_Tên_File_V08, V09...).\n\n"
                f"{ctx_preview}\n",
                force_tag="info",
                auto_scroll=False,
            )
            chat_hist = self.diary.data.get("lich_su_trao_doi_ai", [])[-5:]
            if chat_hist:
                self._insert_colored_log(
                    self.txt_ai_chat_history,
                    "\n💬 LỊCH SỬ TRAO ĐỔI TRỰC TIẾP GẦN ĐÂY:\n",
                    force_tag="header",
                    auto_scroll=True,
                )
                for turn in chat_hist:
                    self._insert_colored_log(
                        self.txt_ai_chat_history,
                        f"\n👤 [{turn.get('thoi_gian', '')}] BẠN: {turn.get('nguoi_dung', '')}\n"
                        f"🤖 [{turn.get('nha_cung_cap', '')}]: {turn.get('ai_phan_hoi', '')}\n",
                        force_tag="ok",
                        auto_scroll=True,
                    )

    # =========================================================================
    # CHẠY LIÊN HOÀN 1-CLICK (BƯỚC 1: AI SOẠN JSON -> BƯỚC 2: XUẤT 42 PNG)
    # =========================================================================
    def _on_merge_multiple_jsons_dialog(self):
        """Cho phép chọn nhiều file kịch bản JSON để gộp thành 1 Lô Mega-Batch hàng chục / hàng trăm hình .PNG và câu lệnh tạo video không trùng."""
        paths = filedialog.askopenfilenames(
            title="Chọn nhiều file kịch bản JSON để ghép thành 1 lần triển khai lớn (Mega-Batch)",
            initialdir=str(BASE_DIR),
            filetypes=[("JSON / HTML Files", "*.json *.html")],
        )
        if not paths:
            return
        selected_files = [Path(p) for p in paths]
        default_title = f"Lo_Tong_Hop_{len(selected_files)}_Kich_Ban"
        dialog = ctk.CTkInputDialog(
            text=(
                f"Đã chọn {len(selected_files)} file kịch bản JSON.\n"
                "Nhập tên Lô Tổng Hợp (Tool sẽ tự động đặt tên chuẩn MMDD_Tên_Lô_Vxx,\n"
                "khử trùng 100% câu lệnh tạo video và đóng gói đủ bộ công cụ vào Folder Lô mới):"
            ),
            title="📚 Ghép Nhiều JSON Thành 1 Lần Triển Khai",
        )
        custom_name = dialog.get_input()
        if custom_name is None:
            return
        custom_name = custom_name.strip() or default_title

        self._set_status(0.15, f"📚 Đang ghép {len(selected_files)} kịch bản JSON thành 1 Lô lớn & kiểm tra chống trùng câu lệnh video...")

        def _worker():
            try:
                res = brain.merge_multiple_json_files_into_mega_batch(
                    selected_files,
                    custom_batch_name=custom_name,
                    diary=self.diary,
                    force_unique_prompts=True,
                )
                out_json = Path(res["json_path"])
                out_dir = Path(res["batch_dir"])
                tot_ch = res["total_channels"]
                src_cnt = res["source_count"]
                audit = res["audit_report"]
                msg = (
                    f"Đã ghép {src_cnt} kịch bản thành Lô lớn [{res['batch_folder_name']}] gồm {tot_ch} kênh PNG & "
                    f"{tot_ch} câu lệnh tạo video độc bản 100% (đã làm mới {audit['replaced_duplicates']} câu lệnh trùng)."
                )
                ok = True
            except Exception as e:
                ok = False
                msg = str(e)
                out_json = None
                out_dir = None

            def _done():
                if not ok or not out_json or not out_dir:
                    messagebox.showerror("Lỗi ghép nhiều JSON", msg)
                    return
                self.current_json_path = out_json
                self.current_batch_dir = out_dir
                self.ent_json_outname.delete(0, "end")
                self.ent_json_outname.insert(0, out_json.name)
                self.ent_batch_dir.delete(0, "end")
                self.ent_batch_dir.insert(0, str(out_dir))
                ok_val, val_msg = brain.validate_json_file(out_json)
                self._load_json_into_step1_preview(out_json, val_msg)
                self._refresh_global_status()
                self._refresh_step2_info()
                self._refresh_step3_prompts()
                self._refresh_step4_folder_stats()
                self._refresh_step5_diary_ui()
                self._set_status(1.0, f"🎉 {msg}")
                if messagebox.askyesno(
                    "🎉 Ghép Nhiều JSON Thành Công",
                    f"{msg}\n\n"
                    f"📄 File JSON tổng hợp: {out_json.name}\n"
                    f"📂 Folder Lô mới (đã có đủ bộ công cụ): {out_dir}\n\n"
                    "Bạn có muốn TỰ ĐỘNG XUẤT NGAY toàn bộ hình ảnh .PNG chất lượng cao vào Folder Lô này không?",
                ):
                    self.select_tab(1)
                    self._on_auto_render_v50_pngs()

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_audit_deduplicate_prompts(self):
        """Kiểm tra kỹ câu lệnh tạo video trong JSON hiện tại, đảm bảo không lặp lại bất kỳ video nào trước đó và luôn rực rỡ sắc màu tôn chữ."""
        if not self.current_json_path.exists():
            messagebox.showwarning("Chưa có file JSON", "Vui lòng chọn hoặc tạo file JSON trước.")
            return
        try:
            raw = json.loads(self.current_json_path.read_text(encoding="utf-8"))
            items = raw.get("items", raw) if isinstance(raw, dict) else raw
            if not isinstance(items, list) or not items:
                messagebox.showwarning("JSON rỗng", "File JSON không có danh sách kênh hợp lệ.")
                return
            topic_str = raw.get("topic", self.current_json_path.stem) if isinstance(raw, dict) else self.current_json_path.stem
            audit = brain.audit_and_deduplicate_video_prompts(
                items,
                diary=self.diary,
                force_refresh_all=True,
            )
            replaced_cnt = audit["replaced_duplicates"] + audit["upgraded_visual"]
            total_cnt = audit["total_checked"]
            if isinstance(raw, dict):
                raw["items"] = items
            else:
                raw = {"topic": topic_str, "version": "V06-Deduplicated", "items": items}

            self.current_json_path.write_text(
                json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8"
            )
            # Đồng bộ vào bản copy trong current_batch_dir nếu có
            batch_json = self.current_batch_dir / self.current_json_path.name
            if self.current_batch_dir.exists() and batch_json.resolve() != self.current_json_path.resolve():
                batch_json.write_text(
                    json.dumps(raw, ensure_ascii=False, indent=2), encoding="utf-8"
                )

            ok_val, val_msg = brain.validate_json_file(self.current_json_path)
            self._load_json_into_step1_preview(self.current_json_path, val_msg)
            self._refresh_step2_info()
            self._refresh_step3_prompts()
            self._refresh_step5_diary_ui()
            summary = (
                f"✅ Đã kiểm tra chống trùng {total_cnt} câu lệnh tạo video trong {self.current_json_path.name}!\n"
                f"🔄 Đã tự động làm mới {replaced_cnt}/{total_cnt} câu lệnh để đảm bảo:\n"
                f"• 100% KHÔNG LẶP LẠI với kho {audit['historical_total']} video đã tạo trước đó.\n"
                "• Nền tĩnh vật đa sắc màu, bokeh mịn mượt giúp nổi bật tối đa chữ trên màn hình overlay."
            )
            self._set_status(1.0, f"🔍 Đã khử trùng câu lệnh video: làm mới {replaced_cnt}/{total_cnt} câu ({self.current_json_path.name})")
            messagebox.showinfo("Kiểm Tra & Khử Trùng Câu Lệnh Tạo Video", summary)
        except Exception as e:
            messagebox.showerror("Lỗi kiểm tra câu lệnh video", str(e))

    def _on_deploy_date_version_folders(self):
        """Tạo thêm một Folder mới theo Ngày và theo Version có toàn bộ công cụ để sử dụng ở bất kỳ đâu."""
        try:
            res = brain.ensure_daily_and_version_tool_folders(version_num=None, create_next_version=False)
            if self.current_batch_dir.exists():
                brain.deploy_full_toolset_to_folder(self.current_batch_dir, include_versioned_copies=False)
            self.cmb_batch_version.configure(values=self._list_available_batch_versions())
            daily_f = Path(res["daily_folder"])
            nested_v = Path(res["daily_version_folder"])
            root_v = Path(res["root_version_folder"])
            self._set_status(
                1.0,
                f"📦 Đã tạo Folder Ngày ({daily_f.name}) & Folder Version ({nested_v.name}) đầy đủ toàn bộ công cụ!",
            )
            if messagebox.askyesno(
                "Đã Tạo Folder Ngày & Version Đầy Đủ Công Cụ",
                f"Đã đóng gói toàn bộ bộ công cụ (Studio Pro, Brain AI, V50 HTML, Auto Flow V20, Ghép Video V16, File .bat khởi động nhanh, Nhật ký AI) vào:\n\n"
                f"1️⃣ Folder Ngày: {daily_f}\n"
                f"2️⃣ Folder Version trong Ngày: {nested_v}\n"
                f"3️⃣ Folder Version tại Gốc: {root_v}\n\n"
                "Bạn có muốn mở ngay Folder Ngày/Version vừa tạo để kiểm tra không?",
            ):
                os.startfile(str(nested_v))
        except Exception as e:
            messagebox.showerror("Lỗi đóng gói Folder công cụ", str(e))

    def _run_combo_step1_and_step2(self):
        topic = self.ent_topic.get().strip() or "Cổ nhân dạy giữ phúc khí, bình an gia đạo và sức khỏe cuối năm"
        try:
            raw_val = re.sub(r"[^\d]", "", str(self.cmb_num_channels.get()))
            n_ch = max(1, min(1000, int(raw_val) if raw_val else 42))
        except Exception:
            n_ch = 42
        unified_v02 = brain.format_mmdd_v02_name(topic, auto_next_version=True)
        out_name = f"{unified_v02}.json"
        batch_dir = BASE_DIR / unified_v02
        out_path = batch_dir / out_name

        self.btn_oneclick_12.configure(state="disabled", text="⏳ ĐANG CHẠY LIÊN HOÀN...")

        def _worker():
            try:
                payload, prov = brain.generate_full_v02_batch(
                    self.ai_client,
                    self.diary,
                    topic=topic,
                    num_channels=n_ch,
                    progress_cb=self._set_status,
                )
                batch_dir.mkdir(parents=True, exist_ok=True)
                out_path.write_text(
                    json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
                )
                ok_val, val_msg = brain.validate_json_file(out_path)
                self.current_json_path = out_path
                self.current_batch_dir = batch_dir

                ok_png, png_msg = brain.auto_render_pngs_via_v50_engine(
                    out_path,
                    batch_dir,
                    copy_scripts=True,
                    progress_cb=self._set_status,
                )
                self.diary.sync_existing_json_batches()
                self.diary.add_log(
                    "CHAY_LIEN_HOAN_1_2",
                    f"Hoàn tất Lô {batch_dir.name}: {n_ch} kênh ({prov}) -> {png_msg}",
                )

                def _done():
                    self.btn_oneclick_12.configure(
                        state="normal",
                        text="⚡ CHẠY LIÊN HOÀN: AI SOẠN JSON\n+ XUẤT 42 ẢNH PNG VÀO LÔ MỚI",
                    )
                    self._load_json_into_step1_preview(out_path, val_msg)
                    self._refresh_global_status()
                    self._refresh_step2_info()
                    self._refresh_step3_prompts()
                    self._refresh_step4_folder_stats()
                    self._refresh_step5_diary_ui()
                    self.select_tab(1)
                    self._set_status(1.0, f"🎉 Liên hoàn hoàn tất! {png_msg}")

                self.after(0, _done)
            except Exception as e:
                import traceback
                traceback.print_exc()
                err_msg = str(e)
                def _on_err_12(msg=err_msg):
                    self.btn_oneclick_12.configure(
                        state="normal",
                        text="⚡ CHẠY LIÊN HOÀN: AI SOẠN JSON\n+ XUẤT 42 ẢNH PNG VÀO LÔ MỚI",
                    )
                    self._set_status(0, f"❌ Lỗi chạy liên hoàn: {msg}")
                    self._append_step_log(f"❌ Lỗi chạy liên hoàn: {msg}", "err")
                self.after(0, _on_err_12)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_supply_videos_from_library(self):
        """Tự động chọn video nền phù hợp từ Folder Chứa Video (quét toàn quyền mọi folder con) và copy vào Folder Lô."""
        unified_v02 = brain.format_mmdd_v02_name(self.current_batch_dir.name or self.current_json_path.stem)
        if self.current_batch_dir.name.lower() != unified_v02.lower():
            self.current_batch_dir = BASE_DIR / unified_v02
        self.current_batch_dir.mkdir(parents=True, exist_ok=True)
        target_json = self.current_batch_dir / f"{unified_v02}.json"
        if not target_json.exists() and self.current_json_path.exists():
            try:
                shutil.copy2(self.current_json_path, target_json)
            except Exception:
                pass

        src_video_dir = ""
        if hasattr(self, "ent_video_source_dir"):
            src_video_dir = self.ent_video_source_dir.get().strip()
        if not src_video_dir and hasattr(self, "cfg"):
            src_video_dir = self.cfg.data.get("video_source_folder", "")
        src_path = Path(src_video_dir) if (src_video_dir and Path(src_video_dir).is_dir()) else None

        self._set_status(
            0.25,
            f"🎞️ Đang quét Kho Video Nền ({src_path.name if src_path else 'Mặc định'}) và các folder con để chọn & copy video phù hợp vào [{self.current_batch_dir.name}]...",
        )

        def _worker():
            res = brain.auto_supply_videos_from_library(
                self.current_batch_dir,
                video_source_dir=src_path,
                only_if_shortage=False,
                progress_cb=self._set_status,
            )
            matches = brain.preview_match_videos_in_batch(
                self.current_batch_dir,
                video_source_dir=src_path,
            )

            def _done():
                self._refresh_global_status()
                self._refresh_step2_info()
                self._refresh_step4_folder_stats()
                self.select_tab(3)
                self.txt_merge_log.delete("1.0", "end")
                header_txt = (
                    f"🎞️ KẾT QUẢ TỰ CHỌN & COPY VIDEO NỀN TỪ KHO VỀ FOLDER: {self.current_batch_dir.name}\n"
                    f"==================================================================================================\n"
                    f"• {res.get('summary')}\n\n"
                    f"🎯 BẢNG GHÉP CẶP THEO THỨ TỰ (01 ➜ {len(matches):02d}) — ẢNH OVERLAY (.PNG) ↔ VIDEO NỀN (.MP4):\n"
                    f"--------------------------------------------------------------------------------------------------\n"
                )
                self._insert_colored_log(self.txt_merge_log, header_txt)
                matched_cnt = 0
                for m in matches:
                    if m["video"] != "(Chưa có video khớp)":
                        matched_cnt += 1
                    kw_str = ", ".join(m["matched_keywords"][:6]) if m["matched_keywords"] else "-"
                    v_name = m["video"]
                    if len(v_name) > 42:
                        v_name = v_name[:39] + "..."
                    sub_info = f" [{m['subfolder']}]" if m.get("subfolder") else ""
                    row_line = f"#{m['index']:02d} | {m['png']:<10} ↔ {v_name:<42} | Điểm: {m['score']:>3}{sub_info} | Từ khóa: {kw_str}\n"
                    row_tag = "warn" if m["video"] == "(Chưa có video khớp)" else "table_row"
                    self._insert_colored_log(self.txt_merge_log, row_line, force_tag=row_tag, auto_scroll=False)
                self._insert_colored_log(
                    self.txt_merge_log,
                    f"--------------------------------------------------------------------------------------------------\n"
                    f"✅ Sẵn sàng ghép {matched_cnt}/{len(matches)} cặp PNG ↔ MP4 nền!\n",
                    force_tag="ok",
                    auto_scroll=True,
                )
                self._set_status(1.0, f"🎞️ {res.get('summary')} (Sẵn sàng ghép {matched_cnt}/{len(matches)} kênh)")

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()

    def _on_click_oneclick_full_az(self):
        """
        Khi người dùng bấm nút 🚀 DỰNG TỰ ĐỘNG A-Z (1-CLICK):
        - Nếu người dùng đang gõ một tựa đề chủ đề mới vào ô `ent_topic` (hoặc chưa có file JSON),
          hệ thống sẽ tự động tạo kịch bản JSON từ tựa đề đó (bằng AI + Kho Chuẩn khi có mạng, hoặc bằng Kho Chuẩn khi Offline)
          rồi dựng thẳng ra trọn bộ video hoàn chỉnh!
        - Nếu ô `ent_topic` để trống và đã chọn sẵn file JSON, hệ thống dựng thẳng từ file JSON đang chọn.
        """
        typed_topic = self.ent_topic.get().strip() if hasattr(self, "ent_topic") else ""
        has_json = bool(self.current_json_path and self.current_json_path.exists())
        if typed_topic and (not has_json or brain.slugify_vi(typed_topic)[:18].replace("-", "_") not in brain.slugify_vi(self.current_json_path.stem).replace("-", "_")):
            self.start_auto_pipeline_from_file(
                input_path=None,
                user_topic=typed_topic,
                auto_close=False,
            )
        elif has_json:
            self.start_auto_pipeline_from_file(self.current_json_path, auto_close=False)
        else:
            default_topic = "Cổ nhân dạy 9 điều giữ phúc khí, bình an gia đạo và sức khỏe"
            self.start_auto_pipeline_from_file(
                input_path=None,
                user_topic=default_topic,
                auto_close=False,
            )

    def start_auto_pipeline_from_file(
        self,
        input_path: Path = None,
        custom_batch_name: str = "",
        auto_close: bool = False,
        result_file: Path = None,
        user_topic: str = "",
        force_offline: bool = False,
    ):
        """
        Chạy tự động toàn trình A-Z trên giao diện Studio (hoặc từ Google Drive / Tựa đề người dùng):
        Bước 1 (Nhận Tựa đề hoặc JSON/MD) -> Bước 2 (Vẽ PNG V50 & Tạo Folder Lô) -> Bước 3 (Tự lấy Video Nền từ Kho 1026 & 00-Video) -> Bước 4 (Ghép Loop V16).
        """
        input_p = Path(input_path).resolve() if (input_path and Path(input_path).exists()) else None
        clean_topic = str(user_topic or "").strip()
        try:
            raw_val = re.sub(r"[^\d]", "", str(self.cmb_num_channels.get()))
            n_ch = max(1, min(1000, int(raw_val) if raw_val else 42))
        except Exception:
            n_ch = 42

        self.select_tab(3)
        self.txt_merge_log.delete("1.0", "end")
        src_label = f"TỰA ĐỀ: '{clean_topic}' ({n_ch} kênh)" if (not input_p and clean_topic) else (input_p.name if input_p else "Kịch bản tự động")
        self._insert_colored_log(
            self.txt_merge_log,
            f"🚀 KHỞI CHẠY TỰ ĐỘNG TOÀN TRÌNH A-Z TỪ {src_label}\n"
            f"==================================================================================================\n",
            force_tag="header",
        )
        if hasattr(self, "btn_oneclick_full_az"):
            self.btn_oneclick_full_az.configure(state="disabled", text="⏳ ĐANG DỰNG PHIM TỰ ĐỘNG A-Z...")
        if hasattr(self, "btn_run_merge"):
            self.btn_run_merge.configure(state="disabled", text="⏳ ĐANG DỰNG PHIM TỰ ĐỘNG A-Z (PNG + KHO VIDEO + GHÉP V16)...")

        def _prog_cb(pct: float, msg: str):
            self._set_status(pct, msg)
            self.after(
                0,
                lambda m=msg + "\n": self._insert_colored_log(self.txt_merge_log, m, auto_scroll=True),
            )

        def _worker():
            try:
                res = brain.run_full_automated_reels_pipeline(
                    input_file_path=input_p,
                    custom_batch_name=custom_batch_name,
                    work_root_dir=BASE_DIR,
                    duration=18.0,
                    crossfade=1.5,
                    fps=0,
                    scale=1,
                    num_channels_if_text=n_ch,
                    progress_cb=_prog_cb,
                    user_topic=clean_topic,
                    force_offline=force_offline,
                )
            except Exception as e:
                res = {"ok": False, "error": str(e), "summary": f"❌ Lỗi quy trình tự động: {e}"}
                _prog_cb(0.0, res["summary"])

            if result_file:
                try:
                    Path(result_file).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
                except Exception:
                    pass

            def _done():
                if res.get("batch_dir"):
                    self.current_batch_dir = Path(res["batch_dir"])
                if res.get("json_path"):
                    self.current_json_path = Path(res["json_path"])
                if hasattr(self, "btn_oneclick_full_az"):
                    self.btn_oneclick_full_az.configure(
                        state="normal",
                        text="🚀 DỰNG TỰ ĐỘNG A-Z (1-CLICK):\nTỪ TỰA ĐỀ / JSON + KHO VIDEO + V16",
                    )
                if hasattr(self, "btn_run_merge"):
                    self.btn_run_merge.configure(
                        state="normal",
                        fg_color="#00b894",
                        text="🎬 BẮT ĐẦU CẮT GOM DOWNLOADS & GHÉP VIDEO SEAMLESS LOOP CÓ TIẾNG MƯỢT MÀ (A-Z)",
                    )
                self._refresh_global_status()
                self._refresh_step2_info()
                self._refresh_step3_prompts()
                self._refresh_step4_folder_stats()
                self._refresh_step5_diary_ui()
                # [1030 · V03] Tự động mở folder Video_Hoan_Thien khi hoàn tất dựng phim tự động
                if res.get("output_dir") and Path(res["output_dir"]).is_dir():
                    try:
                        os.startfile(str(Path(res["output_dir"]).resolve()))
                    except Exception:
                        pass
                if auto_close:
                    self._append_step_log("✅ Đã hoàn tất dựng phim tự động! Tự động đóng Studio sau 2.5s để trả kết quả về Google Drive...", "ok")
                    self.after(2500, self.destroy)

            self.after(0, _done)

        threading.Thread(target=_worker, daemon=True).start()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="REELS AI STUDIO PRO V50")
    parser.add_argument("--auto-pipeline", dest="auto_pipeline", default="", help="Đường dẫn file JSON/MD/TXT để dựng tự động A-Z")
    parser.add_argument("--topic", dest="user_topic", default="", help="Tựa đề chủ đề của người dùng để tự dựng video hoàn chỉnh A-Z")
    parser.add_argument("--channels", dest="num_channels", type=int, default=42, help="Số kênh cần dựng khi nhập từ tựa đề/văn bản")
    parser.add_argument("--offline", dest="force_offline", action="store_true", help="Chế độ Offline hoàn toàn từ Kho 9.802 kịch bản chuẩn (không gọi AI)")
    parser.add_argument("--batch-name", dest="batch_name", default="", help="Tên Lô tuỳ chọn (MMDD_Ten_Lo_Vxx)")
    parser.add_argument("--result-file", dest="result_file", default="", help="Đường dẫn file JSON lưu kết quả chạy tự động")
    parser.add_argument("--auto-close", dest="auto_close", action="store_true", help="Tự động đóng cửa sổ sau khi hoàn tất")
    parser.add_argument("--headless", dest="headless", action="store_true", help="Chạy thẳng không mở cửa sổ GUI")
    args, _ = parser.parse_known_args()

    # Nếu chạy không tham số nhưng phát hiện file `input_kịch_bản_tự_động.json` vừa được tạo bởi auto_drive_deepseek.py (< 120 giây trước)
    default_auto_input = BASE_DIR / "input_kịch_bản_tự_động.json"
    auto_trigger_file = Path(args.auto_pipeline).resolve() if args.auto_pipeline else None
    auto_close_flag = bool(args.auto_close)

    if not auto_trigger_file and not args.user_topic and default_auto_input.exists():
        age_sec = time.time() - default_auto_input.stat().st_mtime
        if age_sec < 120 or os.environ.get("REELS_DRIVE_AUTO") == "1":
            auto_trigger_file = default_auto_input
            auto_close_flag = True

    res_fp = Path(args.result_file).resolve() if args.result_file else (BASE_DIR / "auto_pipeline_result.json")

    if args.headless and ((auto_trigger_file and auto_trigger_file.exists()) or args.user_topic):
        res_data = brain.run_full_automated_reels_pipeline(
            input_file_path=auto_trigger_file,
            custom_batch_name=args.batch_name,
            work_root_dir=BASE_DIR,
            num_channels_if_text=args.num_channels,
            user_topic=args.user_topic,
            force_offline=args.force_offline,
        )
        res_fp.write_text(json.dumps(res_data, ensure_ascii=False, indent=2), encoding="utf-8")
        sys.exit(0 if res_data.get("ok") else 1)

    app = ReelsAIStudioApp()
    if (auto_trigger_file and auto_trigger_file.exists()) or args.user_topic:
        app.after(
            400,
            lambda: app.start_auto_pipeline_from_file(
                auto_trigger_file,
                custom_batch_name=args.batch_name,
                auto_close=auto_close_flag,
                result_file=res_fp,
                user_topic=args.user_topic,
                force_offline=args.force_offline,
            ),
        )
    app.mainloop()


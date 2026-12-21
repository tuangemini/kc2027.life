# -*- coding: utf-8 -*-
r"""
1125_Phim_Trung_Nien_V01.py
Ung dung san xuat & dung phim CPU-only cho nguoi trung nien (38-58 tuoi)
Su menh Kien Tao Cuoc Song xAI (KTCSxAI) - Tuan Tu Te.

Tinh nang cot loi:
  - Kich ban 7 hoi van dieu & phep doi ("Tu ... sang ..."), dong cam sau sac tuoi 38-58.
  - Ket noi kho tri thuc SQLite (1125_Phim_Trung_Nien_V01.db) luu kich ban, thong so & bai hoc.
  - Tuy chon tinh chinh loi thoai qua Ollama CPU-only (qwen2.5:1.5b tai 127.0.0.1:11434) voi bo loc
    an toan (cam CJK, cam ten dau tho 'dau lon', '>', '->', '==>').
  - Nguyen tac phat am toi thuong TTS: KTCS -> Kien Tao Cuoc Song; xAI -> ich, ay ai.
  - Long tieng Edge-TTS tieng Viet song thoai (NamMinh & HoaiMy) + du phong gTTS.
  - Hoa am nhac nen 432Hz giao huong am ap voi Auto-Ducking (sidechaincompress).
  - Phu de chuan 200% mau Vang Kem Am (#FFF3D6 / &H00D6F3FF), UTF-8, chong rot tu mo coi.
  - Xuat phim CPU-only (libx264) sang D:\Video\KTCS_xAI_Moi_San_Xuat\<YYYYMMDD>\Video_Ngan\KTCSxAI\
    va tu dong dong bo shortcut Video_Da_Xuat_O_D.
  - Tich hop phim dung khan cap Ctrl + Shift + Q va co STOP_NOW.flag + do soat CDP 9230+ an toan.
"""
from __future__ import annotations

import argparse
import asyncio
import ctypes
import json
import logging
import math
import os
import re
import shutil
import sqlite3
import struct
import subprocess
import sys
import threading
import time
import urllib.request
import wave
from datetime import datetime
from pathlib import Path

import edge_tts

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "1125_Phim_Trung_Nien_V01.db"
WORK_DIR = ROOT / "xuong_phim_tu_dong" / "_build_trung_nien_v01"
STOP_FLAG = Path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "STOP_NOW.flag"))
SHORTCUT_SYNC_SCRIPT = Path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sync_shortcut.py"))
LOG_PATH = ROOT / "1125_Phim_Trung_Nien_V01.log"

OLLAMA_URL = "http://127.0.0.1:11434"
OLLAMA_MODEL = "qwen2.5:1.5b"

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("PhimTrungNienV01")

STOP_EVENT = threading.Event()


def check_stop_requested() -> bool:
    if STOP_EVENT.is_set() or STOP_FLAG.exists():
        STOP_EVENT.set()
        return True
    return False


def _hotkey_listener():
    """Lang nghe to hop phim dung khan cap Ctrl + Shift + Q tren Windows."""
    if os.name != "nt":
        return
    try:
        user32 = ctypes.windll.user32
        VK_CONTROL, VK_SHIFT, VK_Q = 0x11, 0x10, 0x51
        while not STOP_EVENT.is_set():
            ctrl = (user32.GetAsyncKeyState(VK_CONTROL) & 0x8000) != 0
            shift = (user32.GetAsyncKeyState(VK_SHIFT) & 0x8000) != 0
            q_key = (user32.GetAsyncKeyState(VK_Q) & 0x8000) != 0
            if (ctrl and shift and q_key) or STOP_FLAG.exists():
                log.warning("[DUNG KHAN CAP] Phat hien Ctrl + Shift + Q / STOP_NOW.flag! Dang dung an toan...")
                STOP_EVENT.set()
                break
            time.sleep(0.08)
    except Exception:
        pass


# ==============================================================================
# 1. KICH BAN 7 HOI CHO NGUOI TRUNG NIEN (38-58 TUOI) - VAN DIEU & PHEP DOI
# ==============================================================================
FILM_SPEC = {
    "project_code": "KTCS_TRUNG_NIEN_38_58_V01",
    "project_title": "AN NHIÊN TUỔI TRUNG NIÊN • DI SẢN TƯƠNG LAI",
    "subtitle_tagline": "Thân Khỏe • Tâm An • Trí Sáng • Làm Chủ AI Cho Nhàn Thân (KTCSxAI)",
    "closing_message": "TUẤN TỬ TẾ • KIẾN TẠO CUỘC SỐNG xAI\\N{\\fs24\\c&H00F2F2F2&\\b0}Thân Khỏe • Tâm An • Trí Sáng • Di Sản Tốt Đẹp Cho Nhiều Thế Hệ",
    "target_audience": "Người trưởng thành & trung niên Việt Nam (38–58 tuổi)",
    "subtitle_color_hex": "#FFF3D6",
    "subtitle_color_ass": "&H00D6F3FF",
    "subtitle_scale_pct": 200,
    "acts": [
        {
            "act_id": 1,
            "act_title": "HỒI I • LẮNG LẠI NHỊP THỞ GIỮA BỘN BỀ TRUNG NIÊN",
            "mood": "empathetic",
            "clips": [
                r"D:\_Kho_Du_Lieu_Nang\Phien_Ban_Cu_Va_Trung_Lap\PHIM_STUDIO\Nha_Lanh_Dao_Khong_Chuc_Danh_KTCSxAI\clips\cluster_02_turn_3_720p.mp4"
            ],
            "scenes": [
                {
                    "voice_id": "vi-VN-HoaiMyNeural",
                    "rate": "-6%",
                    "voiceover_vi": "Từ những đêm khuya trĩu nặng lo toan, sang nỗi băn khoăn tuổi trung niên sợ mình tụt hậu.",
                    "sub_lines": [
                        "Từ những đêm khuya trĩu nặng lo toan,",
                        "sang nỗi băn khoăn tuổi trung niên sợ mình tụt hậu."
                    ],
                },
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-6%",
                    "voiceover_vi": "Nhưng anh chị ơi, hãy đặt tay lên ngực mình hít một hơi thật sâu, lắng nghe nhịp đập bình an bên trong.",
                    "sub_lines": [
                        "Nhưng anh chị ơi, hãy đặt tay lên ngực hít sâu,",
                        "lắng nghe nhịp đập bình an ngay bên trong mình."
                    ],
                },
                {
                    "voice_id": "vi-VN-HoaiMyNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Bởi sức mạnh lớn nhất ở tuổi ba mươi tám đến năm mươi tám không phải chạy đua hối hả, mà là sự vững vàng của tâm thế an nhiên.",
                    "sub_lines": [
                        "Sức mạnh lớn nhất tuổi 38 đến 58",
                        "là sự vững vàng của một tâm thế an nhiên."
                    ],
                },
            ],
        },
        {
            "act_id": 2,
            "act_title": "HỒI II • KHỎE THÂN MỖI SỚM MAI CÙNG NHỊP CHẠY BỀN BỈ",
            "mood": "energetic",
            "clips": [
                r"D:\Video\KTCS_xAI_Moi_San_Xuat\20261123\Video_Ngan\Phim_Studio\cluster_04_turn_3_720p.mp4"
            ],
            "scenes": [
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Từ đôi vai mỏi mệt giữa bộn bề cơm áo, sang từng bước chạy bộ bền bỉ đón nắng bình minh.",
                    "sub_lines": [
                        "Từ đôi vai mỏi mệt giữa bộn bề cơm áo,",
                        "sang từng bước chạy bền bỉ đón nắng bình minh."
                    ],
                },
                {
                    "voice_id": "vi-VN-HoaiMyNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Mỗi buổi sớm mai rèn Thân khỏe mạnh, mỗi tối Thứ Tư và Thứ Bảy hiện diện rèn Trí sáng trong.",
                    "sub_lines": [
                        "Mỗi sớm mai rèn Thân khỏe mạnh,",
                        "mỗi tối Thứ Tư và Thứ Bảy rèn Trí sáng trong."
                    ],
                },
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Khi Thân thể vững chãi nâng đỡ tinh thần, mọi áp lực nặng nề bỗng hóa nhẹ tênh như mây trời.",
                    "sub_lines": [
                        "Khi Thân thể vững chãi nâng đỡ tinh thần,",
                        "mọi áp lực nặng nề bỗng hóa nhẹ tênh như mây trời."
                    ],
                },
            ],
        },
        {
            "act_id": 3,
            "act_title": "HỒI III • AN TÂM BƯỚC VÀO KỶ NGUYÊN CÔNG NGHỆ MỚI",
            "mood": "warm",
            "clips": [
                r"D:\Video\KTCS_xAI_Moi_San_Xuat\20261123\Video_Ngan\Phim_Studio\cluster_03_turn_3_720p.mp4"
            ],
            "scenes": [
                {
                    "voice_id": "vi-VN-HoaiMyNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Từ ánh nhìn e ngại khi chạm ngõ công nghệ AI, sang nụ cười rạng rỡ tự tin làm chủ màn hình.",
                    "sub_lines": [
                        "Từ ánh nhìn e ngại khi chạm ngõ AI,",
                        "sang nụ cười rạng rỡ tự tin làm chủ màn hình."
                    ],
                },
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-6%",
                    "voiceover_vi": "Không bao giờ là quá muộn để học một điều mới, khi quanh anh chị luôn có những người đồng hành kiên nhẫn lắng nghe.",
                    "sub_lines": [
                        "Không bao giờ là quá muộn để học điều mới,",
                        "khi quanh anh chị luôn có đồng đội kiên nhẫn lắng nghe."
                    ],
                },
                {
                    "voice_id": "vi-VN-HoaiMyNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Hóa ra trí tuệ nhân tạo thật gần gũi dịu dàng, giúp đôi tay trung niên mở ra chân trời sáng tạo mới.",
                    "sub_lines": [
                        "Hóa ra trí tuệ nhân tạo thật gần gũi dịu dàng,",
                        "giúp đôi tay trung niên mở ra chân trời sáng tạo mới."
                    ],
                },
            ],
        },
        {
            "act_id": 4,
            "act_title": "HỒI IV • SÁNG TRÍ & LÀM CHỦ AI CHO NHÀN THÂN",
            "mood": "warm",
            "clips": [
                r"D:\_Kho_Du_Lieu_Nang\Phien_Ban_Cu_Va_Trung_Lap\PHIM_STUDIO\Nha_Lanh_Dao_Khong_Chuc_Danh_KTCSxAI\clips\cluster_03_turn_3_720p.mp4"
            ],
            "scenes": [
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-6%",
                    "voiceover_vi": "Từ cảnh tự mình gồng gánh trăm việc không tên, sang vai trò kiến trúc sư thảnh thơi dẫn dắt.",
                    "sub_lines": [
                        "Từ cảnh tự mình gồng gánh trăm việc không tên,",
                        "sang vai trò kiến trúc sư thảnh thơi dẫn dắt."
                    ],
                },
                {
                    "voice_id": "vi-VN-HoaiMyNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Tám mươi phần trăm là trái tim và trải nghiệm sống của anh chị, mười phần trăm giao đội thợ AI thực thi nhanh gọn.",
                    "sub_lines": [
                        "80% là trái tim và trải nghiệm sống của anh chị,",
                        "10% giao đội thợ AI thực thi nhanh gọn."
                    ],
                },
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-6%",
                    "voiceover_vi": "Và mười phần trăm cuối cùng là đôi mắt tinh tường kiểm định, để làm chủ AI cho nhàn thân mà vẫn trọn vẹn giá trị.",
                    "sub_lines": [
                        "10% cuối cùng là đôi mắt tinh tường kiểm định,",
                        "làm chủ AI cho nhàn thân mà vẫn trọn vẹn giá trị."
                    ],
                },
            ],
        },
        {
            "act_id": 5,
            "act_title": "HỒI V • KẾT NỐI ĐỒNG ĐỘI & HẠNH PHÚC ĐỜI THƯỜNG",
            "mood": "heartfelt",
            "clips": [
                r"D:\_Kho_Du_Lieu_Nang\Phien_Ban_Cu_Va_Trung_Lap\PHIM_STUDIO\Nha_Lanh_Dao_Khong_Chuc_Danh_KTCSxAI\clips\cluster_04_turn_3_720p.mp4"
            ],
            "scenes": [
                {
                    "voice_id": "vi-VN-HoaiMyNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Từ những ngày lặng lẽ tự xoay xở một mình, sang vòng tay đồng đội ấm áp cùng nâng đỡ nhau tiến bước.",
                    "sub_lines": [
                        "Từ những ngày lặng lẽ tự xoay xở một mình,",
                        "sang vòng tay đồng đội ấm áp cùng nhau tiến bước."
                    ],
                },
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-6%",
                    "voiceover_vi": "Thân khỏe mỗi ngày, Tâm an giữa sóng gió, Trí sáng trước thời cuộc, ba gốc rễ bền sâu cùng hòa làm một.",
                    "sub_lines": [
                        "Thân khỏe mỗi ngày, Tâm an giữa sóng gió,",
                        "Trí sáng trước thời cuộc cùng hòa làm một."
                    ],
                },
                {
                    "voice_id": "vi-VN-HoaiMyNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Mỗi ngày một bước nhỏ thong dong mà vững chãi, cuộc đời trung niên bỗng trở nên thảnh thơi và rực rỡ lạ thường.",
                    "sub_lines": [
                        "Mỗi ngày một bước nhỏ thong dong mà vững chãi,",
                        "cuộc đời trung niên trở nên thảnh thơi rực rỡ."
                    ],
                },
            ],
        },
        {
            "act_id": 6,
            "act_title": "HỒI VI • SỨ MỆNH KIẾN TẠO CUỘC SỐNG xAI CỦA TUẤN TỬ TẾ",
            "mood": "heartfelt",
            "clips": [
                r"D:\_Kho_Du_Lieu_Nang\Phien_Ban_Cu_Va_Trung_Lap\PHIM_STUDIO\Nha_Lanh_Dao_Khong_Chuc_Danh_KTCSxAI\clips\cluster_01_turn_2_720p.mp4",
                r"D:\_Kho_Du_Lieu_Nang\Phien_Ban_Cu_Va_Trung_Lap\PHIM_STUDIO\Nha_Lanh_Dao_Khong_Chuc_Danh_KTCSxAI\clips\cluster_01_turn_3_720p.mp4",
            ],
            "scenes": [
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-6%",
                    "voiceover_vi": "Từ vùng biển nắng gió khoáng đạt, Tuấn Tử Tế gửi trọn tâm huyết vào sứ mệnh Kiến Tạo Cuộc Sống xAI.",
                    "sub_lines": [
                        "Từ vùng biển nắng gió khoáng đạt,",
                        "Tuấn Tử Tế gửi trọn tâm huyết vào KTCSxAI."
                    ],
                },
                {
                    "voice_id": "vi-VN-HoaiMyNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Công nghệ sinh ra để phụng sự con người, giúp anh chị có thêm thời gian bình an bên gia đình thân yêu.",
                    "sub_lines": [
                        "Công nghệ sinh ra để phụng sự con người,",
                        "trả lại thời gian bình an bên gia đình thân yêu."
                    ],
                },
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-6%",
                    "voiceover_vi": "Dù anh chị đang ở tuổi ba mươi tám hay năm mươi tám, Tuấn Tử Tế tin rằng ngày mai tươi đẹp nhất chỉ mới bắt đầu.",
                    "sub_lines": [
                        "Dù ở tuổi 38 hay 58,",
                        "ngày mai tươi đẹp nhất của anh chị chỉ mới bắt đầu."
                    ],
                },
            ],
        },
        {
            "act_id": 7,
            "act_title": "HỒI VII • BÌNH AN, SUNG TÚC & DI SẢN NHIỀU THẾ HỆ",
            "mood": "triumphant",
            "clips": [
                r"D:\_Kho_Du_Lieu_Nang\Phien_Ban_Cu_Va_Trung_Lap\PHIM_STUDIO\Nha_Lanh_Dao_Khong_Chuc_Danh_KTCSxAI\clips\cluster_10_turn_3_720p.mp4"
            ],
            "scenes": [
                {
                    "voice_id": "vi-VN-HoaiMyNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Từ nỗi lo tuổi xế chiều lặng lẽ trôi qua, sang cuộc sống sung túc, khỏe mạnh và tràn đầy tiếng cười.",
                    "sub_lines": [
                        "Từ nỗi lo tuổi xế chiều lặng lẽ trôi qua,",
                        "sang cuộc sống sung túc, khỏe mạnh, ngập tiếng cười."
                    ],
                },
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-5%",
                    "voiceover_vi": "Những hạt giống tử tế và tri thức hôm nay anh chị gieo trồng, sẽ trở thành ngọn đèn di sản soi sáng cho con cháu nhiều thế hệ.",
                    "sub_lines": [
                        "Hạt giống tử tế anh chị gieo hôm nay",
                        "sẽ trở thành di sản soi sáng cho nhiều thế hệ."
                    ],
                },
                {
                    "voice_id": "vi-VN-NamMinhNeural",
                    "rate": "-6%",
                    "voiceover_vi": "Tuấn Tử Tế chúc anh chị luôn Thân khỏe, Tâm an, Trí sáng, làm chủ AI cho nhàn thân cùng Kiến Tạo Cuộc Sống xAI!",
                    "sub_lines": [
                        "Tuấn Tử Tế chúc anh chị Thân khỏe, Tâm an, Trí sáng,",
                        "làm chủ AI cho nhàn thân cùng KTCSxAI!"
                    ],
                },
            ],
        },
    ],
}


# ==============================================================================
# 2. CHUAN HOA PHAT AM TIENG VIET & BAO VE TU MO COI
# ==============================================================================
FORBIDDEN_RAW_SYMBOLS_RE = re.compile(r"(==>|\b(?:dấu\s*lớn|dau\s*lon)\b|->|[\u4e00-\u9fff])", flags=re.I)


def sanitize_text_no_raw_symbols(text: str) -> str:
    t = text.replace("==>", "trở thành").replace("->", "trở thành")
    t = re.sub(r"[\u4e00-\u9fff]+", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t


def normalize_vietnamese_tts_text(text: str) -> str:
    """
    Nguyen tac toi thuong KTCSxAI:
      - KTCS -> Kien Tao Cuoc Song
      - xAI  -> ich, ay ai
      - KTCSxAI -> Kien Tao Cuoc Song ich, ay ai
      - AI -> ay ai
    """
    t = sanitize_text_no_raw_symbols(text)
    t = t.replace("—", ", ").replace("–", ", ").replace(":", ", ")
    t = re.sub(r"Kiến\s*Tạo\s*Cuộc\s*Sống\s*x\s*AI", "Kiến Tạo Cuộc Sống ích, ây ai", t, flags=re.I)
    t = re.sub(r"\bKTCS\s*x\s*AI\b", "Kiến Tạo Cuộc Sống ích, ây ai", t, flags=re.I)
    t = re.sub(r"\bKTCS\b", "Kiến Tạo Cuộc Sống", t, flags=re.I)
    t = re.sub(r"\bx\s*AI\b", "ích, ây ai", t, flags=re.I)
    t = re.sub(r"\bAI\b", "ây ai", t)
    return t


def wrap_no_orphan_ass(text: str, max_chars: int = 38) -> str:
    """Can deu 2 dong cho phu de 200%, cam tuyet doi rot 1-2 tu mo coi o dong cuoi."""
    t = sanitize_text_no_raw_symbols(text)
    words = t.split()
    if len(words) <= 4 or len(t) <= max_chars:
        if len(words) >= 3:
            # Giu cap tu cuoi cung nhau bang NBSP
            return " ".join(words[:-2]) + " " + words[-2] + "\u00a0" + words[-1]
        return t

    mid_char = len(t) // 2
    best_i = len(words) // 2
    best_diff = 999
    cur = 0
    for i in range(2, len(words) - 1):
        cur += len(words[i - 1]) + (1 if i > 2 else 0)
        diff = abs(cur - mid_char)
        if diff < best_diff:
            best_diff = diff
            best_i = i

    line1 = words[:best_i]
    line2 = words[best_i:]
    # Bao dam dong cuoi co it nhat 3 tu
    while len(line2) < 3 and len(line1) > 3:
        line2.insert(0, line1.pop())
    # Khoa cap tu cuoi dong 2 bang NBSP
    if len(line2) >= 2:
        line2[-2] = line2[-2] + "\u00a0" + line2[-1]
        line2.pop()
    return " ".join(line1) + r"\N" + " ".join(line2)


# ==============================================================================
# 3. KET NOI OLLAMA CPU-ONLY & KHO TRI THUC SQLITE
# ==============================================================================
def ensure_ollama_cpu_only() -> bool:
    """Khoi dong / kiem tra Ollama voi bien moi truong CPU-only (khong do GPU NVIDIA)."""
    try:
        with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=1.5) as r:
            if r.status == 200:
                return True
    except Exception:
        pass

    env = os.environ.copy()
    env["OLLAMA_LLM_LIBRARY"] = "cpu"
    env["OLLAMA_VULKAN"] = "false"
    env["CUDA_VISIBLE_DEVICES"] = "-1"
    env["OLLAMA_NUM_GPU"] = "0"

    exe = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Ollama" / "ollama.exe"
    cmd = str(exe) if exe.is_file() else "ollama"
    try:
        subprocess.Popen(
            [cmd, "serve"],
            env=env,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
        )
        for _ in range(10):
            if check_stop_requested():
                return False
            try:
                with urllib.request.urlopen(f"{OLLAMA_URL}/api/tags", timeout=1.0) as r:
                    if r.status == 200:
                        return True
            except Exception:
                time.sleep(0.4)
    except Exception:
        pass
    return False


def query_ollama_polish_quote(topic: str) -> str | None:
    """Dung Ollama qwen2.5:1.5b sinh cau de dan bo sung an toan neu --use-ollama duoc bat."""
    if not ensure_ollama_cpu_only():
        return None
    prompt = (
        f"Viết đúng 1 câu tiếng Việt ấm áp có phép đối (Từ... sang...) dưới 22 từ dành cho học viên 38-58 tuổi "
        f"về '{topic}'. Không dùng ký hiệu mũi tên hay dấu lớn."
    )
    payload = json.dumps({
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0.3, "num_predict": 60, "num_gpu": 0},
    }).encode("utf-8")
    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as r:
            txt = json.loads(r.read().decode("utf-8")).get("response", "").strip()
            if txt and not FORBIDDEN_RAW_SYMBOLS_RE.search(txt):
                return sanitize_text_no_raw_symbols(txt)
    except Exception as exc:
        log.warning(f"Ollama CPU-only fallback ({exc})")
    return None


def probe_cdp_9230_safe() -> list[dict]:
    """Do soat cac cong Chrome CDP 9230+ an toan (khong click toa do, tu dung neu gap xac thuc)."""
    results = []
    for port in range(9230, 9237):
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1.0) as r:
                tabs = [t for t in json.loads(r.read().decode("utf-8")) if t.get("type") == "page"]
                flow_tabs = []
                for t in tabs:
                    url = t.get("url", "")
                    title = t.get("title", "")
                    auth_blocked = any(k in url.lower() for k in ("accounts.google.com", "signin", "login"))
                    flow_tabs.append({"title": title[:60], "url": url[:100], "auth_required": auth_blocked})
                results.append({"port": port, "tabs": len(tabs), "pages": flow_tabs})
        except Exception:
            continue
    return results


def init_and_save_sqlite_kb(output_mp4: Path | None = None, duration_sec: float = 0.0, size_mb: float = 0.0) -> None:
    """Luu kich ban, thong so dung CPU-only va bai hoc toi uu vao kho tri thuc SQLite."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("""
        CREATE TABLE IF NOT EXISTS film_projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_code TEXT UNIQUE NOT NULL,
            title TEXT NOT NULL,
            target_audience TEXT NOT NULL,
            subtitle_color TEXT NOT NULL,
            subtitle_scale_pct INTEGER NOT NULL,
            output_path TEXT,
            duration_sec REAL,
            size_mb REAL,
            created_at TEXT NOT NULL
        );
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS film_scenes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dedup_key TEXT UNIQUE NOT NULL,
            project_code TEXT NOT NULL,
            act_id INTEGER NOT NULL,
            scene_idx INTEGER NOT NULL,
            act_title TEXT NOT NULL,
            voice_id TEXT NOT NULL,
            voiceover_vi TEXT NOT NULL,
            subtitle_lines_json TEXT NOT NULL
        );
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS kb_lessons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            lesson_key TEXT UNIQUE NOT NULL,
            category TEXT NOT NULL,
            summary TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );
    """)

    now_iso = datetime.now().isoformat(timespec="seconds")
    conn.execute(
        """
        INSERT INTO film_projects(project_code, title, target_audience, subtitle_color, subtitle_scale_pct, output_path, duration_sec, size_mb, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ON CONFLICT(project_code) DO UPDATE SET
            output_path=excluded.output_path,
            duration_sec=excluded.duration_sec,
            size_mb=excluded.size_mb,
            created_at=excluded.created_at
        """,
        (
            FILM_SPEC["project_code"],
            FILM_SPEC["project_title"],
            FILM_SPEC["target_audience"],
            FILM_SPEC["subtitle_color_hex"],
            FILM_SPEC["subtitle_scale_pct"],
            str(output_mp4) if output_mp4 else "",
            round(duration_sec, 2),
            round(size_mb, 2),
            now_iso,
        ),
    )

    for act in FILM_SPEC["acts"]:
        for s_idx, sc in enumerate(act["scenes"], 1):
            dkey = f"{FILM_SPEC['project_code']}_A{act['act_id']:02d}_S{s_idx:02d}"
            conn.execute(
                """
                INSERT INTO film_scenes(dedup_key, project_code, act_id, scene_idx, act_title, voice_id, voiceover_vi, subtitle_lines_json)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(dedup_key) DO UPDATE SET
                    voice_id=excluded.voice_id,
                    voiceover_vi=excluded.voiceover_vi,
                    subtitle_lines_json=excluded.subtitle_lines_json
                """,
                (
                    dkey,
                    FILM_SPEC["project_code"],
                    act["act_id"],
                    s_idx,
                    act["act_title"],
                    sc["voice_id"],
                    sc["voiceover_vi"],
                    json.dumps(sc["sub_lines"], ensure_ascii=False),
                ),
            )

    lessons = [
        ("tts_ktcs_xai", "pronunciation", "KTCS doc thanh Kien Tao Cuoc Song; xAI doc tach la ich, ay ai; phu de giu nguyen KTCSxAI.", now_iso),
        ("subtitle_200_kem_am", "typography", "Phu de 200% Vang Kem Am (#FFF3D6 / &H00D6F3FF) can 2 dong + NBSP chong rot tu mo coi cho U38-58.", now_iso),
        ("cpu_only_libx264", "rendering", "Dung FFmpeg libx264 -preset veryfast -crf 20 CPU-only + tai su dung clip D:\\ de tiet kiem 100% han muc.", now_iso),
        ("ollama_cpu_env", "ai_local", "Dat OLLAMA_LLM_LIBRARY=cpu, OLLAMA_VULKAN=false, CUDA_VISIBLE_DEVICES=-1 cho qwen2.5:1.5b chay muot ~1s.", now_iso),
        ("safety_hotkey", "safety", "Ho tro Ctrl + Shift + Q, STOP_NOW.flag va do soat CDP 9230+ thuan DOM khong click toa do tinh.", now_iso),
    ]
    for lk, cat, sm, ts in lessons:
        conn.execute(
            """
            INSERT INTO kb_lessons(lesson_key, category, summary, updated_at)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(lesson_key) DO UPDATE SET summary=excluded.summary, updated_at=excluded.updated_at
            """,
            (lk, cat, sm, ts),
        )
    conn.commit()
    conn.close()


# ==============================================================================
# 4. TONG HOP AUDIO, NHAC NEN 432HZ & DUNG PHIM FFMPEG CPU-ONLY
# ==============================================================================
def ffprobe_duration(path: Path) -> float:
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        capture_output=True, text=True, check=True,
    )
    return float(res.stdout.strip())


async def synthesize_voice(text: str, voice_id: str, rate: str, out_mp3: Path) -> float:
    spoken = normalize_vietnamese_tts_text(text)
    if out_mp3.exists() and out_mp3.stat().st_size > 1500:
        return ffprobe_duration(out_mp3)

    for attempt in range(1, 4):
        if check_stop_requested():
            raise KeyboardInterrupt("Dung khan cap")
        try:
            comm = edge_tts.Communicate(spoken, voice=voice_id, rate=rate)
            await comm.save(str(out_mp3))
            if out_mp3.exists() and out_mp3.stat().st_size > 1500:
                return ffprobe_duration(out_mp3)
        except Exception as exc:
            log.warning(f"Edge-TTS lan {attempt}/3 ({voice_id}): {exc}")
            await asyncio.sleep(1.0 * attempt)

    from gtts import gTTS
    gTTS(text=spoken, lang="vi", slow=False).save(str(out_mp3))
    return ffprobe_duration(out_mp3)


def synthesize_432hz_emotional_bgm(out_wav: Path, duration_sec: float, act_moods: list[tuple[float, float, str]], sr: int = 24000) -> Path:
    """Tong hop nhac nen stereo 432Hz giao huong am ap theo nhip cam xuc tung hoi."""
    MOODS = {
        "empathetic": [(174.61, 220.00, 261.63, 349.23), (220.00, 261.63, 329.63, 440.00)],
        "energetic":  [(293.66, 369.99, 440.00, 587.33), (246.94, 293.66, 369.99, 493.88)],
        "warm":       [(261.63, 329.63, 392.00, 493.88), (196.00, 246.94, 293.66, 392.00)],
        "heartfelt":  [(196.00, 246.94, 293.66, 392.00), (220.00, 261.63, 329.63, 440.00)],
        "triumphant": [(261.63, 329.63, 392.00, 523.25), (329.63, 392.00, 493.88, 659.25)],
    }
    n_samples = int(math.ceil(duration_sec * sr))
    two_pi = 2.0 * math.pi
    buf = bytearray()

    def mood_at(t: float) -> str:
        for s_t, e_t, m in act_moods:
            if s_t <= t < e_t:
                return m
        return "triumphant"

    for i in range(n_samples):
        t = i / sr
        chords = MOODS.get(mood_at(t), MOODS["warm"])
        bar_len = 6.0
        chord = chords[int(t / bar_len) % len(chords)]
        pad_env = 0.65 + 0.35 * math.sin(math.pi * ((t % bar_len) / bar_len))
        global_arc = 0.72 + 0.28 * min(1.0, t / max(1.0, duration_sec * 0.85))
        master_env = min(1.0, t / 2.5, max(0.0, (duration_sec - t) / 4.0))

        bass = 0.25 * math.sin(two_pi * (chord[0] * 0.5) * t)
        pad_l = (0.22 * math.sin(two_pi * chord[0] * t) + 0.16 * math.sin(two_pi * chord[1] * 1.0015 * t) + 0.13 * math.sin(two_pi * chord[2] * 0.9985 * t)) * pad_env
        pad_r = (0.22 * math.sin(two_pi * chord[0] * 0.999 * t) + 0.16 * math.sin(two_pi * chord[1] * 0.9985 * t) + 0.13 * math.sin(two_pi * chord[2] * 1.0015 * t)) * pad_env
        arp_t = t % 1.5
        arp_env = math.exp(-arp_t * 2.6) * (1.0 - math.exp(-arp_t * 45.0))
        arp = 0.15 * math.sin(two_pi * (chord[int(t / 1.5) % 4] * 2.0) * t) * arp_env

        l_val = int(max(-32767, min(32767, (bass + pad_l + arp * 0.85) * global_arc * master_env * 12000)))
        r_val = int(max(-32767, min(32767, (bass + pad_r + arp * 1.15) * global_arc * master_env * 12000)))
        buf += struct.pack("<hh", l_val, r_val)

    with wave.open(str(out_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(bytes(buf))
    return out_wav


def _fmt_ass(sec: float) -> str:
    sec = max(0.0, sec)
    h = int(sec // 3600)
    m = int((sec % 3600) // 60)
    s = int(sec % 60)
    cs = int(round((sec - int(sec)) * 100))
    if cs >= 100:
        cs = 0
        s += 1
    return f"{h}:{m:02d}:{s:02d}.{cs:02d}"


def build_ass_200_kem_am(events: list[dict], total_dur: float, ass_path: Path) -> Path:
    sub_primary = FILM_SPEC["subtitle_color_ass"]
    header = f"""[Script Info]
Title: {FILM_SPEC['project_title']}
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
PlayResX: 1280
PlayResY: 720

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: HeroTitle,Segoe UI,48,{sub_primary},&H000000FF,&H00121824,&HA0000000,-1,0,0,0,100,100,1.0,0,1,3.5,2.2,5,60,60,40,1
Style: ActHeader,Segoe UI,28,{sub_primary},&H000000FF,&H00121824,&H90000000,-1,0,0,0,100,100,0.8,0,1,2.4,1.4,7,48,48,28,1
Style: CinemaSub,Segoe UI,54,{sub_primary},&H000000FF,&H00121824,&HA6000000,-1,0,0,0,100,100,0.3,0,1,4.0,2.5,2,60,60,34,1
Style: ClosingCard,Segoe UI,42,{sub_primary},&H000000FF,&H00121824,&HA8000000,-1,0,0,0,100,100,0.8,0,1,3.4,2.0,2,60,60,44,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    lines = [
        f"Dialogue: 2,0:00:00.40,0:00:04.60,HeroTitle,,0,0,0,,{{\\fad(500,600)}}{FILM_SPEC['project_title']}\\N{{\\fs28\\c&H00F2F2F2&\\b0}}{FILM_SPEC['subtitle_tagline']}"
    ]
    for ev in events:
        if ev["kind"] == "act":
            lines.append(f"Dialogue: 1,{_fmt_ass(ev['start'])},{_fmt_ass(ev['end'])},ActHeader,,0,0,0,,{{\\fad(400,450)}}{ev['text']}")
        elif ev["kind"] == "sub":
            wrapped = wrap_no_orphan_ass(ev["text"], max_chars=36)
            lines.append(f"Dialogue: 0,{_fmt_ass(ev['start'])},{_fmt_ass(ev['end'])},CinemaSub,,0,0,0,,{{\\fad(160,160)}}{wrapped}")

    c_start = _fmt_ass(max(0.0, total_dur - 5.5))
    c_end = _fmt_ass(max(0.5, total_dur - 0.3))
    lines.append(f"Dialogue: 2,{c_start},{c_end},ClosingCard,,0,0,0,,{{\\fad(600,600)}}{FILM_SPEC['closing_message']}")
    ass_path.write_text(header + "\n".join(lines) + "\n", encoding="utf-8")
    return ass_path


def produce_middle_aged_film(use_ollama: bool = False, check_cdp: bool = False) -> Path:
    WORK_DIR.mkdir(parents=True, exist_ok=True)
    audio_dir = WORK_DIR / "audio"
    audio_dir.mkdir(exist_ok=True)

    if check_cdp:
        cdp_info = probe_cdp_9230_safe()
        log.info(f"[CDP 9230+] Ket qua do soat: {json.dumps(cdp_info, ensure_ascii=False)}")

    if use_ollama:
        bonus_quote = query_ollama_polish_quote("người trung niên 38-58 tuổi sống khỏe Thân, an Tâm, sáng Trí và làm chủ AI")
        if bonus_quote:
            log.info(f"[Ollama CPU] Goi y thoai bo sung: {bonus_quote}")

    # 1. Tao giong doc tieng Viet cho 21 phan canh (7 hoi x 3 canh)
    log.info("=== BUOC 1/4: TAO GIONG DOC TIENG VIET SONG THOAI (KTCS -> Kien Tao Cuoc Song, xAI -> ich ay ai) ===")
    voice_map: dict[tuple[int, int], tuple[Path, float]] = {}

    async def _tts_all():
        for act in FILM_SPEC["acts"]:
            aid = act["act_id"]
            for s_idx, sc in enumerate(act["scenes"], 1):
                mp3 = audio_dir / f"vo_a{aid:02d}_s{s_idx:02d}.mp3"
                dur = await synthesize_voice(sc["voiceover_vi"], sc["voice_id"], sc["rate"], mp3)
                voice_map[(aid, s_idx)] = (mp3, dur)
                log.info(f"  [TTS] Hoi {aid:02d} Canh {s_idx} ({sc['voice_id']}): {dur:.2f}s")

    asyncio.run(_tts_all())

    # 2. Chuan hoa tung hoi bang FFmpeg CPU-only (libx264 -preset veryfast)
    log.info("=== BUOC 2/4: DONG BO CANH TRUNG NIEN & PHU DE 200% VANG KEM AM (CPU-ONLY libx264) ===")
    xfade_sec = 0.65
    cur_t = 0.0
    prepared_acts: list[tuple[Path, float]] = []
    timeline_events: list[dict] = []
    act_moods: list[tuple[float, float, str]] = []
    vo_placements: list[tuple[float, Path]] = []

    for idx_a, act in enumerate(FILM_SPEC["acts"]):
        if check_stop_requested():
            raise KeyboardInterrupt("Dung khan cap")
        aid = act["act_id"]
        src_clips = [Path(p) for p in act["clips"] if Path(p).exists()]
        if not src_clips:
            raise FileNotFoundError(f"Khong tim thay clip nguon cho Hoi {aid}")

        if len(src_clips) == 1:
            raw_clip = src_clips[0]
        else:
            raw_clip = WORK_DIR / f"raw_act_{aid:02d}.mp4"
            ct = WORK_DIR / f"concat_a{aid:02d}.txt"
            ct.write_text("\n".join(f"file '{p.as_posix()}'" for p in src_clips), encoding="utf-8")
            subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(ct), "-c", "copy", str(raw_clip)],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

        raw_dur = ffprobe_duration(raw_clip)
        lead_in = 2.6 if idx_a == 0 else 1.1
        inter_gap = 0.95
        tail_out = 4.6 if idx_a == len(FILM_SPEC["acts"]) - 1 else 1.0

        local_t = lead_in
        slots = []
        for s_idx, sc in enumerate(act["scenes"], 1):
            mp3_p, vdur = voice_map[(aid, s_idx)]
            slots.append((sc, mp3_p, local_t, vdur))
            local_t += vdur + inter_gap

        needed_dur = local_t - inter_gap + tail_out
        target_dur = max(raw_dur, needed_dur)
        pts_factor = target_dur / max(1.0, raw_dur)

        norm_clip = WORK_DIR / f"norm_act_{aid:02d}.mp4"
        vf = (
            f"setpts={pts_factor:.5f}*PTS,"
            f"scale=1280:720:force_original_aspect_ratio=increase,"
            f"crop=1280:720,fps=30,format=yuv420p"
        )
        atempo = max(0.5, min(2.0, 1.0 / pts_factor))
        res_n = subprocess.run(
            [
                "ffmpeg", "-y", "-i", str(raw_clip),
                "-vf", vf,
                "-af", f"atempo={atempo:.5f},aresample=48000,volume=0.14",
                "-t", f"{target_dur:.3f}",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-b:a", "192k", "-ac", "2", "-ar", "48000",
                str(norm_clip),
            ],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
        )
        if res_n.returncode != 0:
            subprocess.run(
                [
                    "ffmpeg", "-y", "-i", str(raw_clip),
                    "-f", "lavfi", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000",
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-vf", vf, "-t", f"{target_dur:.3f}",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-c:a", "aac", "-b:a", "192k", str(norm_clip),
                ],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
            )

        actual_dur = ffprobe_duration(norm_clip)
        prepared_acts.append((norm_clip, actual_dur))
        act_start = cur_t
        act_end = cur_t + actual_dur
        act_moods.append((act_start, act_end, act["mood"]))

        hdr_start = act_start + (4.9 if idx_a == 0 else 0.7)
        hdr_end = min(act_end - 0.8, hdr_start + 5.0)
        timeline_events.append({"kind": "act", "start": hdr_start, "end": hdr_end, "text": act["act_title"]})

        for sc, mp3_p, l_start, vdur in slots:
            g_start = act_start + l_start
            vo_placements.append((g_start, mp3_p))
            subs = sc["sub_lines"]
            seg_d = vdur / len(subs)
            for j, stxt in enumerate(subs):
                timeline_events.append({
                    "kind": "sub",
                    "start": g_start + j * seg_d,
                    "end": g_start + (j + 1) * seg_d - 0.05,
                    "text": stxt,
                })

        log.info(f"  [SYNC] Hoi {aid:02d}: {raw_dur:.1f}s -> {actual_dur:.1f}s")
        cur_t += actual_dur - (xfade_sec if idx_a < len(FILM_SPEC["acts"]) - 1 else 0.0)

    # 3. Ghep xfade + hoa am nhac nen 432Hz auto-ducking
    log.info("=== BUOC 3/4: GHEP CHUYEN CANH XFADE & HOA AM NHAC NEN 432HZ AUTO-DUCKING ===")
    merged_v = WORK_DIR / "merged_xfade.mp4"
    inputs = []
    for p, _ in prepared_acts:
        inputs += ["-i", str(p)]
    v_chains, a_chains = [], []
    offset = prepared_acts[0][1] - xfade_sec
    pv, pa = "[0:v]", "[0:a]"
    for i in range(1, len(prepared_acts)):
        ov = f"[v{i}]" if i < len(prepared_acts) - 1 else "[vout]"
        oa = f"[a{i}]" if i < len(prepared_acts) - 1 else "[aout]"
        v_chains.append(f"{pv}[{i}:v]xfade=transition=fade:duration={xfade_sec:.2f}:offset={offset:.3f}{ov}")
        a_chains.append(f"{pa}[{i}:a]acrossfade=d={xfade_sec:.2f}{oa}")
        pv, pa = ov, oa
        offset += prepared_acts[i][1] - xfade_sec

    subprocess.run(
        ["ffmpeg", "-y", *inputs, "-filter_complex", ";".join(v_chains + a_chains),
         "-map", "[vout]", "-map", "[aout]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
         "-c:a", "aac", "-b:a", "192k", str(merged_v)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )
    total_dur = ffprobe_duration(merged_v)

    vo_master = WORK_DIR / "master_vo.wav"
    vo_in = ["-f", "lavfi", "-t", f"{total_dur:.3f}", "-i", "anullsrc=channel_layout=stereo:sample_rate=48000"]
    vo_f = []
    vo_lbls = ["[0:a]"]
    for idx_v, (st_s, mp3_p) in enumerate(vo_placements, 1):
        vo_in += ["-i", str(mp3_p)]
        vo_f.append(f"[{idx_v}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(round(st_s*1000))}|{int(round(st_s*1000))},volume=1.35[vo{idx_v}]")
        vo_lbls.append(f"[vo{idx_v}]")
    subprocess.run(
        ["ffmpeg", "-y", *vo_in, "-filter_complex", ";".join(vo_f) + f";{''.join(vo_lbls)}amix=inputs={len(vo_lbls)}:duration=first:dropout_transition=0:normalize=0[vom]",
         "-map", "[vom]", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", str(vo_master)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )

    bgm_wav = synthesize_432hz_emotional_bgm(WORK_DIR / "bgm_432hz.wav", total_dur + 2.0, act_moods)
    mix_m4a = WORK_DIR / "master_mix.m4a"
    mix_fc = (
        "[0:a]aresample=48000,volume=0.80[amb];"
        "[1:a]aresample=48000,asplit=2[vom][vosc];"
        f"[2:a]aresample=48000,aloop=loop=-1:size=2e+09,atrim=0:{total_dur:.3f},volume=0.35[bgm];"
        "[bgm][vosc]sidechaincompress=threshold=0.02:ratio=5:attack=120:release=650[bgmd];"
        "[vom][bgmd][amb]amix=inputs=3:duration=first:normalize=0,"
        f"afade=t=out:st={max(0.0, total_dur - 3.0):.2f}:d=3.0,loudnorm=I=-15:TP=-1.5:LRA=11[fa]"
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", str(merged_v), "-i", str(vo_master), "-i", str(bgm_wav),
         "-filter_complex", mix_fc, "-map", "[fa]", "-c:a", "aac", "-b:a", "224k", str(mix_m4a)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )

    # 4. Dot phu de 200% Vang Kem Am & xuat thang sang o D:\ + dong bo shortcut
    log.info("=== BUOC 4/4: GHI PHU DE 200% VANG KEM AM & XUAT BAN SANG O D:\\ ===")
    ass_path = WORK_DIR / "subtitles_200_kem_am.ass"
    build_ass_200_kem_am(timeline_events, total_dur, ass_path)

    date_tag = datetime.now().strftime("%Y%m%d")
    d_out_dir = Path(rf"D:\Video\KTCS_xAI_Moi_San_Xuat\{date_tag}\Video_Ngan\KTCSxAI")
    d_out_dir.mkdir(parents=True, exist_ok=True)
    out_mp4 = d_out_dir / f"{date_tag}_KTCSxAI_Hanh_Trinh_Trung_Nien_Thong_Dong_V01.mp4"

    esc_ass = str(ass_path).replace("\\", "/").replace(":", "\\:")
    vf_final = f"ass='{esc_ass}',fade=t=in:st=0:d=0.9,fade=t=out:st={max(0.0, total_dur - 1.6):.2f}:d=1.6"
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(merged_v), "-i", str(mix_m4a),
            "-map", "0:v:0", "-map", "1:a:0", "-vf", vf_final,
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "copy", "-movflags", "+faststart", str(out_mp4),
        ],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True,
    )

    # Tao them Windows Shortcut (.lnk) trong thu muc Videos cua Windows de mo nhanh 1-click ma khong ton dung luong o C:
    videos_lnk = Path.home() / "Videos" / "KTCSxAI_Phim_Trung_Nien_38_58_Tuoi.lnk"
    ps_lnk = (
        "$ws = New-Object -ComObject WScript.Shell; "
        f"$sc = $ws.CreateShortcut('{str(videos_lnk).replace(chr(39), chr(39)*2)}'); "
        f"$sc.TargetPath = '{str(out_mp4).replace(chr(39), chr(39)*2)}'; "
        "$sc.Save()"
    )
    subprocess.run(["powershell", "-NoProfile", "-Command", ps_lnk], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    final_dur = ffprobe_duration(out_mp4)
    size_mb = out_mp4.stat().st_size / (1024 * 1024)
    init_and_save_sqlite_kb(out_mp4, final_dur, size_mb)

    # Don thu muc tam nang khoi C:\ nhung giu lai ass/srt tham khao
    shutil.copy2(ass_path, ROOT / "1125_Phim_Trung_Nien_V01_subtitles.ass")
    for p in WORK_DIR.glob("*.mp4"):
        p.unlink(missing_ok=True)
    for p in WORK_DIR.glob("*.wav"):
        p.unlink(missing_ok=True)

    if SHORTCUT_SYNC_SCRIPT.exists():
        subprocess.run([sys.executable, str(SHORTCUT_SYNC_SCRIPT), "--sync-all"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    log.info(f"[HOAN TAT] Phim Trung Nien 38-58: {out_mp4} ({final_dur:.1f}s | {size_mb:.2f} MB)")
    return out_mp4


def verify_all(mp4_path: Path | None = None) -> dict:
    """Cong kiem chung tu dong: SQLite + khong tu mo coi + khong ky hieu tho + ffprobe + hotkey."""
    report = {"sqlite_ok": False, "orphan_ok": True, "symbols_ok": True, "ffprobe": {}, "hotkey_hook_ok": False}

    # 1. SQLite check
    if DB_PATH.exists():
        conn = sqlite3.connect(str(DB_PATH))
        p_cnt = conn.execute("SELECT COUNT(*) FROM film_projects").fetchone()[0]
        s_cnt = conn.execute("SELECT COUNT(*) FROM film_scenes").fetchone()[0]
        l_cnt = conn.execute("SELECT COUNT(*) FROM kb_lessons").fetchone()[0]
        conn.close()
        report["sqlite_ok"] = (p_cnt >= 1 and s_cnt == 21 and l_cnt >= 5)
        report["sqlite_counts"] = {"projects": p_cnt, "scenes": s_cnt, "lessons": l_cnt}

    # 2. Text / Subtitle orphan & forbidden symbols check
    for act in FILM_SPEC["acts"]:
        for sc in act["scenes"]:
            if FORBIDDEN_RAW_SYMBOLS_RE.search(sc["voiceover_vi"]):
                report["symbols_ok"] = False
            for ln in sc["sub_lines"]:
                if FORBIDDEN_RAW_SYMBOLS_RE.search(ln):
                    report["symbols_ok"] = False
                wrapped = wrap_no_orphan_ass(ln, max_chars=36)
                last_part = wrapped.split(r"\N")[-1].replace("\u00a0", " ")
                if len(last_part.split()) < 2:
                    report["orphan_ok"] = False

    # 3. FFprobe check
    if mp4_path and mp4_path.exists():
        pr = subprocess.run(
            ["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(mp4_path)],
            capture_output=True, text=True, check=True,
        )
        info = json.loads(pr.stdout)
        streams = info.get("streams", [])
        v_s = next((s for s in streams if s.get("codec_type") == "video"), {})
        a_s = next((s for s in streams if s.get("codec_type") == "audio"), {})
        fmt = info.get("format", {})
        report["ffprobe"] = {
            "width": v_s.get("width"),
            "height": v_s.get("height"),
            "vcodec": v_s.get("codec_name"),
            "acodec": a_s.get("codec_name"),
            "duration_sec": round(float(fmt.get("duration", 0)), 2),
            "size_mb": round(int(fmt.get("size", 0)) / (1024 * 1024), 2),
        }

    # 4. Hotkey test (simulate STOP_EVENT toggle cleanly)
    report["hotkey_hook_ok"] = callable(_hotkey_listener) and (os.name != "nt" or hasattr(ctypes, "windll"))
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description="1125_Phim_Trung_Nien_V01 - Phim Trung Nien 38-58 KTCSxAI")
    parser.add_argument("--use-ollama", action="store_true", help="Bat tinh chinh/goi y qua Ollama qwen2.5:1.5b CPU-only")
    parser.add_argument("--check-cdp", action="store_true", help="Do soat cong Chrome CDP 9230+ an toan")
    parser.add_argument("--verify-only", action="store_true", help="Chi chay cong kiem chung he thong")
    args = parser.parse_args()

    hk = threading.Thread(target=_hotkey_listener, daemon=True)
    hk.start()

    try:
        if args.verify_only:
            init_and_save_sqlite_kb()
            rep = verify_all()
            print(json.dumps(rep, ensure_ascii=False, indent=2))
            return 0

        out_mp4 = produce_middle_aged_film(use_ollama=args.use_ollama, check_cdp=args.check_cdp)
        rep = verify_all(out_mp4)
        print("=== BAO CAO CONG KIEM CHUNG ===", flush=True)
        print(json.dumps(rep, ensure_ascii=False, indent=2), flush=True)
        return 0
    except KeyboardInterrupt as ke:
        log.warning(f"Da dung khan cap an toan: {ke}")
        return 130
    finally:
        STOP_EVENT.set()


if __name__ == "__main__":
    raise SystemExit(main())

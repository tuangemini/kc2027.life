# -*- coding: utf-8 -*-
"""
KTCS AI FILM STUDIO V700 — Configuration & Environment Hub
Unified configuration for Vertex AI Omni, Gemini Psychology Director, Chrome CDP Ports & Media Paths.
"""
import os
import json
import urllib.request
from pathlib import Path
from dotenv import load_dotenv

STUDIO_DIR = Path(__file__).resolve().parent
WORKSPACE_ROOT = STUDIO_DIR.parent
LEGACY_AUTO_DIR = WORKSPACE_ROOT / "Auto_Film_Studio"

# Load .env from studio dir first, fallback to Auto_Film_Studio/.env
for env_candidate in (STUDIO_DIR / ".env", LEGACY_AUTO_DIR / ".env", WORKSPACE_ROOT / ".env"):
    if env_candidate.exists():
        load_dotenv(dotenv_path=env_candidate, override=False)

PROJECTS_DIR = STUDIO_DIR / "projects"
ASSETS_DIR = STUDIO_DIR / "assets"
PROJECTS_DIR.mkdir(parents=True, exist_ok=True)
ASSETS_DIR.mkdir(parents=True, exist_ok=True)

DEFAULT_CDP_PORTS = [9222, 9223, 9224, 9225, 9226, 9227, 9228, 9229, 9230]

# Signature Subtitle Color Presets (ASS &H00BBGGRR format)
SUBTITLE_COLOR_PRESETS = {
    "kem_am": {
        "label": "Vàng Kem Ấm (Mặc định thương hiệu Tuấn Tử Tế)",
        "hex": "#FFF3D6",
        "ass_primary": "&H00D6F3FF",
        "ass_outline": "&H00121824",
    },
    "vang_hoang_hon": {
        "label": "Vàng Hoàng Hôn (Hào hùng • Vinh danh)",
        "hex": "#FFE082",
        "ass_primary": "&H0082E0FF",
        "ass_outline": "&H000E1420",
    },
    "vang_nang_mai": {
        "label": "Vàng Nắng Mai (Khởi đầu • Hy vọng)",
        "hex": "#FDE68A",
        "ass_primary": "&H008AE6FD",
        "ass_outline": "&H0018140C",
    },
    "trang_ngoc": {
        "label": "Trắng Ngọc Trai (Hiện đại • Công nghệ AI)",
        "hex": "#F8FAFC",
        "ass_primary": "&H00FCFAF8",
        "ass_outline": "&H00101010",
    },
    "xanh_binh_an": {
        "label": "Xanh Ngọc Bình An (Chữa lành • Thiền)",
        "hex": "#D1FAE5",
        "ass_primary": "&H00E5FAD1",
        "ass_outline": "&H00142218",
    },
    "cam_ho_phach": {
        "label": "Cam Hổ Phách Dịu (Ấm áp • Kể chuyện)",
        "hex": "#FED7AA",
        "ass_primary": "&H00AAD7FE",
        "ass_outline": "&H001A120B",
    },
    "xanh_hy_vong": {
        "label": "Xanh Thiên Thanh (Tầm nhìn • Cất cánh)",
        "hex": "#DBEAFE",
        "ass_primary": "&H00FEEADB",
        "ass_outline": "&H000F172A",
    },
}

DEFAULT_SUBTITLE_SCALE_PCT = 200
DEFAULT_SUBTITLE_COLOR_KEY = "kem_am"

# Audience Psychology Profiles (Vietnamese Cultural & Emotional Blueprints)
AUDIENCE_PROFILES = {
    "ktcs_captains": {
        "label": "Cơ Trưởng & Cơ Phó KTCSxAI (Lãnh đạo phụng sự • 38-58 tuổi)",
        "age_range": "38–58 tuổi",
        "core_psychology": (
            "Những người trưởng thành giàu lòng tử tế, tự nguyện nhận trách nhiệm dẫn dắt đồng đội "
            "trên 9 Chuyên Cơ. Đôi lúc họ mệt mỏi, tự hỏi liệu mình có đủ giỏi công nghệ AI không, "
            "nhưng sâu thẳm trong tim họ khao khát được phụng sự, thấy đồng đội chuyển hóa và để lại di sản sống đẹp."
        ),
        "emotional_triggers": [
            "Sự công nhận thầm lặng (những tin nhắn hỏi thăm lúc đêm khuya)",
            "Cảm giác thuộc về một sứ mệnh lớn lao (9 Chuyên Cơ cùng cất cánh)",
            "Vòng tròn an toàn không phán xét trước công nghệ AI",
            "Kỷ luật tạo tự do (Vrace, Zoom 20h00, 3 bài Facebook)",
            "Hạnh phúc đi trước, thành tích theo sau"
        ],
        "preferred_voices": ("vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural"),
        "visual_palette": "Warm golden hour sunlight, deep navy blue, glowing amber accents, modern Vietnamese spaces & sky/aviation metaphors"
    },
    "middle_aged_growth": {
        "label": "Người Trưởng Thành & Trung Niên (Chữa lành & Làm chủ AI)",
        "age_range": "40–65 tuổi",
        "core_psychology": (
            "Đã đi qua nửa đời lo toan cho gia đình và sự nghiệp, nay muốn sống chậm lại, "
            "yêu thương bản thân, giữ tâm bình an, rèn thân vững chãi và tự tin làm chủ công nghệ mới."
        ),
        "emotional_triggers": [
            "Gương mặt thời gian và sự dịu dàng với chính mình",
            "Sức khỏe là tài sản quý giá nhất",
            "Công nghệ phục vụ con người, không bao giờ quá muộn để học"
        ],
        "preferred_voices": ("vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"),
        "visual_palette": "Soft morning sunlight, peaceful garden, warm wood interiors, gentle golden bokeh"
    },
    "entrepreneurs_leaders": {
        "label": "Doanh Nhân & Nhà Lãnh Đạo (Tầm nhìn & Di sản)",
        "age_range": "30–55 tuổi",
        "core_psychology": (
            "Chịu nhiều áp lực quyết định, khao khát xây dựng đội ngũ chủ động, "
            "văn hóa tin cậy và chuyển đổi số bằng AI để nhân bản giá trị."
        ),
        "emotional_triggers": [
            "Bản lĩnh tĩnh tại giữa sóng gió",
            "Đội ngũ đồng lòng cùng nhìn về một hướng",
            "Di sản bền vững vượt thời gian"
        ],
        "preferred_voices": ("vi-VN-NamMinhNeural", "vi-VN-HoaiMyNeural"),
        "visual_palette": "Architectural glass offices, sunrise skyline, cinematic warm-cool contrast"
    },
    "community_inspiration": {
        "label": "Cộng Đồng & Giáo Dục (Truyền cảm hứng sống tử tế)",
        "age_range": "Mọi lứa tuổi",
        "core_psychology": (
            "Khao khát kết nối chân thành, lan tỏa năng lượng tích cực, "
            "biến những hành động nhỏ bé mỗi ngày thành phép màu cho xã hội."
        ),
        "emotional_triggers": [
            "Khoảnh khắc tử tế đời thường",
            "Lòng biết ơn và nụ cười lan tỏa",
            "Sức mạnh của tập thể đồng lòng"
        ],
        "preferred_voices": ("vi-VN-HoaiMyNeural", "vi-VN-NamMinhNeural"),
        "visual_palette": "Vibrant natural daylight, genuine smiles, warm community gatherings"
    }
}


def get_genai_client():
    """Initialize Google GenAI client preferring Vertex AI (active billing) with API key fallback."""
    from google import genai

    project = os.getenv("GOOGLE_CLOUD_PROJECT", "vscode-511902")
    location = os.getenv("GOOGLE_CLOUD_LOCATION", "global")
    use_vertex = os.getenv("GOOGLE_GENAI_USE_VERTEXAI", "true").lower() in ("true", "1", "yes")

    if use_vertex:
        try:
            return genai.Client(vertexai=True, project=project, location=location)
        except Exception as exc:
            print(f"[WARN] Vertex AI init failed ({exc}), falling back to API Key...")

    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if api_key:
        return genai.Client(api_key=api_key)

    raise RuntimeError("Không tìm thấy cấu hình Vertex AI hoặc GEMINI_API_KEY hợp lệ trong file .env.")


def discover_cdp_browsers(ports=None):
    """Scan open Chrome Remote Debugging ports and return active tabs (Google Flow, Gemini, etc.)."""
    ports = ports or DEFAULT_CDP_PORTS
    found = []
    for port in ports:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/json/list", timeout=1.5) as resp:
                tabs = json.loads(resp.read().decode("utf-8", errors="replace"))
            page_tabs = [t for t in tabs if t.get("type") == "page"]
            flow_tabs = [t for t in page_tabs if "flow.google.com" in t.get("url", "") or "labs.google" in t.get("url", "")]
            gemini_tabs = [t for t in page_tabs if "gemini.google.com" in t.get("url", "")]
            found.append({
                "port": port,
                "total_tabs": len(page_tabs),
                "flow_tabs": flow_tabs,
                "gemini_tabs": gemini_tabs,
                "all_pages": page_tabs,
            })
        except Exception:
            continue
    return found


def find_default_avatar() -> Path | None:
    """Locate primary Master reference avatar image in studio assets."""
    for name in ("Avatar_TuanTuTe_Master_V700.jpg", "Avatar_TuanTuTe_Master_V700.png"):
        master = ASSETS_DIR / name
        if master.exists():
            return master
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    for folder in (ASSETS_DIR, LEGACY_AUTO_DIR / "assets", LEGACY_AUTO_DIR):
        if folder.exists():
            for p in folder.iterdir():
                if p.is_file() and p.suffix.lower() in exts:
                    return p
    return None


def find_avatar_references(max_refs: int = 3) -> list[Path]:
    """Return ordered list of reference avatar images (Master portrait + close-up facial refs) for 100% likeness."""
    refs: list[Path] = []
    for name in ("Avatar_TuanTuTe_Master_V700.jpg", "Avatar_TuanTuTe_Master_V700.png"):
        master = ASSETS_DIR / name
        if master.exists():
            refs.append(master)
            break
    ref_dir = ASSETS_DIR / "avatar_refs"
    if ref_dir.exists():
        for p in sorted(ref_dir.iterdir()):
            if p.is_file() and p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"} and p not in refs:
                refs.append(p)
    if not refs:
        d = find_default_avatar()
        if d:
            refs.append(d)
    return refs[:max_refs]

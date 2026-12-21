# -*- coding: utf-8 -*-
"""
KTCS AI FILM STUDIO V700 — Human Psychology & Context Director Engine
Deeply analyzes audience psychology, emotional state, screening time/context,
and crafts cohesive multi-act Vietnamese cinematic film blueprints.
"""
import json
import re
from pathlib import Path
from config import AUDIENCE_PROFILES, get_genai_client


PSYCHOLOGY_SYSTEM_PROMPT = """Bạn là Đạo Diễn Điện Ảnh & Chuyên Gia Tâm Lý Học Truyền Cảm Hứng hàng đầu Việt Nam.
Nhiệm vụ của bạn là thiết kế một kịch bản phim ngắn điện ảnh (Vietnamese Inspirational Film Blueprint) ở định dạng JSON chuẩn xác tuyệt đối.

NGUYÊN TẮC TÂM LÝ HỌC & NGHỆ THUẬT KỂ CHUYỆN:
1. Thấu hiểu sâu sắc tâm lý người xem: chạm vào nỗi trăn trở thầm kín trước, sau đó nâng đỡ bằng sự đồng cảm, đánh thức sứ mệnh bên trong, trao niềm tin bằng kỷ luật và tình thương, rồi bùng nổ cảm xúc tự hào & hành động.
2. Ngôn ngữ tiếng Việt phải giàu nhạc tính, tự nhiên, sâu lắng, sang trọng, dễ nghe khi đọc thành tiếng (tuyệt đối không sáo rỗng, không dịch máy).
3. Mỗi phân cảnh (scene) kéo dài khoảng 10–14 giây thoại (~25–38 từ tiếng Việt). Không viết quá dài cho 1 cảnh.
4. Các phân cảnh được nhóm thành các cụm (clusters), mỗi cụm TỐI ĐA 3 cảnh (scene 1 là "initial", scene 2 và 3 là "extension") để tương thích hoàn hảo với engine nối cảnh liên mạch 30 giây của AI.
5. `visual_prompt` PHẢI viết bằng tiếng Anh điện ảnh chuyên nghiệp (cinematic photography, lighting, camera movement, authentic Vietnamese people & settings, NO text, NO watermark, NO logos, NO subtitles).
6. Nếu cảnh có nhân vật chính (dùng ảnh tham chiếu), đặt `"use_avatar": true` và mô tả nhất quán trang phục/diện mạo khớp ảnh tham chiếu. Nếu là cảnh ẩn dụ, cộng đồng, học viên, bầu trời, đặt `"use_avatar": false`.
7. Phân bổ giọng đọc (`voice_id`) linh hoạt giữa `"vi-VN-NamMinhNeural"` (trầm ấm, bản lĩnh, hào hùng) và `"vi-VN-HoaiMyNeural"` (dịu dàng, truyền cảm, sâu lắng) để tạo nhịp điệu cảm xúc như phim tài liệu nghệ thuật.

CHỈ TRẢ VỀ JSON HỢP LỆ (không kèm markdown fence hay giải thích thừa) theo cấu trúc:
{
  "project_title": "Tên bộ phim",
  "subtitle_tagline": "Câu khẩu hiệu phụ đề mở đầu",
  "closing_message": "Thông điệp kết phim in trên màn hình",
  "aspect_ratio": "16:9",
  "target_duration_sec": 210,
  "psychology_analysis": {
    "audience_insight": "Phân tích tâm lý cốt lõi",
    "emotional_arc": "Hành trình cảm xúc từ đầu đến cuối",
    "screening_context": "Bối cảnh và khung giờ chiếu"
  },
  "clusters": [
    {
      "cluster_id": 1,
      "cluster_name": "Ten_Cum_Khong_Dau",
      "act_title": "HỒI I • TÊN HỒI",
      "mood": "contemplative | warm | empathetic | energetic | heartfelt | joyful | triumphant",
      "scenes": [
        {
          "scene_index": 1,
          "type": "initial",
          "use_avatar": false,
          "duration_sec": 10,
          "visual_prompt": "Cinematic 16:9 ...",
          "audio_prompt": "Ambient sound...",
          "voiceover_vi": "Lời bình tiếng Việt truyền cảm...",
          "voice_id": "vi-VN-NamMinhNeural",
          "voice_rate": "-6%",
          "voice_pitch": "-1Hz",
          "subtitle_lines": ["Dòng phụ đề 1 ngắn gọn", "Dòng phụ đề 2 giàu cảm xúc"]
        }
      ]
    }
  ]
}
"""


def generate_psychological_script(
    topic: str,
    audience_key: str = "ktcs_captains",
    screening_context: str = "Buổi học định kỳ mỗi 2 tuần tối Thứ Hai 19h30-20h00",
    duration_minutes: float = 3.5,
    aspect_ratio: str = "16:9",
    custom_notes: str = "",
    output_path: Path | None = None,
) -> dict:
    """Use Gemini to generate a deeply researched, psychologically tuned Vietnamese film script."""
    profile = AUDIENCE_PROFILES.get(audience_key, AUDIENCE_PROFILES["ktcs_captains"])
    num_scenes = max(6, min(24, int(round(duration_minutes * 60 / 11.5))))
    num_clusters = max(2, (num_scenes + 2) // 3)

    user_prompt = f"""Hãy sáng tác kịch bản phim truyền cảm hứng hoàn chỉnh với thông số sau:
- Chủ đề & Thông điệp cốt lõi: {topic}
- Đối tượng người xem: {profile['label']} ({profile['age_range']})
- Tâm lý sâu thẳm của đối tượng: {profile['core_psychology']}
- Các điểm chạm cảm xúc quan trọng: {', '.join(profile['emotional_triggers'])}
- Bối cảnh & Khung giờ chiếu: {screening_context}
- Thời lượng mục tiêu: khoảng {duration_minutes} phút (~{int(duration_minutes * 60)} giây), gồm {num_clusters} cụm cảnh (mỗi cụm tối đa 3 cảnh, tổng khoảng {num_scenes} cảnh).
- Tỷ lệ khung hình: {aspect_ratio}
- Bảng màu điện ảnh gợi ý: {profile['visual_palette']}
- Ghi chú riêng từ đạo diễn: {custom_notes or 'Giữ sự chân thật, ấm áp, đậm bản sắc Việt Nam, truyền động lực bền bỉ.'}

Hãy tạo JSON kịch bản hoàn chỉnh ngay bây giờ."""

    client = get_genai_client()
    resp = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=user_prompt,
        config={
            "system_instruction": PSYCHOLOGY_SYSTEM_PROMPT,
            "temperature": 0.75,
            "response_mime_type": "application/json",
        },
    )

    raw_text = (resp.text or "").strip()
    raw_text = re.sub(r"^```(?:json)?\s*", "", raw_text)
    raw_text = re.sub(r"\s*```$", "", raw_text)
    plan = json.loads(raw_text)

    # Enforce 3-scene-per-cluster safety invariant for Gemini Omni extension limit
    for c_idx, cl in enumerate(plan.get("clusters", []), start=1):
        cl["cluster_id"] = c_idx
        scenes = cl.get("scenes", [])[:3]
        for s_idx, sc in enumerate(scenes, start=1):
            sc["scene_index"] = s_idx
            sc["type"] = "initial" if s_idx == 1 else "extension"
            sc.setdefault("duration_sec", 10)
            sc.setdefault("voice_id", "vi-VN-NamMinhNeural")
            sc.setdefault("voice_rate", "-6%")
            sc.setdefault("voice_pitch", "+0Hz")
        cl["scenes"] = scenes

    if output_path:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)

    return plan

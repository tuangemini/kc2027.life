# -*- coding: utf-8 -*-
"""
build_opportunity_lecture.py
Biên soạn, render 12 tranh tương phản chia Trên/Dưới (above_below_line, 16:9)
qua Google Flow CDP đa cổng và xuất bản bài giảng HTML chuẩn sân khấu sạch:
"Cơ Hội Thường Không Rõ Ràng — Nếu Rõ Ràng Không Còn Là Cơ Hội"
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from contrast_generator import build_lecture_bundle
from flow_contrast_engine import render_batch_via_flow
from studio_server import _register_in_catalog
from versions_archive_manager import sync_all_versions_archive

TRAINERS_ROOT = HERE.parent
OUT_DIR = TRAINERS_ROOT / "KTCSxAI_12_Tuong_Phan_Co_Hoi_Khong_Ro_Rang"
IMG_DIR = OUT_DIR / "02_Anh_Tuong_Phan_Flow"
IMG_DIR.mkdir(parents=True, exist_ok=True)

OPPORTUNITY_12_ITEMS = [
    {
        "index": 1,
        "pillar": "Bản Chất Của Cơ Hội",
        "title": "Nhìn Thấy Hạt Giống Trong Sương Mù vs. Đợi Rõ 100% Mới Bước",
        "right_label": "TRÊN DÒNG KẺ • TẦM NHÌN TIÊN PHONG",
        "right_quote": "Cơ hội lớn luôn xuất hiện trong làn sương mờ — ai đủ tỉnh táo bước vào sớm sẽ gặt trọn mùa vàng!",
        "right_traits": [
            "Nhận diện xu hướng mới ngay khi mới chỉ là tín hiệu nhỏ ban đầu",
            "Hiểu rằng sự chưa rõ ràng chính là hàng rào bảo vệ người đi trước",
            "Dám đặt bước chân đầu tiên khi đám đông vẫn đang còn nghi ngờ",
        ],
        "left_label": "DƯỚI DÒNG KẺ • CHỜ CHẮC CHẮN TUYỆT ĐỐI",
        "left_quote": "Cứ đợi vài năm nữa xem ai làm thành công rõ ràng 100% rồi mình làm theo cho an toàn!",
        "left_traits": [
            "Chờ đến lúc mọi thứ phơi bày rõ rành rành mới chịu nhúc nhích",
            "Bước vào thị trường khi đã bão hòa và cạnh tranh khốc liệt",
            "Luôn đi sau một nhịp rồi tiếc nuối 'giá như hồi đó mình làm sớm hơn'",
        ],
        "summary_lines": [
            "Khi cơ hội còn mờ nhạt, phần thưởng dành cho người có tầm nhìn; khi ai cũng thấy rõ, chỉ còn cuộc đua giành phần vụn.",
            "Muốn đón bình minh rực rỡ nhất, bạn phải thức dậy bước đi từ lúc trời còn tờ mờ sáng!",
        ],
        "coach_insight": "Khi cơ hội còn mờ nhạt, phần thưởng dành cho người có tầm nhìn; khi ai cũng thấy rõ, chỉ còn cuộc đua giành phần vụn. Muốn đón bình minh rực rỡ nhất, bạn phải thức dậy bước đi từ lúc trời còn tờ mờ sáng!",
        "vrace_action": "Viết xuống 1 xu hướng mới trong nghề hoặc cuộc sống mà xung quanh vẫn đang nghi ngờ, và dành 15 phút tìm hiểu sâu hôm nay.",
        "ai_prompt": "Tôi đang làm trong lĩnh vực [Ngành nghề]. Hãy phân tích giúp tôi 3 xu hướng mới đang còn ở giai đoạn đầu (chưa rõ ràng với số đông) nhưng sẽ bùng nổ trong 2–3 năm tới để tôi chuẩn bị đón đầu.",
        "right_visual": "Visionary smiling Vietnamese adult age 48 walking confidently with a glowing golden lantern along a sunlit dawn hilltop path as golden sprouts emerge through light morning mist",
        "left_visual": "Hesitant middle-aged person standing frozen behind a crowded gray barrier at dusk watching distant silhouettes already celebrating far ahead in cold slate shadows",
        "svg_icon": "compass",
    },
    {
        "index": 2,
        "pillar": "Áo Choàng Ngụy Trang",
        "title": "Thấy Cơ Hội Sau Khó Khăn vs. Thấy Rắc Rối Là Quay Lưng",
        "right_label": "TRÊN DÒNG KẺ • THỢ SĂN GIẢI PHÁP",
        "right_quote": "Cơ hội lớn hiếm khi mặc áo vest đẹp đẽ — nó thường ngụy trang dưới hình hài một vấn đề khó chưa ai giải!",
        "right_traits": [
            "Lắng nghe lời phàn nàn của khách hàng và xã hội như bản đồ kho báu",
            "Hỏi 'Làm sao mình giúp mọi người giải nỗi đau này tốt hơn?'",
            "Biến điểm nghẽn khiến người khác bỏ cuộc thành lợi thế của riêng mình",
        ],
        "left_label": "DƯỚI DÒNG KẺ • NÉ TRÁNH KHÓ KHĂN",
        "left_quote": "Việc này rắc rối, phức tạp, chưa có sẵn quy trình — thôi tìm việc nào dễ và rõ ràng hơn mà làm!",
        "left_traits": [
            "Chỉ tìm những việc nhẹ nhàng, có sẵn lối mòn không chút trở ngại",
            "Thấy khó là thở dài bỏ qua mà không biết mình vừa bước qua mỏ vàng",
            "Bị kẹt mãi ở mức thu nhập trung bình vì việc dễ thì ai cũng làm được",
        ],
        "summary_lines": [
            "Nơi nào có nhiều lời than phiền nhất, nơi đó đang giấu cơ hội lớn nhất chờ người dám xắn tay giải quyết.",
            "Khó khăn không phải cánh cửa đóng lại — nó là chiếc ổ khóa giữ kho báu cho người chịu tìm chìa khóa!",
        ],
        "coach_insight": "Nơi nào có nhiều lời than phiền nhất, nơi đó đang giấu cơ hội lớn nhất chờ người dám xắn tay giải quyết. Khó khăn không phải cánh cửa đóng lại — nó là chiếc ổ khóa giữ kho báu cho người chịu tìm chìa khóa!",
        "vrace_action": "Ghi lại 1 rắc rối lớn nhất mà đồng nghiệp hoặc khách hàng của bạn hay phàn nàn tuần này và nghĩ 1 cách xử lý gọn hơn.",
        "ai_prompt": "Khách hàng/đồng nghiệp trong ngành [Ngành nghề] thường phàn nàn về vấn đề [Nỗi đau]. Hãy giúp tôi biến nỗi đau này thành 3 ý tưởng giải pháp hoặc dịch vụ giá trị cao.",
        "right_visual": "Clever smiling Vietnamese woman age 47 cracking open a rough stone to reveal radiant glowing golden crystals inside under warm emerald sunlight",
        "left_visual": "Discouraged man frowning and turning his back on a pile of rough gray stones in a dim alley, walking away without noticing the faint glow beneath",
        "svg_icon": "flame",
    },
    {
        "index": 3,
        "pillar": "Làn Sóng Kỷ Nguyên xAI",
        "title": "Học Sớm Khi AI Còn Mới vs. Đợi Ai Cũng Giỏi Mới Bắt Đầu",
        "right_label": "TRÊN DÒNG KẺ • ĐÓN SÓNG xAI SỚM",
        "right_quote": "Học AI ngay hôm nay khi nhiều người tuổi 40–58 còn ngại — tôi tự tạo lợi thế dẫn trước cả 5 năm!",
        "right_traits": [
            "Mỗi ngày dành 15 phút thực hành dùng AI giải quyết việc thật của mình",
            "Kết hợp kinh nghiệm 20 năm với đòn bẩy xAI thành năng lực siêu việt",
            "Trở thành người dẫn đường công nghệ tử tế cho gia đình và cơ quan",
        ],
        "left_label": "DƯỚI DÒNG KẺ • CHỜ BẮT BUỘC MỚI HỌC",
        "left_quote": "AI bây giờ còn rối lắm, đợi vài năm nữa nhà nhà dùng quen hết rồi mình học một thể!",
        "left_traits": [
            "Chờ đến lúc AI trở thành yêu cầu tối thiểu mới cuống cuồng chạy theo",
            "Đánh mất giai đoạn vàng biến AI thành lợi thế cạnh tranh vượt trội",
            "Tự đẩy mình vào thế bị động khi thị trường đổi chuẩn làm việc",
        ],
        "summary_lines": [
            "Học sớm một kỹ năng mới là nắm cơ hội bứt phá; học muộn khi ai cũng biết chỉ còn là nỗ lực để không bị đào thải.",
            "Cơn sóng xAI đang mở cửa rộng nhất cho người tuổi trung niên chịu thực hành ngay hôm nay!",
        ],
        "coach_insight": "Học sớm một kỹ năng mới là nắm cơ hội bứt phá; học muộn khi ai cũng biết chỉ còn là nỗ lực để không bị đào thải. Cơn sóng xAI đang mở cửa rộng nhất cho người tuổi trung niên chịu thực hành ngay hôm nay!",
        "vrace_action": "Dành đúng 15 phút hôm nay thử dùng AI tự động hóa 1 đầu việc mới ở cơ quan hoặc ở nhà mà trước giờ bạn luôn làm tay.",
        "ai_prompt": "Tôi 48 tuổi, làm trong lĩnh vực [Ngành nghề]. Hãy gợi ý 3 ứng dụng AI ít người trong ngành tôi đang dùng nhưng có thể giúp tôi tăng gấp đôi hiệu suất và tạo dấu ấn chuyên môn ngay tháng này.",
        "right_visual": "Empowered smiling Vietnamese adult age 50 surfing gracefully atop a luminous golden-emerald wave of glowing AI light beams toward a bright sunrise",
        "left_visual": "Hesitant adult standing ankle-deep on a dark gray shore watching huge distant waves and fast glowing boats disappear over a foggy horizon",
        "svg_icon": "cpu",
    },
    {
        "index": 4,
        "pillar": "Quy Tắc Quyết Định 70%",
        "title": "Hành Động Ở Mức 70% Rõ Ràng vs. Chờ 100% Dữ Liệu Rồi Trễ",
        "right_label": "TRÊN DÒNG KẺ • QUYẾT ĐOÁN 70%",
        "right_quote": "Đủ 70% thông tin là thời điểm vàng để xuất phát — 30% còn lại chỉ hiện rõ khi tôi đã bước đi!",
        "right_traits": [
            "Phân tích nhanh mặt được – rủi ro lớn nhất rồi ra quyết định dứt khoát",
            "Chấp nhận vừa đi vừa hiệu chỉnh theo tín hiệu thực tế từ thị trường",
            "Giữ tốc độ thực thi nhanh hơn đối thủ nhờ không mắc kẹt phân tích",
        ],
        "left_label": "DƯỚI DÒNG KẺ • TÊ LIỆT VÌ PHÂN TÍCH",
        "left_quote": "Vẫn còn vài điểm chưa chắc chắn 100%, để tôi lập thêm 5 bảng so sánh nữa rồi sang quý sau quyết!",
        "left_traits": [
            "Nghiên cứu triền miên, hỏi ý kiến khắp nơi nhưng không bấm nút chạy",
            "Chờ đến khi đủ 100% dữ liệu thì đối thủ đã chiếm trọn thị trường",
            "Tự hào là 'cẩn thận' nhưng thực chất đang để nỗi sợ điều khiển",
        ],
        "summary_lines": [
            "Trong thế giới biến động nhanh, quyết định đúng ở mức 70% hôm nay thắng tuyệt đối kế hoạch hoàn hảo 100% của tháng sau.",
            "Ánh đèn pha ô tô chỉ chiếu sáng 50 mét phía trước, nhưng đủ để bạn lái xuyên cả ngàn cây số về đích!",
        ],
        "coach_insight": "Trong thế giới biến động nhanh, quyết định đúng ở mức 70% hôm nay thắng tuyệt đối kế hoạch hoàn hảo 100% của tháng sau. Ánh đèn pha ô tô chỉ chiếu sáng 50 mét phía trước, nhưng đủ để bạn lái xuyên cả ngàn cây số về đích!",
        "vrace_action": "Chọn 1 quyết định bạn đã cân nhắc quá 2 tuần (đã rõ khoảng 70%) và chốt hành động bước đầu ngay trong hôm nay.",
        "ai_prompt": "Tôi đang phân vân quyết định [Mô tả quyết định] vì mới rõ khoảng 70%. Hãy phân tích nhanh theo 3 mục: Lợi ích nếu làm – Rủi ro xấu nhất có thể kiểm soát – Bước thử đầu tiên an toàn nhất.",
        "right_visual": "Confident Vietnamese driver age 48 smiling behind the wheel on a clear winding golden sunrise highway with warm headlights illuminating a bright ascending path",
        "left_visual": "Paralyzed person sitting frozen at a dim gray crossroads surrounded by towering stacks of charts and foggy question clouds, never moving forward",
        "svg_icon": "rocket",
    },
    {
        "index": 5,
        "pillar": "Thử Nghiệm Nhỏ Thông Minh",
        "title": "Thả Bước Thăm Dò An Toàn vs. Đứng Im Hoặc Đánh Cược Mù",
        "right_label": "TRÊN DÒNG KẺ • THỬ NHỎ – HỌC NHANH",
        "right_quote": "Tôi không chờ hết sương mù cũng không liều tất tay — tôi thử nghiệm nhỏ an toàn để tự làm sáng con đường!",
        "right_traits": [
            "Bắt đầu bằng ngân sách nhỏ và thời gian ngắn để kiểm chứng thực tế",
            "Đặt sẵn giới hạn rủi ro an toàn nên tâm thế luôn bình tĩnh, sáng suốt",
            "Thấy tín hiệu thật tích cực lập tức nhân rộng với tốc độ cao",
        ],
        "left_label": "DƯỚI DÒNG KẺ • HAI THÁI CỰC RỦI RO",
        "left_quote": "Một là sợ quá không dám làm gì cả; hai là thấy người ta giàu nhanh liền dốc hết vốn liếng lao vào!",
        "left_traits": [
            "Nhầm lẫn giữa 'nắm bắt cơ hội sớm' với 'đánh bạc mù quáng không kiểm soát'",
            "Hoặc đứng yên cả đời vì sợ mất, hoặc mất trắng vì thiếu bước kiểm chứng",
            "Không biết cách đo lường kết quả nhỏ trước khi quyết định lớn",
        ],
        "summary_lines": [
            "Bí quyết của người bản lĩnh tuổi 40–58 là: không liều mạng, mà thử nghiệm thông minh với chi phí nhỏ nhất.",
            "Một phép thử thực tế 7 ngày mang lại sự rõ ràng lớn gấp trăm lần 7 tháng ngồi đoán mò trên giấy!",
        ],
        "coach_insight": "Bí quyết của người bản lĩnh tuổi 40–58 là: không liều mạng, mà thử nghiệm thông minh với chi phí nhỏ nhất. Một phép thử thực tế 7 ngày mang lại sự rõ ràng lớn gấp trăm lần 7 tháng ngồi đoán mò trên giấy!",
        "vrace_action": "Thiết kế 1 phép thử nhỏ không rủi ro (tốn dưới 2 giờ hoặc 0 đồng) trong tuần này để kiểm chứng 1 ý tưởng mới bạn đang ấp ủ.",
        "ai_prompt": "Tôi có ý tưởng [Mô tả ý tưởng] nhưng chưa chắc chắn. Hãy thiết kế giúp tôi 1 kịch bản thử nghiệm vi mô trong 7 ngày với chi phí gần như bằng 0 để kiểm chứng nhu cầu thật.",
        "right_visual": "Wise smiling Vietnamese explorer age 50 carefully testing a sturdy glowing golden stepping stone across a clear sunlit stream toward a bright lush island",
        "left_visual": "Anxious figure standing torn between a dark frozen wall on one side and a reckless stormy cliff edge on the other in dim gray fog",
        "svg_icon": "shield",
    },
    {
        "index": 6,
        "pillar": "Đi Ngược Tiếng Ồn Đám Đông",
        "title": "Tư Duy Độc Lập Đọc Tín Hiệu vs. Chờ Đám Đông Tung Hô",
        "right_label": "TRÊN DÒNG KẺ • ĐỘC LẬP TỈNH TÁO",
        "right_quote": "Khi đám đông còn thờ ơ là lúc tôi lặng lẽ gieo hạt; khi đám đông chen chúc tung hô là lúc tôi đã gặt mùa!",
        "right_traits": [
            "Tự kiểm chứng bằng dữ liệu thật và trải nghiệm thay vì chạy theo tin đồn",
            "Bình tĩnh trước nỗi sợ FOMO khi thị trường sốt ảo, ồn ào",
            "Dám chọn hướng đi đúng đắn dù ban đầu chưa có nhiều người vỗ tay",
        ],
        "left_label": "DƯỚI DÒNG KẺ • CHẠY THEO SỐ ĐÔNG",
        "left_quote": "Thấy cả xóm, cả mạng xã hội ai cũng khen rầm rộ chắc chắn là ngon ăn — phải nhảy vào ngay kẻo lỡ!",
        "left_traits": [
            "Chỉ cảm thấy an tâm khi làm giống hệt hàng ngàn người xung quanh",
            "Thường xuyên mua ở đỉnh ồn ào và bỏ cuộc ở đáy im ắng",
            "Để cảm xúc đám đông dẫn dắt thay vì trí tuệ độc lập của chính mình",
        ],
        "summary_lines": [
            "Khi một cơ hội đã lên khắp mặt báo và ai ngoài quán trà đá cũng bàn tán, phần ngon nhất đã đi qua từ lâu.",
            "Cơ hội thật thường xuất hiện trong tĩnh lặng — hãy rèn bản lĩnh đi cùng sự thật thay vì đi cùng tiếng ồn!",
        ],
        "coach_insight": "Khi một cơ hội đã lên khắp mặt báo và ai ngoài quán trà đá cũng bàn tán, phần ngon nhất đã đi qua từ lâu. Cơ hội thật thường xuất hiện trong tĩnh lặng — hãy rèn bản lĩnh đi cùng sự thật thay vì đi cùng tiếng ồn!",
        "vrace_action": "Khi nghe một trào lưu đang 'sốt rầm rộ' tuần này, dừng lại 24 giờ và hỏi: 'Giá trị cốt lõi thật sự ở đây là gì?'",
        "ai_prompt": "Hiện nay mọi người đang bàn tán rất nhiều về xu hướng [Tên xu hướng]. Hãy giúp tôi phân tích khách quan 2 mặt: Đâu là giá trị thật bền vững và đâu chỉ là hiệu ứng đám đông nhất thời?",
        "right_visual": "Poised smiling Vietnamese eagle-eyed leader age 50 walking calmly up a quiet sunlit golden trail while a soaring golden eagle glides above clear emerald hills",
        "left_visual": "Crowded gray silhouettes rushing blindly in a dense foggy herd toward a narrow cluttered dead-end street under dark clouds",
        "svg_icon": "eagle",
    },
    {
        "index": 7,
        "pillar": "Rèn Con Mắt Săn Cơ Hội",
        "title": "Nâng Tầm Tư Duy Để Nhìn Thấy vs. Than 'Đời Không Có Cơ Hội'",
        "right_label": "TRÊN DÒNG KẺ • ĐÔI MẮT SÁNG",
        "right_quote": "Cơ hội luôn bay quanh ta mỗi ngày — chỉ khi tôi nâng tầm tri thức và sức khỏe, đôi mắt tôi mới nhìn thấy nó!",
        "right_traits": [
            "Đọc sách, học AI, chạy bộ 5h30 mỗi sáng để giữ trí óc minh mẫn sắc bén",
            "Mỗi ngày đặt câu hỏi: 'Hôm nay có cơ hội nhỏ nào đang đi ngang qua mình?'",
            "Sẵn sàng năng lực cốt lõi trước để khi cơ hội lóe lên là nắm gọn ngay",
        ],
        "left_label": "DƯỚI DÒNG KẺ • MÙ TÍN HIỆU",
        "left_quote": "Người ta có số may gặp thời gặp vận, chứ quanh tôi chẳng thấy cơ hội nào ra hồn cả!",
        "left_traits": [
            "Tâm trí bị phủ kín bởi tin tiêu cực, than vãn nên không thấy lối ra",
            "Cơ hội đi ngang qua trước mắt hàng chục lần nhưng không đủ tầm để nhận ra",
            "Tin rằng thành công chỉ là may rủi thay vì sự chuẩn bị âm thầm",
        ],
        "summary_lines": [
            "May mắn chính là khoảnh khắc sự chuẩn bị kỹ lưỡng gặp đúng một cơ hội chưa rõ ràng.",
            "Bạn không thiếu cơ hội — bạn chỉ cần lau sạch tấm kính tư duy để nhìn thấy kho báu ngay trước mắt!",
        ],
        "coach_insight": "May mắn chính là khoảnh khắc sự chuẩn bị kỹ lưỡng gặp đúng một cơ hội chưa rõ ràng. Bạn không thiếu cơ hội — bạn chỉ cần lau sạch tấm kính tư duy để nhìn thấy kho báu ngay trước mắt!",
        "vrace_action": "Mỗi tối trong 7 ngày tới, viết xuống 1 tín hiệu hoặc cơ hội nhỏ bạn vừa quan sát được trong ngày hôm đó.",
        "ai_prompt": "Hãy gợi ý cho tôi 5 câu hỏi rèn tư duy 'nhìn thấy cơ hội ẩn' mà tôi có thể tự hỏi mỗi cuối tuần để mở rộng tầm nhìn trong công việc và cuộc sống.",
        "right_visual": "Bright-eyed smiling Vietnamese adult age 48 standing in warm golden morning light holding a gleaming golden telescope revealing luminous sunlit paths and blooming gardens ahead",
        "left_visual": "Gloomy adult sitting with eyes downcast in a dim gray room while glowing golden keys float unnoticed right outside the dusty window",
        "svg_icon": "sun",
    },
    {
        "index": 8,
        "pillar": "Bản Lĩnh Trước Sự Mơ Hồ",
        "title": "Bình An Trong Điều Chưa Rõ vs. Co Cụm Vùng Quen Thuộc",
        "right_label": "TRÊN DÒNG KẺ • VỮNG TÂM TRƯỚC SƯƠNG MÙ",
        "right_quote": "Tôi giữ tâm thế bình an ngay cả khi con đường phía trước chưa hiện hết — sự mơ hồ chính là biên độ tăng trưởng!",
        "right_traits": [
            "Giữ hơi thở sâu, tâm vững như mỏ neo khi đối diện thay đổi mới",
            "Xem việc chưa biết rõ câu trả lời là lời mời thú vị để khám phá",
            "Tin vào khả năng học hỏi và xoay xở của chính mình trên hành trình",
        ],
        "left_label": "DƯỚI DÒNG KẺ • NGHIỆN SỰ CHẮC CHẮN",
        "left_quote": "Tôi chỉ chịu làm những gì quen tay suốt 15 năm nay — cái gì mới mà chưa rõ đầu đuôi là tôi lo mất ngủ!",
        "left_traits": [
            "Đánh đổi tự do và tăng trưởng để bám lấy vùng an toàn đang thu hẹp dần",
            "Dễ hoảng loạn mỗi khi công việc hoặc công nghệ thay đổi luật chơi",
            "Tự nhốt mình trong chiếc hộp quen thuộc rồi thấy cuộc sống nhạt dần",
        ],
        "summary_lines": [
            "Mức độ an toàn quen thuộc càng cao thì dư địa bứt phá càng nhỏ — đại dương rộng lớn không nằm ở vũng nước cạn.",
            "Rèn tâm thế bình tĩnh đi qua vùng sương mù nhẹ là siêu năng lực đắt giá nhất của thế kỷ 21!",
        ],
        "coach_insight": "Mức độ an toàn quen thuộc càng cao thì dư địa bứt phá càng nhỏ — đại dương rộng lớn không nằm ở vũng nước cạn. Rèn tâm thế bình tĩnh đi qua vùng sương mù nhẹ là siêu năng lực đắt giá nhất của thế kỷ 21!",
        "vrace_action": "Làm 1 việc mới mẻ nằm ngoài thói quen cũ của bạn trong tuần này (thử 1 công cụ mới, nói chuyện với 1 người giỏi mới).",
        "ai_prompt": "Tôi hay cảm thấy bất an khi phải bước vào một lĩnh vực/công việc mới chưa rõ ràng. Hãy hướng dẫn tôi 3 bước giữ tâm lý vững vàng để biến sự bất an thành sự hào hứng khám phá.",
        "right_visual": "Serene strong Vietnamese sailor age 50 smiling calmly at the helm of a luminous golden ship with a glowing golden anchor symbol, gliding smoothly out of soft mist into radiant sunshine",
        "left_visual": "Fearful person clinging tightly to a small rusty gray dock post in murky still water refusing to untie the rope",
        "svg_icon": "anchor",
    },
    {
        "index": 9,
        "pillar": "Lợi Thế Tuổi 40–58",
        "title": "Kết Nối Kinh Nghiệm & Xu Hướng vs. Khư Khư Cách Làm Cũ",
        "right_label": "TRÊN DÒNG KẺ • KHO BÁU TỪNG TRẢI",
        "right_quote": "20 năm trải nghiệm cho tôi trực giác sắc bén nhìn ra khoảng trống thị trường trước khi người khác kịp gọi tên!",
        "right_traits": [
            "Dùng kinh nghiệm thật để lọc nhanh đâu là cơ hội thật, đâu là bẫy ảo",
            "Đóng gói bí quyết nghề lâu năm theo cách mới hiện đại nhờ xAI",
            "Biến tuổi trung niên thành giai đoạn chín muồi và sắc bén nhất đời",
        ],
        "left_label": "DƯỚI DÒNG KẺ • TỰ GIỚI HẠN BỞI TUỔI",
        "left_quote": "Cơ hội mới là chuyện của tụi trẻ 25 tuổi, tuổi mình ngoài 45 rồi giữ nguyên hiện trạng là may lắm!",
        "left_traits": [
            "Tự đóng khung bản thân vào lối mòn cũ và từ chối cập nhật cách làm mới",
            "Bỏ phí kho tri thức sống quý giá tích lũy suốt 20 năm không ai có",
            "Nhìn thời cuộc thay đổi với ánh mắt hoài niệm thay vì tinh thần kiến tạo",
        ],
        "summary_lines": [
            "Người trẻ có tốc độ, nhưng người tuổi 38–58 có bản đồ tránh ổ gà và chiều sâu thấu hiểu con người.",
            "Khi chiều sâu trải nghiệm kết hợp với ánh sáng công nghệ xAI, bạn nhìn thấy những cơ hội mà cả hai nhóm kia đều bỏ sót!",
        ],
        "coach_insight": "Người trẻ có tốc độ, nhưng người tuổi 38–58 có bản đồ tránh ổ gà và chiều sâu thấu hiểu con người. Khi chiều sâu trải nghiệm kết hợp với ánh sáng công nghệ xAI, bạn nhìn thấy những cơ hội mà cả hai nhóm kia đều bỏ sót!",
        "vrace_action": "Viết ra 3 thế mạnh nghề nghiệp 10–20 năm của bạn và nghĩ xem nó có thể giúp giải quyết nhu cầu mới nào trong năm 2026–2027.",
        "ai_prompt": "Tôi [Tuổi] tuổi, có kinh nghiệm sâu về [Kinh nghiệm]. Hãy giúp tôi kết nối kinh nghiệm này với 3 nhu cầu mới nổi của xã hội Việt Nam 2026–2027 để tìm ra cơ hội ngách ít cạnh tranh.",
        "right_visual": "Distinguished smiling Vietnamese mentor age 52 wearing a warm golden crown of wisdom connecting vintage golden puzzle keys with modern luminous emerald technology bridges",
        "left_visual": "Weary older worker clinging to a dusty gray antique typewriter inside a dim shadowed room while bright modern daylight shines outside",
        "svg_icon": "crown",
    },
    {
        "index": 10,
        "pillar": "Tốc Độ Chớp Thời Cơ",
        "title": "Hành Động Trong 48 Giờ Đầu vs. Bàn Bạc Suốt Nửa Năm",
        "right_label": "TRÊN DÒNG KẺ • NHỊP NHANH SẮC BÉN",
        "right_quote": "Cơ hội có hạn sử dụng — thấy tín hiệu đúng là tôi thực hiện ngay bước đầu tiên trong vòng 48 giờ!",
        "right_traits": [
            "Biến ý tưởng hay thành 1 hành động cụ thể ngay trong 48 giờ đầu tiên",
            "Liên hệ ngay người cần gặp, làm ngay bản mẫu đầu tiên trước khi nguội lửa",
            "Giữ kỷ luật tốc độ giúp đón trọn những cánh cửa chỉ mở trong chốc lát",
        ],
        "left_label": "DƯỚI DÒNG KẺ • CHẦN CHỪ BỎ LỠ",
        "left_quote": "Ý tưởng này hay quá, để tôi ghi sổ đợi qua Tết, đợi rảnh hơn rồi triển khai cho đàng hoàng!",
        "left_traits": [
            "Ghi đầy sổ tay những ý tưởng tuyệt vời nhưng không cái nào thành hình",
            "Bàn tới bàn lui suốt nhiều tháng khiến nhiệt huyết nguội lạnh hoàn toàn",
            "Giật mình khi thấy người khác làm chính ý tưởng mình nghĩ ra từ năm ngoái",
        ],
        "summary_lines": [
            "Thời cơ không chờ người rảnh rỗi — nó chỉ mở cửa cho người sẵn sàng hành động ngay khi ánh sáng vừa lóe lên.",
            "Quy tắc vàng 48 giờ: mọi ý tưởng không được chạm tay làm bước 1 trong 48 giờ sẽ có 95% nguy cơ bị lãng quên!",
        ],
        "coach_insight": "Thời cơ không chờ người rảnh rỗi — nó chỉ mở cửa cho người sẵn sàng hành động ngay khi ánh sáng vừa lóe lên. Quy tắc vàng 48 giờ: mọi ý tưởng không được chạm tay làm bước 1 trong 48 giờ sẽ có 95% nguy cơ bị lãng quên!",
        "vrace_action": "Mở lại ghi chú của bạn, chọn 1 ý tưởng hay nhất đã ấp ủ lâu nay và làm ngay bước đầu tiên trong 48 giờ tới!",
        "ai_prompt": "Tôi vừa nảy ra một cơ hội/ý tưởng: [Mô tả]. Hãy lập giúp tôi kế hoạch hành động siêu gọn trong đúng 48 giờ tới (gồm 3 việc cụ thể) để tôi chớp lấy đà ngay lập tức.",
        "right_visual": "Dynamic smiling Vietnamese adult age 46 stepping swiftly through a radiant glowing golden doorway opening in a sunlit sky before it closes",
        "left_visual": "Slow sluggish figure looking down at a heavy gray notebook while a distant dim doorway slowly shuts in swirling slate mist",
        "svg_icon": "target",
    },
    {
        "index": 11,
        "pillar": "Mạng Lưới Tín Hiệu Sớm",
        "title": "Gần Người Tiên Phong Để Thấy Trước vs. Quanh Quẩn Vòng Than Vãn",
        "right_label": "TRÊN DÒNG KẺ • CỘNG ĐỒNG TẦM NHÌN",
        "right_quote": "Ở cạnh những người đang học AI, chạy bộ 5h30 và kiến tạo mỗi ngày giúp tôi nhìn thấy cơ hội sớm hơn cả 2 năm!",
        "right_traits": [
            "Chủ động tham gia cộng đồng tích cực, ham học hỏi và sống tử tế",
            "Trao giá trị trước để thu hút những người bạn lớn cùng tần số",
            "Nhận được góc nhìn mới và tín hiệu sớm từ những người đã đi trước",
        ],
        "left_label": "DƯỚI DÒNG KẺ • VÒNG TRÒN BI QUAN",
        "left_quote": "Ngồi với mấy ông bạn cũ ai cũng bảo thời buổi này khó lắm, làm gì cũng chết — nghe xong hết muốn làm gì!",
        "left_traits": [
            "Quanh quẩn trong những cuộc trò chuyện chỉ toàn than thở, chê bai thời cuộc",
            "Bị dội gáo nước lạnh mỗi khi chia sẻ một ý tưởng mới mẻ",
            "Tin rằng không có cơ hội nào tồn tại vì vòng tròn xung quanh chẳng ai thấy",
        ],
        "summary_lines": [
            "Nếu bạn đứng trong căn phòng chỉ toàn người sợ thay đổi, mọi cơ hội mới đều trông giống rủi ro.",
            "Hãy bước vào cộng đồng KTCS xAI tích cực — nơi mỗi buổi gặp gỡ mở ra cho bạn một chân trời cơ hội mới!",
        ],
        "coach_insight": "Nếu bạn đứng trong căn phòng chỉ toàn người sợ thay đổi, mọi cơ hội mới đều trông giống rủi ro. Hãy bước vào cộng đồng KTCS xAI tích cực — nơi mỗi buổi gặp gỡ mở ra cho bạn một chân trời cơ hội mới!",
        "vrace_action": "Chủ động nhắn tin hỏi thăm hoặc mời cà phê 1 người bạn tích cực, giỏi hơn mình trong lĩnh vực bạn đang muốn học tuần này.",
        "ai_prompt": "Tôi muốn kết nối và học hỏi từ những người tiên phong trong lĩnh vực [Lĩnh vực]. Hãy viết giúp tôi 1 tin nhắn mở lời thật chân thành, lịch sự và mang tinh thần trao giá trị trước.",
        "right_visual": "Warm smiling group of Vietnamese professionals aged 45-55 collaborating around a glowing golden horizon map on a sunlit terrace overlooking a thriving emerald city",
        "left_visual": "Gloomy group sitting hunched around a dim gray table under heavy dark rainclouds pointing downward in pessimism",
        "svg_icon": "users",
    },
    {
        "index": 12,
        "pillar": "Tự Kiến Tạo Cơ Hội",
        "title": "Tự Thắp Đèn Mở Lối Mới vs. Ngồi Chờ Cơ Hội Gõ Cửa",
        "right_label": "TRÊN DÒNG KẺ • NGƯỜI TẠO CƠ HỘI",
        "right_quote": "Tôi không ngồi chờ một cơ hội thật rõ ràng gõ cửa — tôi tự thắp sáng năng lực của mình để trở thành cơ hội!",
        "right_traits": [
            "Chủ động trao giá trị vượt mong đợi khiến cơ hội tự tìm đến mình",
            "Dám kết hợp những điều tưởng chừng rời rạc thành hướng đi độc bản",
            "Sống khí chất người kiến tạo: Khỏe Thân – Sáng Trí – Vững Tâm – Đón Sóng xAI",
        ],
        "left_label": "DƯỚI DÒNG KẺ • NGỒI CHỜ SUNG RỤNG",
        "left_quote": "Cứ chờ khi nào có cơ hội thật rõ ràng, an toàn, ai cũng thấy ngon rồi mình mới ra tay!",
        "left_traits": [
            "Cả đời đi xin việc, đi theo lối mòn và chờ người khác chia phần",
            "Bỏ lỡ những năm tháng đẹp nhất vì chờ một tấm vé chắc thắng không tồn tại",
            "Chỉ nhận ra giá trị của cơ hội khi nó đã trở thành thành công của người khác",
        ],
        "summary_lines": [
            "Cơ hội hiếm khi rõ ràng ngay từ đầu — chính hành động kiên trì và trí tuệ của bạn mới làm nó trở nên rực rỡ!",
            "Đừng chờ đường thật sáng mới bước đi: hãy tự mình thắp ngọn đuốc KTCS xAI và kiến tạo cơ hội ngay hôm nay!",
        ],
        "coach_insight": "Cơ hội hiếm khi rõ ràng ngay từ đầu — chính hành động kiên trì và trí tuệ của bạn mới làm nó trở nên rực rỡ! Đừng chờ đường thật sáng mới bước đi: hãy tự mình thắp ngọn đuốc KTCS xAI và kiến tạo cơ hội ngay hôm nay!",
        "vrace_action": "Viết xuống 1 câu cam kết hành động cho cơ hội 'chưa rõ ràng' bạn chọn nắm lấy trong tháng này và chia sẻ vào nhóm Zalo!",
        "ai_prompt": "Hãy giúp tôi tổng kết 1 'Bản Đồ Đón Cơ Hội 2026–2027' gồm 3 bước hành động cụ thể dựa trên thế mạnh [Thế mạnh của tôi] và công cụ AI để tôi chủ động tự tạo cơ hội cho chính mình.",
        "right_visual": "Triumphant radiant Vietnamese leader age 52 holding a blazing golden torch high atop a sunlit mountain ridge illuminating a wide golden pathway across a vibrant emerald landscape",
        "left_visual": "Passive weary person sitting alone on a gray stool beside a closed wooden door in dim shadows waiting endlessly",
        "svg_icon": "trophy",
    },
]

DECK = {
    "title": "Cơ Hội Thường Không Rõ Ràng — Nếu Rõ Ràng Không Còn Là Cơ Hội",
    "subtitle": "12 Tương Phản Tư Duy Tiên Phong • Đọc Tín Hiệu Sớm • Quyết Định 70% • Thử Nhỏ An Toàn & Đón Sóng xAI",
    "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Kiến Tạo Cuộc Sống xAI",
    "split_axis": "horizontal",
    "items": OPPORTUNITY_12_ITEMS,
}


def write_launcher_bats() -> None:
    url = f"http://127.0.0.1:7892/{OUT_DIR.name}/01_Bai_Giang_HTML_4D/index.html"
    bat_content = (
        "@echo off\n"
        "chcp 65001 >nul\n"
        f"title KTCS xAI - {DECK['title']}\n"
        "echo ============================================================\n"
        f"echo   MO BAI GIANG: {DECK['title']}\n"
        "echo ============================================================\n"
        f"start \"\" \"{url}\"\n"
    )
    (OUT_DIR / "MO_BAI_GIANG_1_CLICK.bat").write_text(bat_content, encoding="utf-8")
    (TRAINERS_ROOT / "CHAY_KTCS_CO_HOI_KHONG_RO_RANG.bat").write_text(bat_content, encoding="utf-8")


def main() -> None:
    build_lecture_bundle(DECK, OUT_DIR, flow_style="above_below_line")
    print(f"[Build] Initial bundle ready at: {OUT_DIR}", flush=True)

    def on_prog(r: dict) -> None:
        print(
            f"[Flow] Slide {r['index']:02d}: {r.get('status')} (port={r.get('port', '-')}) {r.get('error', '')}",
            flush=True,
        )

    results = render_batch_via_flow(
        DECK["items"],
        IMG_DIR,
        style_key="above_below_line",
        max_workers=4,
        on_progress=on_prog,
    )

    out_html = build_lecture_bundle(DECK, OUT_DIR, flow_style="above_below_line")
    write_launcher_bats()
    _register_in_catalog(OUT_DIR.name, DECK)
    try:
        sync_all_versions_archive()
        print("[Archive] Synced 00_KHO_TAT_CA_PHIEN_BAN_BAI_GIANG", flush=True)
    except Exception as exc:
        print(f"[Archive] Warning: {exc}", flush=True)

    ok_cnt = sum(1 for r in results if r.get("status") in ("ok", "cached"))
    print(f"COMPLETED: {ok_cnt}/{len(results)} illustrations | HTML: {out_html}", flush=True)


if __name__ == "__main__":
    main()

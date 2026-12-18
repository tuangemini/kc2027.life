# -*- coding: utf-8 -*-
"""
build_opportunity_in_difficulty_lecture.py
Biên soạn, render 12 tranh tương phản chia Trên/Dưới (above_below_line, 16:9)
qua Google Flow CDP đa cổng và xuất bản bài giảng HTML chuẩn sân khấu sạch:
"Người Thành Công Thấy Cơ Hội Trong Khó Khăn — Kẻ Thất Bại Thấy Khó Khăn Trong Cơ Hội"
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
OUT_DIR = TRAINERS_ROOT / "KTCSxAI_12_Tuong_Phan_Thay_Co_Hoi_Trong_Kho_Khan"
IMG_DIR = OUT_DIR / "02_Anh_Tuong_Phan_Flow"
IMG_DIR.mkdir(parents=True, exist_ok=True)

DIFFICULTY_TO_OPPORTUNITY_12_ITEMS = [
    {
        "index": 1,
        "pillar": "Lăng Kính Đối Diện Biến Cố",
        "title": "Hỏi 'Cơ Hội Nào Ẩn Ở Đây?' vs. Hỏi 'Sao Toàn Chuyện Xui?'",
        "right_label": "NGƯỜI THÀNH CÔNG • TƯ DUY TÌM LỐI",
        "right_quote": "Đằng sau mỗi biến cố bất ngờ luôn giấu một cánh cửa nâng tầm — tôi bình tĩnh bật đèn tìm lối mở!",
        "right_traits": [
            "Dừng than vãn ngay lập tức để chuyển sang câu hỏi tìm giải pháp",
            "Tách phần khó khăn ra khỏi phần cơ hội để khai thác điểm sáng",
            "Giữ tinh thần lạc quan thực tế giúp cả gia đình và đội nhóm vững tin",
        ],
        "left_label": "KẺ THẤT BẠI • LĂNG KÍNH BI QUAN",
        "left_quote": "Chưa làm đã thấy trăm thứ rủi ro, việc ngon mấy nhìn qua mắt tôi cũng toàn thấy chông gai!",
        "left_traits": [
            "Phóng đại mọi rào cản nhỏ thành lý do chính đáng để không bắt đầu",
            "Chỉ tìm bằng chứng chứng minh rằng 'làm kiểu gì cũng không thành'",
            "Tự đánh mất cơ hội ngay trên tay vì chỉ chăm chăm nhìn vào trở ngại",
        ],
        "summary_lines": [
            "Cùng một ly nước nửa đầy: người thành công thấy nguồn nước để đi tiếp, kẻ thất bại chỉ thấy phần vơi để than phiền.",
            "Thay đổi câu hỏi đầu tiên khi gặp khó khăn là bạn đã đổi luôn kết quả của cả cuộc đời!",
        ],
        "coach_insight": "Cùng một ly nước nửa đầy: người thành công thấy nguồn nước để đi tiếp, kẻ thất bại chỉ thấy phần vơi để than phiền. Thay đổi câu hỏi đầu tiên khi gặp khó khăn là bạn đã đổi luôn kết quả của cả cuộc đời!",
        "vrace_action": "Khi gặp 1 trở ngại hôm nay, viết ngay lên giấy: '3 điểm tích cực hoặc cơ hội ẩn trong tình huống này là gì?'",
        "ai_prompt": "Tôi đang gặp khó khăn sau: [Mô tả ngắn]. Đừng chỉ đồng cảm — hãy đóng vai cố vấn chiến lược giúp tôi chỉ ra 3 cơ hội tiềm ẩn ngay bên trong khó khăn này.",
        "right_visual": "Optimistic smiling Vietnamese adult age 48 shining a golden flashlight through a rocky cave wall to discover a glowing golden sunlit exit into a lush emerald valley",
        "left_visual": "Pessimistic middle-aged person standing inside a sunlit garden wearing dark foggy glasses that make every blooming flower look like gloomy gray thorns",
        "svg_icon": "sun",
    },
    {
        "index": 2,
        "pillar": "Sóng Gió Thị Trường",
        "title": "Bứt Phá Khi Thị Trường Lọc Sàng vs. Co Cụm Chờ Qua Bão",
        "right_label": "NGƯỜI THÀNH CÔNG • BỨT TỐC TRONG BÃO",
        "right_quote": "Khi thị trường khó khăn, người làm hời hợt rời cuộc chơi — đó chính là lúc người tử tế và kỷ luật vươn lên dẫn đầu!",
        "right_traits": [
            "Tận dụng giai đoạn trầm lắng để nâng chất lượng sản phẩm và chăm khách sâu",
            "Tối ưu chi phí gọn gàng bằng công nghệ AI để tăng sức bền gấp đôi",
            "Xây uy tín bền vững lúc khó để đón trọn đà tăng trưởng khi nắng lên",
        ],
        "left_label": "KẺ THẤT BẠI • ĐÓNG BĂNG VÌ SỢ",
        "left_quote": "Kinh tế khó thế này làm ăn gì nữa, cứ co cụm nằm im cầu mong bão tự tan đi thôi!",
        "left_traits": [
            "Cắt giảm cả việc học hỏi và chăm sóc khách hàng trong lúc cần nhất",
            "Ngồi nghe tin tiêu cực suốt ngày khiến ý chí ngày càng teo tóp",
            "Khi thị trường hồi phục thì đã tụt hậu quá xa không kịp bắt nhịp",
        ],
        "summary_lines": [
            "Thủy triều rút xuống mới biết ai đang bơi vững — giai đoạn khó khăn là bộ lọc công bằng nhất tôn vinh người làm thật.",
            "Đừng chờ cơn bão đi qua, hãy học cách giương buồm mạnh mẽ ngay giữa sóng gió!",
        ],
        "coach_insight": "Thủy triều rút xuống mới biết ai đang bơi vững — giai đoạn khó khăn là bộ lọc công bằng nhất tôn vinh người làm thật. Đừng chờ cơn bão đi qua, hãy học cách giương buồm mạnh mẽ ngay giữa sóng gió!",
        "vrace_action": "Gọi điện hoặc nhắn tin chăm sóc chân thành 3 khách hàng hoặc đối tác cũ hôm nay mà không bán hàng gì cả.",
        "ai_prompt": "Ngành [Ngành nghề] hiện đang khá trầm lắng và cạnh tranh cao. Hãy gợi ý 3 chiến lược khôn ngoan, ít tốn chi phí để tôi tận dụng giai đoạn này xây uy tín và chiếm thêm thị phần.",
        "right_visual": "Confident Vietnamese captain age 50 smiling steadily as their golden-trimmed sailboat cuts smoothly forward through emerald waves toward a radiant golden sunrise",
        "left_visual": "Fearful person huddled under a dark gray umbrella on a foggy pier watching their unattended boat drift aimlessly in dull water",
        "svg_icon": "compass",
    },
    {
        "index": 3,
        "pillar": "Thay Đổi Công Nghệ AI",
        "title": "Coi AI Là Đôi Cánh Đột Phá vs. Coi AI Là Mối Đe Dọa",
        "right_label": "NGƯỜI THÀNH CÔNG • LÀM CHỦ ĐÒN BẨY xAI",
        "right_quote": "Thay đổi công nghệ không cướp việc của tôi — nó trao cho tôi đội ngũ trợ lý siêu tốc miễn phí 24/7!",
        "right_traits": [
            "Nhìn thấy cơ hội tiết kiệm 2–3 giờ làm việc lặp lại mỗi ngày nhờ AI",
            "Kiên trì hỏi AI bằng tiếng Việt bình dân như trò chuyện với chuyên gia",
            "Nhân bản kinh nghiệm 20 năm thành bài giảng, tài liệu và dịch vụ mới",
        ],
        "left_label": "KẺ THẤT BẠI • SỢ HÃI CÔNG NGHỆ",
        "left_quote": "AI phức tạp quá, tuổi trung niên mắt kém học sao nổi — sớm muộn máy móc cũng thay thế hết con người!",
        "left_traits": [
            "Chỉ nhìn thấy sự phức tạp của công cụ mà quên mất lợi ích khổng lồ nó mang lại",
            "Từ chối thử ngay cả 5 phút đầu tiên vì sợ bấm sai, sợ mất mặt",
            "Để nỗi sợ công nghệ đóng sầm cánh cửa nâng cấp thu nhập và tự do",
        ],
        "summary_lines": [
            "Cùng một cơn sóng AI: người sợ hãi thấy nguy cơ tụt hậu, người KTCS xAI thấy đôi cánh giúp mình trẻ lại 10 năm nghề nghiệp.",
            "Cơ hội lớn nhất thập kỷ này đang nằm ngay trong chiếc điện thoại bạn cầm trên tay!",
        ],
        "coach_insight": "Cùng một cơn sóng AI: người sợ hãi thấy nguy cơ tụt hậu, người KTCS xAI thấy đôi cánh giúp mình trẻ lại 10 năm nghề nghiệp. Cơ hội lớn nhất thập kỷ này đang nằm ngay trong chiếc điện thoại bạn cầm trên tay!",
        "vrace_action": "Dành 10 phút hôm nay mở AI lên và nhờ nó giải quyết giúp 1 việc bạn hay thấy ngại nhất trong tuần này.",
        "ai_prompt": "Tôi muốn biến AI thành trợ lý đắc lực cho công việc [Công việc]. Hãy hướng dẫn tôi từng bước thật đơn giản 1 tác vụ giúp tôi thấy ngay hiệu quả trong 10 phút đầu tiên.",
        "right_visual": "Radiant Vietnamese adult age 49 in a warm sunlit room spreading luminous golden holographic AI wings of light above a sleek organized desk",
        "left_visual": "Anxious adult cowering behind a gray chair in a dim room looking terrified at a harmless glowing screen casting giant imaginary shadows",
        "svg_icon": "cpu",
    },
    {
        "index": 4,
        "pillar": "Phản Hồi & Khách Hàng Khó Tính",
        "title": "Coi Lời Chê Là Tư Vấn Miễn Phí vs. Bực Bội Né Tránh Góp Ý",
        "right_label": "NGƯỜI THÀNH CÔNG • ĐÓN PHẢN HỒI VÀNG",
        "right_quote": "Khách hàng khó tính nhất chính là người thầy miễn phí giúp tôi sửa lỗ hổng và nâng chất lượng lên hạng 5 sao!",
        "right_traits": [
            "Lắng nghe trọn vẹn bằng sự điềm tĩnh và cảm ơn người đã nói thật",
            "Lập tức cải tiến quy trình để lần sau phục vụ xuất sắc hơn hẳn",
            "Biến khách hàng từng không hài lòng thành người ủng hộ trung thành nhất",
        ],
        "left_label": "KẺ THẤT BẠI • TỰ ÁI BẢO THỦ",
        "left_quote": "Khách hàng bây giờ khó chiều quá, hơi tí là bắt bẻ — thôi kệ, không mua chỗ này thì thôi!",
        "left_traits": [
            "Cãi tay đôi hoặc ấm ức đổ lỗi cho người góp ý thay vì nhìn lại mình",
            "Bỏ qua tín hiệu cảnh báo sớm khiến lỗ hổng ngày càng lớn hơn",
            "Đánh mất cơ hội cải tiến quý giá mà lẽ ra phải trả tiền mới biết",
        ],
        "summary_lines": [
            "Người im lặng bỏ đi không giúp bạn giỏi lên; người chịu mở lời góp ý đang trao cho bạn bản đồ nâng cấp miễn phí.",
            "Mỗi lời phàn nàn được xử lý bằng sự tử tế đều biến thành cơ hội xây dựng thương hiệu không đối thủ!",
        ],
        "coach_insight": "Người im lặng bỏ đi không giúp bạn giỏi lên; người chịu mở lời góp ý đang trao cho bạn bản đồ nâng cấp miễn phí. Mỗi lời phàn nàn được xử lý bằng sự tử tế đều biến thành cơ hội xây dựng thương hiệu không đối thủ!",
        "vrace_action": "Nhớ lại 1 lời góp ý gần đây nhất và chọn ra 1 điểm cải tiến cụ thể bạn áp dụng ngay trong tuần này.",
        "ai_prompt": "Tôi vừa nhận được phản hồi chưa hài lòng về [Vấn đề]. Hãy giúp tôi viết 1 lời cảm ơn thật chuyên nghiệp, ấm áp và đề xuất 2 bước cải tiến ngay để ghi điểm tuyệt đối.",
        "right_visual": "Graceful smiling Vietnamese business owner age 48 bowing warmly with a golden notebook, transforming a sharp note into a glowing golden five-star emblem in warm sunlight",
        "left_visual": "Grumpy defensive person plugging ears behind a gray counter in a dim shop while dissatisfied shadows walk out the door",
        "svg_icon": "shield",
    },
    {
        "index": 5,
        "pillar": "Thiếu Vốn & Thiếu Nguồn Lực",
        "title": "Sáng Tạo & Liên Kết Đòn Bẩy vs. Bỏ Cuộc Vì 'Không Có Tiền'",
        "right_label": "NGƯỜI THÀNH CÔNG • TƯ DUY ĐÒN BẨY",
        "right_quote": "Thiếu vốn không phải dấu chấm hết — đó là bài kiểm tra ép tôi sáng tạo, hợp tác và dùng trí tuệ thay tiền bạc!",
        "right_traits": [
            "Hỏi 'Ai đang có nguồn lực mình cần và mình trao lại giá trị gì cho họ?'",
            "Bắt đầu tinh gọn từ những gì đang có sẵn: uy tín, kinh nghiệm, thời gian",
            "Kết nối cộng đồng cùng thắng thay vì ôm đồm làm một mình",
        ],
        "left_label": "KẺ THẤT BẠI • KẸT TRONG SỰ THIẾU THỐN",
        "left_quote": "Cơ hội này hay thật đấy nhưng không có sẵn 5 tỷ trong tay thì làm sao mà bắt đầu được!",
        "left_traits": [
            "Nghĩ rằng chỉ có nhiều tiền sẵn mới làm được việc lớn",
            "Nhìn thấy cơ hội tốt nhưng lập tức gạch bỏ chỉ vì thiếu 1 điều kiện",
            "Đứng yên chờ đủ mọi nguồn lực hoàn hảo cho tới khi cơ hội biến mất",
        ],
        "summary_lines": [
            "Giới hạn lớn nhất chưa bao giờ là thiếu tiền bạc, mà là thiếu sự sáng tạo trong cách huy động nguồn lực.",
            "Chính những lúc ít vốn nhất lại rèn nên những mô hình tinh gọn, thông minh và bền vững nhất!",
        ],
        "coach_insight": "Giới hạn lớn nhất chưa bao giờ là thiếu tiền bạc, mà là thiếu sự sáng tạo trong cách huy động nguồn lực. Chính những lúc ít vốn nhất lại rèn nên những mô hình tinh gọn, thông minh và bền vững nhất!",
        "vrace_action": "Liệt kê 3 nguồn lực miễn phí bạn đang có sẵn (mối quan hệ, kỹ năng, công cụ AI) có thể thay thế cho tiền mặt trong dự án hiện tại.",
        "ai_prompt": "Tôi muốn triển khai [Ý tưởng/Dự án] nhưng ngân sách rất hạn chế. Hãy gợi ý 3 cách khởi động siêu tinh gọn bằng cách tận dụng kỹ năng cá nhân, hợp tác đôi bên cùng lợi và công cụ AI.",
        "right_visual": "Resourceful smiling Vietnamese entrepreneur age 47 weaving simple golden threads and glowing teamwork hands into a sturdy radiant bridge across a sunlit gorge",
        "left_visual": "Defeated person staring gloomily into an empty gray wallet on a dark bench while ignoring open sunlit bridges right behind them",
        "svg_icon": "flame",
    },
    {
        "index": 6,
        "pillar": "Vấp Ngã & Bài Học Xương Máu",
        "title": "Đào Lấy Kho Báu Từ Vết Ngã vs. Thấy Rủi Ro Nhỏ Đã Rút Lui",
        "right_label": "NGƯỜI THÀNH CÔNG • ĐỨNG DẬY MẠNH HƠN",
        "right_quote": "Mỗi lần vấp ngã giúp tôi loại bỏ một cách làm sai và tiến gần hơn tới công thức chiến thắng đích thực!",
        "right_traits": [
            "Đứng dậy nhanh, ghi chép bài học rồi bước tiếp với đôi mắt sáng hơn",
            "Không để 1 lần trượt chân làm lung lay niềm tin vào mục tiêu lớn",
            "Chia sẻ thật bài học vấp ngã để giúp người đi sau tránh ổ gà",
        ],
        "left_label": "KẺ THẤT BẠI • ÁM ẢNH SỢ THUA",
        "left_quote": "Nhỡ làm không thành công thì mất công, mất mặt lắm — thôi đừng đụng vào cho yên thân!",
        "left_traits": [
            "Nhìn vào bất kỳ cơ hội nào cũng chỉ tưởng tượng ra kịch bản xấu nhất",
            "Ngã một lần là sợ hãi co rúm suốt cả chục năm sau không dám thử lại",
            "Tự thuyết phục mình bỏ cuộc rồi trách số phận không công bằng",
        ],
        "summary_lines": [
            "Không có con đường thành công nào trải thảm đỏ hoàn toàn — người về đích chỉ khác ở chỗ họ đào vàng từ mỗi vết ngã.",
            "Nỗi sợ rủi ro nhỏ sẽ cướp đi của bạn phần thưởng lớn nhất cuộc đời!",
        ],
        "coach_insight": "Không có con đường thành công nào trải thảm đỏ hoàn toàn — người về đích chỉ khác ở chỗ họ đào vàng từ mỗi vết ngã. Nỗi sợ rủi ro nhỏ sẽ cướp đi của bạn phần thưởng lớn nhất cuộc đời!",
        "vrace_action": "Viết ra 1 bài học giá trị nhất bạn từng rút ra từ một thất bại cũ và cảm ơn trải nghiệm đó đã giúp bạn trưởng thành.",
        "ai_prompt": "Tôi từng gặp thất bại trong việc [Mô tả] nên giờ hơi e ngại khi thấy cơ hội mới. Hãy giúp tôi rút ra 3 nguyên tắc phòng tránh rủi ro từ bài học cũ để tôi tự tin bước tiếp an toàn.",
        "right_visual": "Resilient smiling Vietnamese runner age 48 rising energetically from a trail bend with glowing golden wings of experience shining behind them under warm morning sun",
        "left_visual": "Timid person frozen behind a tiny gray pebble on a wide bright road imagining it as a giant dark monster shadow",
        "svg_icon": "trophy",
    },
    {
        "index": 7,
        "pillar": "Áp Lực & Mục Tiêu Lớn",
        "title": "Rèn Bản Lĩnh Thành Kim Cương vs. Xin Hạ Thấp Tiêu Chuẩn",
        "right_label": "NGƯỜI THÀNH CÔNG • LÒ RÈN KIM CƯƠNG",
        "right_quote": "Áp lực cao là lời mời gọi tôi nâng cấp phiên bản bản thân lên tầm vóc lớn hơn — không có áp lực, không có kim cương!",
        "right_traits": [
            "Đón nhận nhiệm vụ khó như cơ hội chứng minh năng lực và bứt phá thu nhập",
            "Chia nhỏ áp lực thành từng bước hành động kỷ luật mỗi sáng 5h30",
            "Tự hào nhìn lại sức mạnh mới của mình sau mỗi thử thách lớn",
        ],
        "left_label": "KẺ THẤT BẠI • NÉ TRÁNH THỬ THÁCH",
        "left_quote": "Chỉ tiêu này cao quá, khó lắm không làm nổi đâu — cho tôi làm việc nhẹ nhàng quen thuộc thôi!",
        "left_traits": [
            "Gặp mục tiêu lớn liền lắc đầu bảo 'bất khả thi' trước khi thử sức",
            "Tự hạ thấp tiêu chuẩn sống để đổi lấy cảm giác dễ chịu tạm thời",
            "Năng lực dần mai một vì nhiều năm không bước vào thử thách mới",
        ],
        "summary_lines": [
            "Cơ bắp chỉ khỏe lên khi nâng tạ nặng hơn; bản lĩnh con người chỉ tỏa sáng khi dám nhận nhiệm vụ lớn hơn mình hôm qua.",
            "Mỗi lần bạn nói 'Để tôi làm!' trước một việc khó là một lần cánh cửa thăng tiến mở ra!",
        ],
        "coach_insight": "Cơ bắp chỉ khỏe lên khi nâng tạ nặng hơn; bản lĩnh con người chỉ tỏa sáng khi dám nhận nhiệm vụ lớn hơn mình hôm qua. Mỗi lần bạn nói 'Để tôi làm!' trước một việc khó là một lần cánh cửa thăng tiến mở ra!",
        "vrace_action": "Nhận chủ động 1 đầu việc hơi thử thách trong tuần này thay vì né tránh, và lập kế hoạch 3 bước hoàn thành nó.",
        "ai_prompt": "Tôi vừa nhận một mục tiêu khá áp lực: [Mô tả]. Hãy giúp tôi chuyển hóa áp lực này thành 1 lộ trình hành động nhẹ nhàng theo từng tuần để tôi chinh phục trọn vẹn.",
        "right_visual": "Radiant Vietnamese professional age 48 holding a sparkling luminous diamond formed from warm golden light beams atop a sunlit mountain ridge",
        "left_visual": "Weary person pushing away a bright golden challenge box in a dim gray office, choosing to sit slumped on a low stool",
        "svg_icon": "rocket",
    },
    {
        "index": 8,
        "pillar": "Bản Lĩnh Tuổi Trung Niên",
        "title": "Coi Tuổi 40–58 Là Mùa Chín Vàng vs. Coi Tuổi Tác Là Rào Cản",
        "right_label": "NGƯỜI THÀNH CÔNG • MÙA XUÂN THỨ HAI",
        "right_quote": "Ở tuổi 40–58, tôi có đủ từng trải, sự điềm tĩnh và uy tín — cộng thêm sức khỏe Vrace và xAI là vô địch!",
        "right_traits": [
            "Nhìn thấy lợi thế chín muồi về nhân sinh quan và mạng lưới tin cậy",
            "Chủ động học mới mỗi ngày với tinh thần trẻ trung không giới hạn tuổi",
            "Biến nửa sau cuộc đời thành chương rực rỡ, tự do và ý nghĩa nhất",
        ],
        "left_label": "KẺ THẤT BẠI • TỰ ĐẦU HÀNG CON SỐ",
        "left_quote": "Tôi gần 50 rồi, trí nhớ kém, học gì cũng chậm — cơ hội tốt giờ chỉ dành cho đám trẻ thôi!",
        "left_traits": [
            "Dùng tuổi tác làm lá chắn biện minh cho mọi sự trì hoãn và sợ hãi",
            "Nhìn thấy cơ hội học tập tốt nhưng tự loại mình ngay từ vòng gửi xe",
            "Sống mòn mỏi đếm ngày chờ hưu trong khi còn 30–40 năm phía trước",
        ],
        "summary_lines": [
            "Tuổi 50 không phải lúc khép lại cơ hội — đó là lúc bạn đủ khôn ngoan để chọn đúng cơ hội chất lượng nhất đời mình.",
            "Cây cổ thụ ra quả ngọt nhất khi đã đủ nắng gió; người trung niên KTCS xAI tỏa sáng nhất từ hôm nay!",
        ],
        "coach_insight": "Tuổi 50 không phải lúc khép lại cơ hội — đó là lúc bạn đủ khôn ngoan để chọn đúng cơ hội chất lượng nhất đời mình. Cây cổ thụ ra quả ngọt nhất khi đã đủ nắng gió; người trung niên KTCS xAI tỏa sáng nhất từ hôm nay!",
        "vrace_action": "Viết xuống 1 điều mới mẻ bạn từng nghĩ 'tuổi này không làm được' và bắt đầu 15 phút đầu tiên ngay hôm nay!",
        "ai_prompt": "Tôi [Tuổi] tuổi và muốn khởi động một chương mới đầy năng lượng cho 5 năm tới. Hãy giúp tôi liệt kê 5 lợi thế tuyệt đối của người tuổi trung niên khi kết hợp với AI.",
        "right_visual": "Vibrant smiling Vietnamese couple aged 52 walking energetically through a golden blooming autumn-spring orchard radiating warm sunlight and youthful grace",
        "left_visual": "Slumped older adult sitting passively beside a giant gray hourglass in a dim shadowed room sighing at passing time",
        "svg_icon": "crown",
    },
    {
        "index": 9,
        "pillar": "Áp Lực Thời Gian Bận Rộn",
        "title": "Dậy Sớm 5h30 Tạo Giờ Vàng vs. Lấy 'Bận Quá' Từ Chối Cơ Hội",
        "right_label": "NGƯỜI THÀNH CÔNG • TỰ TẠO THỜI GIAN",
        "right_quote": "Chính vì bận rộn nên tôi càng cần dậy sớm 5h30 rèn thân, học xAI và cắt bỏ việc vô bổ để nắm cơ hội lớn!",
        "right_traits": [
            "Dậy sớm hơn 1 giờ mỗi sáng để sở hữu thêm 365 giờ vàng mỗi năm",
            "Mạnh dạn cắt giảm 1 giờ lướt mạng vô thức chuyển sang học và làm sâu",
            "Dùng công cụ AI giải phóng việc tay chân để dành giờ cho điều quan trọng",
        ],
        "left_label": "KẺ THẤT BẠI • BẬN RỘN MÙ QUÁNG",
        "left_quote": "Khóa học này hay, cơ hội kia tốt nhưng tôi bận tối mắt tối mũi — lấy đâu ra thời gian mà làm!",
        "left_traits": [
            "Bận rộn suốt ngày với việc vặt nhưng vẫn có 2 tiếng mỗi tối xem tin rác",
            "Từ chối mọi cơ hội nâng cấp bản thân bằng câu cửa miệng 'không có giờ'",
            "Càng không học cách làm mới lại càng bận rộn kiệt sức hơn năm trước",
        ],
        "summary_lines": [
            "Người thành công không có 25 giờ một ngày — họ chỉ biết cắt bỏ thứ không quan trọng để nhường chỗ cho cơ hội.",
            "Càng bận càng phải dừng lại mài rìu bằng kỷ luật 5h30 và trợ lực xAI!",
        ],
        "coach_insight": "Người thành công không có 25 giờ một ngày — họ chỉ biết cắt bỏ thứ không quan trọng để nhường chỗ cho cơ hội. Càng bận càng phải dừng lại mài rìu bằng kỷ luật 5h30 và trợ lực xAI!",
        "vrace_action": "Kiểm tra mục Thời gian sử dụng màn hình trên điện thoại tối nay và cắt giảm ngay 30 phút lướt mạng chuyển sang 1 mục tiêu quan trọng.",
        "ai_prompt": "Tôi đi làm cả ngày rất bận nhưng muốn dành 45 phút mỗi ngày để học AI và rèn sức khỏe. Hãy sắp xếp giúp tôi lịch vi mô thực tế nhất từ 5h30 sáng đến 22h00 tối.",
        "right_visual": "Fresh energetic Vietnamese adult age 46 stepping out at 5:30 AM golden sunrise with a glowing golden wristwatch and clear open sunlit morning boulevard",
        "left_visual": "Stressed frantic person tangled in gray clock gears and chaotic to-do papers in a dim room waving away a glowing golden invitation",
        "svg_icon": "target",
    },
    {
        "index": 10,
        "pillar": "Cạnh Tranh Khốc Liệt",
        "title": "Nâng Chuẩn Tử Tế Để Khác Biệt vs. Sợ Đối Thủ Rồi Bỏ Cuộc",
        "right_label": "NGƯỜI THÀNH CÔNG • KHÁC BIỆT BẰNG TỬ TẾ",
        "right_quote": "Cạnh tranh gay gắt buộc tôi sắc bén hơn — tôi thắng bằng sự tận tâm, uy tín và trải nghiệm vượt mong đợi!",
        "right_traits": [
            "Học điểm hay của đối thủ để hoàn thiện bản thân nhanh gấp đôi",
            "Tập trung phục vụ khách hàng bằng trái tim tử tế không ai sao chép được",
            "Tạo ra phân khúc riêng nơi giá trị thật chiến thắng cuộc đua phá giá",
        ],
        "left_label": "KẺ THẤT BẠI • CHÙN BƯỚC TRƯỚC ĐỐI THỦ",
        "left_quote": "Ngành này đông người làm quá rồi, đối thủ toàn tay to — mình nhảy vào chỉ có nước thua trắng!",
        "left_traits": [
            "Thấy thị trường có nhu cầu lớn nhưng lại chỉ nhìn thấy đối thủ cạnh tranh",
            "Chưa bước ra sân đã tự nhận thua trong suy nghĩ",
            "Bỏ lỡ thị trường màu mỡ chỉ vì không chịu tìm góc làm khác biệt",
        ],
        "summary_lines": [
            "Nơi nào có cạnh tranh, nơi đó chứng tỏ có nhu cầu thật và dòng tiền thật đang chảy.",
            "Đỉnh cao không bao giờ đông đúc — hãy nâng chuẩn tử tế và chuyên nghiệp lên top 5%, cơ hội sẽ tự tìm đến bạn!",
        ],
        "coach_insight": "Nơi nào có cạnh tranh, nơi đó chứng tỏ có nhu cầu thật và dòng tiền thật đang chảy. Đỉnh cao không bao giờ đông đúc — hãy nâng chuẩn tử tế và chuyên nghiệp lên top 5%, cơ hội sẽ tự tìm đến bạn!",
        "vrace_action": "Ghi xuống 1 điểm phục vụ tử tế vượt mong đợi bạn có thể làm thêm cho khách hàng hoặc đồng nghiệp ngay ngày mai.",
        "ai_prompt": "Lĩnh vực [Lĩnh vực] của tôi có rất nhiều đối thủ. Hãy gợi ý 3 cách tạo sự khác biệt độc đáo dựa trên sự tận tâm, tốc độ phản hồi và ứng dụng AI mà đối thủ khó bắt chước.",
        "right_visual": "Majestic golden eagle soaring high above crowded mountain peaks into radiant clear sunlit emerald skies, symbolizing elevated excellence and uniqueness",
        "left_visual": "Discouraged figure standing shrunk in a dark gray crowd looking up anxiously at towering cold silhouettes blocking the sky",
        "svg_icon": "eagle",
    },
    {
        "index": 11,
        "pillar": "Sự Phản Đối Xung Quanh",
        "title": "Lọc Ý Hay & Chứng Minh Bằng Kết Quả vs. Nghe 1 Lời Chê Liền Dừng",
        "right_label": "NGƯỜI THÀNH CÔNG • BẢN LĨNH VỮNG VÀNG",
        "right_quote": "Tôi cảm ơn mọi lời khuyên nhưng giữ vững tay lái — kết quả thật từ hành động tử tế là câu trả lời đẹp nhất!",
        "right_traits": [
            "Phân biệt rõ lời góp ý từ người đã thành công với nỗi sợ của người đứng ngoài",
            "Bình tĩnh kiên trì làm ra kết quả nhỏ để người thân yên tâm ủng hộ",
            "Kết nối cùng cộng đồng đồng đội cùng chí hướng để giữ vững ngọn lửa",
        ],
        "left_label": "KẺ THẤT BẠI • MỀM LÒNG VÌ LỜI BÀN TÁN",
        "left_quote": "Hôm qua tôi hào hứng lắm, nhưng kể với mấy người bạn họ bảo 'khó lắm không ăn thua đâu' nên tôi nghỉ luôn!",
        "left_traits": [
            "Xin lời khuyên về tương lai từ những người chưa từng đi con đường đó",
            "Chỉ cần 1 gáo nước lạnh là dập tắt luôn cơ hội ấp ủ nhiều tháng",
            "Để nỗi sợ của người khác quyết định giới hạn cuộc đời của mình",
        ],
        "summary_lines": [
            "Những người yêu thương bạn đôi khi cản bạn chỉ vì họ muốn bạn an toàn — hãy lắng nghe bằng tình thương và quyết định bằng trí tuệ.",
            "Đừng tranh cãi để chứng minh cơ hội là thật; hãy lặng lẽ hành động để kết quả lên tiếng!",
        ],
        "coach_insight": "Những người yêu thương bạn đôi khi cản bạn chỉ vì họ muốn bạn an toàn — hãy lắng nghe bằng tình thương và quyết định bằng trí tuệ. Đừng tranh cãi để chứng minh cơ hội là thật; hãy lặng lẽ hành động để kết quả lên tiếng!",
        "vrace_action": "Chia sẻ mục tiêu tích cực của bạn với 1 người bạn đồng hành giàu năng lượng trong nhóm KTCS xAI hôm nay để tiếp thêm sức mạnh.",
        "ai_prompt": "Tôi đang muốn theo đuổi hướng đi mới [Mô tả] nhưng người thân hơi lo lắng ngăn cản. Hãy giúp tôi viết 1 lời chia sẻ thật ấm áp, có lộ trình an toàn rõ ràng để người thân yên tâm ủng hộ.",
        "right_visual": "Calm smiling Vietnamese adult age 48 walking steadily forward along a glowing golden bridge supported by warm encouraging friends in sunlit emerald light",
        "left_visual": "Wavering person dropping a glowing golden seed onto a dark gray floor after hearing cold shadowy voices whispering doubts from the mist",
        "svg_icon": "users",
    },
    {
        "index": 12,
        "pillar": "Biến Rác Thành Hoa • Di Sản KTCS xAI",
        "title": "Chuyển Hóa Nghịch Cảnh Thành Hoa Thơm vs. Chìm Trong Than Thở",
        "right_label": "NGƯỜI THÀNH CÔNG • KIẾN TẠO DI SẢN",
        "right_quote": "Bông sen đẹp nhất nở lên từ bùn lầy — tôi biến mọi thử thách cuộc đời thành trí tuệ, bình an và ánh sáng giúp đời!",
        "right_traits": [
            "Biết ơn cả những đoạn đường gồ ghề vì chúng đã rèn nên bản lĩnh hôm nay",
            "Lan tỏa tinh thần tích cực, truyền cảm hứng sống tự chủ cho cộng đồng",
            "Sống trọn vẹn từng ngày với niềm tin vững chắc: Trong khó luôn có cơ!",
        ],
        "left_label": "KẺ THẤT BẠI • CHÌM TRONG VAI NẠN NHÂN",
        "left_quote": "Đời tôi sinh ra đã khổ, cơ hội tốt chẳng bao giờ tới lượt mình — cứ than trời trách đất cho qua ngày...",
        "left_traits": [
            "Biến những khó khăn quá khứ thành cái cớ để buông xuôi hiện tại",
            "Nhìn đâu cũng thấy bế tắc nên bỏ lỡ cả những bông hoa nở ngay dưới chân",
            "Truyền năng lượng nặng nề và bi quan cho chính những người thân yêu",
        ],
        "summary_lines": [
            "Khó khăn không đến để đánh gục bạn — nó đến để đánh thức người khổng lồ bản lĩnh đang ngủ quên bên trong bạn!",
            "Hãy chọn lăng kính của người thành công KTCS xAI: Nhìn thấy cơ hội trong mọi khó khăn và biến rác thành hoa!",
        ],
        "coach_insight": "Khó khăn không đến để đánh gục bạn — nó đến để đánh thức người khổng lồ bản lĩnh đang ngủ quên bên trong bạn! Hãy chọn lăng kính của người thành công KTCS xAI: Nhìn thấy cơ hội trong mọi khó khăn và biến rác thành hoa!",
        "vrace_action": "Chia sẻ 1 bài học 'biến khó khăn thành cơ hội' mà bạn tâm đắc nhất hôm nay lên nhóm Zalo để truyền lửa cho đồng đội!",
        "ai_prompt": "Hãy giúp tôi viết 1 bài chia sẻ ngắn truyền cảm hứng trên Facebook (khoảng 180 chữ) về câu chuyện thật tôi vượt qua khó khăn [Mô tả ngắn] để tìm thấy cơ hội mới theo tinh thần tử tế KTCS xAI.",
        "right_visual": "Radiant blooming golden lotus flowers rising triumphantly from calm sunlit waters while a joyful Vietnamese couple aged 52 smile peacefully at a glorious golden sunrise",
        "left_visual": "Melancholic figure sitting slumped under heavy dark gray storm clouds staring down at muddy puddles, oblivious to bright rays breaking above",
        "svg_icon": "sparkles",
    },
]

DECK = {
    "title": "Người Thành Công Thấy Cơ Hội Trong Khó Khăn — Kẻ Thất Bại Thấy Khó Khăn Trong Cơ Hội",
    "subtitle": "12 Tương Phản Lăng Kính Tư Duy • Biến Rác Thành Hoa • Chuyển Hóa Thử Thách Thành Bệ Phóng Kỷ Nguyên xAI",
    "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Kiến Tạo Cuộc Sống xAI",
    "split_axis": "horizontal",
    "items": DIFFICULTY_TO_OPPORTUNITY_12_ITEMS,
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
    (TRAINERS_ROOT / "CHAY_KTCS_THAY_CO_HOI_TRONG_KHO_KHAN.bat").write_text(bat_content, encoding="utf-8")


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

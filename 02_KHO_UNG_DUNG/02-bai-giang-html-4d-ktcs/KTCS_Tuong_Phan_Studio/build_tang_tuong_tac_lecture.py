# -*- coding: utf-8 -*-
"""
build_tang_tuong_tac_lecture.py
Biên soạn văn phong danh ngôn có vần có điệu cho học viên trung niên Việt Nam (38–58 tuổi),
render 12 tranh tương phản chia Trên/Dưới (above_below_line, 16:9) qua Google Flow CDP đa cổng
và xuất bản bài giảng HTML chuẩn sân khấu sạch:
"Đường Không Đi Đường Thành Cỏ Dại • Người Không Qua Lại Người Thành Người Dưng — Tăng Tương Tác, Tạo Tuyệt Tác"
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
OUT_DIR = TRAINERS_ROOT / "KTCSxAI_12_Tuong_Phan_Tang_Tuong_Tac_Tao_Tuyet_Tac"
IMG_DIR = OUT_DIR / "02_Anh_Tuong_Phan_Flow"
IMG_DIR.mkdir(parents=True, exist_ok=True)

TUONG_TAC_12_ITEMS = [
    {
        "index": 1,
        "pillar": "Giữ Lối Mòn Tình Nghĩa",
        "title": "Qua Lại Vun Bồi Tình Thâm Giao vs. Lặng Im Lâu Ngày Hóa Người Dưng",
        "right_label": "TĂNG TƯƠNG TÁC • LỐI MÒN NỞ HOA",
        "right_quote": "Đường năng bước cỏ chẳng kịp mọc — người năng thăm nghĩa đậm sắc son!",
        "right_traits": [
            "Chủ động gửi một lời hỏi thăm ấm áp chẳng cần đợi dịp lễ",
            "Gieo một tin nhắn chân thành, gặt lại cả khu vườn tình thân",
            "Giữ nhịp qua lại đều đặn để tình nghĩa bền sâu theo năm tháng",
        ],
        "left_label": "NGẮT KẾT NỐI • LỐI CŨ CỎ DẠI",
        "left_quote": "Cứ nghĩ thân rồi chẳng cần nhắn — ngoảnh lại đôi năm hóa người dưng!",
        "left_traits": [
            "Đợi người kia mở lời trước rồi cả hai cùng chìm vào im lặng",
            "Để bộn bề mưu sinh phủ đầy bụi mờ lên những ân tình cũ",
            "Tới khi cần một bờ vai sẻ chia mới giật mình thấy lối đã rậm cỏ",
        ],
        "summary_lines": [
            "Đường không đi đường hóa cỏ dại; người không qua lại người hóa người dưng.",
            "Tình cảm không tự bền nhờ quá khứ — nó chỉ nở hoa nhờ những lần ta chủ động bước tới nhau hôm nay!",
        ],
        "coach_insight": "Đường không đi đường hóa cỏ dại; người không qua lại người hóa người dưng. Tình cảm không tự bền nhờ quá khứ — nó chỉ nở hoa nhờ những lần ta chủ động bước tới nhau hôm nay!",
        "vrace_action": "Ngay hôm nay, nhắn tin hoặc gọi 2 phút hỏi thăm 1 người bạn cũ hay người thân mà hơn 3 tháng rồi bạn chưa trò chuyện!",
        "ai_prompt": "Tôi muốn nhắn tin hỏi thăm lại một người bạn cũ/người thân đã hơn nửa năm chưa liên lạc sao cho thật tự nhiên, ấm áp, không ngại ngùng. Hãy gợi ý cho tôi 3 mẫu tin nhắn chân thành nhất.",
        "right_visual": "Warm sunlit blooming garden pathway where two smiling Vietnamese friends aged 50 walk happily toward each other with open welcoming arms, vibrant golden flowers lining the clear path",
        "left_visual": "Overgrown gray misty abandoned path covered in tall wild weeds and thorns separating two distant lonely silhouettes facing away in dim slate fog",
        "svg_icon": "compass",
    },
    {
        "index": 2,
        "pillar": "Lửa Ấm Nghĩa Vợ Chồng",
        "title": "Tương Tác Ấm Êm Hâm Nóng Lửa vs. Chung Mái Nhà Mà Hóa Bóng Dưng",
        "right_label": "TĂNG TƯƠNG TÁC • TRI KỶ BẠC ĐẦU",
        "right_quote": "Trăm năm tình nghĩa chẳng tự đầy — châm thêm lời ấm, ngọt từng ngày!",
        "right_traits": [
            "Mỗi tối dành 15 phút uống trà, nghe nhau kể chuyện chẳng chạm điện thoại",
            "Gửi một lời khen, một lời cảm ơn dịu dàng cho người bạn đời cạnh bên",
            "Nắm tay đi bộ sáng 5h30 để nhịp tim hai người luôn chung một nhịp",
        ],
        "left_label": "NGẮT KẾT NỐI • HAI NGƯỜI CÙNG PHÒNG",
        "left_quote": "Sống chung hai chục năm quen mặt — mở miệng chỉ toàn chuyện hóa đơn!",
        "left_traits": [
            "Mỗi người một góc màn hình, im lặng kéo dài lạnh hơn cả gió đông",
            "Tiết kiệm lời ngọt với bạn đời nhưng lại hào phóng nụ cười với người ngoài",
            "Để sự quen thuộc vô tâm bào mòn dần hơi ấm của cả một mái nhà",
        ],
        "summary_lines": [
            "Hôn nhân tuổi trung niên như ấm trà ngon: quên châm nước ấm thì nguội lạnh, biết nâng niu lại đậm đà hơn thuở thanh xuân.",
            "Con cái rồi sẽ bay về trời rộng — người đi cùng ta hết đoạn đường bình an chính là bạn đời đang ngồi cạnh hôm nay!",
        ],
        "coach_insight": "Hôn nhân tuổi trung niên như ấm trà ngon: quên châm nước ấm thì nguội lạnh, biết nâng niu lại đậm đà hơn thuở thanh xuân. Con cái rồi sẽ bay về trời rộng — người đi cùng ta hết đoạn đường bình an chính là bạn đời đang ngồi cạnh hôm nay!",
        "vrace_action": "Tối nay cất điện thoại 20 phút, pha 2 tách trà ấm hoặc rủ bạn đời đi dạo và nói 1 lời cảm ơn thật lòng!",
        "ai_prompt": "Vợ chồng tôi đã đi cùng nhau gần 20 năm, cuộc sống bận rộn nên ít trò chuyện sâu. Hãy gợi ý 5 câu hỏi trò chuyện buổi tối thật ấm áp, tự nhiên giúp vợ chồng tuổi trung niên thêm gắn kết.",
        "right_visual": "Heartwarming sunlit veranda where a smiling Vietnamese husband and wife aged 50 share warm tea and gentle laughter surrounded by glowing golden lanterns and blossoms",
        "left_visual": "Cold dim gray living room where a middle-aged couple sit silently at opposite ends of a sofa facing away, each absorbed in a cold glowing phone screen",
        "svg_icon": "heart",
    },
    {
        "index": 3,
        "pillar": "Chữ Hiếu Đừng Hẹn Ngày Mai",
        "title": "Thăm Hỏi Mỗi Ngày Tròn Chữ Hiếu vs. Hẹn Rảnh Về Thăm Lỡ Một Đời",
        "right_label": "TĂNG TƯƠNG TÁC • HIẾU HẠNH KỊP LÚC",
        "right_quote": "Cây muốn lặng gió chẳng dừng thổi — con còn cha mẹ, năng gọi mỗi ngày!",
        "right_traits": [
            "Gọi video 5 phút mỗi tối để cha mẹ thấy mặt con cười mà yên lòng",
            "Kiên nhẫn nghe cha mẹ kể chuyện xưa bằng ánh mắt dịu dàng, trân quý",
            "Tranh thủ cuối tuần về ăn bữa cơm nhà khi tóc cha mẹ còn bên ta",
        ],
        "left_label": "NGẮT KẾT NỐI • HẸN TẾT HẸN RẢNH",
        "left_quote": "Đợi xong dự án, đợi rảnh việc — ngoảnh lại sân nhà đã vắng bóng cha!",
        "left_traits": [
            "Gửi tiền về đều nhưng lại quá ít những cuộc gọi hỏi thăm ân cần",
            "Vội vàng cắt ngang lời cha mẹ vì mải cuốn vào guồng quay công việc",
            "Đánh đổi khoảnh khắc quý hơn vàng lấy những cuộc hẹn xã giao vô nghĩa",
        ],
        "summary_lines": [
            "Cha mẹ già chẳng mong mâm cao cỗ đầy — chỉ mong tiếng chuông điện thoại và giọng nói ấm áp của con mỗi chiều.",
            "Đừng đợi khi rảnh mới về thăm, bởi thời gian của cha mẹ không chờ công việc của ta xong xuôi!",
        ],
        "coach_insight": "Cha mẹ già chẳng mong mâm cao cỗ đầy — chỉ mong tiếng chuông điện thoại và giọng nói ấm áp của con mỗi chiều. Đừng đợi khi rảnh mới về thăm, bởi thời gian của cha mẹ không chờ công việc của ta xong xuôi!",
        "vrace_action": "Tối nay gọi ngay cho cha mẹ (hoặc ngồi bên cha mẹ) 10 phút, hỏi thăm sức khỏe và kể 1 niềm vui nhỏ của bạn!",
        "ai_prompt": "Bố mẹ tôi đã lớn tuổi và ở xa. Hãy gợi ý cho tôi 5 chủ đề trò chuyện ngắn thật vui và ấm áp để mỗi lần gọi video về nhà, bố mẹ đều cười rạng rỡ và thấy mình được yêu thương.",
        "right_visual": "Sunlit traditional Vietnamese home porch where a smiling middle-aged son and daughter joyfully serve warm tea to laughing elderly parents under golden morning light",
        "left_visual": "Quiet dim gray room where an elderly parent sits alone by a dusty window beside a silent telephone looking wistfully at an empty road",
        "svg_icon": "sun",
    },
    {
        "index": 4,
        "pillar": "Cầu Nối Hai Thế Hệ",
        "title": "Gõ Cửa Tim Con Bằng Lắng Nghe vs. Cùng Một Mái Nhà Mà Xa Lạ",
        "right_label": "TĂNG TƯƠNG TÁC • LÀM BẠN VỚI CON",
        "right_quote": "Muốn con mở lòng kể chuyện đời — cha mẹ hạ giọng, mở tai lắng nghe!",
        "right_traits": [
            "Hỏi 'Hôm nay con thấy vui nhất điều gì?' thay vì chỉ hỏi điểm số",
            "Chủ động học công nghệ, học AI cùng con để hai thế hệ chung ngôn ngữ",
            "Tôn trọng thế giới riêng để con luôn coi cha mẹ là bến đỗ bình an",
        ],
        "left_label": "NGẮT KẾT NỐI • BỨC TƯỜNG ÁP ĐẶT",
        "left_quote": "Cơm ăn chung mâm nhưng lời chẳng hợp — con đóng cửa phòng, cha mẹ thở dài!",
        "left_traits": [
            "Mỗi lần mở lời đều là nhắc nhở, so sánh và chê trách khiến con thu mình",
            "Cố dùng kinh nghiệm 30 năm trước để áp đặt lên thời đại của con",
            "Để khoảng cách thế hệ lớn dần thành bức tường im lặng ngay trong nhà",
        ],
        "summary_lines": [
            "Tình thương không đi kèm sự lắng nghe dễ hóa thành áp lực; tương tác bằng sự tôn trọng biến cha mẹ thành người bạn lớn của con.",
            "Khi cha mẹ chịu bước vào thế giới của con một bước, con sẽ tự nguyện mở cửa trái tim đón cha mẹ vào!",
        ],
        "coach_insight": "Tình thương không đi kèm sự lắng nghe dễ hóa thành áp lực; tương tác bằng sự tôn trọng biến cha mẹ thành người bạn lớn của con. Khi cha mẹ chịu bước vào thế giới của con một bước, con sẽ tự nguyện mở cửa trái tim đón cha mẹ vào!",
        "vrace_action": "Hôm nay nhắn cho con 1 lời khen hoặc nhờ con chỉ 1 mẹo công nghệ nhỏ, tuyệt đối không kèm lời nhắc nhở nào!",
        "ai_prompt": "Con tôi đang ở độ tuổi [Tuổi con], dạo này ít tâm sự với cha mẹ. Hãy gợi ý 5 cách tương tác nhẹ nhàng, tinh tế trong 1 tuần để hai cha con/mẹ con trở nên thân thiết tự nhiên hơn.",
        "right_visual": "Joyful sunlit family table where smiling Vietnamese parents aged 48 laugh warmly with their teenage child over a shared tablet and warm drinks in golden afternoon glow",
        "left_visual": "Dim gray hallway with a closed bedroom door separating a worried parent outside and a quiet teenager with headphones inside in cold blue shadows",
        "svg_icon": "sparkles",
    },
    {
        "index": 5,
        "pillar": "Tình Bạn Tri Kỷ Nửa Đời Sau",
        "title": "Chủ Động Hỏi Thăm Giữ Bạn Hiền vs. Để Lời Hẹn Cũ Phủ Bụi Mờ",
        "right_label": "TĂNG TƯƠNG TÁC • TRI KỶ ĐỒNG HÀNH",
        "right_quote": "Nửa đời chẳng cần trăm bạn nhậu — chỉ cần vài tri kỷ gọi là có nhau!",
        "right_traits": [
            "Đặt lịch cà phê sáng hay chạy bộ cuối tuần cùng nhóm bạn tích cực",
            "Nhớ ngày sinh nhật, chúc mừng thật tâm mỗi khi bạn có tin vui",
            "Sẵn lòng lắng nghe và nâng đỡ khi bạn mình đi qua đoạn dốc cuộc đời",
        ],
        "left_label": "NGẮT KẾT NỐI • LỜI HẸN BỎ NGỎ",
        "left_quote": "Hôm nào rảnh cà phê nhé — câu hẹn mười năm chẳng thấy mặt nhau!",
        "left_traits": [
            "Chỉ lướt qua đời nhau bằng vài dấu thả tim vội vàng trên Facebook",
            "Ngại mở lời trước vì sợ phiền, để rồi mất đi những người bạn quý nhất",
            "Giữa danh bạ cả nghìn số nhưng lúc buồn lại chẳng biết gọi cho ai",
        ],
        "summary_lines": [
            "Tuổi trẻ kết bạn bằng số lượng; tuổi trung niên giữ bạn bằng chất lượng và sự chân thành qua lại.",
            "Đừng nói 'hôm nào rảnh gặp nhau' — hãy chốt ngay một sáng thứ Bảy ấm áp để tình bạn mãi xanh tươi!",
        ],
        "coach_insight": "Tuổi trẻ kết bạn bằng số lượng; tuổi trung niên giữ bạn bằng chất lượng và sự chân thành qua lại. Đừng nói 'hôm nào rảnh gặp nhau' — hãy chốt ngay một sáng thứ Bảy ấm áp để tình bạn mãi xanh tươi!",
        "vrace_action": "Chốt lịch cụ thể (ngày, giờ, quán cà phê hoặc cung đường chạy) với 1–2 người bạn quý ngay trong tuần này!",
        "ai_prompt": "Hãy giúp tôi soạn 1 tin nhắn rủ một người bạn thân lâu ngày chưa gặp đi cà phê sáng cuối tuần sao cho thật ấm áp, chân thành và khiến bạn ấy vui vẻ nhận lời ngay.",
        "right_visual": "Radiant sunlit lakeside cafe where three smiling Vietnamese friends aged 50 clink warm morning coffee cups laughing heartily under blooming green trees",
        "left_visual": "Lonely adult scrolling a long gray phone contact list in a dim quiet room while dusty cobwebs gather over two unused coffee mugs",
        "svg_icon": "users",
    },
    {
        "index": 6,
        "pillar": "Gieo Duyên Khách Hàng & Đối Tác",
        "title": "Chăm Sóc Chân Thành Hơn Bán Hàng vs. Có Việc Mới Tìm Khó Gặp Nhau",
        "right_label": "TĂNG TƯƠNG TÁC • GIEO DUYÊN TỬ TẾ",
        "right_quote": "Chạm được trái tim trước khi bán — khách quý tự tìm, lộc tự nở hoa!",
        "right_traits": [
            "Gửi tài liệu hay, lời chúc sức khỏe và sự quan tâm thật không vụ lợi",
            "Hỏi thăm sau bán hàng còn tận tâm hơn cả lúc mới chào mời",
            "Xây chữ Tín bằng sự hiện diện đều đặn khiến đối tác luôn nhớ tên mình",
        ],
        "left_label": "NGẮT KẾT NỐI • CHỈ TÌM KHI CẦN",
        "left_quote": "Cả năm chẳng một lời hỏi thăm — vừa nhắn tin là gửi ngay bảng giá!",
        "left_traits": [
            "Bán xong là biến mất, để khách hàng tự xoay xở trong sự hụt hẫng",
            "Chỉ liên hệ khi cần nhờ vả hay chốt đơn khiến người nhận dè chừng",
            "Mất đi nguồn khách hàng giới thiệu quý giá nhất chỉ vì thiếu tương tác",
        ],
        "summary_lines": [
            "Người ta chỉ nhớ đến bạn khi cần mua, nếu bạn luôn nhớ đến họ khi chẳng bán gì cả.",
            "Tăng tương tác tử tế mỗi ngày là con đường ngắn nhất biến khách hàng lạ thành đối tác trọn đời!",
        ],
        "coach_insight": "Người ta chỉ nhớ đến bạn khi cần mua, nếu bạn luôn nhớ đến họ khi chẳng bán gì cả. Tăng tương tác tử tế mỗi ngày là con đường ngắn nhất biến khách hàng lạ thành đối tác trọn đời!",
        "vrace_action": "Gửi lời hỏi thăm chân thành hoặc chia sẻ 1 mẹo hữu ích miễn phí tới 3 khách hàng/đối tác cũ hôm nay (tuyệt đối không chào bán)!",
        "ai_prompt": "Tôi làm trong ngành [Ngành nghề]. Hãy giúp tôi soạn 3 mẫu tin nhắn chăm sóc khách hàng cũ thật tinh tế, mang lại giá trị hữu ích mà không hề có cảm giác bán hàng.",
        "right_visual": "Warm sunlit modern office where a smiling Vietnamese advisor age 48 exchanges a warm handshake and golden gift of knowledge with a delighted partner",
        "left_visual": "Cold dim desk where a person stares blankly at unread gray sales messages and a closed frosty door",
        "svg_icon": "gift",
    },
    {
        "index": 7,
        "pillar": "Sức Mạnh Cộng Đồng Vrace 5h30",
        "title": "Gặp Nhau Mỗi Sáng Tạo Kỳ Tích vs. Lẻ Bóng Một Mình Sớm Chùn Chân",
        "right_label": "TĂNG TƯƠNG TÁC • BẦY NGỖNG CHỮ V",
        "right_quote": "Một cây làm chẳng nên non — chung nhịp 5h30, đồng đội nâng nhau bay xa!",
        "right_traits": [
            "Điểm danh bước chạy Vrace mỗi sáng, thả tim cổ vũ từng người đồng đội",
            "Tương tác tích cực trong nhóm Zalo biến kỷ luật thành niềm vui mỗi ngày",
            "Càng trao năng lượng lành cho cộng đồng, chính mình càng trẻ khỏe gấp bội",
        ],
        "left_label": "NGẮT KẾT NỐI • TÁCH ĐÀN LẺ BÓNG",
        "left_quote": "Vào nhóm chỉ im lặng đứng nhìn — vài tuần nguội lửa lại quay về lối cũ!",
        "left_traits": [
            "Chỉ đọc lướt mà không tương tác, không chia sẻ nên dần thấy mình lạc lõng",
            "Tự tập một mình, gặp sáng trời mưa là dễ dàng cho phép bản thân nghỉ",
            "Bỏ lỡ nguồn động lực diệu kỳ từ những người bạn cùng tần số tử tế",
        ],
        "summary_lines": [
            "Ngọn than rời khỏi bếp hồng sẽ mau chóng tắt lịm; ở trong bếp lửa cộng đồng KTCS xAI, mỗi người giữ ấm cho nhau!",
            "Một lời chúc sáng, một thả tim chân thành bạn trao đi hôm nay có thể kéo một người đồng đội vượt qua ngày mệt mỏi!",
        ],
        "coach_insight": "Ngọn than rời khỏi bếp hồng sẽ mau chóng tắt lịm; ở trong bếp lửa cộng đồng KTCS xAI, mỗi người giữ ấm cho nhau! Một lời chúc sáng, một thả tim chân thành bạn trao đi hôm nay có thể kéo một người đồng đội vượt qua ngày mệt mỏi!",
        "vrace_action": "Sáng mai hoàn thành cự ly Vrace 5h30, đăng ảnh nụ cười lên nhóm và bình luận khen ngợi ít nhất 5 đồng đội!",
        "ai_prompt": "Hãy giúp tôi viết 5 câu bình luận khích lệ đồng đội chạy bộ 5h30 buổi sáng thật ngắn gọn, giàu năng lượng và truyền cảm hứng sâu sắc để gửi vào nhóm Zalo.",
        "right_visual": "Joyful vibrant group of Vietnamese adults aged 45-55 high-fiving after a golden sunrise 5:30 AM run along an emerald lakeside park with glowing V-formation birds soaring overhead",
        "left_visual": "Solitary tired figure sitting alone on a gray park bench under misty dark drizzle while a distant bright group runs joyfully ahead",
        "svg_icon": "flame",
    },
    {
        "index": 8,
        "pillar": "Tương Tác Đúng – Tạo Tuyệt Tác",
        "title": "Chủ Động Trao Đi Gặt Quý Nhân vs. Khép Cửa Đợi Chờ Mất Duyên Lành",
        "right_label": "TĂNG TƯƠNG TÁC • TẠO TUYỆT TÁC",
        "right_quote": "Tương tác chân thành sinh tuyệt tác — mở lòng trao trước, quý nhân tự về!",
        "right_traits": [
            "Chủ động kết nối, chia sẻ tri thức và giúp đỡ người khác không tính toán",
            "Biến mỗi cuộc gặp gỡ tử tế thành một hạt giống cơ hội cho tương lai",
            "Cộng hưởng trí tuệ nhiều người để tạo nên những công trình vượt sức một thân",
        ],
        "left_label": "NGẮT KẾT NỐI • KHÉP KÍN CÔ LẬP",
        "left_quote": "Cứ đóng cửa làm một mình cho chắc — sao đời chẳng thấy quý nhân ghé qua!",
        "left_traits": [
            "Giữ kín mọi ý tưởng và ngại chia sẻ nên chẳng ai biết năng lực của mình",
            "Đứng ngoài mọi cơ hội hợp tác vì thói quen khép kín và nghi ngại",
            "Tự giới hạn thành tựu cuộc đời trong khuôn khổ chật hẹp của một cá nhân",
        ],
        "summary_lines": [
            "Mọi tuyệt tác trong sự nghiệp và cuộc đời đều ra đời từ sự cộng hưởng của những trái tim biết tương tác chân thành.",
            "Cho khế nhận vàng — cứ chủ động trao đi giá trị tử tế trước, vũ trụ sẽ gửi quý nhân đúng lúc bạn cần nhất!",
        ],
        "coach_insight": "Mọi tuyệt tác trong sự nghiệp và cuộc đời đều ra đời từ sự cộng hưởng của những trái tim biết tương tác chân thành. Cho khế nhận vàng — cứ chủ động trao đi giá trị tử tế trước, vũ trụ sẽ gửi quý nhân đúng lúc bạn cần nhất!",
        "vrace_action": "Chia sẻ 1 kinh nghiệm nghề quý báu hoặc 1 tài liệu hữu ích bạn có lên nhóm cộng đồng hoặc Facebook hôm nay!",
        "ai_prompt": "Tôi có thế mạnh về [Thế mạnh]. Hãy giúp tôi viết 1 bài chia sẻ ngắn giàu giá trị trao đi miễn phí trên Facebook/Zalo để kết nối đúng những người cùng tần số và mở ra cơ hội hợp tác mới.",
        "right_visual": "Inspiring Vietnamese mentor age 50 collaborating joyfully with smiling partners as glowing golden puzzle pieces unite into a magnificent luminous masterpiece in warm sunlight",
        "left_visual": "Isolated worker sitting alone behind a high gray stone wall in a dim room staring at a single tiny dull puzzle piece",
        "svg_icon": "trophy",
    },
    {
        "index": 9,
        "pillar": "Một Cuộc Gọi Tan Băng Giá",
        "title": "Nhấc Máy Gọi Nhau Tan Băng Giá vs. Giữ Lặng Im Lâu Rạn Tình Thân",
        "right_label": "TĂNG TƯƠNG TÁC • CHỦ ĐỘNG HÒA GIẢI",
        "right_quote": "Chấp nhau một câu xa ngàn dặm — hạ tôi một bước, ấm lại tình xưa!",
        "right_traits": [
            "Chủ động nhấc máy gọi trước khi thấy mối quan hệ có chút gợn sóng",
            "Chọn giữ gìn tình nghĩa quý giá thay vì cố tranh phần thắng cho cái tôi",
            "Một giọng nói dịu dàng 3 phút hóa giải nỗi hiểu lầm chất chứa cả năm",
        ],
        "left_label": "NGẮT KẾT NỐI • CHIẾN TRANH LẠNH",
        "left_quote": "Ai sai người ấy phải xin lỗi trước — tôi thà im lặng cả đời chứ chẳng xuống nước!",
        "left_traits": [
            "Để tự ái nhất thời xây thành bức tường băng chia cắt anh em, bạn bè",
            "Càng im lặng lâu càng khó mở lời, để vết xước nhỏ hóa thành vết thương sâu",
            "Đánh mất những mối quan hệ đáng quý nhất đời chỉ vì không ai chịu bước trước",
        ],
        "summary_lines": [
            "Người chủ động gọi trước sau hiểu lầm không phải là người thua — đó là người có trái tim rộng lớn và EQ cao nhất!",
            "Đời người ngắn ngủi lắm, đừng để sự im lặng lạnh lẽo cướp đi những người ta từng rất thương!",
        ],
        "coach_insight": "Người chủ động gọi trước sau hiểu lầm không phải là người thua — đó là người có trái tim rộng lớn và EQ cao nhất! Đời người ngắn ngủi lắm, đừng để sự im lặng lạnh lẽo cướp đi những người ta từng rất thương!",
        "vrace_action": "Nếu đang có 1 mối quan hệ hơi xa cách vì hiểu lầm nhỏ, hãy chủ động gửi 1 lời hỏi thăm dịu dàng ngay tuần này!",
        "ai_prompt": "Tôi và một người thân/bạn cũ đang hơi ngại nhau sau một hiểu lầm nhỏ về [Chủ đề]. Hãy viết giúp tôi 1 câu mở lời thật nhẹ nhàng, tinh tế, giữ trọn thể diện cho cả hai để nối lại tình thân.",
        "right_visual": "Warm golden sunrise melting a crystal ice bridge as two smiling Vietnamese adults aged 50 reconnect happily over a heartfelt phone call with glowing warm light beams",
        "left_visual": "Two stubborn silhouettes standing back to back on opposite sides of a widening dark icy crack in a cold gray winter fog",
        "svg_icon": "shield",
    },
    {
        "index": 10,
        "pillar": "Tương Tác Sâu Thời Đại xAI",
        "title": "Dùng AI Nhớ Dịp – Giữ Chữ Tâm vs. Thả Tim Xã Giao Mà Hờ Hững",
        "right_label": "TĂNG TƯƠNG TÁC • CÔNG NGHỆ CÓ TÂM",
        "right_quote": "AI giúp ta nhớ từng ngày quý — còn lời chân thành xuất tự trái tim!",
        "right_traits": [
            "Dùng AI nhắc lịch sinh nhật, kỷ niệm và gợi ý lời chúc tinh tế riêng từng người",
            "Gọi đúng tên, nhắc đúng kỷ niệm chung để người nhận thấy mình được trân quý",
            "Biến công nghệ số thành nhịp cầu nối gần tình thân dù cách xa ngàn cây số",
        ],
        "left_label": "NGẮT KẾT NỐI • LỜI CHÚC SAO CHÉP",
        "left_quote": "Tới Tết gửi loạt tin copy giống hệt nhau — chẳng cần biết tên ai với ai!",
        "left_traits": [
            "Chuyển tiếp tin nhắn chúc tụng hàng loạt lạnh lẽo không chút cảm xúc",
            "Tương tác hời hợt cho có lệ khiến người nhận cảm thấy bị coi nhẹ",
            "Đắm chìm trong thế giới ảo nhưng lại quên nuôi dưỡng tình người thật",
        ],
        "summary_lines": [
            "Công nghệ chỉ thật sự có linh hồn khi ta dùng nó để yêu thương chu đáo hơn, chứ không phải để hời hợt hơn.",
            "Hãy để AI lo phần ghi nhớ và gợi ý, còn bạn trao đi trọn vẹn sự chân thành của một trái tim tử tế!",
        ],
        "coach_insight": "Công nghệ chỉ thật sự có linh hồn khi ta dùng nó để yêu thương chu đáo hơn, chứ không phải để hời hợt hơn. Hãy để AI lo phần ghi nhớ và gợi ý, còn bạn trao đi trọn vẹn sự chân thành của một trái tim tử tế!",
        "vrace_action": "Lập danh sách 10 người quan trọng nhất đời bạn kèm ngày sinh nhật lên lịch điện thoại để không bao giờ quên gửi lời chúc riêng!",
        "ai_prompt": "Sắp tới sinh nhật của [Mối quan hệ, ví dụ: người anh thân thiết 52 tuổi yêu chạy bộ]. Hãy giúp tôi viết 1 lời chúc ngắn có vần điệu, ấm áp và mang dấu ấn riêng thật chân thành.",
        "right_visual": "Smiling Vietnamese adult age 48 in a sunlit cozy study writing a warm personalized note guided by a gentle glowing golden AI calendar assistant with floating hearts",
        "left_visual": "Unengaged gray figure tapping a cold robotic copy-paste button sending identical dim gray envelopes into a foggy void",
        "svg_icon": "cpu",
    },
    {
        "index": 11,
        "pillar": "Nghệ Thuật Hiện Diện Trọn Vẹn",
        "title": "Đặt Máy Xuống – Nhìn Nhau Mắt Sáng vs. Ngồi Cạnh Nhau Mà Lạc Màn Hình",
        "right_label": "TĂNG TƯƠNG TÁC • HIỆN DIỆN TRỌN VẸN",
        "right_quote": "Quà quý nhất trao người đối diện — là ánh mắt sáng và phút toàn tâm!",
        "right_traits": [
            "Úp điện thoại xuống bàn mỗi khi ngồi ăn cơm hay cà phê cùng người thương",
            "Nghe bằng đôi tai, nhìn bằng ánh mắt và đáp lời bằng nụ cười ấm áp",
            "10 phút hiện diện trọn vẹn đáng giá hơn 10 giờ ngồi cạnh mà tâm để nơi khác",
        ],
        "left_label": "NGẮT KẾT NỐI • GẦN MẶT CÁCH LÒNG",
        "left_quote": "Hẹn nhau ra quán gặp mặt vui — cuối cùng bốn người cúi nhìn bốn máy!",
        "left_traits": [
            "Vừa nghe người thân kể chuyện vừa cúi đầu lướt tin tức trên điện thoại",
            "Trả lời 'ừ, à' cho qua chuyện khiến người nói chạnh lòng, cụt hứng",
            "Khoảng cách xa nhất thế giới là ngồi ngay trước mặt mà chẳng nhìn thấy nhau",
        ],
        "summary_lines": [
            "Sự chú tâm trọn vẹn là ngôn ngữ cao quý nhất của tình yêu thương và sự tôn trọng.",
            "Mỗi lần bạn đặt chiếc điện thoại xuống để nhìn sâu vào mắt người đối diện, một tuyệt tác kết nối vừa được sinh ra!",
        ],
        "coach_insight": "Sự chú tâm trọn vẹn là ngôn ngữ cao quý nhất của tình yêu thương và sự tôn trọng. Mỗi lần bạn đặt chiếc điện thoại xuống để nhìn sâu vào mắt người đối diện, một tuyệt tác kết nối vừa được sinh ra!",
        "vrace_action": "Trong bữa cơm tối nay, thống nhất cả nhà úp điện thoại sang một góc 30 phút để trò chuyện và cười vang cùng nhau!",
        "ai_prompt": "Hãy gợi ý cho tôi 5 câu hỏi vui ấm áp trong bữa cơm gia đình Việt Nam giúp cả 3 thế hệ (ông bà – cha mẹ – con cái) bỏ điện thoại xuống và hào hứng trò chuyện cùng nhau.",
        "right_visual": "Warm sunlit Vietnamese family dinner table where three generations laugh joyfully looking into each others eyes with phones resting peacefully untouched on a side shelf",
        "left_visual": "Dim gray restaurant table where four people sit together in silence, faces lit only by cold blue phone screens with gloomy shadows between them",
        "svg_icon": "crown",
    },
    {
        "index": 12,
        "pillar": "Tăng Tương Tác – Tạo Tuyệt Tác Đời Người",
        "title": "Đi Nhiều Đường Sáng – Gặp Duyên Hoa vs. Cỏ Dại Phủ Lối – Cô Độc Tuổi Chiều",
        "right_label": "TĂNG TƯƠNG TÁC • TUYỆT TÁC CUỘC ĐỜI",
        "right_quote": "Đường năng đi nở đầy hoa nắng — người năng thương đời hóa tuyệt tác vàng!",
        "right_traits": [
            "Mỗi ngày gieo ít nhất 3 tương tác lành: Gia đình – Đồng đội – Cộng đồng",
            "Sống mở lòng, tử tế và chủ động để tuổi trung niên rực rỡ tình thân",
            "Để lại di sản đẹp nhất không chỉ là tài sản, mà là muôn trái tim thương quý",
        ],
        "left_label": "NGẮT KẾT NỐI • LỐI VẮNG CHIỀU TÀ",
        "left_quote": "Cả đời khép cửa ngại qua lại — tuổi chiều nhìn lối chỉ thấy cỏ hoang!",
        "left_traits": [
            "Để mặc những con đường tình nghĩa rậm rạp cỏ dại theo năm tháng",
            "Tới khi về hưu mới thấy bốn bức tường lặng ngắt vì thiếu bạn tri âm",
            "Nuối tiếc những lời yêu thương và những cuộc gặp gỡ đã mãi trì hoãn",
        ],
        "summary_lines": [
            "Đường không đi đường thành cỏ dại; người không qua lại người thành người dưng — nhưng chỉ cần ta bước tới, cỏ dại sẽ nhường chỗ cho hoa!",
            "Hãy sống trọn khí chất KTCS xAI từ hôm nay: Tăng tương tác chân thành mỗi ngày để kiến tạo tuyệt tác cuộc đời!",
        ],
        "coach_insight": "Đường không đi đường thành cỏ dại; người không qua lại người thành người dưng — nhưng chỉ cần ta bước tới, cỏ dại sẽ nhường chỗ cho hoa! Hãy sống trọn khí chất KTCS xAI từ hôm nay: Tăng tương tác chân thành mỗi ngày để kiến tạo tuyệt tác cuộc đời!",
        "vrace_action": "Viết xuống tên 3 người bạn muốn vun đắp tình cảm nhất tháng này và gửi cho họ 1 lời nhắn ấm áp ngay sau buổi học hôm nay!",
        "ai_prompt": "Hãy giúp tôi lập 'Kế Hoạch Tăng Tương Tác – Tạo Tuyệt Tác 30 Ngày' đơn giản, ấm áp cho người trung niên Việt Nam trên 4 vòng tròn: Gia đình – Cha mẹ/Con cái – Bạn tri kỷ – Cộng đồng KTCS xAI.",
        "right_visual": "Radiant golden sunrise panoramic park where a joyful Vietnamese couple aged 52 walk hand in hand along a wide flower-lined golden avenue greeted warmly by smiling family and friends",
        "left_visual": "Melancholic solitary person sitting on a weathered gray porch overlooking an empty weed-choked lane fading into cold evening mist",
        "svg_icon": "eagle",
    },
]

DECK = {
    "title": "Đường Không Đi Đường Thành Cỏ Dại • Người Không Qua Lại Người Thành Người Dưng — Tăng Tương Tác, Tạo Tuyệt Tác",
    "subtitle": "12 Tương Phản Danh Ngôn Cho Tuổi Trung Niên Việt Nam (38–58) • Giữ Lối Mòn Tình Nghĩa • Tăng Tương Tác Tạo Tuyệt Tác Kỷ Nguyên xAI",
    "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Kiến Tạo Cuộc Sống xAI",
    "split_axis": "horizontal",
    "items": TUONG_TAC_12_ITEMS,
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
    (TRAINERS_ROOT / "CHAY_KTCS_TANG_TUONG_TAC_TAO_TUYET_TAC.bat").write_text(bat_content, encoding="utf-8")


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

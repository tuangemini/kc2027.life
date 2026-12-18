# -*- coding: utf-8 -*-
"""
build_midlife_ai_lecture.py
Biên soạn, render 12 tranh tương phản qua Google Flow CDP đa cổng và xuất bản bài giảng HTML:
"12 Tương Phản Sống Tự Chủ Tuổi Trung Niên Kỷ Nguyên AI (38–58 Tuổi)"
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from contrast_generator import build_lecture_bundle
from flow_contrast_engine import render_batch_via_flow
from studio_server import _register_in_catalog

TRAINERS_ROOT = HERE.parent
OUT_DIR = TRAINERS_ROOT / "KTCSxAI_12_Tuong_Phan_Tuoi_Trung_Nien_Tu_Chu_AI"
IMG_DIR = OUT_DIR / "02_Anh_Tuong_Phan_Flow"
IMG_DIR.mkdir(parents=True, exist_ok=True)

MIDLIFE_AI_12_ITEMS = [
    {
        "index": 1,
        "pillar": "Cú Sốc Công Nghệ AI",
        "title": "Biến AI Thành Trợ Lý Đắc Lực vs. Sợ AI Đào Thải & Tụt Hậu",
        "left_label": "KHỦNG HOẢNG BỊ ĐỘNG • SỢ CÔNG NGHỆ",
        "left_quote": "Tuổi 50 rồi, mắt kém, tiếng Anh không rành, học sao nổi AI — chắc sớm muộn cũng bị lớp trẻ thay thế!",
        "left_traits": [
            "Né tránh công cụ mới vì sợ bấm nhầm, sợ mất mặt trước đồng nghiệp trẻ",
            "Vẫn làm báo cáo, soạn văn bản thủ công 4 tiếng mỗi tối kiệt sức",
            "Mang nỗi lo âm ỉ bị cắt giảm nhân sự khi doanh nghiệp chuyển đổi số",
        ],
        "right_label": "TÁI SINH TỰ CHỦ • LÀM CHỦ xAI",
        "right_quote": "Kinh nghiệm 20 năm của tôi cộng thêm trợ lý AI nói tiếng Việt giúp tôi làm nhanh gấp 5 lần và ung dung hơn bao giờ hết!",
        "right_traits": [
            "Dùng AI gõ tiếng Việt tự nhiên như trò chuyện với thư ký riêng 24/7",
            "Giải phóng 2–3 giờ việc hành chính mỗi ngày để dành cho gia đình",
            "Kết hợp sự từng trải sâu sắc với tốc độ của AI thành lợi thế không thể thay thế",
        ],
        "coach_insight": "AI không thay thế người tuổi 40–58; người biết dùng AI mới là người vượt lên. Kinh nghiệm sống và sự thấu hiểu con người của bạn là kho báu mà máy móc không bao giờ có — AI chỉ là đôi cánh giúp bạn bay nhẹ nhàng hơn.",
        "vrace_action": "Giữa giờ nghỉ trưa hôm nay, dành đúng 10 phút nhờ Trợ lý AI viết giúp 1 email hoặc tóm tắt 1 tài liệu dài thay vì tự làm thủ công.",
        "ai_prompt": "Tôi 48 tuổi, làm việc trong lĩnh vực [Ngành nghề]. Hãy đóng vai Trợ lý cá nhân thân thiện, hướng dẫn tôi bằng tiếng Việt thật đơn giản 3 việc tôi có thể nhờ bạn làm giúp ngay hôm nay để tiết kiệm 2 giờ làm việc.",
        "left_visual": "Stressed Vietnamese office worker age 50 overwhelmed by towering dark glowing computer screens and tangled cables in a cold gray dim room, anxious posture",
        "right_visual": "Confident smiling Vietnamese professional age 50 sitting in a warm sunlit modern workspace, effortlessly gesturing at a sleek glowing golden holographic AI assistant beside a cup of Vietnamese tea",
        "svg_icon": "cpu",
    },
    {
        "index": 2,
        "pillar": "Dự Án Tuổi Già & Sức Khỏe",
        "title": "Chủ Động Tái Sinh Sức Khỏe vs. Phó Mặc Cho Bệnh Mạn Tính",
        "left_label": "CHỮA BỆNH BỊ ĐỘNG • MỆT MỎI",
        "left_quote": "Qua tuổi 45 ai chẳng đau lưng, mỡ máu, mất ngủ — cứ uống thuốc cầm chừng thôi, tuổi già nó vậy!",
        "left_traits": [
            "Ngồi ì trước màn hình 10 tiếng, tối về dán mắt vào điện thoại tới khuya",
            "Chỉ đi khám khi cơ thể đã đau nhức báo động đỏ",
            "Xem sự rệu rã, thiếu năng lượng là chuyện bình thường của tuổi trung niên",
        ],
        "right_label": "TỰ CHỦ SỨC KHỎE • 5H30 TÁI SINH",
        "right_quote": "Chăm sóc thân thể khỏe mạnh hôm nay chính là món quà lớn nhất để không bao giờ trở thành gánh nặng cho con cháu!",
        "right_traits": [
            "5h30 sáng xỏ giày đi bộ hoặc chạy nhẹ 3–5km cùng cộng đồng Vrace",
            "Tầm soát sức khỏe định kỳ, ăn nhẹ bụng, ngủ sâu giấc mỗi đêm",
            "Tràn đầy sinh lực, da dẻ hồng hào, tinh thần minh mẫn như trẻ lại 10 tuổi",
        ],
        "coach_insight": "Ở tuổi trung niên, sức khỏe không còn là chuyện 'có thì tốt' mà là dự án sinh tử số 1. Một cơ thể khỏe mạnh giúp bạn tự do đi bất cứ đâu mình thích và giữ trọn phẩm giá tự chủ suốt nửa sau cuộc đời.",
        "vrace_action": "Đặt giày thể thao sẵn ngay cửa tối nay; sáng mai 5h30 hoàn thành ít nhất 3km trên Vrace và khoe nụ cười rạng rỡ vào nhóm Zalo.",
        "ai_prompt": "Tôi [Tuổi] tuổi, thường bị [mỏi vai gáy/mỡ máu/ngủ chập chờn]. Hãy thiết kế giúp tôi lịch sinh hoạt 30 phút buổi sáng an toàn cho khớp gối và thực đơn ăn tối nhẹ bụng kiểu Việt Nam trong 7 ngày.",
        "left_visual": "Fatigued middle-aged Vietnamese man slumped on a gray sofa surrounded by medicine bottles, blood pressure monitor, and heavy slate rain clouds outside",
        "right_visual": "Radiant energetic Vietnamese couple aged 50 jogging happily together along a golden sunrise lakeside park in Vietnam, lush green trees and warm morning rays",
        "svg_icon": "heart",
    },
    {
        "index": 3,
        "pillar": "Tự Chủ Tài Chính Dưỡng Già",
        "title": "Xây Quỹ Tự Chủ Bình An vs. Dồn Hết Cho Con Rồi Lo Âu",
        "left_label": "PHỤ THUỘC & LO MÒN MỎI",
        "left_quote": "Cha mẹ hy sinh tất cả cho con mua nhà, khởi nghiệp; sau này về già có sao thì con nó nuôi mình...",
        "left_traits": [
            "Rút cạn quỹ dưỡng già để lo cho con đã trưởng thành",
            "Sống trong nỗi lo canh cánh mỗi khi vật giá leo thang hay ốm đau",
            "Vô tình tạo áp lực vô hình lên vai thế hệ con cái và dễ sinh tủi thân",
        ],
        "right_label": "TỰ CHỦ TÀI CHÍNH • AN NHIÊN",
        "right_quote": "Tôi yêu con bằng trí tuệ: giữ vững quỹ dưỡng già tự chủ để cha mẹ sống ung dung và con cái tự do bay cao!",
        "right_traits": [
            "Tách bạch rõ ràng Quỹ Hưu Trí An Toàn, Quỹ Y Tế và Quỹ Tận Hưởng",
            "Dùng AI lập bảng theo dõi dòng tiền thụ động và chi tiêu khoa học",
            "Tự tin tận hưởng tuổi trung niên mà không phải ngửa tay nhờ vả ai",
        ],
        "coach_insight": "Khảo sát năm 2025–2026 cho thấy gần 90% người Việt trung niên hiện đại chọn tư duy 'Không làm gánh nặng cho con'. Yêu thương con đúng cách nhất là dạy con tự lập và giữ cho chính mình một bến đỗ tài chính vững vàng.",
        "vrace_action": "Mở sổ tay hoặc bảng tính tối nay, ghi rõ 3 con số: chi phí sống tối thiểu hàng tháng, quỹ dự phòng y tế hiện có và mục tiêu dòng tiền tự chủ.",
        "ai_prompt": "Tôi [Tuổi] tuổi, dự kiến nghỉ hưu sau [Số năm] năm, chi phí sinh hoạt gia đình hiện khoảng [Số tiền] triệu/tháng. Hãy giúp tôi lập khung phân bổ tài chính an toàn theo 3 quỹ: Sinh hoạt – Y tế dự phòng – Tận hưởng.",
        "left_visual": "Worried Vietnamese middle-aged woman sitting at a dimly lit table with an empty piggy bank and scattered bills, gray anxious atmosphere",
        "right_visual": "Serene smiling Vietnamese couple aged 52 relaxing on a sunlit wooden veranda with warm tea, surrounded by symbolic golden harvest jars and blooming bonsai representing financial peace",
        "svg_icon": "vault",
    },
    {
        "index": 4,
        "pillar": "Áp Lực Thế Hệ Kẹp Giữa",
        "title": "Đặt Ranh Giới & San Sẻ vs. Kiệt Sức Gánh Cả Hai Đầu",
        "left_label": "THẾ HỆ KẸP GIỮA • KIỆT SỨC",
        "left_quote": "Trên thì cha mẹ già hay ốm, dưới thì con cái học hành, giữa thì công việc đè nặng — tôi không dám nghỉ một ngày!",
        "left_traits": [
            "Ôm đồm mọi việc nhà, chăm sóc cha mẹ và lo cho con một mình không dám nhờ",
            "Luôn đặt bản thân ở vị trí cuối cùng cho đến khi kiệt quệ tâm trí",
            "Dễ cáu gắt với chính những người thân yêu nhất vì quá tải",
        ],
        "right_label": "SAN SẺ THÔNG MINH • GIỮ NGUỒN LỰC",
        "right_quote": "Tôi phải đeo mặt nạ dưỡng khí cho mình trước! Biết phân công, nhờ hỗ trợ và giữ khoảng lặng tái tạo mỗi ngày.",
        "right_traits": [
            "Họp gia đình chia sẻ trách nhiệm công bằng giữa anh chị em và con cái",
            "Dùng công nghệ & dịch vụ hỗ trợ để giảm tải việc nhà lặp đi lặp lại",
            "Dành riêng 45 phút mỗi sáng cho bản thân nạp pin trước khi chăm lo ai khác",
        ],
        "coach_insight": "Thế hệ 40–55 tuổi được gọi là 'Thế hệ Kẹp giữa' (Sandwich Generation). Nhưng bạn là chiếc cầu nâng đỡ cả hai thế hệ — nếu cây cầu gãy vì quá tải, cả hai đầu đều chông chênh. Chăm sóc chính mình không phải ích kỷ, mà là trách nhiệm cao nhất!",
        "vrace_action": "Tối nay hãy nói lời nhờ hỗ trợ 1 việc nhà cụ thể với bạn đời hoặc con cái thay vì âm thầm làm hết rồi mệt mỏi.",
        "ai_prompt": "Tôi đang chịu áp lực 'thế hệ kẹp giữa' vừa chăm cha mẹ lớn tuổi, vừa lo cho con và đi làm toàn thời gian. Hãy giúp tôi viết 1 lời mở đầu ấm áp, không trách móc để họp gia đình cùng phân chia việc chăm sóc hợp lý.",
        "left_visual": "Exhausted middle-aged Vietnamese adult crouching under two heavy dark stone slabs pressing from above and below in a gloomy corridor",
        "right_visual": "Balanced smiling Vietnamese adult standing upright in a bright sunlit home courtyard, family members warmly joining hands together to share daily tasks harmoniously",
        "svg_icon": "scale",
    },
    {
        "index": 5,
        "pillar": "Khiên Chắn Thời Đại Số",
        "title": "Tỉnh Táo Kiểm Chứng vs. Sập Bẫy Deepfake & Thần Dược",
        "left_label": "CẢ TIN MẠNG XÃ HỘI • RỦI RO CAO",
        "left_quote": "Thấy cuộc gọi video đúng mặt người thân hỏi vay tiền gấp, rồi quảng cáo thuốc gia truyền chữa bách bệnh nên tôi chuyển khoản ngay...",
        "left_traits": [
            "Dễ tin lời quảng cáo thực phẩm chức năng 'thổi phồng công dụng' trên mạng",
            "Hoảng hốt chuyển tiền khi gặp kịch bản giả danh công an, ngân hàng hay Deepfake",
            "Chia sẻ tin giả gây hoang mang trong nhóm Zalo gia đình mà chưa kiểm chứng",
        ],
        "right_label": "KHIÊN CHẮN SỐ • TỈNH TÁO XÁC MINH",
        "right_quote": "Nguyên tắc thép 3 giây: Dừng lại – Gọi xác minh bằng số cũ – Hỏi AI kiểm tra dấu hiệu lừa đảo trước mọi giao dịch!",
        "right_traits": [
            "Luôn gọi lại bằng số điện thoại thường hoặc hỏi câu mật khẩu gia đình",
            "Dùng AI kiểm tra thành phần thuốc và tra cứu nguồn tin chính thống",
            "Trở thành 'người gác cổng thông thái' bảo vệ tài sản cho cả cha mẹ và người thân",
        ],
        "coach_insight": "Năm 2025–2026 bùng nổ lừa đảo giọng nói và hình ảnh AI (Deepfake) cùng bẫy hội thảo thực phẩm chức năng nhắm thẳng vào túi tiền tích cóp của người trung niên. Bình tĩnh chậm lại 5 phút có thể cứu cả gia tài tích lũy 20 năm!",
        "vrace_action": "Thống nhất ngay 1 'từ khóa bí mật gia đình' với vợ/chồng và con cái để xác minh mỗi khi có cuộc gọi khẩn cấp liên quan đến tiền bạc.",
        "ai_prompt": "Tôi vừa nhận được tin nhắn/quảng cáo sau: [Dán nội dung]. Hãy phân tích giúp tôi 5 dấu hiệu nhận biết đây có phải lừa đảo trực tuyến hoặc quảng cáo thổi phồng sai sự thật hay không.",
        "left_visual": "Confused middle-aged Vietnamese person looking startled at a phone showing shadowy cracked digital masks and suspicious floating fake pill bottles in cold blue-gray darkness",
        "right_visual": "Wise calm Vietnamese adult age 52 standing behind a luminous golden protective digital shield, peacefully verifying clean clear information on a sunlit tablet",
        "svg_icon": "shield",
    },
    {
        "index": 6,
        "pillar": "Hội Chứng Tổ Trống & Con Cái",
        "title": "Làm Bạn Với Con & Sống Đời Riêng vs. Kiểm Soát & Cô Đơn",
        "left_label": "KIỂM SOÁT & TỔ TRỐNG CÔ ĐƠN",
        "left_quote": "Con lớn đi học, đi làm xa hết rồi, nhà vắng tanh... Mình góp ý chuyện gì nó cũng bảo lỗi thời, chẳng chịu nghe!",
        "left_traits": [
            "Rơi vào trống rỗng, tủi thân khi con trưởng thành rời vòng tay cha mẹ",
            "Vẫn dùng cách áp đặt, lo lắng thái quá khiến khoảng cách thế hệ ngày càng xa",
            "Cả thế giới chỉ xoay quanh con nên mất phương hướng khi con tự lập",
        ],
        "right_label": "ĐỒNG HÀNH TỬ TẾ • RỰC RỠ ĐỜI RIÊNG",
        "right_quote": "Con có bầu trời của con, cha mẹ cũng có khu vườn rực rỡ của riêng mình — chúng ta là những người bạn lớn đầy tôn trọng!",
        "right_traits": [
            "Chuyển từ vai 'người quản lý' sang 'người lắng nghe và cổ vũ' khi con cần",
            "Xây dựng đam mê riêng: chạy bộ, học AI, du lịch, làm vườn, đọc sách",
            "Khi cha mẹ sống vui và thú vị, con cái tự nhiên thích gọi điện và tìm về",
        ],
        "coach_insight": "Yêu con là cho con đôi cánh để bay xa, không phải chiếc lồng sơn son thếp vàng. Khoảnh khắc cha mẹ tuổi 50 tự sống một cuộc đời rực rỡ, năng động và cập nhật công nghệ, con cái sẽ vô cùng tự hào và ngưỡng mộ!",
        "vrace_action": "Nhắn cho con một tin nhắn ngắn không hỏi điểm số hay nhắc nhở, chỉ gửi 1 tấm ảnh bạn vừa chạy bộ sáng nay kèm lời chúc ngày mới vui vẻ.",
        "ai_prompt": "Con tôi đang ở độ tuổi [Tuổi con], dạo này ít tâm sự với cha mẹ. Hãy gợi ý cho tôi 5 câu hỏi mở thật tinh tế, không mang tính tra hỏi để kết nối lại với con một cách tự nhiên và ấm áp.",
        "left_visual": "Lonely Vietnamese mother age 50 sitting alone in a dim quiet living room staring sadly at a closed wooden door and empty chairs in muted gray tones",
        "right_visual": "Joyful Vietnamese parents aged 52 painting, gardening, and smiling warmly during a sunlit video call with their happy grown child, golden warm afternoon light",
        "svg_icon": "users",
    },
    {
        "index": 7,
        "pillar": "Sự Nghiệp Tuổi 45+ & Di Sản",
        "title": "Đóng Gói 20 Năm Kinh Nghiệm vs. Bám Ghế Lo Sợ Tụt Hậu",
        "left_label": "CỐ THỦ VỊ TRÍ CŨ • LO ĐÀO THẢI",
        "left_quote": "Bây giờ chỉ mong giữ yên cái ghế cũ tới ngày nhận sổ hưu, chứ đổi mới hay khởi sự gì tuổi này muộn rồi!",
        "left_traits": [
            "Lặp lại công việc cũ mòn mỗi ngày trong trạng thái nhàm chán, cầm chừng",
            "Để 20 năm tri thức thực chiến nằm im trong đầu không ai biết tới",
            "Bị động hoàn toàn nếu cơ quan tái cấu trúc hoặc thị trường biến động",
        ],
        "right_label": "NHÂN BẢN DI SẢN • CỐ VẤN THỜI xAI",
        "right_quote": "20 năm trải nghiệm của tôi là mỏ vàng! Nhờ AI, tôi biến tri thức thành tài liệu, cố vấn và nguồn thu nhập tự chủ mới.",
        "right_traits": [
            "Hệ thống hóa bí quyết nghề nghiệp thành sổ tay, bài chia sẻ, khóa hướng dẫn",
            "Dùng AI thiết kế slide, viết bài, xây dựng thương hiệu cá nhân uy tín",
            "Chuyển mình từ 'người làm thuê bán sức' sang 'người cố vấn trao giá trị'",
        ],
        "coach_insight": "Thứ đắt giá nhất ở tuổi 45–58 không phải sức trâu cày 12 tiếng mỗi ngày, mà là 'bản đồ tránh ổ gà' bạn đã trả giá 20 năm để vẽ nên. Kết hợp bản đồ đó với AI, bạn tạo ra giá trị bền vững không giới hạn tuổi tác.",
        "vrace_action": "Viết ra 3 bài học xương máu nhất trong nghề của bạn mà người trẻ phải mất 5 năm mới hiểu ra — đó chính là viên gạch đầu tiên của di sản số.",
        "ai_prompt": "Tôi có hơn [Số năm] năm kinh nghiệm trong lĩnh vực [Lĩnh vực]. Hãy giúp tôi phác thảo 3 hướng đóng gói kinh nghiệm này thành sản phẩm tri thức hoặc dịch vụ cố vấn bán thời gian phù hợp với người tuổi 45–55.",
        "left_visual": "Anxious middle-aged Vietnamese worker clinging tightly to an old worn gray office chair while fast-moving modern shadows rush past in a dim hallway",
        "right_visual": "Charismatic Vietnamese mentor age 52 standing on a sunlit studio terrace, golden luminous books and glowing idea constellations floating warmly around them",
        "svg_icon": "book",
    },
    {
        "index": 8,
        "pillar": "Hôn Nhân Tuổi Trung Niên",
        "title": "Hâm Nóng Đồng Hành Tử Tế vs. Hai Người Bạn Cùng Phòng",
        "left_label": "LẠNH NHẠT • NGƯỜI CÙNG NHÀ",
        "left_quote": "Sống với nhau hơn 20 năm rồi, giờ chỉ còn nghĩa vụ tiền điện, tiền học cho con — nói vài câu là lại cãi nhau!",
        "left_traits": [
            "Mỗi người ôm một chiếc điện thoại ở hai đầu ghế sofa trong im lặng",
            "Chỉ mở lời khi nhắc chuyện hóa đơn, lỗi lầm hoặc bực dọc ngoài xã hội",
            "Quên mất lời cảm ơn, lời khen và những buổi đi dạo cùng nhau thuở ban đầu",
        ],
        "right_label": "TRI KỶ NỬA ĐỜI SAU • ẤM ÁP",
        "right_quote": "Con cái rồi sẽ lớn và bay đi, người nắm tay ta đi hết đoạn đường bình an phía trước chính là bạn đời hôm nay!",
        "right_traits": [
            "Duy trì thói quen 15 phút đi bộ sáng hoặc uống trà tối không điện thoại",
            "Nói 1 lời biết ơn chân thành mỗi ngày cho những việc nhỏ bạn đời làm",
            "Cùng nhau học điều mới, đi du lịch gần và chăm sóc sức khỏe cho nhau",
        ],
        "coach_insight": "Hôn nhân tuổi trung niên giống như một tách trà ấm: nếu bỏ quên sẽ nguội lạnh và đắng chát, nhưng chỉ cần châm thêm chút nước ấm của sự lắng nghe và tử tế, hương vị lại đậm đà sâu lắng hơn cả thuở thanh xuân.",
        "vrace_action": "Tối nay hãy cất điện thoại 20 phút, pha 2 tách trà ấm hoặc rủ bạn đời đi dạo quanh khu phố và kể 1 chuyện vui trong ngày.",
        "ai_prompt": "Vợ chồng tôi đã kết hôn gần 20 năm, cuộc sống dạo này hơi trầm lắng vì bận rộn. Hãy gợi ý 5 nghi thức nhỏ rất đời thường, không sến súa nhưng cực kỳ ấm áp để hâm nóng tình cảm vợ chồng tuổi trung niên.",
        "left_visual": "Middle-aged Vietnamese couple sitting back-to-back on opposite ends of a cold gray sofa staring separately at dim glowing phone screens in a shadowy room",
        "right_visual": "Warm smiling Vietnamese couple aged 50 walking hand in hand under golden lantern-lit trees at sunset, sharing a gentle laugh with peaceful glowing atmosphere",
        "svg_icon": "sparkles",
    },
    {
        "index": 9,
        "pillar": "Sức Khỏe Tinh Thần & Chữa Lành",
        "title": "Sống Chậm Biết Ơn & Chữa Lành vs. Nén Đau Trầm Cảm Ẩn",
        "left_label": "NÉN ĐAU TRONG LÒNG • TRẦM CẢM ẨN",
        "left_quote": "Mình là trụ cột, làm sao được phép yếu đuối! Cứ nuốt hết áp lực vào trong, đêm về trằn trọc không ngủ được...",
        "left_traits": [
            "Bề ngoài vẫn cười nói nhưng bên trong trống rỗng, mất hứng thú sống",
            "Tự trách bản thân về những quyết định quá khứ và lo sợ tương lai",
            "Chìm trong tin tức tiêu cực, so sánh hơn thua trên mạng xã hội mỗi đêm",
        ],
        "right_label": "AN TRÚ HIỆN TẠI • CHỮA LÀNH NỘI TÂM",
        "right_quote": "Cho phép mình thở chậm lại, buông bỏ sân si và biết ơn từng hơi thở sáng nay — bình an là tài sản lớn nhất!",
        "right_traits": [
            "Thực hành 5 phút hít thở sâu, thiền tĩnh tâm hoặc viết 3 điều biết ơn mỗi tối",
            "Cai tin tức độc hại sau 21h00 để bảo vệ giấc ngủ và sự trong trẻo của tâm trí",
            "Mở lòng chia sẻ cùng đồng đội tử tế thay vì gồng gánh trong cô độc",
        ],
        "coach_insight": "Trầm cảm ẩn ở tuổi trung niên là cơn bão không tiếng động vì ai cũng nghĩ mình phải mạnh mẽ. Nhưng sự mạnh mẽ thật sự là dám thừa nhận mình đang mệt, dừng lại hít thở và chăm sóc khu vườn tâm hồn mỗi ngày.",
        "vrace_action": "Trước khi ngủ tối nay, tắt thông báo mạng xã hội lúc 21h30 và viết ra 3 điều nhỏ bé khiến bạn thấy biết ơn trong ngày hôm nay.",
        "ai_prompt": "Dạo này tôi hay thấy nặng đầu, áp lực và khó ngủ vào ban đêm dù bên ngoài vẫn đi làm bình thường. Hãy hướng dẫn tôi bài thực hành xả căng thẳng 10 phút buổi tối bằng hơi thở và viết nhật ký biết ơn thật nhẹ nhàng.",
        "left_visual": "Middle-aged Vietnamese man sitting alone inside a heavy gray raincloud bubble on a bench, head resting heavily in hands, muted cold fog around",
        "right_visual": "Peaceful Vietnamese adult meditating gently beside a calm golden lotus pond at dawn, warm sunlight dissolving mist into clear radiant sky",
        "svg_icon": "sun",
    },
    {
        "index": 10,
        "pillar": "Triết Lý Tiêu Dùng & Tận Hưởng",
        "title": "Đầu Tư Chất Lượng Sống vs. Tằn Tiện Khổ Hạnh Quên Mình",
        "left_label": "KHỔ HẠNH • CHỜ 'BAO GIỜ GIÀU'",
        "left_quote": "Đôi giày tốt đắt quá, chuyến đi biển để sang năm rảnh rồi đi — cả đời cứ để dành mà chẳng dám hưởng!",
        "left_traits": [
            "Tiếc tiền mua đôi giày chạy êm chân hay bữa ăn sạch cho bản thân",
            "Trì hoãn mọi ước mơ trải nghiệm sang một ngày 'khi nào rảnh' không bao giờ tới",
            "Tích cóp đầy tủ nhưng cơ thể và tâm hồn lại thiếu thốn niềm vui sống",
        ],
        "right_label": "CHI TIÊU THÔNG THÁI • SỐNG CHẤT LƯỢNG",
        "right_quote": "Tiền là công cụ phục vụ hạnh phúc! Tôi đầu tư xứng đáng cho sức khỏe, tri thức và những ký ức đẹp ngay hôm nay.",
        "right_traits": [
            "Sẵn sàng chi cho 3 thứ sinh lời nhất: Sức khỏe – Học tập xAI – Trải nghiệm cùng người thân",
            "Tận hưởng những niềm vui tinh tế: tách cà phê sáng ngon, chuyến đi xanh cùng bạn bè",
            "Sống đủ đầy, thanh lịch và trân trọng từng mùa đẹp nhất của cuộc đời",
        ],
        "coach_insight": "Xu hướng 'Middlescents' của thế hệ trung niên hiện đại không phải là tiêu xài hoang phí, mà là biết trân quý chính mình sau hàng chục năm cống hiến. Đừng đợi đến khi chân không còn bước nổi mới tiếc những cung đường chưa đi!",
        "vrace_action": "Lên lịch cho 1 trải nghiệm lành mạnh trong cuối tuần này (một buổi dã ngoại xanh, một bữa ăn ngon hoặc mua một món đồ hỗ trợ sức khỏe bạn đã trì hoãn lâu nay).",
        "ai_prompt": "Hãy gợi ý giúp tôi kế hoạch 1 ngày cuối tuần 'tái tạo năng lượng chất lượng cao' với ngân sách vừa phải tại Việt Nam dành cho người trung niên yêu thiên nhiên và sức khỏe.",
        "left_visual": "Frugal tired person sitting beside locked gray dusty suitcases and an unused old bicycle in a dim storage room, looking wistfully out a tiny window",
        "right_visual": "Vibrant smiling Vietnamese travelers aged 50 enjoying morning coffee overlooking misty golden terraced hills in Vietnam, wearing crisp modern outdoor attire",
        "svg_icon": "gift",
    },
    {
        "index": 11,
        "pillar": "Vòng Tròn Quan Hệ Trung Niên",
        "title": "Bay Cùng Bầy Ngỗng Chữ V vs. Tiệc Tùng Than Vãn Mệt Mỏi",
        "left_label": "QUAN HỆ HÚT NĂNG LƯỢNG",
        "left_quote": "Toàn đi nhậu xã giao nói xấu sếp, than bệnh tật, so bì giàu nghèo — về nhà vừa mệt gan vừa nặng đầu!",
        "left_traits": [
            "Duy trì những cuộc gặp gỡ ồn ào, rượu bia quá chén vì cả nể",
            "Nghe toàn chuyện bi quan, than vãn khiến tâm trạng tụt dốc theo",
            "Cô đơn ngay giữa đám đông vì thiếu những người bạn thật sự đồng điệu",
        ],
        "right_label": "CỘNG ĐỒNG TỬ TẾ • NÂNG NHAU LÊN",
        "right_quote": "Nửa sau cuộc đời không cần nhiều bạn xã giao — chỉ cần những người đồng đội 5h30 sáng cùng chạy, cùng học và sống tử tế!",
        "right_traits": [
            "Chọn lọc vòng tròn 5–10 người bạn tích cực, yêu sức khỏe và ham học hỏi",
            "Cùng nhau chạy bộ Vrace, chia sẻ cách dùng AI và chúc phúc cho nhau",
            "Mỗi lần gặp gỡ xong đều thấy nhẹ lòng, sáng mắt và tràn đầy cảm hứng",
        ],
        "coach_insight": "Ở tuổi 40–58, thời gian là vàng ròng. Hãy mạnh dạn nói 'không' với những bàn tiệc bào mòn sức khỏe và dành trọn thời gian quý giá cho bầy ngỗng chữ V — nơi mọi người tạo luồng khí nâng giúp nhau bay xa hơn 71%!",
        "vrace_action": "Gửi lời chúc sáng tốt lành và thả tim khích lệ ít nhất 3 người bạn tích cực trong nhóm chạy bộ hoặc cộng đồng học tập ngay sáng nay.",
        "ai_prompt": "Hãy giúp tôi soạn 3 cách từ chối thật khéo léo, lịch sự mà không mất lòng đồng nghiệp khi được mời đi nhậu khuya, để tôi giữ kỷ luật ngủ sớm chạy bộ 5h30 sáng.",
        "left_visual": "Drained middle-aged man sitting uncomfortably at a smoky cluttered dim bar table surrounded by noisy blurred shadows and heavy gray clouds",
        "right_visual": "Joyful group of Vietnamese friends aged 45-55 in bright athletic wear stretching and laughing together under golden sunrise sky, a V-formation of radiant birds flying above",
        "svg_icon": "compass",
    },
    {
        "index": 12,
        "pillar": "Kiến Tạo Mùa Xuân Thứ Hai",
        "title": "Thiết Kế Nửa Đời Rực Rỡ vs. Sợ Về Hưu Trống Rỗng Vô Nghĩa",
        "left_label": "NỖI SỢ VỀ HƯU • HẾT VAI TRÒ",
        "left_quote": "Sắp nghỉ hưu rồi, rời bàn làm việc là thấy mình thừa thãi, quanh quẩn bốn bức tường đếm ngày trôi qua...",
        "left_traits": [
            "Gắn toàn bộ giá trị bản thân vào chức danh cũ nên hụt hẫng khi rời vị trí",
            "Không có kế hoạch cho 20–30 năm sống khỏe phía trước",
            "Nhìn tuổi 55–60 như hoàng hôn tắt nắng thay vì bình minh mới",
        ],
        "right_label": "MÙA XUÂN THỨ HAI • TỰ DO & CỐNG HIẾN",
        "right_quote": "Tuổi trung niên không phải đoạn kết — đó là Mùa Xuân Thứ Hai rực rỡ nhất: Tự Chủ Sức Khỏe, Tự Chủ Tài Chính, Tự Chủ Trí Tuệ AI!",
        "right_traits": [
            "Thiết kế 'Bản Đồ Mùa Xuân Thứ Hai': Sống xanh, học suốt đời và phụng sự cộng đồng",
            "Dùng AI kết nối thế giới, viết sách, chia sẻ trải nghiệm truyền cảm hứng",
            "Mỗi sáng thức dậy đều có lý do tuyệt đẹp để mỉm cười và bước ra ánh nắng",
        ],
        "coach_insight": "Với tuổi thọ ngày nay gần 80–90 tuổi, tuổi 50 mới chỉ đi qua hơn nửa hành trình! Nửa đầu ta sống vì trách nhiệm mưu sinh; nửa sau — với sức khỏe tự chủ, tài chính vững vàng và trợ lực AI — là lúc ta sống trọn vẹn nhất cho chính mình và để lại di sản tử tế.",
        "vrace_action": "Viết xuống 1 câu tuyên ngôn cho 'Mùa Xuân Thứ Hai' của riêng bạn và chia sẻ vào nhóm để đánh dấu bước ngoặt sống tự chủ hôm nay!",
        "ai_prompt": "Tôi năm nay [Tuổi] tuổi. Hãy đóng vai Kiến trúc sư Cuộc Đời giúp tôi phác thảo 'Bản Đồ Mùa Xuân Thứ Hai' cho 10 năm tới gồm 4 trụ cột: Sức khỏe bền bỉ – Tài chính tự chủ – Học tập AI – Niềm vui cống hiến.",
        "left_visual": "Melancholic older middle-aged person sitting alone by a dusty gray window watching autumn leaves fall in a dim quiet room",
        "right_visual": "Triumphant radiant Vietnamese man and woman aged 55 standing on a sunlit mountain overlook at golden sunrise, blooming spring blossoms and a luminous winding path ahead",
        "svg_icon": "trophy",
    },
]

DECK = {
    "title": "12 Tương Phản Sống Tự Chủ Tuổi Trung Niên Kỷ Nguyên AI (38–58 Tuổi)",
    "subtitle": "Chủ đề nóng nhất của thế hệ trung niên Việt Nam: Sức khỏe • Tài chính • Thế hệ kẹp giữa • Khiên chắn số • Làm chủ xAI",
    "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Kiến Tạo Cuộc Sống xAI",
    "split_axis": "vertical",
    "items": MIDLIFE_AI_12_ITEMS,
}


def main() -> None:
    # 1. Tạo khung HTML + JSON + AntV Infographic Spec trước (có SVG dự phòng)
    build_lecture_bundle(DECK, OUT_DIR, flow_style="vnexpress_editorial")
    print(f"[Build] Initial bundle ready at: {OUT_DIR}", flush=True)

    # 2. Render song song 12 tranh tương phản thật qua Google Flow CDP đa cổng
    def on_prog(r: dict) -> None:
        print(
            f"[Flow] Slide {r['index']:02d}: {r.get('status')} (port={r.get('port', '-')}) {r.get('error', '')}",
            flush=True,
        )

    results = render_batch_via_flow(
        DECK["items"],
        IMG_DIR,
        style_key="vnexpress_editorial",
        max_workers=4,
        on_progress=on_prog,
    )

    # 3. Đóng gói lại HTML cuối cùng gắn đủ 12 ảnh WebP/PNG thật + đăng ký Hub 7892
    out_html = build_lecture_bundle(DECK, OUT_DIR, flow_style="vnexpress_editorial")
    _register_in_catalog(OUT_DIR.name, DECK)

    ok_cnt = sum(1 for r in results if r.get("status") in ("ok", "cached"))
    print(f"COMPLETED: {ok_cnt}/{len(results)} illustrations | HTML: {out_html}", flush=True)


if __name__ == "__main__":
    main()

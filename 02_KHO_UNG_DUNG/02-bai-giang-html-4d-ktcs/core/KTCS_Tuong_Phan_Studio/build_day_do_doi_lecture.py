# -*- coding: utf-8 -*-
"""
build_day_do_doi_lecture.py
Biên soạn, render 12 tranh tương phản chia Trên/Dưới (above_below_line, 16:9)
và xuất bản bài giảng HTML:
"Đây Đo Đời Đếch Để Đời Đo — Tự Làm Chủ Mọi Gán Nghĩa & Vận Mệnh Kỷ Nguyên xAI"
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from contrast_generator import build_lecture_bundle
from studio_server import _register_in_catalog
from versions_archive_manager import sync_all_versions_archive

TRAINERS_ROOT = HERE.parent
OUT_DIR = TRAINERS_ROOT / "KTCSxAI_12_Tuong_Phan_Day_Do_Doi_Dech_De_Doi_Do"
IMG_DIR = OUT_DIR / "02_Anh_Tuong_Phan_Flow"
IMG_DIR.mkdir(parents=True, exist_ok=True)

DAY_DO_DOI_12_ITEMS = [
    {
        "index": 1,
        "pillar": "Chủ Quyền Gán Nghĩa",
        "title": "Tự Gán Nghĩa Kiến Tạo vs. Để Sự Việc Bóp Nghẹt Cảm Xúc",
        "right_label": "ĐÂY ĐO ĐỜI • LÀM CHỦ GÁN NGHĨA",
        "right_quote": "Sự việc chỉ là nguyên liệu thô — chính tôi là người quyền lực nhất gán nghĩa cho nó thành bài học vàng!",
        "right_traits": [
            "Tách bạch sự thật khách quan khỏi câu chuyện suy diễn trong đầu",
            "Chủ động hỏi: 'Chuyện này đến để dạy mình mạnh hơn điều gì?'",
            "Giữ trọn bình an vì không sự cố nào có quyền làm mình gục ngã",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • NẠN NHÂN CÂU CHUYỆN",
        "left_quote": "Chuyện này xảy ra là đời tôi xong rồi, đúng là số tôi đen đủi không ngóc đầu lên nổi!",
        "left_traits": [
            "Tự động gán nghĩa bi kịch cho mọi trục trặc nhỏ trong ngày",
            "Suy diễn tiêu cực rồi tự dìm cảm xúc xuống tận đáy",
            "Trao toàn quyền điều khiển tâm trạng cho những chuyện ngoài tầm tay",
        ],
        "summary_lines": [
            "Không phải điều gì xảy ra với bạn quyết định cuộc đời bạn, mà chính Ý NGHĨA bạn gán cho nó tạo nên vận mệnh.",
            "Làm chủ quyền gán nghĩa là bước đầu tiên để hiên ngang tuyên bố: Đây đo đời, đếch để đời đo!",
        ],
        "coach_insight": "Không phải điều gì xảy ra với bạn quyết định cuộc đời bạn, mà chính Ý NGHĨA bạn gán cho nó tạo nên vận mệnh. Làm chủ quyền gán nghĩa là bước đầu tiên để hiên ngang tuyên bố: Đây đo đời, đếch để đời đo!",
        "vrace_action": "Khi gặp 1 việc trái ý hôm nay, viết ngay 1 câu gán nghĩa mới tích cực: 'Sự việc này đang giúp tôi rèn bản lĩnh gì?'",
        "ai_prompt": "Tôi vừa gặp một tình huống khá khó chịu: [Mô tả ngắn]. Hãy giúp tôi nhìn lại sự việc này dưới 3 góc nhìn gán nghĩa tích cực, thực tế và mang lại sức mạnh hành động ngay hôm nay.",
        "right_visual": "Confident smiling Vietnamese man age 48 standing tall on a sunlit hilltop holding a luminous golden compass and prism turning a gray cloud into radiant golden sunbeams",
        "left_visual": "Stressed middle-aged Vietnamese man slumped in a dark gray room crushed under giant shadowy storm clouds and tangled gray strings pulling his shoulders down",
        "svg_icon": "crown",
    },
    {
        "index": 2,
        "pillar": "Thước Đo Giá Trị Bản Thân",
        "title": "Tự Định Giá Bằng Nội Lực vs. Sống Theo Ánh Nhìn Khen Chê",
        "right_label": "ĐÂY ĐO ĐỜI • THƯỚC ĐO NỘI TẠI",
        "right_quote": "Tôi biết rõ giá trị, đạo đức và sự tử tế của mình — lời khen chê bên ngoài chỉ là gió thoảng!",
        "right_traits": [
            "Đo bản thân bằng sự tiến bộ mỗi ngày so với chính mình hôm qua",
            "Đón nhận góp ý xây dựng nhưng không rung động trước lời đàm tiếu",
            "Sống chân thật, thanh thản mà không cần diễn để vừa lòng tất cả",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • NÔ LỆ ÁNH NHÌN",
        "left_quote": "Người ta nói thế làm tôi mất ăn mất ngủ cả tuần — phải sống sao cho thiên hạ đừng chê cười!",
        "left_traits": [
            "Vui buồn trồi sụt thất thường theo từng lời bàn tán xung quanh",
            "Cố gồng mua sắm, khoe mẽ để tìm sự công nhận từ người lạ",
            "Đánh mất chính mình vì mải chạy theo tiêu chuẩn của đám đông",
        ],
        "summary_lines": [
            "Nếu bạn trao cây thước đo giá trị của mình cho thiên hạ cầm, cả đời bạn sẽ luôn thấy mình thiếu thốn.",
            "Người vững vàng nhất là người tự đo mình bằng chuẩn mực tử tế và sự trưởng thành nội tại mỗi ngày.",
        ],
        "coach_insight": "Nếu bạn trao cây thước đo giá trị của mình cho thiên hạ cầm, cả đời bạn sẽ luôn thấy mình thiếu thốn. Người vững vàng nhất là người tự đo mình bằng chuẩn mực tử tế và sự trưởng thành nội tại mỗi ngày.",
        "vrace_action": "Viết xuống 3 giá trị cốt lõi bạn tự hào nhất về bản thân hôm nay và đọc to trước gương buổi sáng.",
        "ai_prompt": "Tôi đôi khi hay bị ảnh hưởng tâm trạng bởi lời bàn tán của người khác về [Chủ đề]. Hãy giúp tôi viết 3 câu tuyên ngôn nội lực ngắn gọn, mạnh mẽ để tôi giữ vững thước đo của chính mình.",
        "right_visual": "Serene dignified Vietnamese woman age 47 standing tall in warm golden sunrise holding a glowing golden balance scale, calm radiant aura while distant chatter fades away",
        "left_visual": "Anxious middle-aged person shrinking inside a dim gray room surrounded by pointing shadowy fingers and harsh judging eyes in cold slate mist",
        "svg_icon": "scale",
    },
    {
        "index": 3,
        "pillar": "Cơ Trưởng Cuộc Đời",
        "title": "Tự Cầm Vô-Lăng Định Hướng vs. Làm Hành Khách Bị Xô Đẩy",
        "right_label": "ĐÂY ĐO ĐỜI • CƠ TRƯỞNG CHỦ ĐỘNG",
        "right_quote": "Tôi không chờ thời tiết thuận lợi mới ra khơi — tôi là Cơ Trưởng tự xoay cánh buồm giữa mọi cơn gió!",
        "right_traits": [
            "Chủ động vạch rõ mục tiêu năm, quý, tuần bằng con số cụ thể",
            "Khi thị trường đổi chiều, lập tức tìm giải pháp thay vì ngồi than",
            "Chịu trách nhiệm 100% cho mọi quyết định và kết quả của mình",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • TRÔI DẠT BỊ ĐỘNG",
        "left_quote": "Đời xô đâu tôi dạt đấy thôi, hoàn cảnh đẩy đưa biết làm sao được!",
        "left_traits": [
            "Sống ngày nào hay ngày đó, không kế hoạch rõ ràng cho tương lai",
            "Đợi sếp giao, đợi thị trường ấm, đợi người khác mở đường mới đi",
            "Dễ hoảng loạn khi gặp biến cố vì chưa từng tự cầm lái cuộc đời",
        ],
        "summary_lines": [
            "Gió không bao giờ hỏi ý kiến thủy thủ trước khi đổi hướng — nhưng Cơ Trưởng luôn là người quyết định bến đỗ.",
            "Khoảnh khắc bạn nắm chắc vô-lăng cuộc đời mình, mọi cơn sóng đều trở thành lực đẩy đưa bạn về đích.",
        ],
        "coach_insight": "Gió không bao giờ hỏi ý kiến thủy thủ trước khi đổi hướng — nhưng Cơ Trưởng luôn là người quyết định bến đỗ. Khoảnh khắc bạn nắm chắc vô-lăng cuộc đời mình, mọi cơn sóng đều trở thành lực đẩy đưa bạn về đích.",
        "vrace_action": "Chốt rõ 3 đầu việc quan trọng nhất tuần này thuộc 100% quyền kiểm soát của bạn và đặt lịch hoàn thành ngay.",
        "ai_prompt": "Tôi muốn chủ động cầm lái lại công việc và cuộc sống trong 90 ngày tới cho mục tiêu [Mục tiêu]. Hãy đóng vai Cơ Trưởng chiến lược lập giúp tôi bản kế hoạch hành động tuần gọn gàng nhất.",
        "right_visual": "Heroic smiling Vietnamese captain age 50 steering a sleek glowing golden sailboat forward across sparkling emerald waters toward a radiant sunrise horizon",
        "left_visual": "Helpless tired person drifting aimlessly inside a small gray wooden rowboat without oars on a foggy dark slate sea",
        "svg_icon": "compass",
    },
    {
        "index": 4,
        "pillar": "Định Nghĩa Lại Thất Bại",
        "title": "Xem Thất Bại Là Học Phí Vàng vs. Tự Dán Nhãn Bất Tài",
        "right_label": "ĐÂY ĐO ĐỜI • TƯ DUY TRƯỞNG THÀNH",
        "right_quote": "Tôi không bao giờ thất bại — hoặc tôi thắng rực rỡ, hoặc tôi thu về bài học đắt giá để lần sau thắng lớn hơn!",
        "right_traits": [
            "Mổ xẻ nguyên nhân khách quan thay vì tự dằn vặt bản thân",
            "Rút ra ngay 1 quy tắc vàng và đứng dậy thử lại nhanh gấp đôi",
            "Coi mỗi vết xước là huy chương tôi luyện bản lĩnh thép",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • TỰ DÁN NHÃN THUA CUỘC",
        "left_quote": "Thấy chưa, tôi đã bảo tôi không có duyên làm việc này mà — bỏ cuộc cho nhẹ đầu!",
        "left_traits": [
            "Vấp ngã một lần liền kết luận mình kém cỏi và đóng cửa ước mơ",
            "Sợ sai, sợ mất mặt nên không dám bắt đầu điều gì mới mẻ",
            "Để ký ức thất bại cũ giam cầm tương lai suốt nhiều năm",
        ],
        "summary_lines": [
            "Thất bại chỉ là một trạm thu phí trên đường cao tốc thành công, tuyệt đối không phải là ngõ cụt.",
            "Bạn chỉ thật sự thua khi tự tay ký vào bản án bỏ cuộc — còn đứng dậy đo lại cách làm là còn chiến thắng!",
        ],
        "coach_insight": "Thất bại chỉ là một trạm thu phí trên đường cao tốc thành công, tuyệt đối không phải là ngõ cụt. Bạn chỉ thật sự thua khi tự tay ký vào bản án bỏ cuộc — còn đứng dậy đo lại cách làm là còn chiến thắng!",
        "vrace_action": "Nhớ lại 1 lần vấp ngã cũ và viết ra 2 bài học quý giá nhất nó đã giúp bạn khôn ngoan hơn hôm nay.",
        "ai_prompt": "Tôi vừa chưa đạt kết quả như mong muốn trong việc [Mô tả]. Hãy giúp tôi phân tích 3 bài học cốt lõi từ trải nghiệm này và đề xuất 1 bước thử lại thông minh hơn trong tuần tới.",
        "right_visual": "Determined smiling Vietnamese man age 48 stepping upward on glowing golden stepping stones forged from cracked rocks toward a bright sunlit summit",
        "left_visual": "Defeated person sitting slumped beside a small fallen gray brick wall in a dim foggy alley, hanging head in despair",
        "svg_icon": "flame",
    },
    {
        "index": 5,
        "pillar": "Chủ Quyền Thời Gian",
        "title": "Tự Thiết Kế Lịch Sống 5h30 vs. Chạy Theo Việc Gấp Người Khác",
        "right_label": "ĐÂY ĐO ĐỜI • LÀM CHỦ ĐỒNG HỒ",
        "right_quote": "Tôi chủ động dành 2 giờ vàng đầu ngày cho sức khỏe, trí tuệ và mục tiêu lớn trước khi mở cửa cho thế giới!",
        "right_traits": [
            "5h30 sáng xỏ giày chạy Vrace làm chủ năng lượng cả ngày dài",
            "Làm xong việc quan trọng nhất trước khi bị cuốn vào tin nhắn gấp",
            "Nói 'không' nhẹ nhàng với những cuộc hẹn ngốn thời gian vô bổ",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • CHỮA CHÁY CẢ NGÀY",
        "left_quote": "Mở mắt ra là ngập tin nhắn, chạy hết việc người này nhờ tới việc người kia gọi — hết ngày chẳng xong việc mình!",
        "left_traits": [
            "Vừa thức dậy đã lướt điện thoại để tin tức bên ngoài cướp mất buổi sáng",
            "Luôn bận rộn túi bụi nhưng cuối tháng không thấy bước tiến rõ rệt",
            "Để thông báo mạng xã hội cắt nát sự tập trung thành từng mảnh vụn",
        ],
        "summary_lines": [
            "Nếu bạn không tự thiết kế lịch trình cho cuộc đời mình, cả thế giới sẽ sẵn sàng điền đầy nó bằng việc của họ.",
            "Làm chủ 60 phút đầu ngày lúc 5h30 là bạn đã nắm quyền làm chủ trọn vẹn 24 giờ quý giá!",
        ],
        "coach_insight": "Nếu bạn không tự thiết kế lịch trình cho cuộc đời mình, cả thế giới sẽ sẵn sàng điền đầy nó bằng việc của họ. Làm chủ 60 phút đầu ngày lúc 5h30 là bạn đã nắm quyền làm chủ trọn vẹn 24 giờ quý giá!",
        "vrace_action": "Tắt thông báo mạng xã hội trong 60 phút đầu sáng mai; hoàn thành 3km Vrace trước khi mở tin nhắn công việc.",
        "ai_prompt": "Lịch làm việc của tôi hay bị cắt vụn bởi các việc phát sinh. Hãy giúp tôi thiết kế khung thời gian biểu 1 ngày chuẩn KTCSxAI bắt đầu từ 5h30 sáng để bảo vệ 2 giờ làm việc sâu hiệu quả nhất.",
        "right_visual": "Energetic smiling Vietnamese runner age 46 lacing bright shoes at 5:30 AM golden sunrise beside a clean luminous golden clock and calm sunlit desk",
        "left_visual": "Frantic exhausted worker tangled in ringing dark gray alarm clocks, swirling notification bubbles and flying papers in a dim cluttered office",
        "svg_icon": "target",
    },
    {
        "index": 6,
        "pillar": "Chủ Quyền Cảm Xúc",
        "title": "Làm Nhiệt Kế Tạo Khí Chất vs. Làm Nhiệt Biểu Theo Ngoại Cảnh",
        "right_label": "ĐÂY ĐO ĐỜI • LÀM CHỦ NĂNG LƯỢNG",
        "right_quote": "Tôi là chiếc nhiệt kế mang ánh nắng ấm áp vào căn phòng — không để cơn bực của ai kéo năng lượng tôi xuống!",
        "right_traits": [
            "Giữ nụ cười và nhịp thở êm khi xung quanh đang ồn ào căng thẳng",
            "Chủ động chọn trạng thái biết ơn và bình an ngay giữa áp lực",
            "Lan tỏa năng lượng tử tế khiến không khí gia đình, đội nhóm dịu lại",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • LÂY NHIỄM TIÊU CỰC",
        "left_quote": "Sáng ra gặp ông kẹt xe cáu gắt, vào cơ quan thấy đồng nghiệp nhăn nhó — thế là tôi bực bội suốt cả ngày!",
        "left_traits": [
            "Chỉ cần 1 câu nói khó nghe của người lạ là hỏng cả ngày vui",
            "Dễ bị kéo vào vòng xoáy than vãn, giận dữ của đám đông xung quanh",
            "Phản ứng như con lắc vô thức trước mọi tác động nhỏ từ môi trường",
        ],
        "summary_lines": [
            "Nhiệt biểu chỉ biết lên xuống thụ động theo thời tiết; nhiệt kế tự đặt mức ấm áp và thay đổi cả căn phòng.",
            "Bản lĩnh đỉnh cao của tuổi trung niên là giữ được trái tim ấm và cái đầu lạnh giữa mọi ồn ào cuộc đời.",
        ],
        "coach_insight": "Nhiệt biểu chỉ biết lên xuống thụ động theo thời tiết; nhiệt kế tự đặt mức ấm áp và thay đổi cả căn phòng. Bản lĩnh đỉnh cao của tuổi trung niên là giữ được trái tim ấm và cái đầu lạnh giữa mọi ồn ào cuộc đời.",
        "vrace_action": "Hôm nay, khi bước vào phòng làm việc hoặc về đến nhà, chủ động là người đầu tiên nở nụ cười và gửi lời chào ấm áp.",
        "ai_prompt": "Môi trường xung quanh tôi đôi khi hay có người than vãn, tiêu cực. Hãy gợi ý 3 mẹo tâm lý nhanh trong 30 giây giúp tôi giữ vững 'lá chắn năng lượng bình an' mà vẫn giữ hòa khí.",
        "right_visual": "Radiant calm Vietnamese adult age 50 walking serenely through a bustling room radiating a warm golden sunlit aura that brings peaceful smiles to people around",
        "left_visual": "Frazzled gray-toned person absorbing dark swirling storm clouds from grumpy shadowy commuters on a gloomy rainy street",
        "svg_icon": "sun",
    },
    {
        "index": 7,
        "pillar": "Thước Đo Thành Công Riêng",
        "title": "Đo Bằng Bình An & Tự Chủ vs. Chạy Đua Khoe Mẽ & So Bì",
        "right_label": "ĐÂY ĐO ĐỜI • HẠNH PHÚC ĐÍCH THỰC",
        "right_quote": "Thước đo giàu có của tôi là: Thân khỏe mạnh, Tâm bình an, Gia đình ấm êm và Trí tuệ tự do!",
        "right_traits": [
            "Định nghĩa rõ phiên bản cuộc sống hạnh phúc dành riêng cho mình",
            "Chúc mừng thành công của người khác với trái tim rộng mở",
            "Tận hưởng niềm vui sâu sắc: bữa cơm ấm, bước chạy sáng, giấc ngủ ngon",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • CUỘC ĐUA KHÔNG ĐÍCH",
        "left_quote": "Bạn bè đổi xe sang, mua nhà mới hết rồi — nhìn lại mình thấy áp lực, ghen tỵ và lúc nào cũng thấy thiếu!",
        "left_traits": [
            "Lấy điểm sáng trên mạng xã hội của người khác làm thước đo cho mình",
            "Chạy đua theo những mục tiêu không thật sự mang lại hạnh phúc",
            "Càng cố chứng tỏ với thiên hạ lại càng thấy bên trong trống rỗng",
        ],
        "summary_lines": [
            "So sánh là kẻ cắp tàn nhẫn nhất đánh cắp mọi niềm vui đang nằm ngay trong tay bạn.",
            "Đời người rực rỡ nhất khi bạn tự viết ra định nghĩa thành công của riêng mình và sống trọn vẹn với nó!",
        ],
        "coach_insight": "So sánh là kẻ cắp tàn nhẫn nhất đánh cắp mọi niềm vui đang nằm ngay trong tay bạn. Đời người rực rỡ nhất khi bạn tự viết ra định nghĩa thành công của riêng mình và sống trọn vẹn với nó!",
        "vrace_action": "Tối nay viết ra 3 điều bình dị khiến bạn thấy mình đang giàu có hơn rất nhiều người trên thế giới này.",
        "ai_prompt": "Hãy giúp tôi thiết kế 'Bảng Thước Đo Hạnh Phúc Riêng' gồm 4 chỉ số thực chất (Sức khỏe – Gia đình – Tài chính tự chủ – Niềm vui cống hiến) phù hợp với người Việt tuổi 45+.",
        "right_visual": "Peaceful happy Vietnamese couple aged 52 enjoying warm morning tea on a sunlit garden porch with blooming flowers and a glowing golden heart trophy",
        "left_visual": "Exhausted person running breathlessly on a gray treadmill chasing floating holographic luxury symbols in a dim cold room",
        "svg_icon": "trophy",
    },
    {
        "index": 8,
        "pillar": "Chuyển Hóa Nghịch Cảnh",
        "title": "Biến Đá Ngáng Đường Thành Bệ Phóng vs. Chờ Hoàn Cảnh Đổi Thay",
        "right_label": "ĐÂY ĐO ĐỜI • BIẾN RÁC THÀNH HOA",
        "right_quote": "Đời ném cho tôi những tảng đá gồ ghề — tôi bình thản xếp chúng thành bậc thang bước lên đỉnh cao mới!",
        "right_traits": [
            "Đặt câu hỏi mở đường: 'Trong khó khăn này ẩn chứa cơ hội nào?'",
            "Tận dụng nghịch cảnh để rèn kỹ năng mới và cắt bỏ thói quen cũ",
            "Hành động ngay từ những nguồn lực nhỏ nhất đang có trong tay",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • ĐỨNG YÊN THAN KHỔ",
        "left_quote": "Bao giờ kinh tế khá hơn, bao giờ hết khó khăn thì tôi mới bắt đầu tính chuyện thay đổi...",
        "left_traits": [
            "Ngồi chờ điều kiện hoàn hảo xuất hiện trong khi năm tháng trôi qua",
            "Phóng đại trở ngại thành bức tường không thể vượt qua",
            "Dùng hoàn cảnh khó khăn làm tấm khiên bao biện cho sự đứng yên",
        ],
        "summary_lines": [
            "Cùng một cơn bão: kẻ yếu tìm chỗ trốn rồi than trời, đại bàng dang cánh mượn sức gió bay vọt lên trên mây.",
            "Không có nghịch cảnh nào đủ sức cản bước người biết biến khó khăn thành bệ phóng trưởng thành!",
        ],
        "coach_insight": "Cùng một cơn bão: kẻ yếu tìm chỗ trốn rồi than trời, đại bàng dang cánh mượn sức gió bay vọt lên trên mây. Không có nghịch cảnh nào đủ sức cản bước người biết biến khó khăn thành bệ phóng trưởng thành!",
        "vrace_action": "Chọn 1 khó khăn lớn nhất hiện tại và viết ngay 1 hành động nhỏ mất 15 phút bạn có thể làm hôm nay để xoay chuyển nó.",
        "ai_prompt": "Tôi đang đối mặt với thách thức [Mô tả thách thức]. Hãy đóng vai cố vấn bản lĩnh giúp tôi tìm ra 3 cơ hội ẩn bên trong thách thức này và 1 bước đi đột phá trong 48 giờ tới.",
        "right_visual": "Inspiring Vietnamese woman age 48 smiling confidently as she builds a sunlit golden bridge across a rocky gap into a lush blooming valley",
        "left_visual": "Discouraged man sitting passively on a cold gray rock staring blankly at a closed foggy path under overcast skies",
        "svg_icon": "shield",
    },
    {
        "index": 9,
        "pillar": "Tự Chủ Tài Chính & Tự Do",
        "title": "Tự Đo Dòng Tiền & Sống Đủ Đầy vs. Để Hóa Đơn Dẫn Dắt Đời Mình",
        "right_label": "ĐÂY ĐO ĐỜI • LÀM CHỦ ĐỒNG TIỀN",
        "right_quote": "Tiền là người đầy tớ trung thành phục vụ tự do của tôi — tôi biết rõ từng dòng thu, chi và quỹ an toàn!",
        "right_traits": [
            "Ghi chép minh bạch, tách riêng quỹ sinh hoạt, dự phòng và đầu tư",
            "Chi tiêu có chủ đích cho sức khỏe, tri thức và trải nghiệm chất lượng",
            "Xây nguồn thu tự chủ nhờ kinh nghiệm nghề kết hợp đòn bẩy xAI",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • CHẠY THEO HÓA ĐƠN",
        "left_quote": "Tiền vào rồi đi đâu hết chẳng rõ, cuối tháng nhìn hóa đơn là đau đầu mất ngủ triền miên!",
        "left_traits": [
            "Chi tiêu theo cảm xúc để giải tỏa căng thẳng rồi lại hối tiếc",
            "Không có quỹ dự phòng nên luôn bất an trước mọi biến cố bất ngờ",
            "Phải chấp nhận công việc mệt mỏi chỉ vì nỗi lo cơm áo đè nặng",
        ],
        "summary_lines": [
            "Tự do tài chính không bắt đầu từ con số hàng chục tỷ, mà bắt đầu từ ngày bạn làm chủ hoàn toàn dòng tiền của mình.",
            "Khi bạn kiểm soát được đồng tiền thay vì để nỗi lo tiền bạc kiểm soát bạn, khí chất sống tự nhiên ung dung!",
        ],
        "coach_insight": "Tự do tài chính không bắt đầu từ con số hàng chục tỷ, mà bắt đầu từ ngày bạn làm chủ hoàn toàn dòng tiền của mình. Khi bạn kiểm soát được đồng tiền thay vì để nỗi lo tiền bạc kiểm soát bạn, khí chất sống tự nhiên ung dung!",
        "vrace_action": "Dành 10 phút tối nay rà soát 3 khoản chi không cần thiết trong tháng để chuyển thẳng sang Quỹ Tự Chủ của bạn.",
        "ai_prompt": "Thu nhập gia đình tôi khoảng [Số tiền]/tháng. Hãy giúp tôi lập bảng phân bổ 4 quỹ đơn giản, dễ áp dụng nhất (Thiết yếu – Dự phòng y tế – Đầu tư trí tuệ – Tận hưởng) cho tuổi 40–55.",
        "right_visual": "Calm confident Vietnamese couple aged 50 reviewing a clean glowing golden financial chart beside three luminous glass jars of thriving golden sprouts in warm sunlight",
        "left_visual": "Worried middle-aged person sitting at a dim gray desk buried under swirling paper bills and an empty shadow wallet",
        "svg_icon": "vault",
    },
    {
        "index": 10,
        "pillar": "Chủ Quyền Sức Khỏe & Tuổi Tác",
        "title": "Tự Đo Sinh Lực Bằng Kỷ Luật vs. Để Con Số Tuổi Giới Hạn Mình",
        "right_label": "ĐÂY ĐO ĐỜI • TRẺ HÓA TỪ KỶ LUẬT",
        "right_quote": "Giấy khai sinh chỉ ghi năm sinh — còn sức bền, thần thái và sự trẻ trung là do chính tôi tự tạo mỗi sáng!",
        "right_traits": [
            "Duy trì bước chạy 5h30 Vrace giúp tim khỏe, khớp dẻo, tinh thần sáng",
            "Ăn sạch, ngủ sâu trước 22h30 và chủ động kiểm tra sức khỏe định kỳ",
            "Sống năng động, rạng rỡ khiến ai gặp cũng thấy tràn đầy sức sống",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • ĐẦU HÀNG TUỔI TÁC",
        "left_quote": "Ngoài 45 rồi, già rồi, đau mỏi mất ngủ là chuyện tất nhiên — sức đâu nữa mà tập với chạy!",
        "left_traits": [
            "Dùng lý do tuổi tác để ngừng vận động và buông xuôi vóc dáng",
            "Thức khuya lướt điện thoại rồi sáng dậy uể oải, nặng nề",
            "Phó mặc sức khỏe cho thuốc men thay vì thay đổi lối sống gốc rễ",
        ],
        "summary_lines": [
            "Tuổi tác chỉ là con số trên giấy tờ; chính thói quen sáng nay mới quyết định bạn 50 tuổi hay 30 tuổi về sinh lực.",
            "Đừng để con số tuổi đo giới hạn cuộc đời bạn — hãy để từng bước chạy 5h30 viết lại thanh xuân rực rỡ!",
        ],
        "coach_insight": "Tuổi tác chỉ là con số trên giấy tờ; chính thói quen sáng nay mới quyết định bạn 50 tuổi hay 30 tuổi về sinh lực. Đừng để con số tuổi đo giới hạn cuộc đời bạn — hãy để từng bước chạy 5h30 viết lại thanh xuân rực rỡ!",
        "vrace_action": "Chuẩn bị sẵn giày và trang phục chạy bộ tối nay; sáng mai 5h30 hoàn thành ít nhất 3km và chia sẻ nụ cười lên nhóm!",
        "ai_prompt": "Tôi [Tuổi] tuổi, muốn xây dựng thói quen chạy bộ/đi bộ nhanh 30 phút buổi sáng an toàn cho xương khớp và tăng sinh lực. Hãy lập lịch tập nhẹ nhàng tăng dần trong 21 ngày.",
        "right_visual": "Vibrant glowing Vietnamese man and woman aged 52 jogging joyfully together along a golden sunrise lakeside avenue, radiating youthful vitality and crisp morning light",
        "left_visual": "Sluggish fatigued middle-aged person slumped on a dull gray couch staring at a ticking calendar and medicine bottles in dim overcast gloom",
        "svg_icon": "heart",
    },
    {
        "index": 11,
        "pillar": "Làm Chủ Công Nghệ xAI",
        "title": "Dùng AI Nhân Bản Trí Tuệ vs. Để Thuật Toán & Tin Rác Dẫn Mũi",
        "right_label": "ĐÂY ĐO ĐỜI • LÀM CHỦ xAI",
        "right_quote": "Tôi cầm cương trợ lý AI để nhân bản kinh nghiệm sống của mình — tuyệt đối không làm nô lệ cho màn hình!",
        "right_traits": [
            "Dùng AI gõ tiếng Việt giúp soạn thảo, phân tích, sáng tạo nhanh gấp 5 lần",
            "Chủ động chọn lọc thông tin sạch, kiểm chứng tin giả bằng tư duy độc lập",
            "Đóng máy đúng giờ để dành thời gian thật cho gia đình và thiên nhiên",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • BỊ THUẬT TOÁN DẪN MŨI",
        "left_quote": "Vào xem điện thoại có 5 phút mà bị cuốn mất 2 tiếng toàn tin giật gân, drama — đầu óc quay cuồng!",
        "left_traits": [
            "Bị thuật toán mạng xã hội dẫn dắt cảm xúc giận dữ, lo âu mỗi tối",
            "Sợ hãi công nghệ AI mới vì nghĩ tuổi trung niên không học nổi",
            "Tiêu thụ thụ động hàng trăm video rác mà không tạo ra giá trị gì",
        ],
        "summary_lines": [
            "Công nghệ là con dao hai lưỡi: người bị động bị thuật toán hút cạn thời gian, người làm chủ dùng AI mở rộng tự do.",
            "Cầm cương xAI bằng trái tim tử tế và kinh nghiệm 20 năm — bạn chính là phiên bản không thể thay thế!",
        ],
        "coach_insight": "Công nghệ là con dao hai lưỡi: người bị động bị thuật toán hút cạn thời gian, người làm chủ dùng AI mở rộng tự do. Cầm cương xAI bằng trái tim tử tế và kinh nghiệm 20 năm — bạn chính là phiên bản không thể thay thế!",
        "vrace_action": "Hôm nay, hủy theo dõi 5 trang tin tiêu cực trên mạng xã hội và dành 10 phút nhờ AI hỗ trợ 1 việc thực tế ở cơ quan.",
        "ai_prompt": "Tôi làm trong lĩnh vực [Ngành nghề]. Hãy chỉ cho tôi 3 cách đơn giản nhất để tôi dùng AI tiết kiệm 1 giờ mỗi ngày mà không cần biết kỹ thuật phức tạp.",
        "right_visual": "Empowered smiling Vietnamese adult age 50 in a warm sunlit modern study gracefully directing a luminous golden AI holographic assistant while keeping a peaceful balanced desk",
        "left_visual": "Hypnotized tired adult trapped inside a dark gray web of glowing phone screens and swirling noisy social media feeds in cold blue shadows",
        "svg_icon": "cpu",
    },
    {
        "index": 12,
        "pillar": "Khí Chất Đây Đo Đời",
        "title": "Hiên Ngang Kiến Tạo Di Sản vs. Sống Mờ Nhạt Chờ Hết Ngày",
        "right_label": "ĐÂY ĐO ĐỜI • NHẠC TRƯỞNG CUỘC ĐỜI",
        "right_quote": "Cuộc đời là bản giao hưởng tuyệt đẹp do chính tay tôi cầm đũa chỉ huy — Đây Đo Đời, Đếch Để Đời Đo!",
        "right_traits": [
            "Sống rõ ràng sứ mệnh: Khỏe Thân – An Tâm – Sáng Trí – Giúp Đời",
            "Truyền cảm hứng sống tự chủ cho con cháu, đồng đội và cộng đồng",
            "Mỗi ngày trôi qua đều rực rỡ, đáng sống và để lại dấu ấn tử tế",
        ],
        "left_label": "ĐỂ ĐỜI ĐO • ĐẾM NGÀY TRÔI QUA",
        "left_quote": "Sống tàng tàng cho hết ngày, chờ tới cuối tuần rồi chờ tới tuổi hưu — đời có sao chịu vậy...",
        "left_traits": [
            "Chôn vùi khát vọng lớn dưới lớp bụi của sự an phận và sợ hãi",
            "Sống lặp đi lặp lại 1 năm duy nhất suốt 20 lần rồi gọi là cả đời",
            "Ngậm ngùi nuối tiếc về sau vì chưa từng dám sống thật rực rỡ",
        ],
        "summary_lines": [
            "Đời chỉ ngắn khi ta sống thụ động để hoàn cảnh đo mình; đời sẽ vĩ đại từ khoảnh khắc ta đứng thẳng cầm thước đo đời!",
            "Hãy bước vào mỗi buổi sáng với khí chất rạng ngời của người KTCS xAI: Tự Chủ – Tử Tế – Kiến Tạo Di Sản!",
        ],
        "coach_insight": "Đời chỉ ngắn khi ta sống thụ động để hoàn cảnh đo mình; đời sẽ vĩ đại từ khoảnh khắc ta đứng thẳng cầm thước đo đời! Hãy bước vào mỗi buổi sáng với khí chất rạng ngời của người KTCS xAI: Tự Chủ – Tử Tế – Kiến Tạo Di Sản!",
        "vrace_action": "Chia sẻ câu tuyên ngôn 'Đây Đo Đời, Đếch Để Đời Đo!' kèm 1 cam kết hành động cụ thể của bạn vào nhóm Zalo ngay hôm nay!",
        "ai_prompt": "Hãy giúp tôi viết một Bản Tuyên Ngôn Sống Tự Chủ ngắn gọn 5 dòng theo tinh thần 'Đây Đo Đời, Đếch Để Đời Đo' dành riêng cho tôi (tuổi [Tuổi], nghề [Nghề]) để tôi đọc mỗi sáng 5h30.",
        "right_visual": "Triumphant radiant Vietnamese leader age 52 standing proudly on a sunlit golden mountain peak conducting a soaring eagle and glowing golden sunrise over a vast emerald landscape",
        "left_visual": "Hunched weary silhouette sitting alone on a gray bench watching faded autumn leaves drift past in a dim monotonous fog",
        "svg_icon": "eagle",
    },
]

DECK = {
    "title": "Đây Đo Đời Đếch Để Đời Đo — Tự Làm Chủ Mọi Gán Nghĩa & Vận Mệnh Kỷ Nguyên xAI",
    "subtitle": "12 Tương Phản Đánh Thức Khí Chất Tự Chủ • Làm Chủ Gán Nghĩa • Làm Chủ Cảm Xúc, Thời Gian & Trí Tuệ xAI",
    "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Kiến Tạo Cuộc Sống xAI",
    "split_axis": "horizontal",
    "items": DAY_DO_DOI_12_ITEMS,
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
    (TRAINERS_ROOT / "CHAY_KTCS_DAY_DO_DOI_DECH_DE_DOI_DO.bat").write_text(bat_content, encoding="utf-8")


def main() -> None:
    out_html = build_lecture_bundle(DECK, OUT_DIR, flow_style="above_below_line")
    write_launcher_bats()
    _register_in_catalog(OUT_DIR.name, DECK)
    try:
        sync_all_versions_archive()
        print("[Archive] Synced 00_KHO_TAT_CA_PHIEN_BAN_BAI_GIANG", flush=True)
    except Exception as exc:
        print(f"[Archive] Warning: {exc}", flush=True)
    print(f"BUILT HTML: {out_html}", flush=True)


if __name__ == "__main__":
    main()

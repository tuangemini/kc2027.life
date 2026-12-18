# -*- coding: utf-8 -*-
"""
build_action_v2_lecture.py
Biên soạn, render 12 tranh tương phản chia Trên/Dưới (above_below_line, 16:9)
qua Google Flow CDP đa cổng và xuất bản bài giảng HTML chuẩn sân khấu sạch mới nhất:
"12 Tương Phản Hành Động Ngay vs. Trì Hoãn — Đánh Thức Sức Mạnh Thực Thi Kỷ Nguyên xAI"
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
OUT_DIR = TRAINERS_ROOT / "KTCSxAI_12_Tuong_Phan_Hanh_Dong_Va_Tri_Hoan_Moi"
IMG_DIR = OUT_DIR / "02_Anh_Tuong_Phan_Flow"
IMG_DIR.mkdir(parents=True, exist_ok=True)

ACTION_VS_PROCRASTINATION_12_ITEMS = [
    {
        "index": 1,
        "pillar": "Quy Tắc 5 Giây Khởi Động",
        "title": "Đếm Ngược 5-4-3-2-1 Làm Ngay vs. Nằm Lì Chờ Có Hứng",
        "right_label": "TRÊN DÒNG KẺ • KHỞI ĐỘNG 5 GIÂY",
        "right_quote": "Cảm hứng không tự đến trước — chính khoảnh khắc tôi bật dậy làm ngay trong 5 giây tạo ra cảm hứng!",
        "right_traits": [
            "Đếm ngược 5-4-3-2-1 rồi đứng dậy hành động trước khi não kịp viện cớ",
            "5h15 tắt chuông báo thức một lần duy nhất, xỏ giày chạy Vrace ngay",
            "Chuyển từ trạng thái do dự sang đà tiến tới chỉ trong vài giây",
        ],
        "left_label": "DƯỚI DÒNG KẺ • CHỜ ĐỢI CẢM HỨNG",
        "left_quote": "Hôm nay hơi mệt, bấm ngủ thêm 10 phút nữa rồi đợi lúc nào có hứng làm luôn thể!",
        "left_traits": [
            "Bấm nút báo lại 3–4 lần khiến buổi sáng bắt đầu bằng cảm giác thua cuộc",
            "Tranh luận trong đầu với sự lười biếng rồi cuối cùng chọn lướt điện thoại",
            "Chờ có cảm hứng suốt nhiều tuần trong khi công việc vẫn dậm chân tại chỗ",
        ],
        "summary_lines": [
            "Bộ não chỉ mất đúng 5 giây để bịa ra trăm lý do kéo bạn ở lại vùng an toàn.",
            "Hành động tạo ra động lực chứ không phải ngược lại — cứ bước bước đầu tiên, năng lượng sẽ ùa về!",
        ],
        "coach_insight": "Bộ não chỉ mất đúng 5 giây để bịa ra trăm lý do kéo bạn ở lại vùng an toàn. Hành động tạo ra động lực chứ không phải ngược lại — cứ bước bước đầu tiên, năng lượng sẽ ùa về!",
        "vrace_action": "Ngay sau khi đọc trang này, đếm 5-4-3-2-1 và bắt tay làm ngay 1 việc bạn đã trì hoãn từ sáng trong đúng 5 phút!",
        "ai_prompt": "Tôi đang rất ngại bắt đầu việc [Tên việc]. Hãy đóng vai huấn luyện viên kỷ luật giúp tôi viết ra đúng 1 bước mở đầu siêu nhỏ chỉ mất 2 phút để tôi khởi động ngay lập tức.",
        "right_visual": "Energetic smiling Vietnamese adult age 46 springing into action at golden sunrise, lacing bright running shoes with radiant upward golden motion streaks and clear sky",
        "left_visual": "Sluggish middle-aged person buried under heavy gray blankets hitting a dark snooze button while shadowy storm clouds and wasted hours swirl overhead",
        "svg_icon": "rocket",
    },
    {
        "index": 2,
        "pillar": "Hoàn Thành Hơn Hoàn Hảo",
        "title": "Làm Xong Phiên Bản 1 Rồi Sửa vs. Chờ Hoàn Hảo Rồi Bỏ Xó",
        "right_label": "TRÊN DÒNG KẺ • HOÀN THÀNH TRƯỚC",
        "right_quote": "Một bản nháp hoàn thành hôm nay giá trị gấp ngàn lần một siêu phẩm hoàn hảo chỉ nằm trong suy nghĩ!",
        "right_traits": [
            "Cho phép bản thân làm phiên bản 1 gọn ghẽ ở mức 80% ngay hôm nay",
            "Xuất bản, nhận phản hồi thực tế rồi nâng cấp nhanh từng chút một",
            "Càng làm nhiều càng lên tay, biến tốc độ thành lợi thế vượt trội",
        ],
        "left_label": "DƯỚI DÒNG KẺ • CẦU TOÀN TÊ LIỆT",
        "left_quote": "Để tôi nghiên cứu thêm vài tuần nữa, chuẩn bị thật hoàn hảo không tì vết rồi mới bắt đầu!",
        "left_traits": [
            "Chỉnh đi chỉnh lại một chi tiết nhỏ hàng giờ mà không dám gửi đi",
            "Ẩn nấp sau vỏ bọc cầu toàn vì sâu bên trong sợ bị người khác chê cười",
            "Ôm hàng chục ý tưởng tuyệt vời nhưng cuối năm chẳng có sản phẩm nào",
        ],
        "summary_lines": [
            "Chủ nghĩa cầu toàn là bộ áo giáp lịch sự nhất của nỗi sợ hãi và sự trì hoãn.",
            "Bạn không thể lái một chiếc xe đang đứng yên — cứ cho xe lăn bánh phiên bản 1, rồi vừa đi vừa chỉnh lái!",
        ],
        "coach_insight": "Chủ nghĩa cầu toàn là bộ áo giáp lịch sự nhất của nỗi sợ hãi và sự trì hoãn. Bạn không thể lái một chiếc xe đang đứng yên — cứ cho xe lăn bánh phiên bản 1, rồi vừa đi vừa chỉnh lái!",
        "vrace_action": "Chọn 1 báo cáo, bài viết hoặc kế hoạch đang dang dở và hoàn thành phiên bản 1 gửi đi trước 17h00 hôm nay.",
        "ai_prompt": "Tôi hay bị cầu toàn khi làm [Tên việc] nên mãi chưa xong. Hãy giúp tôi tạo bản nháp khung phiên bản 1 đơn giản nhất trong 5 gạch đầu dòng để tôi hoàn thiện trong 15 phút.",
        "right_visual": "Confident smiling Vietnamese professional age 48 placing a glowing golden puzzle piece onto a bright finished canvas in a sunlit studio, radiant sparkles of completion",
        "left_visual": "Anxious person frozen at a dim gray desk surrounded by crumpled paper drafts and tangled blueprints under a heavy gray cloud, unable to finish",
        "svg_icon": "trophy",
    },
    {
        "index": 3,
        "pillar": "Ăn Con Ếch Buổi Sáng",
        "title": "Xử Lý Việc Khó Nhất Đầu Ngày vs. Trốn Vào Việc Lặt Vặt",
        "right_label": "TRÊN DÒNG KẺ • VIỆC LỚN TRƯỚC TIÊN",
        "right_quote": "Giải quyết xong 1 việc quan trọng nhất trước 10h sáng — cả phần còn lại của ngày nhẹ tênh như bay!",
        "right_traits": [
            "Chọn duy nhất 1 việc tạo đột phá lớn nhất mỗi tối hôm trước",
            "Dành khung giờ sáng minh mẫn nhất làm thẳng việc khó không né tránh",
            "Tận hưởng cảm giác tự hào và làm chủ suốt cả ngày dài",
        ],
        "left_label": "DƯỚI DÒNG KẺ • BẬN RỘN GIẢ TẠO",
        "left_quote": "Để tôi dọn bàn, đọc hết tin nhắn Zalo, trả lời vài email nhỏ cho gọn rồi mới làm việc chính...",
        "left_traits": [
            "Cả ngày tất bật làm hàng chục việc vặt nhưng việc cốt lõi vẫn nằm nguyên",
            "Lấy sự bận rộn làm cái cớ để trốn tránh nhiệm vụ khó và quan trọng",
            "Cuối ngày mệt nhoài mà vẫn canh cánh nỗi lo việc lớn chưa đụng tới",
        ],
        "summary_lines": [
            "Trì hoãn tinh vi nhất không phải là ngồi chơi, mà là bận rộn làm những việc nhỏ để né tránh việc lớn.",
            "Xử lý gọn 1 'con ếch' quan trọng nhất đầu buổi sáng sẽ giải phóng 80% áp lực trong đầu bạn!",
        ],
        "coach_insight": "Trì hoãn tinh vi nhất không phải là ngồi chơi, mà là bận rộn làm những việc nhỏ để né tránh việc lớn. Xử lý gọn 1 'con ếch' quan trọng nhất đầu buổi sáng sẽ giải phóng 80% áp lực trong đầu bạn!",
        "vrace_action": "Tối nay viết ra giấy đúng 1 việc quan trọng nhất sáng mai phải làm xong trước khi mở mạng xã hội.",
        "ai_prompt": "Danh sách việc ngày mai của tôi gồm: [Liệt kê 5-7 việc]. Hãy giúp tôi chọn ra duy nhất 1 việc quan trọng nhất (con ếch đầu ngày) và chia nó thành 3 bước xử lý gọn trong 45 phút sáng.",
        "right_visual": "Triumphant Vietnamese leader age 50 smiling brightly at a sunlit mountain peak after conquering the biggest golden boulder first, clear emerald valley glowing below",
        "left_visual": "Exhausted worker juggling dozens of tiny trivial gray pebbles at a dim cluttered desk while a giant dark shadow mountain looms untouched behind",
        "svg_icon": "target",
    },
    {
        "index": 4,
        "pillar": "Chia Nhỏ Vi Mô 10 Phút",
        "title": "Xé Nhỏ Thành Bước 10 Phút vs. Nhìn Núi Lớn Rồi Ngộp Thở",
        "right_label": "TRÊN DÒNG KẺ • BƯỚC NHỎ DỄ LÀM",
        "right_quote": "Việc lớn tới đâu cũng chỉ gồm những bước 10 phút — tôi chỉ cần làm trọn vẹn 10 phút đầu tiên ngay bây giờ!",
        "right_traits": [
            "Bẻ nhỏ dự án lớn thành từng chặng 10–15 phút rõ ràng, dễ nuốt",
            "Bấm đồng hồ 10 phút tập trung sâu để đánh bại sức ỳ ban đầu",
            "Tạo chuỗi chiến thắng nhỏ liên tiếp khiến não bộ thích thú muốn làm tiếp",
        ],
        "left_label": "DƯỚI DÒNG KẺ • CHOÁNG NGỢP BỎ CUỘC",
        "left_quote": "Dự án này khổng lồ quá, nhìn vào đã thấy hoa mắt không biết bắt đầu từ đâu — thôi để mai tính!",
        "left_traits": [
            "Ôm nguyên khối việc khổng lồ trong đầu làm hệ thần kinh tê liệt",
            "Không biết bước đầu tiên cụ thể là gì nên đành trì hoãn vô thời hạn",
            "Càng để lâu ngọn núi áp lực càng phình to gấp bội",
        ],
        "summary_lines": [
            "Bạn trì hoãn không phải vì lười, mà vì bộ não đang thấy nhiệm vụ quá lớn và mơ hồ.",
            "Hãy làm bước đầu tiên nhỏ đến mức bạn thấy buồn cười nếu không làm — đà hành động sẽ tự lo phần còn lại!",
        ],
        "coach_insight": "Bạn trì hoãn không phải vì lười, mà vì bộ não đang thấy nhiệm vụ quá lớn và mơ hồ. Hãy làm bước đầu tiên nhỏ đến mức bạn thấy buồn cười nếu không làm — đà hành động sẽ tự lo phần còn lại!",
        "vrace_action": "Chọn 1 việc lớn bạn đang ngại, đặt hẹn giờ điện thoại đúng 10 phút và chỉ làm duy nhất bước đầu tiên ngay hôm nay.",
        "ai_prompt": "Tôi có một mục tiêu khá lớn và đang thấy ngại bắt đầu: [Mô tả]. Hãy xé nhỏ nó thành 6 bước vi mô, mỗi bước chỉ mất đúng 10–15 phút để tôi làm xong bước 1 ngay hôm nay.",
        "right_visual": "Smiling Vietnamese woman age 47 climbing bright glowing golden stairs one easy step at a time into a sunlit emerald sky, carrying a light basket with joy",
        "left_visual": "Overwhelmed person standing tiny and frozen at the base of a towering sheer dark gray cliff under gloomy overcast fog",
        "svg_icon": "compass",
    },
    {
        "index": 5,
        "pillar": "Bảo Vệ Hộp Tập Trung Sâu",
        "title": "Tắt Chuông 25 Phút Làm Sâu vs. Bị Điện Thoại Cắt Nát Giờ",
        "right_label": "TRÊN DÒNG KẺ • TẬP TRUNG SÂU",
        "right_quote": "25 phút không thông báo, không lướt mạng — một giờ làm việc sâu chất lượng hơn cả ngày làm việc phân tán!",
        "right_traits": [
            "Úp điện thoại sang chế độ Im Lặng khi bước vào khung giờ hành động",
            "Đóng hết tab mạng xã hội thừa, chỉ mở duy nhất tài liệu đang làm",
            "Làm trọn 25 phút rồi nghỉ 5 phút đứng dậy vươn vai uống nước",
        ],
        "left_label": "DƯỚI DÒNG KẺ • PHÂN TÁN VỤN VẶT",
        "left_quote": "Làm được 3 phút lại nghe tinh tinh Zalo, vào xem 1 tin tức rồi quay lại quên mất mình đang viết gì!",
        "left_traits": [
            "Cứ vài phút lại kiểm tra điện thoại trong vô thức làm đứt mạch tư duy",
            "Mất 15–20 phút để lấy lại sự tập trung sau mỗi lần bị xao nhãng",
            "Ngồi trước máy tính 8 tiếng nhưng công việc thực chất chỉ bằng 1 tiếng",
        ],
        "summary_lines": [
            "Trì hoãn thời đại số mang tên 'xem điện thoại một tý thôi' — và một tý đó nuốt trọn cả buổi sáng của bạn.",
            "Cất điện thoại sang phòng khác 25 phút là liều thuốc tăng năng suất gấp 3 lần rẻ nhất thế giới!",
        ],
        "coach_insight": "Trì hoãn thời đại số mang tên 'xem điện thoại một tý thôi' — và một tý đó nuốt trọn cả buổi sáng của bạn. Cất điện thoại sang phòng khác 25 phút là liều thuốc tăng năng suất gấp 3 lần rẻ nhất thế giới!",
        "vrace_action": "Thực hiện ngay 1 phiên 25 phút 'không điện thoại, không Zalo' để hoàn thành dứt điểm 1 đầu việc quan trọng hôm nay.",
        "ai_prompt": "Hãy giúp tôi thiết kế quy trình 3 bước dọn sạch yếu tố gây xao nhãng trên máy tính và điện thoại để tôi làm việc sâu 2 phiên 25 phút mỗi sáng thật hiệu quả.",
        "right_visual": "Focused serene Vietnamese man age 48 working peacefully at a clean sunlit wooden desk inside a luminous golden protective dome while distractions bounce harmlessly outside",
        "left_visual": "Distracted worker slumped at a dim desk surrounded by dozens of buzzing gray notification icons, tangled cables and floating phone screens in fog",
        "svg_icon": "shield",
    },
    {
        "index": 6,
        "pillar": "Đòn Bẩy Thực Thi xAI",
        "title": "Nhờ AI Mở Đường Trong 3 Phút vs. Ngồi Nhìn Trang Giấy Trắng",
        "right_label": "TRÊN DÒNG KẺ • ĐÒN BẨY xAI",
        "right_quote": "Tôi không bao giờ ngồi bế tắc trước trang giấy trắng — 3 phút hỏi Trợ lý AI là tôi có ngay dàn ý để phi nước đại!",
        "right_traits": [
            "Dùng AI gõ tiếng Việt phá băng ý tưởng, lập dàn ý và soạn bản nháp đầu",
            "Biến việc hành chính tốn 3 tiếng thành 20 phút gọn nhẹ, chuẩn xác",
            "Dồn tâm trí con người vào quyết định chiến lược và kết nối yêu thương",
        ],
        "left_label": "DƯỚI DÒNG KẺ • TỰ MÒ MẪM KỆT SỨC",
        "left_quote": "Ngồi nhìn màn hình trắng cả tiếng chưa viết được dòng nào, ngại dùng AI nên đành đóng máy để mai...",
        "left_traits": [
            "Mất hàng giờ tự mò mẫm những việc lặp đi lặp lại đầy mệt mỏi",
            "Sợ công nghệ mới nên tự tước đi cánh tay đắc lực nhất thời đại",
            "Nản chí bỏ dở vì thấy công việc quá tốn thời gian và công sức",
        ],
        "summary_lines": [
            "Trang giấy trắng là nơi giết chết nhiều hành động nhất — Trợ lý AI là chiếc máy phá băng kỳ diệu nhất kỷ nguyên này.",
            "Kết hợp 20 năm kinh nghiệm của bạn với tốc độ của xAI: bạn làm nhanh gấp 5 lần mà vẫn ung dung thảnh thơi!",
        ],
        "coach_insight": "Trang giấy trắng là nơi giết chết nhiều hành động nhất — Trợ lý AI là chiếc máy phá băng kỳ diệu nhất kỷ nguyên này. Kết hợp 20 năm kinh nghiệm của bạn với tốc độ của xAI: bạn làm nhanh gấp 5 lần mà vẫn ung dung thảnh thơi!",
        "vrace_action": "Chọn 1 email, báo cáo hoặc bài đăng bạn đang ngại viết — giao cho AI tạo bản nháp đầu trong 3 phút rồi chỉnh lại theo giọng của bạn.",
        "ai_prompt": "Tôi đang bị bí ý tưởng cho việc [Mô tả việc cần viết/làm]. Hãy giúp tôi tạo ngay 1 bản nháp đầu tiên hoàn chỉnh 70% bằng tiếng Việt tự nhiên để tôi chỉnh sửa và hoàn thành trong 10 phút.",
        "right_visual": "Joyful Vietnamese professional age 50 in a warm sunlit study effortlessly launching a glowing golden blueprint generated by a warm luminous AI hologram assistant",
        "left_visual": "Stuck frustrated adult staring blankly at a cold empty white monitor screen in a dark gray room with cobwebs forming around the keyboard",
        "svg_icon": "cpu",
    },
    {
        "index": 7,
        "pillar": "Cộng Đồng Đồng Hành 5h30",
        "title": "Cam Kết Cùng Đồng Đội Vrace vs. Tự Hứa Thầm Rồi Tự Tha Thứ",
        "right_label": "TRÊN DÒNG KẺ • SỨC MẠNH BẦY NGỖNG",
        "right_quote": "Tự hứa một mình rất dễ bỏ qua — cam kết công khai cùng đồng đội Vrace 5h30 tạo sức mạnh bay xa hơn 71%!",
        "right_traits": [
            "Gửi Thẻ Cam Kết rõ ràng vào nhóm Zalo trước khi đi ngủ mỗi tối",
            "Có đồng đội hỏi thăm, cổ vũ và cùng báo cáo kết quả mỗi sáng",
            "Tận dụng năng lượng tích cực của cộng đồng kéo mình vượt qua ngày lười",
        ],
        "left_label": "DƯỚI DÒNG KẺ • LỜI HỨA MỘT MÌNH",
        "left_quote": "Thôi mình tự biết với nhau, hôm nay nghỉ 1 buổi chẳng ai hay, mai tập bù cũng được...",
        "left_traits": [
            "Tự hứa rồi tự phá vỡ lời hứa với chính mình hết lần này tới lần khác",
            "Cô độc chiến đấu với thói quen cũ nên nhanh chóng đuối sức bỏ cuộc",
            "Đánh mất niềm tin vào bản thân vì nói nhiều mà không làm được",
        ],
        "summary_lines": [
            "Đi một mình khi có hứng thì nhanh, nhưng đi cùng bầy ngỗng chữ V giúp bạn bền bỉ vượt qua mọi ngày mưa gió.",
            "Công khai cam kết trước những người đồng đội tử tế là cách nhanh nhất để biến lời nói thành hành động thật!",
        ],
        "coach_insight": "Đi một mình khi có hứng thì nhanh, nhưng đi cùng bầy ngỗng chữ V giúp bạn bền bỉ vượt qua mọi ngày mưa gió. Công khai cam kết trước những người đồng đội tử tế là cách nhanh nhất để biến lời nói thành hành động thật!",
        "vrace_action": "Nhắn ngay 1 cam kết cụ thể cho sáng mai (giờ dậy + số km Vrace + 1 việc chính) vào nhóm Zalo Chuyên Cơ tối nay!",
        "ai_prompt": "Hãy viết giúp tôi 1 mẫu Thẻ Cam Kết ngắn gọn, truyền cảm hứng gồm 3 gạch đầu dòng (Chạy bộ 5h30 – 1 việc đột phá – 1 việc tử tế) để tôi đăng lên nhóm cộng đồng mỗi tối.",
        "right_visual": "Joyful group of Vietnamese friends aged 45-55 running together along a golden sunrise bridge while a radiant V-formation of birds soars overhead in warm sky",
        "left_visual": "Lonely discouraged adult sitting alone on a gray bench in misty rain watching an empty path fade into fog",
        "svg_icon": "users",
    },
    {
        "index": 8,
        "pillar": "Năng Lượng Dẫn Dắt Thực Thi",
        "title": "Nạp Pin Thân – Tâm Trước vs. Cố Gồng Làm Trong Kiệt Sức",
        "right_label": "TRÊN DÒNG KẺ • QUẢN TRỊ NĂNG LƯỢNG",
        "right_quote": "Ngủ đủ giấc, chạy bộ sáng, uống đủ nước — khi thân thể tràn đầy sinh lực, hành động trở nên nhẹ như hơi thở!",
        "right_traits": [
            "Ngủ trước 22h30 để sáng 5h15 thức dậy với bộ não sáng trong nhất",
            "Vận động 30 phút buổi sáng đánh thức năng lượng tự nhiên cả ngày",
            "Biết nghỉ ngắn 5 phút giữa giờ để luôn giữ phong độ thực thi đỉnh cao",
        ],
        "left_label": "DƯỚI DÒNG KẺ • CẠN PIN TRÌ TRỆ",
        "left_quote": "Tối qua thức tới 1h sáng lướt mạng, hôm nay đầu nặng trĩu chẳng còn sức làm gì — thôi để mai...",
        "left_traits": [
            "Thức khuya bào mòn sinh lực khiến ban ngày uể oải, né tránh mọi việc",
            "Nhầm tưởng mình thiếu ý chí trong khi thật ra cơ thể đang cạn kiệt pin",
            "Rơi vào vòng luẩn quẩn: mệt mỏi → trì hoãn → áp lực → thức khuya",
        ],
        "summary_lines": [
            "Rất nhiều cơn trì hoãn không đến từ sự lười biếng, mà đến từ một cơ thể đang thiếu ngủ và cạn năng lượng.",
            "Chăm sóc giấc ngủ và bước chạy sáng chính là nhiên liệu hạng sang nhất cho cỗ máy hành động của bạn!",
        ],
        "coach_insight": "Rất nhiều cơn trì hoãn không đến từ sự lười biếng, mà đến từ một cơ thể đang thiếu ngủ và cạn năng lượng. Chăm sóc giấc ngủ và bước chạy sáng chính là nhiên liệu hạng sang nhất cho cỗ máy hành động của bạn!",
        "vrace_action": "Tối nay đặt điện thoại ra xa giường lúc 22h00 để ngủ sâu trọn giấc và thức dậy tràn đầy sinh lực lúc 5h15 sáng mai.",
        "ai_prompt": "Tôi hay bị mệt mỏi buổi chiều dẫn đến trì hoãn công việc. Hãy gợi ý cho tôi 3 nghi thức tái tạo năng lượng nhanh 5 phút tại bàn làm việc và lịch ngủ chuẩn cho người tuổi 40–55.",
        "right_visual": "Radiant energetic Vietnamese adult age 48 stretching joyfully under warm golden morning sunlight beside fresh green plants and a glowing full energy sun",
        "left_visual": "Exhausted sleepy worker slumped over a dark gray desk with a drained low-battery aura and empty coffee mugs in dim gloom",
        "svg_icon": "heart",
    },
    {
        "index": 9,
        "pillar": "Vượt Qua Nỗi Sợ Bị Phán Xét",
        "title": "Dám Làm & Học Từ Thực Tế vs. Sợ Chê Cười Nên Đứng Yên",
        "right_label": "TRÊN DÒNG KẺ • DŨNG CẢM XUẤT HIỆN",
        "right_quote": "Người dám bước ra sân mới là người chiến thắng — còn khán giả trên khán đài không ai sống thay đời tôi!",
        "right_traits": [
            "Dám đăng bài chia sẻ, dám phát biểu, dám thử điều mới bằng sự chân thành",
            "Hiểu rằng người thật sự thành công luôn cổ vũ người đang nỗ lực",
            "Biến từng lần dám làm thành sự tự tin vững chãi không gì lay chuyển",
        ],
        "left_label": "DƯỚI DÒNG KẺ • SỢ ÁNH NHÌN ĐÁM ĐÔNG",
        "left_quote": "Lỡ mình làm chưa hay, đăng lên Facebook bị bạn bè cũ cười chê thì xấu hổ lắm — thôi khỏi làm cho lành!",
        "left_traits": [
            "Để nỗi sợ mất mặt ở tuổi trung niên trói chặt mọi ước mơ mới",
            "Cất giấu bao kinh nghiệm quý báu chỉ vì sợ bị ai đó nhận xét trái chiều",
            "Đứng ngoài lề nhìn người khác tiến lên rồi âm thầm tiếc nuối",
        ],
        "summary_lines": [
            "Bí mật giải phóng tâm trí: mọi người đều đang bận lo cho cuộc đời họ, chẳng ai soi xét bạn nhiều như bạn tưởng.",
            "Cứ hiên ngang hành động bằng trái tim tử tế — sự dũng cảm của bạn sẽ truyền cảm hứng cho rất nhiều người!",
        ],
        "coach_insight": "Bí mật giải phóng tâm trí: mọi người đều đang bận lo cho cuộc đời họ, chẳng ai soi xét bạn nhiều như bạn tưởng. Cứ hiên ngang hành động bằng trái tim tử tế — sự dũng cảm của bạn sẽ truyền cảm hứng cho rất nhiều người!",
        "vrace_action": "Hôm nay, đăng 1 bài chia sẻ ngắn thật chân thành trên Facebook hoặc Zalo về bài học bạn vừa áp dụng mà không sợ ai phán xét!",
        "ai_prompt": "Tôi muốn chia sẻ 1 bài học thực tế về [Chủ đề] lên Facebook nhưng hơi ngại bị đánh giá. Hãy viết giúp tôi 1 bài ngắn 150 chữ thật chân thành, khiêm tốn nhưng đầy năng lượng tích cực.",
        "right_visual": "Courageous smiling Vietnamese speaker age 50 stepping into a warm golden spotlight on an open sunlit stage as warm appreciative light radiates outward",
        "left_visual": "Hesitant person hiding behind a gray curtain in a dim shadowy hallway peeking nervously at blurred silhouettes",
        "svg_icon": "flame",
    },
    {
        "index": 10,
        "pillar": "Quy Tắc 2 Phút Dứt Điểm",
        "title": "Việc Dưới 2 Phút Làm Luôn vs. Chất Đống Thành Gánh Nặng",
        "right_label": "TRÊN DÒNG KẺ • DỨT ĐIỂM 2 PHÚT",
        "right_quote": "Bất kỳ việc nhỏ nào mất dưới 2 phút, tôi xử lý gọn ngay lập tức — giữ cho tâm trí luôn sạch sẽ, nhẹ tênh!",
        "right_traits": [
            "Trả lời tin nhắn quan trọng, xếp gọn hồ sơ, xác nhận lịch ngay trong 2 phút",
            "Không để những việc nhỏ xíu tồn đọng chiếm dụng bộ nhớ trong đầu",
            "Giữ bàn làm việc và không gian sống ngăn nắp giúp dễ bắt đầu việc lớn",
        ],
        "left_label": "DƯỚI DÒNG KẺ • TÍCH TỤ RÁC TÂM TRÍ",
        "left_quote": "Việc bé tẹo ấy mà, lát nữa làm cũng được — rồi cuối tuần chất thành cả núi việc vặt ngán tận cổ!",
        "left_traits": [
            "Chất đống hàng trăm tin nhắn chưa đọc, hóa đơn chưa thanh toán, đồ chưa dọn",
            "Mỗi việc nhỏ chưa xong hút đi một phần năng lượng tinh thần mỗi ngày",
            "Sống trong cảm giác lúc nào cũng đang nợ việc và rối bời",
        ],
        "summary_lines": [
            "Chính những việc nhỏ xíu bạn nói 'để lát nữa' mới là thứ âm thầm hút cạn sự bình an trong đầu bạn.",
            "Áp dụng quy tắc 2 phút ngay hôm nay: làm luôn cho xong để giải phóng toàn bộ không gian cho mục tiêu lớn!",
        ],
        "coach_insight": "Chính những việc nhỏ xíu bạn nói 'để lát nữa' mới là thứ âm thầm hút cạn sự bình an trong đầu bạn. Áp dụng quy tắc 2 phút ngay hôm nay: làm luôn cho xong để giải phóng toàn bộ không gian cho mục tiêu lớn!",
        "vrace_action": "Ngay bây giờ, chọn và xử lý dứt điểm 3 việc nhỏ dưới 2 phút đang nằm chướng mắt quanh bàn làm việc hoặc điện thoại của bạn.",
        "ai_prompt": "Hãy giúp tôi phân loại nhanh danh sách 8 việc lặt vặt sau thành 3 nhóm: Làm ngay trong 2 phút – Gom lại làm 1 lần cuối ngày – Loại bỏ luôn: [Liệt kê].",
        "right_visual": "Crisp smiling Vietnamese adult age 46 tidying a sunlit modern desk effortlessly with glowing golden checkmarks floating neatly above a clean workspace",
        "left_visual": "Stressed adult sitting buried under a wobbling tower of small gray sticky notes, unread envelopes and cluttered mugs in a dim room",
        "svg_icon": "sparkles",
    },
    {
        "index": 11,
        "pillar": "Đóng Trọn Vòng Thực Thi",
        "title": "Làm Tới Đích & Ăn Mừng vs. Khởi Đầu Rầm Rộ Rồi Bỏ Dở",
        "right_label": "TRÊN DÒNG KẺ • BẢN LĨNH VỀ ĐÍCH",
        "right_quote": "Ai cũng có thể bắt đầu đầy hào hứng — khí chất người thành công nằm ở sự bền bỉ hoàn thành tới đích cuối cùng!",
        "right_traits": [
            "Theo dõi tiến độ bằng lịch đánh dấu chuỗi ngày liên tiếp không đứt quãng",
            "Khi gặp đoạn khó ở 20% cuối cùng, hít sâu và về đích trọn vẹn",
            "Luôn ăn mừng nhỏ sau mỗi chiến thắng để nuôi dưỡng thói quen về đích",
        ],
        "left_label": "DƯỚI DÒNG KẺ • CẢ THÈM CHÓNG CHÁN",
        "left_quote": "Mở 5 dự án, mua 10 khóa học đầy khí thế tuần đầu — rồi tất cả đều dừng lại ở mức làm được một nửa!",
        "left_traits": [
            "Nhảy từ ý tưởng mới này sang ý tưởng mới khác mỗi khi gặp chút trở ngại",
            "Tích trữ hàng loạt việc dang dở không cái nào mang lại kết quả trọn vẹn",
            "Mất dần uy tín với chính bản thân và đồng đội xung quanh",
        ],
        "summary_lines": [
            "Một việc làm xong trọn vẹn 100% giá trị gấp trăm lần mười việc làm dở dang ở mức 80%.",
            "Rèn thói quen về đích từ những cam kết nhỏ mỗi ngày sẽ đúc nên bản lĩnh thép của người kiến tạo cuộc sống!",
        ],
        "coach_insight": "Một việc làm xong trọn vẹn 100% giá trị gấp trăm lần mười việc làm dở dang ở mức 80%. Rèn thói quen về đích từ những cam kết nhỏ mỗi ngày sẽ đúc nên bản lĩnh thép của người kiến tạo cuộc sống!",
        "vrace_action": "Rà lại 1 đầu việc đang làm dở 70–80% trong tuần này và chốt giờ hoàn thành dứt điểm 100% trước tối Chủ Nhật.",
        "ai_prompt": "Tôi đang có 1 việc làm dở khoảng 70% nhưng bị mất đà: [Mô tả]. Hãy giúp tôi lập danh sách 3 bước cuối cùng rõ ràng nhất để tôi đóng trọn 100% trong tuần này.",
        "right_visual": "Joyful Vietnamese runner age 50 breaking cleanly through a glowing golden finish ribbon under bright sunrise sky with arms raised in celebration",
        "left_visual": "Tired person standing mid-track surrounded by several half-built gray unfinished bridges leading nowhere in cold mist",
        "svg_icon": "crown",
    },
    {
        "index": 12,
        "pillar": "Lãi Kép 1% Hành Động Mỗi Ngày",
        "title": "Kỷ Luật Nhỏ Tạo Kỳ Tích Lớn vs. Hối Tiếc Một Năm Trôi Qua",
        "right_label": "TRÊN DÒNG KẺ • KỲ TÍCH LÃI KÉP",
        "right_quote": "Mỗi ngày tốt hơn 1% bằng hành động thật — sau 1 năm tôi trở thành phiên bản rực rỡ gấp 37 lần chính mình!",
        "right_traits": [
            "Kiên trì mỗi ngày: 3–5km Vrace + 15 phút thực hành xAI + 1 việc tử tế",
            "Tin vào sức mạnh âm thầm của kỷ luật vi mô tích lũy từng ngày",
            "Nhìn lại cuối năm với nụ cười tự hào vì đã sống trọn vẹn không hối tiếc",
        ],
        "left_label": "DƯỚI DÒNG KẺ • ĐỂ NĂM THÁNG TRÔI TUỘT",
        "left_quote": "Loanh quanh lại hết một năm nữa rồi... ước gì đầu năm nay mình đã bắt đầu làm sớm hơn!",
        "left_traits": [
            "Lặp lại đúng những mục tiêu cũ từ năm này sang năm khác trên giấy",
            "Đánh đổi tương lai rực rỡ chỉ để lấy vài phút thoải mái tức thời",
            "Mang nỗi day dứt 'giá như' nặng nề nhất của tuổi trung niên",
        ],
        "summary_lines": [
            "Cái giá của kỷ luật chỉ nặng vài lạng mỗi sáng; cái giá của sự hối tiếc nặng hàng tấn khi nhìn lại cuối đời.",
            "Thời điểm tốt nhất để hành động là 10 năm trước; thời điểm tốt thứ hai chính là NGAY BÂY GIỜ!",
        ],
        "coach_insight": "Cái giá của kỷ luật chỉ nặng vài lạng mỗi sáng; cái giá của sự hối tiếc nặng hàng tấn khi nhìn lại cuối đời. Thời điểm tốt nhất để hành động là 10 năm trước; thời điểm tốt thứ hai chính là NGAY BÂY GIỜ!",
        "vrace_action": "Chọn ngay 1 hành động nhỏ nhất bạn sẽ làm đều đặn 21 ngày tới và nhắn tuyên ngôn hành động vào nhóm Zalo ngay bây giờ!",
        "ai_prompt": "Hãy giúp tôi thiết kế 'Hành Trình Lãi Kép 21 Ngày Hành Động' gồm đúng 3 thói quen vi mô buổi sáng (tổng cộng 45 phút) về Sức khỏe – Học tập xAI – Công việc trọng tâm để tôi bắt đầu ngay sáng mai.",
        "right_visual": "Radiant Vietnamese man and woman aged 52 standing proudly beside a towering blooming golden tree grown from daily sunlit seeds overlooking a luminous emerald valley",
        "left_visual": "Regretful middle-aged person sitting by a dusty gray window watching blank calendar pages blow away into cold autumn fog",
        "svg_icon": "sun",
    },
]

DECK = {
    "title": "12 Tương Phản Hành Động Ngay vs. Trì Hoãn — Đánh Thức Sức Mạnh Thực Thi Kỷ Nguyên xAI",
    "subtitle": "Ảnh khổ ngang chia Trên/Dưới • Chữ tương ứng ngang hàng • Click-to-Copy đổi màu • Âm thanh FX & Biểu tượng sinh động",
    "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Kiến Tạo Cuộc Sống xAI",
    "split_axis": "horizontal",
    "items": ACTION_VS_PROCRASTINATION_12_ITEMS,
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
    (TRAINERS_ROOT / "CHAY_KTCS_HANH_DONG_VA_TRI_HOAN_MOI.bat").write_text(bat_content, encoding="utf-8")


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

# -*- coding: utf-8 -*-
"""
contrast_generator.py
Trình biên soạn & xuất bản Bài Giảng Tương Phản Thị Giác (VnExpress Split-Contrast + KTCSxAI).
- Tích hợp sẵn Bộ Sưu Tập 17 Khác Biệt Trong Tư Duy Thịnh Vượng & xAI (chuẩn U38-U58 Việt Nam).
- Hỗ trợ sinh bộ tương phản tùy chỉnh từ bất kỳ chủ đề nào (qua Gemini API nếu có khóa, hoặc Smart Offline Engine).
- Xuất ra:
  1) 01_Bai_Giang_HTML_4D/index.html (Standalone + tương thích Server 7892 / 7895)
  2) slides_data.json & antv_infographic_spec.json (tương thích AntV Infographic)
"""
from __future__ import annotations

import json
import os
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

HERE = Path(__file__).resolve().parent
TEMPLATE_PATH = HERE / "lecture_template.html"

# ==============================================================================
# KHO DỮ LIỆU GỐC: 17 KHÁC BIỆT TRONG TƯ DUY THỊNH VƯỢNG & KỶ NGUYÊN xAI
# Lấy cảm hứng từ "17 khác biệt tư duy người giàu" (VnExpress / T. Harv Eker)
# Chuyển hóa sâu sắc cho học viên đi làm Việt Nam 38 - 58 tuổi (KTCSxAI)
# ==============================================================================
CONTRAST_17_WEALTH_XAI: list[dict[str, Any]] = [
    {
        "index": 1,
        "pillar": "Làm Chủ Cuộc Đời",
        "title": "Người Kiến Tạo vs. Nạn Nhân Hoàn Cảnh",
        "left_label": "TƯ DUY CŨ (NẠN NHÂN)",
        "left_quote": "Cuộc đời tôi toàn chuyện bất ngờ ập tới, tại sếp, tại thị trường, tại tuổi tác!",
        "left_traits": ["Hay đổ lỗi cho hoàn cảnh và người khác", "Than phiền mỗi sáng thức dậy mệt mỏi", "Chờ phép màu bên ngoài thay đổi số phận"],
        "right_label": "TƯ DUY THỊNH VƯỢNG & xAI",
        "right_quote": "Tôi là Kiến trúc sư cuộc đời mình! Mọi kết quả hôm nay do chính tay tôi thiết kế.",
        "right_traits": ["Chịu trách nhiệm 100% về sức khỏe & tài chính", "5h30 sáng xỏ giày chạy Vrace làm chủ ngày mới", "Dùng AI biến khó khăn thành bản kế hoạch hành động"],
        "coach_insight": "Ở tuổi 38–58, không ai còn đủ thời gian để đổ lỗi. Khoảnh khắc bạn ngừng than vãn và cầm lấy vô-lăng cuộc đời mình, toàn bộ năng lượng vũ trụ bắt đầu dịch chuyển về phía bạn.",
        "vrace_action": "Sáng mai 5h15 tắt chuông báo thức ngay lần đầu, hoàn thành 3km trên Vrace.com.vn và nhắn vào Zalo: 'Hôm nay tôi chọn làm chủ!'",
        "ai_prompt": "Tôi đang gặp vấn đề [Mô tả vấn đề công việc/gia đình]. Đừng cho tôi lời an ủi. Hãy đóng vai Cố vấn Chiến lược giúp tôi liệt kê 3 hành động thuộc 100% quyền kiểm soát của tôi để xoay chuyển tình thế trong 48 giờ tới.",
        "left_visual": "Stressed middle-aged Vietnamese man slumped under dark rain clouds, tangled in puppet strings while pointing blame outward, messy papers around",
        "right_visual": "Confident smiling Vietnamese man age 48 standing tall at golden sunrise, holding a luminous golden compass and steering wheel, clear ascending road ahead",
        "svg_icon": "compass",
    },
    {
        "index": 2,
        "pillar": "Mục Tiêu Cuộc Chơi",
        "title": "Chơi Để Thắng Lớn vs. Chơi Để Không Thua",
        "left_label": "TƯ DUY AN TOÀN CỐ THỦ",
        "left_quote": "Tôi chỉ mong đủ ăn, đủ tiêu, đừng gặp rủi ro là tốt lắm rồi.",
        "left_traits": ["Sợ sai, sợ mất mặt ở tuổi trung niên", "Co cụm phòng thủ trước công nghệ mới", "Bỏ lỡ cơ hội bứt phá thu nhập & tự do"],
        "right_label": "TƯ DUY CHIẾN THẮNG",
        "right_quote": "Tôi bước vào cuộc chơi cuộc đời để tạo nên sự giàu có nhiều mặt và hạnh phúc rực rỡ!",
        "right_traits": ["Mục tiêu rõ ràng: Khỏe - Giàu - Bình An", "Dám thử nghiệm công cụ xAI mỗi ngày", "Đo lường chiến thắng bằng giá trị trao đi"],
        "coach_insight": "Nếu bạn chỉ lái xe với mục tiêu 'không đâm vào đâu', bạn sẽ đi rùa bò và căng thẳng tột độ. Khi nhắm tới đích đến vĩ đại là cuộc sống sung túc khỏe mạnh, bạn tự nhiên thu hút nguồn lực xứng tầm.",
        "vrace_action": "Đặt mục tiêu cự ly Vrace tháng này tăng thêm 20% so với tháng trước, thay vì chỉ chạy cầm chừng giữ chỗ.",
        "ai_prompt": "Mục tiêu hiện tại của tôi chỉ ở mức an toàn: [Mô tả]. Hãy giúp tôi thiết kế phiên bản mục tiêu bứt phá gấp 3 lần nhưng vẫn khả thi trong 90 ngày nhờ đòn bẩy AI.",
        "left_visual": "Timid person hiding behind a small gray shield inside a cramped concrete box, afraid to step out into the light",
        "right_visual": "Joyful energetic Vietnamese runner crossing a glowing golden finish ribbon on a wide coastal bridge at dawn, arms raised in triumph",
        "svg_icon": "trophy",
    },
    {
        "index": 3,
        "pillar": "Mức Độ Cam Kết",
        "title": "Quyết Tâm Hành Động vs. Chỉ Dừng Ở Ước Muốn",
        "left_label": "ƯỚC MUỐN MƠ HỒ",
        "left_quote": "Tôi cũng muốn khỏe mạnh, muốn giỏi AI lắm, nhưng dạo này bận quá chưa làm được...",
        "left_traits": ["Hào hứng ngày đầu rồi bỏ dở giữa chừng", "Luôn có lý do chính đáng để trì hoãn", "Học 10 khóa nhưng không thực hành 1 bài"],
        "right_label": "CAM KẾT THÉP",
        "right_quote": "Tôi quyết tâm chuyển hóa bằng kỷ luật vi mô mỗi ngày — làm tới cùng cho tới khi thành thói quen!",
        "right_traits": ["Giữ đúng hẹn 20h00 tối T4 & T7 vào lớp", "Thực hành ngay 15 phút ban ngày giữa giờ nghỉ", "Kiên trì đăng kết quả Vrace lên Zalo/FB truyền lửa"],
        "coach_insight": "Sự khác biệt giữa người 'muốn' và người 'quyết tâm' nằm ở từ 'BẤT CHẤP'. Mưa nhỏ vẫn xỏ giày đi bộ, bận rộn vẫn dành 15 phút dùng AI giải phóng việc nhà.",
        "vrace_action": "Gửi Thẻ Cam Kết 3 việc ngày mai lên nhóm Zalo Chuyên Cơ ngay sau 22h00 tối nay.",
        "ai_prompt": "Tôi hay trì hoãn việc [Tên việc]. Hãy chia nhỏ nó thành các bước vi mô chỉ mất 10 phút mỗi ngày trong 14 ngày liên tiếp và viết cho tôi lời nhắc kỷ luật buổi sáng.",
        "left_visual": "Person sitting comfortably in a soft gray armchair dreaming of floating clouds and wish bubbles while clocks tick away unused",
        "right_visual": "Determined Vietnamese woman age 45 lacing up bright running shoes at 5:15 AM sunrise, focused eyes, calendar checkmarks glowing behind her",
        "svg_icon": "flame",
    },
    {
        "index": 4,
        "pillar": "Tầm Nhìn Giá Trị",
        "title": "Suy Nghĩ Lớn & Phụng Sự vs. Tư Duy Nhỏ Hẹp",
        "left_label": "TƯ DUY NHỎ BÉ",
        "left_quote": "Tuổi này rồi chỉ lo giữ cái ghế của mình thôi, chuyện lớn để người khác lo.",
        "left_traits": ["Chỉ nhìn lợi ích nhỏ trước mắt", "Ngại chia sẻ kinh nghiệm vì sợ mất phần", "Thu hẹp vòng tròn ảnh hưởng"],
        "right_label": "SUY NGHĨ LỚN & TỬ TẾ",
        "right_quote": "Càng giúp được nhiều người khỏe mạnh và hạnh phúc, giá trị và sự thịnh vượng của tôi càng nở hoa!",
        "right_traits": ["Đóng gói 20 năm kinh nghiệm thành di sản số", "Dùng AI nhân bản giá trị cho hàng ngàn người", "Lan tỏa năng lượng tích cực trên Facebook mỗi sáng"],
        "coach_insight": "Quy luật thu nhập: Bạn được trả công tỷ lệ thuận với giá trị bạn mang lại cho cộng đồng. Ở tuổi 40–58, kho báu lớn nhất của bạn chính là trải nghiệm sống kết hợp với cánh tay nối dài xAI.",
        "vrace_action": "Viết một bài chia sẻ chân thành trên Facebook về bài học nhỏ bạn nhận được sáng nay khi chạy bộ cùng đồng đội.",
        "ai_prompt": "Tôi có 20 năm kinh nghiệm trong lĩnh vực [Ngành nghề]. Hãy gợi ý 3 cách dùng AI để tôi đóng gói kinh nghiệm này thành tài liệu, bài giảng hoặc dịch vụ giúp đỡ được 1.000 người.",
        "left_visual": "Person looking through a tiny keyhole at a single small coin in a dim narrow hallway",
        "right_visual": "Architect standing on a sunlit hilltop overlooking a thriving connected community and glowing bridges across a golden landscape",
        "svg_icon": "globe",
    },
    {
        "index": 5,
        "pillar": "Góc Nhìn Thử Thách",
        "title": "Nhìn Thấy Cơ Hội vs. Chỉ Thấy Khó Khăn",
        "left_label": "TẬP TRUNG VÀO RÀO CẢN",
        "left_quote": "AI phức tạp thế này, mắt tôi lại kém, tiếng Anh không rành, sao mà học nổi!",
        "left_traits": ["Phóng đại rủi ro trước khi bắt tay làm", "Thấy khó là lùi lại vùng an toàn cũ", "Mất năng lượng vì lo lắng viển vông"],
        "right_label": "SĂN TÌM CƠ HỘI",
        "right_quote": "Mỗi thách thức chính là cánh cửa vàng! Khó với người khác chính là cơ hội vượt lên của mình.",
        "right_traits": ["Biến AI thành trợ lý nói tiếng Việt 24/7", "Hỏi từng bước nhỏ: 'Chỉ cho tôi như người mới'", "Nhìn khủng hoảng như lò rèn bản lĩnh"],
        "coach_insight": "Nước sôi làm mềm củ khoai tây nhưng lại làm cứng quả trứng. Cùng một cơn sóng công nghệ AI, người bi quan thấy nguy cơ mất việc, người KTCSxAI thấy cơ hội giải phóng 3 giờ mỗi ngày.",
        "vrace_action": "Khi gặp bài toán khó ở cơ quan hôm nay, đừng thở dài — hãy chụp màn hình hoặc gõ ngay câu hỏi cho Trợ lý AI tìm 3 lối ra.",
        "ai_prompt": "Tôi đang thấy rất khó khăn với việc [Việc khó]. Hãy giải thích cho tôi từng bước thật đơn giản bằng tiếng Việt bình dân như hướng dẫn một người mới bắt đầu, để tôi làm xong trong 15 phút.",
        "left_visual": "Person standing paralyzed before a giant gray brick wall blocking a dark alley, staring only at the wall",
        "right_visual": "Clever smiling person placing a golden ladder and opening a bright sunlit doorway right through the wall into a blooming garden",
        "svg_icon": "sun",
    },
    {
        "index": 6,
        "pillar": "Thái Độ Với Thành Công",
        "title": "Ngưỡng Mộ Học Hỏi vs. Đố Kỵ Phán Xét",
        "left_label": "ĐỊNH KIẾN & ĐỐ KỴ",
        "left_quote": "Chắc họ may mắn hoặc có chỗ dựa mới giàu, chứ người tử tế sao phất nhanh thế!",
        "left_traits": ["Hoài nghi, soi mói thành công của người khác", "Tự cắt đứt cơ hội học bí quyết từ người giỏi", "Tâm trí nặng nề, hẹp hòi"],
        "right_label": "NGƯỠNG MỘ & CHÚC PHÚC",
        "right_quote": "Tuyệt vời quá! Nếu anh chị ấy làm được ở tuổi 50, tôi cũng học cách làm được và chúc phúc cho họ!",
        "right_traits": ["Vỗ tay thật lòng khi đồng đội về đích Vrace 21km", "Khiêm tốn hỏi cách làm của người đi trước", "Nuôi dưỡng tâm hoan hỷ mỗi ngày"],
        "coach_insight": "Bạn không thể trở thành điều mà bạn ghét bỏ. Khi bạn chân thành ngưỡng mộ và chúc phúc cho người khỏe mạnh, giàu có và tử tế, não bộ bạn mở khóa tần số thu hút chính những điều đó.",
        "vrace_action": "Vào nhóm Zalo/Facebook thả tim và nhắn 3 lời khen chân thành cho những đồng đội đã hoàn thành buổi chạy sáng nay.",
        "ai_prompt": "Hãy giúp tôi phân tích 5 thói quen và tư duy cốt lõi của một hình mẫu thành công trong lĩnh vực [Lĩnh vực] để tôi áp dụng phù hợp với hoàn cảnh người đi làm 45 tuổi ở Việt Nam.",
        "left_visual": "Grumpy person frowning in shadow with arms crossed, looking sourly at a distant shining star",
        "right_visual": "Warm-hearted person clapping joyfully and taking notes under bright warm light as a peer celebrates on stage",
        "svg_icon": "heart",
    },
    {
        "index": 7,
        "pillar": "Môi Trường Đồng Đội",
        "title": "Bay Cùng Bầy Ngỗng Chữ V vs. Độc Hành Tiêu Cực",
        "left_label": "MÔI TRƯỜNG KÉO XUỐNG",
        "left_quote": "Quanh tôi toàn người than thở chuyện tuổi già, bệnh tật và cằn nhằn công việc.",
        "left_traits": ["Hòa mình vào những cuộc nhậu than vãn", "Hút cạn sinh khí bởi tin tức tiêu cực", "Đơn độc khi vấp ngã không ai nâng đỡ"],
        "right_label": "CỘNG ĐỒNG CHUYÊN CƠ TÍCH CỰC",
        "right_quote": "Tôi chọn bay cùng bầy ngỗng chữ V — những người chạy bộ 5h30 sáng và sống tử tế mỗi ngày!",
        "right_traits": ["Tạo luồng khí nâng đi xa hơn 71% cùng 9 Chuyên Cơ", "Gặp nhau đều đặn 20h00 tối T4 & T7 nạp pin", "Lan tỏa năng lượng lành mạnh tới cả gia đình"],
        "coach_insight": "Bạn là trung bình cộng của 5 người bạn dành thời gian nhiều nhất. Khi mỗi sáng mở Zalo thấy 20 người bạn U40–U60 rạng rỡ sau 5km chạy bộ, bạn tự động trẻ lại 10 tuổi!",
        "vrace_action": "Chủ động rủ 1 đồng nghiệp hoặc người thân đi bộ cùng 2km sáng mai và chia sẻ cảm nhận vào nhóm lớp.",
        "ai_prompt": "Hãy viết giúp tôi 1 tin nhắn ngắn ấm áp, không sáo rỗng để kết nối lại với một người bạn tích cực lâu ngày chưa gặp, mời họ đi cà phê sáng hoặc chạy bộ cùng.",
        "left_visual": "Lone exhausted bird struggling through dark heavy storm wind while gray crows squawk below",
        "right_visual": "Flock of radiant golden-lit geese flying smoothly in V-formation across a glowing sunrise sky above green Vietnamese mountains",
        "svg_icon": "users",
    },
    {
        "index": 8,
        "pillar": "Lan Tỏa Giá Trị",
        "title": "Tự Tin Chia Sẻ Giá Trị vs. Ngại Ngùng Giấu Mình",
        "left_label": "NGẠI THỂ HIỆN GIÁ TRỊ",
        "left_quote": "Mình làm tốt tự người ta biết, việc gì phải nói ra hay đăng bài cho ngại.",
        "left_traits": ["Giấu kín tài năng và câu chuyện truyền cảm hứng", "Nhường sân khấu cho những người kém tâm huyết hơn", "Bỏ lỡ cơ hội hợp tác quý giá"],
        "right_label": "NGỌN HẢI ĐĂNG TỎA SÁNG",
        "right_quote": "Tôi tự hào chia sẻ giá trị thật và hành trình chuyển hóa của mình để thắp sáng cho người khác!",
        "right_traits": ["Chia sẻ câu chuyện thật trên Zalo/Facebook đầy tử tế", "Thuyết trình tự tin bằng slide đẹp & AI hỗ trợ", "Bán hàng bằng trái tim giúp đỡ khách hàng"],
        "coach_insight": "Nếu bạn có phương thuốc chữa lành mệt mỏi nhưng lại giấu trong ngăn kéo vì ngại, người cần thuốc vẫn đang chịu đau. Chia sẻ kết quả chạy bộ hay kinh nghiệm dùng AI chính là một hành động thiện lành!",
        "vrace_action": "Đăng 1 bài viết ngắn kèm ảnh chạy sáng Vrace + 1 bài học tâm đắc từ lớp học tối lên Facebook cá nhân.",
        "ai_prompt": "Hãy giúp tôi biên tập câu chuyện thật này thành một bài đăng Facebook chân thành, truyền cảm hứng cho bạn bè tuổi 40–55 (không khoe khoang, không sáo rỗng): [Dán ý tưởng của bạn].",
        "left_visual": "Glowing lantern hidden inside a closed dusty wooden box in a dark room",
        "right_visual": "Tall bright lighthouse standing firm on a golden coast, shining a warm guiding beam across calm sparkling waves",
        "svg_icon": "sparkles",
    },
    {
        "index": 9,
        "pillar": "Bản Lĩnh Nội Tâm",
        "title": "Đứng Cao Hơn Rắc Rối vs. Bị Vấn Đề Đè Bẹp",
        "left_label": "NHỎ BÉ HƠN VẤN ĐỀ",
        "left_quote": "Áp lực công việc và chuyện gia đình dồn lại làm tôi muốn gục ngã, mất ngủ triền miên.",
        "left_traits": ["Hoảng loạn khi gặp biến cố bất ngờ", "Phóng đại vấn đề cấp độ 3 thành thảm họa cấp độ 10", "Đem căng thẳng từ cơ quan về trút lên vợ con"],
        "right_label": "BẢN LĨNH ĐẠI BÀNG",
        "right_quote": "Vấn đề không nhỏ đi — chính TÔI lớn lên! Tâm an giữa biến động thì việc gì cũng có lối tháo gỡ.",
        "right_traits": ["Hít thở sâu 60 giây trước khi phản ứng", "Dùng chạy bộ sáng giải phóng hormone stress", "Tách bạch sự việc khỏi cảm xúc cá nhân nhờ AI phân tích"],
        "coach_insight": "Thử thách cấp 5 nhìn thật khổng lồ với người mang nội lực cấp 3, nhưng lại chỉ là chuyện nhỏ với người đã rèn luyện nội lực lên cấp 8. Sức khỏe thân thể và tâm thức bình an là bệ phóng của bạn.",
        "vrace_action": "Mỗi khi bực tức trong ngày, dừng lại 3 nhịp thở sâu, uống một ngụm nước và chỉ phản hồi sau 5 phút.",
        "ai_prompt": "Tôi đang rất căng thẳng vì vấn đề [Mô tả]. Hãy giúp tôi nhìn nhận sự việc một cách khách quan từ 3 góc độ bình tĩnh, tách cảm xúc ra khỏi dữ kiện và chọn giải pháp êm đẹp nhất.",
        "left_visual": "Tiny hunched figure crushed under a giant dark boulder on an uneven rocky path",
        "right_visual": "Serene tall figure standing calmly atop a golden mountain peak looking down with clarity at tiny pebbles below, clear sunlit horizon",
        "svg_icon": "mountain",
    },
    {
        "index": 10,
        "pillar": "Nghệ Thuật Đón Nhận",
        "title": "Biết Đón Nhận Xứng Đáng vs. Tự Ti Khép Lòng",
        "left_label": "NGƯỜI NHẬN KÉM",
        "left_quote": "Thôi tôi không dám nhận đâu, tuổi này làm gì xứng đáng được khen hay nhận món quà lớn.",
        "left_traits": ["Từ chối lời khen và cơ hội tốt đến với mình", "Hy sinh mù quáng rồi âm thầm tủi thân", "Cảm thấy áy náy khi chăm sóc bản thân"],
        "right_label": "ĐÓN NHẬN TRÂN TRỌNG",
        "right_quote": "Tôi mở lòng đón nhận mọi món quà tốt đẹp của cuộc sống với lòng biết ơn sâu sắc!",
        "right_traits": ["Mỉm cười nói 'Cảm ơn' trọn vẹn khi được khen", "Cho phép mình đầu tư thời gian học tập tối T4 & T7", "Yêu thương bản thân để có sức yêu thương gia đình"],
        "coach_insight": "Nhiều người Việt tuổi 40–58 cả đời chỉ biết cho đi và chịu đựng, đến khi được con cái tặng quà hay được đồng đội khen ngợi lại vội xua tay. Khi bạn biết đón nhận với lòng biết ơn, dòng chảy phước lành mới tiếp tục lưu thông.",
        "vrace_action": "Tối nay tự thưởng cho bản thân 15 phút thư giãn hoàn toàn không nghĩ đến công việc và nói lời cảm ơn chính cơ thể mình.",
        "ai_prompt": "Hãy viết cho tôi 5 câu khẳng định biết ơn sâu sắc dành cho người tuổi trung niên đang nỗ lực vừa chăm lo gia đình vừa phát triển bản thân mỗi ngày.",
        "left_visual": "Person holding an upside-down umbrella blocking warm golden raindrops of gifts and compliments",
        "right_visual": "Smiling person with open welcoming arms standing under a shower of warm golden light and blooming lotus petals",
        "svg_icon": "gift",
    },
    {
        "index": 11,
        "pillar": "Đòn Bẩy Hiệu Suất",
        "title": "Nhận Thù Lao Theo Kết Quả & AI vs. Bán Đứt Thời Gian",
        "left_label": "BÁN SỨC ĐỔI GIỜ",
        "left_quote": "Càng làm nhiều việc tôi càng phải thức khuya làm thêm giờ, một ngày chỉ có 24 tiếng thôi!",
        "left_traits": ["Làm việc cật lực thủ công như người tiều phu rìu cùn", "Thu nhập bị khóa chặt vào số giờ có mặt", "Kiệt sức vào cuối tháng vì báo cáo chồng chất"],
        "right_label": "ĐÒN BẨY KẾT QUẢ xAI",
        "right_quote": "Tôi tạo ra kết quả gấp 5 lần trong 1/4 thời gian nhờ làm Kiến trúc sư chỉ huy trợ lý AI!",
        "right_traits": ["Rút báo cáo 4 tiếng xuống 15 phút bằng Prompt chuẩn", "Được đánh giá bằng giá trị và chất lượng giải pháp", "17h30 tan làm thong dong về ăn cơm cùng gia đình"],
        "coach_insight": "Bán thời gian đổi lương là trò chơi có trần giới hạn — bạn không thể nhân đôi 24 giờ, nhưng bạn CÓ THỂ nhân 10 kết quả đầu ra bằng kinh nghiệm 20 năm + đòn bẩy trí tuệ AI!",
        "vrace_action": "Chọn 1 công việc lặp lại tốn nhiều thời gian nhất tuần này và giao 80% phần nháp cho AI xử lý.",
        "ai_prompt": "Tôi thường mất [Số giờ] mỗi tuần cho việc [Mô tả việc lặp lại]. Hãy thiết kế cho tôi một quy trình chuẩn kết hợp 1 Prompt mẫu để rút ngắn việc này xuống còn dưới 15 phút.",
        "left_visual": "Exhausted middle-aged worker chained to a giant heavy clock, sweating over tall stacks of paperwork late at night under a cold lamp",
        "right_visual": "Relaxed smiling manager at a clean bright desk orchestrating holographic AI assistants that neatly complete charts while he leaves on time at 5:30 PM",
        "svg_icon": "zap",
    },
    {
        "index": 12,
        "pillar": "Tư Duy Hòa Hợp",
        "title": "Chọn 'Cả Hai' Trọn Vẹn vs. Đánh Đổi 'Hoặc Này Hoặc Kia'",
        "left_label": "TƯ DUY ĐÁNH ĐỔI",
        "left_quote": "Muốn kiếm nhiều tiền thì phải hy sinh sức khỏe và bỏ bê gia đình, không thể có cả hai!",
        "left_traits": ["Tự đặt mình vào thế lưỡng nan bế tắc", "Đánh đổi giấc ngủ và khớp gối lấy KPI", "Thấy có lỗi với con cái khi đi học nâng cao"],
        "right_label": "TƯ DUY KIẾN TẠO 'CẢ HAI'",
        "right_quote": "Tôi thiết kế cuộc sống để VỪA khỏe mạnh Vrace, VỪA thăng tiến nhờ AI, VỪA hạnh phúc bên gia đình!",
        "right_traits": ["Nhờ AI tiết kiệm 2 giờ/ngày để dành trọn cho con", "Dậy sớm 5h30 chạy bộ mà không ảnh hưởng giờ làm", "Cân bằng Bánh xe cuộc đời Thân - Tâm - Trí"],
        "coach_insight": "Câu hỏi của người giới hạn là 'Chọn tiền hay chọn gia đình?'. Câu hỏi của người Kiến Tạo Cuộc Sống xAI là: 'Làm sao ứng dụng trí tuệ AI và kỷ luật để có CẢ HAI một cách nhẹ nhàng nhất?'",
        "vrace_action": "Lên lịch tuần tới có đủ cả 3: 4 buổi sáng Vrace + 2 tối T4/T7 học tập + 2 bữa tối trò chuyện sâu cùng gia đình.",
        "ai_prompt": "Hãy đóng vai Kiến trúc sư thời gian giúp tôi sắp xếp lịch tuần cân bằng cho người đi làm 48 tuổi: vừa hoàn thành dự án [Tên dự án], vừa chạy bộ sáng 3 buổi, vừa dành trọn 1 tiếng mỗi tối cho vợ/con.",
        "left_visual": "Person pulling desperately on a tilted broken seesaw trying to choose between a bag of coins on one side and a family house on the other",
        "right_visual": "Balanced radiant golden bridge uniting health, family warmth, and career prosperity harmoniously under clear morning light",
        "svg_icon": "scale",
    },
    {
        "index": 13,
        "pillar": "Thước Đo Thịnh Vượng",
        "title": "Tài Sản Toàn Diện (Net Worth) vs. Chỉ Nhìn Lương Tháng",
        "left_label": "CHỈ NHÌN THU NHẬP NGẮN HẠN",
        "left_quote": "Tháng này lương về bao nhiêu là tiêu hết bấy nhiêu, cuối năm nhìn lại chẳng thấy gì.",
        "left_traits": ["Thu nhập tăng thì chi tiêu cũng phình theo", "Không đo lường tài sản sức khỏe, trí tuệ, uy tín", "Lo âu khi nghĩ đến tuổi nghỉ hưu"],
        "right_label": "XÂY DỰNG TỔNG TÀI SẢN 4 MẶT",
        "right_quote": "Tôi tích lũy đồng thời 4 kho báu: Tài sản Tài chính, Tài sản Sức khỏe, Tài sản Trí tuệ AI & Quan hệ Tử tế!",
        "right_traits": ["Theo dõi dòng tiền và đầu tư tích sản bền vững", "Mỗi km trên Vrace là một khoản gửi vào ngân hàng sức khỏe", "Xây dựng thương hiệu cá nhân uy tín dài lâu"],
        "coach_insight": "Thước đo của sự giàu có thật sự ở tuổi 50 không phải bạn tiêu bao nhiêu mỗi tháng, mà là nếu ngừng làm việc 1 năm, sức khỏe, dòng tiền thụ động và những mối quan hệ chất lượng của bạn có tiếp tục nuôi dưỡng bạn hay không.",
        "vrace_action": "Chấm điểm lại 8 nan hoa Bánh Xe Cuộc Đời tuần này để thấy cột tài sản nào đang bị hụt và nâng cấp ngay.",
        "ai_prompt": "Hãy giúp tôi xây dựng bảng theo dõi 4 loại tài sản cá nhân (Tài chính, Sức khỏe, Trí tuệ kỹ năng AI, Quan hệ gia đình-đồng đội) thật đơn giản để tự rà soát mỗi tối Chủ nhật.",
        "left_visual": "Water pouring rapidly out of the bottom of a cracked gray bucket as soon as it enters the top",
        "right_visual": "Lush terraced golden reservoir feeding flourishing fruit trees, clean rivers, and a peaceful modern home",
        "svg_icon": "vault",
    },
    {
        "index": 14,
        "pillar": "Quản Trị Nguồn Lực",
        "title": "Quản Trị Tiền & Năng Lượng Thông Minh vs. Tránh Né",
        "left_label": "TRÁNH NÉ QUẢN TRỊ",
        "left_quote": "Nghĩ đến sổ sách chi tiêu hay quản lý thời gian là thấy nhức đầu, cứ tới đâu hay tới đó!",
        "left_traits": ["Tiền bạc, thời gian, năng lượng trôi tuột không dấu vết", "Chi tiêu theo cảm xúc giải tỏa stress", "Luôn thiếu thời gian cho việc quan trọng"],
        "right_label": "QUẢN TRỊ TINH GỌN CÙNG AI",
        "right_quote": "Thứ gì đo lường được thì thứ đó tăng trưởng! Tôi dùng AI làm thư ký quản trị gọn nhẹ 5 phút mỗi ngày.",
        "right_traits": ["Chia rõ 6 chiếc lọ tài chính (tự do, giáo dục, hưởng thụ...)", "Nhờ AI phân loại chi tiêu và tối ưu lịch trình", "Kiểm soát năng lượng ngủ trước 23h00"],
        "coach_insight": "Bạn không thể quản trị một vương quốc nếu chưa biết quản trị 10 triệu đồng và 24 giờ của chính mình. Với AI ngày nay, bạn chỉ cần nói hoặc dán ghi chú thô, AI sẽ lập bảng quản trị ngăn nắp trong 10 giây!",
        "vrace_action": "Dành 5 phút tối nay liệt kê 3 khoản chi tiêu hoặc 3 khoảng thời gian lãng phí nhất tuần qua để cắt giảm.",
        "ai_prompt": "Tôi muốn áp dụng phương pháp quản lý tài chính 6 chiếc lọ cho thu nhập gia đình Việt Nam tuổi trung niên. Hãy tạo bảng phân bổ mẫu và quy tắc đơn giản nhất để cả hai vợ chồng cùng vui vẻ thực hiện.",
        "left_visual": "Scattered coins, crumpled receipts, and tangled calendar pages flying out of a chaotic open briefcase in cold wind",
        "right_visual": "Neat golden glass jars labeled visually with thriving sprouts growing inside on a clean warm wooden table",
        "svg_icon": "layers",
    },
    {
        "index": 15,
        "pillar": "Hệ Thống Vận Hành",
        "title": "Hệ Thống & AI Làm Việc Cho Bạn vs. Làm Cật Lực Vì Tiền",
        "left_label": "LÀM NÔ LỆ CHO GUỒNG QUAY",
        "left_quote": "Không có mặt tôi ở công ty hay ở nhà là mọi thứ rối tung lên ngay!",
        "left_traits": ["Ôm đồm làm thay nhân viên và con cái", "Hệ thống phụ thuộc 100% vào sức người", "Càng giỏi chuyên môn càng bị trói chặt"],
        "right_label": "XÂY HỆ THỐNG TỰ VẬN HÀNH",
        "right_quote": "Tôi xây dựng quy trình chuẩn, trao quyền cho đội ngũ và để AI + tài sản số làm việc chăm chỉ thay mình!",
        "right_traits": ["Chuẩn hóa công việc bằng checklist & trợ lý AI", "Tạo bài giảng, tài liệu dùng lại nhiều lần", "Thong dong tận hưởng bình minh 5h30 sáng"],
        "coach_insight": "Người thợ giỏi tự tay đóng từng chiếc đinh; Kiến trúc sư thiết kế quy trình để cả công trường tự chạy nhịp nhàng. Hãy chuyển những việc bạn phải lặp lại 3 lần thành 1 quy trình mẫu có AI hỗ trợ!",
        "vrace_action": "Viết ra 1 quy trình 5 bước cho công việc bạn hay bị nhân viên/đồng nghiệp hỏi đi hỏi lại nhất.",
        "ai_prompt": "Hãy giúp tôi chuyển đổi quy trình làm việc thủ công này thành một Quy trình Chuẩn (SOP) 5 bước rõ ràng kèm mẫu Prompt AI để tôi có thể bàn giao nhẹ nhàng cho cấp dưới: [Mô tả việc].",
        "left_visual": "Weary person pushing a massive heavy square stone block uphill all alone in dim twilight",
        "right_visual": "Calm visionary leader watching smooth golden gears and automated digital pathways effortlessly rolling bright spheres forward",
        "svg_icon": "cpu",
    },
    {
        "index": 16,
        "pillar": "Dũng Khí Chuyển Hóa",
        "title": "Hành Động Bất Chấp Nỗi Sợ vs. Đợi Hoàn Hảo Mới Làm",
        "left_label": "BỊ NỖI SỢ TRÓI CHÂN",
        "left_quote": "Lỡ bấm nhầm nút thì sao? Lỡ đăng bài chạy bộ không ai thích thì ngại chết!",
        "left_traits": ["Chờ học thuộc hết lý thuyết mới dám thử", "Sợ người khác đánh giá mình ở tuổi 50", "Để nỗi sợ vô hình cướp đi 10 năm rực rỡ"],
        "right_label": "BƯỚC ĐI BẤT CHẤP NỖI SỢ",
        "right_quote": "Nỗi sợ là tấm biển chỉ đường tới vùng trưởng thành! Tôi làm ngay từ phiên bản 1.0 dù chưa hoàn hảo.",
        "right_traits": ["Mạnh dạn thử nghiệm AI — sai thì sửa lại", "Chạy 1km đầu tiên dù chưa có giày xịn", "Dám mở lòng xin lỗi và ôm con trước"],
        "coach_insight": "Không ai trong chúng ta hết sợ rồi mới chạy, mà chính khi xỏ giày bước ra khỏi cửa, nỗi sợ mới tan biến! Với AI cũng vậy: gõ sai chẳng hỏng máy được đâu — cứ mạnh dạn đối thoại với AI như một người bạn hiền.",
        "vrace_action": "Làm ngay 1 việc nhỏ mà bạn đã ngần ngại suốt tuần qua (nhắn tin cảm ơn ai đó, mở thử công cụ mới, hoặc bước ra sân tập).",
        "ai_prompt": "Tôi đang chần chừ không dám bắt đầu [Việc đang ngại] vì sợ [Nỗi sợ]. Hãy giúp tôi phân tích kịch bản tệ nhất thực tế ra sao và bước đi thử nghiệm nhỏ nhất không rủi ro tôi có thể làm ngay trong 5 phút.",
        "left_visual": "Person standing frozen at the edge of a tiny puddle, imagining a terrifying giant monster shadow cast behind it",
        "right_visual": "Courageous smiling person stepping forward confidently across stepping stones into bright golden morning mist",
        "svg_icon": "shield",
    },
    {
        "index": 17,
        "pillar": "Tinh Thần Học Trò Sắc Bén",
        "title": "Học Hỏi Suốt Đời Cùng xAI vs. Tự Mãn 'Tôi Biết Rồi'",
        "left_label": "CỐC NƯỚC ĐẦY ('TÔI BIẾT RỒI')",
        "left_quote": "Tôi 50 tuổi đầu rồi, trải đời chán rồi, mấy thứ công nghệ hay lớp học này tôi biết hết!",
        "left_traits": ["Ngừng cập nhật tri thức mới của thời đại", "Tự đóng cánh cửa đối thoại với thế hệ trẻ", "Lão hóa tư duy nhanh hơn lão hóa cơ thể"],
        "right_label": "CHIẾC LY RỖNG ĐÓN TRI THỨC",
        "right_quote": "Ở tuổi 40–58, tôi càng học càng trẻ, càng khiêm tốn càng sáng! Tôi là học trò sắc bén kỷ nguyên xAI.",
        "right_traits": ["Mỗi tối T4 & T7 đều háo hức như ngày đầu đi học", "Hỏi con cháu và hỏi AI với tâm thế tò mò vui vẻ", "Làm tấm gương tự học suốt đời cho cả gia đình"],
        "coach_insight": "Ba từ nguy hiểm nhất giết chết sự phát triển của người thành đạt tuổi trung niên là: 'TÔI BIẾT RỒI'. Khi giữ chiếc ly rỗng, bạn kết hợp được sự chín chắn của tuổi 50 với tốc độ của công nghệ AI thế kỷ 21 — đó là phiên bản vô địch nhất của chính bạn!",
        "vrace_action": "Chia sẻ 1 điều mới tinh bạn vừa học được tối nay với vợ/chồng hoặc con cái vào sáng mai bên ly trà ấm.",
        "ai_prompt": "Hãy đóng vai Người Bạn Đồng Hành Tri Thức. Mỗi ngày hãy dạy tôi 1 mẹo ứng dụng AI thực tế mất 3 phút đọc dành riêng cho người đi làm tuổi 45–55 tại Việt Nam để sống khỏe, làm nhàn và gắn kết gia đình.",
        "left_visual": "Overflowing ceramic cup spilling water onto a dark table with a heavy lid blocking fresh golden drops",
        "right_visual": "Clean open crystal cup eagerly receiving sparkling golden streams of wisdom from sunrise sky and glowing digital constellations",
        "svg_icon": "book",
    },
]

# ==============================================================================
# KHO DỮ LIỆU CHUYÊN ĐỀ 2: TRÊN DÒNG KẺ & DƯỚI DÒNG KẺ (OAR-BED xAI)
# Dành riêng cho người đi làm Việt Nam 38 - 58 tuổi
# ==============================================================================
CONTRAST_12_ABOVE_BELOW_LINE: list[dict[str, Any]] = [
    {
        "index": 1,
        "pillar": "Bản Đồ Quyền Năng OAR-BED",
        "title": "Trên Dòng Kẻ (O-A-R) vs. Dưới Dòng Kẻ (B-E-D)",
        "left_label": "DƯỚI DÒNG KẺ (B-E-D)",
        "left_quote": "Đổ lỗi (Blame) • Biện minh (Excuses) • Phủ nhận (Denial) — Luôn thấy mình là nạn nhân!",
        "left_traits": [
            "Blame: Tại sếp khó tính, tại kinh tế khó khăn, tại tuổi tác cao",
            "Excuses: Tôi bận lắm, nhà bao việc, mắt mờ không học AI nổi",
            "Denial: Mọi thứ vẫn ổn mà, có gì nghiêm trọng đâu mà phải đổi"
        ],
        "right_label": "TRÊN DÒNG KẺ (O-A-R)",
        "right_quote": "Làm chủ (Ownership) • Tự chịu trách nhiệm (Accountability) • Giải pháp (Responsibility)!",
        "right_traits": [
            "Ownership: Cuộc đời và sức khỏe của tôi do chính tôi cầm lái",
            "Accountability: Dám nhìn thẳng kết quả và tự điều chỉnh ngay",
            "Responsibility: Tìm mọi giải pháp sáng tạo cùng đòn bẩy xAI"
        ],
        "coach_insight": "Trong mọi tình huống ở công sở hay gia đình, có một ranh giới vô hình gọi là DÒNG KẺ. Phía dưới dòng kẻ là chiếc giường (BED) êm ái nhưng ru ngủ cuộc đời bạn trong bất lực. Phía trên dòng kẻ là mái chèo (OAR) đưa con thuyền tuổi trung niên lướt sóng tiến về phía trước.",
        "vrace_action": "Mỗi khi chuẩn bị than phiền điều gì trong ngày, hãy dừng 3 giây và tự hỏi: 'Mình đang đứng Trên hay Dưới dòng kẻ?'",
        "ai_prompt": "Tôi đang gặp tình huống sau: [Mô tả sự việc]. Có vẻ tôi đang rơi xuống 'Dưới dòng kẻ' (đổ lỗi/biện minh). Hãy giúp tôi bước lên 'Trên dòng kẻ' bằng 3 câu hỏi tự vấn sâu sắc và 3 hành động O-A-R thực tế ngay hôm nay.",
        "left_visual": "Dark shadowy underground basement below a glowing golden horizontal divider line, slumped stressed Vietnamese middle-aged worker sitting on a gray bed pointing fingers in blame",
        "right_visual": "Bright sunlit sky above the glowing golden horizontal divider line, confident Vietnamese man and woman rowing a golden boat smoothly forward with clarity and smiles",
        "svg_icon": "compass",
    },
    {
        "index": 2,
        "pillar": "Bức Tường Đổ Lỗi (Blame)",
        "title": "Nhận Quyền Làm Chủ (Ownership) vs. Đổ Lỗi Hoàn Cảnh (Blame)",
        "left_label": "DƯỚI DÒNG KẺ • ĐỔ LỖI",
        "left_quote": "Do thị trường suy thoái, do nhân viên lười, do con cái bướng nên tôi mới khổ thế này!",
        "left_traits": [
            "Trao toàn bộ quyền kiểm soát cảm xúc vào tay người khác",
            "Càng chỉ tay đổ lỗi, 3 ngón tay còn lại càng chỉ ngược về mình",
            "Không rút ra được bài học nào sau mỗi lần vấp ngã"
        ],
        "right_label": "TRÊN DÒNG KẺ • LÀM CHỦ",
        "right_quote": "Tôi không chọn được cơn gió, nhưng tôi chọn được cách căng buồm! Phần của tôi là gì?",
        "right_traits": [
            "Hỏi thẳng: 'Tôi đã góp phần tạo ra kết quả này như thế nào?'",
            "Giữ bình tĩnh trước biến cố công việc và gia đình",
            "Dùng AI phân tích dữ liệu khách quan để xoay chuyển cục diện"
        ],
        "coach_insight": "Khoảnh khắc bạn nói 'Tại anh, tại ả, tại trời', bạn tự biến mình thành người bất lực vì chỉ khi nào người khác đổi thì bạn mới khá lên được. Bước lên trên dòng kẻ nghĩa là thu hồi quyền năng về chính đôi tay mình.",
        "vrace_action": "Sáng mai 5h30 dù trời gió hay nắng, không đổ tại thời tiết — hoàn thành ít nhất 3km Vrace và nhắn lên Zalo.",
        "ai_prompt": "Sự việc [Mô tả] khiến tôi rất bực vì lỗi của người khác. Hãy giúp tôi tách biệt phần ngoại cảnh không thể kiểm soát và chỉ ra 100% phần tôi có thể làm chủ để cải thiện kết quả ngay.",
        "left_visual": "Person trapped in dark mud below a golden line angrily pointing fingers at stormy clouds and coworkers",
        "right_visual": "Calm smiling Vietnamese manager age 50 standing on a sunlit bridge above the golden line, adjusting golden sailboat sails confidently",
        "svg_icon": "shield",
    },
    {
        "index": 3,
        "pillar": "Cái Bẫy Biện Minh (Excuses)",
        "title": "Kỷ Luật Cam Kết (Accountability) vs. Biện Minh 'Tôi Bận Lắm' (Excuses)",
        "left_label": "DƯỚI DÒNG KẺ • BIỆN MINH",
        "left_quote": "Tuổi 48 bận túi bụi, tối nào cũng họp muộn, lấy đâu ra sức mà chạy bộ với học AI!",
        "left_traits": [
            "Sản xuất hàng chục lý do nghe rất hợp lý để trì hoãn",
            "Nhấn nút tắt báo thức 5h15 ngủ nướng rồi tự an ủi 'hôm nay mệt'",
            "Bỏ lỡ buổi học 20h00 T4 & T7 vì những việc lặt vặt không tên"
        ],
        "right_label": "TRÊN DÒNG KẺ • CAM KẾT",
        "right_quote": "Khi thực sự cam kết, tôi tìm cách! 15 phút buổi trưa dùng AI giúp tôi rảnh trọn buổi tối.",
        "right_traits": [
            "Dùng đòn bẩy xAI cắt giảm 2 giờ làm việc hành chính mỗi ngày",
            "Xếp lịch chạy sáng 5h30 & học tối 20h T4/T7 như cuộc hẹn VIP",
            "Báo cáo kết quả thật trên Vrace và nhóm Zalo không viện cớ"
        ],
        "coach_insight": "Người biện minh giỏi nhất chính là bộ não thông minh của tuổi trung niên! Nó luôn nghĩ ra lý do cực kỳ thuyết phục để giữ bạn ở lại vùng an toàn cũ. Hãy nhớ: Bạn có thể có LÝ DO, hoặc bạn có KẾT QUẢ — không thể có cả hai.",
        "vrace_action": "Đặt giày chạy bộ và áo thể thao sẵn ngay cạnh giường tối nay để sáng 5h15 xỏ giày trong 30 giây không kịp nghĩ lý do.",
        "ai_prompt": "Tôi thường lấy lý do bận rộn và mệt mỏi để bỏ tập thể dục và bỏ học kỹ năng mới. Hãy đóng vai Huấn luyện viên Nghiêm khắc nhưng Thấu hiểu giúp tôi thiết kế lịch ngày siêu gọn chỉ cần 20 phút thực hành AI và 25 phút vận động.",
        "left_visual": "Middle-aged person tangled in giant floating clock gears and excuse speech bubbles in gray basement below the golden line",
        "right_visual": "Radiant Vietnamese runner tying bright running shoes at 5:30 AM dawn above the golden line, clear tidy calendar glowing with green checkmarks",
        "svg_icon": "flame",
    },
    {
        "index": 4,
        "pillar": "Cơn Mê Phủ Nhận (Denial)",
        "title": "Thức Tỉnh Hành Động (Responsibility) vs. Phủ Nhận 'Mọi Thứ Vẫn Ổn' (Denial)",
        "left_label": "DƯỚI DÒNG KẺ • PHỦ NHẬN",
        "left_quote": "Mình làm nghề 20 năm rồi, AI chỉ là trào lưu nhất thời thôi, chẳng ảnh hưởng tới mình đâu!",
        "left_traits": [
            "Nhắm mắt làm ngơ trước dấu hiệu kiệt sức và tụt hậu công nghệ",
            "Sợ đối diện sự thật nên chọn cách lờ đi cho nhẹ đầu",
            "Đến khi cơ thể báo động hoặc công việc biến động mới giật mình"
        ],
        "right_label": "TRÊN DÒNG KẺ • THỨC TỈNH",
        "right_quote": "Nhìn thẳng sự thật với lòng can đảm! Tôi nâng cấp trí tuệ AI và sức khỏe ngay từ hôm nay.",
        "right_traits": [
            "Đo lường trung thực 8 trụ cột Bánh xe cuộc đời mỗi tuần",
            "Chủ động làm chủ công cụ xAI khi đồng nghiệp vẫn đang chần chừ",
            "Khám phá sức khỏe và lắng nghe tín hiệu cơ thể mỗi sáng"
        ],
        "coach_insight": "Phủ nhận giống như thấy đèn báo hết xăng đỏ rực trên bảng điều khiển mà lấy băng keo dán che lại. Người sống trên dòng kẻ dám bóc miếng băng keo đó ra, đổ đầy bình nhiên liệu Thân – Tâm – Trí trước khi xe chết máy giữa đường.",
        "vrace_action": "Tự chấm trung thực từ 1-10 cho Sức khỏe, Công việc, Gia đình và Kỹ năng AI của bản thân ngay tối nay.",
        "ai_prompt": "Hãy giúp tôi thực hiện một bài kiểm tra 'Nhìn thẳng sự thật không né tránh' gồm 5 câu hỏi dành cho người đi làm 45–55 tuổi tại Việt Nam về: sức khỏe chuyển hóa, rủi ro nghề nghiệp trước AI và kết nối gia đình.",
        "left_visual": "Person wearing dark blindfold sitting calmly on a cracking iceberg below the golden line pretending not to see",
        "right_visual": "Clear-eyed Vietnamese leader above the golden line looking through a golden telescope toward bright emerging AI opportunities",
        "svg_icon": "sun",
    },
    {
        "index": 5,
        "pillar": "Chủ Động Với Thân Thể",
        "title": "Kiến Tạo Sức Khỏe Sáng Sớm vs. Than Vãn Tuổi Già Bệnh Tật",
        "left_label": "DƯỚI DÒNG KẺ • PHÓ MẶC THÂN THỂ",
        "left_quote": "Qua tuổi 45 ai chẳng đau lưng, mỡ máu, mất ngủ — đó là quy luật tuổi già rồi!",
        "left_traits": [
            "Xem bệnh mãn tính là điều hiển nhiên của tuổi trung niên",
            "Chỉ uống thuốc chữa ngọn khi đau mà không đổi nếp sống",
            "Ngồi ì trước màn hình 10 tiếng rồi than cơ thể rệu rã"
        ],
        "right_label": "TRÊN DÒNG KẺ • CHỦ ĐỘNG TÁI SINH",
        "right_quote": "Cơ thể là ngôi đền thiêng! 5h30 sáng trên Vrace là liều thuốc tái sinh tế bào miễn phí tốt nhất.",
        "right_traits": [
            "Nhớ gương 3 nữ chiến binh U40-U50 ăn chay chinh phục 42km Hạ Long",
            "Bắt đầu từ 1-3km mỗi sáng, tăng dần bền bỉ cùng đồng đội",
            "Dùng AI thiết kế thực đơn nhẹ bụng và bài tập giãn cơ cổ vai gáy"
        ],
        "coach_insight": "Tuổi sinh học của bạn không nằm trên chứng minh nhân dân, mà nằm ở nhịp tim buổi sáng và độ dẻo dai của đôi chân. Bước lên trên dòng kẻ với sức khỏe nghĩa là ngừng coi mệt mỏi là 'bình thường'.",
        "vrace_action": "Cập nhật cự ly chạy hoặc đi bộ sáng nay lên ứng dụng Vrace.com.vn và chia sẻ niềm vui vào nhóm Facebook/Zalo.",
        "ai_prompt": "Tôi [Tuổi] tuổi, thường bị [mỏi vai gáy/ngủ không sâu/thừa cân nhẹ]. Hãy thiết kế cho tôi thói quen 15 phút buổi sáng kết hợp chạy bộ nhẹ Vrace và 5 phút hít thở giãn cơ an toàn cho khớp gối.",
        "left_visual": "Tired middle-aged person surrounded by pill bottles and heavy gray fatigue clouds below the golden line",
        "right_visual": "Vibrant healthy Vietnamese runners aged 45-55 jogging happily along a sunlit coastal promenade at sunrise above the golden line",
        "svg_icon": "heart",
    },
    {
        "index": 6,
        "pillar": "Làm Chủ Công Nghệ AI",
        "title": "Kiến Trúc Sư Chỉ Huy AI vs. Sợ Hãi & Né Tránh Công Nghệ",
        "left_label": "DƯỚI DÒNG KẺ • SỢ HÃI & PHẢN KHÁNG",
        "left_quote": "Máy móc vô hồn làm sao bằng người thật, mình già rồi học mấy thứ ChatGPT làm gì cho nhức đầu!",
        "left_traits": [
            "Phủ nhận sức mạnh thực tế của trí tuệ nhân tạo",
            "Tự cô lập mình khỏi làn sóng hiệu suất cấp số nhân",
            "Chôn vùi 20 năm kinh nghiệm trong những file Excel thủ công chậm chạp"
        ],
        "right_label": "TRÊN DÒNG KẺ • CHỈ HUY TRỢ LÝ xAI",
        "right_quote": "Kinh nghiệm sống 25 năm của tôi + Tốc độ của xAI = Sức mạnh vô địch không gì thay thế được!",
        "right_traits": [
            "Ra lệnh bằng tiếng Việt tự nhiên cho AI soạn báo cáo, email, kế hoạch",
            "Biến 4 tiếng làm việc mệt nhoài xuống còn 15 phút tinh gọn",
            "Dùng thời gian tiết kiệm được để chạy bộ và chăm sóc gia đình"
        ],
        "coach_insight": "AI không thay thế người tuổi 40–58. Chính người tuổi 40–58 biết dùng AI mới thay thế những người từ chối học AI! Khi bước lên trên dòng kẻ, bạn không cần làm thợ gõ code — bạn là Kiến trúc sư trưởng ra đề bài.",
        "vrace_action": "Mở ngay 1 báo cáo hoặc email khó trong ngày hôm nay, giao cho AI viết bản nháp đầu tiên trong 30 giây.",
        "ai_prompt": "Tôi là người quản lý có [Số năm] năm kinh nghiệm. Hãy đóng vai Trợ lý Điều hành cao cấp của riêng tôi: đọc đoạn ghi chú lộn xộn sau và biến nó thành bản kế hoạch 1 trang sắc sảo kèm email gửi đối tác: [Dán ghi chú].",
        "left_visual": "Stressed office worker buried under mountains of paper refusing to look at a glowing helpful tool below the golden line",
        "right_visual": "Smiling Vietnamese executive age 52 above the golden line effortlessly directing friendly glowing AI holo-charts with a single gesture",
        "svg_icon": "cpu",
    },
    {
        "index": 7,
        "pillar": "Làm Chủ Cảm Xúc Gia Đình",
        "title": "Thấu Cảm & Gắn Kết Con vs. Quát Mắng & Áp Đặt Quyền Uy",
        "left_label": "DƯỚI DÒNG KẺ • PHẢN ỨNG BẢN NĂNG",
        "left_quote": "Tại con lỳ lợm không nghe lời, tại vợ/chồng không hiểu tôi nên tôi mới nổi nóng như vậy!",
        "left_traits": [
            "Đổ lỗi cho tính cách tuổi dậy thì của con để biện minh cho cơn giận",
            "Mang áp lực cơ quan về nhà làm bầu không khí bữa cơm nặng nề",
            "Đẩy con cái lùi xa sau cánh cửa phòng đóng kín"
        ],
        "right_label": "TRÊN DÒNG KẺ • THẤU CẢM CHỦ ĐỘNG",
        "right_quote": "Tôi làm chủ cơn giận của mình trước! Tôi dùng AI soi tâm lý con để lắng nghe bằng cả trái tim.",
        "right_traits": [
            "Nhớ câu chuyện cốc cacao ấm lúc 21h30 mở khóa trái tim con",
            "Dám nói lời xin lỗi trước khi mình lỡ lớn tiếng",
            "Giữ điện thoại xuống 30 phút mỗi tối để hiện diện trọn vẹn bên người thân"
        ],
        "coach_insight": "Làm cha mẹ trên dòng kẻ không có nghĩa là không bao giờ nổi nóng — mà là nhận ra ngay khi mình vừa tụt xuống dưới dòng kẻ và chủ động bước trở lại bằng sự thấu cảm và một cái ôm ấm áp.",
        "vrace_action": "Tối nay trước khi vào lớp 20h00 (hoặc sau 22h00), hỏi con một câu quan tâm nhẹ nhàng mà không khuyên dạy hay phán xét.",
        "ai_prompt": "Tôi vừa có bất đồng với con [Độ tuổi] tuổi vì chuyện [Mô tả]. Hãy đóng vai chính con tôi để nói thật cho tôi nghe điều con đang tổn thương hoặc mong muốn nhất lúc này, rồi gợi ý cho tôi 1 câu mở lòng hàn gắn.",
        "left_visual": "Closed heavy wooden bedroom door with cold blue shadows and angry lightning sparks below the golden line",
        "right_visual": "Warm glowing living room above the golden line where a Vietnamese father hands a steaming cup of cocoa to his smiling teenage daughter",
        "svg_icon": "heart",
    },
    {
        "index": 8,
        "pillar": "Văn Hóa Cộng Đồng Chữ V",
        "title": "Nâng Đỡ Đồng Đội Tích Cực vs. Than Thở & Soi MóI",
        "left_label": "DƯỚI DÒNG KẺ • ĐỘC HÀNH TIÊU CỰC",
        "left_quote": "Lên mạng toàn tin tiêu cực, gặp bạn nhậu toàn nói xấu sếp, kể khổ chuyện đời...",
        "left_traits": [
            "Hút cạn năng lượng của bản thân và người đối diện",
            "Thấy người khác tiến bộ lại nghi ngờ hoặc châm chọc",
            "Mất niềm tin vào lòng tốt và tinh thần kỷ luật"
        ],
        "right_label": "TRÊN DÒNG KẺ • BẦY NGỖNG CHỮ V",
        "right_quote": "Tôi là nguồn năng lượng nâng đỡ đồng đội! Mỗi bài đăng Vrace sáng là một luồng gió mát.",
        "right_traits": [
            "Cổ vũ thật lòng cho từng bước chạy 1km, 3km, 5km của bạn học",
            "Chia sẻ thẳng thắn bài học thành công lẫn vấp ngã để cùng tiến",
            "Gìn giữ không khí tử tế, an vui trên Zalo và Facebook lớp"
        ],
        "coach_insight": "Một chú ngỗng bay dưới dòng kẻ sẽ bị gió quật tả tơi. Khi 9 Chuyên Cơ cùng giữ tần số trên dòng kẻ, mỗi lời động viên buổi sáng của bạn có thể cứu một đồng đội thoát khỏi cơn nản lòng.",
        "vrace_action": "Nhắn tin riêng hoặc tag tên khen ngợi 2 đồng đội chăm chỉ nhất tuần này trên nhóm Zalo Chuyên Cơ.",
        "ai_prompt": "Hãy giúp tôi viết 3 lời chúc và động viên buổi sáng ngắn gọn, ấm áp và hài hước nhẹ nhàng để gửi vào nhóm chạy bộ Vrace tuổi 40-55 nhằm tiếp lửa cho các anh chị em mới bắt đầu.",
        "left_visual": "Isolated dark crows squawking on bare dead branches in cold fog below the golden line",
        "right_visual": "Radiant golden flock of geese soaring harmoniously in V-formation above sunlit emerald hills above the golden line",
        "svg_icon": "users",
    },
    {
        "index": 9,
        "pillar": "Tâm Thế Học Tập Trọn Đời",
        "title": "Chiếc Ly Rỗng Dũng Cảm vs. Sĩ Diện 'Tôi Biết Rồi'",
        "left_label": "DƯỚI DÒNG KẺ • SĨ DIỆN & CỐ CHẤP",
        "left_quote": "Ở cái tuổi U50 làm sếp bao năm, giờ đi hỏi mấy đứa trẻ hay học lại từ đầu mất mặt lắm!",
        "left_traits": [
            "Sợ bị chê cười khi chưa biết thao tác công nghệ mới",
            "Đóng kín tâm trí sau câu thần chú 'Tôi biết rồi'",
            "Để cái tôi ảo ngăn cản sự thịnh vượng thật"
        ],
        "right_label": "TRÊN DÒNG KẺ • KHIÊM TỐN TỎA SÁNG",
        "right_quote": "Sự khiêm tốn là vương miện của người trưởng thành! Tôi sẵn sàng hỏi, thử, sai và làm lại.",
        "right_traits": [
            "Bật camera, giơ tay thực hành ngay trong lớp 20h00–22h00",
            "Vui vẻ hỏi con hoặc trợ lý AI bất cứ điều gì chưa rõ",
            "Làm tấm gương sáng về tinh thần tự học cho thế hệ sau"
        ],
        "coach_insight": "Trong kỷ nguyên AI thay đổi từng tuần, bằng cấp của 20 năm trước không bảo vệ được ai. Người dám hạ chiếc mũ sĩ diện xuống để học hỏi với tâm thế chiếc ly rỗng mới chính là người trẻ mãi không già.",
        "vrace_action": "Trong buổi học tối nay, chủ động bật mic hoặc gõ câu hỏi thật của mình lên khung chat mà không ngại ngần.",
        "ai_prompt": "Tôi 50 tuổi và thấy khá ngại khi bắt đầu học một kỹ năng số mới là [Tên kỹ năng]. Hãy giải thích khái niệm cốt lõi của nó bằng một ẩn dụ đời thường dễ hiểu nhất và cho tôi bài tập 5 phút đầu tiên.",
        "left_visual": "Closed heavy iron safe wrapped in chains sitting in a dim cellar below the golden line",
        "right_visual": "Smiling mature Vietnamese learner holding an open glowing notebook under warm sunlight streams above the golden line",
        "svg_icon": "book",
    },
    {
        "index": 10,
        "pillar": "Chuyển Hóa Áp Lực Thành Giải Pháp",
        "title": "Tư Duy Hệ Thống Giải Pháp vs. Loay Hoay Chữa Cháy",
        "left_label": "DƯỚI DÒNG KẺ • HOẢNG LOẠN CHỮA CHÁY",
        "left_quote": "Việc gì cũng gấp, ai cũng réo tên tôi, tôi kiệt sức rồi mà lỗi vẫn lặp đi lặp lại!",
        "left_traits": [
            "Chỉ xử lý ngọn khi sự cố đã nổ ra",
            "Đổ tại nhân sự yếu nhưng không xây quy trình hướng dẫn",
            "Căng thẳng kéo dài tới tận 22h đêm"
        ],
        "right_label": "TRÊN DÒNG KẺ • KIẾN TRÚC SƯ GIẢI PHÁP",
        "right_quote": "Mỗi sự cố là một dữ liệu quý! Tôi dùng AI chuẩn hóa quy trình để không bao giờ vấp lại lần hai.",
        "right_traits": [
            "Hít thở sâu, phân tách nguyên nhân gốc rễ trong 5 phút",
            "Nhờ AI tạo checklist và mẫu hướng dẫn bàn giao cho đội ngũ",
            "Chuyển rác áp lực thành hoa giải pháp bền vững"
        ],
        "coach_insight": "Khi bạn bị kẹt xe mỗi sáng mà chỉ biết bấm còi inh ỏi, đó là dưới dòng kẻ. Bước lên trên dòng kẻ nghĩa là dậy sớm hơn 30 phút, chọn lộ trình mới và nghe sách nói trên đường đi.",
        "vrace_action": "Chọn 1 rắc rối hay lặp đi lặp lại trong công việc tuần này và viết thành quy trình 3 bước dứt điểm.",
        "ai_prompt": "Trong công việc của tôi hay xảy ra lỗi lặp lại sau: [Mô tả sự cố]. Hãy đóng vai Chuyên gia Cải tiến Quy trình giúp tôi tìm 3 nguyên nhân gốc rễ và tạo ngay 1 Checklist phòng ngừa 5 gạch đầu dòng.",
        "left_visual": "Panicked person putting out small spreading fires with a tiny leaky cup in dark smoke below the golden line",
        "right_visual": "Composed architect above the golden line calmly designing clean flowing golden pipes and automated checkmarks on a luminous blueprint",
        "svg_icon": "zap",
    },
    {
        "index": 11,
        "pillar": "Cân Bằng Đích Thực",
        "title": "Hạnh Phúc Toàn Diện Có Chủ Đích vs. Hy Sinh Rồi Tủi Thân",
        "left_label": "DƯỚI DÒNG KẺ • HY SINH TỦI THÂN",
        "left_quote": "Tôi làm quần quật cả đời chỉ vì chồng vì con, chẳng ai thương hay hiểu cho nỗi khổ của tôi!",
        "left_traits": [
            "Tự biến sự chăm lo thành món nợ cảm xúc đòi người thân trả",
            "Bỏ bê sức khỏe và niềm vui cá nhân rồi oán trách thầm lặng",
            "Bánh xe cuộc đời méo mó, thiếu bình an nội tâm"
        ],
        "right_label": "TRÊN DÒNG KẺ • TỰ DO & TRÀN ĐẦY",
        "right_quote": "Tôi chăm sóc bản thân khỏe vui trước để làm mặt trời ấm áp sưởi ấm cả gia đình!",
        "right_traits": [
            "Yêu thương vô điều kiện, không đòi hỏi bằng sự than vãn",
            "Cân bằng hài hòa giữa làm việc AI thông minh, chạy bộ và gia đình",
            "Sống tinh thần Cư Trần Lạc Đạo an nhiên giữa đời thường"
        ],
        "coach_insight": "Trên máy bay, tiếp viên luôn dặn: 'Hãy đeo mặt nạ dưỡng khí cho chính mình trước khi giúp người bên cạnh'. Bạn chỉ có thể trao đi hạnh phúc khi chính trái tim và thân thể bạn đang tràn đầy sinh khí.",
        "vrace_action": "Lên kế hoạch 1 khoảng thời gian chất lượng cuối tuần này cho riêng gia đình mà hoàn toàn không đụng việc công ty.",
        "ai_prompt": "Hãy giúp tôi soạn một bức thư ngắn hoặc lời chia sẻ chân thành gửi bạn đời tuổi trung niên để bày tỏ lòng biết ơn và mời bạn đời cùng thiết lập 1 thói quen khỏe vui chung (như đi bộ sáng hoặc ăn tối không điện thoại).",
        "left_visual": "Exhausted person carrying heavy gray sacks labeled duty alone in dim rain below the golden line, looking resentful",
        "right_visual": "Radiant Vietnamese family laughing together over a warm tea table in a sunlit garden above the golden line",
        "svg_icon": "scale",
    },
    {
        "index": 12,
        "pillar": "Quy Tắc 3 Giây Bước Qua Dòng Kẻ",
        "title": "Ngọn Hải Đăng KTCS xAI vs. Vòng Lặp Cũ Mòn",
        "left_label": "DƯỚI DÒNG KẺ • VÒNG LẶP CŨ",
        "left_quote": "Nghe hay đấy nhưng mai về lại guồng quay cũ thôi, tính tôi nó thế khó sửa lắm...",
        "left_traits": [
            "Biết đúng nhưng không bước chân qua vạch xuất phát",
            "Chờ tuần sau, tháng sau mới bắt đầu thay đổi",
            "Để những buổi tối T4 & T7 trôi qua như một bộ phim xem cho vui"
        ],
        "right_label": "TRÊN DÒNG KẺ • BƯỚC QUA TRONG 3 GIÂY",
        "right_quote": "Tôi cho phép mình tụt xuống dưới dòng kẻ tối đa 3 phút — rồi lập tức hít sâu bước lên Trên Dòng Kẻ!",
        "right_traits": [
            "Áp dụng công thức 3 giây: Nhận diện → Hít sâu → Hỏi 'Giải pháp là gì?'",
            "Hành động ngay sáng mai lúc 5h30 trên Vrace & ban ngày cùng AI",
            "Trở thành Ngọn Hải Đăng sống động cho gia đình và 9 Chuyên Cơ"
        ],
        "coach_insight": "Là con người, ai cũng có lúc mệt mỏi trượt chân xuống dưới dòng kẻ. Điều làm nên sự vĩ đại của học viên KTCS xAI không phải là chưa từng trượt chân, mà là TỐC ĐỘ tự nhận ra và bước trở lại phía ánh sáng!",
        "vrace_action": "Bấm ngay nút 'Chọn bên Phải' và 'Thẻ Cam Kết' để gửi tuyên ngôn bước lên Trên Dòng Kẻ vào nhóm Zalo ngay tối nay!",
        "ai_prompt": "Hãy viết cho tôi một bản Tuyên Ngôn Sống Trên Dòng Kẻ dài đúng 5 câu ngắn gọn, mạnh mẽ bằng tiếng Việt dành cho người tuổi 40-58, gắn kết 3 trụ cột: Sức khỏe Vrace 5h30, Đòn bẩy AI ban ngày và Gia đình hạnh phúc.",
        "left_visual": "Person walking in circles inside a dim gray maze below the golden line looking down at their feet",
        "right_visual": "Heroic Vietnamese adult leaping joyfully upward across a glowing golden line into a magnificent radiant sunrise horizon with lighthouse beam",
        "svg_icon": "sparkles",
    },
]

# ==============================================================================
# KHO DỮ LIỆU CHUYÊN ĐỀ 3: HÀNH ĐỘNG VÀ TRÌ HOÃN (ACTION vs. PROCRASTINATION)
# Dành riêng cho người đi làm Việt Nam 38 - 58 tuổi (KTCS xAI)
# ==============================================================================
CONTRAST_12_ACTION_VS_PROCRASTINATION: list[dict[str, Any]] = [
    {
        "index": 1,
        "pillar": "Quy Tắc 5 Giây Khởi Động",
        "title": "Hành Động Trong 5 Giây vs. Bẫy 'Để Mai Tính'",
        "left_label": "TRÌ HOÃN • ĐỂ MAI TÍNH",
        "left_quote": "Ngủ thêm 10 phút nữa thôi, mai bắt đầu chạy bộ và học AI cũng chưa muộn mà...",
        "left_traits": [
            "Nhấn nút báo thức 'Ngủ thêm' 4 lần lúc 5h15 sáng",
            "Não bộ tự vẽ hàng tá lý do trì hoãn chỉ sau 5 giây chần chừ",
            "Ngày mới bắt đầu bằng vội vã, mệt mỏi và cảm giác tự trách"
        ],
        "right_label": "HÀNH ĐỘNG • QUY TẮC 5 GIÂY",
        "right_quote": "5 - 4 - 3 - 2 - 1 BẬT DẬY! Xỏ giày trước khi cái đầu kịp mặc cả với chiếc chăn ấm!",
        "right_traits": [
            "Đếm ngược 5 giây và đứng dậy ngay lập tức lúc 5h15",
            "Bấm BẮT ĐẦU trên Vrace.com.vn trước khi kịp nghĩ lý do",
            "Chiến thắng nhỏ đầu ngày tạo đà chiến thắng cả ngày dài"
        ],
        "coach_insight": "Trì hoãn không phải vì bạn lười biếng, mà là phản xạ tự vệ của bộ não muốn né cảm giác không thoải mái ban đầu. Đếm ngược 5-4-3-2-1 và nhấc chân bước đi ngay lập tức sẽ cắt đứt vòng lặp trì hoãn của tuổi trung niên.",
        "vrace_action": "Đặt điện thoại xa giường 3 bước chân tối nay; sáng mai chuông reo đếm 5-4-3-2-1 bước xuống tắt chuông và xỏ giày Vrace ngay!",
        "ai_prompt": "Tôi rất hay bấm tắt chuông lúc 5h15 sáng hoặc chần chừ không bắt tay vào việc [Tên việc]. Hãy đóng vai Chuyên gia Thói Quen thiết kế cho tôi nghi thức khởi động 60 giây siêu dễ để vượt qua 5 giây đầu tiên mỗi sáng.",
        "left_visual": "Sleepy Vietnamese man age 48 tangled under heavy gray blankets hitting snooze on an alarm clock while dark cobwebs and missed calendar pages pile up",
        "right_visual": "Energetic smiling Vietnamese man age 48 leaping up at golden 5:15 AM sunrise, tying bright running shoes with crisp determination and warm light streaming through window",
        "svg_icon": "zap",
    },
    {
        "index": 2,
        "pillar": "Hoàn Thành Hơn Hoàn Hảo",
        "title": "Xuất Bản Phiên Bản 1.0 vs. Chờ Đợi Hoàn Hảo",
        "left_label": "TRÌ HOÃN • ĐỢI HOÀN HẢO",
        "left_quote": "Phải đọc hết sách, học thuộc hết câu lệnh AI và mua giày thật xịn tôi mới dám bắt đầu!",
        "left_traits": [
            "Chuẩn bị suốt 6 tháng nhưng chưa chạy nổi 1km đầu tiên",
            "Sợ bài viết đầu tay hay prompt đầu tiên chưa hay nên không dám bấm gửi",
            "Chết chìm trong 'tê liệt phân tích' (Analysis Paralysis)"
        ],
        "right_label": "HÀNH ĐỘNG • PHIÊN BẢN 1.0",
        "right_quote": "Hoàn thành quan trọng hơn hoàn hảo! Tôi chạy 1km đầu tiên hôm nay và gõ Prompt đầu tiên ngay bây giờ!",
        "right_traits": [
            "Dám bắt đầu từ phiên bản thô 1.0 rồi sửa tốt dần lên mỗi ngày",
            "Thử nghiệm thẳng câu hỏi tiếng Việt vào AI trong 30 giây",
            "Thu thập phản hồi thực tế thay vì ngồi đoán trong đầu"
        ],
        "coach_insight": "Người hoàn hảo không bao giờ về đích vì vạch xuất phát của họ cứ lùi mãi ra xa. Một bài đăng chạy bộ 1,5km chân thành trên Zalo hôm nay giá trị gấp 1.000 lần kế hoạch chạy marathon chỉ nằm trên giấy!",
        "vrace_action": "Làm ngay phiên bản 1.0 của việc bạn đang ấp ủ (viết 5 dòng nháp, đi bộ 15 phút, hoặc hỏi AI 1 câu) trong ngày hôm nay.",
        "ai_prompt": "Tôi đang muốn thực hiện [Dự án/Ý tưởng] nhưng cứ ngại chưa đủ hoàn hảo. Hãy giúp tôi rút gọn nó thành một 'Phiên bản 1.0 Siêu Nhanh' có thể hoàn thành và thử nghiệm ngay trong đúng 20 phút chiều nay.",
        "left_visual": "Perfectionist person sitting frozen behind towering stacks of unread manuals and blank untouched canvases in dim gray shadow",
        "right_visual": "Cheerful Vietnamese woman age 45 joyfully launching a glowing golden paper airplane from a clean bright desk while smiling at clear progress steps",
        "svg_icon": "sparkles",
    },
    {
        "index": 3,
        "pillar": "Ăn Con Ếch Đầu Ngày",
        "title": "Xử Lý Việc Trọng Tâm Sáng Sớm vs. Trốn Tránh Vào Việc Vặt",
        "left_label": "TRÌ HOÃN • BẬN RỘN GIẢ",
        "left_quote": "Để trả lời nốt tin nhắn, lướt Facebook xem tin tức cho tỉnh táo rồi chiều mới làm báo cáo khó...",
        "left_traits": [
            "Tiêu hết năng lượng vàng buổi sáng vào việc vặt không tạo giá trị",
            "Tới 16h30 mới cuống cuồng mở tài liệu khó khi đầu óc đã kiệt sức",
            "Cuối ngày mệt nhoài mà việc quan trọng nhất vẫn chưa xong"
        ],
        "right_label": "HÀNH ĐỘNG • ĂN CON ẾCH 8H SÁNG",
        "right_quote": "Việc khó và quan trọng nhất, tôi giải quyết dứt điểm trong 45 phút đầu giờ sáng cùng Trợ lý AI!",
        "right_traits": [
            "Chọn đúng 1 'Con Ếch' quan trọng nhất mỗi sáng trước khi mở mạng xã hội",
            "Giao 80% phần thô cho xAI tóm tắt/phân tích trong 5 phút",
            "Tận hưởng cảm giác nhẹ nhõm tự do suốt cả phần còn lại của ngày"
        ],
        "coach_insight": "Brian Tracy dạy: 'Nếu sáng nào cũng phải ăn một con ếch sống, hãy ăn ngay vào lúc 8 giờ sáng để cả ngày không còn gì đáng sợ hơn thế nữa!'. Với người đi làm U40–U58, đừng để việc khó ám ảnh tới tận bữa cơm tối.",
        "vrace_action": "Tối nay viết sẵn đúng 1 việc quan trọng nhất phải làm đầu tiên vào lúc 8h30 sáng mai (sau khi chạy Vrace về).",
        "ai_prompt": "Đây là danh sách các việc tôi cần làm ngày mai: [Liệt kê 5-7 việc]. Hãy giúp tôi xác định đúng 1 'Con Ếch' quan trọng nhất cần làm ngay đầu giờ sáng, và viết cho tôi Prompt AI để giải quyết xong nó trong 30 phút.",
        "left_visual": "Distracted office worker surrounded by floating chat bubbles and tiny paper scraps while a huge looming task sits untouched in dark shadow",
        "right_visual": "Focused smiling manager in bright morning sunlight checking off the biggest golden star task first on a clean glowing board",
        "svg_icon": "trophy",
    },
    {
        "index": 4,
        "pillar": "Kỷ Luật Vi Mô 15 Phút",
        "title": "Bước Nhỏ Đều Đặn Hàng Ngày vs. Bùng Nổ 3 Ngày Rồi Tắt",
        "left_label": "TRÌ HOÃN • NƯỚC LÊN RỒI RÚT",
        "left_quote": "Hôm nay hứng chí quá tôi chạy một mạch 10km và thức tới 2h sáng cày AI, xong mệt lử nghỉ luôn 2 tháng!",
        "left_traits": [
            "Đặt mục tiêu quá sức gây sốc cho cơ thể và tâm trí tuổi trung niên",
            "Đau nhức khớp gối hoặc nản lòng sau 3 ngày đầu",
            "Tự kết luận 'mình không hợp' và quay lại lối sống cũ"
        ],
        "right_label": "HÀNH ĐỘNG • VI MÔ BỀN BỈ",
        "right_quote": "Mỗi ngày chỉ cần 3km chạy Vrace + 15 phút thực hành xAI — nhỏ nhẹ nhưng không bỏ ngày nào!",
        "right_traits": [
            "Giữ nhịp sinh học bền bỉ phù hợp thể trạng tuổi 38–58",
            "Chậm mà chắc như 3 nữ chiến binh chinh phục 42km Hạ Long",
            "Biến hành động thành thói quen tự nhiên như đánh răng rửa mặt"
        ],
        "coach_insight": "Một giọt nước rơi đều đặn xuyên thủng tảng đá không phải bằng sức mạnh tức thời, mà bằng sự bền bỉ không ngừng nghỉ. Đừng chạy 10km một ngày rồi nghỉ; hãy chạy 2–3km mỗi sáng trong 300 ngày!",
        "vrace_action": "Cam kết mức tối thiểu 'không thể thất bại' cho cả tuần này: 2km Vrace/buổi + 10 phút hỏi AI/ngày.",
        "ai_prompt": "Tôi muốn xây dựng thói quen [Tên thói quen: chạy bộ/học AI/đọc sách] nhưng hay bỏ cuộc sau 1 tuần vì quá sức. Hãy thiết kế lộ trình Kaizen 30 ngày với mức khởi đầu nhẹ nhàng chỉ 10 phút/ngày.",
        "left_visual": "Person sprinting recklessly up a steep dark rocky cliff, collapsing exhausted halfway up while path crumbles",
        "right_visual": "Smiling steady Vietnamese runner ascending smooth sunlit golden garden steps effortlessly one stone at a time",
        "svg_icon": "mountain",
    },
    {
        "index": 5,
        "pillar": "Lịch Hẹn Bất Khả Xâm Phạm",
        "title": "Khóa Lịch Thực Thi Cụ Thể vs. 'Khi Nào Rảnh Sẽ Làm'",
        "left_label": "TRÌ HOÃN • CHỜ KHI NÀO RẢNH",
        "left_quote": "Dạo này tôi hơi lu bu, để bao giờ rảnh rỗi thong thả hơn chút tôi sẽ chăm tập và học đều đặn!",
        "left_traits": [
            "Lời hứa không có ngày giờ cụ thể là lời hứa chết",
            "Ở tuổi 40–58, sự 'rảnh rỗi tự nhiên' không bao giờ tự xuất hiện",
            "Việc khẩn cấp của người khác luôn lấp kín thời gian của bạn"
        ],
        "right_label": "HÀNH ĐỘNG • GIỜ NÀO VIỆC NẤY",
        "right_quote": "Tôi khóa cứng lịch vàng: 05h30 sáng Vrace • 12h30 trưa 15p xAI • 20h00 T4 & T7 vào lớp KTCS!",
        "right_traits": [
            "Ghi thẳng vào lịch như cuộc hẹn ký hợp đồng quan trọng nhất",
            "Biết nói 'Không' khéo léo với các cuộc vui vô bổ trùng giờ vàng",
            "Chủ động bảo vệ thời gian tái tạo thân - tâm - trí"
        ],
        "coach_insight": "Một việc không nằm trên lịch hẹn cụ thể thì chỉ là giấc mơ! Bạn không bao giờ 'tìm thấy' thời gian rảnh ở tuổi 50 — bạn phải CHỦ ĐỘNG TẠO RA nó bằng cách khóa lịch trước cho những điều xứng đáng nhất.",
        "vrace_action": "Mở lịch điện thoại ngay lúc này, cài báo thức lặp cố định cho 05h15 chạy Vrace và 19h55 Thứ Tư & Thứ Bảy vào lớp.",
        "ai_prompt": "Hãy giúp tôi sắp xếp 3 khung giờ vàng cố định trong ngày (Sáng sớm, Giữa ngày, Buổi tối) phù hợp với lịch làm việc 8h–17h30 tại Việt Nam để không bao giờ bị trễ lịch chạy Vrace và thực hành AI.",
        "left_visual": "Floating misty calendar pages drifting away in gray wind while a confused worker stares at an empty clock",
        "right_visual": "Crisp glowing golden planner with locked time blocks for 5:30 AM run, daytime AI focus, and 8:00 PM learning under bright warm light",
        "svg_icon": "layers",
    },
    {
        "index": 6,
        "pillar": "Dũng Khí Vượt Sợ Hãi",
        "title": "Hành Động Bất Chấp Nỗi Sợ vs. Đợi Hết Sợ Mới Dám Đi",
        "left_label": "TRÌ HOÃN • NUÔI DƯỠNG NỖI SỢ",
        "left_quote": "Nhỡ tôi bấm sai nút hỏng máy thì sao? Nhỡ người ta cười tôi lớn tuổi còn tập tành đăng ảnh thì ngại lắm!",
        "left_traits": [
            "Ngồi tưởng tượng ra 100 kịch bản xấu nhất chưa từng xảy ra",
            "Sợ ánh nhìn phán xét của người ngoài hơn nỗi tiếc nuối của chính mình",
            "Càng trì hoãn lâu, con quái vật nỗi sợ càng phình to"
        ],
        "right_label": "HÀNH ĐỘNG • BƯỚC QUA NỖI SỢ",
        "right_quote": "Hành động là liều thuốc diệt nỗi sợ nhanh nhất! Bước ra khỏi cửa là nỗi sợ tự động tan biến!",
        "right_traits": [
            "Hỏi thẳng, thử thẳng công cụ xAI — sai thì bấm làm lại trong 2 giây",
            "Tự hào chia sẻ hành trình sống khỏe tuổi U40-U60 lên Facebook",
            "Nhận ra mọi người thực chất đều ngưỡng mộ sự dũng cảm của bạn"
        ],
        "coach_insight": "Nỗi sợ sống nhờ sự trì hoãn và chết đi nhờ hành động! Người ngồi trên bờ nghĩ về nước lạnh sẽ thấy lạnh mãi; người dám bước xuống bể bơi sau 30 giây sẽ thấy dòng nước mát lành sảng khoái.",
        "vrace_action": "Làm ngay 1 hành động khiến bạn hơi ngại nhẹ trong tuần này (bật mic phát biểu 1 phút trên lớp hoặc đăng 1 ảnh Vrace lên Facebook).",
        "ai_prompt": "Tôi đang trì hoãn việc [Việc muốn làm] vì sợ [Nỗi sợ cụ thể]. Hãy giúp tôi phân tích xem xác suất rủi ro thực tế là bao nhiêu phần trăm và cho tôi 1 bước hành động thử nghiệm siêu an toàn ngay bây giờ.",
        "left_visual": "Timid person shivering behind a small gray pillar while a tiny shadow casts a terrifying giant monster on the dark wall",
        "right_visual": "Confident smiling Vietnamese man stepping boldly into warm golden spotlight, watching the shadow shrink into a harmless tiny pebble",
        "svg_icon": "shield",
    },
    {
        "index": 7,
        "pillar": "Xé Nhỏ Núi Việc Với xAI",
        "title": "Dùng AI Phá Băng Khởi Đầu vs. Choáng Ngợp Trước Núi Việc",
        "left_label": "TRÌ HOÃN • CHOÁNG NGỢP",
        "left_quote": "Tài liệu 40 trang với cả đống số liệu ngổn ngang thế này, nhìn thôi đã ngán chẳng muốn mở ra!",
        "left_traits": [
            "Nhìn khối lượng công việc khổng lồ rồi nảy sinh tâm lý né tránh",
            "Mở file lên rồi lại đóng xuống đi pha trà, kiểm tra điện thoại",
            "Chất đống việc dồn lại tới sát hạn chót mới hoảng loạn"
        ],
        "right_label": "HÀNH ĐỘNG • AI MỞ ĐƯỜNG 60 GIÂY",
        "right_quote": "Việc lớn mấy tôi cũng ném bản thô cho AI xé nhỏ thành 3 bước đầu tiên — bắt tay làm ngay trong 1 phút!",
        "right_traits": [
            "Để AI đọc lướt, tóm tắt 5 ý cốt lõi và lên dàn ý nháp trong 10 giây",
            "Chỉ cần chỉnh sửa trên nền AI đã dọn sẵn thay vì nhìn trang giấy trắng",
            "Biến cảm giác ngộp thở thành hứng thú điều phối"
        ],
        "coach_insight": "Nguyên nhân số 1 khiến người quản lý trì hoãn là 'hội chứng trang giấy trắng' và sự quá tải thông tin. Hãy dùng xAI như chiếc máy ủi dọn đường: chỉ cần 1 câu lệnh, tảng đá 40 trang vỡ ngay thành 5 viên gạch gọn nhẹ!",
        "vrace_action": "Lấy ngay tài liệu/email khó nhất bạn đang ngâm từ tuần trước, dán vào AI nhờ tóm tắt 5 ý chính và soạn thư trả lời nháp.",
        "ai_prompt": "Tôi đang bị ngợp và trì hoãn xử lý tài liệu/công việc lớn sau đây: [Dán nội dung hoặc mô tả]. Hãy giúp tôi: 1) Tóm tắt 3 ý cốt lõi; 2) Chia nhỏ thành 4 bước làm việc mỗi bước chỉ mất 10 phút; 3) Viết sẵn phần mở đầu cho bước 1 để tôi bắt tay làm ngay.",
        "left_visual": "Overwhelmed office worker staring helplessly at an impossible dark mountain of tangled papers and folders blocking the desk",
        "right_visual": "Smiling Vietnamese manager watching friendly glowing AI light beams neatly slice the mountain into small numbered golden stepping blocks",
        "svg_icon": "cpu",
    },
    {
        "index": 8,
        "pillar": "Hàn Gắn Không Chờ Đợi",
        "title": "Yêu Thương & Xin Lỗi Hôm Nay vs. Im Lặng Kéo Dài Vết Nứt",
        "left_label": "TRÌ HOÃN • ĐỂ LÂU HÓA BÙN",
        "left_quote": "Đang giận nhau thế này, đợi vài tuần nữa tự nguôi rồi nói chuyện cũng được, mình là cha mẹ việc gì phải xuống nước!",
        "left_traits": [
            "Trì hoãn lời xin lỗi hoặc lời cảm ơn vì sĩ diện",
            "Khoảng cách giữa vợ chồng, cha mẹ và con cái ngày càng đóng băng",
            "Đợi đến lúc con lớn đi xa mới hối hận vì đã không lắng nghe"
        ],
        "right_label": "HÀNH ĐỘNG • ẤM ÁP NGAY TỐI NAY",
        "right_quote": "Yêu thương không thể đợi ngày mai! Gõ cửa phòng con tối nay với cốc cacao nóng và trái tim lắng nghe!",
        "right_traits": [
            "Dùng AI soi tâm lý thế hệ Gen Z trong 2 phút để hiểu nỗi lòng con",
            "Chủ động mở lời xin lỗi chân thành ngay trong ngày",
            "Nói lời yêu thương cha mẹ, bạn đời khi còn có thể"
        ],
        "coach_insight": "Trong công việc có thể dời lịch họp sang tuần sau, nhưng với trái tim của cha mẹ già và con cái đang lớn, sự trì hoãn yêu thương hôm nay có thể để lại vết sẹo nhiều năm. Đừng đợi hoàn hảo mới ôm con — hãy ôm con tối nay!",
        "vrace_action": "Ngay sau giờ học 22h00 tối nay (hoặc sáng mai), gửi 1 tin nhắn cảm ơn hoặc pha một ly nước ấm cho người thân trong nhà.",
        "ai_prompt": "Tôi muốn chủ động hàn gắn hoặc thể hiện sự quan tâm ấm áp tới [con cái/bạn đời/cha mẹ] sau một khoảng thời gian hơi ít nói chuyện. Hãy gợi ý cho tôi 3 cách mở lời tự nhiên, chân thành đúng phong cách người Việt tuổi trung niên không bị sượng.",
        "left_visual": "Two family members sitting back-to-back in separate cold shadowy rooms with growing icy cracks between the walls",
        "right_visual": "Warm sunlit living room where a smiling Vietnamese father knocks gently with two steaming mugs of cocoa, opening a bright golden doorway of connection",
        "svg_icon": "heart",
    },
    {
        "index": 9,
        "pillar": "Sức Mạnh Nhóm Kéo Tiến",
        "title": "Báo Cáo Công Khai Vrace/Zalo vs. Âm Thầm Tự Hứa Một Mình",
        "left_label": "TRÌ HOÃN • HỨA THẦM MỘT MÌNH",
        "left_quote": "Để tôi tự tập âm thầm một mình ở nhà cho chắc ăn, khi nào đẹp dáng giỏi giang rồi mới khoe...",
        "left_traits": [
            "Không có đồng đội nhắc nhở nên dễ dàng bỏ cuộc không ai hay",
            "Thiếu nguồn dopamine cổ vũ mỗi sáng sớm",
            "Đứt gánh giữa đường chỉ sau vài ngày mưa gió"
        ],
        "right_label": "HÀNH ĐỘNG • ĐỒNG ĐỘI CHUYÊN CƠ",
        "right_quote": "Tôi cam kết công khai trên Zalo & Vrace! Có 9 Chuyên Cơ cùng nhìn, tôi chạy đều 300 ngày không mỏi!",
        "right_traits": [
            "Cập nhật kết quả chạy sáng trên Vrace.com.vn & Zalo ngay sau buổi tập",
            "Nhận hàng chục trái tim cổ vũ từ Thầy Tuấn Tử Tế và bạn học",
            "Trở thành nguồn cảm hứng kéo các thành viên khác cùng xỏ giày"
        ],
        "coach_insight": "Ý chí cá nhân có giới hạn như pin điện thoại dùng đến chiều là cạn. Cộng đồng 9 Chuyên Cơ chính là cục sạc dự phòng khổng lồ: khi bạn công khai hành động trên Zalo/Facebook, năng lượng tập thể tự động đẩy bạn tiến về phía trước!",
        "vrace_action": "Chụp ảnh màn hình kết quả Vrace sáng mai kèm 1 dòng cảm xúc thật và đăng lên cả Zalo lẫn Facebook.",
        "ai_prompt": "Hãy giúp tôi viết 3 mẫu chia sẻ ngắn (2-3 câu) cực kỳ truyền cảm hứng để đăng kèm ảnh chạy bộ Vrace 5h30 sáng lên nhóm Zalo và Facebook, tập trung vào tinh thần kỷ luật vui vẻ của tuổi 40-55.",
        "left_visual": "Solitary tired runner sitting alone on a gray park bench in drizzle looking discouraged with no one around",
        "right_visual": "Joyful group of Vietnamese middle-aged teammates smiling and high-fiving in bright golden sunrise after completing a Vrace morning run together",
        "svg_icon": "users",
    },
    {
        "index": 10,
        "pillar": "Bảo Vệ Sự Tập Trung Sâu",
        "title": "45 Phút Tập Trung Sâu vs. Vừa Làm Vừa Lướt Thông Báo",
        "left_label": "TRÌ HOÃN • PHÂN TÁN NĂNG LƯỢNG",
        "left_quote": "Đang làm việc mà cứ 3 phút lại có tin nhắn Zalo nhảy lên, xem tí clip ngắn giải trí cho đỡ căng thẳng...",
        "left_traits": [
            "Mất 23 phút để lấy lại sự tập trung sau mỗi lần bị thông báo cắt ngang",
            "Ngồi bàn làm việc 8 tiếng nhưng thời gian làm sâu chưa tới 1 tiếng",
            "Não bộ mệt rã rời vì chuyển đổi tác vụ liên tục"
        ],
        "right_label": "HÀNH ĐỘNG • KHỐI TẬP TRUNG VÀNG",
        "right_quote": "Tôi tắt toàn bộ thông báo rác trong 45 phút! Chỉ 1 khối tập trung sâu cùng AI bằng cả ngày làm phân tán!",
        "right_traits": [
            "Úp điện thoại, bật chế độ tập trung trong 45 phút vàng",
            "Đặt đồng hồ bấm giờ Pomodoro và dứt điểm gọn 1 đầu việc",
            "Xong sớm việc công sở để 20h00 vào lớp thư thái trọn vẹn"
        ],
        "coach_insight": "Nhiều anh chị không thiếu thời gian — chỉ thiếu sự tập trung không bị ngắt quãng! Một phiên làm việc sâu 45 phút kết hợp với AI sắc bén hơn cả một ngày làm việc vừa gõ vừa ngó điện thoại.",
        "vrace_action": "Áp dụng đúng 1 phiên 'Không Điện Thoại 45 Phút' vào sáng mai (9h00–9h45) để xử lý xong việc quan trọng nhất.",
        "ai_prompt": "Hãy giúp tôi thiết lập quy trình 'Phiên Tập Trung Sâu 45 Phút' tại văn phòng: 5 phút chuẩn bị câu lệnh AI, 35 phút thực thi và kiểm tra, 5 phút đóng gói bàn giao. Viết ngắn gọn thành checklist dán bàn làm việc.",
        "left_visual": "Stressed office worker bombarded by dozens of buzzing red notification icons, social media popups and floating distractions in dark haze",
        "right_visual": "Calm serene professional inside a clean golden light bubble with a quiet silent phone aside, smoothly completing clear luminous work",
        "svg_icon": "sun",
    },
    {
        "index": 11,
        "pillar": "Lãi Kép Của Hành Động",
        "title": "1% Tiến Bộ Mỗi Ngày vs. Nước Đến Chân Mới Nhảy",
        "left_label": "TRÌ HOÃN • NƯỚC ĐẾN CHÂN MỚI NHẢY",
        "left_quote": "Còn cả tháng nữa mới tới hạn chót mà, cứ thong thả tuần cuối làm thâu đêm là kịp hết!",
        "left_traits": [
            "Sống trong căng thẳng cực độ vào phút 89",
            "Chất lượng công việc chắp vá, sai sót liên miên",
            "Hủy hoại giấc ngủ và sức khỏe tim mạch tuổi trung niên"
        ],
        "right_label": "HÀNH ĐỘNG • LÃI KÉP 1% x 365",
        "right_quote": "Tốt hơn 1% mỗi ngày không làm tôi mệt hôm nay — nhưng sau 1 năm tạo ra phiên bản mạnh gấp 37 lần!",
        "right_traits": [
            "Mỗi buổi chạy 3km cộng dồn thành 1.000km/năm nhẹ như lông hồng",
            "Mỗi ngày học 1 mẹo AI nhỏ thành chuyên gia sau 3 tháng",
            "Chủ động hoàn thành việc trước hạn với tâm thế ung dung"
        ],
        "coach_insight": "Toán học chứng minh: 1.01 mũ 365 = 37.78, còn 0.99 mũ 365 = 0.03! Sự khác biệt giữa người rạng rỡ ở tuổi 55 và người mỏi mệt không nằm ở một cú nhảy vọt kỳ diệu nào, mà ở 1% hành động đều đặn mỗi ngày.",
        "vrace_action": "Ghi lại tổng số km Vrace bạn đã tích lũy được từ đầu tháng đến nay để thấy phép màu của sự cộng dồn từng ngày.",
        "ai_prompt": "Hãy tính toán và vẽ giúp tôi bảng minh họa phép màu lãi kép 1% mỗi ngày trong 90 ngày tới cho 3 mục tiêu của tôi: 1) Chạy bộ Vrace; 2) Thực hành AI tiết kiệm giờ làm; 3) Gắn kết gia đình.",
        "left_visual": "Panicked person scrambling wildly up a vertical crumbling cliff edge just before sunset clock strikes midnight",
        "right_visual": "Glowing golden exponential rising curve of small shining footsteps turning into a lush prosperous mountain summit",
        "svg_icon": "globe",
    },
    {
        "index": 12,
        "pillar": "Hành Động Ngay Bây Giờ",
        "title": "Bắt Đầu Ngay Phút Này vs. 'Tuần Sau Tôi Sẽ Thay Đổi'",
        "left_label": "TRÌ HOÃN • TUẦN SAU SẼ KHÁC",
        "left_quote": "Bài giảng tối nay hay quá! Để đầu tuần sau hoặc đầu tháng sau tôi sẽ chính thức bắt đầu...",
        "left_traits": [
            "Nhầm lẫn giữa 'cảm giác hào hứng khi nghe giảng' với 'hành động thật'",
            "Đầu tuần sau lại bận y hệt tuần này",
            "Một năm trôi qua nhanh như chớp mắt mà cuộc sống không đổi"
        ],
        "right_label": "HÀNH ĐỘNG • NGAY LÚC NÀY (22H00)",
        "right_quote": "Không có ngày mai tốt đẹp hơn nếu tối nay tôi không đặt viên gạch đầu tiên! Tôi hành động NGAY!",
        "right_traits": [
            "Viết xong Thẻ Cam Kết ngày mai trước khi tắt máy tính lúc 22h00",
            "Đặt sẵn giày chạy bên cửa cho 05h30 sáng mai trên Vrace",
            "Copy ngay 1 Prompt xAI để sáng mai chạy thử trong 5 phút"
        ],
        "coach_insight": "Thời điểm tuyệt vời nhất để trồng một cái cây là 20 năm trước; thời điểm tuyệt vời thứ hai là NGAY BÂY GIỜ! Đừng đóng trang bài giảng này chỉ với một cái gật đầu — hãy chọn 1 hành động nhỏ nhất và làm nó ngay trong 2 phút tới!",
        "vrace_action": "Bấm nút 'Thẻ Cam Kết' trên thanh menu ngay bây giờ, điền mục tiêu sáng mai và gửi thẳng vào nhóm Zalo Chuyên Cơ!",
        "ai_prompt": "Tôi vừa học xong bài 'Hành Động và Trì Hoãn'. Ngay lúc này (trong 3 phút trước khi đi ngủ), hãy cho tôi đúng 1 hành động cụ thể dưới 2 phút để khóa chặt quyết tâm cho sáng mai 05h30 chạy Vrace và ngày mai làm việc hiệu suất cao cùng AI.",
        "left_visual": "Person sitting beside closed suitcases at an empty train station watching the last train lights fade into dark distance",
        "right_visual": "Radiant energetic Vietnamese adult stepping through a glowing golden archway marked forward arrow into a bright sunrise path alongside happy teammates",
        "svg_icon": "flame",
    },
]

# ==============================================================================
# CÁC BỘ ĐỀ MẪU BỔ SUNG (CHO STUDIO TẠO NHANH 1-CLICK)
# ==============================================================================
PRESET_DECKS: dict[str, dict[str, Any]] = {
    "17_wealth_xai": {
        "title": "17 Khác Biệt Trong Tư Duy Thịnh Vượng & Lối Sống Kỷ Nguyên xAI",
        "subtitle": "Chuyển hóa sâu sắc cho học viên đi làm U38 – U58 • Chạy sáng Vrace 5h30 • Học tối 20h–22h T4 & T7",
        "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Hệ sinh thái KTCS xAI",
        "split_axis": "vertical",
        "items": CONTRAST_17_WEALTH_XAI,
    },
    "12_above_below_line": {
        "title": "Sống Trên Dòng Kẻ & Dưới Dòng Kẻ (OAR-BED) Trong Kỷ Nguyên xAI",
        "subtitle": "Từ Đổ Lỗi • Biện Minh • Phủ Nhận sang Làm Chủ • Cam Kết • Giải Pháp cho học viên U38–U58",
        "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Hệ sinh thái KTCS xAI",
        "split_axis": "horizontal",
        "items": CONTRAST_12_ABOVE_BELOW_LINE,
    },
    "12_action_vs_procrastination": {
        "title": "Hành Động Ngay vs. Trì Hoãn — Đánh Thức Sức Mạnh Thực Thi Kỷ Nguyên xAI",
        "subtitle": "Từ 'Để Mai Tính' sang Quy Tắc 5 Giây, Chạy Bộ Vrace 5h30 & Thực Chiến AI Cấp Số Nhân (U38–U58)",
        "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Hệ sinh thái KTCS xAI",
        "split_axis": "vertical",
        "items": CONTRAST_12_ACTION_VS_PROCRASTINATION,
    },
    "6_health_vrace": {
        "title": "6 Khác Biệt Đánh Thức Sinh Khí Tuổi Trung Niên & Chạy Bộ Vrace 5h30",
        "subtitle": "Từ cơ thể mệt mỏi uể oải sang năng lượng rạng rỡ tuổi 38–58 cùng đồng đội Zalo/Facebook",
        "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Hệ sinh thái KTCS xAI",
        "split_axis": "vertical",
        "items": [CONTRAST_17_WEALTH_XAI[i] for i in (0, 2, 6, 8, 11, 15)],
    },
    "6_ai_leverage": {
        "title": "6 Khác Biệt Giữa Thợ Hồ Làm Cật Lực & Kiến Trúc Sư Kỷ Nguyên xAI",
        "subtitle": "Ứng dụng trí tuệ AI hiệu quả cấp số nhân để giải phóng thời gian về ăn cơm cùng gia đình",
        "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Hệ sinh thái KTCS xAI",
        "split_axis": "vertical",
        "items": [CONTRAST_17_WEALTH_XAI[i] for i in (3, 4, 10, 13, 14, 16)],
    },
}


def _call_gemini_contrast(topic: str, count: int, api_key: str) -> list[dict[str, Any]] | None:
    """Use Gemini API if key is available to synthesize custom contrast pairs."""
    if not api_key:
        return None
    prompt = f"""Bạn là Chuyên gia Thiết kế Bài Giảng Tương Phản Thị Giác (phong cách 17 khác biệt VnExpress / Secrets of the Millionaire Mind) thuộc khóa học "Kiến Tạo Cuộc Sống xAI" của Tuấn Tử Tế dành cho học viên đi làm tại Việt Nam tuổi 38–58 (học tối T4 & T7 từ 20h–22h, chạy bộ Vrace 5h30 sáng, cập nhật Zalo/Facebook).

Hãy tạo chính xác {count} cặp tương phản sâu sắc cho chủ đề: "{topic}".
Trả về JSON thuần (không markdown ```) dạng mảng các object có đúng các khóa:
- "index": số thứ tự 1..{count}
- "pillar": tên trụ cột ngắn (3-5 từ)
- "title": tiêu đề tương phản ấn tượng dạng "[Tư duy Mới/Tích cực] vs. [Tư duy Cũ/Giới hạn]"
- "left_label": nhãn bên trái (VD: "TƯ DUY LỐI MÒN")
- "left_quote": câu nói nội tâm điển hình bên trái (1 câu ngắn súc tích, tiếng Việt tự nhiên)
- "left_traits": mảng 3 gạch đầu dòng ngắn mô tả biểu hiện bên trái
- "right_label": nhãn bên phải (VD: "TƯ DUY KTCS xAI")
- "right_quote": câu tuyên ngôn chuyển hóa bên phải (1 câu truyền cảm hứng, tiếng Việt)
- "right_traits": mảng 3 gạch đầu dòng ngắn mô tả hành động/kết quả bên phải
- "coach_insight": bài học đúc kết sâu sắc 2-3 câu dành cho người đi làm 38-58 tuổi (xưng Tuấn Tử Tế hoặc bạn/anh chị, cấm dùng từ "Thầy")
- "vrace_action": 1 hành động cụ thể áp dụng ban ngày hoặc chạy sáng Vrace 5h30 + Zalo/FB
- "ai_prompt": 1 câu lệnh Prompt tiếng Việt thực chiến để học viên copy dùng ngay với AI
- "left_visual": mô tả hình ảnh ẩn dụ bên TRÁI bằng tiếng Anh (người Việt 40-55 tuổi, bối cảnh u tối/áp lực, không có chữ trong ảnh)
- "right_visual": mô tả hình ảnh ẩn dụ bên PHẢI bằng tiếng Anh (người Việt 40-55 tuổi, ánh sáng vàng/xanh rạng rỡ, tự tin, không có chữ trong ảnh)
- "svg_icon": chọn 1 trong ["compass","trophy","flame","globe","sun","heart","users","sparkles","mountain","gift","zap","scale","vault","layers","cpu","shield","book"]
"""
    for model in ("gemini-2.5-flash", "gemini-2.0-flash", "gemini-4-hydrogen"):
        try:
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
            payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": {"temperature": 0.55}}
            req = urllib.request.Request(
                url,
                data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
                headers={"Content-Type": "application/json", "x-goog-api-key": api_key},
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            txt = data["candidates"][0]["content"]["parts"][0]["text"].strip()
            txt = re.sub(r"^\s*```(?:json)?\s*|\s*```\s*$", "", txt, flags=re.IGNORECASE)
            parsed = json.loads(txt)
            if isinstance(parsed, dict) and "items" in parsed:
                parsed = parsed["items"]
            if isinstance(parsed, list) and len(parsed) >= 1:
                for i, item in enumerate(parsed, 1):
                    item["index"] = i
                    item.setdefault("svg_icon", "sparkles")
                return parsed[:count]
        except Exception:
            continue
    return None


def _offline_synthesize_contrasts(topic: str, count: int, raw_notes: str = "") -> list[dict[str, Any]]:
    """Deterministic smart synthesis when offline or no API key is configured."""
    lines = [re.sub(r"^[\-\*\d\.\)\s]+", "", ln).strip() for ln in raw_notes.splitlines() if ln.strip()]
    base_pool = CONTRAST_17_WEALTH_XAI
    items: list[dict[str, Any]] = []
    if len(lines) >= 2:
        for i, ln in enumerate(lines[:count], 1):
            parts = re.split(r"\s*(?:vs\.?|↔|->|trái với|thay vì|\|)\s*", ln, maxsplit=1, flags=re.IGNORECASE)
            if len(parts) == 2:
                left_q, right_q = parts[0].strip(), parts[1].strip()
            else:
                left_q = f"Chưa áp dụng {ln} — làm theo thói quen cũ vất vả"
                right_q = f"Làm chủ {ln} — nhẹ nhàng, hiệu quả gấp bội cùng xAI"
            tpl = base_pool[(i - 1) % len(base_pool)]
            items.append({
                "index": i,
                "pillar": f"{topic[:28]} #{i}",
                "title": f"{right_q[:46]} vs. Lối Mòn Cũ",
                "left_label": "TƯ DUY LỐI MÒN",
                "left_quote": left_q,
                "left_traits": tpl["left_traits"],
                "right_label": "TƯ DUY CHUYỂN HÓA xAI",
                "right_quote": right_q,
                "right_traits": tpl["right_traits"],
                "coach_insight": f"Trong chủ đề '{topic}', điểm xoay chuyển lớn nhất ở tuổi 38–58 là chuyển từ trạng thái bị động sang chủ động thiết kế bằng kỷ luật và trí tuệ AI. {tpl['coach_insight']}",
                "vrace_action": tpl["vrace_action"],
                "ai_prompt": f"Liên quan đến '{topic}' ({ln}), hãy đóng vai Cố vấn KTCSxAI thiết kế cho tôi 3 bước thực hành đơn giản ngay hôm nay dành cho người đi làm bận rộn.",
                "left_visual": f"Middle-aged Vietnamese professional overwhelmed and stressed about {topic}, dim muted slate gray lighting",
                "right_visual": f"Smiling energetic Vietnamese adult thriving with clarity and balance in {topic}, warm golden sunlight and modern AI harmony",
                "svg_icon": tpl["svg_icon"],
            })
        return items

    # Topic-tailored selection from curated library
    for i in range(1, count + 1):
        tpl = dict(base_pool[(i - 1) % len(base_pool)])
        tpl["index"] = i
        if topic and "17" not in topic:
            tpl["coach_insight"] = f"[{topic}] " + tpl["coach_insight"]
        items.append(tpl)
    return items


def generate_contrast_deck(
    topic: str = "",
    preset_id: str = "",
    count: int = 17,
    raw_notes: str = "",
    use_gemini: bool = True,
) -> dict[str, Any]:
    """Generate a full structured contrast deck ready for Flow rendering & HTML export."""
    if preset_id and preset_id in PRESET_DECKS:
        preset = PRESET_DECKS[preset_id]
        items = [dict(it, index=idx) for idx, it in enumerate(preset["items"], 1)]
        return {
            "title": preset["title"],
            "subtitle": preset["subtitle"],
            "author": preset["author"],
            "split_axis": preset.get("split_axis", "vertical"),
            "items": items,
        }

    topic_clean = topic.strip() or "17 Khác Biệt Trong Tư Duy Thịnh Vượng & Lối Sống Kỷ Nguyên xAI"
    count = max(1, min(22, int(count or 17)))
    api_key = os.environ.get("GEMINI_API_KEY", "").strip() if use_gemini else ""

    items = None
    if api_key and not raw_notes.strip():
        items = _call_gemini_contrast(topic_clean, count, api_key)
    if not items:
        items = _offline_synthesize_contrasts(topic_clean, count, raw_notes)

    return {
        "title": topic_clean,
        "subtitle": "Bài giảng Tương Phản Thị Giác VnExpress Style • Dành cho học viên U38–U58 (20h–22h T4 & T7 • Vrace 5h30)",
        "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Kiến Tạo Cuộc Sống xAI",
        "items": items,
    }


def export_antv_infographic_spec(deck: dict[str, Any]) -> dict[str, Any]:
    """Export an AntV Infographic (antv/infographic) compatible declarative comparison specification."""
    return {
        "schema": "antv-infographic/v1",
        "template": "compare-binary-horizontal",
        "title": deck["title"],
        "subtitle": deck["subtitle"],
        "theme": {
            "mode": "dark-luxury-contrast",
            "leftColor": "#64748b",
            "leftBg": "#0f172a",
            "rightColor": "#f59e0b",
            "rightAccent": "#10b981",
            "rightBg": "#1c1917",
        },
        "items": [
            {
                "id": it["index"],
                "label": it["title"],
                "pillar": it["pillar"],
                "left": {"title": it["left_label"], "desc": it["left_quote"], "points": it.get("left_traits", [])},
                "right": {"title": it["right_label"], "desc": it["right_quote"], "points": it.get("right_traits", [])},
            }
            for it in deck["items"]
        ],
    }


def build_lecture_bundle(
    deck: dict[str, Any],
    output_dir: Path,
    flow_style: str = "vnexpress_editorial",
) -> Path:
    """Write complete interactive HTML contrast lecture bundle into `output_dir`."""
    html_dir = output_dir / "01_Bai_Giang_HTML_4D"
    img_dir = output_dir / "02_Anh_Tuong_Phan_Flow"
    aud_dir = output_dir / "05_Thuyet_Minh_Audio"
    build_dir = output_dir / "_build"
    for d in (html_dir, img_dir, aud_dir, build_dir):
        d.mkdir(parents=True, exist_ok=True)

    # Check which contrast_XX.webp / .png images already exist
    enriched_items = []
    for it in deck["items"]:
        idx = int(it["index"])
        item_copy = dict(it)
        webp_rel = f"../02_Anh_Tuong_Phan_Flow/contrast_{idx:02d}.webp"
        png_rel = f"../02_Anh_Tuong_Phan_Flow/contrast_{idx:02d}.png"
        has_webp = (img_dir / f"contrast_{idx:02d}.webp").is_file()
        has_png = (img_dir / f"contrast_{idx:02d}.png").is_file()
        item_copy["image_webp"] = webp_rel if has_webp else ""
        item_copy["image_png"] = png_rel if has_png else ""
        item_copy["has_flow_image"] = has_webp or has_png
        enriched_items.append(item_copy)

    split_axis = deck.get("split_axis") or ("horizontal" if flow_style == "above_below_line" else "vertical")
    payload = {
        "title": deck["title"],
        "subtitle": deck["subtitle"],
        "author": deck.get("author", "Nguyễn Anh Tuấn (Tuấn Tử Tế) • KTCS xAI"),
        "flow_style": flow_style,
        "split_axis": split_axis,
        "items": enriched_items,
    }

    (build_dir / "contrast_deck.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    (build_dir / "antv_infographic_spec.json").write_text(
        json.dumps(export_antv_infographic_spec(payload), ensure_ascii=False, indent=2), encoding="utf-8"
    )

    tpl = TEMPLATE_PATH.read_text(encoding="utf-8")
    safe_json = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")
    rendered = tpl.replace("__CONTRAST_DECK_JSON__", safe_json)
    rendered = rendered.replace("__PAGE_TITLE__", payload["title"])
    out_html = html_dir / "index.html"
    out_html.write_text(rendered, encoding="utf-8")

    # Root redirect index.html for clean folder opening
    (output_dir / "index.html").write_text(
        '<meta http-equiv="refresh" content="0; url=./01_Bai_Giang_HTML_4D/index.html">\n',
        encoding="utf-8",
    )
    return out_html

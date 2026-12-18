# -*- coding: utf-8 -*-
"""
build_eq_communication_lecture.py
Biên soạn, render 12 tranh tương phản chia Trên/Dưới (above_below_line, 16:9)
qua Google Flow CDP đa cổng và xuất bản bài giảng HTML:
"12 Tương Phản Trí Tuệ Cảm Xúc (EQ) & Giao Tiếp Tỉnh Thức Kỷ Nguyên AI"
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
OUT_DIR = TRAINERS_ROOT / "KTCSxAI_12_Tuong_Phan_EQ_Va_Giao_Tiep_Tinh_Thuc"
IMG_DIR = OUT_DIR / "02_Anh_Tuong_Phan_Flow"
IMG_DIR.mkdir(parents=True, exist_ok=True)

EQ_COMM_12_ITEMS = [
    {
        "index": 1,
        "pillar": "Khoảng Lặng 3 Giây",
        "title": "Đáp Lời Tỉnh Thức vs. Bùng Nổ Nóng Giận Khi Bị Khiêu Khích",
        "right_label": "TRÊN DÒNG KẺ • ĐIỀM TĨNH 3 GIÂY",
        "right_quote": "Giữa kích thích và phản hồi luôn có một khoảng lặng — tôi chọn hít sâu và đáp lời bằng trí tuệ!",
        "right_traits": [
            "Dừng lại đúng 3 giây hít thở sâu trước khi mở lời",
            "Gọi tên cơn nóng giận trong đầu để làm nguội cảm xúc tức thì",
            "Nói chậm, giọng trầm ấm, giữ vững khí chất người trưởng thành",
        ],
        "left_label": "DƯỚI DÒNG KẺ • PHẢN ỨNG BẢN NĂNG",
        "left_quote": "Động vào tôi là tôi bật lại ngay cho bõ tức, hậu quả tính sau!",
        "left_traits": [
            "Cắt lời gay gắt, lớn tiếng ngay khi nghe điều trái ý",
            "Nói những câu sát thương không thể rút lại trong lúc mất bình tĩnh",
            "Sau cơn nóng giận là hối hận kéo dài và rạn nứt quan hệ",
        ],
        "summary_lines": [
            "Người có EQ cao không phải là người không biết giận, mà là người làm chủ được khoảng lặng 3 giây trước khi nói.",
            "Một câu nói nóng nảy có thể đốt cháy 10 năm tin cậy; một nhịp thở sâu giữ trọn bình an và phẩm giá của bạn.",
        ],
        "coach_insight": "Người có EQ cao không phải là người không biết giận, mà là người làm chủ được khoảng lặng 3 giây trước khi nói. Một câu nói nóng nảy có thể đốt cháy 10 năm tin cậy; một nhịp thở sâu giữ trọn bình an và phẩm giá của bạn.",
        "vrace_action": "Hôm nay, mỗi khi gặp tình huống khó chịu, hãy đếm thầm 1 – 2 – 3 kết hợp thở ra chậm trước khi trả lời.",
        "ai_prompt": "Tôi vừa gặp tình huống khiến tôi rất bực bội: [Mô tả ngắn]. Hãy giúp tôi viết 1 câu phản hồi vừa giữ vững ranh giới rõ ràng, vừa điềm tĩnh và lịch sự nhất.",
        "right_visual": "Calm poised Vietnamese adult age 48 smiling gently in warm golden sunlight, serene lotus aura around them while peacefully diffusing tension with open welcoming hands",
        "left_visual": "Angry stressed Vietnamese adult age 48 shouting impulsively with stormy dark gray thunderclouds and sharp jagged lightning erupting in a gloomy dim room",
        "svg_icon": "sun",
    },
    {
        "index": 2,
        "pillar": "Nghệ Thuật Lắng Nghe",
        "title": "Nghe Để Thấu Hiểu vs. Nghe Để Phán Xét & Cắt Lời",
        "right_label": "TRÊN DÒNG KẺ • LẮNG NGHE THẤU CẢM",
        "right_quote": "Tôi đặt điện thoại xuống, nhìn vào mắt người đối diện và nghe trọn cả những điều chưa kịp nói.",
        "right_traits": [
            "Cất điện thoại, hướng ánh mắt ấm áp trọn vẹn về người nói",
            "Lắng nghe hết câu rồi mới hỏi lại để xác nhận đúng ý",
            "Nhìn thấy nỗi lo ẩn sau lời nói thay vì chỉ bắt bẻ câu chữ",
        ],
        "left_label": "DƯỚI DÒNG KẺ • NGHE ĐỂ PHẢN BÁC",
        "left_quote": "Thôi khỏi kể nữa, tôi biết thừa anh định nói gì rồi — làm như tôi bảo mới đúng!",
        "left_traits": [
            "Vừa nghe vừa lướt điện thoại hoặc chuẩn bị sẵn lời cãi lại",
            "Liên tục ngắt lời, áp kinh nghiệm cũ lên câu chuyện của người khác",
            "Khiến người thân và đồng nghiệp dần khép lòng không muốn chia sẻ",
        ],
        "summary_lines": [
            "Con người cần được thấu hiểu trước khi sẵn sàng tiếp nhận bất kỳ lời khuyên nào.",
            "Lắng nghe trọn vẹn là món quà EQ đắt giá nhất giúp bạn chạm vào trái tim người đối diện mà không tốn một đồng.",
        ],
        "coach_insight": "Con người cần được thấu hiểu trước khi sẵn sàng tiếp nhận bất kỳ lời khuyên nào. Lắng nghe trọn vẹn là món quà EQ đắt giá nhất giúp bạn chạm vào trái tim người đối diện mà không tốn một đồng.",
        "vrace_action": "Tối nay, dành trọn 10 phút đặt điện thoại sang phòng khác và lắng nghe người thân kể chuyện mà không ngắt lời hay dạy bảo.",
        "ai_prompt": "Người thân của tôi đang chia sẻ nỗi lo về [Vấn đề]. Hãy gợi ý giúp tôi 3 câu phản hồi thể hiện sự lắng nghe thấu cảm sâu sắc mà không mang tính phán xét hay áp đặt.",
        "right_visual": "Warm sunlit cafe table where a smiling Vietnamese woman age 46 leans in attentively with kind eyes, phone set aside, golden warm light connecting two people in deep understanding",
        "left_visual": "Cold gray dim office where a distracted middle-aged person stares at their phone while raising a dismissive hand to interrupt a frustrated speaker across the desk",
        "svg_icon": "users",
    },
    {
        "index": 3,
        "pillar": "Kết Nối Con Gen Z / Alpha",
        "title": "Làm Người Bạn Lớn Đồng Hành vs. Áp Đặt & So Sánh Con",
        "right_label": "TRÊN DÒNG KẺ • ĐỒNG HÀNH TÔN TRỌNG",
        "right_quote": "Bố mẹ tin vào hành trình riêng của con — bất cứ khi nào con cần, nhà luôn là bến đỗ bình an!",
        "right_traits": [
            "Hỏi cảm nhận của con trước khi đưa ra góc nhìn gợi ý",
            "Công nhận nỗ lực nhỏ của con thay vì so sánh với con nhà người ta",
            "Cùng con học công nghệ AI để xóa nhòa khoảng cách thế hệ",
        ],
        "left_label": "DƯỚI DÒNG KẺ • KIỂM SOÁT & SO SÁNH",
        "left_quote": "Nhìn con nhà người ta kìa! Bố mẹ ăn muối nhiều hơn con ăn cơm, cứ nghe lời là sướng!",
        "left_traits": [
            "Dùng sự so sánh làm con tổn thương lòng tự trọng và thu mình",
            "Nhân danh tình thương để kiểm soát từng lựa chọn của con",
            "Biến mỗi bữa cơm gia đình thành phiên tòa tra hỏi điểm số",
        ],
        "summary_lines": [
            "Thế hệ con cái ngày nay không cần cha mẹ hoàn hảo, các con cần cha mẹ biết lắng nghe và tôn trọng.",
            "Khi bạn chuyển từ vai người phán xét sang người bạn lớn đồng hành, con sẽ tự tìm về tâm sự cùng bạn.",
        ],
        "coach_insight": "Thế hệ con cái ngày nay không cần cha mẹ hoàn hảo, các con cần cha mẹ biết lắng nghe và tôn trọng. Khi bạn chuyển từ vai người phán xét sang người bạn lớn đồng hành, con sẽ tự tìm về tâm sự cùng bạn.",
        "vrace_action": "Hôm nay, hãy nhờ con chỉ cho bạn 1 tính năng nhỏ trên điện thoại hoặc AI và khen ngợi con thật chân thành.",
        "ai_prompt": "Con tôi [Tuổi] tuổi đang ít nói chuyện với cha mẹ vì khác biệt quan điểm về [Chủ đề]. Hãy giúp tôi viết 3 câu mở lời ấm áp, tôn trọng để hai thế hệ xích lại gần nhau.",
        "right_visual": "Joyful Vietnamese parents aged 48 sitting side by side with their teenage child on a sunlit balcony, laughing warmly over a laptop together with golden afternoon glow",
        "left_visual": "Tense dim gray living room where a stern parent points a finger lecturing while a sad teenager looks down with headphones on, cold distant shadows between them",
        "svg_icon": "heart",
    },
    {
        "index": 4,
        "pillar": "Hòa Giải Vợ Chồng",
        "title": "Cùng Giải Quyết Vấn Đề vs. Tranh Đúng Sai & Chiến Tranh Lạnh",
        "right_label": "TRÊN DÒNG KẺ • CHUNG MỘT CHIẾN TUYẾN",
        "right_quote": "Vấn đề nằm ở phía trước, còn hai vợ chồng mình đứng cùng một phía để thương nhau và gỡ rối!",
        "right_traits": [
            "Dùng đại từ 'chúng mình' thay vì đổ lỗi 'tại anh / tại em'",
            "Tạm dừng 15 phút uống nước khi căng thẳng, hẹn nói tiếp lúc dịu lại",
            "Ưu tiên hạnh phúc gia đình cao hơn cái tôi muốn thắng tranh cãi",
        ],
        "left_label": "DƯỚI DÒNG KẺ • THẮNG LÝ THUA TÌNH",
        "left_quote": "Lần nào cũng là lỗi của anh! Tôi đúng rành rành ra đấy, đừng hòng tôi nói chuyện trước!",
        "left_traits": [
            "Lôi chuyện cũ nhiều năm trước ra chì chiết mỗi khi bất đồng",
            "Chiến tranh lạnh nhiều ngày khiến không khí cả nhà ngột ngạt",
            "Cố cãi thắng cho hả giận nhưng làm nguội lạnh trái tim bạn đời",
        ],
        "summary_lines": [
            "Trong hôn nhân, nếu một người cố thắng bằng lý lẽ thì cả hai cùng thua về tình cảm.",
            "EQ cao trong gia đình là biết chủ động hạ giọng trước — không phải vì yếu thế, mà vì trân quý mái ấm hơn cái tôi.",
        ],
        "coach_insight": "Trong hôn nhân, nếu một người cố thắng bằng lý lẽ thì cả hai cùng thua về tình cảm. EQ cao trong gia đình là biết chủ động hạ giọng trước — không phải vì yếu thế, mà vì trân quý mái ấm hơn cái tôi.",
        "vrace_action": "Tối nay, pha hai tách trà ấm hoặc nắm tay bạn đời đi bộ 15 phút và nói một câu cảm ơn điều nhỏ bé bạn đời đã làm.",
        "ai_prompt": "Vợ chồng tôi đang có chút căng thẳng về việc [Chủ đề]. Hãy giúp tôi soạn 1 lời mở đầu mềm mỏng, chân thành theo tinh thần 'cùng một chiến tuyến' để hai người dễ mở lòng nói chuyện lại.",
        "right_visual": "Warm sunlit kitchen table where a middle-aged Vietnamese husband and wife aged 50 hold hands across two warm teacups, smiling gently in peaceful golden light",
        "left_visual": "Cold gray dim living room where a middle-aged couple sit turned away from each other at opposite ends of a couch with a frosty icy shadow wall between them",
        "svg_icon": "sparkles",
    },
    {
        "index": 5,
        "pillar": "Đón Nhận Góp Ý",
        "title": "Đón Nhận Để Trưởng Thành vs. Tự Ái Phòng Thủ & Đổ Lỗi",
        "right_label": "TRÊN DÒNG KẺ • TÂM THẾ CẦU THỊ",
        "right_quote": "Cảm ơn bạn đã góp ý thẳng thắn — đây là góc nhìn quý giúp tôi làm tốt hơn ngay hôm nay!",
        "right_traits": [
            "Tách biệt góp ý về công việc khỏi giá trị cá nhân của mình",
            "Ghi chép lại điểm hợp lý và cảm ơn người đã dám nói thật",
            "Biến lời phê bình thành đòn bẩy nâng cấp năng lực vượt trội",
        ],
        "left_label": "DƯỚI DÒNG KẺ • TỰ ÁI PHÒNG THỦ",
        "left_quote": "Tôi làm nghề này 20 năm rồi, cần gì người khác chỉ dạy — toàn soi mói kiếm chuyện!",
        "left_traits": [
            "Ngụy biện, đổ lỗi cho hoàn cảnh ngay khi bị nhắc điểm chưa tốt",
            "Đóng cửa tâm trí, để cái tôi tuổi tác ngăn cản sự tiến bộ",
            "Giận lây người góp ý khiến xung quanh chỉ còn lời khen xã giao",
        ],
        "summary_lines": [
            "Lời khen giúp bạn vui trong chốc lát, nhưng lời góp ý chân thành giúp bạn trưởng thành suốt nhiều năm.",
            "Cái tôi càng nhỏ lại thì trí tuệ càng mở rộng — người bản lĩnh nhất là người bình thản lắng nghe khuyết điểm của mình.",
        ],
        "coach_insight": "Lời khen giúp bạn vui trong chốc lát, nhưng lời góp ý chân thành giúp bạn trưởng thành suốt nhiều năm. Cái tôi càng nhỏ lại thì trí tuệ càng mở rộng — người bản lĩnh nhất là người bình thản lắng nghe khuyết điểm của mình.",
        "vrace_action": "Khi nhận một lời góp ý hôm nay, hãy mỉm cười nói 'Cảm ơn góc nhìn của bạn, để mình xem kỹ lại nhé!' thay vì giải thích ngay.",
        "ai_prompt": "Tôi vừa nhận được lời phê bình khá thẳng từ đồng nghiệp/sếp: [Nội dung]. Hãy giúp tôi lọc ra 2 bài học thực sự hữu ích và gợi ý cách phản hồi thật chuyên nghiệp, điềm tĩnh.",
        "right_visual": "Confident smiling Vietnamese professional age 50 holding a golden glowing notebook, gracefully accepting helpful insights from a colleague in a bright sunlit emerald studio",
        "left_visual": "Defensive middle-aged person crossing arms tightly behind a heavy gray concrete shield in a dim office, turning away from helpful feedback notes",
        "svg_icon": "shield",
    },
    {
        "index": 6,
        "pillar": "Sức Mạnh Lời Khen",
        "title": "Khen Chân Thành Đúng Lúc vs. Tiết Kiệm Khen, Chỉ Nhớ Lỗi",
        "right_label": "TRÊN DÒNG KẺ • GHI NHẬN TỬ TẾ",
        "right_quote": "Tôi nhìn thấy và gọi tên cụ thể từng nỗ lực của người quanh mình để tiếp thêm ánh sáng cho họ!",
        "right_traits": [
            "Khen cụ thể vào hành động và sự tận tâm, không khen sáo rỗng",
            "Ghi nhận ngay lập tức trong ngày thay vì giữ kín trong lòng",
            "Tạo bầu không khí ấm áp khiến mọi người tự giác cống hiến hơn",
        ],
        "left_label": "DƯỚI DÒNG KẺ • KÍNH LÚP SOI LỖI",
        "left_quote": "Làm tốt là trách nhiệm hiển nhiên rồi, khen nhiều lại sinh kiêu — sai đâu phải chỉnh ngay!",
        "left_traits": [
            "Làm 9 việc tốt lặng thinh, sai 1 việc nhỏ nhắc đi nhắc lại",
            "Ngại nói lời cảm ơn với vợ chồng, con cái và đồng đội thân cận",
            "Vô tình dập tắt ngọn lửa nhiệt huyết của người bên cạnh",
        ],
        "summary_lines": [
            "Cây xanh cần ánh nắng để lớn lên, còn con người cần sự ghi nhận chân thành để tỏa sáng.",
            "Một lời khen đúng lúc, cụ thể và thật tâm có sức mạnh chuyển hóa mạnh gấp trăm lần lời chê bai.",
        ],
        "coach_insight": "Cây xanh cần ánh nắng để lớn lên, còn con người cần sự ghi nhận chân thành để tỏa sáng. Một lời khen đúng lúc, cụ thể và thật tâm có sức mạnh chuyển hóa mạnh gấp trăm lần lời chê bai.",
        "vrace_action": "Ngay hôm nay, hãy gửi 3 lời khen thật cụ thể cho 1 người thân, 1 đồng nghiệp và 1 đồng đội Vrace trên Zalo.",
        "ai_prompt": "Tôi muốn gửi một lời khen chân thành, tự nhiên (không sến súa) cho [vợ/chồng/con/đồng nghiệp] vì họ vừa làm việc [Mô tả]. Hãy gợi ý 3 cách diễn đạt ấm áp nhất.",
        "right_visual": "Radiant Vietnamese leader age 50 warmly applauding and giving an encouraging thumbs-up to a beaming colleague under golden sunlight, glowing warm sparkles of appreciation",
        "left_visual": "Stern gray-toned person peering grimly through a dark magnifying glass at a single tiny ink spot on a clean sheet while ignoring golden stars beside it",
        "svg_icon": "trophy",
    },
    {
        "index": 7,
        "pillar": "Ranh Giới Lành Mạnh",
        "title": "Nói 'Không' Tử Tế & Thanh Thản vs. Cả Nể Rồi Oán Trách",
        "right_label": "TRÊN DÒNG KẺ • RANH GIỚI RÕ RÀNG",
        "right_quote": "Tôi từ chối những việc vượt quá nguồn lực một cách lịch sự để giữ trọn chất lượng cho điều quan trọng!",
        "right_traits": [
            "Từ chối sớm, rõ ràng, ấm áp mà không cần viện cớ vòng vo",
            "Gợi ý phương án thay thế nếu có thể mà vẫn bảo vệ thời gian",
            "Giữ tâm trí nhẹ nhõm, không mang cảm giác áy náy hay bực dọc",
        ],
        "left_label": "DƯỚI DÒNG KẺ • CẢ NỂ ÔM ĐỒM",
        "left_quote": "Ngại từ chối sợ mất lòng... đành gật đầu nhận đại rồi tối về thức khuya vừa làm vừa ấm ức!",
        "left_traits": [
            "Nói 'có' với tất cả mọi người nhưng nói 'không' với sức khỏe mình",
            "Cố gồng làm cho xong trong tâm trạng mệt mỏi và oán thầm",
            "Tích tụ áp lực kéo dài rồi bùng nổ vô cớ với người trong nhà",
        ],
        "summary_lines": [
            "Từ chối khéo léo không phải là ích kỷ — đó là sự tôn trọng thời gian của chính bạn và sự trung thực với người khác.",
            "Người biết đặt ranh giới rõ ràng luôn được nể trọng hơn người cả nể rồi kiệt sức.",
        ],
        "coach_insight": "Từ chối khéo léo không phải là ích kỷ — đó là sự tôn trọng thời gian của chính bạn và sự trung thực với người khác. Người biết đặt ranh giới rõ ràng luôn được nể trọng hơn người cả nể rồi kiệt sức.",
        "vrace_action": "Lịch sự từ chối 1 cuộc hẹn hoặc đầu việc không thực sự cần thiết trong tuần này để giữ trọn giờ ngủ sớm và chạy bộ 5h30.",
        "ai_prompt": "Tôi cần từ chối một lời mời/nhờ vả [Mô tả] mà vẫn giữ mối quan hệ tốt đẹp, lịch sự và không gây mất lòng. Hãy viết giúp tôi 3 mẫu câu từ chối thật khéo léo.",
        "right_visual": "Poised serene Vietnamese woman age 47 standing gracefully in a sunlit garden with a polite warm smile and gentle open palm boundary, surrounded by calm golden space",
        "left_visual": "Overwhelmed middle-aged Vietnamese worker buried under a towering wobbling stack of gray boxes and ringing phones in a dim cramped corridor",
        "svg_icon": "scale",
    },
    {
        "index": 8,
        "pillar": "Ái Ngữ Chữa Lành",
        "title": "Nói Lời Ái Ngữ Nâng Đỡ vs. Phóng Lời Sắc Nhọn Tổn Thương",
        "right_label": "TRÊN DÒNG KẺ • LỜI NÓI CHỮA LÀNH",
        "right_quote": "Lời nói của tôi mang theo sự thật, sự tử tế và niềm tin — nói ra để xây dựng, không để hạ bệ!",
        "right_traits": [
            "Nói sự thật bằng tông giọng dịu dàng giúp người nghe dễ mở lòng",
            "Dùng ngôn từ tích cực truyền hy vọng khi người khác vấp ngã",
            "Luôn kiểm tra 3 lọc trước khi nói: Đúng không? Tốt không? Cần không?",
        ],
        "left_label": "DƯỚI DÒNG KẺ • LỜI NÓI SÁT THƯƠNG",
        "left_quote": "Tính tôi thẳng ruột ngựa, có sao nói vậy — ai chạnh lòng ráng chịu!",
        "left_traits": [
            "Nhầm lẫn giữa 'sống thẳng thắn' với 'nói năng thiếu tế nhị'",
            "Châm biếm, mỉa mai khiến người nghe tổn thương sâu sắc nhiều năm",
            "Gieo năng lượng nặng nề mỗi lần bước vào cuộc trò chuyện",
        ],
        "summary_lines": [
            "Sự thẳng thắn không đi kèm lòng tử tế dễ trở thành sự tàn nhẫn.",
            "Lời nói giống như hạt giống: gieo lời ái ngữ nâng đỡ, bạn sẽ gặt hái cả một khu vườn yêu thương và quý nhân.",
        ],
        "coach_insight": "Sự thẳng thắn không đi kèm lòng tử tế dễ trở thành sự tàn nhẫn. Lời nói giống như hạt giống: gieo lời ái ngữ nâng đỡ, bạn sẽ gặt hái cả một khu vườn yêu thương và quý nhân.",
        "vrace_action": "Hôm nay, thay 1 câu phàn nàn quen miệng bằng 1 lời động viên ấm áp dành cho người đang gặp khó khăn quanh bạn.",
        "ai_prompt": "Tôi cần góp ý một sự thật khá nhạy cảm với [Đối tượng] về việc [Vấn đề]. Hãy giúp tôi diễn đạt lại bằng ngôn từ ái ngữ: vẫn rõ ràng sự thật nhưng cực kỳ tế nhị và nâng đỡ.",
        "right_visual": "Gentle smiling Vietnamese person age 50 speaking warmly as glowing golden flower petals and soft sunbeams float toward a comforted friend in a bright peaceful park",
        "left_visual": "Harsh frowning person in a cold slate-gray room speaking sharp dark thorny arrows that make a listener shrink back in dim shadows",
        "svg_icon": "book",
    },
    {
        "index": 9,
        "pillar": "Giao Tiếp Số & Zalo",
        "title": "Nhắn Tin Ấm Áp, Gọi Khi Cần vs. Cãi Nhau Qua Tin Nhắn",
        "right_label": "TRÊN DÒNG KẺ • GIAO TIẾP SỐ TINH TẾ",
        "right_quote": "Chuyện quan trọng hay dễ hiểu lầm thì nhấc máy gọi 2 phút — giọng nói ấm áp hóa giải mọi khoảng cách!",
        "right_traits": [
            "Chủ động gọi điện khi thấy tin nhắn bắt đầu có dấu hiệu căng thẳng",
            "Đọc lại tin nhắn 1 lần trước khi bấm gửi để giữ giọng điệu ôn hòa",
            "Dùng AI trau chuốt email và tin nhắn công việc rõ ràng, lịch thiệp",
        ],
        "left_label": "DƯỚI DÒNG KẺ • HIỂU LẦM QUA MÀN HÌNH",
        "left_quote": "Nhắn tin cộc lốc, thả dấu chấm lạnh tanh rồi bấm gửi liên thanh trong lúc đang bực!",
        "left_traits": [
            "Suy diễn tiêu cực giọng điệu của người khác qua vài dòng chữ khô khan",
            "Tranh luận dài hàng chục tin nhắn trên nhóm Zalo gây mất hòa khí",
            "Bấm gửi lúc nửa đêm khi cảm xúc tiêu cực đang lên đỉnh điểm",
        ],
        "summary_lines": [
            "Tin nhắn không truyền tải được ánh mắt và tông giọng — 70% hiểu lầm thời đại số đến từ những dòng chữ đọc vội.",
            "Quy tắc vàng EQ số: Chuyện vui nhắn tin lưu niệm, chuyện căng thẳng nhất định gọi điện hoặc gặp mặt trao đổi.",
        ],
        "coach_insight": "Tin nhắn không truyền tải được ánh mắt và tông giọng — 70% hiểu lầm thời đại số đến từ những dòng chữ đọc vội. Quy tắc vàng EQ số: Chuyện vui nhắn tin lưu niệm, chuyện căng thẳng nhất định gọi điện hoặc gặp mặt trao đổi.",
        "vrace_action": "Nếu hôm nay có cuộc trao đổi tin nhắn kéo dài quá 5 lượt mà chưa rõ ý, hãy gọi điện trực tiếp 2 phút với nụ cười trên môi.",
        "ai_prompt": "Tôi định gửi tin nhắn/email này: [Dán nội dung nháp]. Hãy giúp tôi kiểm tra xem giọng điệu có bị cứng nhắc hay dễ gây hiểu lầm không, và viết lại 1 phiên bản rõ ràng, ấm áp, chuyên nghiệp hơn.",
        "right_visual": "Smiling Vietnamese adult age 48 happily making a warm voice call by a sunlit window, golden soundwaves glowing softly in a bright calm room",
        "left_visual": "Anxious person hunched over a glowing harsh blue phone screen in a dark gray room, surrounded by tangled chaotic jagged chat bubbles and storm clouds",
        "svg_icon": "cpu",
    },
    {
        "index": 10,
        "pillar": "Chuyển Hóa Áp Lực",
        "title": "Xả Van Cảm Xúc Đúng Cách vs. Mang Cơn Giận Về Nhà",
        "right_label": "TRÊN DÒNG KẺ • NGHI THỨC XẢ ÁP",
        "right_quote": "Trước khi mở cửa bước vào nhà, tôi bỏ lại mọi bụi bặm công việc bên ngoài để mang bình an về cho gia đình!",
        "right_traits": [
            "Chạy bộ Vrace sáng sớm hoặc đi bộ 15 phút để giải tỏa hormone căng thẳng",
            "Dành 3 phút hít thở tĩnh lặng trước thềm nhà trước khi bước vào",
            "Chia sẻ nhẹ nhàng 'Hôm nay anh hơi mệt, cho anh nghỉ 10 phút nhé'",
        ],
        "left_label": "DƯỚI DÒNG KẺ • TRÚT GIẬN NGƯỜI THÂN",
        "left_quote": "Ngoài cơ quan cười nói nhịn nhục cả ngày, về đến nhà thấy hơi bừa bộn là quát ầm lên!",
        "left_traits": [
            "Dồn nén ức chế nơi làm việc rồi trút hết lên vợ chồng, con cái",
            "Gây tổn thương cho chính những người yêu thương mình vô điều kiện",
            "Biến ngôi nhà đáng lẽ là nơi chữa lành thành vùng áp thấp",
        ],
        "summary_lines": [
            "Đừng dành sự lịch sự cho người lạ ngoài đường rồi lại dành cơn nóng giận cho người thân trong nhà.",
            "Một nghi thức chuyển trạng thái 3 phút trước cửa nhà sẽ bảo vệ trọn vẹn nụ cười của cả gia đình bạn mỗi tối.",
        ],
        "coach_insight": "Đừng dành sự lịch sự cho người lạ ngoài đường rồi lại dành cơn nóng giận cho người thân trong nhà. Một nghi thức chuyển trạng thái 3 phút trước cửa nhà sẽ bảo vệ trọn vẹn nụ cười của cả gia đình bạn mỗi tối.",
        "vrace_action": "Chiều nay trước khi mở cửa vào nhà, dừng lại 60 giây hít thở sâu, thả lỏng vai và nở 1 nụ cười nhẹ rồi mới bước vào.",
        "ai_prompt": "Hôm nay công việc của tôi rất áp lực vì [Lý do]. Hãy hướng dẫn tôi bài tập xả căng thẳng nhanh 5 phút trước khi về nhà để không mang năng lượng nặng nề lên gia đình.",
        "right_visual": "Peaceful Vietnamese father age 48 smiling brightly as he hangs up his work briefcase outside a sunlit doorway and steps into a warm golden embrace with his happy family",
        "left_visual": "Stressed exhausted man carrying a dark heavy raincloud over his head right through the front door into a cold shadowy hallway while family members look startled",
        "svg_icon": "flame",
    },
    {
        "index": 11,
        "pillar": "Hiếu Hạnh & Kiên Nhẫn",
        "title": "Kiên Nhẫn Với Cha Mẹ Già vs. Gắt Gỏng Vì Bận Rộn",
        "right_label": "TRÊN DÒNG KẺ • HIẾU HẠNH TỈNH THỨC",
        "right_quote": "Ngày xưa cha mẹ kiên nhẫn dạy ta từng tiếng nói — nay ta dịu dàng nghe cha mẹ kể chuyện trăm lần không chán!",
        "right_traits": [
            "Trả lời chậm rãi, nhẹ nhàng khi cha mẹ hỏi lặp lại câu chuyện cũ",
            "Gọi điện hỏi thăm vài phút mỗi ngày thay vì đợi dịp lễ mới về",
            "Trân trọng từng bữa cơm, từng nụ cười khi cha mẹ còn khỏe mạnh",
        ],
        "left_label": "DƯỚI DÒNG KẺ • VỘI VÃ & GẮT GỎNG",
        "left_quote": "Con đã nói mấy lần rồi mà bố mẹ cứ quên suốt, con đang bận lắm!",
        "left_traits": [
            "Mất kiên nhẫn khi cha mẹ thao tác chậm trên điện thoại hay hay quên",
            "Cắt ngang cuộc gọi của cha mẹ vì mải cuốn theo guồng quay công việc",
            "Để lại nỗi ân hận khôn nguôi khi thời gian không chờ đợi ai",
        ],
        "summary_lines": [
            "Cha mẹ già đi mỗi ngày giống như ngọn đèn trước gió — sự kiên nhẫn của bạn lúc này là liều thuốc bổ quý nhất.",
            "Tiền bạc chỉ mua được thuốc men, còn giọng nói dịu dàng và thời gian hiện diện mới nuôi dưỡng trái tim cha mẹ.",
        ],
        "coach_insight": "Cha mẹ già đi mỗi ngày giống như ngọn đèn trước gió — sự kiên nhẫn của bạn lúc này là liều thuốc bổ quý nhất. Tiền bạc chỉ mua được thuốc men, còn giọng nói dịu dàng và thời gian hiện diện mới nuôi dưỡng trái tim cha mẹ.",
        "vrace_action": "Tối nay, gọi video hoặc ngồi bên cha mẹ 10 phút, hỏi một câu thật ấm áp về sức khỏe và lắng nghe trọn vẹn bằng nụ cười.",
        "ai_prompt": "Bố mẹ tôi đã lớn tuổi, hay hỏi đi hỏi lại và đôi khi khó tính khiến tôi dễ sốt ruột khi đang bận. Hãy gợi ý cho tôi 3 cách giữ tâm thế dịu dàng và 5 câu chuyện ấm áp dễ khơi gợi niềm vui cho cha mẹ.",
        "right_visual": "Heartwarming golden sunlit porch where a smiling Vietnamese adult age 48 gently pours warm tea and listens patiently to happy elderly Vietnamese parents laughing warmly",
        "left_visual": "Dim cool gray room where a hurried stressed adult checks a wristwatch impatiently while an elderly parent sits quietly with a sad expression",
        "svg_icon": "gift",
    },
    {
        "index": 12,
        "pillar": "Lãnh Đạo EQ Kỷ Nguyên AI",
        "title": "Truyền Cảm Hứng Bằng Điềm Tĩnh vs. Điều Khiển Bằng Quyền Lực",
        "right_label": "TRÊN DÒNG KẺ • LÃNH ĐẠO TỬ TẾ xAI",
        "right_quote": "Máy móc có thể tính toán siêu tốc, nhưng chỉ trái tim ấm áp và EQ cao mới gắn kết và truyền lửa cho con người!",
        "right_traits": [
            "Lãnh đạo bằng sự gương mẫu 5h30 sáng, minh bạch và lòng tin cậy",
            "Dùng AI xử lý số liệu nhanh để dành trọn thời gian chăm lo con người",
            "Lan tỏa năng lượng bình an giúp đồng đội tự tin phát huy tài năng",
        ],
        "left_label": "DƯỚI DÒNG KẺ • QUẢN LÝ BẰNG ÁP LỰC",
        "left_quote": "Ở đây tôi là cấp trên, cứ làm đúng lệnh đi — không cần bàn luận nhiều!",
        "left_traits": [
            "Dùng nỗi sợ và quát mắng khiến đội nhóm làm việc đối phó",
            "Chỉ chú tâm vào chỉ tiêu mà quên mất cảm xúc của người thực thi",
            "Càng nắm chặt quyền lực càng cô độc và cạn kiệt nguồn sáng tạo",
        ],
        "summary_lines": [
            "Trong kỷ nguyên AI, kiến thức và tốc độ máy móc đều làm rất giỏi — lợi thế tối thượng của con người chính là Trí Tuệ Cảm Xúc (EQ).",
            "Khi bạn kết hợp trái tim tử tế, sự điềm tĩnh sâu sắc với đòn bẩy xAI, bạn trở thành người dẫn đường ai cũng muốn đồng hành.",
        ],
        "coach_insight": "Trong kỷ nguyên AI, kiến thức và tốc độ máy móc đều làm rất giỏi — lợi thế tối thượng của con người chính là Trí Tuệ Cảm Xúc (EQ). Khi bạn kết hợp trái tim tử tế, sự điềm tĩnh sâu sắc với đòn bẩy xAI, bạn trở thành người dẫn đường ai cũng muốn đồng hành.",
        "vrace_action": "Viết xuống 1 điều tử tế bạn cam kết làm cho đội nhóm hoặc cộng đồng ngày mai và chia sẻ năng lượng tích cực lên nhóm Zalo!",
        "ai_prompt": "Tôi đang dẫn dắt một nhóm nhỏ/gia đình gồm [Số người]. Hãy giúp tôi soạn 1 thông điệp đầu tuần ngắn gọn, giàu trí tuệ cảm xúc (EQ), truyền cảm hứng đoàn kết và chủ động ứng dụng AI.",
        "right_visual": "Inspiring calm Vietnamese mentor age 52 standing in a radiant golden sunlit amphitheater guiding a smiling united team with glowing golden bridges and emerald horizon",
        "left_visual": "Isolated tense boss standing behind a towering cold gray podium shouting down at weary dim silhouettes under heavy slate-gray storm clouds",
        "svg_icon": "compass",
    },
]

DECK = {
    "title": "12 Tương Phản Trí Tuệ Cảm Xúc (EQ) & Giao Tiếp Tỉnh Thức Kỷ Nguyên AI",
    "subtitle": "Ảnh khổ ngang chia Trên/Dưới • Chữ tương ứng ngang hàng • Giải thích chung căn giữa • Mỗi ý quan trọng 1 dòng rành mạch",
    "author": "Nguyễn Anh Tuấn (Tuấn Tử Tế) • Kiến Tạo Cuộc Sống xAI",
    "split_axis": "horizontal",
    "items": EQ_COMM_12_ITEMS,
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
    (TRAINERS_ROOT / "CHAY_KTCS_12_TUONG_PHAN_EQ_GIAO_TIEP.bat").write_text(bat_content, encoding="utf-8")


def main() -> None:
    # 1. Tạo khung HTML + JSON + AntV Spec ban đầu
    build_lecture_bundle(DECK, OUT_DIR, flow_style="above_below_line")
    print(f"[Build] Initial bundle ready at: {OUT_DIR}", flush=True)

    # 2. Render song song 12 tranh tương phản chia Trên/Dưới qua Google Flow CDP đa cổng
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

    # 3. Đóng gói lại HTML cuối cùng gắn đủ 12 ảnh WebP/PNG thật
    out_html = build_lecture_bundle(DECK, OUT_DIR, flow_style="above_below_line")
    write_launcher_bats()
    _register_in_catalog(OUT_DIR.name, DECK)

    # 4. Đồng bộ Kho Tất Cả Phiên Bản Bài Giảng
    try:
        sync_all_versions_archive()
        print("[Archive] Synced 00_KHO_TAT_CA_PHIEN_BAN_BAI_GIANG", flush=True)
    except Exception as exc:
        print(f"[Archive] Warning: {exc}", flush=True)

    ok_cnt = sum(1 for r in results if r.get("status") in ("ok", "cached"))
    print(f"COMPLETED: {ok_cnt}/{len(results)} illustrations | HTML: {out_html}", flush=True)


if __name__ == "__main__":
    main()

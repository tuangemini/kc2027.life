---
name: dong-gop-cong-dong
description: Quy trình chuẩn giúp học viên Diamond xAI 2027 đóng gói ứng dụng tự sáng tạo trong ngăn 03_SANG_TAO_CUA_TOI lên ngăn 02_KHO_UNG_DUNG, tự soi đèn bảo mật 3 lớp, ghi danh tác giả và sinh lại catalog.json cho Siêu Thị Ứng Dụng kc2027.life.
---

# KỸ NĂNG ĐÓNG GÓP CỘNG ĐỒNG DIAMOND xAI 2027

Khi học viên nói *"hãy đóng gói ứng dụng của tôi để chia sẻ cho cộng đồng"* hoặc gọi `/dong-gop-cong-dong`, thực hiện tuần tự các bước sau:

1. **Kiểm tra nguồn ứng dụng trong `03_SANG_TAO_CUA_TOI/`:**
   - Hỏi rõ tên ứng dụng, nỗi đau thực tế được giải quyết và kết quả đạt được (viết theo phép đối `Từ ... sang ...`), ước tính số giờ tiết kiệm mỗi tuần, nhóm trụ cột (`Thân`, `Tâm` hoặc `Trí`), và tên tác giả ghi danh.
2. **Làm sạch & Di động hóa sang `02_KHO_UNG_DUNG/<slug-ung-dung>/`:**
   - Chép mã nguồn sạch sang `02_KHO_UNG_DUNG/<slug-ung-dung>/`.
   - **Bắt buộc thay mọi đường dẫn cứng** (`C:\Users\...`) sang đường dẫn động dùng `01_LOI_CHUAN/lib/ktcs_portable_core.py` (`get_ktcs_paths()`).
   - Loại bỏ hoàn toàn `.env`, `.db`, `.sqlite`, hồ sơ Chrome, và file `>25MB` hoặc video `.mp4/.wav`.
   - Tạo sẵn `config.mau.json`, `.env.example`, `README.md` và tệp `app.json` chuẩn:
     ```json
     {
       "id": "ten-ngan-gon",
       "slug": "ten-ngan-gon",
       "name": "Tên Ứng Dụng Rõ Nghĩa",
       "icon": "✨",
       "pillar": "Trí",
       "tier": "Public",
       "quality_badge": "Cộng Đồng Đóng Góp",
       "pain_to_result": "Từ ... sang ...",
       "description": "Mô tả dễ hiểu cho người đi làm 38–58 tuổi.",
       "hours_saved_per_week": 3,
       "author": "Tên Tác Giả • Diamond xAI 2027",
       "entry_file": "README.md",
       "install_prompt": "Hãy mở ứng dụng 02_KHO_UNG_DUNG/ten-ngan-gon/ và hướng dẫn tôi chạy bước đầu tiên an toàn trên Windows CPU-only."
     }
     ```
3. **Chạy Cổng Soi Đèn Bảo Mật 3 Lớp (BẮT BUỘC):**
   - Chạy `python "01_LOI_CHUAN/scripts/1218_Soi_Den_Bao_Mat_V01.py" --target . --strict-portable`.
   - Phải đạt **0 rò rỉ mật khẩu Chrome, 0 API key/token, 0 tệp >25MB**.
4. **Sinh lại `catalog.json`:**
   - Chạy `python "01_LOI_CHUAN/scripts/1218_Sinh_Catalog_Json_V01.py" --target .`.
5. **Chia sẻ an toàn:**
   - Thông báo kết quả kiểm chứng, tôn vinh tên tác giả và hướng dẫn học viên gửi thư mục `02_KHO_UNG_DUNG/<slug-ung-dung>/` (hoặc tạo Pull Request) lên cộng đồng `kc2027.life`.

---
name: tim-va-trien-khai-app
description: Tự động tra cứu Danh Mục 3 Cửa (MANIFEST_TONG.json / catalog.json / CATALOG_AI_INDEX.md) của hệ sinh thái KTCS xAI (kc2027.life), đề xuất 2-3 ứng dụng sát nhất cho học viên 38-58 tuổi rồi nhân bản sang custom/ để triển khai an toàn khi được xác nhận.
---

# KỸ NĂNG: TÌM VÀ TRIỂN KHAI ỨNG DỤNG KTCS xAI (`tim-va-trien-khai-app`)

> Dành cho Google Antigravity của học viên Diamond xAI 2027 & cộng đồng Kiến Tạo Cuộc Sống xAI.

## 1. Nguồn dữ liệu 3 Cửa (Ưu tiên đọc theo thứ tự)
1. Cục bộ (nếu đã clone kho): `MANIFEST_TONG.json` và `catalog.json` tại gốc thư mục.
2. Trực tuyến công khai:
   - `https://kc2027.life/MANIFEST_TONG.json`
   - `https://kc2027.life/catalog.json`
   - `https://kc2027.life/CATALOG_AI_INDEX.md`

## 2. Quy trình Tự Đối Chiếu Kho Trước Khi Tạo Mới (Chống Trùng Lặp)
- Mỗi khi nhận bất kỳ yêu cầu nào từ học viên (`yeu-cau.html`, Telegram `@TuanTuTe_AI_bot`, hoặc GitHub Issue), **BẮT BUỘC** đối chiếu toàn bộ kho bằng `01_LOI_CHUAN/scripts/1218_Phan_Tich_Va_Dieu_Phoi_YeuCau_V01.py --analyze "<noi_dung_yeu_cau>"` trước khi viết dòng code đầu tiên:
  - **Độ khớp `>= 55%` (`NANG_CAP_APP_CU`):** Kho đã có sẵn ứng dụng trùng/sát → **tuyệt đối không tạo mới trùng lặp**, hãy nâng cấp tối ưu trực tiếp (nếu dùng riêng đặt trong `custom/`, nếu nâng cấp lõi chung thì mở nhánh `yc/...` + Pull Request).
  - **Độ khớp `35% – 54%` (`KE_THUA_MO_RONG`):** Kế thừa kiến trúc từ ứng dụng gần nhất (`ke_thua_tu`) để tạo biến thể mở rộng nhanh và đồng bộ.
  - **Độ khớp `< 35%` (`TAO_MOI_HOAN_TOAN`):** Khởi tạo hộp ứng dụng mới theo mã kế tiếp (`14-...`), tách chuẩn `core/` + `custom/`, chạy `1218_DanhMuc_3Cua_V01.py --build` + `1218_Soi_Den_Bao_Mat_V01.py` và mở Pull Request.

## 3. Quy trình 3 bước khi học viên mô tả nhu cầu bằng tiếng Việt đời thường

1. **Tra cứu không dấu & có dấu:**
   - Chuẩn hóa câu hỏi của học viên (bỏ dấu tiếng Việt, tách từ khóa đồng nghĩa).
   - So khớp với các trường `ten`, `noi_dau`, `nhom`, `tu_khoa_tim_kiem`, `che_do_chay` trong `MANIFEST_TONG.json` / `catalog.json`.
2. **Đề xuất gọn gàng 2–3 ứng dụng sát nhất:**
   - Trình bày ngắn gọn, thân thiện cho người 38–58 tuổi: tên ứng dụng, chuyển hóa *từ... sang...*, chế độ chạy (`WEB_INSTANT` / `WEB_TO_PC_HYBRID` / `PC_DESKTOP_APP`), tiết kiệm bao nhiêu giờ/tuần.
   - Nếu **chưa có ứng dụng khớp nhu cầu**, hướng dẫn học viên mở **https://kc2027.life/yeu-cau.html** (hoặc nhắn Telegram **https://t.me/TuanTuTe_AI_bot**) để gửi yêu cầu nhận mã `YC-XXXX`.
3. **Nhân bản sang `custom/` & Triển khai khi học viên xác nhận:**
   - Tuyệt đối **KHÔNG sửa trực tiếp** thư mục `core/` của ứng dụng gốc.
   - Sao chép cấu hình/kịch bản tùy biến sang `02_KHO_UNG_DUNG/<slug>/custom/` (hoặc `03_SANG_TAO_CUA_TOI/`) để bảo toàn khi chạy `Cap_Nhat_Loi_Khong_Xung_Dot.bat`.
   - Khóa bí mật (API key, token) chỉ đặt tại thư mục ngoài Git `KTCS_BI_MAT_CA_NHAN\`, tuyệt đối không ghi cứng vào mã nguồn.
   - Đảm bảo chạy mượt **Windows 11 CPU-only**, video nặng lưu tại `D:\Video\`, và giữ phím dừng khẩn cấp **`Ctrl + Shift + Q`**.

# HƯỚNG DẪN FORK & ĐỒNG BỘ DI SẢN CÁ NHÂN (`kc2027.life`)

- **Chủ sở hữu & chữ ký tác giả duy nhất:** XUÂN HOÀ XE ĐẦU KÉO
- **Kho gốc (Upstream):** https://github.com/tuangemini/kc2027.life

## Bước 1 — Fork trên trình duyệt
1. Mở https://github.com/tuangemini/kc2027.life bằng trình duyệt đã đăng nhập GitHub của bạn.
2. Nhấn nút **Fork** ở góc trên bên phải để tạo bản sao cá nhân `https://github.com/<ten-github-cua-ban>/kc2027.life`.

## Bước 2 — Quét bảo mật trước khi commit/push
Luôn chạy lệnh này trước mỗi lần lưu lên GitHub:
```powershell
py custom\kiem_tra_bao_mat.py
```
Kết quả bắt buộc: `"passed": true` và `"ktcs_bi_mat_ca_nhan_gitignored": true`.

## Bước 3 — Cấu hình remote `upstream` để đồng bộ lõi `core/`
```powershell
git remote add upstream https://github.com/tuangemini/kc2027.life.git
git remote set-url origin https://github.com/<ten-github-cua-ban>/kc2027.life.git
git remote -v
```

## Bước 4 — Cập nhật lõi mới mà không mất `custom/`
```powershell
git fetch upstream main
git merge upstream/main
```
## Bước 5 — Đóng góp ngược bản Việt hóa sạch về `kc2027.life`
Chỉ đóng góp các tệp sạch trong `custom/` (tuyệt đối KHÔNG kèm `KTCS_BI_MAT_CA_NHAN/`, `.env`, cookie, session, key, STK hay SĐT), giữ nguyên chữ ký tác giả duy nhất: **XUÂN HOÀ XE ĐẦU KÉO**.

```powershell
py custom\kiem_tra_bao_mat.py
git checkout -b viet-hoa-xuan-hoa-xe-dau-keo
git add custom/
git commit -m "Dong gop ban Viet hoa sach — XUÂN HOÀ XE ĐẦU KÉO"
git push origin viet-hoa-xuan-hoa-xe-dau-keo
```
Sau đó mở Pull Request từ Fork của bạn về https://github.com/tuangemini/kc2027.life.

---
*Chữ ký tác giả: **XUÂN HOÀ XE ĐẦU KÉO***

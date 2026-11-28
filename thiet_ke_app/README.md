# Thiết kế app Android "Né Kẹt" — dựng bằng HTML rồi đưa lên Figma

Figma: tệp "Lối Thông — app dẫn đường xe máy (thực tập)" (tên cũ, cần đổi thành Né Kẹt) (khóa tệp ghi trong sổ của Claude, không ghi ở đây).
3 trang (gói Starter tối đa 3): `01 · Nền tảng` (màu, chữ Lexend, icon, thành phần, nguyên tắc), `02 · Màn hình`
(5 màn), `03 · Xem trước: chủ đề Học viện Hàng không` (5 màn, người dùng KHÔNG chọn, chỉ để tham khảo). QĐ-038.

Mọi số trên màn hình là số THẬT lấy từ dịch vụ của API (`he_thong/api/dich_vu.py`), chuyến mẫu Chợ Bến Thành → ĐH Bách
khoa lúc 17:45 thứ Tư 25/11/2026. Nền bản đồ vẽ từ đồ thị OSM của đề tài + mức kẹt TomTom, không tải ô bản đồ nào.

Chạy lại (Git Bash, trong thư mục này; ~5 phút, cần dữ liệu tới ngày 25/11):

```
python lay_du_lieu.py ra/du_lieu.json                                   # 3 phương án, dẫn đường, tình trạng, dự báo
python tim_doi_tuyen.py ra/du_lieu.json ra/doi_tuyen.json               # lần đổi tuyến thật dọc tuyến
python ve_ban_do.py ra/du_lieu.json ra/doi_tuyen.json ra/nen           # 5 nền bản đồ 720×1600
python tinh_so.py ra/du_lieu.json ra/doi_tuyen.json ra/nen/vi_tri.json ra/so.json
python dung_html.py ra                                                  # ra/nen_tang.html, ra/man_hinh.html
python man_tim.py ra                                                    # ra/man_tim.html: màn 06 tìm, 07 vị trí (QĐ-042)
python chu_de_truong.py ra                                              # ra/truong.html
python xem.py ra/du_lieu.json                                           # in tóm tắt số liệu
```

Đưa lên Figma: `html_to_figma` với `cssSelector` `.bang` (nền tảng) hoặc `.o` (màn hình), `nodeId` = id trang.

Lưu ý:
- `ra/` không lên git: nền bản đồ chứa mức kẹt TomTom (khóa Evaluation không cho phát tán lại) và HTML nặng ~9 MB.
  Cũng vì vậy tệp Figma chỉ để riêng tư / chia sẻ cho thầy, không công khai.
- OSM có chỗ gõ "Ð" (U+00D0) thay cho "Đ" (U+0110) trong tên đường (vd "Hẻm 595 Nguyễn Ðình Chiểu"): `sach()` thay khi hiển thị.
  Code app thật cũng phải làm vậy.
- Màu vàng đồng của chủ đề trường (#B3995D) chỉ để trang trí, không vẽ lên lớp kẹt xe (khác màu "đông" #E8A23A).
- `chung.py`: màu (CSS), icon, logo, thanh trạng thái dùng chung cho `dung_html.py` và `man_tim.py`. Icon mới của màn 06–07
  khai trong `man_tim.py`, đã đổi sang vector Android (`res/drawable/ic_hoc.xml`, ...).
- Màn 06–07 (`ra/man_tim.html`) chưa đưa lên Figma (hết lượt MCP tháng 11).
- Khung 08 (lớp điểm dễ ngập, QĐ-043) cũng nằm trong `man_tim.py`: tự vẽ nền `ra/nen/nen_8_ngap.png` (rộng 9 km, lệch nam, lớp kẹt mờ 0,35)
  bằng `ve_ban_do.BanDo`, đoạn ngập chiếu từ `bac/ngap_canh.parquet`.
- `man_gps.py` → `ra/man_gps.html`: màn 09 dẫn đường GPS (QĐ-044). `man_lich_su.py` → `ra/man_lich_su.html`: màn 10, 11 (QĐ-045).
- `man_canh_bao.py` → `ra/man_canh_bao.html`: màn 12 cảnh báo sửa / đóng đường (QĐ-048). Gọi thẳng `DichVu` của API (cần
  dữ liệu ngày 25/11), chuyến giao hàng thật z80 / z273. Nền `ra/nen/nen_12a.png`, `nen_12b.png`. Chụp ảnh bằng Edge
  headless: `msedge --headless=new --screenshot=... --window-size=1780,1080 file:///.../ra/man_canh_bao.html`.

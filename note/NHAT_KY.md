# Nhật ký

Mục mới nhất ở trên cùng.

> 30/10/2026 11:53: các mục trong ngày từng ghi giờ ước chừng (13:00, 14:30…) — SAI, đồng hồ thật khi đó chưa tới 12:00. Đã sửa: chỉ ghi giờ có bằng chứng (giờ tệp, lệnh `date`, giờ trên AWS).

## 23/12/2026 14:38 → 14:56 — Soi các màn còn lại của app; viết lại README

- Người dùng: làm việc 2 (các màn còn lại của app) và 3 (README) trước, bỏ qua trợ lý luật có gọi AI vì tốn tiền; hỏi khóa AWS lần trước đã tắt chưa.
- **Khóa `thuctap-bedrock`: đã tắt.** Kiểm lúc 14:38 bằng `aws sts get-caller-identity` (miễn phí) → `InvalidClientTokenId`; API gọi thử cũng nhận `PermissionDeniedError`. Không phát sinh tiền.
- **Chạy trên máy ảo:** Trợ lý (tra cứu nhanh), Chuyến đi, Tài khoản (đăng ký số giả, mã sai / đúng, nâng cấp, đăng xuất, đăng nhập sai), Tìm địa điểm. Không văng lần nào.
- **Lỗi tìm được và đã sửa** (chi tiết ở QĐ-081, bổ sung lần 2): bàn phím che ô nhập ở Trợ lý; bàn phím tự sửa câu hỏi; câu trả lời dài hiện từ cuối; câu không dấu không tô đúng dòng;
  màn chọn tuyến ghi "mới nhất" khi số liệu đã cũ 77 phút; dòng lỗi đỏ còn nằm lại sau khi đã sửa ô; cuộn thì chữ chạy đè lên thanh trạng thái.
- **Đã chạy đúng từ trước:** khóa AWS tắt thì app trả lời bằng tra cứu nhanh và không trừ lượt; tìm "cho ray", "324 duong ba trac", gõ bậy đều ra đúng; nút Xóa / Đăng xuất hỏi lại trong 4 giây.
- Kiểm thử Kotlin 26 / 26 (thêm `DongLuatTest`, 4 bài). Không đổi mã Python nên không chạy lại pytest.
- **README** viết lại: kết quả, giới hạn, sơ đồ hệ thống, số liệu mới (bản cũ còn ghi ~4.300 đoạn, chưa có kết quả). Hình chỉ gồm màn không có số liệu TomTom.
- Tài khoản thử tạo trong `du_lieu/tai_khoan` đã bỏ bằng cách chép lại bản sao lưu trước khi thử (mã băm khớp). Đã tắt máy ảo, API và Gradle.
- Chưa thử: điện thoại thật; đổi mật khẩu và kích hoạt mã Pro lần này không chạy lại.
- **15:00 → 15:40, làm lại README cho đẹp** (người dùng yêu cầu), kèm lệnh commit và đẩy lên `main`:
  - `tai_lieu/ve_hinh_readme.py` vẽ banner (mạng đường OSM, tuyến theo tốc độ mặc định), ảnh 3 màn app, biểu đồ sai số nền sáng / tối. Số liệu đổi thì sửa `SAI_SO` rồi chạy lại.
  - Bảng số đầy đủ, nguồn dữ liệu, cách chạy kiểm thử nằm trong phần bấm để mở. README của app thêm mục 23/12.
- Tệp đổi: `README.md`, `he_thong/app/README.md`, `tai_lieu/` (mới), `ManHinhChinh.kt`, `MoHinhManHinh.kt`, `MoHinhTaiKhoan.kt`, `giao_dien/{ManTroLy,ManTaiKhoan,ManLichSu,ManDanDuong}.kt`, `du_lieu/DongLuat.kt` (mới), `DongLuatTest.kt` (mới), note.

## 23/12/2026 04:28 → (đang chạy) — Mô hình tới ngưỡng, đạt tuần giữ kín (QĐ-073, QĐ-080); A* biên dịch (QĐ-074); app 3D (QĐ-077, QĐ-081)

- Người dùng giao toàn quyền: chạy liên tục, thử → kiểm → sửa tới khi mô hình đi ngang thì báo; sau đó tối ưu hệ thống, rồi giao diện;
  trợ lý luật để sau; việc gì cũng ghi note. Skill / plugin trên mạng chỉ lấy nguồn uy tín và phải soát mã trước.
- **Dữ liệu:** kéo và dựng lại bạc + vàng tới 23/12 (56 ngày, 7.534 đoạn). Vàng nay gom theo từng ngày có bộ nhớ đệm
  (`xu_ly/vang.py`, `du_lieu/bac/gom_ngay/`): gom 59 s + dựng 109 s. Quét lỗi nguồn 12 → 23/12: 0 lượt chụp đáng ngờ.
  `kiem_du_lieu.py` chạy song song theo ngày: 1.083 / 1.083 ĐẠT.
- **Mô hình** (số đầy đủ ở `note/CAI_TIEN_MO_HINH.md`): gốc trung vị + phân vị nhân quả + ba lượt chụp 5 phút, LightGBM q1.
  Fold B đủ ô 4,822 / 5,617 / 5,740 (cấu hình chốt 11/12: 5,273 / 5,795 / 5,897); fold A 4,819 / 5,622 / 5,742.
- **Tìm đường:** A* biên dịch bằng numba, tuyến ra giống hệt bản Python; 3 phương án 313 → 49 ms, tuyến thay thế 1.649 → 144 ms
  (trung vị, `dinh_tuyen/do_toc_do.py`).
- **Kiểm thử:** a_sao 5 (môi trường ML), loi_nguon + bac_tomtom + moc_so_sanh + bang_gon + tang_nong 38, chi_dan + canh_bao +
  ghep_tomtom + hinh_doan_etag + lich_va_ngap + tim_dia_diem + chia_luat 76, may_chu_mat_khau 9, tai_khoan 15, tro_ly_luat 10,
  fit_tiet_kiem 3: đều qua.
- Lỗi của chính đợt này, đã sửa: `cham()` của STID đặt gốc 0 cho ô chưa có hồ sơ; hai mẻ STID chạy chồng nhau làm đầy GPU, cả hai đứng im.
- **Mô hình chốt của đợt (`song`, XGBoost, `mo_hinh/dong_goi.py`):** fold A 4,799 / 5,617 / 5,745, fold B 4,799 / 5,609 / 5,736 (CAI_TIEN mục 20). Trộn ba mô hình
  chỉ giảm thêm 0,15–0,27%, để làm trần tham chiếu.
- **Dự báo mỗi 5 phút** (`he_thong/du_bao_song.py`): 0,2 giây một lượt cho cả mạng, đã nối vào `cap_nhat_nhanh.py` và API. Đưa xuống từng cạnh: `dinh_tuyen/du_bao_canh.py`.
- **API tìm đường** (QĐ-076): 3 phương án 189 → 57 ms, tuyến thay thế 225 → 103 ms (trung vị), 80/80 yêu cầu trả kết quả giống bản cũ. Giữ sẵn 3 trạng thái, luồng nền
  chuẩn bị ngay khi có lượt chụp mới.
- **App** (QĐ-077): nhà 3D khi dẫn đường, hỏi lần chụp mới mỗi phút, báo rõ khi buộc phải qua đường đóng, một yêu cầu thay vì bốn mỗi lần tìm. Biên dịch qua
  (08:36), CHƯA chạy thử trên máy ảo.
- **Kiểm thử lại sau các thay đổi trên:** cả bộ 165 test qua (114 + 49 + 2).
- **09:00 → 11:50, kết luận:**
  - Tuyến: QĐ-075 đạt nhưng QĐ-078 trượt → KHÔNG đưa dự báo vào tìm đường (chậm hơn 0,72% so với cách app đang làm). Cờ `DU_BAO_CHO_TUYEN = False`.
  - Mô hình: thêm phân loại "đường trống hẳn" (−0,17 / −0,15 / −0,11%); trung bình hai mô hình, sửa trực tuyến, trọng số theo độ mới đều bỏ → **đi ngang, dừng tìm mô hình**
    (CAI_TIEN mục 25).
  - **Tuần giữ kín 14 → 20/12 (QĐ-080, chấm một lần): 4,737 / 5,498 / 5,600, thấp hơn LS 24,9 / 12,8 / 11,4% → ĐẠT cả ba tầm.**
  - Kho 56 ngày dựng lại, tự kiểm khớp. Mô hình 11/12 dự báo lại tới 23/12, trùng 11,26 triệu ô với hai tệp cũ.
  - Mô hình cho app (`mo_hinh_song`, học tới 22/12 19:45): xong 5/6 tệp, `60_trong.json` bị ngắt 11:50 vì hết RAM (máy đang chạy chương trình khác). `hoc_not.sh` chờ máy rảnh rồi học nốt;
    thiếu tệp đó thì `Tui` vẫn chạy, tầm 60 chỉ mất phần lời 0,11%.
- **App (QĐ-081):** nút 3D ở trang chủ, tên cho nút chỉ có hình, khay dẫn đường GPS còn một dòng, câu sai số mới. Đang biên dịch.
- **Plugin thiết kế mobile (người dùng dặn xem):** đọc mã `ivan-magda/mobile-design-skills` trên GitHub (MIT, chỉ có chữ, không script / hook). Chỉ lấy ý, KHÔNG cài.
- **11:51 → 12:27 (máy đang bận nên chỉ chạy việc nhẹ, ưu tiên thấp):**
  - App biên dịch qua cùng unit test (thiếu một dòng import `NutTronBat`, đã thêm).
  - Hình báo cáo: `danh_gia/ve_dot_cai_tien.py` → `danh_gia/ket_qua/hinh_dot_2312/` (3 hình, đã gửi người dùng). Lộ ra: tầm 60 phút thứ Sáu 18/12 chỉ thấp hơn LS 9,9%.
  - Chạy thật 3 vòng `cap_nhat_nhanh.py` với `mo_hinh_song`: có dự báo trong 1 – 1,7 giây sau khi ghép xong lượt chụp; đối chiếu thực tế ở CAI_TIEN mục 28.
  - Dựng lại hồ sơ API (2 phút 7 giây), `test_api_tuyen` + `test_truc_tiep` 10 bài qua.
  - 12:25: bắt đầu QĐ-079, một tiến trình; mỗi ngày tự so tuyến A, B, C, D, F, G với lần chấm cũ, lệch là dừng.
- **12:53 → 13:15:** đóng chương trình chiếm RAM theo yêu cầu của người dùng.
  - QĐ-079 xong: đo khắt khe hơn thì có dự báo vẫn chậm hơn 0,29% (CI −0,46 … −0,11) → QĐ-078 giữ nguyên.
  - Học nốt `60_trong` lần hai bị ngắt 12:57 ở 0,6 GB RAM. Nguyên nhân: `DacTrung.X` đọc cả 9 tệp mưa / sự cố / km/h rồi mới bỏ cột, mỗi tệp 162 MB nằm lại trong RAM. Đã sửa để
    bỏ qua từ đầu; bảng ra giống hệt bản cũ ở cả ba bộ cột (thử trên dữ liệu giả).
- **13:21:** `60_trong` học xong (193 giây, RAM trống thấp nhất 2,17 GB) sau khi sửa cách dựng bảng → `mo_hinh_song` đủ 6/6 tệp.
- **13:27 → 13:47, chạy app trên máy ảo (chi tiết ở QĐ-081, phần bổ sung):** nút 3D, chọn tuyến, dẫn đường xe ảo, dẫn đường GPS (vị trí giả), nền tối, tự cập nhật đều chạy.
  Tìm ra và đã sửa:
  - **`/api/tinh-lai` lỗi 500 ở 24/24 lần** (tìm lại đường khi đang đi) — do chính việc tăng tốc sáng nay, chưa lên git. Đã so với bản commit: bản đó không bị.
  - App văng khi mạng đứt giữa lúc nhận dữ liệu (13:33).
  - Bản đồ bị thẻ / khay che, giờ đến tính từ lần chụp cũ, "Vị trí của tôi" không ăn, câu hỏi đổi tuyến ghi sai ngưỡng, báo lỗi lộ địa chỉ máy chủ, dòng báo lỗi không tự mất.
  - Thử lại: 11 đường API (chưa gồm tìm địa điểm, hỏi luật, tài khoản), 24 chuyến ngẫu nhiên, không còn lỗi 500; giờ cao điểm app hỏi đổi tuyến (câu "dễ đi hơn" chưa gặp trên màn hình); cắt mạng giữa đường không văng, có mạng lại thì tự kiểm tiếp.
- **Kiểm thử cuối đợt (13:47):** 167 bài Python qua (24 + 14 + 129, chạy song song 80 giây), 22 bài Kotlin qua (thêm `MangYeuTest`).
- Còn dở: thử trên điện thoại thật (độ mượt, phóng bằng hai ngón); học lại lần cuối ~01/2027 trên tuần mới.
- **14:05:** người dùng bảo commit và đẩy lên nhánh `train-chinh-12-11`. Trước khi đẩy đã so 9 giá trị bí mật thật (kèm dạng base64 / URL) với phần thêm mới, cả cây tệp và
  toàn bộ lịch sử: không lọt; dò thêm mẫu khóa AWS, GitHub, Google, Telegram, JWT, IP công khai, email, số điện thoại: chỉ còn giá trị giả trong bài kiểm thử.
- **14:25:** người dùng bảo gộp `train-chinh-12-11` vào `main`. Soát riêng các note: không có email, số điện thoại, tên miền, IP, tên người. Viết lại cho chung chung vài dòng về
  tài khoản AWS (tên user / nhóm quản trị cũ, số tín dụng, cách đăng nhập); bản cũ của các dòng này vẫn còn trong lịch sử commit.
- Tệp đổi: `xu_ly/vang.py`, `kiem_thu/kiem_du_lieu.py`, `kiem_thu/test_a_sao.py`, `dinh_tuyen/{a_sao,ba_phuong_an,tim_duong,do_toc_do}.py`,
  `mo_hinh/{kho,thu_ho_so,dac_trung_kho,thu_lgb,do_lgb,stid,ghep,san_nhieu}.py`, `he_thong/api/dich_vu.py`, `kiem_thu/test_api_tuyen.py`,
  `he_thong/app/…/{ManHinhChinh,MoHinhManHinh}.kt`, `giao_dien/{LopBanDo,ThanhPhan,ManDanDuong}.kt`, `du_lieu/ApiNeKet.kt`, `MangYeuTest.kt`, note.

## 13/12/2026 05:20 — Bỏ lỗi nguồn sáng 10/12 (QĐ-072), dựng lại vàng + dự báo + hồ sơ API

- Người dùng: "ok làm đi m". Ghi QĐ-072 trước, rồi thêm `('2026-12-10 04:50', '2026-12-10 09:05', …)` vào
  `xu_ly/loi_nguon.LOI_NGUON`. Sao lưu tệp dự báo cũ ra nháp để so. Chạy `BO_LOI_NGUON=1`: vang → kiem_du_lieu → pytest →
  du_bao_moi → `may_chu.py --dung-ho-so` (04:55 → 05:20). Không kéo S3 mới (vòng nhanh đã tắt).
- Kết quả: kiem_du_lieu 893 / 893 ĐẠT, pytest 151 qua, tự kiểm 5,273 / 5,795 / 5,897 đúng, lệch với tệp 09/12 = 0.
  Tệp dự báo 13/12 bỏ 113.029 ô (10/12 04:45 → 09:00), đổi 148.560 ô chỉ trong 10/12 và 11/12 04:45 → 10:00; ngoài đó
  0 ô đổi. Chi tiết ở QĐ-072.
- Người dùng hỏi mô hình xong chưa → trả lời: phần làm được đã xong (cấu hình chốt, API dùng mô hình chốt, đã so học sâu);
  còn lần train cuối ~01/2027, tiêu chí ≥ 10% đang hụt ở 30 / 60 phút (9,86 / 8,53% trên tuần 03 → 08/12), ngày lễ
  01/01/2027, mưa to chưa có, chốt tầm 60 phút.
- Tệp đổi: `xu_ly/loi_nguon.py`, `note/QUYET_DINH.md` (QĐ-072), `note/CAN_NHO.md`, `note/KE_HOACH.md`, nhật ký này.
  Commit `bd93008`, đã push lên `train-chinh-12-11` (soát bí mật: không khóa, bucket, IP, giá trị vps.json).

## 13/12/2026 05:05 — Tắt API / đường nhanh / máy ảo; kiểm sức khỏe mô hình chốt; xác nhận lỗi nguồn sáng 10/12

- Người dùng: "ok tắt hết đi m r check lại mô hình". Đã tắt: `cap_nhat_nhanh.py --lap` (lượt cuối 04:35, lần chụp nóng
  04:30), API cổng 8770, máy ảo (`adb emu kill`); kiểm lại không còn tiến trình, cổng 8770 không trả lời.
- **Kiểm sức khỏe** (script nháp, KHÔNG đọc cột nhãn y_* — phần sau 08/12 23:45 vẫn giữ kín theo QĐ-061):
  - 3 tệp mô hình chốt (15 / 30 / 60 phút, học tới 02/12 19:45) nạp được; tới khung cuối dữ liệu là 10,3 ngày tuổi.
  - `du_bao_gbm_ls_2026-12-13.parquet`: 7.005.020 ô, 02/12 21:00 → 13/12 02:45, không thiếu khung 15 phút nào, mọi ngày
    trọn 96 khung, 0% NaN, dự báo nằm trong [0; 1]; trung bình dự báo theo ngày bám trung bình r (0,74–0,80).
  - Ô trùng với tệp 09/12 của cùng mô hình: 4.425.392 ô, lệch lớn nhất 0 ở cả 3 tầm → mô hình / đường ống không đổi.
  - Ghi nhận nhỏ, chưa rõ nguyên nhân: từ 08/12 mỗi khung có ~7.085 đoạn thay vì ~7.150 (ít hơn ~0,9%).
- **Lỗi nguồn 10/12 (thứ Năm) — đã xác nhận bằng số:** từ 04:55 tới 09:00 mọi lượt chụp 95–100% ô "đường trống", km/h
  trung bình đứng yên 30,7–31,2 (= tốc độ đường trống, như 31/10 và 01/12), số ô đứng yên 32.884 từ 05:00 tới 06:30
  (phản hồi bị đóng băng). Cùng giờ 26/11, 03/12 (thứ Năm), 09/12, 11/12: trống 13–43%, 20–26 km/h. 04:50 (98,5%) và
  09:05 (52,8%) là lượt chuyển tiếp. `kiem_du_lieu` chỉ báo 07:00–09:00 vì chỉ xét ban ngày 7–21 h.
  → Đề xuất thêm `('2026-12-10 04:50', '2026-12-10 09:05', …)` vào `xu_ly/loi_nguon.LOI_NGUON` rồi dựng lại vàng + dự báo.
  Không đổi số đã báo (tuần 03/12 → 08/12 nằm trước); khoảng này thuộc phần giữ kín, để nguyên thì nhãn giờ cao điểm sai
  sẽ làm hỏng lần chấm / train sau. → Người dùng đồng ý, đã làm ở mục 05:20 (QĐ-072).

## 13/12/2026 04:45 — Commit + push; ghi danh sách dịch vụ AWS cần dọn khi xong

- Người dùng: "ok commit đi m à nhớ các dịch vụ aws đang dùng để sau check lại học xong còn tắt và hủy để tránh mất tiền".
- Quét bí mật trước khi commit: không có khóa AWS / Anthropic, IP thật, tên bucket, email; chỉ có số điện thoại và IP giả
  trong `kiem_thu/test_tai_khoan.py`. Hook `chan_bi_mat.py` chặn 1 lần vì `note/DON_DEP_AWS.md` lỡ ghi tên miền (nằm trong
  vps.json) → đã bỏ tên miền rồi commit lại.
- Commit trên nhánh `train-chinh-12-11`, người dùng bảo push → đã push 4 commit (0a1e6fa..ece0bf4) lên GitHub 13/12: `f78dfda` trợ lý luật qua Bedrock
  (QĐ-064 → 067); `96a7ebb` sửa `vang.py` hết RAM; `e4d79cc` app 0.3 → 0.4 + API tài khoản + QĐ-068 → 071 + note.
- Thêm `note/DON_DEP_AWS.md` (+ dòng trong note/README.md): 10 thứ đang có trên AWS (Scheduler, Lambda, role, log group,
  S3, 2 user IAM + policy, Bedrock, Budgets, nhóm rỗng), thứ tự tắt (sao lưu S3 → Scheduler → Lambda → log → S3 → IAM →
  kiểm hóa đơn 2 tháng → xóa Budgets) và việc ngoài AWS (khóa TomTom, VPS, tên miền). Làm sau khi bảo vệ (~3/2027).

## 13/12/2026 04:10 — App 0.4 (QĐ-071): dọn mục kỹ thuật khỏi tab Tài khoản; tiếng bấm, rung, hiệu ứng chạm, bản đồ

- Người dùng hỏi "app có thể cập nhật real time dữ liệu liên tục cho người dùng ko" → trả lời: có, theo nhịp 5 phút (nhanh
  nhất bộ thu TomTom chụp), điều kiện máy nhà bật API + `cap_nhat_nhanh.py --lap`; đã thấy chạy thật: 03:40 → 03:45 → 03:50
  → 04:00 tự chảy vào app không mở lại. VPS: người dùng chốt để demo trên máy nhà (QĐ-070).
- **Dọn** (`ManTaiKhoan.kt`, `MoHinhManHinh.kt`, `ManHinhChinh.kt`, `ManDanDuong.kt`, `ManTim.kt`): bỏ dòng "API Né Kẹt ·
  Kiểm tra" (xóa `kiemTraApi`, `ketQuaKiemApi`, `dangKiemApi`), "Tua xe ảo", "Mưa lúc lập tuyến" (xóa `muaMacDinh`,
  `tuaMacDinh`, khóa cũ trong ne_ket.xml; tua mặc định = hằng `TUA_MAC_DINH` 10, mưa = theo trời), "đếm trên máy chủ",
  "· kích hoạt bằng mã", "dùng điểm mẫu", "Mã phiên…"; nhóm "Máy chủ và dữ liệu" → "Dữ liệu trên máy"; dòng nguồn rút gọn
  (giữ OSM / OpenFreeMap / TomTom / Open-Meteo / PC08 / vbpl.vn). Chữ khác: "API" → "máy chủ Né Kẹt", bỏ "(QĐ-013)",
  "(QĐ-031)", "GBM + hồ sơ" → "Dự báo"; thẻ lỗi kết nối nói lời thường, lệnh bật API / api.properties ghi vào Logcat
  (thẻ `NeKet`). Giữ "bản demo, chưa gửi SMS thật · mã …" và ghi chú kích hoạt bằng mã (QĐ-068 còn giả lập).
- **Tiếng + rung:** `cong_cu/tao_tieng.py` tự tổng hợp 6 tiếng (chạm 50 ms, bật / tắt 120 ms, tích 20 ms, xong 600 ms, lỗi
  240 ms; tổng ~100 KB) → `res/raw/tieng_*.wav`; `giao_dien/PhanHoi.kt` (SoundPool, USAGE_ASSISTANCE_SONIFICATION,
  performHapticFeedback, chặn dồn 45 ms, 2 công tắc lưu `am_thanh` / `rung`). Gắn vào `bamDuoc` (thêm mờ 62 % khi nhấn) và
  `nhanDuoc` (lún 5 %, buông ra nảy spring) → mọi nút có tiếng; tab dưới / ô thời gian / ô chọn kêu "tích" (bấm lại ô đang
  chọn thì im); chip lớp ngập / triều kêu bật / tắt; nút Xóa lần 2 kêu "tắt"; dòng lỗi biểu mẫu kêu "lỗi"; tìm được tuyến
  kêu "xong", không tìm được kêu "lỗi"; thông báo nổi kêu "xong".
- **Hiệu ứng:** `CongTac` cục tròn trượt spring + bè ra khi nhấn + nền đổi màu dần; `ChonNho` nền trắng trượt theo lựa chọn
  (đo vị trí từng chữ bằng onPlaced). Bản đồ: chạm → vòng sóng lan 0,52 s; giữ lâu → vòng to 0,76 s + rung LONG_PRESS;
  người dùng zoom bằng tay → mỗi nấc zoom nguyên kêu "tích" + rung, thước tỉ lệ (10 m … 50 km, ≤ 96 dp) hiện ở mép trái rồi
  mờ sau 1,3 s; camera tự chạy (REASON_API_ANIMATION / DEVELOPER) thì im. Máy bật "giảm chuyển động" thì không vẽ vòng sóng.
- versionCode 4 / versionName 0.4. Build không lỗi.
- **Kiểm trên máy ảo (NeKet_ThucTap):** không văng; tab Tài khoản đúng như trên (ảnh s52, s53); tiếng phát thật —
  `dumpsys audio` thấy SoundPool của app (USAGE_ASSISTANCE_SONIFICATION) `state:started` đúng 3 lần cho 4 lần bấm (lần tắt
  âm thanh thì im, đúng thiết kế); quay màn hình + cắt khung bằng ffmpeg: công tắc đổi màu dần, nền ô chọn trượt Sáng → Tối
  (bắt được khung giữa chừng), vòng sóng tại đúng chỗ chạm trên bản đồ. **CHƯA kiểm được** tiếng / thước khi chụm 2 ngón:
  máy ảo không root (`sendevent` bị chặn), `adb emu event send` không tới màn hình, chạm đúp bằng 2 lệnh `input tap` quá
  chậm → cần thử tay (Ctrl + kéo chuột trên cửa sổ máy ảo, hoặc điện thoại thật).
- Theme đang `SANG` do người dùng chọn — giữ nguyên sau khi thử ô chọn.

## 13/12/2026 03:50 — Kiểm RAM VPS (chỉ đọc, SSH) cho đường ống liên tục trên VPS

- Người dùng: "ok kiểm RAM VPS đi". Chỉ chạy lệnh đọc (`free`, `nproc`, `df`, `docker stats --no-stream`, `ls`), không in địa chỉ.
- **VPS:** RAM 5.925 MB (~6 GB), đang dùng 2.566 MB, **còn dùng được ~3.358 MB**, **không có swap**; 4 CPU, tải ~0,01; ổ / 50 GB
  còn 37 GB. Container: `thuctap_api` 1,19 / 2 GiB (giới hạn 2 GB tự đặt để chừa đồ án), `resto_db` 453 MB, còn lại < 70 MB mỗi cái.
- **Dữ liệu trên VPS vẫn dừng ở 09/12:** `bac/tomtom_canh` mới nhất `2026-12-09.parquet`, dự báo `du_bao_gbm_ls_2026-12-09`,
  tầng nóng còn sót thư mục 27/11. API VPS đặt mật khẩu (401) — không đọc mật khẩu, chỉ xem ngày tệp.
- Đo ở máy: tiến trình `cap_nhat_nhanh.py --lap` đỉnh 0,21 GB (chưa tính `aws` CLI và `bac_thoi_tiet.py` mỗi giờ chạy tiến trình
  riêng); API ở máy đỉnh 1,15 GB. → đường nhanh 5 phút vừa VPS. Quy trình đầy đủ (`vang.py` ước 4–5 GB, CHƯA đo đỉnh) vượt
  3,3 GB còn trống, không swap → không nên chạy trên VPS (dễ bị hệ thống giết tiến trình, đụng `resto_db` của đồ án).
- Người dùng hỏi lại: bộ thu vẫn là AWS (Lambda + Scheduler 5 phút → S3 Singapore), VPS không thu cũng không kéo gì.
- Người dùng: đồ án đã xong (`resto_*` dọn / tắt được) và "nếu nhắm ko ổn sài mẹ máy t thôi … demo thôi mà" → ghi QĐ-070:
  demo chạy trên máy nhà, không dựng đường ống trên VPS, chưa đụng `resto_*`. Đo đỉnh `vang.py`: hết RAM ở 4,33 GB khi chạy
  cùng máy ảo + API + đường nhanh (tệp vàng 03:28 còn nguyên). Đường nhanh vẫn đều: +03:45, +03:50 (6–20 s / lượt).

## 13/12/2026 03:45 — Kéo dữ liệu tới hôm nay; sửa vang.py hết RAM; bật lại đường cập nhật nhanh 5 phút; app tự nạp lại kẹt xe

- Người dùng: "ok làm cả 2 đi" (kéo dữ liệu + app tự cập nhật) và "nếu user dùng app thì phải có pipeline cập nhật liên tục".
- **`cap_nhat_du_lieu.sh` 02:58 → 03:19:** kéo S3 48 s; bạc TomTom 09/12 → 12/12 mỗi ngày đủ 288 / 288 khung (288 AWS),
  13/12 có 36 khung tới 02:55, khoảng trống L6 = 0; bạc sự cố 12.174 khung; thời tiết tới 13/12 02:00.
  **Bước vàng HẾT RAM** (`_ArrayMemoryError: 695 MiB`, máy 16 GB, còn trống ~7 GB): `vang.py` gom 8 cột × 46 ngày
  (91 triệu dòng) rồi `pd.concat` → cần >12 GB.
- **Sửa `xu_ly/vang.py`:** tính `r`, `kmh`, `ty_le_dong` ngay trong từng ngày (cùng phép tính, cùng thứ tự dòng), mỗi ngày
  chỉ giữ 5 cột numpy, gộp từng cột một; `vi_tri` / `ni` bằng `np.searchsorted` trên mảng đoạn đã sắp. Kiểm GIỐNG HỆT bản cũ:
  chạy bản git HEAD và bản mới trên cùng 8 ngày bạc (02/12 → 09/12), so 8 tệp vàng × 45 cột từng ô → giống hệt.
- **Chạy tiếp từ bước vàng 03:24 → 03:42 (exit 0):** vàng 46 ngày, 7.533 đoạn, 205 s; `kiem_du_lieu` 891 / 892 ĐẠT;
  pytest **151 passed**; `du_bao_moi.py` tự kiểm MAE 5,273 / 5,795 / 5,897 (đúng số đã báo) và 4.425.392 / 4.425.392 ô
  trùng `du_bao_gbm_ls_2026-12-09.parquet`, lệch 0 → tầng vàng mới cho cùng kết quả; dự báo mới tới 13/12 02:45
  (`du_bao_gbm_ls_2026-12-13.parquet`); hồ sơ tốc độ API tính lại.
- **1 mục KHÔNG ĐẠT, chưa xử lý:** 10/12 07:00–09:00 có 25 lượt ≥ 85% ô "đường trống" (giờ cao điểm, gần như chắc lỗi nguồn
  TomTom). `kiem_du_lieu` gợi ý thêm vào `loi_nguon.LOI_NGUON` — CHƯA thêm, cần kiểm (so cùng giờ các thứ Năm khác, số sự cố)
  rồi mới thêm và dựng lại vàng / dự báo.
- **Bật lại đường nhanh QĐ-046** (`python he_thong/cap_nhat_nhanh.py --lap`, ở máy, chạy nền trong phiên Claude): lượt đầu
  03:42 +9 lần chụp nóng (39 s), API `moi_nhat` 13/12 03:40; khởi động lại API để nạp hồ sơ / dự báo mới.
- **App tự nạp lại kẹt xe** (`MoHinhManHinh.lamMoiNeuCan`, `ManHinhChinh`): đang hiện thì 5 phút hỏi `/api/thong-tin` một lần,
  ON_RESUME cũng hỏi (cách nhau ≥ 1 phút); có lần chụp mới hơn mới tải `/api/tinh-trang` và bỏ lớp dự báo cũ. Khay ghi
  "TomTom lúc HH:MM · tự cập nhật 5 phút/lần"; cũ quá 30 phút thì chữ đỏ "Dữ liệu cũ: … · cũ N phút / giờ / ngày".
  Kiểm trên máy ảo: lúc API còn 09/12 → "Dữ liệu cũ: TomTom lúc 09:55 · 09/12 · cũ 3 ngày"; tầng bạc dựng xong thì app TỰ
  chuyển sang 02:55 (không mở lại app; 3 giờ sáng kẹt 0,1% / đông 4,2% / thông 95,7%); sau đường nhanh → "TomTom lúc 03:40".
- Hiện trạng đường ống (trả lời người dùng): bộ thu AWS 5 phút ✅; S3 → tầng nóng → API 5 phút có mã từ 27/11 nhưng chỉ chạy ở
  máy khi bật tay; dự báo cho lần chụp nóng ❌; quy trình đầy đủ chạy tay ❌. Muốn người dùng thật dùng: đưa cả ba lên VPS
  (cần quyết đặt khóa AWS chỉ đọc S3 lên VPS + QĐ mới). Chờ người dùng.
- Ước phí (số đo 10–12/12): S3 mỗi ngày ~70 MB / 600 tệp (tomtom_o 61 MB / 288, sự cố 7–10 MB / 198–288, thời tiết 24 tệp).

## 13/12/2026 02:55 — Thử đăng xuất / đăng nhập / quên mật khẩu trên máy ảo; sửa 2 lỗi ô nhập; vì sao kẹt xe dừng ở 09/12

- Thử (API ở máy, `OTP_DEMO=1`, tài khoản thử như mục 12/12 23:18, mật khẩu mới sinh ngẫu nhiên, không ghi lại):
  đăng xuất bấm hai lần trong 4 giây → "Đã đăng xuất", tệp phiên `ne_ket_phien.xml` rỗng; đăng nhập sai mật khẩu →
  "Số điện thoại hoặc mật khẩu chưa đúng"; Quên mật khẩu → mã demo → tự đăng nhập, vẫn Pro, 5/5; đăng xuất rồi đăng nhập
  bằng mật khẩu mới → "Đã đăng nhập". Phím "Tiếp" ở ô số điện thoại sang đúng ô mật khẩu.
- **Lỗi 1 (đã sửa, `HieuUng.kt` ONhap):** ở màn đăng nhập gõ "9" là con trỏ nhảy sang ô mật khẩu (ô mật khẩu có
  `tuFocus = sdt.isNotEmpty()`, viết `if (tuFocus) LaunchedEffect(Unit)` nên điều kiện đổi giữa chừng là hiệu ứng mới chạy).
  Sửa: chỉ xét giá trị lúc ô vừa hiện (`remember { tuFocus }`).
- **Lỗi 2 (đã sửa, `ManTaiKhoan.kt` KhungBieuMau):** dòng lỗi nằm cuối vùng cuộn, bàn phím mở là bị che → bấm Đăng nhập sai
  trông như app không phản hồi. Chuyển dòng lỗi lên phần dính đáy, ngay trên nút (4 màn: đăng ký, OTP, đăng nhập, quên mật khẩu).
- Không phải lỗi: nền sáng lúc 02:45 vì máy đang lưu `che_do_nen = SANG` (đã đặt lại Tự động → tối đúng); lần bấm thứ hai
  "Đăng xuất" không ăn vì Claude chụp màn hình giữa hai lần bấm, quá 4 giây nút tự trả về.
- App giờ là 0.3 (build 02:53, chân trang tab Tài khoản trước đó còn ghi 0.2 vì APK build trước khi nâng số).
- **Người dùng hỏi sao app ghi "5 phút/lần" mà kẹt xe vẫn 09:55 09/12.** Kiểm: `/api/tinh-trang` ở máy trả
  `lan_chup 2026-12-09 09:55`, `du_lieu/vang/` mới nhất `2026-12-09.parquet`. Lý do: (1) "5 phút" là nhịp bộ thu AWS → S3
  (vẫn đều, kiểm 12/12 06:17); bước S3 → bạc / vàng → API chạy TAY bằng `cap_nhat_du_lieu.sh`, chưa chạy từ 09/12 (máy và VPS
  cùng dừng); README app vẫn ghi "Chưa có: đường cập nhật 5 phút trên máy chủ". (2) App chỉ nạp kẹt xe MỘT lần lúc mở
  (`MoHinhManHinh.napLai()` trong `init`), không tự nạp lại 5 phút. Chữ "5 phút/lần" ở khay dễ hiểu nhầm. Chờ người dùng chọn hướng.

## 12/12/2026 23:18 — Giao diện 0.3 bằng Compose + API tài khoản (QĐ-068/069), đã thử trên máy ảo

- **API tài khoản** (`he_thong/api/tai_khoan.py` mới, `may_chu.py` sửa): SQLite, số điện thoại chuẩn +84 UNIQUE, OTP 6 số
  (5 phút, sai 5 lần hủy, gửi lại ≥ 60 s; `OTP_DEMO=1` trả `ma_demo`), mật khẩu scrypt, mã phiên `token_urlsafe(32)` chỉ lưu
  SHA-256, hạn 30 ngày; lượt hỏi AI giữ chỗ trước khi gọi Claude, trả lại khi lỗi / từ chối / không đủ căn cứ. Phiên gửi
  bằng header **`X-Phien`** (không dùng `Authorization` vì đã dành cho mật khẩu API, QĐ-036). Mã kích hoạt `NEKET-XXXX-XXXX`
  chỉ in ra màn hình (CLI `--sinh-ma N --so-ngay D`), CSDL giữ băm.
- `kiem_thu/test_tai_khoan.py` mới (CSDL trong bộ nhớ, đồng hồ giả): toàn bộ `python -m pytest kiem_thu -q` = **151 passed**
  (~46 s). Sửa lỗi làm tròn thời gian chờ gửi lại: báo "Đợi 61 giây" → `math.ceil` (≤ 60).
- **App 0.3** (versionName 0.3, versionCode 3; không thêm thư viện): `BoGiaoDien.kt` viết lại (màu sáng/tối là getter đọc
  `ChuDe.toi`, cả app vẽ lại khi đổi), `HieuUng.kt` mới (hiện dần trượt lên, nút lún khi bấm, số đếm chạy, vòng lượt, chấm
  đang gõ, khung xương, ô nhập / ô OTP tự vẽ, tấm kéo lò xo, thanh điều hướng 4 mục), 21 icon mới (`ic_*.xml`),
  `ManTaiKhoan.kt` mới (chào, đăng ký, OTP, đăng nhập, quên mật khẩu, nâng cấp Pro, tab Tài khoản gộp cài đặt cũ),
  `ManTroLy.kt` mới (chat AI có số dẫn nguồn bấm được, chữ hiện dần; chế độ tra cứu; tấm căn cứ; báo hết lượt / AI lỗi),
  `ManLichSu.kt` thành tab Chuyến đi (thẻ có tuyến thu nhỏ vẽ dần; `ChuyenDaDi.hinh` ≤ 48 điểm), `MoHinhTaiKhoan.kt` mới,
  `du_lieu/TaiKhoan.kt` mới (mã phiên mã hóa AES-GCM bằng khóa trong AndroidKeyStore), `ApiNeKet.kt` thêm các lệnh tài khoản,
  `LopBanDo.datNenToi()` (đổi màu lớp nền bản đồ tại chỗ), `ManDanDuong.kt` / `ManTim.kt` bỏ màu viết cứng.
- **Thử trên máy ảo** (API ở máy 8770, `OTP_DEMO=1`, số thử dạng 09•• ••• 123, mật khẩu thử sinh ngẫu nhiên, không ghi lại):
  màn chào → đăng ký → OTP (bấm ô mã demo) → "Đã tạo tài khoản"; tắt / mở lại app vẫn giữ phiên; hỏi AI → khóa Bedrock đang
  tắt nên API báo `PermissionDeniedError` → app hiện "AI đang tạm không trả lời được… Không trừ lượt", vòng vẫn 5/5 (câu đầu
  ~15 s vì API nạp chỉ mục); tấm căn cứ; mã kích hoạt → "Đã kích hoạt Pro đến 10/01/2027", kho 100/100, vòng PRO;
  nền sáng / tối; chọn tuyến + dẫn đường xe ảo (chuyến thử 17:45 25/11) → kết thúc → thẻ chuyến 3,0 phút 0,6 km có tuyến nhỏ.
- **Lỗi gặp khi thử, đã sửa:** (1) lớp có bóng đổ ở tầng gốc vẽ đè lên lớp phủ (xem CAN_NHO) → bọc nội dung tab và từng lớp
  phủ bằng `graphicsLayer()`; (2) màn chào lộ ô tìm trang chủ, đường trang trí đè chữ "Né Kẹt"; (3) tấm căn cứ bị thanh điều
  hướng cắt → ẩn thanh khi mở tấm; (4) kính tối quá trong (C7 → EB); (5) phím "Tiếp" ở ô số điện thoại không sang ô mật khẩu;
  (6) khung trích hiện tên Điều thay vì dòng mức phạt, không tô dòng nào cho "vượt đèn đỏ" → bỏ dòng tên Điều, tô dòng khớp
  ≥ 1 từ trong các điểm a, b, c (ra đúng "c) Không chấp hành hiệu lệnh của đèn tín hiệu giao thông", kèm trừ 04 điểm).
- Còn dở: chưa đưa API tài khoản lên VPS (cần thư mục ghi được cho CSDL tài khoản; `du_lieu` trên VPS đang gắn chỉ đọc);
  giá gói Pro chưa chốt; chưa commit (chờ người dùng bảo).

## 12/12/2026 22:26 — QĐ-068/069 đã ghi; bản xem trước giao diện 0.3 (HTML bấm thử được), CHỜ người dùng duyệt

- Ghi QĐ-068 (tài khoản Basic/Pro, OTP giả lập, mã kích hoạt, đếm lượt ở máy chủ) và QĐ-069 (giao diện 0.3) trước khi làm.
- Tệp mới `thiet_ke_app/ban_0_3/xem_truoc.html` (~113 KB, một tệp, mở thẳng bằng trình duyệt): 16 màn trong khung điện thoại
  360×760 — khởi động, đăng ký, OTP, đăng nhập, trang chủ, tìm, chọn tuyến, dẫn đường, đổi tuyến ban đêm, đã đến, hỏi AI,
  căn cứ, hết lượt AI, tài khoản Pro, nâng cấp, chuyến đi — kèm khối "nguyên tắc chung" (màu, chữ, chuyển động, còn chờ chốt).
- Số liệu thật: chuyến Chợ Bến Thành → ĐH Bách khoa 17:45 thứ Tư 25/11 (`ra/so.json`: 23,9 / 23,1 / 26,3 phút; kẹt 30,8% →
  26,5% sau 30 phút; đổi tuyến đỡ 42 giây); câu trả lời thật của hd3 (Q001, Q011, Q010, Q033) và nguyên văn khoản 6, 7, 8, 13
  Điều 7 NĐ 168/2024; màn "hết lượt" dùng kết quả tra cứu thật cho câu "Chở 3 người…" (khoản 3 Điều 7, kèm trừ 02 điểm).
  Nền bản đồ là hình vẽ minh họa, KHÔNG có dữ liệu TomTom → tệp đưa lên git được. Số điện thoại chỉ là chuỗi che "09•• ••• 123".
- Bấm thử được: đổi "Bây giờ / Sau 30 phút" (số đếm chạy), chọn thẻ tuyến (tuyến sáng trên bản đồ), gợi ý câu hỏi (vòng lượt
  4 → 3…), số dẫn nguồn [n] mở tấm căn cứ có dòng được tô, gõ mã kích hoạt. Có nút Sáng/Tối/Theo máy và Bật/Giảm hiệu ứng.
- Kiểm trong khung trình duyệt của app: không lỗi JS (chỉ lỗi tải phông Google vì khung không có mạng); soát từng màn, đã sửa
  tấm chọn tuyến tràn (thẻ không chọn thu gọn còn một dòng, bản đồ thu 0,9), tiêu đề chat xuống 3 dòng, vòng lượt màn tài
  khoản chật, màn nâng cấp tràn 10 px, màn đổi tuyến không thấy xe, tấm căn cứ không cuộn tới dòng được tô.
- Còn dở: người dùng duyệt hướng giao diện → (nếu còn lượt) đẩy lên Figma → code Compose + API tài khoản theo QĐ-068. Giá gói
  Pro chưa chốt ([GIÁ / THÁNG]).

## 12/12/2026 21:58 — Tắt khóa truy cập của `thuctap-bedrock` (người dùng nhờ Claude tắt)

- Người dùng: "nay tới hơi nhiều tiền nhỉ m tự tắt giúp t cái". Claude bấm Deactivate trên trang IAM (Chrome, tab người dùng
  đang đăng nhập) → thông báo "Access Key deactivated". Kiểm lại bằng `aws sts get-caller-identity --profile
  thuctap-bedrock` lúc 21:58:05 → `InvalidClientTokenId` (khóa không còn dùng được). Không xóa khóa — bật lại được khi cần.
- Tiền Bedrock hôm nay ≈ 3,28 USD: chấm hd1 170 câu 1,21 + hd2 phần chỉnh 0,75 + hd3 170 câu 1,32. Đắt chủ yếu vì Haiku 4.5
  giá gấp 10 lần Haiku 5.5 và mỗi câu gửi ~6.800 token ngữ cảnh; chi phí nằm ở việc CHẤM (3 vòng), không phải dùng thường.

## 12/12/2026 21:48 — QĐ-067: gắn chế tài kèm theo bằng CODE ("hd3") → ĐẠT tiêu chí, phần kiểm đúng số 74,4% → 78,0%; hd3 thành mặc định

- **Code (`he_thong/tro_ly_luat/tra_loi.py`):**
  - `TroLy._bang_che_tai()`: đọc mọi khoản bổ sung / trừ điểm / tịch thu / khắc phục đã nhận diện (`self.bo_sung`, 56 khoản,
    20 Điều của NĐ 168) → bảng (văn bản, Điều) → {(khoản, điểm hoặc cả khoản): [ghi chú]}. Hàm `tach_tham_chieu` tách
    "điểm b khoản 3; khoản 5; điểm b, điểm c khoản 6" thành từng cặp; `tach_muc_che_tai` lấy NGUYÊN VĂN phần chế tài sau
    "Điều này" (câu có điều kiện đứng trước như "Ngoài việc bị phạt tiền, cá nhân …", "Tái phạm …" thì chép cả câu; mục có
    hai câu như điểm đ khoản 18 Điều 32 thì tách từng câu; khoản Tịch thu ghép câu dẫn với mục; chịu được lỗi chính tả có
    thật "quy định lại" ở khoản 5 Điều 14).
  - Văn bản sửa đổi (NĐ 238): tách tiêu đề "Sửa đổi, bổ sung điểm c, điểm d khoản 13" / "Bãi bỏ điểm d … khoản 17" rồi thay /
    bỏ đúng mục; không tách được thì không gắn số cũ, ghi `che_tai_canh_bao`. Kết quả: 4 văn bản sửa áp dụng được, 0 cảnh
    báo; 299 khóa (khoản, điểm) có ghi chú; chỉ bỏ 2 khoản Tịch thu không nhắc điểm/khoản nào (đúng).
  - `gan_che_tai(i)` gắn ghi chú vào đoạn: dòng mở đầu khoản nhận ghi chú của cả khoản, dòng "x) …" nhận ghi chú của điểm x.
    `dinh_dang(doan, gan_che_tai=True)` chèn "⟦kèm theo (điểm d khoản 13 Điều này): bị trừ điểm giấy phép lái xe 10 điểm⟧"
    vào cuối dòng — CHỈ bản hd3; chế độ trích, hd1, hd2 không đổi.
  - `HUONG_DAN_HD3` = hd1 + quy tắc 7 (lấy chế tài từ ghi chú ở đúng dòng, không lấy ghi chú dòng khác, dòng không có ghi
    chú thì không tự khẳng định "không bị trừ điểm"); lược đồ như hd1. `BAN_HUONG_DAN` thêm cờ gắn ghi chú.
  - `cham_tra_loi.py`: `chu_ngu_canh(doan, gan_che_tai)` tính cả ghi chú khi kiểm số bịa của hd3.
  - Kiểm thử mới (`kiem_thu/test_tro_ly_luat.py`, +4): tách tham chiếu; bảng Điều 7 (điểm a khoản 8 → 04 điểm, điểm b khoản 8
    → 10, khoản 10 → 10, khoản 11 → tước 22–24 tháng, điểm b khoản 6 → 02); Điều 20 dùng nội dung đã sửa (06 điểm); ghi
    chú gắn đúng dòng b) của khoản 8 và hd1 không có ghi chú. Toàn bộ: **136 passed**. Trần ngữ cảnh không đổi (90,2% /
    90,2%); chế độ trích không đổi. Ngữ cảnh hd3 dài thêm trung bình ~830 ký tự (lớn nhất 2.442).
- **Kiểm miễn phí trước khi gọi:** đọc ngữ cảnh đã gắn của Q011 (dòng nồng độ cồn 50–80 → "10 điểm"), Q033 (biển cấm đi vào
  → "02 điểm"), Q017 (khoản 11 → "tước 22–24 tháng") — đúng văn bản.
- **Chạy có phí (Haiku 4.5):** chỉnh 21:25:05 (1 câu) + 21:25:28 → 21:35:17; kiểm 21:35:46 → 21:45:42. 170/170 end_turn.
  Phí hd3 cả hai phần **1,3177 USD** (1.150.402 token vào, 33.463 ra). Tổng Bedrock hôm nay ≈ **3,28 USD**.

  | Chỉ số (đã sửa lỗi chấm [n]) | hd1 chỉnh | hd3 chỉnh | hd1 kiểm | **hd3 kiểm** |
  |---|---|---|---|---|
  | Đúng số | 67,1% | 70,7% | 74,4% | **78,0%** |
  | Dẫn đúng | 82,9% | 84,1% | 81,7% | 80,5% |
  | Từ chối nhầm | 13,4% | 13,4% | 8,5% | 8,5% |
  | Số bịa | 1/85 | 0/85 | 0/85 | 0/85 |
  | Từ chối đúng ngoài phạm vi | 3/3 | 3/3 | 3/3 | 3/3 |

  - Từng câu: chỉnh sai→đúng Q011, Q033, Q055; đúng→sai 0. Kiểm sai→đúng Q010, Q046, Q112, Q114; đúng→sai Q080 (câu tuổi
    thi bằng A1, hd3 trả lời sai "16 tuổi" — không liên quan ghi chú, là dao động của mô hình).
  - Gắn trực tiếp được với ghi chú: Q011 (04 → 10 điểm), Q033 (thêm 02 điểm), Q010 (hd1 nói SAI "không bị trừ điểm" → hd3
    "trừ 04 điểm"). Q055 "đúng số" nhưng nội dung chưa nêu "phạt cảnh cáo" (chỉ có số 14, 16) — lợi này mỏng.
  - Khẳng định "không (bị) trừ điểm / tước" ở phần kiểm: hd1 4 câu (Q010, Q022, Q028, Q078) → hd3 1 (Q078).
  - Nói SAI là CÓ trừ điểm (phép kiểm tự động: đáp án thuộc Điều có bảng mà không dòng nào có ghi chú trừ điểm, 21 câu):
    tự động đếm hd1 3 (kiểm Q018, Q054, Q166), hd3 5 (chỉnh Q017, Q025, Q055; kiểm Q036, Q050). Đọc tay: Q055 bắt nhầm (chỉ
    nhắc chữ "trừ điểm"), Q017 / Q025 là câu điều kiện về hành vi KHÁC (lạc đề, không hẳn sai) → chắc sai hd3 2, hd1 3: ngang
    nhau, chưa phải lỗi mới.
- **Theo tiêu chí QĐ-067** (kiểm đúng số > 74,4% ✓, số bịa không tăng ✓, ngoài phạm vi 3/3 ✓, từ chối nhầm không tăng ✓):
  **nhận hd3 làm mặc định** (`HUONG_DAN_MAC_DINH = 'hd3'`). API vẫn chỉ chế độ trích, nên chưa ảnh hưởng người dùng.
- **Kiểm tay 5 câu sai mức phạt đã biết:** Q011 ✅ sửa; Q010 ✅ sửa; Q004 ❌ vẫn chọn khoản "chở từ 03 người" (600–800 nghìn)
  thay vì "chở theo 02 người"; Q026 ❌ vẫn lấy khoản "còi liên tục" (8–10 triệu + tước) thay vì dùng còi 22h–5h (200–400
  nghìn); Q036 ❌ vẫn 600–800 nghìn thay vì 200–400 nghìn (khoản 1 điểm d), thêm "trừ 2 điểm" sai. → Lỗi CÒN LẠI là chọn
  sai KHOẢN phạt tiền (hành vi gần giống nhau), ghi chú không giải quyết được. Q017 vẫn sai: ghi chú khoản 11 đúng (22–24
  tháng) nhưng mô hình chép "10 tháng" từ nguyên văn khoản 12 và tự gán mức phạt khoản 10.
- **Việc tiếp đề xuất (chưa làm):** (1) lỗi chọn khoản: xem lại bước tìm / xếp hạng cho các cặp hành vi gần nhau (chở 2 vs 3
  người, còi ban đêm vs còi liên tục, người ngồi sau che ô vs người lái che ô) — kiểm miễn phí bằng ngữ cảnh trước; (2)
  chỉ số "đúng mức phạt" cần QĐ riêng; (3) Haiku 5.5 khi AWS duyệt hạn mức: chấm hd3 trên cả hai phần để so.

## 12/12/2026 21:14 — QĐ-066: hướng dẫn "hd2" KHÔNG tốt hơn trên phần chỉnh → DỪNG, không chạy phần kiểm; phát hiện + sửa LỖI CHẤM "đúng số" (đếm cả [n])

- **Code (theo QĐ-066):** `tra_loi.py` giữ bản cũ thành `HUONG_DAN_HD1` / `LUOC_DO_HD1`, thêm `HUONG_DAN_HD2` (8 quy tắc: chọn
  đúng khoản theo hành vi + loại xe, đối chiếu chữ điểm + số khoản ở dòng trừ điểm, nêu đủ chế tài, trường `doi_chieu` viết
  trước câu trả lời, nêu tên văn bản / số hiệu biển, đọc hết đoạn + hiểu từ đời thường, câu nhiều phần trả lời phần có căn
  cứ, chép số nguyên dạng) và `LUOC_DO_HD2` (thêm `doi_chieu` đứng đầu). `BAN_HUONG_DAN`, `HUONG_DAN_MAC_DINH = 'hd1'`;
  `tra_loi(…, huong_dan=…)`, dòng lệnh `--huong-dan`. Ví dụ trong quy tắc 3 viết dạng "điểm a khoản X … N1 điểm" để không
  chép đúng đáp án một câu phần chỉnh (Q011). `cham_tra_loi.py`: `--huong-dan`, tệp `tra_loi_claude_<mô hình>_<bản>.jsonl`,
  lưu thêm `huong_dan`, `doi_chieu`. Tệp cũ đổi tên `tra_loi_claude_haiku-4.5_hd1.jsonl` (170 dòng, không xóa).
  - Kiểm miễn phí trước khi gọi: chấm lại hd1 từ tệp (--toi-da 0) ra đúng số cũ; giả lập: hd2 gửi lược đồ thứ tự
    doi_chieu → du_can_cu → tra_loi → dan; mặc định vẫn hd1.
- **Chạy hd2 phần chỉnh:** 1 câu thử 21:01:28 (Q001: doi_chieu ra trước, đúng) + 84 câu 21:01:53 → 21:11:44; 85/85 end_turn.
  Phí 0,7482 USD (613.016 token vào + 27.044 ra; hd2 dài 3.288 ký tự so với 1.615 của hd1, câu trả lời dài hơn ~8%).
- **LỖI CHẤM phát hiện khi so từng câu:** "đúng số" so số của đáp án với `cac_so(tra_loi)` mà KHÔNG bỏ ký hiệu dẫn `[n]` →
  "[2]" được tính như số "2" (phép kiểm "số bịa" thì có bỏ). Ví dụ Q033 hd2: câu trả lời nói SAI "không bị trừ điểm" nhưng
  vẫn được tính đúng vì có "[2]". Đã sửa `cham_tra_loi.py` (bỏ `\[\d+\]` trước khi so). Số sau khi sửa:

  | | hd1 chỉnh | hd1 kiểm | hd2 chỉnh |
  |---|---|---|---|
  | Đúng số — số CŨ (lỗi chấm) | 69,5% | 75,6% | 70,7% |
  | **Đúng số — ĐÃ SỬA** | **67,1% (55/82)** | **74,4% (61/82)** | **65,9% (54/82)** |
  | Câu chỉ "đúng" nhờ [n] | Q081, Q155 | Q046 | Q033, Q081, Q155, Q167 |

  → Các số 69,5% / 75,6% ghi ở mục 20:4x và trong QĐ-066 là số LỖI; số đúng là 67,1% / 74,4%.
- **So hd2 với hd1, phần chỉnh (đã sửa chấm):**

  | Chỉ số | hd1 | hd2 |
  |---|---|---|
  | Đúng số | 67,1% | 65,9% (−1 câu: Q167 hỏng, không câu nào được sửa) |
  | Dẫn đúng | 82,9% | 85,4% |
  | Từ chối nhầm | 13,4% (11) | **7,3% (6)** |
  | Số bịa | 1/85 | 0/85 |
  | Từ chối đúng ngoài phạm vi | 3/3 | 3/3 |
  | Câu trả lời có nêu tên văn bản | 9/82 | 21/82 |
  | Câu khẳng định "không (bị) trừ điểm" | 2 (0 sai) | 5 (1 SAI chắc chắn: Q033) |

- **Lỗi nặng chưa sửa được:** Q011 vẫn trả lời trừ 04 điểm (đúng: 10). Phần doi_chieu cho thấy nguyên nhân: mô hình lẫn "điểm
  b khoản 13" (tức MỤC b của danh sách trừ điểm) với "điểm b khoản 8" (hành vi) — tức lẫn chữ cái của danh sách trừ điểm với
  chữ cái của hành vi. Quy tắc bằng lời không gỡ được. Q017 vẫn thiếu tước bằng.
- **Theo QĐ-066:** chỉ số chính (đúng số) phần chỉnh KHÔNG tốt hơn → dừng, KHÔNG chạy phần kiểm, mặc định giữ hd1. Tổng tiền
  bước này 0,7482 USD (tổng Bedrock hôm nay ≈ 1,96 USD).
- **Đề xuất tiếp (chưa làm, cần người dùng chọn):** sửa bằng CODE thay vì lời: lúc dựng ngữ cảnh, tách danh sách trừ điểm /
  hình thức bổ sung của NĐ 168 thành bảng (điểm, khoản) → số điểm / chế tài, rồi gắn thẳng ghi chú "[trừ N điểm, theo …]"
  vào từng điểm của khoản phạt tiền. Kiểm được MIỄN PHÍ (đọc ngữ cảnh Q011, Q033, Q010…) trước khi tốn tiền gọi mô hình.

## 12/12/2026 20:45 — Chấm ĐỦ 170 câu trợ lý luật bằng Claude Haiku 4.5 (Bedrock): phần kiểm đúng số 75,6% (trần ngữ cảnh 92,7%), 0 số bịa, 1,21 USD

- Người dùng đồng ý: "ok chấm hết đi". Chạy nền 20:25:02 → 20:43:53 (phần chỉnh xong 20:33:51), 160 câu mới + 10 câu đã có
  (mục 20:13). 170/170 câu `end_turn`, không lỗi gọi, không bị chặn hạn mức (giãn cách 7 giây).
- Lệnh: `python danh_gia/rag/cham_tra_loi.py --claude --mo-hinh haiku-4.5 --phan chinh|kiem --toi-da 200`.
  Kết quả: `du_lieu/luat/tra_loi_claude_haiku-4.5.jsonl` (170 dòng, không trùng id, không lên git).
- **Bảng chính (in nguyên từ script):**

  | Chỉ số | Phần chỉnh (82 trong + 3 ngoài phạm vi) | **Phần kiểm (số chính)** | Mốc so |
  |---|---|---|---|
  | Đúng số (mọi con số của đáp án có trong câu trả lời) | 69,5% (57/82) | **75,6% (62/82)** | trần ngữ cảnh "đủ số": chỉnh 95,1%, kiểm 92,7% |
  | Dẫn đúng đoạn | 82,9% | 81,7% | trần "có đoạn đúng": chỉnh 86,6%, kiểm 89,0% |
  | Từ chối nhầm (câu trong phạm vi mà nói không đủ căn cứ) | 13,4% (11) | 8,5% (7) | — |
  | Từ chối đúng câu ngoài phạm vi | 3/3 | 3/3 | — |
  | Câu có số bịa | 1/85 (Q143) | 0/85 | — |
  | Phí ước | 0,609 USD | 0,603 USD | tổng **1,2114 USD**; 1.043.190 token vào + 33.634 ra |

- **Phân loại câu sai theo nguyên nhân (tự động: so số đáp án với câu trả lời và ngữ cảnh):**

  | Nguyên nhân | Chỉnh | Kiểm |
  |---|---|---|
  | Đúng | 57 (69,5%) | 62 (75,6%) |
  | Mô hình sai / thiếu, dù ngữ cảnh có đủ số | 15 (18,3%) | 13 (15,9%) |
  | Mô hình từ chối nhầm, dù ngữ cảnh có đủ số | 6 (7,3%) | 1 (1,2%) |
  | Ngữ cảnh thiếu số (lỗi của bước tìm BM25, không phải mô hình) | 4 (4,9%) | 6 (7,3%) |

- **Claude đọc tay 14 câu phần kiểm mà mô hình sai dù ngữ cảnh đủ** (nhận định của Claude, không phải chỉ số tự động):
  - **Sai mức phạt / sai khẳng định — nặng, 4 câu:** Q004 (chở 2 người: nói 600–800 nghìn, đúng là 400–600 nghìn); Q010
    (cồn dưới 50 mg: nói "không bị trừ điểm", đúng là trừ 04 điểm); Q026 (bấm còi 23 giờ trong khu dân cư: nói 8–10 triệu +
    tước bằng, đúng là 200–400 nghìn); Q036 (người ngồi sau che dù: nói 600–800 nghìn, đúng là 200–400 nghìn).
  - **Sai nội dung, không phải con số — 1 câu:** Q126 (mất đăng ký xe: tả thủ tục THU HỒI thay vì CẤP LẠI).
  - **Từ chối nhầm — 1 câu:** Q138 (ngữ cảnh có Thông tư 73/2024).
  - **Nội dung đúng, chỉ thiếu số hiệu văn bản / biển / vạch / đơn vị mà đáp án có — 8 câu:** Q056 (thiếu "Điều 18 NĐ
    168/2024"), Q062 ("khoản 5 Điều 33"), Q082 ("11 kW", "cm3"), Q112 ("vạch 1.1"), Q114 ("R.122"), Q124 ("79/2024"),
    Q144 ("QĐ 55/2026", "Điều 33"), Q158 ("W.227"). Chỉ số "đúng số" tính mọi con số nên phạt cả các câu này.
  - Nếu coi 8 câu cuối là đúng thì phần kiểm đúng nội dung ≈ 70/82 ≈ 85% (ước theo đọc tay, KHÔNG thay số chính 75,6%).
  - Q143 (phần chỉnh) bị đánh "số bịa" vì viết "50 triệu" trong khi văn bản ghi "50.000.000 đồng" (ngữ cảnh có
    "50.000.000"): không bịa, nhưng trái quy tắc 1 "chép nguyên cách viết".
- **Rủi ro chính:** ~5% câu phần kiểm (4/82) đưa SAI mức phạt / trừ điểm một cách tự tin, và kiểm "số bịa" không bắt được
  (số sai vẫn có trong ngữ cảnh, chỉ là của khoản khác). Chế độ "trích" không có rủi ro này (nguyên văn) nhưng người dùng
  phải tự đọc.
- **Hướng tiếp (chưa làm, cần người dùng chọn):** (1) chấm Haiku 5.5 khi hạn mức mở, cùng bộ câu, so bảng; (2) sửa hướng
  dẫn (đối chiếu điểm/khoản trước khi chép số), chỉ chỉnh trên phần chỉnh rồi đo lại phần kiểm; (3) cân nhắc thêm chỉ số
  "đúng mức phạt" (chỉ số tiền / điểm / tháng) bên cạnh "đúng số" — phải chốt TRƯỚC khi đo lại, ghi QĐ.
- Khóa `thuctap-bedrock` hiện vẫn Active (để chấm) → người dùng cần đặt về Inactive.

## 12/12/2026 20:14 — LẦN ĐẦU gọi Claude thật cho trợ lý luật: Haiku 4.5 qua Bedrock, 10 câu phần chỉnh — đúng số 8/10, dẫn đúng 10/10, 0 số bịa, 0,075 USD

- Người dùng tự tạo khóa truy cập cho `thuctap-bedrock` (mục đích "Local code"), tự dán vào `~/.aws/credentials`
  (Claude chỉ thêm khung trống `[thuctap-bedrock]` + hồ sơ vùng ap-southeast-1 trong `~/.aws/config`, mở Notepad; không
  đọc khóa). Kiểm `aws sts get-caller-identity --profile thuctap-bedrock` → đúng `user/thuctap-bedrock`.
- Lệnh: `python danh_gia/rag/cham_tra_loi.py --claude --mo-hinh haiku-4.5 --phan chinh --toi-da 1` (20:11:55, thử 1 câu
  trước) rồi `--toi-da 9` (xong 20:13:22). Kết quả lưu `du_lieu/luat/tra_loi_claude_haiku-4.5.jsonl` (không lên git).
- **Kết quả (10 câu phần chỉnh Q001–Q019, đều trong phạm vi):**

  | Chỉ số | Haiku 4.5 | Mốc so |
  |---|---|---|
  | Đúng số (mọi con số của đáp án có trong câu trả lời) | **8/10 = 80%** | trần ngữ cảnh của chính 10 câu này: 10/10 (ngữ cảnh đều có đủ số) |
  | Dẫn đúng (≥ 1 đoạn dẫn thuộc đáp án) | 10/10 | — |
  | Từ chối nhầm | 0/10 | — |
  | Câu có số bịa (số không có trong ngữ cảnh / câu hỏi) | 0/10 | — |
  | Token | 67.433 vào + 1.429 ra; trung bình ~6.743 vào / 143 ra mỗi câu | ước trước: ~7.000 / 300 |
  | Phí ước | **0,075 USD** (~0,0075 USD/câu) | ước trước 0,0085 USD/câu |

- **2 câu sai, cả hai lỗi do MÔ HÌNH (ngữ cảnh có đủ số):**
  - Q011 (nồng độ cồn 50–80 mg/100 ml máu, xe máy): đáp án trừ **10** điểm; Haiku 4.5 trả lời trừ **04** điểm. Khoản 13 Điều 7
    NĐ 168 ghi "điểm a khoản 8 … 04 điểm" và "điểm b khoản 8, khoản 10 … 10 điểm": mô hình ghép nhầm điểm a với điểm b →
    **sai con số** (nặng: người dùng có thể tin sai mức trừ điểm). Kiểm "số bịa" không bắt được vì số 04 có trong ngữ cảnh.
  - Q017 (bốc đầu xe máy): nói đúng tịch thu phương tiện nhưng **thiếu** tước giấy phép lái xe 22–24 tháng (thiếu ý, nhẹ hơn).
- Nhận xét: dạng lỗi khó nhất là tham chiếu chéo "điểm a/b khoản X" trong khoản trừ điểm. Đây là điểm cần so khi chấm
  Haiku 5.5 / sửa hướng dẫn. 10 câu là mẫu nhỏ, chưa kết luận được tỷ lệ chung.
- Tổng tiền Bedrock hôm nay: ~0,075 USD (10 câu) + ~0,00004 USD (câu thử Playground 17:20).
- Còn dở: người dùng đặt khóa về Inactive; chấm thêm (phần chỉnh còn 72 câu, phần kiểm 82 câu) khi được đồng ý; chờ hạn mức 5.5.

## 12/12/2026 19:54 — QĐ-065 làm xong phần chuẩn bị: chính sách IAM thêm Haiku 4.5, cài `anthropic[bedrock]`, code gọi Bedrock; CHƯA gọi thật (chờ khóa)

- Người dùng đồng ý: "ok làm đi". Ghi QĐ-065 TRƯỚC khi làm (19:43).
- **Chính sách IAM `thuctap-bedrock-goi-haiku`** (sửa 19:45, giờ trên IAM): thêm 3 khối cho Haiku 4.5, giữ nguyên 3 khối Haiku 5.5:
  `HoSoGlobalTrongVungHaiku45` (hồ sơ `global.anthropic.claude-haiku-4-5-20251001-v1:0`, vùng ap-southeast-1),
  `MoHinhTrongVungHaiku45` (mô hình trong vùng + điều kiện InferenceProfileArn), `MoHinhToanCauHaiku45` (ARN không vùng,
  RequestedRegion = unspecified + InferenceProfileArn). IAM báo Security 0 / Errors 0 / Warnings 0 / Suggestions 0.
  Lưu thành phiên bản 2, đặt làm mặc định; đọc lại JSON đã lưu: đúng 6 khối. Mô tả chính sách vẫn ghi "chỉ Haiku 5.5"
  (IAM không cho sửa mô tả sau khi tạo).
  - Lần đầu mở trình sửa bị trắng; F5 thì hiện (giống bẫy trong CAN_NHO).
- **Cài thư viện ở máy:** `python -m pip install "anthropic[bedrock]"` → anthropic 2.20.0, boto3 1.44.23 (+ botocore, s3transfer,
  jmespath…). Kéo theo nâng anyio 4.7.0 → 4.16.0, idna 3.10 → 3.22, h11 0.14.0 → 0.16.0. Thư viện đã ghim (numpy, pandas,
  pydantic, fastapi…) không đổi (kiểm bằng `pip install --dry-run` trước).
- **`requirements.txt`:** gốc thêm `anthropic[bedrock]>=2.20`; `he_thong/vps/requirements.txt` thêm `anthropic[bedrock]==2.20.0`,
  `boto3==1.44.23`. CHƯA build lại container trên VPS (API vẫn chỉ dùng chế độ "trich", chưa cần).
- **`he_thong/tro_ly_luat/tra_loi.py`:**
  - `MO_HINH_BEDROCK` = {'haiku-4.5': hồ sơ Global 4.5, 'haiku-5.5': hồ sơ Global 5.5}; `MO_HINH = 'haiku-4.5'`;
    `GIA_USD_MTOK` = 4.5: (1,0; 5,0), 5.5: (0,10; 0,50) USD/triệu token (AWS Price List 08/12/2026).
  - `tao_client()`: `AnthropicBedrock(aws_region='ap-southeast-1')`. Khóa: có biến AWS_ACCESS_KEY_ID (VPS, api.env) thì dùng
    nó; không thì dùng hồ sơ AWS `thuctap-bedrock` (đổi tên bằng TRO_LY_LUAT_AWS_PROFILE). Cố ý không rơi về hồ sơ default.
  - `_claude()`: `client.messages.create(model=…, max_tokens=8000, system=…, output_config=json_schema, messages=…)`; BỎ
    `betas` server-side-fallback + `fallbacks`. Kết quả thêm `mo_hinh` (tên ngắn) + `ma_mo_hinh` (r.model).
  - `tra_loi(…, mo_hinh=…)`; dòng lệnh thêm `--mo-hinh haiku-4.5|haiku-5.5`.
- **`danh_gia/rag/cham_tra_loi.py`:** thêm `--mo-hinh`; mỗi mô hình ghi một tệp `du_lieu/luat/tra_loi_claude_<mô hình>.jsonl`
  (để so 4.5 với 5.5; du_lieu/ bị .gitignore); giãn cách ≥ 7 giây giữa hai lần gọi (≤ ~8,5 lượt/phút < hạn mức 10 lượt/phút).
- **Kiểm (miễn phí, không gọi AWS):**
  - chế độ trích chạy như cũ; `--mo-hinh opus` bị chặn với thông báo rõ (sửa thêm: stderr in UTF-8);
  - giả lập client: gửi đúng `global.anthropic.claude-haiku-4-5-20251001-v1:0`, khóa gửi đi chỉ còn max_tokens / messages /
    model / output_config / system; phí ước 7.000 vào + 300 ra = 0,0085 USD (4.5) / 0,00085 USD (5.5); bắt được số đoạn bịa;
  - không có khóa (hồ sơ không tồn tại) → `ProfileNotFound`, không âm thầm dùng khóa khác;
  - chấm ngữ cảnh: phần chỉnh / kiểm "đủ cả cụm lẫn số" 90,2% / 90,2% — KHỚP số cũ (90,2%);
  - pytest `kiem_thu`: 132 passed (sau khi nâng anyio/idna/h11).
- **Còn dở:** người dùng tự tạo khóa truy cập cho `thuctap-bedrock` và chạy `aws configure --profile thuctap-bedrock` (vùng
  ap-southeast-1); rồi chạy thử 10 câu phần chỉnh với Haiku 4.5 (~0,09 USD); xong đặt khóa về Inactive. API chưa bật chế độ
  claude (khi bật: thêm giới hạn số lần gọi mỗi ngày + khóa vào api.env + build lại container). Chưa commit.

## 12/12/2026 17:45 — Tra: Haiku 4.5 trên Bedrock có đủ cho trợ lý luật không (chỉ tra cứu, không đổi gì)

- Người dùng hỏi: "haiku 4.5 có đáp ứng được không", "dùng có ổn không".
- Tính năng code đang dùng (`tra_loi.py` dòng 191–193):
  - Structured outputs `output_config.format` json_schema: tài liệu Bedrock liệt kê Haiku 4.5
    (`anthropic.claude-haiku-4-5-20251001-v1:0`) trong danh sách hỗ trợ (GA 02/2026) → ĐƯỢC.
  - `betas=['server-side-fallback-2026-07-01']` + `fallbacks='default'`: tính năng của Claude API, chưa xác minh trên
    Bedrock; theo kế hoạch cũ khi đổi sang Haiku thì bỏ → không chặn.
  - Ngữ cảnh tối đa 200K token (5.5: 1M): thừa cho 3 đoạn luật + hướng dẫn.
  - Hạn mức 10 lượt/phút: chấm 170 câu ≈ 17 phút; demo không chạm.
- Vòng đời: trang Anthropic ghi `claude-haiku-4-5-20251001 | Active | N/A | Not sooner than October 15, 2026` (mốc đã
  qua mà vẫn Active, chưa có lịch khai tử); danh sách Legacy/EOL của Bedrock KHÔNG có Haiku 4.5. Trên Playground, Haiku
  4.5 không gắn nhãn "Legacy" (Sonnet 4.5, Opus 4.5 có). Rủi ro bị khai tử trước hạn nộp ~03/2027: thấp nhưng không bằng 0.
- Chất lượng trên bộ 170 câu: CHƯA ĐO. Muốn biết phải chạy thử (10 câu ≈ 0,05–0,15 USD).
- Nguồn: docs.aws.amazon.com/bedrock/latest/userguide/structured-output.html; …/model-lifecycle-legacy.html;
  platform.claude.com/docs/en/about-claude/model-deprecations.

## 12/12/2026 17:34 — ĐÃ GỬI yêu cầu tăng hạn mức Haiku 5.5 lên 10.000.000 token/phút; trạng thái Pending

- Người dùng đồng ý: "ok gửi 10 triệu luôn đi" (đã giải thích: 10 triệu là token mỗi phút, không phải tiền).
- Service Quotas → Amazon Bedrock → vùng ap-southeast-1 → quota `L-F26CA8D1` ("Global cross-region model inference tokens
  per minute for Anthropic Claude Haiku 5.5") → "Request increase at account level" → 10000000 → Request.
- Kết quả: "Quota increase requested… Check the 'Quota request history page' for Status and AWS Support Center Case (if
  created)". Trang lịch sử: Status **Pending**, Request type User, AWS Support Center Case "-" (chưa có case), ngày
  12/12/2026. Hạn mức đang áp dụng vẫn 0.
- Việc tiếp: xem lại trạng thái (Pending → Approved / Case opened / Denied). Được duyệt thì gọi thử Haiku 5.5 trên
  Playground một câu. Trong lúc chờ: Haiku 4.5 dùng được (mục 17:23); chế độ "trích" vẫn chạy.
- Miễn phí; không đổi gì khác. Tab trình duyệt đã đóng.

## 12/12/2026 17:23 — Haiku 4.5 qua Bedrock GỌI ĐƯỢC; form xin tăng hạn mức Haiku 5.5 bắt tối thiểu 10 triệu nên CHƯA gửi

- Người dùng đồng ý: "ok thử 4.5 đi, xin tăng hạn mức 5.5 luôn".
- Gọi thử Playground (~17:20), Claude Haiku 4.5, hồ sơ "Global Anthropic Claude Haiku 4.5", câu "Tra loi dung 1 chu: OK":
  - THÀNH CÔNG: trả lời "OK"; 19 token vào, 5 token ra; độ trễ 614 ms.
  - Tiền: 19 × 1/1.000.000 + 5 × 5/1.000.000 ≈ 0,00004 USD (giá Global SG 1 / 5 USD mỗi triệu token).
  - Mã mô hình (lấy từ URL Playground): `anthropic.claude-haiku-4-5-20251001-v1:0`; hồ sơ suy luận
    `global.anthropic.claude-haiku-4-5-20251001-v1:0`.
  - Nghĩa là: tài khoản KHÔNG bị chặn Bedrock/Anthropic nói chung; chỉ Haiku 5.5 bị chặn vì hạn mức = 0 (mục 16:56).
  - Chính sách IAM `thuctap-bedrock-goi-haiku` hiện CHỈ cho Haiku 5.5; muốn dùng 4.5 từ code phải sửa chính sách (chưa sửa).
- Xin tăng hạn mức Haiku 5.5 (quota code `L-F26CA8D1`, "Global cross-region model inference tokens per minute for
  Anthropic Claude Haiku 5.5", vùng ap-southeast-1):
  - Form ghi: "Must be a number greater than or equal to the default quota value of 10000000" → KHÔNG xin 100.000 như
    Claude đề xuất được; thấp nhất là 10.000.000 (= mặc định AWS).
  - Claude bấm Cancel, CHƯA gửi; lịch sử yêu cầu vẫn "No requests found". Hỏi lại người dùng vì con số khác hẳn
    đã báo (gấp 100 lần).
  - Lưu ý: hạn mức là trần tốc độ, không phải tiền; tiền chỉ tính theo token thật dùng. Trần cao chỉ đáng lo nếu khóa
    bị lộ → đã có: khóa mặc định Inactive, chính sách chỉ gọi đúng mô hình, sẽ thêm giới hạn số lần gọi/ngày trong API.
- Tab trình duyệt đã đóng.

## 12/12/2026 16:56 — Gọi thử Haiku 5.5 lần 4 vẫn bị từ chối; TÌM RA NGUYÊN NHÂN: hạn mức tài khoản = 0

- Giờ lấy bằng `Get-Date` (16:54) trước khi thử; tức là ~8 giờ sau lần thử đầu (08:37), ~8 giờ sau khi gửi form Anthropic.
- Gọi thử Playground lần 4 (~16:55), Haiku 5.5 hồ sơ Global, câu "Tra loi dung 1 chu: OK": vẫn `AccessDeniedException`
  "anthropic.claude-haiku-5-5 is not available for this account… contact AWS Sales". Không tốn tiền.
- Vào Service Quotas (Bedrock, ap-southeast-1) chỉ để XEM, không đổi gì. Bằng chứng:

  | Hạn mức | Tài khoản đang có | Mặc định của AWS |
  |---|---|---|
  | Global cross-region tokens/phút — Claude Haiku 5.5 | **0** | 10.000.000 |
  | Global cross-region requests/phút — Claude Haiku 4.5 | 10 | 10.000 |
  | Global cross-region tokens/phút — Claude Haiku 4.5 | 5.000.000 | 5.000.000 |
  | Cross-region requests/phút — Claude 3 Haiku | 4 | 400 |

- Kết luận: tài khoản mới bị AWS hạ hạn mức; riêng Haiku 5.5 bị đặt về 0 nên mọi lệnh gọi bị chặn, không phải do form,
  thẻ hay chính sách IAM. Haiku 4.5 có hạn mức khác 0 (10 yêu cầu/phút), nhiều khả năng gọi được nhưng CHƯA thử (cần
  người dùng đồng ý vì là mô hình khác, đăng ký Marketplace khác, giá gấp 10).
- Hạn mức Haiku 5.5 ghi "Account level" = được xin tăng (Service Quotas → "Request increase at account level", miễn phí).
  Chưa gửi, chờ người dùng đồng ý. Đề xuất xin 100.000 tokens/phút (đủ ~10 câu/phút, xa dưới mặc định nên dễ duyệt).
  Chưa biết AWS duyệt mất bao lâu.
- Tab trình duyệt đã đóng. Không tạo, không sửa tài nguyên nào.

## 12/12/2026 08:49 — Đã gửi form "use case details" của Anthropic; gọi thử lần 3 vẫn "not available for this account"

- Người dùng chọn tên công ty "học viện hàng không việt nam vaa". Claude ghi trung thực là đồ án sinh viên của trường.
- Nội dung đã gửi (form trên console Bedrock, thông tin chuyển cho Anthropic):
  - Company name: "Vietnam Aviation Academy (VAA) - student project";
  - Website: link repo công khai trên GitHub của đề tài;
  - Industry: Education; Intended users: Internal users;
  - Mô tả (tiếng Anh, không thông tin cá nhân): dự án thực tập phi thương mại; trợ lý trả lời luật giao thông cho shipper
    xe máy; BM25 tự viết tìm đoạn trong văn bản luật công khai; Claude chỉ được trả lời từ các đoạn đó và phải dẫn nguồn;
    dùng để chấm offline (~170 câu) và demo trên lớp; lượng gọi thấp.
  - Kết quả: "Use case details for Anthropic submitted successfully" (~08:47); thông báo đòi form trên console biến mất.
- Gọi thử Playground lần 3 (~08:48): vẫn `AccessDeniedException` "anthropic.claude-haiku-5-5 is not available for this
  account…". Tài liệu AWS: sau khi đủ điều kiện có thể mất tới ~15 phút; xác minh tài khoản (bắt đầu ~08:37) tối đa ~2 giờ.
- Việc tiếp: gọi thử lại sau ~10:40. Vẫn lỗi thì kiểm phương thức thanh toán rồi mở Support case loại "Account and
  billing" (miễn phí) — soạn nội dung cho người dùng duyệt trước.
- Người dùng xác nhận AWS vừa tự trừ tiền thẻ thành công kỳ trước → phương thức thanh toán hợp lệ, không phải nguyên
  nhân bị chặn.
- Người dùng hỏi nếu Bedrock không dùng được thì sao. Claude liệt kê phương án dự phòng (CHƯA chốt, chờ kết quả thử lại):
  (1) mở Support case "Account and billing" (miễn phí, có thể chờ nhiều ngày); (2) thử Claude Haiku 4.5 trên Bedrock để biết
  bị chặn cả tài khoản hay chỉ Haiku 5.5 — giá Global Singapore 1 / 5 USD mỗi triệu token (bảng giá 08/12), gấp 10 lần
  Haiku 5.5, ước 170 câu ~0,9–2,5 USD; (3) mua thẳng Claude API (Console, nạp trước 5 USD, Haiku 5.5 cùng giá, không qua
  cổng của AWS); (4) mô hình không phải Anthropic trên Bedrock (vd Amazon Nova) — giá chưa tra, phải chấm lại 170 câu, code
  phải viết lại phần gọi; (5) chỉ giữ chế độ `trich` (miễn phí, đang chạy). Claude đề xuất: thử lại → song song (1)+(2) →
  vẫn bị chặn thì (3); (5) luôn là dự phòng cuối.

## 12/12/2026 08:44 — Cài Bedrock (QĐ-064): đã tạo chính sách + người dùng IAM; gọi thử Haiku 5.5 BỊ TỪ CHỐI 2 lần

- Người dùng đồng ý ("ok làm đi"): gọi thử Playground, tạo chính sách IAM, tạo người dùng IAM. Làm bằng trình duyệt của
  người dùng (Claude in Chrome, đã đăng nhập sẵn).
- Gọi thử Playground (Haiku 5.5, hồ sơ Global, câu "Trả lời ngắn trong 1 câu: đi xe máy ở Việt Nam có bắt buộc đội mũ bảo
  hiểm không?"):
  - lần 1 (~08:37): `AccessDeniedException` "Your account is currently being verified. Verification normally takes less
    than 2 hours…" (nếu quá 2 giờ thì AWS bảo viết thư cho bộ phận xác minh);
  - lần 2 (~08:41): `AccessDeniedException` "anthropic.claude-haiku-5-5 is not available for this account… contact AWS
    Sales". Bị từ chối nên không có token, không tính tiền.
  - Tra (tài liệu AWS model-access + troubleshooting, các câu hỏi trên re:Post): lỗi "not available for this account" là
    giới hạn ở mức tài khoản. Điều kiện trước: quyền Marketplace (root có), FORM "use case details" của Anthropic (CHƯA
    gửi), phương thức thanh toán hợp lệ. Đủ điều kiện mà vẫn lỗi thì AWS bảo liên hệ Sales / mở Support case. Trên re:Post
    nhiều tài khoản cũng gặp đúng lỗi này với Haiku 5.5 / Sonnet 5.5, có người chờ nhiều ngày.
  - Tài liệu AWS ghi form chỉ bắt buộc với mô hình cũ hơn Opus 4.7, nhưng console vẫn hiện yêu cầu → đoán sai ở QĐ-064;
    có thể phải gửi form.
- Form "Submit use case details for Anthropic" (đã mở xem rồi đóng, KHÔNG điền): tên công ty, website, ngành (có
  Education), người dùng là nội bộ / bên ngoài, mô tả ≤ 500 ký tự (không ghi thông tin cá nhân). Thông tin chuyển cho
  Anthropic → phải hỏi người dùng nội dung trước khi gửi.
- Đã tạo (IAM, toàn cục):
  - chính sách `thuctap-bedrock-goi-haiku` (Customer managed): đúng 3 câu lệnh như QĐ-064, IAM kiểm: Security 0 / Errors 0 /
    Warnings 0, tóm tắt "Bedrock — Limited: Read";
  - người dùng `thuctap-bedrock`: không mật khẩu console, không nhóm, chỉ gắn chính sách trên; CHƯA có khóa truy cập.
- Bẫy gặp khi làm (ghi CAN_NHO): trình soạn JSON chính sách IAM là Ace; gọi `ace.edit(phần_tử)` từ JS sẽ tạo trình soạn
  MỚI đè lên, form không nhận nội dung ("No actions specified"). Cách được: tải lại trang, chọn hết + xóa bằng phím, rồi dán.
- Thấy thêm khi làm (chưa đụng): tài khoản còn người dùng `thuctap-doc-s3` (khóa đang Active) và nhóm quản trị cũ
  (AdministratorAccess, 0 người).
- Còn dở: (1) gửi form use case — chờ người dùng duyệt nội dung; (2) chờ xác minh tài khoản rồi gọi thử lại; (3) người dùng
  tự tạo khóa cho `thuctap-bedrock`; (4) code chuyển sang Bedrock — cần xin cài `anthropic[bedrock]`.

## 12/12/2026 08:35 — Chốt Bedrock cho trợ lý luật (QĐ-064), tra mã mô hình trên console

- Người dùng chốt Bedrock, hỏi bật luôn hay bật thử rồi tắt, nhờ Claude cài đặt trên trình duyệt (đã đăng nhập AWS sẵn).
  Dặn: làm gì cũng ghi note để sau viết báo cáo.
- Ghi QĐ-064 TRƯỚC khi đụng tài khoản.
- Đọc tài liệu AWS (global-cross-region-inference, inference-profiles-prereq, model-access): mẫu chính sách 3 phần cho hồ sơ
  Global; trang Model access đã bỏ ở vùng thương mại; muốn chặn thì dùng chính sách Deny, xóa agreement không đủ.
- Console Bedrock Singapore (chỉ đọc; lần đầu trang báo "Unable to load content", tải lại thì được): Model ID
  `anthropic.claude-haiku-5-5`; hồ sơ duy nhất `global.anthropic.claude-haiku-5-5`; có thông báo "Submit use case details".
- Phát hiện: người dùng đang đăng nhập console bằng tài khoản ROOT.
- Chưa tạo / sửa gì trong tài khoản. Chờ người dùng đồng ý: gọi thử Playground (đồng ý EULA), tạo chính sách + người
  dùng IAM `thuctap-bedrock`.

## 12/12/2026 06:50 — Hiện trạng chatbot / RAG, dự báo 60 phút, tra giá Bedrock cho trợ lý luật

- Người dùng hỏi giao diện chat trên app, bot RAG ổn chưa, 60 phút có cần không. Kiểm lại:
  - app (`he_thong/app`) CHƯA có màn chat, `thiet_ke_app/` chưa có bản vẽ; API đã có `/api/hoi-luat`;
  - RAG: phần tìm xong (QĐ-050: Trúng@5 89,0%, đủ cụm + số 90,2% ở phần kiểm); phần sinh câu trả lời (chế độ `claude`)
    CHƯA chạy lần nào → hiện chỉ trả 3 đoạn nguyên văn; chưa lọc được câu ngoài phạm vi; chưa nhớ hội thoại;
  - 60 phút: theo QĐ-027 / QĐ-028, chuyến TB 21 phút, dự báo không làm tuyến đi ngay nhanh hơn đo được (+0,15%, CI chứa 0),
    lập trước 30 phút thì ngang hồ sơ. Claude đề xuất: ngừng tối ưu riêng 60 phút, KHÔNG đổi tiêu chí (QĐ-040 áp cả 3 tầm),
    báo cáo ghi thật; dồn công sang sửa giờ đến hứa sớm, giữ chắc 30 phút, chatbot. CHỜ người dùng đồng ý mới ghi QĐ.
- Tra giá Bedrock (AWS Price List công khai, `AmazonBedrockFoundationModels`, bản 08/12/2026; tệp ở scratchpad, không lưu):
  - Singapore (ap-southeast-1), Claude Haiku 5.5: CHỈ có hồ sơ Global (xử lý có thể ở vùng khác):
    vào 0,10 / ra 0,50 USD mỗi triệu token; đọc bộ nhớ đệm 0,01; ghi đệm 5 phút 0,125, 1 giờ 0,20.
    Prompt dài (> 100 nghìn token) 0,50 / 2,50.
  - us-east-1 có thêm giá theo vùng = Global + 10% (0,11 / 0,55).
  - Sonnet 5.5 Global 2 / 10; Opus 5.5 Global 4 / 20 (Singapore).
  - Giá mua thẳng Claude API (platform.claude.com/docs/en/about-claude/pricing, đọc 12/12): Haiku 5.5 0,10 / 0,50,
    Sonnet 5.5 2 / 10, Opus 5.5 4 / 20 → Bedrock Global = đúng giá mua thẳng. Batch giảm 50%.
  - Ước phí trợ lý luật với Haiku 5.5 (ngữ cảnh 3–7 nghìn token vào, 0,5–1,5 nghìn ra; CHƯA đo): ~0,0006–0,0015 USD/câu →
    chấm 170 câu ~0,09–0,25 USD.
  - Người dùng hỏi "nó sẽ tính những tiền gì". Kiểm bảng giá: Haiku 5.5 gọi theo nhu cầu (On-demand) CHỈ có 10 dòng giá, tất cả
    là token (vào / ra / ghi đệm / đọc đệm, thường và prompt dài) → không phí tháng, không phí theo giờ. Prompt của trợ lý
    tối đa 16.000 ký tự nên thực tế chỉ dính 2 dòng: token vào 0,10 và token ra 0,50. Tiền hiện ở mục AWS Marketplace của
    hóa đơn (mô tả "AWS Marketplace software usage"), không nằm dưới dòng Bedrock.
    Bẫy KHÔNG được bấm: Provisioned Throughput (thuê theo giờ / tháng; vd Claude Instant 54 USD/giờ ở Singapore),
    Knowledge Bases (kho vector tính theo giờ), bật lưu log gọi mô hình (tính phí lưu), Guardrails (tính theo lượng chữ).

## 12/12/2026 06:20 — Vai trò của VPS: để sau phục vụ app + web; AWS vẫn thu đều

- Người dùng hỏi sao không đưa API lên AWS, vì AWS vẫn thu dữ liệu hằng ngày. Trả lời: QĐ-017 (31/10) người dùng chọn
  VPS thay EC2 (EC2 ~10–15 USD/tháng, tín dụng đã hết). AWS chỉ THU bản gốc vào S3; bước xử lý (bạc / vàng / dự báo /
  hồ sơ) chạy ở máy bằng `cap_nhat_du_lieu.sh`, rồi `day_len_vps.py --chi-du-lieu` mới đưa lên VPS.
- Kiểm S3 lúc 06:17 (chỉ đọc): `tomtom_o` 10/12 đủ 288 / 288 lượt, 11/12 đủ 288 / 288, 12/12 có 76 lượt tới 06:16.
  Máy và VPS còn dừng ở 09/12 09:55 → chậm ~3 ngày vì chưa chạy `cap_nhat_du_lieu.sh` từ 09/12.
- Người dùng chốt: "thế để trên đó sau để app với web thôi ha" → API cứ nằm trên VPS, dùng cho app + web về sau.
  Không đổi gì trên VPS.

## 12/12/2026 04:10 → 04:40 — Commit + push; thêm `--ham` (dùng API trên VPS qua đường hầm SSH); hook chặn bí mật đọc thêm tệp VPS

- Người dùng: "commit rồi push đi chưa vội đưa ra internet nha nhưng mà nếu ko đưa ra thì đưa lên đó có sài đc ko m".
- Quét bí mật trước commit (IP / tên miền trong `vps.json`, mật khẩu `api.env`, giá trị `.env`, mẫu IP / email / khóa):
  - phát hiện tên miền của đồ án nằm trong 3 tệp note → thay bằng "tên miền của đồ án";
  - quét lại: sạch.
- Hook `.githooks/chan_bi_mat.py` trước chỉ đọc `.env` gốc. Nay đọc thêm `he_thong/vps/api.env`, `he_thong/vps/.env`, IP
  và tên miền trong `he_thong/vps/vps.json`; chặn commit mọi tệp `*.env`, `vps.json`, `dan_token_vao_day.txt`. Thử trong
  repo nháp với giá trị GIẢ: 7 / 7 ca đúng (1 ca sạch qua, 6 ca bị chặn).
- Bộ kiểm thử: 132 / 132 đạt.
- Câu hỏi "không đưa ra Internet thì dùng được không": thử đường hầm SSH tới container (không mở cổng, không link):
  - container không có cổng nào ra máy chủ (0);
  - "/" 200; `/api/thong-tin` không mật khẩu 401, có mật khẩu 200 (0,2 s); `/api/du-bao` 30 phút 200 (1,1 s);
    `/api/tuyen` 200 (1,05 s), đủ 3 phương án.
- Thêm `day_len_vps.py --ham [cổng]`: mở `http://localhost:8771`, chỉ nghe 127.0.0.1, Ctrl+C để đóng. Thử: 200 / 401 /
  200, cổng chỉ ở `127.0.0.1:8771`, đóng xong không còn nghe.
- Commit `953fc38` (mô hình, QĐ-051 → 061) + commit phần VPS (QĐ-062 / 063, hook, note), push nhánh `train-chinh-12-11`.
- Còn dở: như mục dưới, trừ "chưa commit". App điện thoại vẫn không vào được VPS khi chưa bật link.

## 12/12/2026 01:50 → 02:05 — Dọn bộ đệm build VPS; đưa API lên VPS lần đầu bằng Docker (QĐ-062)

- Người dùng: "xóa luôn bộ đệm build đi với lại check vps còn bao nhiu tài nguyên các loại".
  - Đã xóa bộ đệm build Docker 2,65 GB. Đĩa VPS từ 9,8 xuống 7,5 / 50 GB.
  - VPS: 4 nhân, RAM 5,8 GB (dùng 1,3 GB), không có swap.
- Người dùng trả lời câu hỏi đưa mô hình chốt lên VPS: "đưa lên luôn ko sao tách ra foder riêng đừng chạm vô hệ thống cũ
  là đc", rồi "à đc thì sài docker cho dự án lun m".
- Kiểm thì VPS CHƯA TỪNG có API thực tập. QĐ-061 ghi "VPS vẫn chạy mô hình cũ" là sai; đã đánh dấu sai và ghi QĐ-062
  (01:56) trước khi làm.
- Dò tệp: chạy đủ mọi đường API ở máy, móc vào lệnh mở tệp. API đọc 15 tệp dữ liệu và tốn ~1,3 GB RAM.
- Tệp mới:
  - `he_thong/vps/`: `Dockerfile`, `docker-compose.yml`, `requirements.txt` (ghim phiên bản), `day_len_vps.py`;
  - `.gitignore` thêm `vps.json`, `*.env`, `dan_token_vao_day.txt` của thư mục này.
- 01:58 → 02:02 chạy `day_len_vps.py`: lên `/opt/thuctap`, container `thuctap_api` khỏe, tự kiểm đạt. Máy và VPS ra trùng
  từng byte. Đồ án không đổi. Số liệu chi tiết ở QĐ-062.
- 02:20 → 02:45 người dùng: tên miền của đồ án còn 29 ngày là hết hạn → không gắn API vào tên miền (QĐ-063). Thêm
  link tạm Cloudflare Quick Tunnel vào script: `--mo-link` / `--tat-link`, kèm `--trang-thai` báo link. Đã kiểm mọi phần
  trừ bật link thật (chưa được bảo bật).
- Còn dở:
  - chưa ra Internet; khi cần thì `day_len_vps.py --mo-link`. Tunnel có tên miền thì chỉ làm khi có tên miền mới;
  - app Android chưa trỏ sang VPS;
  - VPS chưa tự cập nhật dữ liệu: sau `cap_nhat_du_lieu.sh` thì chạy `day_len_vps.py --chi-du-lieu`;
  - chưa commit (đã commit + push 04:40, xem mục trên).

## 09/12/2026 08:40 — Commit lần train giữa kỳ; cải tiến GBM cho lần train cuối (QĐ-051), chấm tuần kín (QĐ-052)

- Người dùng: "commit rồi push đi" → commit `d8ffa05` (14 tệp, đã quét bí mật), push nhánh `train-chinh-12-11`.
- Người dùng: "giờ làm gì tiếp m tro ly thi de sau". Claude đề xuất làm tiếp phần lõi: sửa đúng chỗ làm giữa kỳ hụt vạch.
- Bộ thu AWS vẫn đều: 08/12 đủ 288 / 288 lượt (cả TomTom ô và sự cố), 09/12 tới 08:41 có 105 lượt.
- Hai phát hiện (chi tiết ở QĐ-051):
  - GBM 60 phút giữa kỳ dừng ở đúng trần 400 vòng, tức chưa hội tụ;
  - mô hình chỉ có hồ sơ ngày thường / cuối tuần, trong khi mốc tiêu chí tính theo từng thứ.
- Ghi QĐ-051 (biến thể V0 / V1 / V2 + luật chọn ≥ 0,2%) TRƯỚC khi chạy.
- Mã:
  - `mo_hinh/ho_so_lich_su.py`: thêm `theo_thu=` (7 nhóm theo thứ thay cho 2 nhóm ngày thường / cuối tuần). Mặc định
    giữ như cũ.
  - `mo_hinh/dac_trung.py`: `BangHoc(ho_so_thu=True)` thêm 3 đặc trưng `THEM_THU`. Mặc định tắt, nên các mô hình đã
    lưu vẫn khớp cột.
  - `kiem_thu/test_moc_so_sanh.py`: thêm `test_ho_so_theo_thu`; 12 / 12 qua.
  - `mo_hinh/thu_cai_tien_cuoi.py` (mới): học V1 / V2, chấm trên bộ ô chặt 27/11 → 02/12. Tự kiểm V0 và LS phải ra đúng
    số đã báo.
- ~08:46 chạy `thu_cai_tien_cuoi.py` ở chế độ nền (~2 giờ). Log ở `mo_hinh/ket_qua/thu_cai_tien_cuoi/log.txt`.
- ~08:48 ghi QĐ-052 (kế hoạch chấm tuần 03/12 → 08/12) khi chưa có số chọn nào; viết `mo_hinh/kiem_tuan_03_12.py`
  (thiếu cờ `--da-dang-ky` thì tự dừng, đã thử: exit 1).
- 09:55 `thu_cai_tien_cuoi.py` xong (exit 0, 4.087 s). Tự kiểm khớp số giữa kỳ. Số CHỌN, không phải số báo cáo:
  - 15 phút: V2 chỉ giảm 0,10% → giữ V0 (thấp hơn LS 20,10%).
  - 30 phút: V2 giảm 1,60% → chọn V2, qua vạch (11,00%).
  - 60 phút: V1 giảm 0,02% (trần mới tự dừng ở 427 vòng, tức lý do 1 sai), V2 thêm 0,15% → giữ V0 (9,78%). Kể cả nhận
    V2 thì cũng chỉ 9,94%: 60 phút vẫn hụt vạch.
  - Bảng đủ ở QĐ-051 mục "Kết quả".
- ~09:57 kéo S3 + dựng bạc / vàng (`BO_LOI_NGUON=1 bash he_thong/cap_nhat_du_lieu.sh`) cho QĐ-052. Log ở
  `mo_hinh/ket_qua/kiem_tuan_03_12/log_du_lieu.txt`. `du_bao_moi.py` trong đó không in MAE ô sau 02/12, nên tuần kín
  vẫn chưa ai nhìn.
- 10:23 dữ liệu xong (exit 0): `kiem_du_lieu` 816 / 816 ĐẠT, pytest 119 qua; dữ liệu tới 09/12 09:45.
- Rà khoảng "đường trống" mới cho 03/12 → 08/12 theo cách QĐ-040: chỉ 07/12 13:40 – 13:45 lệch +5,4 điểm, nhưng chỉ 25,9%
  ô trống, km/h bình thường → không phải lỗi nguồn, không thêm khoảng nào. Ghi vào QĐ-052 trước khi chấm.
- 10:26 chạy `kiem_tuan_03_12.py --da-dang-ky` ở chế độ nền (B chấm trước, rồi học A 3 tầm). Log ở
  `mo_hinh/ket_qua/kiem_tuan_03_12/log.txt`.
- 11:19 xong (exit 0, 3.174 s). **Tiêu chí ≥ 10% cả 3 tầm: A và B đều KHÔNG ĐẠT** (bảng ở QĐ-052 mục "Kết quả"):
  - B giữa kỳ, không học lại: thấp hơn LS 20,14 / 9,65 / 9,74%, gần đúng số tuần 27/11. Hụt vạch lặp lại ở tuần khác.
  - A cải tiến, học tới 02/12: 18,74 / 9,86 / 8,53%.
    - GBM của A tốt hơn B ở cả 18 / 18 (ngày × tầm), nhưng LS có thêm 1 tuần lịch sử giảm 2,1% → khoảng cách co lại.
  - Mưa tối đa 2,5 mm/h → chưa kiểm được khi mưa.
- Cập nhật KE_HOACH dòng 5, CAN_NHO (LS mạnh dần theo số tuần; `sed -i` đổi CRLF).
- Sửa đơn vị MAE ghi nhầm "km/h" trong bảng QĐ-051 / QĐ-052 → điểm % tốc độ tương đối (như mọi MAE khác).
- Người dùng: "ok làm tiếp đi". 15:28 ghi QĐ-053 (chọn cấu hình cho lần train cuối trên tuần 03/12 → 08/12 đã chấm:
  V0 / V2 / V3 = thêm gốc theo thứ; luật chuỗi ≥ 0,2%) TRƯỚC khi chạy.
- Viết `mo_hinh/chon_cau_hinh_cuoi.py`; 15:29 chạy ở chế độ nền (học V2_15, V3_30, V2_60, V3_60 rồi chấm). Log ở
  `mo_hinh/ket_qua/chon_cau_hinh_cuoi/log.txt`.
- 16:55 QĐ-053 xong (tự kiểm khớp). Chọn 15 V0 / 30 V3 / 60 V2; thấp hơn LS (số CHỌN, lạc quan) 18,74 / 10,21 / 8,82%. Gốc theo thứ giúp 30 phút (+0,39%) nhưng làm 60 phút tệ hơn (−0,20%) → giả thuyết cho 60 phút sai. 60 phút hụt nặng nhất ở T7 / CN (7,4 / 7,2%). Ghi phần Kết quả vào QĐ-053, cập nhật KE_HOACH hàng 5.
- Người dùng: "ok chạy xong báo t nha" (cho làm hướng dò cây to hơn + trộn với LS cho 60 phút). 19:41 ghi QĐ-054 (dò trên tuần trong 27/11 → 02/12, xác nhận trên 03/12 → 08/12, luật ≥ 0,2%) trước khi chạy. Viết `mo_hinh/do_60_phut.py`; 19:43 chạy ở chế độ nền (log `mo_hinh/ket_qua/do_60_phut/log.txt`).
- 19:45 tự kiểm tuần trong khớp (V2 5,937, LS 6,592). 21:35 QĐ-054 xong (exit 0). Tuần trong: 127 lá −0,27%, 255 lá −0,30% nữa → chọn G2; trộn với LS / hồ sơ không giúp (a = b = 0). Xác nhận 03/12 → 08/12: G2 5,897 so V2 5,933 (−0,61%, tốt hơn 6/6 ngày) → nhận G2; 60 phút thấp hơn LS 9,37% [8,39; 10,38] (số lạc quan) → vẫn hụt 10%. G2 dừng ở 945 / 1.000 vòng, sát trần. Ghi Kết quả vào QĐ-054, cập nhật KE_HOACH hàng 5, thêm 1 bẫy vào CAN_NHO.
- Người dùng: "chạy đi" (cây to hơn cho 30 / 60 phút). 10/12 07:27 ghi QĐ-055 trước khi chạy; viết `mo_hinh/do_cay_to.py`; 07:27:37 chạy ở chế độ nền (log `mo_hinh/ket_qua/do_cay_to/log.txt`).
- 07:29 tự kiểm 30 phút tuần trong khớp (V2_30 5,860, LS 6,584). Tuần trong 30 phút: G0 (V3, 63 lá) 5,835 → G2 (255 lá) 5,799, giảm 0,62% → nhận G2. 08:12 học lại G2 30 phút trên phần học đầy đủ thì **hết bộ nhớ** (không cấp được 7,19 GiB khi sklearn chia thùng dữ liệu): tiến trình đã chấm 2 lần trước đó, phần bộ nhớ để lại không trả hết. Chưa ra số xác nhận nào.
- Sửa `do_cay_to.py`: mô hình chưa có thì học trong tiến trình con (`--hoc`), tiến trình mẹ in bộ nhớ đang giữ trước khi học; mô hình ra y hệt (cùng hàm, cùng random_state). Log lần 1 giữ ở `ket_qua/do_cay_to/log_lan1_het_bo_nho.txt`. 08:13 chạy lại: học G2 30 phút trong tiến trình mới trước, rồi chạy tiếp script (dùng lại mô hình đã lưu).
- 08:38 học xong G2 30 phút trên phần học đầy đủ (tiến trình mới, 22.812.049 dòng, 312 vòng). Chạy tiếp script: tự kiểm khớp; **30 phút xác nhận 03/12 → 08/12: G2 5,795 so V3 5,831 (−0,62%, 6/6 ngày) → nhận G2; thấp hơn LS 10,76% [9,91; 11,59]** (số lạc quan). 60 phút: tự kiểm tuần trong khớp (G2 5,903, LS 6,592); tiến trình mẹ giữ 1,1 GiB trước mỗi lần học; G3 (511 lá) tuần trong 5,890 (−0,22% → nhận), nhưng chạm trần 2.000 / 2.000 vòng (4.884 s).
- ~10:12 bắt đầu học G3 60 phút trên phần học đầy đủ (tiến trình con). **Máy sập** trong khoảng 10:12 → 10:29: màn hình xanh, mã 0x10E VIDEO_MEMORY_MANAGEMENT_INTERNAL (trình quản lý bộ nhớ của driver đồ họa), có minidump `C:\WINDOWS\Minidump\121026-38390-01.dmp`; máy khởi động lại 10:29. Việc học không dùng GPU, nhưng sập đúng lúc bước tốn bộ nhớ nhất đang chạy, nên chưa loại được áp lực bộ nhớ là một phần nguyên nhân. Chưa có `60_G3_xac_nhan.joblib`.
- 16:36 người dùng hỏi chạy lại được không. Kiểm: các mô hình 30_G0/G2_trong, 30_G2_xac_nhan, 60_G3_trong còn đủ (chạy lại thì dùng lại); chỉ thiếu bước học G3 đầy đủ + chấm xác nhận 60 phút. Ghi kết quả một phần vào QĐ-055, cập nhật KE_HOACH hàng 5, thêm 1 bẫy vào CAN_NHO.
- Người dùng: "chạy di". 17:19 chạy lại `do_cay_to.py` (bộ nhớ cam kết còn trống 19,3 / 30,7 GB). Log lần 2 (máy sập) giữ ở `log_lan2_may_sap.txt`, kết quả một phần ở `ket_qua_lan2_mot_phan.json`.
- 17:33 lần chạy lại **hết bộ nhớ lần nữa** (máy không sập): tiến trình con học G3 60 phút không cấp được 2,04 GiB ngay lúc dựng X — khi đó còn giữ cả bảng d, bản chép phần học, phần kiểm tra lẫn a; tiến trình mẹ giữ 1,1 GiB; máy còn trống 17,8 / 30,7 GB cam kết (tệp hoán đổi sau khởi động lại về 15,7 GB, tự lớn dần khi cần; trước khi sập là ~21 GB). Mọi phần chấm trước đó vẫn khớp số cũ. Log ở `log_lan3_het_bo_nho.txt`.
- Thử bớt bộ nhớ lúc fit bằng cách đưa sklearn mảng float64 xếp theo dòng (`fit_tiet_kiem(c_order=True)`): test y hệt đạt, nhưng ĐO trên bảng giả 2 triệu × 47 thì tốn hơn (thêm 1,79 so 1,45 GiB khi fit) vì sklearn vẫn tách cột phân loại / cột số rồi ghép lại → **bỏ, trả `thu_dich_mat_mat.py` và test về nguyên như git**. Sửa thật trong `do_cay_to.py`: `hoc()` bỏ bang.d / hoc / kiem ngay sau khi có a (bang.X không dùng tới), in bộ nhớ từng bước (`[bo nho]`).
- 17:39 chạy: học G3 60 phút đầy đủ trong tiến trình riêng (không có tiến trình mẹ), xong mới chạy tiếp script.
- 17:40 **hết bộ nhớ lần 3**, lần này ở trong sklearn: bước dựng bảng đã qua (đỉnh 12,9 GiB; bỏ d / hoc / kiem còn 5,0 GiB; trước fit 5,3 GiB), nhưng lúc sklearn tách cột phân loại / cột số rồi ghép lại (ColumnTransformer.hstack) không cấp được 7,18 GiB. Ước đỉnh khi fit ~20 GiB (bảng float32 ~4 + cột số float64 ~7,5 + bản ghép ~7,2 + nền), máy rảnh chỉ còn ~17,8 GB cam kết. Log ở `log.txt`.
- Rủi ro lớn hơn lộ ra: bộ nhớ khi học tỉ lệ với số dòng, KHÔNG phụ thuộc số lá. 5 tuần = 22,8 triệu dòng (60 phút) đã chạm trần máy; lần train cuối ~12 tuần ≈ 55–60 triệu dòng → cần ~50 GB → không học nổi trên máy này với cách hiện tại, kể cả cấu hình giữa kỳ. lightgbm / xgboost chưa cài.
- Người dùng hỏi nên chọn hướng nào; Claude đề xuất bỏ G3, thử lấy mẫu dòng; người dùng "ok". 18:30 ghi QĐ-056 trước khi chạy; viết `mo_hinh/thu_lay_mau.py`; 18:31 chạy ở chế độ nền (log `mo_hinh/ket_qua/thu_lay_mau/log.txt`).
- 19:33 QĐ-056 xong (tự kiểm khớp). Học trên 50% dòng: MAE tăng −0,04 / +0,07 / +0,15% (15 / 30 / 60 phút) → dùng được; 30% dòng: +0,00 / +0,02 / +0,22% → không (60 phút vượt 0,2%). Không lần nào hết bộ nhớ; tiến trình học 50% giữ ~3,2 GiB trước fit, đỉnh vẫn là lúc dựng bảng (12,9 GiB). Ghi Kết quả vào QĐ-056, cập nhật KE_HOACH hàng 5, thêm 1 bẫy vào CAN_NHO.
- 11/12 01:13–01:25 (người dùng: "ok chạy xong báo t nha"): ghi QĐ-057 lúc 01:18 trước khi chạy. Thêm lớp `BangGon` vào `mo_hinh/dac_trung.py`: đọc từng tệp ngày, chỉ giữ 3 cột hẹp để dựng R, lấy mẫu dòng học trước khi dựng X. `BangHoc.X` nay tra vị trí qua `vi_tri()` (BangHoc vẫn theo chỉ số dòng; số không đổi). Kiểm trước: 43 tệp cùng lược đồ, cùng bộ `loai`, cột bool không có ô trống. Thêm `kiem_thu/test_bang_gon.py` (4 tệp ngày thật): 26/26 đạt cùng test_moc_so_sanh và test_fit_tiet_kiem. Viết `mo_hinh/kiem_bang_gon.py` (luật 2 + 3 trên dữ liệu thật, đo bộ nhớ, chạy ở mức ưu tiên thấp).
- 01:25: máy đang chạy game của người dùng, RAM trống 2,9 GB, cam kết còn 9,5 GB; đường cũ cần ~13 GB → không chạy lúc này. Đặt tác vụ nền chờ game tắt, 90 giây sau mới chạy `kiem_bang_gon.py` (log `mo_hinh/ket_qua/kiem_bang_gon/log.txt`).
- 01:21 game đã tắt (RAM trống 6,6 GB, cam kết 15,1 GB); `kiem_bang_gon.py` chạy 01:22 → 02:00, ĐẠT cả 3 luật QĐ-057: X + đích trùng mã băm ở 3 tầm, 3 mô hình 50% học lại giống hệt từng cây và từng số dự báo. Đỉnh bộ nhớ: đường cũ 12,9 GiB lúc dựng; đường mới dựng 2,6 GiB, X 6,2 GiB, fit 10,6–11,2 GiB. Sửa nhận định QĐ-056: nút thắt giờ là fit, theo số dòng mẫu (~11,2 GiB ở ~11,4 triệu dòng). Ghi Kết quả QĐ-057, KE_HOACH hàng 5, sửa mục bộ nhớ trong CAN_NHO.
- 02:05–02:20 (người dùng: "ok chạy xong báo t nha" cho việc 1 chấm gọn + việc 2 sự cố / thời tiết): thêm `BangGon.hep_hoc()`, `BangGon.dong_tu()`; `kiem_tuan_moi.moc()` tra qua `vi_tri()`; tệp mới `mo_hinh/cham_gon.py`, `mo_hinh/kiem_cham_gon.py`, `mo_hinh/ablation_cuoi.py`; thêm 2 bài vào `kiem_thu/test_bang_gon.py` (28/28 đạt). Ghi QĐ-058 và QĐ-059 lúc 02:20 trước khi chạy.
- 02:20: chạy nền `kiem_cham_gon.py` (log `mo_hinh/ket_qua/kiem_cham_gon/log.txt`); đạt thì tự chạy tiếp `ablation_cuoi.py` (log `mo_hinh/ket_qua/ablation_cuoi/log.txt`), ~2 giờ cả hai.
- 02:37 QĐ-058 ĐẠT: chấm gọn ra trùng mã băm mọi mảng ở 3 tầm × 3 mô hình, MAE đúng số QĐ-056; đỉnh bộ nhớ khi chấm 12,9 → 4,7 GiB. `ablation_cuoi.py` tự chạy tiếp.
- 02:37 → 03:44: `ablation_cuoi.py` học xong 5/6 mô hình (15 bỏ sự cố / bỏ thời tiết, 30 cả hai, 60 bỏ sự cố; mỗi cái lưu .joblib rồi mới ghi .json). 03:44:29 Windows Update (MoUsoCoreWorker) tự khởi động lại máy, 03:47:53 khởi động lại lần 2 (TrustedInstaller) — khởi động lại có kế hoạch, KHÔNG phải sập (không có minidump mới). Mất mô hình thứ 6 đang học dở (60 phút bỏ thời tiết), không hỏng tệp nào. Log cũ giữ ở `log_lan1_may_cap_nhat.txt`.
- 10:54 người dùng hỏi máy tự khởi động lại có sao không; chạy lại `ablation_cuoi.py` (chỉ học mô hình còn thiếu rồi chấm, ~30 phút).
- 11:29 QĐ-059 xong (tự kiểm khớp). Bỏ sự cố: MAE +0,11 / +0,11 / −0,07% (15 / 30 / 60 phút); trên đoạn đang có sự cố +0,21 / +0,26 / −0,17%. Bỏ thời tiết: +0,01 / +0,08 / −0,21%. Tập mưa chỉ 9 khối → không đủ để kết luận; tuần kiểm tra mưa lớn nhất 2,5 mm/h. Mọi chênh ≤ 0,36%, cùng cỡ nhiễu do điểm dừng sớm (số vòng 60 phút: đủ 369 / bỏ sự cố 544 / bỏ thời tiết 1.000) → chỉ kết luận chắc ở 15 phút. Ghi Kết quả QĐ-059, KE_HOACH hàng 6, CAN_NHO.
- 14:49–14:55 (người dùng hỏi "m nghĩ cái nào ok hơn", nghe đề xuất rồi "ok thế 1 đi"): ghi QĐ-060 (14:50) và QĐ-061 (14:52) trước khi chạy. Viết `mo_hinh/ablation_vong_co_dinh.py`: 3 tầm × 3 bản, tắt dừng sớm, số vòng 173 / 512 / 1.000; chạy nền từ 14:51 (log `mo_hinh/ket_qua/ablation_vong_co_dinh/log.txt`, ~2,5–3 giờ). Viết lại `mo_hinh/du_bao_moi.py` theo QĐ-061: cấu hình chốt học tới 02/12 19:45, `BangGon`, tự kiểm 5,273 / 5,795 / 5,897 trên bộ ô chặt, tệp mô tả .json; `kiem_tuan_moi.py` giữ mốc giữa kỳ của riêng nó. pytest test_bang_gon + test_moc_so_sanh 25/25 đạt. `du_bao_moi.py` tự chạy sau khi QĐ-060 xong (log `mo_hinh/ket_qua/du_bao_moi_qd061_log.txt`); chưa đụng VPS.
- 16:55 QĐ-060 xong (tự kiểm LS khớp). Bỏ sự cố: +0,04 / +0,01 / +0,01% toàn bộ, +0,17 / +0,18 / +0,07% ở đoạn có sự cố; bỏ thời tiết: +0,00 / −0,05 / −0,02%. Thời tiết 30 phút và sự cố 60 phút đổi chiều so với QĐ-059 → nằm trong nhiễu của cách học. Chắc chắn chỉ có: sự cố giúp ~0,2% ở đoạn đang có sự cố, 15 / 30 phút. Giữ cấu hình chốt. Ghi Kết quả vào QĐ-060, KE_HOACH dòng 6, CAN_NHO.
- 16:56 → 16:59 `du_bao_moi.py` mới (QĐ-061) tự kiểm đúng 5,273 / 5,795 / 5,897, ghi `du_bao_gbm_ls_2026-12-09.parquet` + `.json` (02/12 21:00 → 09/12 09:45); tệp cũ cùng ngày chuyển vào `ket_qua/du_bao_cu/`. So với mô hình giữa kỳ trên cùng ô: MAE thấp hơn 0,4 / 3,3 / 1,7% (lạc quan, xem QĐ-061). Chạy thử API ở máy (preview `thuc-tap-web`, cổng 8770): `/api/thong-tin`, `/api/du-bao` 4 tầm đều đúng; đã tắt máy chủ thử. Chưa đụng VPS.
- Còn dở: đưa mô hình chốt lên VPS (chờ người dùng); số dòng mẫu cho lần train cuối chưa chốt (QĐ riêng); đăng ký trước tuần thi 01/2027; chưa commit.

## 08/12/2026 19:13 — Chạy lần train giữa kỳ (QĐ-040), trễ 5 ngày

- 30/11 → 07/12 người dùng làm báo cáo đồ án chuyên ngành, không đụng thực tập. 08/12 quay lại: "kéo dữ liệu và bắt
  đầu xử lý đi… làm hết đi" (người dùng đi vắng, giao chạy hết).
- Bộ thu AWS chạy đều: `tomtom_o` trên S3 đủ 288 tệp/ngày 29/11 → 07/12; 08/12 tới 19:06 có 230 tệp.
- 19:11 chạy `bash he_thong/train_giua_ky.sh --hoc-sau`, rồi DỪNG ngay lúc còn kéo S3. Lý do: chế độ `that` không cắt
  cuối dữ liệu, chạy hôm nay thì tuần kiểm tra kéo tới 08/12, lệch kế hoạch đăng ký trước. Đã dừng cả tiến trình con
  (aws s3 sync, cap_nhat_du_lieu.sh).
- Sửa: `mo_hinh/train_giua_ky.py` (`cuoi = 2026-12-02 23:45` cho chế độ `that`), `he_thong/train_giua_ky.sh` (biến `CUOI`,
  thêm `--cuoi` cho ablation và Graph WaveNet). Lý do + lệch còn lại ghi ở QĐ-040, mục "Bổ sung 08/12".
- 19:13 chạy lại `bash he_thong/train_giua_ky.sh --hoc-sau` (giữ máy thức, máy cắm sạc). Dự kiến 9–11 giờ.
  - Bước 1 xong 20:03 (50 phút). Bước 2 DỪNG: `kiem_du_lieu` bắt khoảng "đường trống" MỚI 01/12 08:30 → 09:25
    (92–96% ô, ~30,7 km/h, giờ cao điểm sáng thứ Ba) — lỗi nguồn cùng kiểu 31/10. Chỉ mục này không đạt.
  - Thêm `('2026-12-01 08:15', '2026-12-01 09:45')` vào `xu_ly/loi_nguon.py`; hai đầu theo quy tắc "cao hơn trung vị cùng
    giờ của 6 ngày thường quá 4,4 điểm" (QĐ-040, mục 20:05).
- 20:06 chạy lại toàn bộ lần 3. Bước 1 xong 20:35 (vàng bỏ 1.572.986 dòng trong 2 khoảng lỗi nguồn); bước 2 ĐẠT
  797/797, pytest 115/115. Bước 3 HẾT BỘ NHỚ khi fit GBM 15 phút (cần thêm 6 GB). Chưa in số nào.
- Sửa bộ nhớ, không đổi mô hình: `mo_hinh/dac_trung.py` (`tra_bo_nho_dem`), `mo_hinh/thu_dich_mat_mat.py`
  (`fit_tiet_kiem`), `mo_hinh/train_giua_ky.py` (bỏ `a`, `bang` lúc fit). Thêm `kiem_thu/test_fit_tiet_kiem.py` (3 bài,
  qua). Chi tiết QĐ-040 mục 20:40.
- 20:49 chạy lại toàn bộ lần 4; ghi bộ nhớ 20 giây/lần vào tệp tạm để biết đỉnh.
  - Bước 1–2 qua (pytest 118/118). Bước 3: GBM 15 / 30 phút học 451 s / 696 s, đỉnh cam kết 31,9 / 32,6 GB.
  - **22:00 kết quả GBM: thấp hơn lịch sử 20,1 / 9,6 / 9,8% → tiêu chí 10% KHÔNG ĐẠT** (hụt sát ở 30 / 60 phút).
    MAE GBM mới 5,256 / 5,946 / 5,923; tốt hơn GBM cũ 2,2 / 2,3 / 5,4%. Chi tiết QĐ-040 mục "KẾT QUẢ GBM".
  - 22:03 bước 4 ablation (35 phút): hồ sơ là nhóm quan trọng nhất; thời tiết chưa giúp (tuần chỉ mưa nhỏ).
  - 22:38 → 01:58 bước 5 chấm tuyến 6 ngày: D so với A không chậm hơn 90,6%, nhanh hơn 10,72% → tiêu chí QĐ-034 ĐẠT.
  - 09/12 01:58 bước 6 Graph WaveNet (diễn tập 28/11 mất 244 phút). Vòng 1 mất 445 s, gấp đôi diễn tập (205 s).
    Mẫu học nhiều hơn 30% (2367 so với 1819), và GPU GTX 1650 đang chạy chung với game của người dùng (`fczf.exe`
    Garena, 98% GPU). Không tắt game. Ước bước 6 xong khoảng trưa 09/12.
  - ~03:00 gửi thông báo cho người dùng; ~04:30 người dùng tắt game, từ đó ~266 s/vòng.
  - 06:31 bước 6 xong, dừng sớm ở vòng 42; cả `train_giua_ky.sh` exit 0. GWN 5,61 / 6,13 / 6,22, kém GBM 3–7%, F1 bắt kẹt
    nhỉnh hơn chút (QĐ-040 mục "Graph WaveNet").
  - Đỉnh bộ nhớ cả lần chạy: cam kết 32,7 / 33,7 GB (22:24, ablation); Python lớn nhất 17,2 GB (21:14, `du_bao_moi.py`
    ở bước 1).
- 06:32 → 06:50 chuyển API sang mô hình mới: chạy `du_bao_moi.py`.
  - Tự kiểm lệch nhẹ, lần ra: bộ ô chấm của `train_giua_ky.py` có 0,2–0,7% ô giờ đích rơi vào 03/12 00:00–00:45.
  - Chấm lại trên bộ ô chặt: thấp hơn LS 20,10 / 9,55 / 9,78%, vẫn KHÔNG ĐẠT, kết luận không đổi.
  - Sửa tự kiểm của `du_bao_moi.py` theo đúng bộ ô cũ → khớp từng số. Tệp dự báo 08/12 giờ là của mô hình mới.
  - pytest 118/118. Chi tiết QĐ-040 các mục "Lệch bộ ô chấm" và "06:32".
- Còn dở:
  - CHƯA commit (chờ người dùng).
  - Tuần 03–08/12 chỉ chấm khi có kế hoạch đăng ký trước.
  - Lần train cuối: lọc giờ đích ≤ mốc cuối trong bước chấm.
  - Trợ lý luật: chờ người dùng chọn Console hay Bedrock.
- 03/12 → 08/12 giữ làm tuần chưa ai nhìn: không đọc MAE của khoảng này (dòng MAE theo ngày trong
  `log_du_lieu.txt` cũng không đọc).
- 09/12 02:10 → 02:25, trong lúc chờ bước 6: sửa sẵn MÃ cho phần "sau khi train" của QĐ-040 (CHƯA chạy, chạy giữa chừng dễ
  tràn RAM làm hỏng bước 6). Chi tiết ở QĐ-040, mục "Sau khi train — chuyển sang mô hình mới".
  - `mo_hinh/du_bao_moi.py`: HET_HOC 26/11 19:45, CUOI_CU 02/12 23:45, KY_VONG 5,256 / 5,946 / 5,923.
  - `mo_hinh/kiem_tuan_moi.py`: trỏ mô hình mới, chấm từ 03/12; thiếu cờ `--da-dang-ky` thì dừng.
  - `mo_hinh/train_giua_ky.py`, `mo_hinh/soi_ngay_le_chung.py`: giữ mô hình 08/11 bằng hằng riêng.
  - `he_thong/cap_nhat_du_lieu.sh`: BO_LOI_NGUON mặc định bật.

## 29/11/2026 06:00 — HOÃN thử chế độ gọi Claude tới sau 03/12 (người dùng)

- Người dùng: "để từ từ rồi làm test cái đó đc ko m note lại đi chờ tói 3 thang 12 rồi mình làm típ".
- Đã rõ trước khi hoãn:
  - Gọi Claude từ code cần tài khoản API riêng (platform.claude.com, Claude Console), tính tiền riêng, KHÔNG dùng gói
    claude.ai đang xài. Người dùng đã có tài khoản Console (tổ chức cá nhân), số dư 0 USD, chưa tạo khóa.
  - Dự định: nạp **5 USD**, **tắt tự động nạp thêm**, thử bằng **Haiku 5.5** (`claude-haiku-5-5`, 0,10 / 0,50 USD mỗi
    triệu token khi câu gửi ≤ 100 nghìn token — người dùng chụp bảng giá trên Console). Ước 0,001–0,002 USD/câu,
    170 câu ~0,2–0,3 USD (chưa đo). Haiku hay sai thì thử Sonnet 5.5 (2 / 10 USD), 170 câu ~2–3 USD.
  - Khóa chỉ đặt trong một tab Terminal (lệnh Read-Host -AsSecureString), KHÔNG `setx` cho cả máy (Claude Code có thể
    chuyển sang tính tiền API), không dán vào chat, không ghi vào tệp dự án.
- Code `he_thong/tro_ly_luat/tra_loi.py` CHƯA đổi: vẫn `MO_HINH = 'claude-opus-5-5'` + `fallbacks="default"`. Người dùng
  chặn lần sửa sang Haiku lúc còn đang hỏi — chờ người dùng bảo làm tiếp mới sửa.
- Người dùng hỏi lại "bữa m bảo có đưa lên aws": đúng, QĐ-030 (13/11) và Y_TUONG có ghi phương án gọi mô hình QUA
  AMAZON BEDROCK để củng cố phần AWS của đề tài. Hôm nay Claude chỉ nói tới Console mà quên nhắc phương án này.
  → Sau 03/12 phải CHỌN trước: Console (tài khoản riêng, 5 USD) hay Bedrock (tính vào tài khoản AWS, tín dụng đã hết
  hạn, Budgets 2 USD; người dùng tự bật quyền dùng mô hình + tạo quyền IAM gọi mô hình, hồ sơ `thuctap-doc` chỉ đọc).
  Dù chọn gì: CHỈ bước gọi mô hình lên Bedrock, tìm kiếm vẫn BM25 tự chạy; KHÔNG dùng Bedrock Knowledge Bases (kho vector
  tính phí theo giờ, bẫy đã ghi ở QĐ-030). Phần tìm kiếm lai BM25 + vector của QĐ-030 cũng chưa làm (mới BM25).
- Người dùng hỏi "chọn cái nào tối ưu hơn". Claude ĐỀ XUẤT (chưa chốt) **Bedrock**:
  - lý do: đề tài ghi rõ dùng dịch vụ AWS, chênh tiền không đáng kể với Haiku;
  - điều kiện:
    - lúc làm phải kiểm Bedrock có Haiku 5.5 ở vùng gần không (tài liệu chưa xác nhận); không có thì dùng mô hình Claude
      khác trên Bedrock, hoặc quay về Console;
    - AWS trả sau, không có trần cứng như 5 USD trả trước (Budgets chỉ gửi email), nên phải:
      quyền IAM chỉ cho gọi đúng 1 mô hình + giới hạn số lượt / số tiền mỗi lần chạy ngay trong code + giữ báo động 2 USD.
  - Còn "Claude Platform on AWS" (Anthropic vận hành, tính tiền qua AWS Marketplace, API giống hệt bản gốc, mã chỉ đổi
    lớp client): xem thêm lúc làm.
- Việc khi làm tiếp (sau 03/12):
  0. Chọn Console hay Bedrock (trên).
  1. Người dùng nạp tiền + tạo khóa + đặt khóa trong tab Terminal (nếu Console).
  2. Đổi mô hình mặc định sang Haiku; bỏ `fallbacks` khi dùng Haiku (Haiku 5.5 không có dự phòng phía máy chủ); thêm
     giá Haiku / Sonnet vào `GIA_USD_MTOK`.
  3. Xin phép rồi `pip install anthropic`.
  4. `python danh_gia/rag/cham_tra_loi.py --claude --phan chinh --toi-da 10` trong đúng tab có khóa; báo đúng số / dẫn
     đúng / số bịa / phí thật. Đạt thì chạy phần kiểm.

## 29/11/2026 (tới 05:22) — trợ lý luật: tìm kiếm + trả lời (QĐ-050)

- Người dùng: "làm tiếp phần tìm kiếm và trả lời của bot đi".
- Tệp mới:
  - `he_thong/tro_ly_luat/tim_kiem.py` (BM25 + bảng từ đời thường + hệ số ưu tiên + mã biển);
  - `he_thong/tro_ly_luat/tra_loi.py` (ngữ cảnh theo nhóm; chế độ `trich` miễn phí, chế độ `claude` có phí);
  - `danh_gia/rag/cham_tim_kiem.py`, `danh_gia/rag/cham_tra_loi.py`;
  - `kiem_thu/test_tro_ly_luat.py` (6 test).
- Sửa: `xu_ly/chia_luat.py` (ngoặc kép trong văn bản sửa đổi, khoản gắn nhầm lớp `prov-item`, tiêu đề IN HOA Luật
  118/2025, nối thao tác sửa ↔ đoạn sửa: cột `doan_sua`, `ma_doan_sua`); `he_thong/api/may_chu.py` (`POST /api/hoi-luat`,
  chế độ trích).
- Số (phần kiểm = id chẵn, không chỉnh theo):
  - tìm kiếm Trúng@1 / 3 / 5 / 10 = **59,8 / 79,3 / 89,0 / 92,7%**, MRR@10 0,709 (BM25 trơn: 42,7 / 54,9 / 67,1 / 81,7%);
  - ngữ cảnh đủ cả cụm lẫn số của đáp án **90,2%** = trần trên khi có mô hình.
- Dữ liệu sau sửa bộ chia: **4.417 đoạn** (trước 4.824), 534 thao tác sửa (trước 654), Luật 12/2017 từ 71 đoạn dồn vào
  "khoản 1" còn 33 đoạn đúng các tội giao thông. `kiem_cau_hoi.py` vẫn 170/170. pytest 115/115.
- **Chưa gọi Claude lần nào.** Cần người dùng: duyệt phí (~0,03–0,05 USD/câu, 170 câu ~5–8 USD, chưa đo), cài `anthropic`,
  tự đặt khóa API. Mô hình nhúng (bge-m3 ~2,3 GB) hoãn, cần xin phép tải.
- Còn dở: chạy thử chế độ claude trên phần chỉnh; giao diện hỏi luật trong app (cần thiết kế duyệt trước); 3 chỗ số
  khoản hụt có từ trước trong bộ chia. Chưa commit.

## 29/11/2026 — tải dữ liệu cho trợ lý luật (RAG), cả 3 tầng (QĐ-049)

- Người dùng: chưa viết báo cáo, nhưng có số liệu hay thay đổi gì là ghi note ngay (đã lưu vào bộ nhớ của Claude).
  Đã bổ sung bảng tiến độ `KE_HOACH.md` (ước lượng 03/12, app QĐ-041 → 048).
- Người dùng muốn dữ liệu RAG nhiều hơn, chọn cả 3 tầng, bắt đầu ngay (đổi thứ tự QĐ-030 → QĐ-049).
- Tệp mới: `thu_thap/tai_luat.py` (lệnh `sitemap`, `tim`, `tai`, `cong_bao`), `thu_thap/danh_muc_luat.json`.
- Kết quả:
  - 36 văn bản dùng (5 + 30 + 1), 1.422 thẻ Điều, 7,6 triệu ký tự HTML;
  - QCVN 41:2024 từ Công báo: 5 PDF, 68 MB, ~420 nghìn ký tự chữ (phần cuối chủ yếu hình biển báo).
  - Tình trạng theo vbpl: 24 còn hiệu lực, 10 hết hiệu lực một phần (có văn bản sửa đổi trong danh mục), 2 văn bản hợp
    nhất không ghi tình trạng.
- Phát hiện khi kiểm (chi tiết ở QĐ-049):
  - 2 luật năm 2024 và NĐ 168/2024 đã được sửa trong 2025–2026;
  - văn bản về bằng lái 2024 đã hết hiệu lực toàn bộ, có văn bản mới;
  - 6 văn bản hợp nhất có trang trống;
  - 8 chuỗi khóa ban đầu khớp nhầm văn bản khác, phép kiểm "đúng 1 địa chỉ" đã chặn.
- Chia đoạn xong: `xu_ly/chia_luat.py` → 4.751 đoạn, 776 đoạn gốc gắn nhãn "bị sửa bởi" (654 thao tác sửa). QCVN 41 đủ
  84/84 điều + 110 biển + 43 vạch kẻ đường. Test `kiem_thu/test_chia_luat.py` (5), pytest 109/109. Chi tiết ở QĐ-049, phần bổ sung.
- Lỗi bắt được khi kiểm tận mắt:
  - mẫu quyết định ở phụ lục bị đọc thành điều luật (đoạn 34 nghìn ký tự);
  - "Điều 22" của QCVN dính liền khối trước nên bị sót;
  - nội dung cùng khối tiêu đề bị bỏ, thiếu 12 điều;
  - phụ lục G (vạch kẻ đường) viết khác các phụ lục kia;
  - trích dẫn dài cả trăm chữ.
  Đều đã sửa và có test.
- Người dùng: "tiếp tục lấy dữ liệu cho xong".
  - Lấy được bản Quy định QĐ 55/2026 TP.HCM từ PDF Công báo TP.HCM số 235 + 236 (15/08/2026), dò các số ra ngày 1 và 15.
  - Kết quả 9/9 điều, 16 đoạn; tổng 4.767 đoạn.
- Bộ câu hỏi thử: `danh_gia/rag/cau_hoi_thu.json`, 170 câu.
  - Kiểm bằng `danh_gia/rag/kiem_cau_hoi.py`: chỗ dẫn có thật, cụm bắt buộc, và mọi con số trong đáp án. Đạt 170/170
    sau khi sửa các lỗi phép kiểm số bắt được.
- Sửa bộ chia khi kiểm: giữ thứ tự dòng trong khoản; QCVN tiêu đề dính khối, hậu tố "E.23a" → 156 biển (trước 110).
  Tổng 4.824 đoạn.
- **Phần dữ liệu cho RAG xong.** Còn: truy xuất + trả lời + chấm bằng bộ câu hỏi. Chưa commit.

## 28/11/2026 ~16:00 → 17:15 — app: cảnh báo sửa / đóng đường phía trước (màn 12, QĐ-048)

- Người dùng: "lam tip tinh nang cho app di", chọn "Báo sửa/đóng đường phía trước". Thiết kế HTML được duyệt ("ok duyệt,
  làm vô app đi").
- Đo trước khi làm: tuyến Tối ưu của 275 chuyến giao hàng thật có cảnh báo ở 2,2–2,9% số chuyến. 29 cạnh TomTom báo
  "Closed" mà không có số đo nên bộ tìm đường vẫn dẫn qua → chỉ báo được, không đổi tuyến (QĐ-040).
- Tệp:
  - API: `he_thong/api/dich_vu.py` (`su_co_con`, `canh_bao_tuyen`, `canh_bao` trong dan-duong / tinh-lai / tuyen),
    `kiem_thu/test_canh_bao.py`.
  - Thiết kế: `thiet_ke_app/man_canh_bao.py` → `ra/man_canh_bao.html`, `ra/man_canh_bao.png`.
  - App: `du_lieu/CanhBao.kt` (mới), `ApiNeKet.kt`, `MoHinhManHinh.kt`, `giao_dien/ManDanDuong.kt`, `LopBanDo.kt`,
    `ManHinhChinh.kt`, drawable `ic_sua_duong`, `ic_ghim_sua_duong`, `ic_ghim_dong_duong`; test `CanhBaoTest.kt`.
- Kiểm: pytest 104/104, app unit 20/20. Thử trên máy ảo NeKet_ThucTap (Bến Thành → Gà Rán FKT Tân Bình, 17:45 25/11):
  dòng trên thẻ phương án, thẻ từ 760 m, cập nhật theo lần chụp 18:15, "đang qua", tự ẩn, sọc + ghim đều đúng.
  Đã tắt máy ảo sau khi thử.
- Phần diễn tập 03/12 đã commit `3dbcfb5`.
- Còn dở: chưa commit phần màn 12. Sau 03/12: cho bộ tìm đường tránh sự cố đóng đường trên cạnh chưa có số đo (`Y_TUONG.md`).

## 28/11/2026 ~09:00 → 12:10 — phân tích lỗi 60 phút; bắt lỗi BO_LOI_NGUON làm vỡ lần 03/12

- (Commit + push ở mục dưới là `58a52ce`.)
- Người dùng chọn "Phân tích lỗi 60 phút" trên tuần chạy thử 20–26/11 (dữ liệu đã thấy). Kết quả chỉ dùng cho lần train
  cuối, không đổi cấu hình 03/12.
  - Tệp mới `mo_hinh/phan_tich_loi.py`: chia theo loại ngày, giờ đích, loại đường, tình trạng hiện tại, độ đổi |y − r|,
    độ tập trung theo đoạn. Tự dừng nếu dữ liệu vượt 26/11 18:45.
  - Ý cho lần train cuối ghi ở `Y_TUONG.md` (ngày lễ coi như cuối tuần, tách CN khỏi T7, bắt lúc bắt đầu kẹt).
- **Phát hiện: lần chạy thử đêm qua chạy với `BO_LOI_NGUON` TẮT.** Bật lên thì `vang.py` xóa trọn 65 khung 31/10 và
  `BangHoc` dừng. Lần thật 03/12 sẽ chết ở bước dựng dữ liệu.
  - Sửa `xu_ly/vang.py` (giữ dòng, đặt NaN), `mo_hinh/hoc_sau_hcm.py` (chốt dừng khi khung không đều),
    `kiem_thu/kiem_du_lieu.py` (mục "khung 15 phút liền mạch"). Chi tiết ở QĐ-040, phần bổ sung 28/11.
  - Chạy lại toàn chuỗi BẬT công tắc (10:13 → 11:47): kiểm dữ liệu ĐẠT hết, pytest 99/99, GBM `--thu` 73 phút,
    Graph WaveNet 1 vòng exit 0. Tệp học sâu 4 giờ đã chép trả (md5 khớp).
  - Biên so LS (chạy thử, bật công tắc): 24,0 / 13,2 / 12,6%. Bỏ ngày lễ 24/11 (cơ cấu giống tuần thật): 60 phút 11,2%,
    từng ngày 9,9 → 12,7% → **sát vạch 10%**, đã ghi dự đoán vào QĐ-040. Tầm 30 phút bỏ ngày lễ: 11,3% (9,3 → 12,9%).
- Sao lưu (không lên git, trong `mo_hinh/ket_qua/`): `train_giua_ky_thu_chua_bo_loi/`, mô hình
  `gbm_ls_qd032_hoc_toi_20261119_1945_thu_chua_bo_loi.joblib`, `phan_tich_loi_thu_chua_bo_loi/`,
  `hoc_sau/_sao_luu_chay_thu_28_11/`, `hoc_sau/_thu_1_vong_bo_loi/`.
- Người dùng: "commit rồi push đi" → `9425b02` đã push.
- Người dùng hỏi làm gì trong lúc chờ, chọn "Diễn tập nốt": chạy với công tắc BẬT 3 bước của `train_giua_ky.sh` chưa
  từng chạy thử (13:56 → 15:47), đều exit 0. Số ở QĐ-040, phần diễn tập nốt.
  - Bước 1 cập nhật dữ liệu: 39 phút, 606/606 ĐẠT. MAE tuần kiểm tra trong nhật ký đã lọc, không đọc.
  - Ablation: 45 phút.
  - Chấm tuyến 25/11 + gộp: 27 phút/ngày.
  - Dòng "KHONG KHOP" của `du_bao_moi` là dự kiến (hồ sơ bỏ 31/10).
  - Sửa ước lượng ở đầu `he_thong/train_giua_ky.sh`: lần thật ~5–6 giờ không học sâu, ~9–11 giờ có học sâu.
- Tầng vàng, `du_bao_gbm_ls_2026-11-28.parquet` và hồ sơ API hiện dựng với công tắc BẬT (vô hại: 03/12 dựng lại).
- Phần diễn tập nốt đã commit + push: `3dbcfb5`. ~03/12 chạy thật `bash he_thong/train_giua_ky.sh --hoc-sau`
  (~9–11 giờ) khi S3 có tới 02/12 23:45.

## 28/11/2026 00:10 → 05:20 — commit daa9df2 + push; chạy thử ablation + Graph WaveNet qua đêm

- Người dùng: "commit rồi push đi" → `daa9df2` (QĐ-047) cùng `cb6c5fa` đã push (`b39b1ad..daa9df2`). Đã quét trước khi push.
- Người dùng hỏi "còn làm được gì", chọn "Chạy thử nốt qua đêm".
- Chạy thử trên dữ liệu đã thấy (học tới 19/11, kiểm 20/11 → 26/11 18:45). Nhật ký ở
  `mo_hinh/ket_qua/train_giua_ky_thu/log_ablation.txt`, `log_hoc_sau.txt`.
  - Ablation: 00:36 → 01:04 (27,6 phút), đủ 7 biến thể × 3 tầm → `ablation_2026-11-26.json`.
  - Graph WaveNet: 01:04 → 05:08 (244 phút), dừng sớm ở vòng 72 → `hoc_sau/hcm_gwn_ho_so_them_che_cat11191945_2026-11-26.*`.
  - Tên tệp đều mới, không đè kết quả 12–13/11.
- Phát hiện:
  - Học sâu mất gấp ~3 lần ước lượng cũ (1,5–2 giờ). Đã sửa ước lượng trong `train_giua_ky.sh` và tóm tắt tự sinh
    của `train_giua_ky.py` (3–6 giờ, có `--tiep`).
  - MAE tuyệt đối của ablation khác bảng chính vì công cụ có thiết kế riêng → ghi lưu ý ở QĐ-040, không sửa công cụ.
- Giữ máy không ngủ trong lúc chạy (chỉ chặn ngủ khi rảnh, không đổi cài đặt).
- Người dùng: "commit rồi push đi" → đã commit + push (2 tệp sửa ước lượng + note).

## 27/11/2026 23:40 → 28/11 00:10 — commit cb6c5fa; chạy thử train giữa kỳ xong; hình đoạn lưu tạm trên app (QĐ-047)

- Người dùng: "commit rồi làm tiếp đi" → `cb6c5fa` (phần chuẩn bị train, chưa push).
- Chạy thử `train_giua_ky.py --thu` XONG, mất 2.283 s (38 phút), RAM ~6 GB, không lỗi.
  - Học tới 19/11 19:45, kiểm 20/11 → 26/11 18:45 (4,68 triệu dòng).
  - Học GBM: 585 / 581 / 783 s cho 15 / 30 / 60 phút.
  - Đường ống ra đủ: bảng MAE, bootstrap, so mô hình cũ, mưa (tuần đó lớn nhất 2,6 mm/h).
  - Số chỉ để bắt lỗi, KHÔNG phải số báo cáo: dữ liệu này đã nằm trong phần học của lần chạy thật.
  - Kết quả ở `mo_hinh/ket_qua/train_giua_ky_thu/` (không lên git).
  - Sửa sau khi đọc tóm tắt: câu "chấm tuyến sau khi cập nhật HET_HOC của du_bao_moi" SAI. Luật QĐ-031 dùng lần chụp
    + hồ sơ, không dùng mô hình dự báo → đã sửa câu trong `tom_tat.md` tự sinh.
- QĐ-047: `/api/hinh-doan` có ETag / 304, các `/api/` khác `no-store`; app có bộ nhớ tạm HTTP 8 MB.
  - Test `test_hinh_doan_etag.py`; pytest 99/99; app unit test 16/16.
  - Đo trên máy ảo: số ở QĐ-047.
- Bẫy gặp lại: mở máy ảo quên `-gpu host -feature GLESDynamicVersion` → MapLibre văng SIGSEGV (CAN_NHO đã ghi từ 26/11).
- Chưa commit phần QĐ-047.

## 27/11/2026 ~23:00 → 23:40 — commit b39b1ad + push (QĐ-046); chuẩn bị lần train giữa kỳ 03/12 (QĐ-040)

- Người dùng: "commit rồi push đi" → `b39b1ad` đã push. Rồi "làm tiếp đi", chọn "Chuẩn bị train 03/12".
- Mới:
  - `mo_hinh/train_giua_ky.py` (chế độ `that` / `--thu`);
  - `he_thong/train_giua_ky.sh` (cả quy trình QĐ-040 một lệnh, dừng khi kiểm dữ liệu / pytest trượt).
- Sửa cho chạy thử không chạm tuần kiểm tra:
  - `dac_trung.BangHoc(cuoi=)`;
  - `ablation.py --het-hoc/--dau-kiem/--cuoi`;
  - `hoc_sau_hcm.py --dau-kiem/--cuoi`;
  - `kiem_tuan_moi_tuyen.py` nhận danh sách ngày.
- pytest 95/95 sau khi đổi BangHoc.
- Chạy thử `train_giua_ky.py --thu` từ 23:19 (học tới 19/11, kiểm 20–26/11): dự báo mô hình cũ xong, đang học GBM (6,1 GB RAM).
- Ghi bổ sung công cụ vào QĐ-040 TRƯỚC khi nhìn tuần kiểm tra. Chưa đọc dòng MAE nào từ 27/11.
- Người dùng: "commit rồi làm tiếp đi" → commit phần chuẩn bị.

## 27/11/2026 ~22:40 → 23:00 — giấy phép OFL (commit 072a7e4, push); đường cập nhật nhanh 5 phút (QĐ-046)

- Người dùng: "ok tải ofl đi rồi commit push luôn" → `072a7e4` đã push; rồi "làm tiếp đi".
- Mới:
  - `he_thong/cap_nhat_nhanh.py` (tầng nóng `du_lieu/bac/tomtom_nong`, thời tiết hôm nay);
  - `dich_vu.py` gộp bạc + nóng;
  - `kiem_thu/test_tang_nong.py`.
- Chạy thật 2 lượt: API lên lần chụp 22:55 (từ 16:10), mưa 22:00 có số. Số ở QĐ-046.
- Người dùng hỏi:
  - "bth cũng lấy 5 phút lần mà": giải thích thu ≠ đưa về cho app;
  - "sau xuất app cũng phải call dữ liệu liên tục hả": gọi liên tục là máy chủ, app chỉ gọi khi dùng; dung lượng đo ở QĐ-046.
- Chưa commit.

## 27/11/2026 ~21:40 → 21:55 — commit 0049921; mục 3: lịch sử chuyến + cài đặt (QĐ-045)

- Người dùng: "commit rồi làm mục 3 đi".
- Thiết kế: `thiet_ke_app/man_lich_su.py`.
- App:
  - mới: `du_lieu/LichSu.kt`, `giao_dien/ManLichSu.kt` (ManLichSu, ManCaiDat), 3 icon (lịch sử, điều chỉnh, thùng rác);
  - test `LichSuTest`;
  - `MoHinhManHinh`: ManPhu, lịch sử, cài đặt lưu SharedPreferences, kiểm API, đi lại;
  - `ManHinhChinh`: 2 nút ở trang chủ, giữ màn hình sáng, Back;
  - versionName 0.2.
- Thử máy ảo: số ở QĐ-045.
- Sửa khi thử: chuyến dừng giữa đường bị so với dự kiến cả tuyến → bỏ so.
- Commit `d0c82f7` (mục 3).
- Push 8 commit lên `origin/train-chinh-12-11` (`11f0d3b..d0c82f7`, người dùng "push đi").
  - Trước khi push đã quét: không có khóa, tên bucket thật hay email; IP duy nhất là `203.0.113.9` (dải mẫu RFC 5737, trong test).
  - Không có tệp dữ liệu / ảnh TomTom.
  - Font Lexend thiếu nguyên văn giấy phép OFL (trong font chỉ ghi bản quyền + đường dẫn).
    Người dùng "ok tải ofl" → tải `OFL.txt` từ github.com/googlefonts/lexend (nhánh main, 4.436 byte, đã đọc lại: đúng SIL OFL 1.1).
    Đặt ở `he_thong/app/app/src/main/assets/giay_phep/OFL_Lexend.txt` (có trong APK); ghi ở README và cuối màn cài đặt.

## 27/11/2026 ~21:30 → 21:40 — commit c47edfb (mục 2); bản đồ xoay theo hướng đi + nghiêng nhìn từ phía sau

- Người dùng: "commit đi"; muốn con trỏ quay theo hướng đi, nhìn từ phía sau như các app khác.
- Sửa:
  - `ViTriTrenTuyen.huong`, `phuongVi` (ApiNeKet);
  - `LopBanDo`: mũi tên SymbolLayer, `theoXe(huong, nghiêng 50°, đệm)`, `veThang`;
  - `ManHinhChinh`: camera theo hướng, đệm theo khay, trả về hướng Bắc khi hết chuyến, ẩn chấm GPS thô khi trên tuyến;
  - `MoHinhManHinh.huongGps`; `ic_mui_xe.xml`; test `huong_di_theo_tuyen`.
- API preview server bị tắt lúc nghỉ (app báo "Chưa kết nối được API" đúng) → bật lại.
- Chưa commit phần này.

## 27/11/2026 ~17:55 → 18:30 — commit 4773ddf (mục 1); mục 2: dẫn đường bằng GPS thật (QĐ-044)

- Người dùng "ok": đồng ý lệch tuyến tự tìm lại + commit mục 1 → commit `4773ddf`.
- Mới / sửa:
  - `ViTriTrenTuyen.batVaoTuyen`, test `BatGpsTest`;
  - `ViTriThat.theoDoi` (nghe GPS liên tục);
  - `MoHinhManHinh`: CheDoDan, nhanViTriDan, timLai, theoDoiGps, kiemLaiGps, chưa-vào-tuyến; điểm đi lấy vị trí mới nhất;
  - `ManDanDuong`: TheLech, ChipGps, thẻ lệnh dịu màu khi mất GPS, khay ghi GPS;
  - `ManHinhChinh`: nghe GPS suốt chuyến, camera bám chỗ đứng khi lệch, ghi chú chế độ ở màn chọn tuyến;
  - `LopBanDo.theoXe(ms)`.
  - Thiết kế 09c đổi thẻ mờ trong suốt → thẻ đặc dịu màu.
  - Log debug `NeKetGps` (chỉ bản debug) để soi bắt tuyến.
- Thử máy ảo: số ở QĐ-044. Hai lỗi bắt được nhờ log:
  - tìm lại liên tục khi đứng ở điểm đi cách tuyến 54 m;
  - điểm đi kẹt ở chỗ cũ sau một chuyến.
- Chưa commit mục 2.

## 27/11/2026 ~16:15 → 17:50 — kéo dữ liệu hôm nay; mục 1 app: mưa / triều / lớp ngập (QĐ-043); thiết kế mục 2; dọn ổ C

- Người dùng:
  - "commit rồi kéo dữ liệu hôm nay về" → commit `b21a239`;
  - "làm mục 1 luôn";
  - giữa chừng nhờ quét ổ C ("ko đụng hay xóa j", né thư mục hệ điều hành), rồi "dọn kiro".
- **Kéo dữ liệu:** `he_thong/cap_nhat_du_lieu.sh` 16:15 → 17:01, công tắc BO_LOI_NGUON tắt. Kiểm 584/584, pytest 93/93.
  - `du_bao_moi`: tự kiểm lệch 0 với 3 tệp cũ; MAE tập kiểm tra cũ đúng số đã báo.
  - Đầu ra vào log ở thư mục tạm, KHÔNG đọc dòng MAE trên tuần mới: giữ 27/11 → 03/12 "chưa ai nhìn" cho QĐ-040.
  - Dữ liệu tới 27/11 16:10; dự báo tới 16:00.
- **Mục 1** (QĐ-043):
  - `/api/thoi-tiet`, `dich_vu.mua_luc`; `m_ngap` trong `ba_phuong_an._cham` và `/tuyen`;
  - app: ô mưa / triều bấm được, lớp ngập, thẻ ngập, hai nút lớp ở trang chủ;
  - thiết kế khung 08 (`man_tim.py`, nền `nen_8_ngap.png`).
  - Thử trên máy ảo: số ở QĐ-043.
- **Mục 2 (GPS thật):** mới thiết kế HTML `thiet_ke_app/man_gps.py` → `ra/man_gps.html` (09a dẫn GPS, 09b lệch tuyến, 09c mất GPS).
  - Lệch tuyến dùng tình huống thật: quên rẽ Hẻm 21 Nguyễn Thiện Thuật, đi thẳng Lý Thái Tổ 89 m, cách tuyến 79 m.
  - CHỜ người dùng chốt: lệch tuyến > 40 m thì tự tìm lại không hỏi?
- **Ổ C** (đọc, đo; chỉ xóa Kiro sau khi người dùng xác nhận):
  - trống 9,2 GB / 475,8 GB lúc ~16:50;
  - đã xóa vĩnh viễn `Kiro\User\globalStorage\kiro.kiroagent`, `Kiro\User\History`, `Kiro\CachedExtensionVSIXs` → +15,68 GB, còn trống 37,3 GB;
  - đề tài 5,35 GB, phần của Claude ~4 GB; chiếm nhiều nhất: Zalo 42,9 GB, 5 máy ảo 45,4 GB, Docker 21,2 GB;
  - danh sách "thư mục chết" (~39 GB) đã báo người dùng, CHƯA xóa: người dùng "để sau".
- Chưa commit phần mục 1 + thiết kế mục 2.

## 27/11/2026 ~16:0x → 16:2x — commit 039ad08; tải thêm địa điểm OSM cho ô tìm

- Người dùng: "commit rồi làm tiếp đi tải thêm đi".
- Commit `039ad08` (màn 06 / 07). Tải `osm_dia_diem_vung_tomtom.json` (6.927 chỗ), tệp POI mô hình giữ nguyên (md5).
  Chi tiết + số thử ở QĐ-042 (mục 27/11 ~16:10).
- Sửa:
  - `thu_thap/tai_osm.py` (chế độ `dia_diem`);
  - `he_thong/api/tim_dia_diem.py` (đọc 2 tệp, loại mới, bỏ "Khu phố N");
  - test mới trong `test_tim_dia_diem.py`;
  - app: 4 icon, `ManTim.kt`; `thiet_ke_app/man_tim.py`.
- Người dùng hỏi: "làm xong là ko sử dụng đc cho các ngày sắp tới hả".
  - Đã kiểm: S3 có 27/11 195 lượt (tới 16:11), máy mới kéo tới 26/11 20:05.
  - App dùng được ngày mới nếu chạy `he_thong/cap_nhat_du_lieu.sh`, hiện đang làm tay vì chưa lên VPS.
- Chưa commit phần tải thêm.

## 27/11/2026 (~15:3x → 16:1x) — commit 26bfa12; app Né Kẹt: tìm điểm (màn 06) + vị trí thật (màn 07), QĐ-042

- Người dùng: "commit rồi làm tiếp đi".
- **Commit `26bfa12`** (nhánh `train-chinh-12-11`, chưa push): app bản 0.1 + sổ ghi.
  - Soát bí mật trước khi commit: không có IP, khóa, email.
  - `.gitignore` gốc `du_lieu/` từng chặn nhầm package Kotlin `du_lieu` → đổi thành `/du_lieu/`.
- **API:** `he_thong/api/tim_dia_diem.py` (mới), `dich_vu.py` (dựng bộ tìm ngầm, `tim_dia_diem`, `ten_diem`), `may_chu.py` (2 đường POST).
  - Test: `kiem_thu/test_tim_dia_diem.py` (9 test).
- **App:**
  - mới: `du_lieu/ViTriThat.kt`, `giao_dien/ManTim.kt` (màn 06 + thẻ vị trí 07);
  - `ApiNeKet.kt`: `DiaDiem`, `timDiaDiem`, `tenDiem`, `khoangCachCauM`, `ThongTin.vung`;
  - `MoHinhManHinh.kt`: AndroidViewModel; điểm đi đổi được; ô tìm; gần đây; vị trí;
  - `LopBanDo.kt`: chấm "Bạn", `bayToi`;
  - `ManHinhChinh.kt`: xin quyền, nút vị trí, ô tìm ở trang chủ, tên điểm đi / đến thật ở màn chọn tuyến;
  - 7 icon mới, quyền vị trí trong manifest, `KhoangCachTest`.
- **Thiết kế:** `thiet_ke_app/chung.py` (tách từ `dung_html.py`, đầu ra giữ nguyên), `thiet_ke_app/man_tim.py` → `ra/man_tim.html`.
- Kiểm trên máy ảo: số ghi ở QĐ-042. Ảnh: `neket_06_07.png` (gửi người dùng, không lưu trong dự án).
- Đã sửa trong lúc thử:
  - API cũ chưa khởi động lại → 405;
  - bàn phím tự sửa chữ → tắt ở ô tìm;
  - bấm nút vị trí không lấy lại vị trí;
  - khoảng cách xa sai do công thức phẳng.
- **Chưa commit** phần mới.
- Còn lại:
  - lịch sử chuyến, cài đặt, lớp điểm ngập;
  - tải thêm sân bay / công viên từ OSM (hỏi trước);
  - đẩy màn 06 / 07 lên Figma khi có lượt.

## 27/11/2026 — app Né Kẹt: màn 03 dẫn đường + 04 đổi tuyến (xe ảo chạy lại tốc độ thật)

- Người dùng: "tiếp đi".
- Mới:
  - `du_lieu/ViTriTrenTuyen.kt` + unit test (6/6);
  - `giao_dien/ManDanDuong.kt` (thẻ lệnh rẽ, kẹt phía trước, khay dẫn đường, khay đổi tuyến luôn hỏi, thẻ đến nơi);
  - API app: `danDuong`, `tinhLai`, `luc` cho `/tuyen` và `/tinh-trang`;
  - lớp bản đồ dẫn đường; chọn giờ đi trong dữ liệu đã thu; lối tắt intent chỉ ở bản debug; 9 icon chỉ đường.
- Kiểm trên máy ảo `NeKet_ThucTap` (API ở máy, dữ liệu tới 26/11 20:05): chuyến thử Bến Thành → Bách khoa 17:45 25/11 chạy hết luồng, số ghi ở QĐ-041 (mục 27/11).
- Hai bẫy ghi CAN_NHO: Compose bỏ qua tham số không dùng; MapLibre zoom bị cắt ngang.
- Chưa commit.

## 26/11/2026 22:0x → 22:5x — commit 15b0151, bắt đầu app "Né Kẹt" bản 0.1 (QĐ-041), làm local

- Người dùng: "commit trước rồi làm app đi"; "làm local trc chưa cần đụng tới vps".
- Commit `15b0151` trên nhánh `train-chinh-12-11` (QĐ-034 → QĐ-040, thiết kế app, công tắc BO_LOI_NGUON). Đã soát bí mật: không có bucket, IP thật, email, khóa. Chưa push.
- Dự án mới `he_thong/app/` (Kotlin + Compose + MapLibre), README cách chạy.
  - Font Lexend (OFL) đóng vào app.
  - Icon vẽ lại thành vector theo Figma.
  - Nền bản đồ OpenFreeMap + kiểu màu riêng.
- Máy ảo riêng `NeKet_ThucTap` (API 29). Bẫy MapLibre văng trên máy ảo → ghi CAN_NHO. Build lần đầu 3 phút 24 giây.
- Kiểm trên máy ảo với API local (dữ liệu tới 26/11 20:05): trang chủ, dự báo 30 phút, chọn tuyến, quay lại đều chạy (số ở QĐ-041).
- Chưa commit app.
- Tiếp theo:
  - màn 03 dẫn đường;
  - màn 04 đổi tuyến (luôn hỏi);
  - GPS / tìm địa chỉ;
  - các màn còn thiếu (thiết kế HTML trước, Figma khi có lượt).

## 26/11/2026 21:3x → 21:57 — viết sẵn phần bỏ 31/10 (QĐ-039) + đăng ký trước lần train giữa kỳ (QĐ-040)

- Người dùng: "bỏ 31/10 ở đợt train 03/12 đi"; chọn tên app **Né Kẹt**; đổi tuyến "hỏi trc khi đổi"; rồi "tiếp tục làm đi".
- **Công tắc `BO_LOI_NGUON`** (biến môi trường, mặc định TẮT; `xu_ly/loi_nguon.py: bat_bo_loi, khung_15_nam_tron`):
  - `xu_ly/vang.py`: bật thì lượt 5 phút trong `LOI_NGUON` có r, kmh = NaN trước khi gộp khung 15 phút. Thêm `--ra <thư mục>` để dựng thử ra chỗ khác; `_mo_ta.json` ghi `bo_loi_nguon`.
  - `dinh_tuyen/mo_hinh_toc_do.py` (hồ sơ tìm đường / API): bật thì bỏ lượt trong khoảng lỗi.
  - `kiem_thu/kiem_du_lieu.py`: bật thì kiểm khung nằm trọn trong khoảng lỗi không còn r, và tầng vàng phải dựng với công tắc bật.
  - 2 test mới trong `test_loi_nguon.py` → pytest 82/82.
  - `he_thong/cap_nhat_du_lieu.sh`: ghi cách chạy với công tắc.
- **Thử trên bản sao** (dựng tầng vàng ra thư mục tạm, đã xóa sau khi so):
  - tắt = tầng vàng hiện có, 29/29 ngày giống từng ô;
  - bật: 31/10 còn 222.964 dòng (thường ~690 nghìn). Khung trong khoảng lỗi không còn r; khung 22:45 chỉ còn lượt 22:55. r_hom_qua 01/11, r_tuan_truoc 07/11 và nhãn y_15/30/60 trỏ vào khoảng lỗi đều NaN. Mọi ô không chạm khoảng lỗi giống bản tắt;
  - hồ sơ tốc độ: 7–21h r TB giảm ~0,8 điểm % (31/10 từng kéo lên), cạnh lệch nhiều nhất 0,55; đêm không đổi; v_trống không đổi; vài cạnh mất cờ "có số đo" (chỉ đo được đúng trong khoảng lỗi).
- **QĐ-040 đăng ký trước lúc 21:46** (dữ liệu mới tới 26/11 20:00):
  - học 29/10 → 26/11 19:45; kiểm tra 27/11 00:00 → ~03/12 (chưa ai nhìn);
  - không chỉnh tham số; tiêu chí như QĐ-034;
  - kèm ablation, so trước / sau, chấm tuyến 27/11 → 02/12.
- **Chấm mô hình hiện tại tới 26/11** (`kiem_tuan_moi.py`, 21:58 → 22:03, báo kèm dưới QĐ-034):
  - GBM + hồ sơ 5,39 / 6,36 / 6,41; thấp hơn lịch sử 37,1 / 25,7 / 25,2% → vẫn ĐẠT;
  - trượt đúng 1 ngày: 24/11, tầm 30 phút;
  - thứ Bảy 21/11 hai mốc lại lệch do 31/10.
- Chưa commit.

## 26/11/2026 21:0x → 21:3x — giao diện app trên Figma (QĐ-038) + bản xem trước chủ đề Học viện Hàng không

- Người dùng: "giao diện làm trên figma đi"; hỏi lợi / hại của giữ hay bỏ 31/10 → đã trả lời, khuyên bỏ ở lần train giữa kỳ (~03/12). CHƯA chốt, QĐ-035 vẫn là A.
- Tạo tệp Figma riêng (khóa tệp trong trí nhớ của Claude), 3 trang:
  - 01 Nền tảng: màu, chữ Lexend, icon, thành phần, nguyên tắc;
  - 02 Màn hình: 5 màn dùng số thật của chuyến Bến Thành → Bách khoa 25/11 17:45;
  - 03 Xem trước chủ đề Học viện Hàng không: 5 màn, màu từ trang vau.edu.vn, không dùng logo.
- Cách làm: `thiet_ke_app/` (README).
  - Lấy số qua `DichVu` (không chạy máy chủ), vẽ nền bản đồ từ đồ thị OSM + mức TomTom, dựng HTML, `html_to_figma`.
  - Xem trước trên trình duyệt trong app trước khi đẩy; sau khi đẩy chụp lại từ Figma.
  - Đã sửa: icon vòng xoay trông như ký hiệu ♂, chip tràn, "46 m" gãy dòng, chú thích màn 04 đè thẻ chỉ đường.
- Hết lượt gọi MCP Figma gói Starter lúc ~21:2x (như 17/10 bên đồ án): trang 03 chưa chụp lại được từ Figma. Đã kiểm trên bản HTML gốc (bản HTML chuyển sang Figma gần như y hệt).
- `ra/` (nền bản đồ có mức TomTom, HTML ~9 MB) thêm vào `.gitignore`. Tệp Figma để riêng tư (khóa TomTom Evaluation).
- Chưa commit.
- ~21:4x người dùng chốt: dùng bản trang 02, không dùng chủ đề trường (QĐ-038).
- Chờ người dùng:
  0. ~21:34 người dùng chốt: bỏ 31/10 ở lần train giữa kỳ ~03/12 (QĐ-039); đổi tuyến "hỏi trc khi đổi" → luôn hỏi (sửa màn 04 khi Figma có lại lượt). Đang đặt tên app — đề xuất, hỏi trước khi đổi.
  1. ~~chọn bản giao diện~~ → bản trang 02;
  2. ~~tên app~~ → **Né Kẹt** (QĐ-039). Mã dựng đã sửa; Figma chờ lượt mới (20 lượt / tháng, không ghi ngày đặt lại) để đẩy trang 01 + màn 04;
  3. đổi tuyến tự động sau 8 giây hay hỏi;
  4. 31/10 (QĐ-035).

## 26/11/2026 20:08 → 21:1x — kéo dữ liệu tới 26/11; ngày lễ 24/11 làm lộ việc 31/10 hại cả mô hình; sửa tràn RAM; thử Higgsfield

- Người dùng: quay lại thực tập; vừa nối MCP Higgsfield, muốn thử tạo giao diện app, "nhưng mà trc hết check data đã".
- Kéo S3 20:08:45 → 20:09:45.
  - 20–25/11: ô tốc độ và sự cố đủ 288/288 lượt mỗi ngày, thời tiết 24/24. 26/11 có 242 lượt (tới 20:05).
  - Lượt sự cố nào cũng có dữ liệu. Log Lambda từ 20/11 15:00: 0 dòng lỗi.
- `he_thong/cap_nhat_du_lieu.sh` 20:10 → 20:39: kiểm dữ liệu 565/565 ĐẠT (gồm dò "đường trống" từng ngày), pytest 80/80.
- `du_bao_moi.py` tràn RAM: cần cấp 1,11 GB cho X (12,46 triệu dòng × 24 cột). Chạy riêng vẫn tràn.
  - Sửa: dự báo theo lô 2 triệu dòng (`LO_DU_BAO`), sửa luôn `kiem_tuan_moi.py`.
  - Chạy lại 20:42 → 20:50: tự kiểm lệch 0 với tệp 13/11 và 20/11 (8,14 triệu ô); MAE tập kiểm tra 5,323 / 5,954 / 6,047 khớp số đã báo. Hồ sơ API đã tính lại.
- **24/11 (thứ Ba) là ngày nghỉ lễ Ngày Văn hóa Việt Nam**; `xu_ly/lich.py` đã có, cờ `nghi = 1`.
  - Số đo: sự cố kẹt lúc 8h chỉ 193 (ngày thường ~2.100); mức 7–9h 78,5 (ngày thường ~66, CN 22/11 81,8). Nhịp cả ngày giống Chủ nhật.
  - Không phải lỗi nguồn: 0 lượt ≥ 85% ô đường trống (cao nhất 0,46). Không phải TomTom phát lại CN 22/11: khớp từng ô chỉ 9–23% (như so với các ngày khác), mã sự cố lúc 08:01 trùng 0/32.
  - (Tìm web "24/11 TP.HCM" ra tin bão số 9 năm 2018 — KHÔNG liên quan.)
- **Dự báo ngày 24/11 hỏng ở tầm 30/60 phút**: MAE 5,58 / 10,07 / 8,66, các ngày khác ~5,3 / 5,9 / 6,0.
  - Lúc 8h, dự báo 30 phút trung bình 92,3 trong khi thật là 73,0. Tầm 30 phút hôm đó còn kém cả "giữ nguyên" (7,51).
  - Nguyên nhân (`mo_hinh/soi_ngay_le_chung.py`, không học lại): đặc trưng `chung` ban ngày trong phần học trừ 31/10 cao nhất +0,033; ngày 31/10 là +0,28…+0,37; ngày 24/11 là +0,05…+0,16. Vậy chỉ có 31/10 dạy mô hình vùng này ("chung cao → sắp đường trống").
  - Kẹp `chung` ở +0,033 khi dự báo: 30 phút 10,07 → 6,63; 60 phút 8,66 → 7,39; 15 phút không đổi. Đặt `nghi = 0` không đổi gì.
  - Kết luận: 31/10 không chỉ làm hỏng mốc so sánh (20/11) mà còn hại mô hình trên ngày lạ có thật. Ngày lễ còn lại trước hạn nộp: 01/01/2027, Tết 2027.
- Higgsfield (MCP mới nối), chỉ gọi công cụ đọc:
  - Phiên này chỉ có `balance`, `models_list`/`models_get`, `list_workspaces`, `show_generations`, `workspace_select`, `import-claude-motion-from-url`. KHÔNG có công cụ tạo ảnh (mô tả model nhắc `generate_image` nhưng phiên không có).
  - Tài khoản: gói free, 0 credit, 1 workspace riêng, chưa có lượt tạo nào.
- Tệp sửa: `mo_hinh/du_bao_moi.py`, `mo_hinh/kiem_tuan_moi.py`. Tệp mới: `mo_hinh/soi_ngay_le_chung.py`.
- Kết quả (gitignore): `mo_hinh/ket_qua/cap_nhat_2026-11-26.log`, `du_bao_gbm_ls_2026-11-26.parquet`.
- Chưa commit.
- Chờ người dùng:
  1. có đổi QĐ-035 không: kẹp `chung` khi dự báo ngay, và/hoặc bỏ 31/10 ở lần train giữa kỳ (~03/12) thay vì lần cuối;
  2. Higgsfield: kết nối lại để có công cụ tạo + nạp credit, hay tạo trên web, hay làm thẳng trên Figma (QĐ-018).

## 20/11/2026 18:2x → 18:4x — khai phá 20 ngày: M1 nhiều ngày, M6 sự cố (QĐ-037)

- Người dùng: chưa đụng VPS; làm khai phá dữ liệu để có hình cho báo cáo trước, rồi tới thiết kế app trên Figma. Hỏi "mô hình chưa train thì chờ khi nào" → đã trả lời: train giữa kỳ ~03/12 (5 tuần), train cuối ~giữa 01/2027.
- Tệp mới: `khai_pha/m1_nhieu_ngay.py`, `khai_pha/m6_su_co.py`. Kết quả (gitignore): `khai_pha/ket_qua/m1n_*.{png,csv,json}`, `m6_*.{png,csv,json}`, log `m1n.log`, `m6.log`.
- Đã xem tận mắt từng hình, sửa nhãn đè nhau, số kiểu Việt (1.123), chia số đợt theo ngày có dữ liệu sự cố ở đúng giờ.
- Phát hiện: TomTom dùng lại mã kẹt cho chỗ hay kẹt → "kéo dài trung vị 60 phút" cũ (theo mã) sai; đo theo đợt thì 15 phút (ghi CAN_NHO).
- Chưa commit.

## 20/11/2026 18:19 → 18:2x — chốt QĐ-035 (A), thêm mật khẩu cho API + web (QĐ-036)

- Người dùng: "A đi rồi h làm j m" → QĐ-035 chốt A (để tới lần train cuối mới bỏ 31/10).
- Bắt đầu bước "chỉnh chu" (QĐ-030 mục 2), phần làm được ở máy:
  - `he_thong/api/may_chu.py`: mật khẩu (`API_MAT_KHAU`), chặn đoán mật khẩu (10 lần / 10 phút), CORS (`API_NGUON_WEB`), tắt `/docs` khi có mật khẩu, `--host` không cho nghe ngoài máy nếu chưa có mật khẩu ≥ 12 ký tự;
  - `he_thong/web/index.html`: khung hỏi mật khẩu khi gặp 401, `meta api-goc`.
- Kiểm: `kiem_thu/test_may_chu_mat_khau.py` 9 test, pytest 80/80. Trên trình duyệt với mật khẩu thử đều đúng (QĐ-036).
  - Cấu hình chạy thử `thuc-tap-web-mat-khau` đã gỡ khỏi `.claude/launch.json` sau khi kiểm (trỏ vào thư mục tạm).
- Chạy ở máy như cũ (`thuc-tap-web`, không đặt biến) không đổi gì.
- Chưa commit. Chờ người dùng: cách đưa dữ liệu lên VPS (a) đẩy từ máy nhà / (b) VPS tự kéo S3, tên miền con, mật khẩu thật.

## 20/11/2026 15:21 → 17:0x — kéo dữ liệu tới 20/11, chấm tuần MỚI chưa ai thấy (QĐ-034: ĐẠT cả dự báo lẫn định tuyến), phát hiện 31/10 TomTom trả "đường trống" (QĐ-035)

- Người dùng: "quay lại thực tập tốt nghiệp nhá kéo dữ liệu về và bắt đầu làm tiếp những thứ có thể làm".
- Kéo S3 15:21 → 15:22. Từ 12/11 tới 20/11 15:20: ô tốc độ và sự cố đủ 288/288 lượt mỗi ngày; thời tiết thiếu 13/11 04h, 07h (Open-Meteo không trả lời kịp). Log Lambda từ 13/11 không có dòng lỗi.
  - Sự cố lượt nào cũng có (21–381 sự cố / lượt): hạn mức khóa TomTom mới không phải tổng 2.500 lượt (đã gọi 2.574).
- Đăng ký trước QĐ-034 lúc 15:25 (giờ từ `date`), rồi `he_thong/cap_nhat_du_lieu.sh` 15:26 → 15:58: kiểm dữ liệu 428/428, pytest 68/68, `du_bao_moi.py` tự kiểm lệch 0.
- **Dự báo trên tuần mới** (`mo_hinh/kiem_tuan_moi.py`, 13/11 19:45 → 20/11 15:15, ~4,65 triệu ô / tầm): GBM + hồ sơ 5,33 / 6,00 / 6,16, gần như không xuống cấp so với tập kiểm tra. Thấp hơn lịch sử 35,8 / 27,8 / 25,9%, 8/8 ngày → **ĐẠT**.
- **Phát hiện 31/10 06:15 → 22:50 TomTom trả "đường trống" cả thành phố** (do mốc thứ Bảy 14/11 sai 12,9 điểm). Bỏ khoảng này khỏi hai mốc: vẫn thấp hơn lịch sử 29,5 / 20,7 / 18,6% (8/8 ngày); so hồ sơ 18,7 / 8,5 / 6,0% (số 14,7% ở 60 phút là do mốc hỏng). Định tuyến 14 ngày gần như không đổi khi bỏ 31/10.
  - Thêm `xu_ly/loi_nguon.py` + mục kiểm trong `kiem_du_lieu.py` (451/451 ĐẠT) + `kiem_thu/test_loi_nguon.py` (pytest 71/71). Chưa áp vào bạc / vàng / hồ sơ: chờ người dùng quyết (QĐ-035).
- **Định tuyến trên 6 ngày mới** 14–19/11 (`cham_tuyen_that.py --diem=zenodo --ho-so-bo-ngay`, 16:01 → 16:59, `danh_gia/kiem_tuan_moi_tuyen.py`): D không chậm hơn A 90,3%, nhanh hơn 10,49% (CI 8,7–12,4), 6/6 ngày, 20/20 khung → **ĐẠT**.
- Dự báo "bây giờ" ở khung cuối tệp 13/11 (việc dở 14/11): 7,99 / 7,63 / 7,69, thấp hơn cả hai mốc. Ở 15 phút, khung cuối mới có 1–2 / 3 lượt chụp nên chỉ ngang giữ nguyên (ghi CAN_NHO).
- Tệp mới: `mo_hinh/kiem_tuan_moi.py`, `danh_gia/kiem_tuan_moi_tuyen.py`, `xu_ly/loi_nguon.py`, `kiem_thu/test_loi_nguon.py`. Sửa: `kiem_thu/kiem_du_lieu.py`. Kết quả (gitignore): `mo_hinh/ket_qua/kiem_tuan_moi_2026-11-20*.{json,log}`, `du_bao_gbm_ls_2026-11-20.parquet`, `danh_gia/ket_qua/cham_tuyen_2026-11-1{4..9}_zenodo_hosobongay.csv`, `kiem_tuan_moi_tuyen.{json,log}`.
- Chưa commit.
- Còn dở / chờ người dùng:
  - ~~quyết QĐ-035~~ → 18:19 người dùng chốt A: để tới lần train cuối mới bỏ 31/10;
  - bước "chỉnh chu" theo QĐ-030 (API lên VPS có mật khẩu, web);
  - đề cương;
  - cảnh báo email CloudWatch (đề xuất từ 11/11).

## 13/11/2026 23:05 → 14/11/2026 03:2x — vá điểm yếu: tuyến tối ưu trượt CN / 06:30 (QĐ-031), dự báo 60 phút (QĐ-032), kiểm tay ghép (QĐ-033)

- Người dùng: "h làm cái vá điểm iếu ha". Ba điểm yếu: (1) D trượt Chủ nhật và 06:30, (2) GBM 60 phút chỉ hơn hồ sơ 3,5%, (3) kiểm tay 30 đoạn ghép.
- **(1) QĐ-031, xong:**
  - Chẩn đoán: D trượt vì các khoản phạt của chính nó (rẽ trái 30 s, cạnh không đo, kẹt), không phải vì số đo sai.
  - Đăng ký trước 2 họ luật. Chọn trên 30/10–05/11, kiểm trên 06–12/11 → **R2 μ=0**: D dự kiến chậm hơn tuyến ngắn nhất thì trả tuyến nhanh nhất.
  - Đưa vào `ba_phuong_an.py`, chấm lại 14 ngày (00:52 → 03:02, 3 tiến trình song song). Tự kiểm khớp offline lệch 0.
  - 7 ngày kiểm: D không chậm hơn A 83,7% → **91,2%**, ngày 6/7 → 7/7, khung 14/20 → 20/20. E 86,6% → 93,7%, khung 17/20 → 20/20.
  - Cái giá: rẽ trái 2,21 → 2,42 lần/chuyến (C 3,82); phần có số đo 71,0 → 69,1%.
- **Tự kiểm đầu tiên lệch** (phút mọi chuyến +0,036): hồ sơ `r_gio` được tính lại từ mọi ngày bạc, giữa hai lần chạy có thêm 12–13/11. Không phải lỗi mã. Đã ghi bẫy vào CAN_NHO.
  - Từ đó thấy hồ sơ gồm cả ngày đang chấm. Đã thêm `bo_ngay` (`MoHinhTocDo.nap`, `DinhTuyen.nap`, `cham_tuyen_that.py --ho-so-bo-ngay`) và đăng ký trước phép thử 3 ngày (QĐ-031 mục 4).
  - Phép thử chạy 04:07 → 04:35: **ĐẠT** cả 01/11, 08/11, 11/11. D lệch −0,44 / +0,33 / +0,11 điểm, nhanh hơn lệch ≤ 0,03 điểm, nên số chính giữ nguyên.
- **Soát API, tìm thêm lỗ hổng (QĐ-031 mục 5):** lúc mưa / triều cường, D đi vòng né ngập nên dự kiến chậm hơn A, và luật sẽ đổi sang C, vốn không né ngập. Đã sửa: chỉ áp luật khi không có phạt ngập.
  - API trả thêm `doi_sang_nhanh_nhat`; web ghi "= nhanh nhất" cạnh tên tuyến tối ưu.
  - `kiem_tra_tuan7.py` lần đầu KHÔNG ĐẠT: 9 cặp đích Lăng Cha Cả bị đường đóng (13/11) bao kín, kéo thời gian lên 5,3 s; Bellman 15/20 do luật. Đã sửa bài kiểm, chạy lại 05:1x thì **ĐẠT** (chậm nhất 0,78 s, né ngập 14/14, Bellman 20/20). QĐ-031 mục 6.
  - Thời gian: xin cả 3 tuyến thì luật thêm khoảng 4% (0,73 → 0,76 s TB); chỉ xin tối ưu thì gấp khoảng 2,4 lần (0,31 → 0,75 s).
- **(3) QĐ-033, xong:** kiểm tay 30 đoạn ghép TomTom (`danh_gia/kiem_tay_ghep.py`, đăng ký trước 03:11) → **28/30 đúng, đạt đúng ngưỡng**.
  - 2 sai: #27 Ngã năm Thái Bình, #28 cầu vượt Cây Gõ. 2 đoạn khó tính đúng: #08, #25.
  - Phạm vi cả lần chụp: "full" chỉ gắn một chiều 1,1% mẫu; dễ nhầm tầng ở cầu 0,78%. Để lần train cuối (ghép theo mạch).
  - Không mở được openstreetmap.org trong trình duyệt (bị chặn), nên kiểm bằng thẻ OSM gốc.
- **(2) QĐ-032, xong:** đăng ký trước 4 biến thể (đích y − r / y − hồ sơ × mất mát bình phương / tuyệt đối), chọn trong phần học rồi chấm một lần. `mo_hinh/thu_dich_mat_mat.py` chạy 03:03 → 04:07.
  - Chọn: 15 / 30 phút mất mát tuyệt đối; 60 phút mất mát tuyệt đối + học y − hồ sơ. Tự kiểm V0 lệch 0,000.
  - MAE 5,475 / 6,167 / 6,292 → **5,323 / 5,954 / 6,047**, tốt hơn ở mọi ngày. So hồ sơ 60 phút 3,5% → 7,3%.
  - Đưa vào `du_bao_moi.py` (`CAU_HINH`, `--cu` cho bản cũ). Chạy 04:51 → 05:04, tự kiểm khớp; tệp V0 cũ đổi tên `du_bao_gbm_v0_2026-11-13.parquet`.
  - Ngoài mẫu (khoảng 600 nghìn ô sau tập kiểm tra, chủ yếu 13/11): −2,7 / −4,1 / −4,5%. Chưa chạy lại số định tuyến theo dự báo.
- Tệp:
  - `dinh_tuyen/ba_phuong_an.py`, `dinh_tuyen/mo_hinh_toc_do.py`;
  - `danh_gia/cham_tuyen_that.py`, `danh_gia/thu_gioi_han_toi_uu.py` (mới), `danh_gia/kiem_ho_so_bo_ngay.py` (mới);
  - `mo_hinh/thu_dich_mat_mat.py` (mới), `danh_gia/kiem_tay_ghep.py` (mới), `he_thong/api/dich_vu.py`, `he_thong/web/index.html`.
  - Bản sao kết quả cũ (gitignore): `danh_gia/ket_qua/cu_truoc_qd031/`, `danh_gia/ket_qua/qd031_khong_luat/`.
- Còn dở:
  - đo MAE thật dự báo "bây giờ" 13/11 18:45–19:30 khi kéo dữ liệu mới. KHÔNG kéo dữ liệu lúc đang chạy so sánh, vì hồ sơ sẽ đổi.

## 13/11/2026 (20:0x → 22:0x) — sửa rò rỉ sự cố (số không đổi); sửa lỗi khung cuối của dự báo "bây giờ" (QĐ-029 mục 5, 6)

- Sửa rò rỉ: `bac_su_co.py` thêm `hinh_ma`, ra `su_co_hinh.parquet`; `vang.py` gán theo hình của từng lần ghi; dựng lại 20:05 → 20:12 (302/302, pytest 67/67).
- `hoc_sau_hcm.py --het-hoc=T`: mốc cắt cố định cho học sâu. Train lại Graph WaveNet che sự cố cùng mốc 08/11 16:15: 20:12 → 21:34, 81 phút, 50 vòng.
- `du_bao_moi.py --hoc-lai`: 21:36 → 21:50.
- `mo_hinh/so_truoc_sau_sua_su_co.py`: trên đúng tập ô đã báo, GBM 5,477/6,162/6,295 → 5,475/6,167/6,292; Graph WaveNet 5,791/6,251/6,303 → 5,791/6,250/6,307. **Rò rỉ không làm đẹp số; mọi kết luận giữ nguyên.**
- Bảng theo giờ lộ lỗi khác: khung cuối dữ liệu thiếu hồ sơ ở giờ đích. Phép thử: 60 phút 6,82 → 10,46.
  - Sửa bằng `ho_so_lich_su.ho_so_mo_rong`, dùng trong `dac_trung` và `hoc_sau_hcm`. Thêm test, pytest 68/68.
  - Dự báo lại: ô có nhãn trùng từng số, chỉ các khung cuối 13/11 đổi.
  - Lớp dự báo "bây giờ" trên web từ nay đúng. API lúc này không chạy nên không cần khởi động lại.
- Đính chính với người dùng: lúc 21:3x đã nói "12/11 60 phút 6,36 → 6,24 (giảm)". Số đó lẫn thêm các khung cuối 12/11 mới có nhãn; trên cùng tập ô thì 6,364 → 6,369, tức không đổi.
- `.gitattributes`: `*.sh` xuống dòng LF (Git Bash báo lỗi `\r` sau khi đổi nhánh).
- Còn dở: khi có dữ liệu 14/11, đo MAE thật của các khung 13/11 18:45–19:30 (dự báo "bây giờ" ngoài mẫu đúng nghĩa).

## 13/11/2026 (17:4x → 20:0x) — "làm hết": hiệu chỉnh giờ đến, chấm lại 14 ngày, Kaggle, dự báo "bây giờ" (QĐ-029); RAG luật (QĐ-030)

- Người dùng hỏi:
  - có khả quan không;
  - app cuối sẽ ra sao;
  - nhập địa chỉ và vào hẻm;
  - khác gì Google Maps;
  - màu kẹt có tự đổi không;
  - RAG là gì (thầy gửi nhóm lớp).
  Đã trả lời bằng số. Ý tưởng ghi `Y_TUONG.md`: mất GPS, sửa đường / né làn, nhập địa chỉ vào đúng hẻm (17.637 tên hẻm OSM, 97% đúng mẫu), trợ lý luật.
- Thầy: "nếu được thì có thể làm vô" → **QĐ-030**: module trợ lý luật giao thông dạng RAG đa nguồn, làm SAU train + chỉnh chu + app.
- QĐ-029:
  1. Hiệu chỉnh giờ đến: đi ngay sai 0,77 → 0,71 phút, lệch −0,48 → −0,02. Đã vào API: `HE_SO_GIO_DEN`, `phut` / `phut_goc`.
  2. Phạt đường đóng theo lần gặp, chấm lại 14 ngày (12.600 chuyến): D so với A **10,40% (CI 8,6–12,2), không chậm hơn 83,8%**, đạt 12/14 ngày (trượt 2 Chủ nhật).
  3. Kaggle D11: không giúp (+0,00..+0,07%).
  4. `du_bao_moi.py` + `he_thong/cap_nhat_du_lieu.sh`: kéo S3, dựng lại tới 13/11 19:30, dự báo ngoài mẫu. Web có dự báo cho giờ mới nhất.
- **Phát hiện rò rỉ** ở đặc trưng sự cố (hình học "dài nhất" của cả đời sự cố). GBM gần như không ảnh hưởng (ablation ±0,002); học sâu thêm kênh chưa biết → sửa tiếp (QĐ-029 mục 5).
- Tầng vàng từ nay tới 13/11. Chạy lại `moc_so_sanh` / `hoc_sau_hcm` mặc định sẽ CHIA KHÁC lần train chính (70% của 16 ngày); muốn so thì dùng mốc cắt cố định 08/11 16:15.

## 13/11/2026 (13:0x → 14:5x) — lập tuyến trước 30 phút, lớp dự báo trên web, mốc hồ sơ (QĐ-028)

- Người dùng lo "vậy là dự án failer r hả", rồi "làm hết đi t lo quá". Đã trả lời bằng bảng 4 chỉ số thành công (đều đạt). Đẩy git trước: commit 3fec901 lên nhánh `train-chinh-12-11` và `main`.
- Người dùng hỏi có phải do thiếu dữ liệu, và các bộ dữ liệu dùng làm gì. Đã trả lời bằng bảng D1–D16. Bằng chứng không phải thiếu ngày: đường cong học phẳng, trần biết trước chỉ 2,3%. D11 Kaggle chưa dùng.
- `danh_gia/cham_tuyen_dat_truoc.py` + `tong_hop_dat_truoc.py`: lập lúc p cho chuyến đi lúc p + 30.
  - Chạy 4 ngày 13:13 → 14:13; tự kiểm N = D 900/900 × 4.
  - Dự báo thắng giữ nguyên (thời gian 1,6–1,8%, giờ đến sai ít hơn 25%) nhưng NGANG hồ sơ lịch sử.
- Tìm ra mốc "lịch sử theo thứ" yếu (MAE 7,76) so với hồ sơ ngày thường / cuối tuần (6,52): GBM chỉ hơn hồ sơ 16,7 / 6,0 / 3,5%.
  - Rủi ro cho tiêu chí 60 phút ở lần train cuối.
  - `moc_so_sanh.py` thêm mốc `ho_so`; chạy lại 14:21 → 14:46 khớp đúng số. Ngày thường ở 60 phút GBM NGANG hồ sơ; lợi thế chủ yếu ở 15–30 phút.
- `kiem_du_bao_canh_ls.py`: ở mức cạnh, ls ≈ GBM ≈ Graph WaveNet; mọi cách đều đoán lạc quan 7–10%.
- API `GET /api/du-bao` + web "Kẹt xe theo: bây giờ / dự báo 15 / 30 / 60 phút tới". Kiểm trên trình duyệt: đúng khung, ngoài khoảng báo lỗi rõ, không lỗi máy chủ.
- Bỏ "E + dự báo" (lý do ở QĐ-028).

## 13/11/2026 (05:2x → 11:0x) — gộp mô hình, bootstrap, nối dự báo vào định tuyến, đường cong học (QĐ-027)

- Người dùng: "ok làm đi" (duyệt đề xuất cuối QĐ-026). Đẩy git trước: nhánh `train-chinh-12-11`, commit 920f35f, `main` tiến nhanh tới đó.
- `hoc_sau_hcm.py --chi-du-bao`: xuất dự báo phần kiểm tra của Graph WaveNet che sự cố, tái lập đúng 5,79 / 6,25 / 6,30.
- `mo_hinh/so_sanh_du_bao.py`, 15 phút, log `so_sanh_du_bao_2026-11-13.log`:
  - GBM + hồ sơ tái lập đúng 5,477 / 6,162 / 6,295.
  - Trung bình hai mô hình chỉ hơn GBM 0,3–0,8% ở 30–60 phút, kém 1,4% ở 15 phút → chưa dùng.
  - Bootstrap khối (ngày, giờ): học sâu bắt kẹt 30–60 phút tốt hơn GBM vượt nhiễu (+0,015 / +0,027 F1).
- Định tuyến:
  - `ba_phuong_an.dat_du_bao` (khe thời gian kể từ lúc đi); `kiem_tra_du_bao.py` ĐẠT 4 mục.
  - `cham_tuyen_that.py --du-bao` thêm F, G, H.
  - Bản đầu ("cong") chấm 09/11 kém C → dừng lượt đó.
  - `kiem_du_bao_canh.py` trên tối 08/11 cho thấy phải dùng mức dự báo của đoạn từ phút 15, giữ nguyên 15 phút đầu → sửa ("muc"), chấm lại 4 ngày 09:00 → 10:27.
  - **G so với D 0,15% (CI −0,06 .. 0,36), trần biết trước 2,28%, E tính lại 1,48%** → dự báo không làm tuyến đi ngay nhanh hơn đo được.
- Đường cong học GRU + hồ sơ: 50 / 75 / 100% → 60 phút 6,84 / 6,38 / 6,34; thêm ngày vẫn giúp nhưng chậm dần. GBM + hồ sơ 10:30 → 11:00: 6,65 / 6,33 / 6,30 → từ 75% lên 100% chỉ giảm 0,3–0,6%, gần bão hòa.
- Tệp mới:
  - `mo_hinh/so_sanh_du_bao.py`, `mo_hinh/duong_cong_hoc.py`;
  - `dinh_tuyen/kiem_tra_du_bao.py`;
  - `danh_gia/kiem_du_bao_canh.py`, `danh_gia/tong_hop_du_bao.py`.
- Tệp sửa:
  - `ba_phuong_an.py`, `cham_tuyen_that.py`, `hoc_sau_hcm.py` (`--chi-du-bao`, `--bo-dau`);
  - `dac_trung.py` (`dat_bo_dau`), `ho_so_lich_su.py` (`dau`);
  - test `test_ho_so_bo_ngay_dau` (67/67 qua).
- Chưa commit.

## 13/11/2026 (03:54 → 05:2x) — đọc kết quả lần train chính (QĐ-026), thử che kênh sự cố

- 9 bước chạy 22:54 → 03:54, không lỗi. Thời gian:
  - `moc_so_sanh` 26 phút, `kiem_doan_mo` 3 phút, `ablation` 18 phút;
  - Graph WaveNet: + hồ sơ + thêm kênh 60 phút, + hồ sơ 57 phút, thường 83 phút;
  - GRU: + hồ sơ 14 phút, thường 36 phút;
  - `may_chu.py --dung-ho-so` 1 phút.
- GBM + hồ sơ 5,48 / 6,16 / 6,29, thấp hơn lịch sử 29,5 / 20,6 / 18,8%. Học sâu + hồ sơ cũng đạt ≥ 10% nhưng chưa thắng GBM. Chi tiết ở QĐ-026.
- Người dùng lo "đang khá là tệ hả". Đã trả lời bằng số: phần chính tốt hơn lần 1; chỗ yếu là học sâu chưa vượt GBM, mức trung bình, không ảnh hưởng hệ thống.
- Phát hiện: Graph WaveNet thêm kênh kém đi chỉ ở 10–11/11, đúng những ngày mất dữ liệu sự cố. Thêm cờ `--che-su-co` vào `hoc_sau_hcm.py`: khi học, che 3 kênh sự cố ở 20% mẫu; mặc định tắt nên lượt cũ tái lập được.
- 03:56 chạy `gwn --ho-so --them-kenh --che-su-co`, log `mo_hinh/ket_qua/chay_che_su_co_2026-11-13.log`.
- 05:17 xong (81 phút, dừng sớm vòng 50): 5,79 / 6,25 / 6,30. Hai ngày mất sự cố từ 7,26 / 7,06 về 6,14 / 6,14 (60 phút) → cách che sửa được. Học sâu tốt nhất cả 3 mốc; 60 phút kém GBM + hồ sơ chỉ 0,1%. Kết quả hơi lạc quan vì cách sửa nghĩ ra sau khi nhìn tập kiểm tra, đã ghi giới hạn ở QĐ-026.
- Tệp: `mo_hinh/ket_qua/hoc_sau/hcm_gwn_ho_so_them_che_2026-11-12.{json,pt}`.
- Chưa commit (`hoc_sau_hcm.py` + 4 tệp note).

## 12/11/2026 (22:41 → 22:54) — kiểm toàn bộ rồi bắt đầu lần train chính

- Người dùng: "bắt đầu train dc chưa m chêck kĩ toàn bộ trc nha".
- S3: 11/11 đủ 288 lượt ô tốc độ; 12/11 có 273/273 lượt ô tốc độ và 273/273 lượt sự cố (tới 22:41), thời tiết 23/23 giờ.
- Log Lambda từ 11/11 17:00: 357 lượt, không lỗi.
  - Muốn đọc log bằng Git Bash phải đặt `MSYS_NO_PATHCONV=1`, nếu không `/aws/lambda/...` bị đổi thành đường dẫn Windows và báo AccessDenied giả.
  - Lọc "403" khớp nhầm dòng REPORT có thời gian chạy 7403 ms.
- Kéo S3 và dựng lại bạc, vàng tới 12/11 22:30: 15 ngày, 7.486 đoạn. 284/284 mục kiểm ĐẠT, pytest 66/66.
- Sự cố NaN có 246/1440 khung, gồm 3 khoảng:
  - 29/10 trước 19:00 (75 khung, bộ thu chưa chạy);
  - khoảng mất 09/11 23:30 → 11/11 16:45 (166 khung);
  - 12/11 22:45 → 23:45 (5 khung, chưa tới).
  Không có khoảng mất mới.
- Máy: GPU trống, RAM trống 4,7 GB, ổ C trống 31 GB. Cắm sạc, chế độ ngủ "không bao giờ" (xin giữ máy thức bị từ chối, không cần vì máy không ngủ).
- Chia 70% của 1.360 khung (29/10 18:45 → 12/11 22:30): học tới 08/11 16:15, kiểm tra từ 08/11 17:30. Cuối tuần trong tập kiểm tra chỉ có tối Chủ nhật 08/11, vì dữ liệu kết thúc vào thứ Năm. Không đổi cách chia (QĐ-018).
- 22:54 bắt đầu train, chạy lần lượt:
  1. `moc_so_sanh`, `kiem_doan_mo`, `ablation`;
  2. Graph WaveNet `--ho-so --them-kenh`, GRU `--ho-so`, Graph WaveNet `--ho-so`, Graph WaveNet, GRU;
  3. `may_chu.py --dung-ho-so`.
  Log ở `mo_hinh/ket_qua/chay_train_chinh_2026-11-12.log`.

## 11/11/2026 (17:22 → 18:15) — chạy kiểm 3 script trước lần train chính (QĐ-025)

- pytest 66/66. `moc_so_sanh` 28 phút, `kiem_doan_mo` 3,2 phút, `ablation` 18,5 phút, Graph WaveNet thử 1 vòng 1,9 phút: không lỗi.
- GBM + hồ sơ 5,38 / 6,10 / 6,34, thấp hơn lịch sử 31,8 / 22,1 / 17,8% → mốc 60 phút nay đạt 10%.
- Ablation: hồ sơ và trạng thái chung có ích; sự cố ≈ 0; thời tiết hơi âm. Chi tiết ở QĐ-025.
- Đã xóa tệp kết quả 1 vòng của Graph WaveNet (`hcm_gwn_ho_so_them_2026-11-11.*`) để khỏi nhầm với kết quả thật.
- Chưa đẩy GitHub (thay đổi từ 11/11 nằm trên nhánh `web-dan-duong-va-cham-8-ngay`, chưa commit).

## 11/11/2026 (16:46 → 17:3x) — đổi key TomTom, đánh dấu khoảng mất sự cố là thiếu

- Người dùng nâng cấp tài khoản TomTom, tạo key mới, dán vào `.env` rồi vào Lambda (người dùng tự dán). Lượt 17:01 lấy được 242 sự cố, không lỗi.
- **Khoảng mất sự cố: lượt 09/11 23:26 → 11/11 16:56** (~41,5 giờ, ~500 lượt). Không lấy lại được: TomTom chỉ trả sự cố đang diễn ra.
- Người dùng chốt giữ gọi sự cố 5 phút/lần. Nếu 2.500 lượt là tổng cộng thì hết khoảng sáng 20/11, nên nâng thêm ngày 18/11. Chưa biết 2.500 là theo ngày hay tổng cộng.
- Sửa:
  - `xu_ly/bac_su_co.py` ghi thêm `bac/su_co_lan_chup.parquet` (mọi lần chụp, kể cả lần trống).
  - `xu_ly/vang.py` ghi NaN cho khung 15 phút không có lần chụp sự cố nào.
  - `hoc_sau_hcm.py --them-kenh` thêm kênh "có dữ liệu sự cố"; số kênh tính theo `Tv`.
  - `ablation.py` thêm tập `co_du_lieu_su_co`.
- Kéo S3 + dựng lại bạc, vàng tới 11/11 17:00: 266/266 mục kiểm ĐẠT. Ô tốc độ 288/288 mỗi ngày, 0 khung thiếu.
- Kiểm tầng vàng: đúng 166 khung NaN, từ 09/11 23:30 tới 11/11 16:45. Khung 23:15 ngày 09/11 và 17:00 ngày 11/11 có số; không khung nào NaN một phần.
- Đề xuất (chưa làm): cảnh báo email trên AWS (CloudWatch metric filter "HTTP Error" → Alarm → SNS) để lỗi không kéo dài nữa. Người dùng bấm, Claude hướng dẫn.

## 11/11/2026 (12:14 → 16:46) — sự cố TomTom bị chặn vì hết credit

- Người dùng hỏi bị giới hạn phần sự cố, muốn xoay vòng nhiều tài khoản TomTom. Đã kiểm, CHƯA sửa gì.
- Log Lambda: từ lượt 09/11 23:26, phần sự cố (`incidentDetails` v5) bị trả 403 `InsufficientFunds`: "You do not have enough credits to perform this action". Lỗi lặp lại mọi lượt, tới 11/11 12:11 vẫn lỗi.
  - Không phải hạn mức ngày, vì qua nửa đêm không hồi.
  - Trên S3 mất 7 tệp sự cố của 09/11, cả ngày 10/11 và 11/11.
- Phần còn lại vẫn đủ: ô tốc độ 288/288 lượt mỗi ngày tới 10/11 (11/11 có 147 tệp tới 12:11), thời tiết 24/24. Đường đóng không mất vì lấy từ ô tốc độ.
- Gọi thử một lần mỗi loại bằng khóa trong `.env`:
  - `incidentDetails`: 403.
  - `flowSegmentData`, Search, ô tốc độ, ô sự cố (`/traffic/map/4/tile/incidents`): đều 200.
- Ô sự cố có loại, mô tả, độ trễ (giây), mức nghiêm trọng, loại đường, hình học. Không có mã riêng cho từng sự cố (trường `id` giống nhau ở mọi sự cố đã xem), tên đường từ/đến, giờ bắt đầu.
- Không làm xoay vòng nhiều tài khoản để lách hạn mức. Đề xuất chuyển sang ô sự cố, dùng cùng khóa và hạn mức ô.
- **Phải sửa trước khi train:** `xu_ly/vang.py` khởi tạo `SU_CO`, `TRE` bằng 0. Khung không có lần chụp sự cố sẽ bị hiểu là "không có sự cố", làm sai đặc trưng sự cố và kết quả ablation. Phải đánh dấu là thiếu.

## 07/11/2026 — tạm dừng, chờ lần train chính

- Người dùng chốt: các việc còn dở làm tiếp khi tới lần train chính (~12–13/11).
- Làm theo thứ tự: chạy kiểm `moc_so_sanh`, `kiem_doan_mo`, `ablation` trước (tắt API nếu thiếu RAM), rồi train chính, rồi nối dự báo vào định tuyến và chấm lại. Sau đó tới phạt đường đóng và ngập, ô nhập địa chỉ, việc tồn. Danh sách đầy đủ ở các mục dưới và QĐ-022, 023, 024.
- Mã từ 07/11 đã đẩy lên nhánh `web-dan-duong-va-cham-8-ngay`, chưa gộp vào `main`. Máy đang đứng ở nhánh này.
- Ý cần thử nếu muốn biết sớm: chấm tuyến với "dự báo hoàn hảo" (cho bộ định tuyến biết số đo thật 15–30 phút sau) để ra mức lợi tối đa dự báo có thể đem lại, chưa làm.

## 07/11/2026 (04:35) — thử nguồn nhận địa chỉ, chưa làm ô nhập

- Người dùng hỏi nhập tên đường, số nhà được không. Thử 17 câu địa chỉ công khai, mốc đúng sai số ~100 m, tự chọn nên chỉ để định hướng. Script chỉ ở thư mục tạm, chưa vào dự án. TomTom tốn 17/2.500 lượt.

  | kết quả                       | Photon (OSM) | TomTom Search |
  | ----------------------------- | ------------ | ------------- |
  | lệch ≤ 200 m                  | 10           | 10            |
  | lệch 200 m – 1 km             | 1            | 2             |
  | sai ≥ 1 km mà vẫn trả kết quả | 2            | 4             |
  | không tìm thấy                | 4            | 1             |

- Nominatim: máy này không kết nối được. Goong, Google chưa thử vì cần tài khoản và khóa.
- Không nguồn nào nhận "243/73 Hoàng Diệu". Đồ thị có 19.943 tên, 17.653 tên hẻm, nên tự tìm hẻm trong dữ liệu của mình được (ra vị trí hẻm, không ra đúng số nhà).
- Phát hiện khi soát kế hoạch: `dinh_tuyen/` chưa dùng mô hình dự báo, chấm tuyến vẫn dựa trên tình trạng hiện tại. Đây là phần lớn nhất còn thiếu so với tên đề tài.

## 07/11/2026 (04:24) — xong chấm tuyến bộ địa danh (QĐ-023)

- Bộ 10 địa danh xong: D nhanh hơn A 16,6% (CI 14,4..18,8), đạt 7/8 ngày, 16/20 khung giờ. Số chính vẫn là bộ giao hàng thật 11,4% (9,6% nếu bỏ phạt đường đóng).
- Thiếu 144 chuyến đều đi tới Lăng Cha Cả, do đường đóng quanh nút đích. Sửa `do_ben_cham.py` in đúng chiều "điểm hòa" khi hệ số < 1.
- CHƯA chạy: `moc_so_sanh`, `kiem_doan_mo` sau khi tách `BangHoc`, `ablation` (cần ~6 GB RAM, lúc này trống 4,3 GB vì API đang chạy cho người dùng thử web). Phải chạy trước lần train chính 12–13/11.

## 07/11/2026 (→ 04:22) — chế độ dẫn đường trên web demo (QĐ-024)

- Người dùng hỏi bản đồ này đi kiểu gì, rồi chốt "thêm thử đi": đường kẻ, bấm Bắt đầu, bản đồ quay theo hướng đi. Làm bản xe ảo trên web để kiểm logic trước khi vẽ app.
- Mới: `he_thong/api/chi_dan.py`, `kiem_thu/test_chi_dan.py` (pytest toàn bộ 66/66), `danh_gia/do_phuc_tap_tuyen.py`; `dich_vu.py` thêm `_chay_lai`, `dan_duong`, `tinh_lai`; `may_chu.py` thêm `/api/dan-duong`, `/api/tinh-lai`; `/api/tuyen` trả thêm `canh`. Viết lại `he_thong/web/index.html` từ Leaflet sang MapLibre + bản đồ vector OpenFreeMap.
- Đối chiếu với `cham_tuyen_that.py` (hai đoạn mã khác nhau): z77 01/11 19:30 đường đóng 22,0 phút, 1 lần đổi; z20 05/11 17:00 39,7 phút, 3 lần đổi; đều khớp phương án E. Bến Thành → Lăng Cha Cả 26,1 phút khớp cột "Thực tế". Tách `_chay_lai` không đổi số cũ (34,3 / 26,2 / 26,1).
- Đã thử trên trình duyệt: bấm chuột thật chọn điểm và Bắt đầu, tạm dừng, đổi tốc độ, kết thúc giữa chừng, về màn hình tuyến, chế độ mới nhất (hết số đo), cỡ điện thoại 375×812, lớp kẹt xe, ngập, tuyến khác, mưa, đổi chiều, xóa, bấm ngoài vùng.
- Lỗi của mình: (1) CSS `display:flex` đè thuộc tính `hidden`, ô chỉ dẫn hiện cả khi chưa bắt đầu; (2) ở tốc độ cao xe kiểm số đo trước mốc có số đo mới (19:34) vì lấy mốc theo vị trí sau bước nhảy, sửa thành nút đầu tiên sau mốc; (3) unit test đạt hết nhưng đọc chỉ dẫn tuyến thật mới thấy "Đi tiếp" ở chỗ rẽ 123°, coi "Đường X" khác "X", báo cầu và số hẻm khi đi thẳng, gọi ngã tư là vòng xoay. Đã sửa, thêm test.
- Chưa làm: GPS thật, phát hiện lệch tuyến, giọng nói (để cho app); chưa cho bắt đầu từ bảng "tuyến khác". Chưa đẩy GitHub.

## 07/11/2026 (02:42 → 02:45) — tổng hợp chấm tuyến Zenodo và kiểm độ bền (QĐ-023)

- Zenodo 8 ngày xong 02:42. D nhanh hơn A 11,4% (CI 8,8..14,7), bỏ phạt đường đóng 9,6%; đạt 7/8 ngày, 18/20 khung giờ. Chi tiết và các điểm yếu ở QĐ-023.
- Mới: `danh_gia/do_ben_cham.py` (đổi hệ số cạnh không đo, đổi mức phạt đường đóng; tách từ CSV, không chạy lại định tuyến). Lần đầu in "điểm hòa" số âm vô nghĩa vì phần không đo của A và D gần bằng nhau, đã sửa thành báo không có điểm hòa.
- Đang chạy nền từ 02:43: bộ 10 địa danh cùng 8 ngày (`ket_qua/chay_dia_danh.log`). Xong thì chạy `tong_hop_cham.py` và `do_ben_cham.py --bo=dia_danh`.
- Chưa đẩy GitHub. Vẫn chờ người dùng quyết có thêm nút Bắt đầu với xe ảo vào web không.

## 07/11/2026 (00:45 → 01:21) — web demo cơ bản, chấm lại tuyến trên điểm giao hàng thật (QĐ-022)

- Chạy nền `cham_tuyen_that.py --diem=zenodo` cho 8 ngày, log `danh_gia/ket_qua/chay_zenodo.log`. Tới 01:21 xong 2 ngày, đều ĐẠT: D nhanh hơn A 12,3% (04/11), 12,7% (30/10). Xong hết mới chạy bộ địa danh rồi `tong_hop_cham.py`.
- Mới: `he_thong/api/dich_vu.py`, `may_chu.py`, `he_thong/web/index.html`, `danh_gia/tong_hop_cham.py`, `mo_hinh/dac_trung.py`, `mo_hinh/ablation.py`; `hoc_sau_hcm.py --them-kenh`. CHƯA chạy trọn: `moc_so_sanh`, `kiem_doan_mo` sau khi tách `BangHoc`, và `ablation` (cần ~6 GB RAM, chờ đánh giá xong).
- Người dùng báo không thấy bản đồ. Lỗi: (1) `tile.openstreetmap.org` từ chối kết nối ngay từ máy này (curl mã 7); (2) `fitBounds` chạy lúc khung chưa có kích thước nên zoom 5, bấm ra tọa độ ngoài vùng. Lần sửa đầu dùng CARTO, chỉ kiểm ảnh tải được, ảnh chụp mới lộ chữ "API KEY REQUIRED". Lần hai dùng HOT, đã nhìn ảnh thật.
- Đã thử trên trình duyệt: bấm chuột thật 2 điểm, kéo điểm đến, bấm ngoài vùng, chọn dòng, tuyến khác, lớp kẹt xe (5.708 đoạn), lớp ngập, mưa, triều, đổi chiều, xóa. Không có lỗi console.
- Phát hiện, chưa sửa: phạt ngập tính theo từng cạnh và là số đặt tay (xem QĐ-022).
- Người dùng hỏi màn hình dẫn đường (đường kẻ, bấm Bắt đầu, bản đồ quay theo hướng đi). Web demo chưa có, đang chờ quyết định có thêm bản xe ảo vào web không. Chưa đẩy GitHub.

## 07/11/2026 (00:15 → 00:40) — khai phá M3, M5, M8, M9 và phép thử "có đoán mò không" (QĐ-021)

- Người dùng báo: thầy đã đồng ý đề tài. Người dùng lo "làm xong hóa ra đoán mò" → viết `mo_hinh/kiem_doan_mo.py`.
- Mới: `khai_pha/m3_phan_cum.py`, `m5_lan_ket.py` (`--bo-chung`), `m8_doi_chieu.py`, `m9_tuyen_ngan_ket.py`.
- Kéo S3 00:15 + dựng lại bạc, vàng, tốc độ cạnh (dữ liệu tới 07/11 00:15).
- Kết quả ở QĐ-021. Chính: mô hình thật đúng hướng 87–93% khi đường đổi mạnh (đoán TB 72–75%, nhãn xáo trộn 46–49%).
- M5 KHÔNG đo được tốc độ lan với lấy mẫu 5 phút — ghi nhận thẳng, đừng báo cáo con số phút/km.
- Lỗi của mình: M5 float32 không ghi được JSON; M9 tốc độ đường trống thiếu ra NaN → lấy tốc độ đồ thị. Đã sửa.
- Việc tiếp: lần train chính ~12–13/11, thêm đặc trưng trạng thái chung toàn mạng, sự cố / thời tiết cho Graph WaveNet. Chưa đẩy GitHub.

## 06/11/2026 (20:25 → 23:32) — train thật lần 1 trên dữ liệu TP.HCM (QĐ-020)

- S3: 2.263 lần chụp từ 29/10 23:57, 0 khung hụt. Tầng bạc + vàng dựng lại, `kiem_du_lieu.py` 176/176 ĐẠT.
- Truy vấn log 9 ngày quá 90 s → kiểm hở bằng `aws s3 ls` tệp `tomtom_o` (trực tiếp hơn).
- Thêm: `mo_hinh/ho_so_lich_su.py`, mốc `LichSu`, RMSE + F1 + MAE theo ngày trong `moc_so_sanh.py`; `hoc_sau_hcm.py` thêm kênh cuối tuần, `--ho-so`, `--tiep`, tên tệp theo ngày dữ liệu; `kiem_thu/test_moc_so_sanh.py` (pytest 42/42).
- Lỗi của mình: `(khung.dayofweek >= 5).to_numpy()` — so sánh Index ra mảng numpy nên lượt GWN / GRU đầu dừng ngay. Đã sửa, chạy lại.
- Thời gian: GBM + GBM hồ sơ 15 phút; GWN 48,6 phút (52 vòng); GRU 22,2 phút (79 vòng); GWN hồ sơ 66,9 phút (72 vòng).
- Tốt nhất: GBM + hồ sơ 5,72 / 6,47 / 6,64 MAE; thấp hơn lịch sử 22,1% / 11,7% / 9,3% → **60 phút chưa đạt 10%**.
- Việc tiếp: train lần chính ~12–13/11; đưa sự cố / thời tiết vào Graph WaveNet; chưa đẩy GitHub.

## 01/11/2026 (18:51 → 19:05) — soát tiến độ thu, đạt mốc 72 giờ liền

- Kéo S3 18:51 → dựng tầng bạc 30/10 (288), 31/10 (288), 01/11 (226) lần chụp, 0 khoảng trống → tầng vàng 7.423 đoạn, 4 ngày (có thứ Bảy, Chủ nhật).
- Log AWS: 804 lượt từ 29/10 23:57, không hở lượt nào → **mốc "72 giờ liền" (tuần 2) đạt** (bộ thu máy 29/10 18:57 → 30/10 15:52, AWS từ 30/10 00:00).
- 2 lượt lỗi, cùng một ô (CAN_NHO mục AWS).
- Dung lượng ở máy: gốc 161 MB, bạc 117 MB, vàng 46 MB. Sự cố: 4.290 kẹt xe, 30 đóng đường. Mưa nhẹ 29–31/10, chưa có mưa to.
- Train lần 1 khi đủ 7 ngày (~05–06/11), lần chính ~12–13/11 (QĐ-018).

## 31/10/2026 (~23:43) — tra chấm đỏ trên bảng theo dõi

- Người dùng thấy 1 chấm đỏ. Log AWS 48 giờ: 574 lượt, không hở lượt nào; 1 lượt lỗi lúc 15:41 — TomTom trả quá 20 s cho 1 ô relative (13045/7697), 29/30 ô + 30/30 ô km/h vẫn có. Ảnh hưởng không đáng kể; không sửa Lambda. Cách tra ghi ở CAN_NHO mục AWS.
- Tên đề tài rút ngắn (QĐ-019): "Xây dựng hệ thống định tuyến giao hàng xe máy tại TP.HCM ứng dụng học sâu dự báo ùn tắc và AWS".

## 31/10/2026 (00:05 → 10:35) — đẩy GitHub, chốt hướng sản phẩm (QĐ-017, QĐ-018)

- Đẩy commit `59ece70` (15 tệp) lên GitHub theo yêu cầu người dùng.
- Người dùng có VPS → API chạy trên VPS thay EC2; mọi phần AWS khác giữ nguyên (QĐ-017). Lúc đầu ghi nhầm cả web sang VPS → người dùng nhắc → đã sửa (web vẫn S3 + CloudFront).
- Tên đề tài: người dùng nhờ chốt → QĐ-019 (đã sửa KE_HOACH đầu tệp). Chờ thầy duyệt.
- Sản phẩm (QĐ-018): API chung → web demo giao diện cơ bản để test → app Android UI/UX riêng trên Figma (khác phong cách đồ án).
- Lịch train: ~05–06/11 lần 1, ~12–13/11 lần chính; không cần chờ 3 tháng; thu tiếp tới cuối kỳ.
- Người dùng tắt máy mang đi học: không ảnh hưởng — bộ thu AWS độc lập, tác vụ máy đã Disabled.
- Chưa đẩy: QĐ-017, QĐ-018, KE_HOACH, NHAT_KY (chỉ ghi chú).

## 30–31/10/2026 (22:56 → 00:05) — tuần 7 xong phần còn lại: phạt rẽ trái, tuyến thay thế (QĐ-016)

- `tim_duong.py`:
  - trạng thái A\* = (nút, nút vừa rời);
  - `la_re_trai_lon`, `dem_re_trai_lon`, `phat_re_trai_s`, `so_re_trai_lon` trong kết quả;
  - nhớ ước lượng h theo nút.
  - Chi phí 270/270 tuyến trùng khít trước/sau.
- `ba_phuong_an.py`:
  - ALT theo cửa sổ 3 giờ, bảng riêng cho phương án tối ưu (`_alt_cho`, `_can_duoi_luc`); `_v_max`;
  - `PHAT_RE_TRAI_S` = 30; `chi_phi_tuyen(di_tu=)` tính cả phạt rẽ;
  - `tuyen_thay_the()` (phạt lặp ×1,5; kéo dãn ≤ 1,25; trùng ≤ 70%).
- `kiem_tra_tuan7.py`: thêm đếm rẽ trái + phần tuyến thay thế → ĐẠT (23:33). 3 phương án chậm nhất 1,23 s; thay thế TB 0,58 s, chậm nhất 2,06 s.
- `kiem_tra_tuan1.py` vẫn ĐẠT (~130 ms TB, không dùng ALT). pytest 34/34.
- `cham_tuyen_that.py`: cột `re_trai_*`, `--phat-re-trai=N`.
  - Có phạt: 18,3% / 84% (chỉ thời gian chạy); trễ rẽ giả định 30 s: 19,2% / 92% (bảng QĐ-016).
  - Bản trước giữ ở `danh_gia/ket_qua/cham_tuyen_2026-10-30_truoc_re_trai.csv`.
- Việc tiếp: API + web (tuần 8–9, người dùng muốn để sau) hoặc kiểm tay 30 đoạn ghép; chờ dữ liệu để chạy lại GBM / học sâu.

## 30/10/2026 (22:37 → 22:55) — học sâu trên dữ liệu thật TP.HCM (lần đầu)

- Kéo S3 22:37 (7 s) → tầng bạc 30/10: 272 lần chụp, 0 khoảng trống → tầng vàng 7.416 đoạn, 2 ngày.
- Người dùng hỏi kéo S3 có tính tiền không → tra AWS Price List (ap-southeast-1): dưới 0,03 USD/tháng; ghi CAN_NHO mục AWS.
- `hoc_sau.py`: `lan_truyen()` / `ma_tran_thua()` (nhân đồ thị THƯA), `GraphWaveNet(tu_hoc=False, khoi=...)`; mặc định METR-LA giữ nguyên.
- `mo_hinh/hoc_sau_hcm.py` mới (QĐ-015): chia + thước đo y như `moc_so_sanh.py`, đã kiểm trùng từng ô.
- `moc_so_sanh.py` chạy lại (112 khung): GBM 7,59 / 9,36 / 10,53.
- GWN 7,46 / 9,14 / 10,77; GRU 8,08 / 9,71 / 11,05 (điểm %). Mới 1,5 ngày → chưa kết luận.
- Việc tiếp: phạt rẽ trái + tuyến thay thế (tuần 7).

## 30/10/2026 (17:40 → 20:49) — tính lại tuyến giữa đường + bộ chuẩn METR-LA, học sâu tái lập Graph WaveNet

- **Tính lại giữa đường (QĐ-013):**
  - `tim_duong.py`: `tim(di_tu=(nút trước, nút hiện tại))`.
  - `ba_phuong_an.py`: tách `_boi_canh` / `_ham_chi_phi`; thêm `chi_phi_tuyen()`, `tim(di_tu=...)`.
  - `kiem_tra_tuan7.py`: thêm kiểm Bellman 20/20 → vẫn ĐẠT (17:43).
  - `danh_gia/cham_tuyen_that.py`: phương án E (chạy song song mọi chuyến theo lần chụp), `--nguong=N`, bộ đếm `ket_dong_E`.
  - Kết quả: vào đường đóng 3 → 0 (khắt khe 7 → 3, cả 3 không có đường tránh); chuyến có đổi tuyến nhanh hơn 6% (khắt khe 4%).
  - So ngưỡng 0 / 60 / 120 s: giữ 60 s, lý do là người lái (bảng trong QĐ-013).
- **METR-LA / PEMS-BAY (QĐ-014, D9):**
  - Tải ~17:47: `.h5` từ Google Drive tác giả DCRNN (gdown), CSV đồ thị từ repo DCRNN. Đã xóa `adj_mx*.pkl` (không mở pickle lạ).
  - `pip install gdown tables` chạy được.
  - `mo_hinh/chuan_metr_la.py`: HA khớp bài báo (4,15 vs 4,16; 2,88 = 2,88), số cạnh đồ thị khớp (1.515 / 2.369).
  - `mo_hinh/hoc_sau.py`: GRU + Graph WaveNet.
- **Học sâu** (log `mo_hinh/ket_qua/hoc_sau/chay.log`, 17:55 → 20:49):
  - Graph WaveNet: dừng sớm vòng 69 (tốt nhất vòng 49), 127 phút → **2,69 / 3,06 / 3,48 MAE**, bài báo 2,69 / 3,07 / 3,53. Tái lập đúng.
  - GRU: 100 vòng, 47 phút (28 s/vòng) → 3,00 / 3,61 / 4,48 MAE.
  - Bảng đầy đủ ở QĐ-014.
- RAM: 3 bộ chấm + học sâu cùng lúc còn 1,5 GB trống → đã dừng bớt, chạy lần lượt.
- pytest 34/34.
- Việc tiếp:
  - chuẩn bị chạy `hoc_sau.py` trên tầng bạc TP.HCM khi đủ ngày (đồ thị = cạnh kề nhau trên bản đồ OSM, 5 phút, r = tỉ lệ tốc độ);
  - (tùy) PEMS-BAY: `python hoc_sau.py pems-bay gwn` (~3 giờ);
  - thời tiết lưu trữ 25–28/10: chạy lại `tai_thoi_tiet.py` từ ~03/11 (ERA5 trễ 5–6 ngày).

## 30/10/2026 (xong 16:53) — chấm tuyến bằng tốc độ thật (tuần 10 làm sớm)

- Người dùng đã tắt bộ thu ở máy (15:52). Đồng bộ S3 lúc ~16:30: 198 khung, 0 khoảng trống, 2.538 sự cố.
- `danh_gia/cham_tuyen_that.py` (+ `--khat-khe`); `ba_phuong_an.py`: `dat_tinh_trang()`, `phuong_an=`, `RUI_RO_KHONG_DO`.
- Kết quả và quyết định: QĐ-012.
  - Tối ưu nhanh hơn ngắn nhất 19,4% (khắt khe 16,1%), không chậm hơn ở 91% (89%) chuyến.
  - Đạt tiêu chí kế hoạch trong cả 2 kịch bản.
- `danh_gia/ket_qua/` gitignore (vẽ từ dữ liệu TomTom).
- Heredoc lại làm mất dấu `\` lần 3 (ba_phuong_an.py) → quy tắc mới ở CAN_NHO.
- Việc tiếp:
  - tính lại tuyến giữa đường khi có lần chụp mới (né đường bắt đầu đóng);
  - chấm lại khi có nhiều ngày;
  - METR-LA (học sâu);
  - tuyến thay thế, phạt rẽ trái.

## 30/10/2026 (xong 15:57) — soát tiền AWS

- Budgets `thuctap-ngan-sach-thang`: đã dùng 0,05 / 2 USD (2,7%), dự báo cuối tháng 0,06 USD. Cost monitor: Budgets OK, không có chi phí bất thường.
- Cost breakdown tháng 10: gần như toàn bộ là RDS (bản sao lưu cũ, đã xóa sáng 30/10). S3 chỉ là một vệt rất mỏng.
  - Chi phí của bộ thu (S3 Singapore, Lambda miễn phí) chậm tới 24 giờ mới hiện. Ước ~0,005 USD/ngày.
- Đề xuất người dùng tắt bộ thu ở máy (nút Dừng thu trên bảng theo dõi): AWS 188/188 lượt, 0 lỗi.
- Người dùng đã tắt: `schtasks` báo Disabled, lượt cuối 15:52. Từ đó chỉ còn bộ thu AWS. Tầng bạc ưu tiên AWS sẵn nên không đổi gì.

## 30/10/2026 (xong 12:38) — định tuyến 3 phương án theo thời điểm (tuần 7)

- QĐ-011. Tệp:
  - `dinh_tuyen/mo_hinh_toc_do.py`, `dinh_tuyen/ba_phuong_an.py`, `dinh_tuyen/kiem_tra_tuan7.py`;
  - `tim_duong.py`: thêm `chi_phi` theo thời điểm, `uoc_luong_them` (ALT), danh sách kề tính sẵn. Tuần 1 vẫn ĐẠT, 59 ms/tuyến.
- Ví dụ Bến Thành → Lăng Cha Cả:
  - 8h: ngắn nhất 5.434 m / 23,4 phút; nhanh nhất 6.024 m / 20,2 phút; tối ưu 6.343 m / 20,2 phút (luồn hẻm 168, 181 Võ Văn Tần / CMT8).
  - 3h: 12,1 vs 11,6 phút.
- Lỗi tự bắt: giờ chưa có dữ liệu (12–18) lúc đầu bị coi r = 1 → 12h, 18h ra 34 km/h. Đã sửa (QĐ-011).
- Khởi động `DinhTuyen.nap()` ~15 s (ALT 16 lần Dijkstra + mô hình tốc độ). Máy chủ API chỉ nạp 1 lần.
- `kiem_tra_tuan7.py` ĐẠT (số liệu ở QĐ-011). KE_HOACH tuần 7: lõi xong; còn tuyến thay thế (k tuyến), phạt rẽ trái, đánh giá bằng tốc độ thật (tuần 10).

## 30/10/2026 (xong 12:09) — bảng theo dõi hai bộ thu (ứng dụng cửa sổ)

- Người dùng muốn xem trực quan thay vì mở web AWS: `he_thong/bang_theo_doi/`:
  - `bang_theo_doi.pyw` (Tkinter + matplotlib, chủ đề tối, tự làm mới 60 s, đọc ở luồng phụ);
  - `nguon_may.py`: nhật ký bộ thu + `schtasks` + dung lượng hôm nay;
  - `nguon_aws.py`: CloudWatch Logs qua AWS CLI, profile chỉ-đọc, không cần boto3;
  - `MO_BANG_THEO_DOI.bat`; lối tắt Desktop "Theo doi thu du lieu".
- Mỗi tab có:
  - đèn trạng thái (≤ 7 phút xanh, ≤ 15 vàng, hơn nữa đỏ);
  - 6 ô số: lượt, % thành công, lượt lỗi, request TomTom, MB thu, giây/lượt;
  - 2 biểu đồ 24 giờ: giây/lượt + chấm lỗi, số sự cố;
  - bảng 40 lượt gần nhất (lỗi tô đỏ).
- Thanh trên: hạn mức TomTom hôm nay cộng 2 bộ thu (ô / 50.000, lượt sự cố / 2.500).
- Số kiểu VN (4.526; 99,3%). Mã kết quả tác vụ dịch chữ (267009 = đang chạy).
- Thử: chạy app, tự chụp 2 tab bằng PIL rồi đóng.
  - Tab máy: 146 lượt hôm nay, 99,3% (1 lượt lỗi: ô 13049,7700 TomTom quá giờ lúc 07:48), TB 24,3 s.
  - Tab AWS: lúc đầu báo "chưa có quyền đọc log". Người dùng bấm Create policy, sau đó đọc được ngay (4,9 s / 24 giờ log):
    - 147 lượt / 24 h, hôm nay 146, 0 lỗi;
    - TB 7,0 s (4,3–12,1), RAM tối đa 108/256 MB, 29,5 MB lên S3;
    - thời gian lượt tăng ~4,5 → ~8 s từ 04:11 (thêm ô absolute).
  - Hạn mức TomTom hôm nay (hai bộ thu, tới 12:10): ô 11.640/50.000 (23%), lượt sự cố 292/2.500 (12%).
- Chưa phải .exe thật: cần PyInstaller (pip từng bị chặn) — người dùng tự cài nếu muốn đóng gói.
- Theo yêu cầu người dùng: tab Máy nhà có nút **Dừng thu / Bắt đầu thu / Chạy 1 lượt ngay**.
  - Gọi `schtasks /Change /DISABLE|/ENABLE` và `/Run`: không xóa tác vụ, không đụng dữ liệu.
  - Dừng phải bấm 2 lần trong 5 giây. Nút tự bật/mờ theo trạng thái tác vụ (Scheduled Task State).
  - Đèn vàng "ĐÃ DỪNG" khi tác vụ tắt.
  - Claude KHÔNG tự bấm thử (sẽ dừng bộ thu thật). Đã chụp: nút hiện đúng (Bắt đầu mờ vì tác vụ đang bật).
  - Tab AWS không có nút: profile chỉ-đọc, muốn dừng AWS thì vào EventBridge Scheduler (CAN_NHO).

## 30/10/2026 (xong lúc 11:53) — tốc độ thật cho định tuyến

- `xu_ly/toc_do_canh.py` → `bac/toc_do_canh.parquet`, `bac/toc_do_ho_so.parquet`.
  - 2,66 triệu quan sát km/h, 35.051 cạnh (04:10–10:50 ngày 30/10).
  - Tốc độ đường trống từng cạnh = trung vị (km/h ÷ r) khi r ≥ 0,85, ≥ 6 lần: 33.006 cạnh.
  - So bảng đoán `do_thi.TOC_DO`:
    - primary 35 / secondary 30: ĐÚNG;
    - tertiary đoán 28 / đo 30;
    - trunk 40 / 45;
    - residential (loại TomTom có đo) 20 / 25;
    - link 22–30 / 30–35;
    - service 15 / 25.
  - Hồ sơ giờ dùng TB ĐIỀU HÒA trọng số dài (đúng cho thời gian đi; km/h TomTom làm tròn 5 nên trung vị ra số tròn).
    - 4h: primary 33,3, secondary 30,4, tertiary 27,9, residential 23,3 km/h;
    - **7–10h: 16–17,5 km/h mọi loại** → thời gian đi cao điểm ~1,9–2× lúc vắng.
  - Đối chiếu D12 (TomTom Traffic Index 2025, cao điểm chiều 14,8 km/h): cùng cỡ → M8 sơ bộ khớp.
- Việc tiếp cho định tuyến:
  - trọng số thời gian theo giờ: cạnh có TomTom → hồ sơ cạnh khi đủ ngày; không có → hồ sơ loại × giờ;
  - cạnh đang đóng (tầng bạc `phu_dong`) → cấm.

## 30/10/2026 (trước 11:53) — kiểm thử tự động, sửa 2 lỗi dữ liệu

- Git: repo dùng danh tính riêng `thanhvuaws-jpg` + email noreply GitHub (`git config` cục bộ). Commit đầu viết lại tác giả → d244204, push `--force-with-lease`.
- `kiem_thu/`:
  - `conftest.py`, `test_ghep_tomtom.py`, `test_bac_tomtom.py`, `test_lich_va_ngap.py`: 34 test, ĐẠT;
  - `kiem_du_lieu.py`: 50 bất biến trên dữ liệu thật.
  - `BoGhep.tu_toa_do(xy)` tách khỏi `dung()` để test được trên bản đồ giả. Chỉ mục dựng lại trùng từng byte bản cũ.
- Lỗi 1 (`doan_duong.py`): đi chuỗi lấn sang cạnh đã thuộc đoạn khác → 3 đoạn mất cạnh đầu. Thêm điều kiện dừng `da_dung`.
- Lỗi 2 (QĐ-010): đường đóng một phần bị trộn mức 0. Bộ ghép tách mẫu đóng/mở; tầng bạc thêm `phu_dong`.
  - Đã chạy lại: doan_duong → bac_tomtom --lam-lai → vang → kiem_du_lieu 50/50.
  - Vàng 30/10: 346.388 dòng (lấy lại phần mở của cạnh đóng một phần).
- Kết quả M1/M2 ở `khai_pha/ket_qua/` tạo TRƯỚC 2 lần sửa (số đoạn đổi rất ít). Chạy lại khi cần dùng số liệu.

## 30/10/2026 (trước 11:53) — lên GitHub công khai

- Repo: https://github.com/thanhvuaws-jpg/hcmc-delivery-routing (Public). Commit đầu ed60298: 52 tệp mã + ghi chú.
- Trước khi commit đã:
  - chuyển tên bucket vào `.env` (`S3_BUCKET=`), `KEO_S3.bat` đọc từ đó (đã thử chạy được);
  - bỏ email/tên bucket khỏi `note/`;
  - gitignore kết quả vẽ từ TomTom (`khai_pha/ket_qua/`, `mo_hinh/ket_qua/`, `tuan3_ket_xe.png`) và `dist/`.
- Kiểm sau khi đẩy: `.env` và `du_lieu/` không có trên GitHub (404).

## 30/10/2026 (sau 11:24) — M2 điểm nóng Getis-Ord Gi\*

- `khai_pha/m2_diem_nong.py` → `khai_pha/ket_qua/m2_2026-10-30_0730-0900.csv/.png`.
  - x = 1 − r TB (tầng vàng, đã bỏ đường đóng); lân cận 400 m nhị phân gồm chính nó; Benjamini–Hochberg FDR 5%.
  - 7.192 đoạn (≥ 4 khung dữ liệu), TB 44 lân cận.
  - **Nóng 1.930, lạnh 1.632**, không ý nghĩa 3.630. Nếu dùng |z| > 1,96 trần thì 3.905 → BH bỏ ~340 đoạn báo nhầm.
  - Cụm nóng:
    - lõi Q1/Q3;
    - Q5/Q10/Q11 (3 Tháng 2, Nguyễn Trãi, Trần Hưng Đạo);
    - Lý Thường Kiệt – Hoàng Văn Thụ;
    - Hai Bà Trưng, Điện Biên Phủ, Nguyễn Thị Minh Khai, Nguyễn Đình Chiểu, Hoàng Sa / Trường Sa.
  - Lạnh: Võ Văn Kiệt, trục rìa phía Bắc, Thủ Thiêm.
- **Việc tiếp:**
  1. Chạy `KEO_S3.bat` hằng ngày để thêm dữ liệu (hoặc Claude chạy khi làm).
  2. Tốc độ đường trống mỗi cạnh từ km/h ban đêm (cần vài đêm dữ liệu absolute).
  3. M4 (STL), M5 (lan kẹt, Granger), M6 (mưa/sự cố) cần ≥ 1 tuần.
  4. Chạy lại `mo_hinh/moc_so_sanh.py` khi ≥ 7–14 ngày.
  5. Tắt bộ thu ở máy (GO_HEN_GIO.bat) khi người dùng đồng ý: đã có số so sánh hai nguồn (QĐ-009).
  6. M2 lặp cho cao điểm chiều và nhiều ngày; đối chiếu với 186 điểm ùn tắc của Công an nếu tìm được danh sách.

## 30/10/2026 (sau 11:24) — M1 mô tả + phát hiện đường đóng ghi 0

- `khai_pha/m1_mo_ta.py` (ngày 30/10, cao điểm 07:30–09:00) → `khai_pha/ket_qua/m1_2026-10-30_*`:
  - hồ sơ giờ (csv + png), bản đồ kẹt (png), top đoạn (csv).
  - Từ 7h: r TB 0,68, **62% chiều dài đường đông** (r < 0,75); đêm 1–5%.
  - Theo nhóm: trunk r ~0,81 (đông 26–35%); primary/secondary ~0,64–0,65 (đông ~70%); tertiary 0,71.
  - Top kẹt sáng 30/10 (sau khi bỏ đường đóng): Bạch Đằng 0,10, Hai Bà Trưng 0,14, Nam Kỳ Khởi Nghĩa 0,16–0,21, Nguyễn Bỉnh Khiêm, Điện Biên Phủ, Võ Thị Sáu, Nguyễn Thị Minh Khai, Phan Đăng Lưu.
  - Bản đồ: lõi Q1/Q3 và Chợ Lớn đỏ, Võ Văn Kiệt xanh — khớp thực tế.
- Phát hiện: đường ĐÓNG TomTom ghi mức 0 (xem CAN_NHO). Đã sửa `vang.py` (r chỉ phần mở + `ty_le_dong`) và M1.
  - Vàng sau sửa: 29/10 151.831 dòng, 30/10 317.195 dòng.

## 30/10/2026 (tới 11:24, giờ tệp moc\_\*\_1124.json) — đoạn đường, tầng vàng, mốc so sánh đầu tiên

- `xu_ly/canh_tinh.py` → `bac/canh_tinh.parquet`: 350.839 cạnh × 32 cột, 575 s, phần lớn là độ trung gian 300 nguồn.
  - Cạnh trung gian cao nhất: Công trường Dân Chủ, Hoàng Văn Thụ.
  - Số làn có ở 16% cạnh, giới hạn tốc độ 5,9%, một chiều 9%.
  - POI trong 300 m: trạm buýt 80% cạnh, trường 64%, chợ 23,5%.
- `xu_ly/doan_duong.py` → `bac/doan.parquet`, `bac/canh_doan.parquet`.
  - Lần 1 tính mọi nút giao: 177.212 đoạn, trung vị 38 m — vụn vì hẻm.
  - Lần 2 đường chính chỉ cắt ở giao đường chính / đổi tên: **158.147 đoạn**; đường chính 8.463 đoạn (1.472 km, trung vị 110 m).
  - Đoạn có TomTom ~7.200–7.400. Độ lệch mức kẹt giữa các cạnh trong cùng đoạn: TB 2,55, p95 16 điểm.
- `xu_ly/vang.py` → `du_lieu/vang/YYYY-MM-DD.parquet`, `_mo_ta.json`: đoạn × 15 phút, 45 cột (xem đầu tệp).
  - 29/10: 152.069 dòng, 30/10: 317.901 dòng; 7.390 đoạn.
  - Kiểm: y_15 = r(t+15) và y_60 = r(t+60) đúng ở 461.505 dòng; r_tru_1 = r(t−15) đúng; không rò rỉ.
  - Thời tiết lấy bản DỰ BÁO phát hành trước t (merge_asof).
- `mo_hinh/moc_so_sanh.py` → `mo_hinh/ket_qua/moc_*.json`.
  - Học 70% thời gian đầu, chừa 1 giờ, kiểm phần sau.
  - Mốc giữ nguyên trên toàn bộ 2 ngày: MAE 15/30/60 phút = 5,27 / 7,00 / 8,70 điểm. Đêm < 1,5; ngày ~8; lúc kẹt 10,6.
  - **GBM lần đầu THUA mốc** (tập kiểm 7–11h sáng 30/10): 15 phút 8,41 vs 7,91; 60 phút 12,66 vs 10,83.
    - Lý do: phần học toàn ban đêm (18:45 → 05:45); chưa có r_hom_qua / r_tuan_truoc; 7 cột lịch bị bỏ vì chưa đổi giá trị.
    - **KHÔNG trích số này vào báo cáo.** Chạy lại khi có ≥ 7–14 ngày.
  - scikit-learn HistGradientBoosting; máy chưa có lightgbm/xgboost (pip từng bị chặn — nếu cần thì người dùng tự cài).
- `thu_thap/KEO_S3.bat` giờ chạy: sync → bac_tomtom → bac_su_co → bac_thoi_tiet → vang.

## 30/10/2026 (sau 10:45) — tầng bạc thời tiết, điểm giao hàng, điểm ngập, đặc trưng tĩnh

- `xu_ly/bac_thoi_tiet.py` →
  - `bac/thoi_tiet_gio.parquet` (298.860 dòng). Lưu trữ tới 24/10; giờ sau đó lấy bản dự báo phát hành SAU giờ đó (`du_bao_sau`).
  - `bac/thoi_tiet_du_bao.parquet` (18 giờ phát hành; `truoc_h` −23..47).
  - **Hở 25–28/10** (lưu trữ chưa có, dự báo chưa thu): không ảnh hưởng TomTom (bắt đầu 29/10). Vài ngày nữa chạy lại `tai_thoi_tiet.py` là đầy.
- `xu_ly/bac_zenodo.py` → `bac/zenodo_bai_toan.parquet` (56 bài × 1.001 dòng), `bac/zenodo_diem.parquet`.
  - Kho (Bưu cục Q10) bắt nút cách 10 m.
  - 68% toạ độ khách nằm trong bản đồ (≤ 100 m tới nút): bán kính của họ 10 km, bản đồ mình ~7 km.
- **D8 điểm ngập:**
  - Infographic PC08 (Tiền Phong 06/10/2026) chép ra `thu_thap/chep_tay/ngap_pc08_2026-10-06.csv`: 83 mưa + 39 triều, có README nguồn.
  - `xu_ly/bac_ngap.py` ghép theo tên đường OSM:
    - giao lộ / đoạn giữa hai nút giao / quanh mốc;
    - cả tuyến CHỈ khi dòng ghi đúng "Đường X.";
    - nút giao đường đôi cho phép cách ≤ 60 m.
  - Kết quả: **30 điểm ghép được** (13 mưa, 17 triều) → 2.127 cạnh.
  - Còn lại: 41 tên không có trong bản đồ (ngoài vùng), 17 đường giao ngoài vùng, 16 Bình Dương/Vũng Tàu, 11 có chi tiết mà không định vị được, 6 địa danh, 1 tên chung chung.
  - Lần chạy đầu đánh "cả tuyến" cho mọi dòng có tên đường → gắn nhầm (vd Lê Văn Lương "đoạn qua xã Nhà Bè" thành cả Lê Văn Lương ở Q7). Đã siết.
- `xu_ly/canh_tinh.py` → `bac/canh_tinh.parquet`: thẻ OSM (số làn, giới hạn tốc độ, cầu/hầm), bậc nút, POI trong 300 m + khoảng cách, điểm thời tiết, độ trung gian (300 nguồn). Đang chạy.
- Nguồn đã tìm mà chưa dùng:
  - 186 điểm nguy cơ ùn tắc (Công an TP.HCM, 30/10/2025): danh sách đầy đủ không có trong bài.
  - 34 "rốn ngập" Sở Xây dựng (25/06/2026): đa số ngoài vùng, PC08 mới hơn.

## 30/10/2026 (IAM tạo 10:34, kéo S3 ~10:40) — khóa chỉ-đọc S3, kéo dữ liệu AWS, đo nhiễu hai nguồn

- IAM:
  - Tạo user `thuctap-doc-s3` + policy inline `chi-doc-s3-thu-du-lieu` (0 lỗi IAM).
  - Người dùng tự tạo khóa; Claude mở sẵn cửa sổ `aws configure --profile thuctap-doc`, điền sẵn vùng + json, không chạm vào khóa.
  - Kiểm quyền: `sts` ra đúng user. Liệt kê gốc bucket và liệt kê mọi bucket đều AccessDenied. Chỉ đọc được `dong/`.
- `aws s3 sync` (8 s): 132 zip kẹt xe (21 MB), 132 sự cố, 11 dự báo thời tiết. Không thiếu lượt nào từ 23:57.
- Tầng bạc dựng lại với hai nguồn:
  - 30/10 có 132 khung (131 AWS); toc_do có ở 61% dòng (chỉ AWS từ 04:11);
  - sự cố: 1.485 mã.
- Nhiễu hai nguồn → QĐ-009 (sàn Hampel 15 điểm).
- Giờ cao điểm sáng thứ Sáu 30/10:
  - 7–10h: tỉ lệ TB 66–67%, 11–12% cạnh kẹt (< 40%), TB 21 km/h;
  - đêm: 97–99%, ~30 km/h.
- Người dùng tự xóa user quản trị cũ (khóa chưa từng dùng). Claude kiểm lại: "Users deleted", IAM còn 1 user `thuctap-doc-s3`, profile vẫn chạy. Root đã có MFA.

## 30/10/2026 (01:00–04:20) — tăng tốc ghép, tầng bạc, thêm nguồn

**Đã xong (có số kiểm):**

- `dinh_tuyen/ghep_tomtom.py` viết lại bằng numpy: 19 s → 0,7 s/lần chụp; song song 6 tiến trình ~0,15 s/lần chụp.
  - Kết quả trùng bản cũ: `kiem_tra_ghep_nhanh.py` ĐẠT trên 3 lần chụp (0 cạnh lệch).
  - Chỉ mục mới ghi atomic, có `ma_do_thi`. Bộ thu ở máy dùng bản mới từ lượt 01:02, không lỗi.
- `xu_ly/lich.py` → `du_lieu/bac/lich.parquet` (D14), 2020–2027:
  - âm lịch thuật toán Hồ Ngọc Đức, kiểm 8/8 ngày Tết + 7/7 Giỗ Tổ;
  - ngày nghỉ chính thức 2020–21 và 11/2026–02/2027 (24/11/2026 nghỉ đúng 1 ngày theo đề xuất BNV, chưa thấy quyết định cuối);
  - giai đoạn COVID có cột tin cậy;
  - cờ `di_hoc` theo QĐ 5067/QĐ-UBND năm học 2026–27.
- `thu_thap/tai_thoi_tiet.py`: thời tiết giờ từ **01/01/2020** (59.736 giờ × 5 điểm), phủ cả giai đoạn Kaggle.
- `xu_ly/bac_tomtom.py` → `du_lieu/bac/tomtom_canh/YYYY-MM-DD.parquet`:
  - mỗi khung 5 phút một lần chụp, ưu tiên AWS;
  - cột muc, toc_do (km/h), phu, dong_duong, co, nguon; cờ L4/L7/L8;
  - kèm `khoang_trong.parquet`, `chat_luong_ngay.parquet`.
  - Kết quả: 29/10 có 59 khung, L4 5,9%; 30/10 tới 04:15 có 52 khung, L4 1,6%; 0 khoảng trống.
  - Chỉ 11% cạnh đồ thị có TomTom: hẻm/residential không có, đúng như đã biết.
- `xu_ly/bac_su_co.py` → `su_co_khung/`, `su_co.parquet`: 564 sự cố.
  - 542 kẹt xe: kéo dài TB 37 phút, trễ TB 266 s, ghép cạnh 96%.
  - 22 đóng đường dài ngày (Trường Chinh, Cộng Hòa từ 22/09): ghép 77%.
- `xu_ly/bac_kaggle.py` → `kaggle_toc_do`, `kaggle_los`, `kaggle_canh` (D11).
  - Phát hiện `period` là giờ UTC (xem CAN_NHO).
  - Ghép trên đồ thị cũ: 2.361 đúng cạnh + 1.340 đường đi + 2.960 hình học + 3.366 không ghép được (đa số ngoài vùng).
- **Bộ thu AWS thêm ô `absolute` (km/h)** (QĐ-007):
  - `thu_o_may.py` ĐẠT trước; triển khai 04:09;
  - lượt 04:11 trên AWS: 30+30 ô, 0 lỗi, 199 KB, 11,5 s.
  - Thử bộ đọc tầng bạc trên zip mới: 98,9% cạnh có km/h, tốc độ đường trống suy ra trung vị 30 km/h.
- `thu_thap/KEO_S3.bat`: kéo S3 về rồi dựng tầng bạc. Cần profile `thuctap-doc` chỉ-đọc, người dùng tự tạo khóa (cách làm ở CAN_NHO).
- `thu_thap/tai_osm.py`:
  - tải theo ô 4×4, mỗi ô lưu ngay vào `ban_do/o_tam/`, chạy lại thì tải tiếp;
  - thêm `python tai_osm.py poi` (trường, chợ, bệnh viện, TTTM, trạm buýt).

**05:01–05:05 — xong phần bản đồ mới (QĐ-006):**

- OSM vùng ô TomTom tải xong: 16/16 ô, 59 phút vì Overpass quá tải. 204.684 nút, 58.414 đường, 1.123 luật cấm rẽ → `osm_vung_tomtom.json` (28,5 MB).
- Đồ thị mới: 170.259 nút, 350.839 cạnh, 8.937 km (cũ: 122.543 / 252.455 / 5.968 km); 94 luật cấm + 11 luật "chỉ được". `ma_do_thi` = be3e6a760eb6.
  - `kiem_tra_tuan1.py`: 90/90 tuyến, 0 lỗi luật, TB 71 ms/tuyến.
  - `kiem_tra_ghep_nhanh.py`: ĐẠT.
  - Ghép TomTom: **95,8% mẫu** (cũ 80%), 33.229 cạnh có dữ liệu mỗi lần chụp (cũ 28.251). Bộ thu ở máy tự dùng đồ thị mới từ lượt 05:02.
- Tầng bạc dựng lại toàn bộ theo đồ thị mới:
  - TomTom: 29/10 có 59 khung, 30/10 tới 05:00 có 61 khung, 0 khoảng trống;
  - sự cố: 568, ghép kẹt xe 97%;
  - Kaggle: 2.557 đúng cạnh + 1.425 đường đi + 3.204 hình học; 75,8% báo cáo tốc độ, 69,1% nhãn LOS nằm trên đoạn ghép được.
- POI (D16): `osm_poi_vung_tomtom.json`, 4.608 điểm (2.099 trạm buýt, 686 trường, 136 chợ, 112 bệnh viện, 121 ĐH/CĐ, 44 TTTM…).

**Còn dở:** (kéo S3 đã xong lúc 10:40, xem mục trên)

- Đặt lại sàn Hampel bằng nhiễu hai nguồn khi đã kéo được S3 (QĐ-008).

## 30/10/2026 — soát tiền AWS, xóa bản sao lưu RDS cũ

- Hóa đơn 10/2026: 0,05 USD là RDS Backup Storage (0,559 GB-tháng) ở us-east-1, được tín dụng Free Tier trừ hết nên thực trả 0,00 USD. Glue, KMS, S3 đều 0 USD.
- Nguồn: bản sao lưu thủ công `testdtb-snapshot`:
  - MySQL 8.0.42, 634 MiB;
  - lấy từ CSDL thử `testdtb` (tạo 26/10/2025, chụp 28/10/2025, CSDL gốc đã xóa từ trước);
  - không liên quan thực tập hay đồ án.
- Đã kiểm: không còn bản sao lưu tự động hay bản giữ lại ở us-east-1; vùng ap-southeast-1 không có bản sao lưu RDS. Trang EC2 Snapshots không mở được trong tiện ích Chrome, nhưng hóa đơn không có dòng EC2/EBS.
- Người dùng TỰ bấm xóa (Claude không xóa dữ liệu vĩnh viễn thay người dùng). Claude kiểm lại: "Successfully deleted snapshot testdtb-snapshot", Manual snapshots (0).
- Email Budgets `email của người dùng`:
  - lúc đầu **Pending**: thư xác minh nằm trong Spam của Gmail nên link bị khóa;
  - người dùng bấm "Not spam" rồi "Verify email";
  - Claude kiểm lại: **Verified**, 3 cảnh báo đang bật.

## 30/10/2026 (00:05) — bộ thu trên AWS CHẠY THẬT

- Người dùng tự dán TOMTOM_KEY vào biến môi trường Lambda; Claude bấm Save giúp (không nhập khóa).
- Gọi thử Lambda trên AWS: 30/30 ô, 0 lỗi, 100 KB, 23 sự cố, 7,5 s.
- EventBridge Scheduler `thu-du-lieu-5-phut`:
  - `rate(5 minutes)`, cửa sổ linh hoạt Off, không retry, không DLQ, trạng thái Enabled (tạo 00:00:53);
  - role tự tạo `Amazon_EventBridge_Scheduler_LAMBDA_1d17b91213`.
- Log group `/aws/lambda/thu-du-lieu-giao-thong`: giữ 2 tuần.
- Kiểm S3: lượt hẹn giờ đầu 00:01 → `dong/tomtom_o/2026-10-30/0001.zip` (88,1 KB); đủ 3 tiền tố tomtom_o / tomtom_su_co / thoi_tiet_du_bao.
- Hai bộ thu (máy + AWS) chạy song song. Hạn mức TomTom đủ: 17.280 ô + 576 lượt sự cố/ngày.
- Việc tiếp:
  - (1) script kéo dữ liệu S3 về máy — cần người dùng tạo user IAM chỉ-đọc + access key, tự cấu hình `aws configure`;
  - (2) so 2–3 ngày giữa hai bộ thu rồi tắt bộ thu ở máy;
  - (3) xử lý tầng bạc theo `KE_HOACH_DU_LIEU.md`.

## 29/10/2026 (23:30) — tạo tài nguyên AWS (người dùng duyệt "làm đi")

Thao tác bằng Claude in Chrome. Vùng ap-southeast-1 (Singapore).

- S3 `<S3_BUCKET>`: chặn công khai, ACL tắt, SSE-S3, không versioning.
- Lambda `thu-du-lieu-giao-thong`:
  - Python 3.13, arm64, 256 MB, timeout 60 s, không VPC, không Function URL.
  - Code = `dist/thu_lambda.zip`.
  - Async: retry 0, tuổi sự kiện tối đa 5 phút.
  - Biến môi trường: BUCKET, TIEN_TO=dong.
- IAM role `thu-du-lieu-giao-thong-role-g5skf5c0`: log cơ bản (AWS tự tạo) + inline policy `chi-ghi-s3-thu-du-lieu` (chỉ s3:PutObject vào `<bucket>/dong/*`; IAM báo 0 lỗi).
- AWS Budgets `thuctap-ngan-sach-thang`: 2 USD/tháng, báo email khi thực tế 85% / 100% và dự báo 100%.
  - Email người dùng cho: email của người dùng. Phải bấm link xác minh trong email (quy định mới từ 30/09/2026).
  - Budgets chỉ theo dõi + email là miễn phí.
  - Tài khoản còn 2 budget cũ (75 và 25 USD).
- CHƯA làm:
  - người dùng tự dán TOMTOM_KEY;
  - gọi thử Lambda;
  - EventBridge Scheduler 5 phút;
  - đặt log giữ 14 ngày (log group tạo ở lần gọi đầu).

## 29/10/2026 (23:00) — kiểm tra bộ thu + chuẩn bị bộ thu trên AWS

- Bộ thu ở máy: 48 lượt liên tục 19:07–22:57, không khoảng trống, 0 lỗi; tác vụ đang chạy lúc 23:02.
- Người dùng nhắc lại nguyên tắc: lõi dữ liệu + khai phá + ML/DL trước, UI sau; dữ liệu mới nhất ưu tiên; ghi hết vào note → `KE_HOACH_DU_LIEU.md` mục 0 + bộ nhớ dài hạn.
- Bộ thu AWS `he_thong/aws/thu_lambda/`:
  - Chỉ lưu bản gốc lên S3; chỉ thư viện chuẩn + boto3.
  - Chạy song song 5 luồng: 30 ô trong 3,9 s.
  - Bản gốc một lượt ~104 KB (zip pbf 100 KB + sự cố gzip 4 KB).
  - TomTom trả nén brotli nếu client nhận → Lambda xin gzip.
  - `thu_o_may.py` (S3 giả): ĐẠT — 30/30 ô, 3.638 đoạn, 26 sự cố, thời tiết ok, 5,6 s.
  - Gói 3,6 KB, không chứa key. Phương án + chi phí trong README (~0,2–0,3 USD/tháng).
- Chờ người dùng duyệt danh sách tài nguyên AWS + email nhận cảnh báo Budgets. Người dùng phải tự dán TOMTOM_KEY vào biến môi trường Lambda.

## 29/10/2026 (khuya) — tải dữ liệu mở + kế hoạch dữ liệu

- Khóa Kaggle có trong `.env`. Tải D11 bằng `thu_thap/tai_kaggle.py` (REST API, không cần gói kaggle): 5 bảng, 8,4 MB nén.
- Tìm rộng (GitHub, Zenodo, Figshare, Mendeley, Kaggle, báo chí):
  - D13 Zenodo HCM_1000 V2: tải bằng `thu_thap/tai_tep.py`, MD5 khớp, 802 tệp.
  - D8 điểm ngập: 122 điểm (CSGT, 10/2026) nằm trong 2 ảnh infographic của Tuổi Trẻ → chép tay tuần 4.
  - Bỏ qua: PathFinding_HCM (repo đã gỡ, dùng lại D11); bài báo "HCMC-Traffic Extension" (dữ liệu = D11); Grab-Posisi (Singapore/Jakarta); HealthyAir (không khí); XMap (thương mại).
- Khảo sát D11:
  - 90.938 báo cáo, 07/2020–04/2021, không trùng phong tỏa 2021.
  - Bất thường: 7h có 31.576 báo cáo; tốc độ tới 200 km/h; tháng lệch.
  - 2.425 đoạn khớp đúng cạnh theo mã nút OSM.
- Viết `note/KE_HOACH_DU_LIEU.md` (3 tầng đồng/bạc/vàng, chuẩn hóa, cờ L1–L8, 4 cách bù thiếu, khai phá M1–M9, đặc trưng, chia theo thời gian).

## 29/10/2026 (tối muộn) — tìm dữ liệu có sẵn để kết hợp

- Người dùng lo không kịp. Đánh giá thật: đang VƯỢT kế hoạch (tuần 1–3 gần xong ngay tuần 0).
- Tìm trên mạng:
  - D11: Kaggle "Traffic Flow data in Ho Chi Minh City" — CC0, ĐH Bách Khoa TP.HCM, 38,5 MB, LOS theo 30 phút, cập nhật 05/2021 → chờ người dùng tải.
  - D12: TomTom Traffic Index TP.HCM 2025 để đối chiếu.
  - Cổng dữ liệu mở data.hochiminhcity.gov.vn: chưa thấy bộ điểm ngập công bố.
  - XMap: dữ liệu tốc độ Việt Nam thương mại, có mẫu thử nhưng phải đăng ký → bỏ qua.

## 29/10/2026 (19:10) — hẹn giờ chạy + ghép TomTom vào đồ thị (tuần 3 làm sớm)

- Người dùng đã bấm `CAI_HEN_GIO.bat`. Tác vụ `\ThucTapTotNghiep\ThuDuLieuGiaoThong` tự chạy 19:02 (kết quả 0), 5 phút/lần.
- Phát hiện: mã đoạn theo băm hình học KHÔNG ổn định. TomTom cắt đoạn theo chỗ mức kẹt đổi, nên 28% đoạn có hình học mới sau 5 phút → bỏ cách lưu `chup/` + `doan.parquet` (chỉ còn vài lượt 18:57–19:07 ở định dạng cũ).
- `dinh_tuyen/ghep_tomtom.py`:
  - lấy mẫu 10 m dọc đoạn TomTom → cạnh đồ thị gần nhất trong 15 m, lệch hướng ≤ 35° ("full" nhận cả hai chiều);
  - bảng cạnh cố định `du_lieu/do_thi/canh.parquet`.
- `dinh_tuyen/kiem_tra_ghep.py` trên một lượt chụp thật:
  - ghép 10 giây;
  - 22,4% mẫu TomTom nằm NGOÀI khu vực bản đồ (ô TomTom rộng hơn);
  - **trong khu vực ghép được 96,1%** (mọi loại đường TomTom ≥ 90%);
  - % chiều dài cạnh có dữ liệu: trunk 95%, primary 85%, secondary 86%, tertiary 50%, residential/hẻm gần 0 (TomTom không có dữ liệu ở đường nhỏ).
  - Hình `dinh_tuyen/ket_qua/tuan3_ket_xe.png`: 19:05 khu trung tâm đỏ (kẹt), hợp lý.
- Bộ thu lưu mới:
  - `tomtom/tho/` (bản thô có hình học) + `tomtom/canh/` (theo cạnh cố định), zstd mức 19;
  - ~250 KB/lượt ≈ 70 MB/ngày ≈ 6,3 GB/3 tháng; một lượt ~31 giây.
- Còn của tuần 3: kiểm tay 30 đoạn ghép ngẫu nhiên; ghép sự cố vào cạnh.

## 29/10/2026 (khuya) — bỏ camera, dựng bộ thu + khung dự án

- Người dùng chốt: bỏ camera, thêm sự cố TomTom (QĐ-004).
- Bộ thu hoàn chỉnh (QĐ-005):
  - `thu_thap/thu_dinh_ky.py` gọi `thu_tomtom.py` (luu_chup, lay_su_co/luu_su_co) và `du_bao_thoi_tiet.py`.
  - Chạy tay lúc 18:57: 4.339 đoạn (đã gộp đoạn trùng), 186 sự cố (169 kẹt xe, 17 đóng đường), 240 dòng dự báo.
  - Sự cố có tên đường tiếng Việt, độ trễ, chiều dài. Ví dụ: Công Trường Mê Linh → Lý Chính Thắng 2,4 km, trễ 28 phút.
  - Tham số `language=vi-VN` bị TomTom từ chối → dùng en-GB (mô tả tiếng Anh, tên đường vẫn tiếng Việt).
- Tạo tác vụ hẹn giờ Windows bị trình phân quyền chặn ("Unauthorized Persistence") → viết `thu_thap/CAI_HEN_GIO.bat` để người dùng tự bấm đúp.
- Khung dự án: `README.md`, `requirements.txt`, git cục bộ (nhánh main, chưa commit, chưa remote), `.githooks/` chặn bí mật (đã thử: chặn được tệp chứa key).
- Kế hoạch: tuần 3 đổi thành ghép dữ liệu TomTom vào đồ thị (map matching); câu hỏi 3 đổi thành "sự cố + thời tiết giúp bao nhiêu".

## 29/10/2026 (đêm, tiếp) — TomTom chạy được

- Người dùng có key TomTom (gói Evaluation miễn phí, có Traffic API). Key nằm trong `.env`, không in ra.
- Lệnh `pip install mapbox-vector-tile` bị trình phân quyền chặn ("Untrusted Code Integration") → tự viết `thu_thap/mvt.py` (đọc MVT bằng Python thuần, không gói ngoài).
- `thu_thap/thu_tomtom.py thu-thu`, chụp lúc 18:46 (cao điểm chiều):
  - 30 ô ở mức phóng 14, 0 lỗi, 19,6 giây.
  - **4.866 đoạn có dữ liệu, tổng 1.605 km đường**, gồm cả đường nội khu nhỏ.
  - Mức kẹt: 879 đoạn kẹt (<0,4), 2.776 đông (0,4–0,75), 1.211 thông.
  - Thuộc tính TomTom trả về: road_type, traffic_level (0..1 = tốc độ hiện tại / tốc độ đường trống), traffic_road_coverage (one_side/full), road_closure.
  - Kiểm chứng km/h: Điện Biên Phủ 31/41 km/h, CMT8 31/41, Nguyễn Thị Minh Khai 12/30 km/h; độ tin cậy 0,98–0,998.
- Kết luận: TomTom đủ làm nguồn kẹt xe chính. Camera thành phần bổ trợ, không bắt buộc.
- Tiếp theo: lệnh `chup` lưu Parquet + hẹn giờ 5 phút/lần (chờ người dùng đồng ý tạo tác vụ Windows).

## 29/10/2026 (đêm) — bắt đầu tuần 1: đồ thị xe máy + tìm đường

- `dinh_tuyen/do_thi.py`: đồ thị xe máy từ OSM, dựng trong 4 giây.
  - 122.543 nút, 252.455 cạnh có hướng, 36.707 đường. 97% số nút nằm trong thành phần liên thông mạnh lớn nhất.
  - Áp luật: một chiều, cấm xe máy, bỏ cao tốc, 83 luật cấm rẽ + 6 luật "chỉ được đi". 794 luật cấm rẽ ghi "trừ xe máy" → không áp. 50 luật cấm theo giờ lưu riêng để tuần 7 áp. 45 luật có "via" là cả con đường thì chưa xử lý.
- `dinh_tuyen/tim_duong.py`: A\* với trạng thái (nút, đường đang đi) để áp luật cấm rẽ; không quay đầu giữa đường.
- `dinh_tuyen/kiem_tra_tuan1.py` trên 10 địa điểm × 90 cặp:
  - Tìm được 90/90 cặp, **0 lỗi luật**.
  - Trung bình 79 ms/tuyến, chậm nhất 271 ms.
  - Luật cấm rẽ không đổi tuyến nào trong 90 cặp: phần lớn luật trong khu vực có "trừ xe máy".
- **Số liệu cho phần "vấn đề" của báo cáo:** 85/90 cặp, đường ngắn nhất khi bỏ luật phải đi NGƯỢC CHIỀU ít nhất một đoạn. Đi đúng luật dài hơn trung bình 5,5%, nhiều nhất 25,1%.
- Hình `dinh_tuyen/ket_qua/tuan1_tuyen.png` (nền = mạng đường từ đồ thị). Bản đồ HTML `tuan1_ban_do.html` không có ảnh nền trong khung xem trước của Claude (máy chủ ảnh OSM từ chối), tuyến vẫn vẽ đúng.
- Còn lại của tuần 1: đề cương 3–5 trang.

## 29/10/2026 (tối)

- Người dùng: làm tại nhà, 3 tháng, một máy, không đi thực địa (QĐ-002). Phát hiện tín dụng AWS đã hết hạn 20/10/2026.
- Kiểm máy: đủ sức (GTX 1650 + CUDA, 16 GB RAM). Ổ C còn ~44 GB, D ~33 GB.
- Đã tải:
  - `du_lieu/thoi_tiet/` — 5 điểm × 33.408 giờ (01/2023 → 23/10/2026).
  - `du_lieu/ban_do/osm_trung_tam.json` — 20,7 MB: 41.828 đường, 144.567 nút, 992 luật cấm rẽ, 4.825 đường một chiều, 375 đường cấm xe máy.
- Viết `note/KE_HOACH.md` (13 tuần), đã sửa theo QĐ-002.
- Camera: đọc điều khoản cổng; người dùng báo đã gọi xin được chấp nhận. Xem tay được cách cổng phát ảnh. Bước gọi thẳng API nội bộ bị trình phân quyền chặn, dừng lại chờ người dùng quyết (xem `CAN_NHO.md`).
- Còn dở: dựng đồ thị xe máy từ OSM (tuần 1); TomTom (chờ khóa API); camera (chờ cách truy cập).

## 29/10/2026 (tiếp)

- Người dùng trình bày ý tưởng gộp + tên đề tài dự kiến (ghi ở `Y_TUONG.md`, Nguồn 2).
- Đã kiểm chứng: cổng camera giao thông TP.HCM, chính sách AWS Free Tier mới.
- Đã góp ý (phạm vi, dữ liệu, cách đánh giá, lý do hybrid). Chờ người dùng trả lời 3 câu hỏi còn mở rồi mới chốt QĐ cho đề tài.

## 29/10/2026

- Tạo `thuctaptotnghiep/` và sổ `note/` (README, CAN_NHO, QUYET_DINH, NHAT_KY, Y_TUONG).
- Chuyển toàn bộ đồ án chuyên ngành vào `doanchuyennganh/` (QĐ-001). Đã sửa các chỗ trỏ đường dẫn cũ: hook chặn bí mật của 3 repo git, `.claude/launch.json`, lối tắt "Royal – Điều hành máy chủ" trên Desktop.
- Còn dở: người dùng sẽ trình bày ý tưởng đề tài (AWS + dữ liệu thật), đã gửi kèm một đoạn chat với ChatGPT để đọc.

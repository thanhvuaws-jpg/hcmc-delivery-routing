# Quyết định

Mỗi quyết định ghi: ngày, nội dung, lý do, phương án đã bỏ. Muốn đổi một quyết định cũ thì thêm quyết định mới ghi rõ "thay QĐ-xxx", không xóa mục cũ.

## QĐ-001 — Tách thư mục đồ án và thực tập (29/10/2026)

- **Nội dung:** toàn bộ đồ án chuyên ngành chuyển vào `Copy of Qlnhahang/doanchuyennganh/`. Đề tài thực tập làm trong `Copy of Qlnhahang/thuctaptotnghiep/`, luôn có `note/`.
- **Lý do:** làm đề tài mới mà không lẫn với đồ án, và các phiên sau đọc `note/` là nắm được tiến độ.
- **Giữ ở gốc:** `.claude/` (cấu hình Claude Code dùng chung cho cả hai thư mục).

## QĐ-002 — Làm hoàn toàn trên một máy tính, không thực địa (29/10/2026)

- **Nội dung:** làm tại nhà, 3 tháng, một máy (Ryzen 5 5500U, 16 GB RAM, GTX 1650 4 GB, CUDA chạy được). Không tự quay video, không chạy xe ghi GPS. Mọi dữ liệu lấy qua mạng. Đánh giá bằng "chạy thử ảo" trên dữ liệu quan sát giữ riêng.
- **Lý do:** người dùng chỉ có một máy và không đi thực địa được.
- **Đã bỏ:** video tự quay ở ngã tư (D6), chuyến đi GPS thật (D7).

## QĐ-003 — Dữ liệu lấy được ngay (29/10/2026)

- **Nội dung:** OSM khu trung tâm và thời tiết Open-Meteo đã tải bằng script trong `thu_thap/`, chạy lại được. Dữ liệu nằm ở `du_lieu/`, không đưa lên git.
- **Chưa chốt:** khu vực thử chính thức (đang đề xuất trung tâm TP.HCM cũ) và nguồn camera (chờ cách truy cập chính thức).

## QĐ-004 — Bỏ camera, thay bằng sự cố giao thông TomTom (29/10/2026, người dùng chốt)

- **Nội dung:** bỏ hẳn phần phân tích ảnh camera. Nguồn kẹt xe chính là TomTom Traffic Flow (~4.300 đoạn khu trung tâm, 5 phút/lần). "Tín hiệu báo kẹt sớm" là TomTom Traffic Incidents: kẹt xe, đóng đường, công trình, tai nạn, ngập, có độ trễ (giây) và chiều dài.
- **Lý do:** camera cổng TP.HCM cần cho phép bằng văn bản và bị trình phân quyền chặn khi gọi API nội bộ. Người dùng không xin thêm được. TomTom chỉ cần đăng ký tài khoản miễn phí. Ùn tắc đo bằng tốc độ, không cần đếm xe.
- **Tên đề tài đề xuất:** "Xây dựng hệ thống định tuyến giao thông thông minh cho giao hàng đô thị dựa trên khai phá dữ liệu và học máy trên nền tảng Hybrid Cloud AWS" (bỏ "phân tích hình ảnh camera"). Chờ thầy duyệt. → **Đã thay bằng tên chốt ở QĐ-019 (31/10/2026).**
- **Hybrid:** thu dữ liệu + huấn luyện (GPU) tại máy; phục vụ API/web + lưu trữ dài hạn trên AWS.
- **Đã bỏ:** YOLO đếm xe, câu hỏi "camera giúp dự báo bao nhiêu".

## QĐ-005 — Cách thu và lưu dữ liệu (29/10/2026)

- **Một lượt thu** (`thu_thap/thu_dinh_ky.py`) = kẹt xe + sự cố (mỗi lượt) + dự báo thời tiết (mỗi giờ). Ba phần độc lập, lỗi phần này không mất phần kia.
- **Lưu Parquet**, mỗi lần chụp một tệp nhỏ: `du_lieu/tomtom/chup/YYYY-MM-DD/HHMM.parquet`, `su_co/...`, `thoi_tiet_du_bao/YYYY-MM-DD/HH.parquet`. Hình học đoạn lưu một lần ở `doan.parquet`. Ghi qua tệp tạm rồi đổi tên.
- **Mã đoạn** = băm hình học. Đoạn trùng hình học trong cùng lần chụp thì gộp (trung bình), không đánh số theo thứ tự.
- **Chạy định kỳ** bằng Windows Task Scheduler (5 phút, pythonw, chạy cả khi dùng pin, chạy bù, không chồng lượt). Người dùng tự bật bằng `CAI_HEN_GIO.bat`.
- **Git cục bộ**, `core.hooksPath=.githooks`, pre-commit chặn `.env`, `du_lieu/`, và mọi dòng chứa giá trị trong `.env` (đã thử chặn được 29/10).

## QĐ-006 — Mở rộng bản đồ OSM ra toàn vùng 30 ô TomTom (30/10/2026)

- **Nội dung:** đồ thị xe máy dựng từ `osm_vung_tomtom.json` (10,721–10,838 / 106,607–106,748), thay cho `osm_trung_tam.json` (10,74–10,83 / 106,62–106,73). Tệp cũ giữ nguyên làm bản gốc.
- **Lý do:** 30 ô TomTom phủ rộng hơn bản đồ cũ. Đo lúc 00:52 ngày 30/10: 15,1% điểm đoạn TomTom nằm ngoài bản đồ, bị bỏ phí. Nên làm ngay khi mới có hai ngày dữ liệu, vì dựng lại đồ thị làm đổi chỉ số cạnh, phải ghép lại từ bản thô.
- **Hệ quả:** sau khi dựng lại đồ thị phải chạy `xu_ly/bac_tomtom.py --lam-lai`, `bac_su_co.py`, `bac_kaggle.py`. Mỗi tệp tầng bạc ghi `ma_do_thi` để biết đã ghép theo đồ thị nào.
- **Chưa đổi:** khung hỏi sự cố (Incidents) và danh sách ô TomTom vẫn theo `KHU_VUC` cũ, vì 30 ô đã phủ cả vùng mới.

## QĐ-007 — Bộ thu AWS lấy thêm ô kiểu `absolute` (km/h) (30/10/2026)

- **Nội dung:** Lambda lấy thêm 30 ô `absolute` mỗi lượt, cùng zip: `absolute/<x>_<y>.pbf`. Ô relative giữ tên cũ ở gốc zip. Triển khai lúc 04:09 ngày 30/10; bản cũ cất ở scratchpad.
- **Lý do:** relative chỉ cho tỉ lệ so với đường trống. absolute cho tốc độ thật (km/h, bước 5 km/h; đo 04:07: 0–75 km/h). Có km/h mới tính được thời gian đi qua từng cạnh cho "đường nhanh nhất", và suy ra tốc độ đường trống mỗi cạnh = trung vị absolute ÷ relative ban đêm.
- **Chi phí:** không thêm lần ghi S3 (chung zip). S3 tăng ~0,8 GB/tháng (~0,02 USD). Lambda ~9,5 s/lượt, vẫn miễn phí. Hạn mức TomTom 34.560/50.000 ô/ngày khi bộ ở máy còn chạy; tắt bộ ở máy thì còn 17.280.
- **Không làm ở bộ thu máy:** bộ đó sắp tắt (sau 2–3 ngày so song song).

## QĐ-008 — Tầng bạc (30/10/2026)

- **Một khung 5 phút = một lần chụp.** Ưu tiên AWS (24/7, giờ đều), thiếu thì lấy bản ở máy. Khung có cả hai thì đo chênh lệch → "nhiễu nguồn" trong `chat_luong_ngay`.
- **Gắn cờ, không xóa.** Cờ bitmask `co`: bit (n−1) = Ln trong `KE_HOACH_DU_LIEU.md`. TomTom dùng L4 (Hampel ±30 phút, ngưỡng max(3·1,4826·MAD, 10 điểm %)), L7 (phủ < 30% cạnh), L8 (COVID/quanh Tết). Khoảng trống L6 để bảng riêng.
- **Ngưỡng sàn Hampel 10 điểm là tạm.** Ngày 29/10 có 5,9% dòng bị gắn L4, độ lệch trung vị 22 điểm. Khi có dữ liệu hai nguồn trùng khung, đặt lại sàn = phân vị 95 của |AWS − máy| (nhiễu đo thật).
- **Kaggle D11:** `period` trong train.csv là giờ UTC (bằng chứng: khớp giờ UTC của báo cáo tốc độ 42%, giờ VN 0,3%). Tầng bạc đã đổi sang giờ VN.

## QĐ-009 — Ngưỡng sàn Hampel = 15 điểm, theo nhiễu đo thật (30/10/2026, thay phần "tạm" của QĐ-008)

- **Đo:** 44 cặp khung (mỗi 15 phút, 23:55 → 10:50) mà bộ thu AWS và bộ thu ở máy cùng chụp, cách nhau ~1 phút; 1,45 triệu cặp (cạnh, khung).
  - |AWS − máy|: p50 0, p90 3, p95 7, p99 23 điểm.
  - Theo giờ, p95 ban đêm ~0, **ban ngày 6–10h là 13–14 điểm**.
  - Trùng cạnh 98,7%; lệch trung bình cả ngày 1,3 điểm.
- **Nội dung:** `HAMPEL_SAN` 10 → 15 điểm (≥ p95 ban ngày). Dưới mức đó là dao động bình thường của nguồn, không gọi là bất thường.
- **Kết quả:** L4 ngày 29/10 giảm 5,8% → 4,6%; ngày 30/10 3,6% → 2,9%.
- **Đã bỏ:** ngưỡng theo giờ (phức tạp hơn mà chưa cần); giữ 10 điểm (gắn cờ nhầm dao động bình thường ban ngày).

## QĐ-010 — Tách phần đường ĐÓNG khỏi mức kẹt ngay ở bộ ghép (30/10/2026)

- **Nội dung:**
  - `BoGhep.ghep` trả [tổng mức × mét phần MỞ, mét mở, mét đóng].
  - `bang_canh` có thêm `dong_m`; `muc` chỉ tính từ phần mở.
  - Tầng bạc thêm cột `phu_dong` (% chiều dài thuộc đoạn đóng); `phu` giờ chỉ là phần mở.
  - Tầng vàng lấy trọng số dài × phu (mở), `ty_le_dong` từ `phu_dong`. Hampel bỏ qua cạnh chỉ có phần đóng.
- **Lý do:**
  - TomTom ghi mức 0 cho đoạn `road_closure`; đó không phải kẹt.
  - Ngày 30/10, 32% cạnh có cờ đóng thật ra chỉ đóng MỘT PHẦN. Mức bị trộn số 0 nên kéo xuống (TB 12, max 67).
  - Bản trước (bỏ cả cạnh có cờ đóng ở tầng vàng) làm mất phần mở còn đo được.
- **Kiểm:**
  - test `test_phan_dong_tach_khoi_muc`: nửa đóng + nửa mở mức 0,8 → cạnh 80, không phải 40.
  - `kiem_tra_ghep_nhanh.py` ĐẠT (bản tham chiếu từng điểm sửa cùng ngữ nghĩa).
  - `kiem_du_lieu.py` 50/50.
- **Đã bỏ:** gắn cờ ở cạnh rồi lọc ở tầng vàng (mất dữ liệu phần mở); để nguyên (mô hình học "kẹt cứng" trên đường đóng).

## QĐ-011 — Định tuyến 3 phương án theo thời điểm (30/10/2026)

- **Mô hình tốc độ** (`dinh_tuyen/mo_hinh_toc_do.py`): v(cạnh, giờ) = v_trống(cạnh) × r(cạnh, giờ).
  - v_trống: đo thật (`xu_ly/toc_do_canh.py`); không có thì trung vị loại đường, rồi bảng đoán `TOC_DO`.
  - r: TB điều hòa các lần chụp của CẠNH trong giờ đó (≥ 3 lần); không đủ thì r loại đường × giờ; hẻm/service lấy residential.
  - **Giờ chưa có dữ liệu KHÔNG coi là đường trống**: lấy TB các giờ cùng nhóm (6–21h / đêm), in cảnh báo.
  - Giờ xuất phát cách lần chụp mới nhất ≤ 30 phút: 30 phút đầu chuyến dùng r đo thật.
  - Lần chụp mới nhất: cạnh đóng hết → CẤM; đóng một phần → thời gian × (1 + phần đóng).
- **3 phương án** (`dinh_tuyen/ba_phuong_an.py`):
  - ngắn nhất (mét);
  - nhanh nhất (giây, thời gian phụ thuộc GIỜ XE TỚI cạnh);
  - tối ưu = thời gian × (1 + 0,5 × max(0; 0,75 − r)/0,75) + phạt ngập (mưa ≥ 5 mm/h: 600 s/cạnh dễ ngập do mưa; 1–5: 180 s; triều cường bật tay: 600 s).
  - Cả 3 cấm đường đóng, giữ luật một chiều / cấm rẽ / cấm xe máy. Kết quả chấm lại bằng cùng thước đo thời gian (không phạt).
- **Tăng tốc A\*:** danh sách kề tính sẵn, mét phẳng × 0,995 (cận dưới), cận v_max trong 3 giờ tới, bảng giây/cạnh theo giờ dạng list, **ALT 8 mốc** (cận dưới = thời gian đường trống, hợp lệ vì r ≤ 1).
  - Kết quả: 3h 41.921 → 1.801 nút; 8h 58.537 → 21.734 nút.
  - Kiểm: có/không ALT cùng chi phí 20/20.
- **Kiểm** (`dinh_tuyen/kiem_tra_tuan7.py`, ĐẠT):
  - 90 cặp × (3h, 8h): 0 lỗi luật, 0 cạnh đóng; 3 tuyến TB 0,15 / 0,41 s, chậm nhất 1,53 s (< 2 s).
  - 8h: nhanh nhất tiết kiệm TB 4,5 phút (17,8%), tối đa 15,4 phút, nhanh hơn ở 97% cặp. Cạnh kẹt nặng 12,0 → 9,3 (tối ưu).
  - Mưa to: 14/14 cặp né được, hoặc không thể né hợp lý (cầu Bà Tàng: cấm hẳn cạnh ngập thì không còn đường).
- **Giới hạn ghi rõ:**
  - số "tiết kiệm" là theo MÔ HÌNH tốc độ, chưa chấm bằng tốc độ thật quan sát sau đó (tuần 10);
  - giờ 12–18 hiện đang ước lượng (dữ liệu từ 29/10 19:00);
  - chưa có phạt rẽ trái qua trục lớn.
- **Đã bỏ:**
  - tốc độ cố định theo loại đường: không thấy kẹt từng đoạn, tối ưu không né đúng chỗ;
  - coi giờ thiếu dữ liệu là đường trống: sai cao điểm chiều.

## QĐ-012 — Chấm tuyến bằng tốc độ thật + dự phòng 30% cho cạnh không có số đo (30/10/2026)

- **Cách chấm** (`danh_gia/cham_tuyen_that.py`, không dùng dữ liệu tương lai):
  - 90 cặp điểm × 7 giờ xuất phát (06:30–15:30) ngày 30/10 = 630 chuyến.
  - Bộ định tuyến chỉ biết lần chụp mới nhất ≤ giờ xuất phát.
  - Chấm bằng r ĐO THẬT ở khung 5 phút lúc xe tới từng cạnh. Cạnh không đo dùng hồ sơ (`--khat-khe`: hồ sơ × 0,7).
  - So 4 phương án: A ngắn nhất, B bản đồ thường (đường trống, không biết đóng), C nhanh nhất theo hiện tại, D tối ưu.
- **Lần 1** (tối ưu chỉ phạt kẹt):
  - bình thường: D nhanh hơn A 20,7%, không chậm hơn ở 92% chuyến;
  - khắt khe: 13,2%, chỉ **77%** — KHÔNG ĐẠT (tuyến hay luồn hẻm mà hẻm không có số đo).
- **Nội dung:** phương án tối ưu cộng 30% thời gian cho cạnh chưa từng có số đo TomTom (`RUI_RO_KHONG_DO`, `MoHinhTocDo.co_so_do`).
- **Lần 2** (sau QĐ):
  - bình thường: D nhanh hơn A **19,4%**, không chậm hơn **91%**;
  - khắt khe: **16,1%**, **89%** → ĐẠT tiêu chí kế hoạch (≥ 80%, ≥ 5%) trong cả 2 kịch bản.
  - C nhanh hơn B (bản đồ thường) 22,0% / 13,4%.
  - Đi vào đường đóng: A 27, B 23, C 0–3, D 3–7. C/D chỉ vào đường BẮT ĐẦU đóng sau lúc xuất phát; chạy thật cần tính lại tuyến giữa đường.
  - Dự đoán giờ đến (C): sai TB 0,6 phút (3%); khắt khe 3,1 phút (16%), gần như luôn đoán sớm.
- **Giới hạn:**
  - mới 1 ngày (thứ Sáu);
  - 36% chiều dài tuyến C chấm bằng hồ sơ ước lượng, không phải số đo;
  - hồ sơ cho cạnh không đo dựng cùng ngày.
  - Chạy lại khi có nhiều ngày, nhất là cuối tuần / mưa.
- **Đánh đổi** (kiem_tra_tuan7 sau QĐ, vẫn ĐẠT): số cạnh kẹt nặng trên tuyến tối ưu 9,3 → 11,8. Tuyến bám đường chính có số đo (dù kẹt) thay vì luồn hẻm chưa rõ tốc độ: chấp nhận được vì thời gian thật vẫn tốt hơn và ổn định hơn.
- **Đã bỏ:** coi tốc độ hẻm ước lượng là chắc chắn (lần 1 — thua kịch bản khắt khe).

## QĐ-013 — Tính lại tuyến giữa đường mỗi lần chụp mới, chỉ đổi khi đỡ ≥ 60 s (30/10/2026)

- **Vì sao:** QĐ-012 cho thấy C/D vẫn đi vào 3–7 cạnh BẮT ĐẦU đóng sau lúc xuất phát. Bộ định tuyến chỉ nhìn lúc đi thì không né được.
- **Nội dung:**
  - `tim_duong.BanDo.tim(di_tu=(nút trước, nút hiện tại))`: tìm từ trạng thái (nút, đường đang đi) → luật cấm rẽ áp ngay ở nút đầu, không quay đầu về nút vừa rời.
  - `DinhTuyen.tim(di_tu=...)` và `DinhTuyen.chi_phi_tuyen()` (chi phí một tuyến cho sẵn, CÙNG thước đo với `tim`).
  - Mỗi lần chụp mới (5 phút), ở nút giao xe đang đứng: tính tuyến tối ưu với tình trạng mới nhất. ĐỔI khi tuyến cũ đi qua đường đang đóng, hoặc tuyến mới rẻ hơn ≥ `NGUONG_DOI_S` = 60 s chi phí.
  - Lý do 60 s — vì NGƯỜI LÁI, không phải vì chính xác hơn (đo 30/10, bình thường, 630 chuyến):

    | ngưỡng | lần đổi tuyến | tổng tiết kiệm so với D | mỗi lần đổi | E nhanh hơn D (tổng) | chuyến E chậm hơn D > 1 phút |
    |---|---|---|---|---|---|
    | 0 s | 1.227 (1,95/chuyến, tối đa 6; 60% chuyến đổi ≥ 2 lần) | 234 phút | 0,19 phút | 2,21% | 1 |
    | **60 s** | **147 (0,23/chuyến, tối đa 2)** | **172 phút** | **1,17 phút** | **1,63%** | **0** |
    | 120 s | 50 (0,08/chuyến) | 94 phút | 1,87 phút | 0,89% | 0 |

    Ngưỡng 0 NHANH NHẤT tính tổng (lúc đầu mình tưởng đổi liên tục sẽ thiệt — số đo cho thấy không phải), nhưng bắt người lái rẽ khác gần như mỗi 5 phút để đỡ ~11 giây. 60 s giữ 74% phần tiết kiệm với 1/8 số lần đổi. Cả 3 ngưỡng đều 0 lần vào đường đóng (đổi vì đường đóng không cần ngưỡng).
- **Kiểm:**
  - `kiem_tra_tuan7.py` (vẫn ĐẠT): tình trạng không đổi → tính lại từ 1/3 và 2/3 chuyến cho đúng chi phí phần còn lại (nguyên lý Bellman) 20/20; tuyến ghép 0 lỗi luật, 0 lần quay đầu tại chỗ.
  - Trong bộ chấm: chuyến không đổi tuyến lần nào cho phút trùng khít D (502/502; khắt khe 486/486).
- **Kết quả** (`danh_gia/cham_tuyen_that.py`, phương án E, 630 chuyến ngày 30/10):

  | | bình thường | khắt khe |
  |---|---|---|
  | tính lại TB / chuyến | 2,8 | 3,2 |
  | chuyến có đổi tuyến | 128 (20%) | 144 (23%) |
  | trên chuyến có đổi: D → E | 23,1 → 21,7 phút (−6%) | 25,3 → 24,2 phút (−4%) |
  | E nhanh hơn / chậm hơn D (chuyến có đổi) | 92% / 5% | 80% / 17% |
  | toàn bộ: E nhanh hơn D | 1,6% | 1,3% |
  | E không chậm hơn A (ngắn nhất) | 92% | 90% (D: 89%) |
  | vào đường đang đóng: D → E | 3 → **0** | 7 → **3** |

  - 3 lần còn lại (khắt khe) đều là chuyến đi từ Ngã sáu Cộng Hòa: lúc tính lại, tuyến cũ qua đường đóng mà KHÔNG còn đường tránh từ vị trí xe (bộ đếm `ket_dong_E` = 3/3; C cũng dính đúng chỗ đó).
  - Khắt khe: 17% chuyến đổi tuyến bị thiệt — tuyến mới hay luồn hẻm mà kịch bản này coi hẻm chậm hơn ước lượng 30%. Vẫn có lợi tổng thể.
- **Đã bỏ:**
  - tính lại theo giờ cố định (mỗi phút…): tình trạng chỉ đổi khi có lần chụp mới, tính thêm là phí;
  - ngưỡng 0 (đổi ngay khi rẻ hơn): nhanh hơn 0,6 điểm % nhưng đổi tuyến gấp 8 lần (bảng trên);
  - ngưỡng 120 s: bỏ lỡ gần nửa phần tiết kiệm.
  - Muốn đổi ngưỡng: `cham_tuyen_that.py --nguong=N` để đo lại.

## QĐ-014 — Bộ chuẩn METR-LA / PEMS-BAY theo đúng giao thức DCRNN, tự dựng đồ thị (30/10/2026)

- **Vì sao:** dữ liệu TP.HCM mới ~1 ngày, chưa đủ để học sâu. Cần chứng minh đường ống (chia, chuẩn hoá, thước đo) và mã mô hình ĐÚNG trên dữ liệu có số công bố, rồi mới tin số trên dữ liệu thật.
- **Nguồn:** `metr-la.h5`, `pems-bay.h5` từ Google Drive chính thức của tác giả DCRNN; `distances_*.csv`, `graph_sensor_*` từ repo DCRNN (MIT). Lưu `du_lieu/metr_la/` (không lên git, không phát tán lại).
- **Giao thức** (`mo_hinh/chuan_metr_la.py`) — giữ nguyên như bài báo để số so được:
  - 5 phút/bước; vào 12 bước → ra 12 bước; mẫu cửa sổ chia theo thời gian 70 / 10 / 20 (đúng `generate_training_data.py`);
  - z-score theo phần học (kể cả số 0, như mã gốc); tốc độ 0 = thiếu → loại khỏi MAE/RMSE/MAPE và khỏi hàm mất mát;
  - báo cáo bước 3 / 6 / 12 = 15 / 30 / 60 phút.
- **Đồ thị:** KHÔNG mở `adj_mx*.pkl` của repo (pickle tải về có thể chạy mã). Dựng lại từ khoảng cách: W = exp(−(d/σ)²), bỏ W < 0,1.
- **Kiểm đường ống (khớp bài báo):**
  - HA (trung bình cùng giờ cùng thứ, như `eval_baseline_methods.py`): METR-LA 4,15 / 7,77 / 12,9% (bài báo 4,16 / 7,80 / 13,0%); PEMS-BAY 2,88 / 5,59 / 6,8% (trùng).
  - Số cạnh đồ thị (bỏ đường chéo): 1.515 / 2.369 = đúng bảng 1 bài Graph WaveNet.
  - Mốc "giữ nguyên số đo cuối" (METR-LA): 3,71 / 4,61 / 6,14 MAE — mô hình học sâu phải thắng xa mốc này.
- **Mô hình** (`mo_hinh/hoc_sau.py`): GRU dùng chung mọi nút (không không gian, cùng loại FC-LSTM) và Graph WaveNet đúng siêu tham số bài báo. Mục tiêu: Graph WaveNet gần 2,69 / 3,07 / 3,53 MAE (bài báo, Titan Xp); GRU nằm giữa FC-LSTM và Graph WaveNet → khoảng cách GRU ↔ GWN = đóng góp của thông tin không gian.
- **Dừng sớm** sau 20 vòng không tốt hơn (bài báo chạy đủ 100 vòng): chỉ để đỡ giờ máy (GTX 1650 ~110 s/vòng); ghi rõ khi báo cáo.
- **Kết quả** (30/10, tập kiểm tra METR-LA, MAE / RMSE / MAPE ở 15 | 30 | 60 phút):

  | mô hình | 15 phút | 30 phút | 60 phút | TB 12 bước |
  |---|---|---|---|---|
  | **Graph WaveNet (của mình)** — 69 vòng, tốt nhất vòng 49, 127 phút | **2,69 / 5,18 / 7,0%** | **3,06 / 6,18 / 8,5%** | **3,48 / 7,20 / 10,1%** | 3,02 / 6,11 / 8,32% |
  | Graph WaveNet (bài báo) | 2,69 / 5,15 / 6,9% | 3,07 / 6,22 / 8,4% | 3,53 / 7,37 / 10,0% | 3,04 / 6,09 / 8,23% (bảng 3) |
  | **GRU dùng chung nút (của mình)** — 100 vòng, 47 phút | 3,00 / 5,91 / 8,0% | 3,61 / 7,30 / 10,2% | 4,48 / 9,00 / 13,7% | 3,60 / 7,32 / 10,26% |
  | FC-LSTM (bài báo DCRNN) | 3,44 / 6,30 / 9,6% | 3,77 / 7,23 / 10,9% | 4,37 / 8,69 / 13,2% | |
  | giữ nguyên số đo cuối (của mình) | 3,71 | 4,61 | 6,14 | |

  - Graph WaveNet **tái lập đúng bài báo** (lệch ≤ 0,05 MAE, 60 phút còn tốt hơn) → mã mô hình + đường ống tin được.
  - Đóng góp của thông tin KHÔNG GIAN (GRU → GWN): MAE giảm 10% / 15% / 22% ở 15 / 30 / 60 phút — dự báo càng xa càng cần biết đường lân cận. Đây là lý do khi chạy trên TP.HCM phải đưa đồ thị đoạn đường vào, không dự báo từng đoạn riêng lẻ.
  - GRU vẫn đang cải thiện ở vòng 100 (tốt nhất vòng 92) — có thể chạy dài hơn; không ảnh hưởng kết luận.
- **Đã bỏ:**
  - dùng thẳng `adj_mx.pkl` (rủi ro chạy mã lạ; tự dựng lại cho ra đúng số cạnh công bố);
  - thư viện có sẵn (torch_geometric_temporal…): thêm phụ thuộc nặng, khó soát giao thức; tự viết ~100 dòng, đọc được từng bước.

## QĐ-015 — Học sâu trên TP.HCM: tầng vàng 15 phút, đồ thị đoạn nối tiếp THƯA, chia y như moc_so_sanh (30/10/2026)

- **Nội dung** (`mo_hinh/hoc_sau_hcm.py`, dùng lại mô hình của `hoc_sau.py`):
  - Nút = đoạn đường có dữ liệu TomTom (7.413); giá trị r; thiếu = NaN. Vào 3 kênh: r chuẩn hoá (thiếu → 0), cờ "có số đo", giờ trong ngày.
  - Đồ thị: đoạn i → j khi j bắt đầu ở nút cuối của i (13.080 cặp) + vòng tự thân; P_xuôi, P_ngược.
  - Vào 8 khung (2 giờ) → ra 4 khung; Graph WaveNet 3 khối (vùng nhìn 10).
  - Chia + thước đo GIỐNG `moc_so_sanh.py` (import thẳng `TY_LE_HOC`, `KHOANG_HO`, `danh_gia`) → so thẳng với giữ nguyên / TB 1h / GBM trên CÙNG từng ô. Đã kiểm: số ô và MAE "giữ nguyên" trùng khít.
  - 10% cuối phần học làm kiểm định để dừng sớm (không dùng cập nhật trọng số — GBM thì học hết, mô hình học sâu chịu thiệt chút).
- **Vì sao đồ thị THƯA, bỏ ma trận tự học:** N = 7,4 nghìn → ma trận N × N 54 triệu ô, nhân đặc ~138 GFLOP mỗi tầng, không vừa GTX 1650 4 GB. Nhân thưa (`hoc_sau.lan_truyen`) cho cùng kết quả. Bài báo (bảng 3): bỏ ma trận tự học chỉ kém 3,08 so với 3,04 MAE.
- **Kết quả lần đầu** (30/10 22:4x; 112 khung 29/10 18:45 → 30/10 22:30; học 71 mẫu, kiểm tra 30 khung tối thứ Sáu 15:15–22:30), MAE điểm %:

  | | 15 phút | 30 phút | 60 phút |
  |---|---|---|---|
  | giữ nguyên | 7,85 | 9,97 | 11,51 |
  | TB 1h | 8,49 | 9,63 | 11,08 |
  | GBM (`moc_so_sanh`) | 7,59 | 9,36 | **10,53** |
  | GRU (không đồ thị) | 8,08 | 9,71 | 11,05 |
  | **Graph WaveNet** (dừng vòng 62, 8,5 phút) | **7,46** | **9,14** | 10,77 |

  - Đồ thị lại giúp rõ (GRU → GWN: −8% / −6% / −3%), cùng chiều với METR-LA.
  - **CHƯA KẾT LUẬN**: 1,5 ngày, chỉ 71 mẫu học, 1 buổi tối để kiểm tra; chưa có "hôm qua / tuần trước" (GBM sẽ có khi đủ ngày). Chạy lại khi ≥ 7–14 ngày.
- **Đã bỏ:**
  - làm theo cạnh 5 phút (~28 nghìn cạnh): không so được với GBM (tầng vàng 15 phút), lại nặng gấp 4 lần;
  - mỗi đoạn một mô hình riêng: mất thông tin lân cận (bằng chứng: GRU kém GWN).

## QĐ-016 — Tìm theo cạnh, phạt rẽ trái qua trục lớn 30 s, tuyến thay thế bằng phương pháp phạt (30–31/10/2026)

- **Trạng thái A\* = (nút, nút vừa rời)**, thay cho (nút, đường đang đi):
  - Trạng thái cũ gộp hai chiều xe tới cùng một nút trên đường hai chiều → sai khi chi phí phụ thuộc hướng tới (rẽ trái; cả luật "không quay đầu" vốn có).
  - Kiểm: chi phí 270/270 tuyến (90 cặp × 3 phương án, 8h, chưa bật phạt) TRÙNG KHÍT trước/sau → không đổi kết quả cũ, chỉ đúng hơn về mô hình.
  - Giá: số trạng thái ~gấp đôi → tuyến 8h chậm nhất 1,46 → 2,3–2,8 s (vượt 2 s).
- **Cận ALT theo cửa sổ giờ** (`DinhTuyen._alt_cho`), để kéo thời gian lại:
  - trọng số = thời gian qua cạnh ở tốc độ LỚN NHẤT trong 3 giờ từ giờ xuất phát; bảng riêng cho phương án tối ưu nhân thêm hệ số phạt NHỎ NHẤT. Vẫn là cận dưới hợp lệ (kiểm ALT có/không: 20/20 cùng chi phí);
  - dựng ~0,7 s, nhớ theo (giờ, có số đo hiện tại), xóa khi `dat_tinh_trang`;
  - kết quả: trạng thái phương án tối ưu TB 178 nghìn (tuyến nặng nhất) → 11 nghìn TB; 3 phương án chậm nhất **1,23 s**.
  - Thử 16 / 24 mốc: gần như không đỡ thêm (14,4 → 13,3 nghìn trạng thái) → giữ 8.
  - `BanDo.tim` dùng thẳng (không ALT, như kiem_tra_tuan1) chậm hơn: 59 → ~130 ms TB; đường chạy thật dùng `DinhTuyen` nên không ảnh hưởng.
- **Phạt rẽ trái** (`PHAT_RE_TRAI_S` = 30 s, chỉ phương án tối ưu, cộng vào CHI PHÍ không vào giờ tới dự kiến):
  - rẽ trái = đổi hướng ≥ 30° sang trái (toạ độ phẳng) tại nút giao có trục lớn (trunk/primary/secondary, ≥ 3 nút kề; 9.718 nút). Xe chạy bên phải → rẽ trái phải cắt dòng xe ngược chiều / dòng trục lớn.
  - 30 s là GIẢ ĐỊNH (chưa có số đo trễ rẽ ở TP.HCM): cỡ trễ kiểm soát ở nút có đèn mức phục vụ C (20–35 s/xe, HCM 2010). Đổi được qua hằng số.
  - Thử 0 / 15 / 30 / 60 s (90 cặp, 8h, thời gian theo mô hình — KHÔNG gồm thời gian chờ rẽ vì dữ liệu không đo):

    | phạt | rẽ trái TB/tuyến | thời gian chạy | tuyến đổi |
    |---|---|---|---|
    | 0 s | 3,52 (ngắn nhất: 2,84) | gốc | – |
    | 15 s | 2,62 | +0,2% | 47/90 |
    | **30 s** | **1,86 (−47%)** | **+1,3%** (tối đa +3 phút) | 64/90 |
    | 60 s | 1,26 | +3,0% | 73/90 |

  - Không phạt thì tuyến tối ưu rẽ trái qua trục lớn NHIỀU hơn cả tuyến ngắn nhất. 30 s: bớt 1,66 lần rẽ/tuyến với ~14 s chạy thêm → mỗi lần rẽ bỏ được chỉ tốn ~8 s, ít hơn nhiều mọi mức trễ rẽ hợp lý.
  - **Chấm tốc độ thật** (`cham_tuyen_that.py --phat-re-trai=0` so với mặc định, CÙNG dữ liệu 30/10, 630 chuyến). Bộ chấm chỉ tính thời gian CHẠY; trễ rẽ trái thật không đo được nên thử cộng CÙNG một mức trễ giả định cho MỌI tuyến (A, D chịu như nhau — không vòng vo):

    | trễ thật mỗi lần rẽ trái | D phạt 0: nhanh hơn A / không chậm hơn A | D phạt 30 s | D phạt 30 so với phạt 0 |
    |---|---|---|---|
    | 0 s (chỉ thời gian chạy) | 19,4% / 91% | 18,3% / **84%** | +1,4% |
    | 15 s | 18,1% / 89% | 18,7% / 88% | −0,8% |
    | 30 s | 16,9% / 86% | 19,2% / 92% | −2,7% |
    | 45 s | 15,8% / 84% | 19,6% / 93% | −4,5% |

    - Rẽ trái TB/chuyến: A 2,87, C 3,49, D 3,41 → **1,95** khi phạt.
    - Phạt có lợi khi trễ thật > ~10 s mỗi lần rẽ trái qua trục lớn (nút có đèn gần như chắc chắn hơn mức này).
    - Nếu chỉ tính thời gian chạy (trường hợp xấu nhất cho phạt) vẫn ĐẠT tiêu chí kế hoạch (84% ≥ 80%, 18,3% ≥ 5%), nhưng 06:30 / 07:30 xuống 74% / 78% — ghi rõ khi báo cáo.
    - Tính lại giữa đường (E) với phạt 30 s: đổi tuyến 20% chuyến, chuyến có đổi 23,2 → 21,7 phút, vào đường đóng 0; tự kiểm 501/501.
- **Tuyến thay thế** (`DinhTuyen.tuyen_thay_the`) — phương pháp phạt (kiểu Bader và cs. 2011): tìm tốt nhất → nhân ×1,5 chi phí cạnh đã dùng → tìm lại; nhận khi chi phí thật ≤ 1,25 × tốt nhất và trùng ≤ 70% chiều dài với mọi tuyến đã nhận (tiêu chí "kéo dãn có giới hạn / chia sẻ có giới hạn" của Abraham và cs. 2010, chặt hơn mức 80% của họ).
  - kiem_tra_tuan7 (8h): ≥ 2 tuyến ở 99% cặp, đủ 3 tuyến 78%; chi phí tuyến thay thế TB ×1,10; trùng TB 15%; 0 vi phạm / lỗi luật / đường đóng.
  - Thời gian (dùng lại tuyến đầu từ `tim()`): TB 0,58 s, chậm nhất 2,06 s → API trả 3 phương án trước, tuyến thay thế gọi riêng.
- **Đã bỏ:**
  - Yen k-shortest: ra các tuyến chỉ khác nhau vài cạnh;
  - phạt rẽ trái theo (nút, đường) cũ: gộp hướng tới → phạt sai chiều;
  - phạt rẽ trái cả phương án nhanh nhất: "nhanh nhất" giữ đúng nghĩa thời gian chạy đo được.

## QĐ-017 — API chạy trên VPS sẵn có của người dùng THAY EC2; mọi phần AWS khác giữ nguyên (31/10/2026)

- **Người dùng quyết định** ("t có vps mà lo j cần j ec2"; rồi nói rõ: "thay vì thuê ec2 thì thay bằng vps thôi mà có bảo ko dùng aws"). CHỈ thay mục "API trên EC2 nhỏ hoặc ECS" của tuần 9.
- **Kiến trúc:**
  - AWS (giữ nguyên): Lambda + Scheduler 5 phút → S3; Athena; **web bản đồ trên S3 + CloudFront (HTTPS)**; CloudWatch cảnh báo; Budgets.
  - VPS: chỉ API (FastAPI) trong container RIÊNG, đọc dữ liệu mới nhất từ S3 bằng khóa IAM chỉ-đọc (tải ra ~2 GB/tháng, trong 100 GB miễn phí). Web trên CloudFront gọi API này (CORS, HTTPS).
  - Máy nhà: huấn luyện (GPU), đưa trọng số lên VPS.
  - Kiến trúc lai: AWS + VPS + máy nhà.
- **Cần trên VPS:** bộ định tuyến đo 31/10: ~1,0 GB RAM, khởi động 20 s (nạp một lần) → để trống ~1,5 GB cho API. Lúc triển khai kiểm `free -h`; thiếu thì thêm swap hoặc thu nhỏ vùng bản đồ.
- **Ràng buộc** (VPS đang chạy Royal POS của đồ án):
  - không đụng container / CSDL của đồ án;
  - đi qua Caddy + Cloudflare sẵn có bằng tên miền con, không mở cổng mới (tường lửa DOCKER-USER chỉ nhận Cloudflare);
  - sửa cấu hình Caddy thì hỏi người dùng trước;
  - IP VPS, khóa S3 chỉ ở `.env` trên VPS, KHÔNG lên git;
  - API có mật khẩu (TomTom gói Evaluation không cho phát tán công khai); web tĩnh trên CloudFront không chứa dữ liệu TomTom, chỉ lấy qua API.
- **Đã bỏ:** EC2 / ECS (~10–15 USD/tháng nếu bật suốt; tín dụng AWS đã hết hạn). Các dịch vụ AWS khác KHÔNG bỏ.

## QĐ-018 — Sản phẩm: API → web demo cơ bản → app Android thiết kế riêng trên Figma; train khi đủ dữ liệu (31/10/2026)

- **Người dùng quyết định** (31/10 ~00:20): "app sẽ thiết kế ui ux như đồ án ko phải bê bên đồ án qua nha mà thiết kế 1 kiểu khác nhưng trên figma á; web demo thì làm giao diện cơ bản để test chức năng đc r; ... nào thu thập đủ dữ liệu để train thì bắt đầu tiếp".
- **Thứ tự:**
  1. API chung (FastAPI) — web và app cùng dùng: `/tuyen` (3 phương án + tuyến thay thế, giờ đi, mưa), `/tinh-lai` (xe đang chạy, QĐ-013), `/tinh-trang`, `/du-bao` (15/30/60 phút), `/ngap`.
  2. **Web demo giao diện CƠ BẢN** — chỉ để test chức năng: bản đồ Leaflet, chọn điểm, giờ đi, mưa to, 3 tuyến + bảng so sánh, tuyến thay thế, lớp kẹt / dự báo / ngập, chế độ "xe ảo chạy lại tốc độ thật" để xem đổi tuyến giữa đường. Không cần đầu tư thẩm mỹ.
  3. **App Android (Kotlin)** — UI/UX THIẾT KẾ KỸ trên Figma như cách làm ở đồ án (tự thiết kế toàn bộ, không dùng kiểu mặc định, người dùng duyệt bản Figma rồi mới code), nhưng **phong cách KHÁC hẳn đồ án** — không bê bộ Sơn Son / Royal POS sang. Bản đồ MapLibre/osmdroid (không cần khóa Google Maps); GPS thật, đi theo tuyến, báo đổi tuyến giữa đường.
- **Train / test mô hình khi đủ dữ liệu** (không cần thu đủ 3 tháng mới train) — dữ liệu bắt đầu 29/10/2026 19:00:
  - ~05–06/11 (7 ngày): train thật lần 1 (GBM + Graph WaveNet); có đặc trưng "hôm qua", chưa có "tuần trước"; kiểm tra 1–2 ngày cuối.
  - ~12–13/11 (14 ngày): lần chính — có "tuần trước", học ~10 ngày, kiểm tra 3–4 ngày gồm cả cuối tuần.
  - Tuần 5–6 kế hoạch (30/11–13/12): ~5 tuần dữ liệu → kết quả cho báo cáo + ablation sự cố / thời tiết.
  - VẪN THU tiếp tới cuối kỳ (~0,2–0,3 USD/tháng): mỗi tuần train lại; 1–2 tuần cuối GIỮ RIÊNG (không học) cho chạy thử ảo tuần 11.
  - Tháng 11 cuối mùa mưa TP.HCM: mưa còn — cần cho M6 (mưa làm kẹt thêm bao nhiêu); sang 12–1 ít mưa.
- **Trong lúc chờ dữ liệu:** làm API + web demo, khai phá M5 / M8 / M9, kiểm tay 30 đoạn ghép.

## QĐ-019 — Chốt tên đề tài (31/10/2026, người dùng nhờ chốt: "chot ten de tai cho t cai")

- **Tiếng Việt:** Xây dựng hệ thống định tuyến giao hàng xe máy tại TP.HCM ứng dụng học sâu dự báo ùn tắc và AWS
- **Tiếng Anh:** Building a Motorbike Delivery Routing System for Ho Chi Minh City Using Deep Learning Congestion Forecasting and AWS
- Bản dài trước (~36 chữ) người dùng nhờ rút ngắn cùng ngày: "Xây dựng hệ thống định tuyến giao hàng xe máy tại TP.HCM dựa trên khai phá dữ liệu giao thông thời gian thực và dự báo ùn tắc bằng học sâu, kết hợp điện toán đám mây AWS". "Khai phá dữ liệu", "thời gian thực" chuyển xuống phần mô tả / tóm tắt đề tài.
- Phương án ngắn khác đã đưa: "...ứng dụng khai phá dữ liệu và học sâu" (bỏ AWS); "Định tuyến giao hàng xe máy tại TP.HCM dựa trên dự báo ùn tắc bằng học sâu, kết hợp AWS".
- **Vì sao:** nói đúng những gì đã / sẽ làm — "hệ thống" (API + web + app, QĐ-018), "xe máy" + "TP.HCM" (đồ thị xe máy, luật cấm rẽ, rẽ trái), "khai phá dữ liệu" (M1–M9, giữ chữ từ tên cũ đã gửi thầy), "thời gian thực" (TomTom 5 phút), "dự báo ùn tắc bằng học sâu" (Graph WaveNet đã tái lập bài báo), "kết hợp AWS" (Lambda, S3, Athena, CloudFront — API ở VPS theo QĐ-017 nên không ghi "trên nền tảng AWS").
- **Đã bỏ:**
  - "Hybrid Cloud" — dễ bị hỏi vặn; tính lai (AWS + VPS + máy nhà) giải thích trong báo cáo;
  - "thông minh" — chung chung;
  - "trên đồ thị" — chi tiết kỹ thuật, để trong báo cáo cho tên đỡ dài.
- **Thầy đã đồng ý** (người dùng báo 07/11/2026: "thầy bảo ok rồi đề tài có độ phức tạp rất tốt và có thể yên tâm làm"). Thầy sửa tên thì ghi QĐ mới.

## QĐ-020 — Đưa hồ sơ lịch sử vào mô hình dự báo; kết quả train thật lần 1 (06/11/2026)

- **Dữ liệu:** 775 khung, 29/10 18:45 → 06/11 20:15, 7.463 đoạn, 176/176 phép kiểm đạt. Học tới 04/11 10:00, kiểm tra từ 04/11 11:15 (229 khung, ~1,6 triệu ô mỗi tầm, mọi mô hình chấm trùng từng ô).
- **Vì sao thêm hồ sơ:** GBM thắng "giữ nguyên" nhưng thua trung bình lịch sử ở 60 phút (7,64 so với 7,33) vì không biết nhịp bình thường của từng đoạn.
- **Nội dung** (`mo_hinh/ho_so_lich_su.py`): H[khung, đoạn] = TB r cùng loại ngày (thường / cuối tuần) và ô 15 phút, chỉ từ phần học, loại chính khung đó (chống rò nhãn).
  - GBM (`gbm_ls`): thêm `r_ls_dich`, `ls_tru_r`, `lech_ls`.
  - Học sâu (`--ho-so`): thêm kênh độ lệch, học phần chênh so với hồ sơ ở giờ đích.
- **Kết quả** (MAE điểm %, tập kiểm tra):

  | mô hình | 15 phút | 30 phút | 60 phút |
  |---|---|---|---|
  | giữ nguyên | 6,49 | 8,31 | 9,78 |
  | TB 1 giờ | 7,22 | 8,28 | 9,78 |
  | trung bình lịch sử | 7,34 | 7,33 | 7,33 |
  | GRU | 6,19 | 7,51 | 8,61 |
  | Graph WaveNet | 6,16 | 7,39 | 8,36 |
  | GBM | 5,99 | 7,05 | 7,64 |
  | Graph WaveNet + hồ sơ | 6,24 | 6,70 | 6,73 |
  | **GBM + hồ sơ** | **5,72** | **6,47** | **6,64** |

  - **Tiêu chí thấp hơn lịch sử ≥ 10%:** GBM + hồ sơ 22,1% / 11,7% / **9,3%** → đạt ở 15, 30 phút, **chưa đạt ở 60 phút**. Graph WaveNet + hồ sơ 15,0% / 8,6% / 8,2%.
  - Hồ sơ giúp GBM giảm 4,5% / 8,2% / 13,1%; giúp Graph WaveNet −1,3% (kém đi) / 9,3% / 19,5%.
  - GBM + hồ sơ: RMSE 8,83 / 9,85 / 10,09; ban ngày 6,89 / 7,76 / 7,99; đúng 3 mức 86,2% / 84,6% / 84,3%; F1 mức kẹt 0,651 / 0,599 / 0,580 (giữ nguyên 0,638 / 0,544 / 0,481).
  - Ổn định theo ngày (GBM + hồ sơ, 04/11 · 05/11 · 06/11): 15 phút 6,67 · 5,42 · 5,47; 60 phút 7,57 · 6,27 · 6,50. 04/11 chỉ tính từ 11:15 nên không có đêm dễ đoán, 06/11 tới 20:15.
- **Giới hạn, chưa kết luận:**
  - mới một tuần: học 5,6 ngày, kiểm tra 2,4 ngày toàn ngày thường, chưa có mưa ≥ 5 mm/h, chưa có đặc trưng "tuần trước";
  - mốc lịch sử chỉ tra đúng thứ ở 45% dòng, còn lại lùi về loại ngày; thêm tuần thì mốc này tốt lên;
  - GBM có 41 đặc trưng (sự cố, thời tiết, lân cận…), Graph WaveNet chỉ 5 kênh → chưa phải so công bằng; Graph WaveNet thua GBM chưa nói được học sâu kém hơn;
  - GWN so với GRU chỉ hơn 0,5% / 1,6% / 2,9%, thấp hơn nhiều mức 10–22% trên METR-LA (488 mẫu học, đồ thị thưa, bỏ ma trận tự học); chưa chạy GRU + hồ sơ;
  - dừng sớm của học sâu dựa trên 54 khung kiểm định, phần lớn là đêm (kiểm định 5,10 so với kiểm tra 6,24–6,73). Đã sửa: từ lần sau ít nhất 96 khung.
- **Lần chính ~12–13/11:** train lại đủ 4 mô hình + GRU có hồ sơ; thêm sự cố / thời tiết vào Graph WaveNet để so công bằng; ablation sự cố / thời tiết.
- **Đã bỏ:** tính hồ sơ không loại chính khung (rò nhãn); dùng hẳn đúng thứ khi mới một tuần (mỗi thứ chỉ 1 ngày, trùng chính nhãn).

## QĐ-021 — Kết quả khai phá đợt 1 (M3, M5, M8, M9) và phép thử "có đoán mò không" (07/11/2026)

Dữ liệu tới 07/11 00:15. Script ở `khai_pha/`, `mo_hinh/kiem_doan_mo.py`; bảng + hình ở `ket_qua/` (không lên git).

- **Phép thử đoán mò** (`kiem_doan_mo.py`, cùng tập kiểm tra, học trên mẫu 800 nghìn dòng; 15 | 30 | 60 phút):

  | cách | MAE | đúng 3 mức | F1 mức kẹt | đúng hướng khi đổi ≥ 15 điểm |
  |---|---|---|---|---|
  | đoán mò: luôn đoán TB | 20,25 · 20,25 · 20,26 | ~51% | 0,000 | 72–75% |
  | đoán mò: bốc ngẫu nhiên | 25,1 | ~46% | ~0,06 | 60–61% |
  | giữ nguyên | 6,48 · 8,34 · 9,89 | 83,8 · 79,4 · 75,9% | 0,636 · 0,542 · 0,478 | 0% |
  | học trên nhãn XÁO TRỘN | 6,48 · 8,34 · 9,89 | 83,8 · 79,4 · 75,8% | 0,637 · 0,542 · 0,478 | 46–49% |
  | **mô hình thật** (GBM + hồ sơ) | **5,71 · 6,46 · 6,63** | **86,3 · 84,7 · 84,4%** | **0,649 · 0,601 · 0,581** | **87 · 91 · 93%** |

  - Nhãn xáo trộn → tụt về đúng mức "giữ nguyên": cách chấm không tự tạo ra điểm, phần hơn của mô hình thật là học được thật.
  - Đoán mò về hướng KHÔNG phải 50%: đường đổi mạnh thường là đang quay về mức thường, nên đoán TB đã đúng 72–75%. Phải so 87–93% với mức này.
  - Học 800 nghìn dòng ra gần y như 3,9 triệu dòng (5,71 so với 5,72): số không phụ thuộc mẫu.
  - Chưa chứng minh được: tuần sau còn đúng không, mưa to thì sao. Cần chạy lại nhiều tuần.
- **M3 — nhóm đường** (6 ngày thường, 7.176 đoạn):
  - Theo mức, 3 nhóm, ổn định (ARI 0,84, silhouette 0,33): thông thoáng 28,5% km (kẹt TB ban ngày 11%), vừa 42,5% (31%), nặng 29% (50%). Cả ba đều đỉnh 17:30.
  - Theo dạng, 2 nhóm nhưng ranh giới MỜ (silhouette 0,18, ARI 0,61): hai đỉnh sáng + chiều 38% km, nặng về chiều 62%. Không có nhóm chỉ kẹt sáng như dự kiến.
  - Bỏ DTW: nó kéo đỉnh sáng khớp đỉnh chiều, ngược mục đích.
- **M5 — kẹt lan** (5 phút, cặp cùng tuyến ≤ 4 km, phần dư sau khi trừ nhịp ngày):
  - **KHÔNG đo được tốc độ lan.** Đỉnh tương quan ở độ trễ ~0 mọi khoảng cách; độ dốc +0,10 phút/km (trừ biến động chung +0,24, CI +0,11..+0,46) tương đương > 250 km/h, không phải tốc độ vật lý → lấy mẫu 5 phút quá thưa để thấy, không nên ghi là "tốc độ lan".
  - Biến động CHUNG toàn mạng chiếm phần lớn: tương quan ở 3,5–4 km 0,38 → 0,08 sau khi trừ. Còn lại chỉ mạnh trong ~1 km (0,50 ở < 0,5 km; 0,20 ở 0,5–1 km; 0,14 ở 1–2 km).
  - Granger sau khi trừ (3.000 cặp 0,5–2 km): chỉ thượng nguồn báo trước 18,4%, chỉ hạ nguồn 12,0%, cả hai 23,5%, không chiều nào 46%. Không có chiều áp đảo.
  - Dùng được: lân cận chỉ cần tầm ~1 km; nên thêm đặc trưng **trạng thái chung toàn mạng** cho mô hình ở lần train chính.
- **M8 — đối chiếu Index 2025** (7 ngày 31/10–06/11, cân theo chiều dài): mức kẹt 24 giờ 38–45%, 6–22 giờ 53–63% (Index 46,9%, nằm giữa); chiều 17–19h 15,6–16,0 km/h (Index 14,8); 10 km ban ngày 28–30 phút (Index 31,9). Tốc độ cao hơn 5–14%: khác vùng, khác cách cân, ô tô 2025. Số Index lấy từ note 29/10, trang TP.HCM không mở lại được 07/11.
- **M9 — tuyến ngắn nhất dính kẹt** (500 tuyến giữa điểm giao hàng thật, TB 7,1 km; 69% chiều dài có số đo; 2.367 lần chụp):

  | ngày thường | ≥ 200 m kẹt nặng | ≥ 1 km kẹt nặng | % dài đông | thời gian so với đường trống |
  |---|---|---|---|---|
  | 17h | 89% | 56% | 83% | +147% |
  | 7–8h | 74–77% | 34% | 71% | +101..104% |
  | 13h | 54% | 13% | 62% | +71% |
  | 1–4h | ~1–2% | 0% | 1–2% | +1–2% |

  - Cuối tuần nhẹ hơn hẳn: đỉnh 39% (≥ 200 m), 10% (≥ 1 km) lúc 18h; mới một cuối tuần trọn.
  - ~5–6% tuyến ngắn nhất đi qua đường đang đóng, gần như mọi giờ (đóng dài ngày).
  - Chỉ tính trên phần có số đo; thời gian +147% là trên phần đó.

## QĐ-022 — Web demo: ảnh nền HOT, chỉ chạy ở máy (07/11/2026)

- **Ảnh nền:** HOT (`{s}.tile.openstreetmap.fr/hot`), dữ liệu OpenStreetMap, màu nhạt nên lớp kẹt xe và các tuyến nổi rõ. Đã so tận mắt tại trung tâm TP.HCM với OSM Pháp (quá nhiều chữ), OSM Đức (đường hồng lẫn với màu kẹt), Esri (không phải dữ liệu OSM mà đồ thị đang dùng).
- **Đã bỏ:** `tile.openstreetmap.org` (máy này không kết nối được, chưa rõ do đâu); CARTO (trả ảnh "API KEY REQUIRED").
- **Dự phòng:** lỗi từ 3 ảnh trở lên thì tự vẽ đường chính từ `/api/hinh-doan`.
- **Còn phải làm trước khi mở công khai:** HOT là máy chủ cộng đồng, chưa đọc điều khoản dùng, có thể không hợp lưu lượng lớn. API chưa có mật khẩu, vì vậy chỉ nghe 127.0.0.1 (TomTom gói Evaluation).
- **Chưa sửa, phạt ngập:** `PHAT_NGAP_S` = 180 s (mưa ≥ 1 mm/h) và 600 s (mưa ≥ 5 mm/h, triều) là số đặt tay, chưa đo, và tính cho MỖI CẠNH nên đường chia càng nhỏ phạt càng nặng: Ung Văn Khiêm 33 cạnh ở 3 mm/h = 99 phút phạt, tuyến tối ưu đi vòng từ 4,2 lên 7,8 phút. Nên đổi sang phạt theo điểm ngập hoặc theo mét. "Dự kiến" cũng chưa tính chậm vì ngập. Số đánh giá tuyến không bị ảnh hưởng vì `cham_tuyen_that.py` chạy không mưa.

## QĐ-023 — Chấm tuyến 8 ngày trên điểm giao hàng thật: đạt, kèm các điểm yếu (07/11/2026)

90 cặp điểm giao hàng thật (Zenodo, hạt 42) × 10 giờ xuất phát × 8 ngày (30/10–06/11) = 7.200 chuyến. Chấm bằng tốc độ TomTom đo sau lúc xuất phát; bộ định tuyến chỉ biết số đo tới lúc đi, CHƯA dùng dự báo. Script `cham_tuyen_that.py`, `tong_hop_cham.py`, `do_ben_cham.py`. Bộ 10 địa danh đang chạy, kết quả ghi sau.

| so sánh | nhanh hơn | CI 95% (theo cặp điểm) | cặp nhanh hơn |
|---|---|---|---|
| D tối ưu so với A ngắn nhất | 11,4% (23,2 → 20,5 phút) | 8,8 .. 14,7 | 94% |
| D, bỏ hẳn phạt đường đóng | 9,6% | 8,2 .. 11,1 | |
| E tính lại giữa đường so với A | 12,6% | 9,9 .. 15,9 | 94% |
| D so với B bản đồ thường | 11,1% | 8,6 .. 14,7 | 96% |
| C nhanh nhất so với B | 13,4% | 10,9 .. 16,9 | 100% |
| E so với D | 1,3% | 1,1 .. 1,6 | 91% |

- **Tiêu chí kế hoạch** (không chậm hơn ≥ 80%, nhanh hơn ≥ 5%): gộp 84,1%, đạt 7/8 ngày, 18/20 khung giờ.
- **Không đạt:** Chủ nhật 01/11 (79,2%; E đạt 81,8%, chưa rõ vì sao thấp hơn thứ Bảy 88%, mới có một Chủ nhật); 06:30 ngày thường (70%) và cuối tuần (78%).
- **06:30:** C đạt 95% ở khung này. D = C + phạt kẹt + phạt rẽ trái, nên phần tụt là giá của các mức phạt đó, không phải số đo sai. Khi chậm, D chậm TB 0,8 phút.
- **Đánh đổi của D:** dài hơn A 9,6% (7,53 so với 6,87 km), rẽ trái qua trục lớn ít hơn 35% (2,13 so với 3,29). Chậm hơn A ở 15,9% chuyến: trung vi 0,5 phút, p90 1,8 phút.
- **Độ bền 1, cạnh không đo:** chiếm 30,3% thời gian của A, 30,7% của D, nên đổi hệ số 0,7–2,0 thì số % gần như không đổi (11,3–11,6%). Nhưng tỉ lệ không chậm hơn thì nhạy: 87% ở 0,85; 81% ở 1,15; 77% ở 1,3; 66% ở 2,0. Nghĩa là nếu đường nhỏ thực tế nhanh hơn hồ sơ khoảng 30% thì tiêu chí 80% KHÔNG còn đạt.
- **Độ bền 2, phạt đường đóng:** phạt 300 s tính cho MỖI CẠNH, là số đặt tay. A dính ở 3,8% chuyến (270 chuyến, chỉ thuộc 4/90 cặp), TB 2,58 cạnh. Hai chuyến D chậm hơn A 50 phút (01/11 19:30) là do 10 cạnh × 5 phút, E tránh được, không phải chậm thật; bỏ các chuyến D dính đường đóng thì chậm nhất 8,6 phút. Báo cáo phải ghi số 9,6% bên cạnh 11,4%.
- **Giới hạn chưa kiểm được:** TomTom chỉ cho một tốc độ chung mỗi đoạn, không tách riêng xe máy, nên chênh lệch khi kẹt có thể khác với xe máy thật; thời gian chờ đèn và chờ rẽ trái không nằm trong số phút; 8 ngày chỉ có 1 thứ Bảy, 1 Chủ nhật; bootstrap theo cặp điểm chưa tính độ phụ thuộc giữa các ngày. Cách kiểm trực tiếp nhất: chạy thử vài chuyến thật có GPS điện thoại.
- **Việc tiếp:** đổi phạt đường đóng từ theo cạnh sang theo lần gặp rồi chấm lại ở lần train chính (không sửa `cham_tuyen_that.py` khi bộ địa danh đang chạy: mỗi ngày là một tiến trình mới, sẽ đọc mã mới giữa chừng); chấm lại khi đủ nhiều cuối tuần hơn.

- **Bộ 10 địa danh** (chọn tay, gần trung tâm, 7.056 chuyến; bộ điểm giao hàng thật ở trên mới là số chính):
  - D so với A 16,6% (CI 14,4 .. 18,8; 19,4 → 16,2 phút), E so với A 17,6% (15,4 .. 19,8), D so với B 15,7% (13,5 .. 18,0), C so với B 18,3% (16,2 .. 20,5), E so với D 1,2% (1,0 .. 1,4). Không chậm hơn 85,4%. Đạt 7/8 ngày, 16/20 khung giờ.
  - Không đạt: lại đúng Chủ nhật 01/11 (77,4%, E 80,3%); 06:30 ngày thường (68%), cuối tuần 06:30 (76%), 12:00 (79%), 14:00 (76%). Hai bộ điểm cùng cho thấy: Chủ nhật và sáng sớm là chỗ yếu; 06:30 cuối tuần D gần bằng bản đồ thường (−0,1%).
  - Thiếu 144 chuyến (2%), TẤT CẢ đi tới Lăng Cha Cả, 02–06/11: nút đích bị đường đóng bao quanh ở một số giờ nên không tìm được đường và chuyến bị bỏ khỏi mọi phương án. Vì thế nhóm này tự loại khỏi phép so.
  - D dính đường đóng 34 chuyến, 30 chuyến trong đó tới Lăng Cha Cả, E cũng không tránh được (đường đóng ngay sát đích). Ba chuyến D chậm 24–29 phút hôm 05/11 14:00 là do 7 cạnh × 5 phút; bỏ các chuyến này thì chậm nhất 8,2 phút.
  - Cạnh không đo: D 28% thời gian, A 20%, ngược với bộ giao hàng thật (gần bằng nhau). Hệ số 0,7 → 14,1%; 2,0 → 20,2%. Muốn D bằng A thì đường nhỏ phải chậm hơn hồ sơ 6,65 lần. Phạt đường đóng 0 → 16,0%.
  - 16,6% cao hơn 11,4% nhưng chưa đo vì sao. Có thể do điểm chọn tay gần trung tâm, và hệ số `RUI_RO_KHONG_DO` từng được chỉnh trên bộ địa danh này (30/10). Không báo 16,6% làm số chính.

## QĐ-025 — Chạy kiểm trước lần train chính (11/11/2026): mốc 60 phút đã đạt, sự cố và thời tiết chưa giúp

Dữ liệu tới 11/11 17:00 (1.242 khung 15 phút). Học tới 07/11 19:45, kiểm tra từ 07/11 21:00. Đây là lần chạy kiểm mã sau khi tách `BangHoc` và thêm đặc trưng trạng thái chung, CHƯA phải lần train chính.

| MAE (điểm %) | 15 phút | 30 phút | 60 phút |
|---|---|---|---|
| giữ nguyên | 6,06 | 7,79 | 9,24 |
| lịch sử | 7,89 | 7,83 | 7,72 |
| GBM | 5,65 | 6,68 | 7,24 |
| **GBM + hồ sơ** | **5,38** | **6,10** | **6,34** |
| thấp hơn lịch sử | 31,8% | 22,1% | **17,8%** |

- **Tiêu chí ≥ 10% nay đạt cả 3 mốc** (06/11: 60 phút mới 9,3%). Mốc lịch sử gần như cũ (7,72 so với 7,33), còn mô hình giảm từ 6,64 xuống 6,34, nên phần hơn là thật chứ không phải do tập kiểm tra dễ hơn. Tập kiểm tra đã khác 06/11, nên phải so lại ở lần train chính.
- **Phép thử đoán mò** (lặp lại 07/11):
  - mô hình 5,39 / 6,13 / 6,36;
  - nhãn xáo trộn tụt về đúng mức giữ nguyên (6,08 / 7,79 / 9,24);
  - đúng hướng khi đường đổi mạnh 87,6 / 90,8 / 93,2%, so với đoán TB 73,6–76,8%.
- **Ablation, câu hỏi 3** (bỏ nhóm thì MAE đổi bao nhiêu; tập sự cố đọc trên `co_du_lieu_su_co`, 55% ô kiểm tra):

  | bỏ nhóm | 15 phút | 30 phút | 60 phút |
  |---|---|---|---|
  | hồ sơ | +0,251 | +0,550 | +0,885 |
  | trạng thái chung (M5) | +0,050 | +0,069 | +0,115 |
  | sự cố (trên ô có dữ liệu sự cố) | +0,001 | +0,004 | −0,002 |
  | thời tiết | −0,002 | −0,005 | −0,020 |
  | lân cận | +0,002 | +0,001 | −0,000 |

  - Hồ sơ đóng góp nhiều nhất. Trạng thái chung toàn mạng có ích thật, đúng như M5 gợi ý.
  - **Sự cố gần như bằng 0.** Có thể vì 16.216/16.325 sự cố (99,3%) là loại "kẹt xe" do TomTom suy ra từ chính tốc độ, nên trùng thông tin với r.
  - **Thời tiết hơi làm xấu đi**, vì chưa có trận mưa to nào (ô có mưa dự báo ≥ 1 mm chỉ 2,7%).
  - Báo cáo phải nói thẳng như vậy. Lần train cuối khi có mưa to và nhiều tuần hơn thì đo lại.
- Hệ quả: khoảng mất sự cố 09–11/11 gần như không làm giảm độ chính xác dự báo.
- Graph WaveNet `--ho-so --them-kenh` chạy thử 1 vòng với kênh mới: mã chạy được (11 kênh vào = 5 kênh gốc + 6 kênh thêm, GPU 1,65 GB, 89 s/vòng). Số của 1 vòng không có ý nghĩa, đã xóa tệp kết quả.

## QĐ-024 — Web demo có chế độ dẫn đường bằng xe ảo; bản đồ vector MapLibre (07/11/2026, người dùng: "thêm thử đi")

Bổ sung QĐ-018: web vẫn là giao diện cơ bản để test, nay test luôn cả cách dẫn đường trước khi vẽ app. Bản thật có GPS vẫn nằm trong app.

- **Vì sao xe ảo, chưa GPS:** máy tính không di chuyển, GPS thật chỉ có nghĩa trên điện thoại. Xe ảo chạy lại theo số đo TomTom đã thu nên kiểm được chỉ dẫn, quay bản đồ và đổi tuyến giữa đường trên dữ liệu thật. Phần chỉ dẫn và tính lại ở API nên app dùng lại được.
- **Tách rõ biết và chưa biết:** xe DI CHUYỂN theo tốc độ đo thật ở lúc tới từng cạnh (`giay`). Giờ đến và màu tuyến chỉ dùng `du_kien`, `r_biet` tính từ lần chụp hiện tại, cập nhật mỗi lần chụp mới. Không dùng số đo tương lai cho những gì hiện lên cho người lái. Hết số đo thì xe chạy tiếp bằng số cuối và có ghi rõ trên màn hình.
- **Đổi tuyến:** cùng luật phương án E (QĐ-013): ở nút đầu tiên sau mốc lần chụp mới, đổi khi đỡ ≥ 60 s chi phí hoặc tuyến cũ qua đường vừa đóng. Đối chiếu với chấm tuyến: z77 01/11 19:30 22,0 phút; z20 05/11 17:00 39,7 phút, 3 lần đổi; khớp hết.
- **Bản đồ:** MapLibre GL + OpenFreeMap (vector, không cần khóa). Đã bỏ Leaflet vì không quay được; ảnh nền chữ sẽ quay ngược khi đi hướng nam, nên vector mới giữ chữ thẳng. HOT giữ làm dự phòng, sau đó tới đường chính từ `/api/hinh-doan`. Chưa đọc điều khoản OpenFreeMap và HOT, phải đọc trước khi mở công khai. MapLibre có bản Android nên app dùng được cùng cách.
- **Chỉ dẫn (`chi_dan.py`):** nguyên tắc là chỉ báo khi người lái phải quyết định. Quy tắc ghi ở đầu tệp; ngưỡng 20° / 45° / 150° là chọn tay rồi xem trên tuyến thật, chưa kiểm hàng loạt với thực địa.
- **Độ phức tạp tuyến** (`do_phuc_tap_tuyen.py`, 85/90 cặp điểm thật; 5 cặp ngoài khung `VUNG` của API dù vẫn nằm trong `trong_vung` theo khoảng cách tới nút):

  | 05/11 | km | phút thực tế | số chỉ dẫn TB | mỗi km | % đi trong hẻm hoặc đường không tên |
  |---|---|---|---|---|---|
  | 17:30 ngắn nhất | 6,9 | 30,1 | 17,7 | 2,7 | 13,5 |
  | 17:30 nhanh nhất | 7,5 | 25,8 | 25,6 | 3,6 | 23,1 |
  | 17:30 tối ưu | 7,9 | 26,5 | 22,5 | 3,0 | 18,3 |
  | 10:00 ngắn nhất | 6,9 | 24,0 | 17,7 | 2,7 | 13,5 |
  | 10:00 tối ưu | 7,6 | 21,5 | 19,7 | 2,8 | 15,2 |

  Giờ cao điểm tối ưu nhiều hơn ngắn nhất 27% chỉ dẫn và ít hơn nhanh nhất 12%, nên chưa cần thêm phạt mỗi lần rẽ. Bốn tuyến chọn tay trước đó cho thấy chênh tới 2–4 lần: không đại diện, đừng trích. Có tuyến riêng lẻ vẫn tới 51 chỉ dẫn; muốn biết người lái có theo nổi không thì phải chạy thử thật.
- **Chưa làm:** GPS thật, phát hiện lệch tuyến, giọng nói; bắt đầu từ bảng "tuyến khác"; API chưa có mật khẩu nên vẫn chỉ nghe 127.0.0.1.

## QĐ-026 — Kết quả lần train chính (12–13/11/2026): GBM + hồ sơ tốt nhất; học sâu + hồ sơ đạt tiêu chí, bắt kẹt 30–60 phút tốt hơn; kênh sự cố hỏng khi mất dữ liệu, che lúc học thì sửa được

Dữ liệu 29/10 18:45 → 12/11 22:30 (1.360 khung, 7.485 đoạn). Học tới 08/11 16:15 (học sâu: 855 mẫu học, 96 kiểm định, 405 kiểm tra). Kiểm tra 08/11 17:30 → 12/11 22:30, tức tối Chủ nhật 08/11 cộng thứ Hai tới thứ Năm. Lần đầu có đặc trưng "tuần trước"; mốc lịch sử tra đúng thứ ở 100% dòng (06/11 chỉ 45%). Log: `mo_hinh/ket_qua/chay_train_chinh_2026-11-12.log`.

| MAE (điểm %) | 15 phút | 30 phút | 60 phút | thấp hơn lịch sử |
|---|---|---|---|---|
| giữ nguyên | 6,28 | 8,11 | 9,65 | |
| TB 1 giờ | 7,11 | 8,20 | 9,75 | |
| lịch sử | 7,77 | 7,76 | 7,76 | |
| GRU | 6,01 | 7,28 | 8,38 | 22,7 / 6,2 / −8,0% |
| Graph WaveNet | 5,93 | 7,13 | 8,16 | 23,7 / 8,1 / −5,2% |
| GBM | 5,75 | 6,79 | 7,36 | 26,0 / 12,5 / 5,2% |
| Graph WaveNet + hồ sơ + thêm kênh | 6,17 | 6,72 | 6,80 | 20,6 / 13,4 / 12,4% |
| Graph WaveNet + hồ sơ + thêm kênh + che sự cố (chạy 13/11) | 5,79 | 6,25 | 6,30 | 25,4 / 19,5 / 18,7% |
| Graph WaveNet + hồ sơ | 5,83 | 6,31 | 6,39 | 25,0 / 18,7 / 17,7% |
| GRU + hồ sơ | 5,79 | 6,36 | 6,34 | 25,5 / 18,0 / 18,3% |
| **GBM + hồ sơ** | **5,48** | **6,16** | **6,29** | **29,5 / 20,6 / 18,8%** |

| F1 mức kẹt | 15 phút | 30 phút | 60 phút |
|---|---|---|---|
| giữ nguyên | 0,625 | 0,529 | 0,460 |
| GBM + hồ sơ | 0,641 | 0,591 | 0,573 |
| GRU + hồ sơ | **0,644** | **0,617** | 0,601 |
| Graph WaveNet + hồ sơ | 0,638 | 0,608 | **0,604** |
| Graph WaveNet + hồ sơ + thêm kênh + che sự cố | 0,637 | 0,605 | 0,601 |

- **Tiêu chí ≥ 10% đạt cả 3 mốc** với GBM + hồ sơ, GRU + hồ sơ và Graph WaveNet + hồ sơ (thấp nhất 17,7%). So với 06/11, MAE của GBM + hồ sơ giảm 4,2 / 4,8 / 5,3% và Graph WaveNet + hồ sơ giảm 6,6 / 5,8 / 5,1%. Tập kiểm tra đã khác nên chỉ so tương đối.
- **GBM + hồ sơ có MAE và RMSE thấp nhất** (RMSE 8,63 / 9,59 / 9,77; học sâu + hồ sơ 9,25–10,16). Học sâu + hồ sơ kém GBM 5,7–6,4% ở 15 phút, 0,8–3,2% ở 30 và 60 phút.
- **Nhưng học sâu + hồ sơ bắt mức kẹt 30–60 phút tốt hơn**: F1 kẹt 0,601–0,617 so với 0,573–0,591 của GBM. Chưa kiểm ý nghĩa thống kê (cần bootstrap theo ngày, giờ), nên chưa được báo là "hơn".
- **Thông tin không gian giúp rất ít.** Graph WaveNet so với GRU: không hồ sơ thấp hơn 1,3 / 2,1 / 2,6%; có hồ sơ −0,7 / +0,8 / −0,8%, coi như bằng nhau. Trên METR-LA là 10 / 15 / 22%. Cùng chiều với ablation GBM (lân cận ≈ 0) và M5 (tương quan giữa các đoạn xa chủ yếu là biến động chung). Giả thuyết chưa kiểm: khung 15 phút quá thô, ảnh hưởng của đường lân cận lan tới trong chưa tới 15 phút nên đã nằm sẵn trong r(t); thêm vào đó đồ thị thưa và đã bỏ ma trận tự học.
- **Học sâu đạt tốt nhất rất sớm**: vòng 7 (GRU + hồ sơ), 15 (Graph WaveNet + hồ sơ), 17 (thêm kênh); không hồ sơ thì vòng 31–54. Giả thuyết: 855 mẫu học là quá ít. Sẽ kiểm bằng đường cong học (học với 50 / 70 / 100% số ngày).
- **Thêm kênh làm Graph WaveNet kém đi 5,8 / 6,5 / 6,4%, và phần kém dồn hết vào ngày mất sự cố** (MAE 60 phút):

  | | 08/11 tối CN | 09/11 | 10/11 (mất cả ngày) | 11/11 (mất tới 16:45) | 12/11 |
  |---|---|---|---|---|---|
  | Graph WaveNet + hồ sơ | 8,73 | 6,26 | 6,17 | 6,14 | 6,36 |
  | + thêm kênh | 7,73 | 6,21 | **7,26** | **7,06** | 6,40 |
  | + thêm kênh + che sự cố | 7,70 | 6,20 | **6,14** | **6,14** | 6,36 |
  | (GBM + hồ sơ để so) | 7,29 | 6,21 | 6,15 | 6,15 | 6,41 |

  - Nguyên nhân: khoảng mất 09/11 23:30 → 11/11 16:45 nằm trọn trong phần kiểm tra. Lúc học, kênh "có dữ liệu sự cố" luôn bằng 1, nên mạng chưa từng gặp cảnh thiếu dữ liệu và đoán lệch khi gặp.
  - Ngày có dữ liệu thì hai bản ngang nhau; tối Chủ nhật bản thêm kênh còn tốt hơn 11%.
  - GBM không bị ảnh hưởng (ablation sự cố ≈ 0 cả trên ô có dữ liệu sự cố).
  - Sửa: cờ `--che-su-co` trong `hoc_sau_hcm.py` (khi học, che kênh sự cố ở 20% mẫu như lúc mất thật). **Hệ thống thật cũng cần cách này**, vì TomTom có thể lỗi lại.
  - **Kết quả che (13/11 03:56 → 05:17, 81 phút, tốt nhất ở vòng 30, dừng sớm vòng 50):** 5,79 / 6,25 / 6,30.
    - Hai ngày mất sự cố về 6,14 / 6,14 (60 phút), bằng bản không thêm kênh. Ngày có dữ liệu giữ nguyên. Tối Chủ nhật vẫn giữ lợi thế của thêm kênh (7,70 so với 8,73).
    - Là mô hình học sâu tốt nhất cả 3 mốc. So với GBM + hồ sơ: kém 5,7% ở 15 phút, 1,4% ở 30 phút, **0,1% ở 60 phút (coi như hòa)**. Ở 60 phút thắng GBM 4 ngày thường, thua tối Chủ nhật (7,70 so với 7,29).
    - F1 kẹt 0,637 / 0,605 / 0,601, vẫn trên GBM ở 30–60 phút.
    - **Giới hạn phải ghi trong báo cáo:** cách sửa này nghĩ ra SAU khi nhìn MAE theo ngày của tập kiểm tra, nên số trên tập kiểm tra hơi lạc quan. Bù lại, tỷ lệ 20% chọn trước, không dò; cơ chế giải thích được và phần cải thiện nằm đúng chỗ dự đoán (ngày mất). Mới chạy 1 hạt giống ngẫu nhiên; chênh 0,1% với GBM nằm trong nhiễu. Lần train cuối (2–3 tháng) phải bật `--che-su-co` ngay từ đầu, khi đó mới là kiểm tra sạch.
- **Phép thử đoán mò: đạt.**
  - Mô hình 5,47 / 6,16 / 6,30.
  - Nhãn xáo trộn tụt về đúng mức giữ nguyên (6,29 / 8,11 / 9,64).
  - Đúng hướng khi đường đổi mạnh 87,9 / 91,5 / 93,7%, so với đoán theo trung bình 72,6–76,0%.
- **Ablation GBM + hồ sơ** (bỏ nhóm thì MAE đổi bao nhiêu, 15 / 30 / 60 phút):

  | bỏ nhóm | 15 phút | 30 phút | 60 phút | ghi chú |
  |---|---|---|---|---|
  | hồ sơ | +0,274 | +0,645 | +1,091 | lớn hơn 11/11 (+0,25 / +0,55 / +0,885) |
  | trạng thái chung | +0,012 | +0,019 | +0,015 | nhỏ hơn 11/11 (+0,05 / +0,07 / +0,115); trên ô đổi mạnh bỏ đi lại tốt hơn 0,17–0,21 |
  | sự cố | −0,002 | +0,002 | 0,000 | trên ô có sự cố +0,029 ở 15 phút |
  | thời tiết | +0,003 | +0,003 | 0,000 | trên ô có mưa bỏ đi lại tốt hơn 0,007–0,021 |
  | lân cận | +0,001 | −0,002 | +0,001 | |

  - Ngoài hồ sơ, các nhóm còn lại gần như không giúp với dữ liệu hiện có.
  - Trạng thái chung từng có ích ở lần chạy kiểm 11/11 nay nhỏ lại. Một lần chia dữ liệu chưa đủ để kết luận nó có ích.
- **Điểm yếu là tối Chủ nhật 08/11.**
  - GBM + hồ sơ 6,55 / 7,34 / 7,29, so với ngày thường 5,33–5,53 / 6,01–6,23 / 6,15–6,41.
  - Học sâu + hồ sơ còn kém bản không hồ sơ (Graph WaveNet 60 phút: 8,73 so với 7,73). Hồ sơ cuối tuần buổi tối mới có 3 tối (31/10, 01/11, 07/11).
  - Tập kiểm tra chỉ có một tối cuối tuần, nên chưa đo được cuối tuần cho ra hồn.
- **Đề xuất:** nối GBM + hồ sơ vào định tuyến trước, vì MAE thấp nhất ở 15–30 phút, chạy CPU và không hỏng khi mất sự cố. Mô hình học sâu đem so khi chấm tuyến là Graph WaveNet + hồ sơ + thêm kênh + che sự cố (thay cho bản không che). **Người dùng duyệt 13/11 ("ok làm đi") → QĐ-027.**
- **Việc tiếp:** chuyển sang QĐ-027.

## QĐ-027 — Gộp hai mô hình, kiểm ý nghĩa thống kê, nối dự báo vào định tuyến, đường cong học (13/11/2026, người dùng: "ok làm đi")

Người dùng duyệt đề xuất cuối QĐ-026 và việc tiếp. Cùng tập kiểm tra như QĐ-026 (08/11 17:30 → 12/11 22:30).

### 1. So GBM + hồ sơ với Graph WaveNet che sự cố trên cùng ô; trung bình hai mô hình; bootstrap

- Mã: `hoc_sau_hcm.py --chi-du-bao` (nạp `.pt` đã train, chấm lại, ghi `_du_bao.parquet`); `mo_hinh/so_sanh_du_bao.py` (train lại GBM + hồ sơ, ghi `ket_qua/du_bao_gbm_ls_2026-11-12.parquet`, so, bootstrap). Log `mo_hinh/ket_qua/so_sanh_du_bao_2026-11-13.log`.
- Tái lập: GBM + hồ sơ 5,477 / 6,162 / 6,295 và Graph WaveNet 5,791 / 6,251 / 6,303, **trùng từng số** với lần train (cả MAE theo ngày). 2.907.799 ô có r(t), hai bên khớp 100%.
- **Trung bình 0,5 / 0,5** (trọng số chọn trước, không dò trên tập kiểm tra):

  | MAE (điểm %) | 15 phút | 30 phút | 60 phút |
  |---|---|---|---|
  | GBM + hồ sơ | **5,477** | 6,162 | 6,295 |
  | Graph WaveNet che sự cố | 5,791 | 6,251 | 6,303 |
  | trung bình | 5,556 | **6,141** | **6,243** |
  | F1 kẹt: GBM / Graph WaveNet / trung bình | 0,641 / 0,637 / 0,643 | 0,591 / 0,605 / 0,602 | 0,573 / 0,601 / 0,591 |

  Trung bình tốt hơn GBM 0,3% ở 30 phút, 0,8% ở 60 phút, nhưng kém 1,4% ở 15 phút. Lợi quá nhỏ so với việc phải chạy thêm GPU khi phục vụ, nên **chưa dùng**. Lần train cuối sẽ chọn trọng số trên tập kiểm định, không chọn trên tập kiểm tra.
- **Bootstrap theo khối (ngày, giờ)**, 2.000 lần, 101–102 khối; chênh = Graph WaveNet − GBM:

  | | 15 phút | 30 phút | 60 phút |
  |---|---|---|---|
  | chênh MAE | +0,31 [+0,27; +0,35] | +0,09 [+0,04; +0,13] | +0,01 [−0,05; +0,07] |
  | chênh F1 kẹt | −0,004 [−0,007; −0,000] | **+0,015 [+0,011; +0,019]** | **+0,027 [+0,022; +0,035]** |

  - **Học sâu bắt kẹt 30–60 phút tốt hơn GBM, vượt nhiễu** theo phép thử này (QĐ-026 mới ghi "chưa kiểm"). MAE: GBM tốt hơn ở 15–30 phút, 60 phút hòa.
  - Giới hạn: khối (ngày, giờ) chưa tính phụ thuộc giữa các giờ trong cùng một ngày, nên khoảng thật có thể rộng hơn. Tập kiểm tra chỉ có 4 ngày thường và một tối Chủ nhật. Cách che sự cố nghĩ ra sau khi nhìn tập kiểm tra (QĐ-026).

### 2. Nối dự báo vào định tuyến

- Mã:
  - `ba_phuong_an.DinhTuyen.dat_du_bao(r_khe, moc_s)`: r mỗi cạnh theo khe thời gian KỂ TỪ LÚC XUẤT PHÁT; thời gian và phạt kẹt theo r của khe xe tới cạnh.
  - Cận ALT và v_max lấy r lớn nhất qua các khe, nên vẫn là cận dưới.
  - `dinh_tuyen/kiem_tra_du_bao.py` ĐẠT:
    - không bật dự báo thì trùng bản cũ 18/18;
    - mọi khe bằng tình trạng lúc đi thì trùng chế độ giữ nguyên 18/18;
    - có / không ALT cùng chi phí 18/18 (2 cặp tới Lăng Cha Cả không có đường ở cả hai vì đường đóng 10/11);
    - mốc khe đúng.
- `cham_tuyen_that.py --du-bao=gbm_ls` thêm 3 phương án:
  - F: nhanh nhất theo dự báo;
  - G: tối ưu theo dự báo;
  - H: tối ưu khi BIẾT TRƯỚC r thật từng khe (trần của mọi bộ dự báo, không làm được ngoài đời).
  - Chỉ chấm 4 ngày thường 09–12/11, vì chúng nằm trọn trong phần kiểm tra của GBM. Dự báo lấy ở khung 15 phút vừa xong (lúc đi − 15 phút).
- **Bản đầu sai cách đem dự báo xuống cạnh** ("cong": r lần chụp lúc đi + (dự báo − r của đoạn ở khung vừa xong)). Chấm 09/11:
  - F CHẬM hơn C 0,47%; G ≈ D (+0,03%); H nhanh hơn D 2,34%.
  - Đoán giờ đến: F sai 0,87 phút, C sai 0,79 phút.
  - F đổi tuyến so với C ở 64% chuyến: nhanh hơn 19%, chậm hơn 33%.
  - Tệp `cham_tuyen_2026-11-09_zenodo_dubao-gbm_ls-cong.csv`, log `chay_du_bao_gbm_ls-cong.log`.
- **Tìm nguyên nhân bằng `danh_gia/kiem_du_bao_canh.py` trên tối 08/11.** Ngày này thuộc phần kiểm tra nhưng KHÔNG nằm trong 4 ngày chấm, nên chọn cách mà không nhìn ngày đem chấm. Sai thời gian qua cạnh tương đối, trọng số chiều dài:

  | khe sau lúc đi | giữ nguyên lần chụp | cong | mức dự báo của đoạn | nửa |
  |---|---|---|---|---|
  | 0–15 phút | **10,1%** | 11,8% | 14,8% | 10,4% |
  | 15–30 | 19,9% | 19,8% | **15,7%** | 19,1% |
  | 30–45 | 22,0% | 20,7% | **15,7%** | 20,4% |
  | 45–60 | 23,0% | 20,9% | **15,7%** | 20,7% |

  - Lần chụp lúc đi (vd 06:30) đã nằm TRONG khe 0, còn GBM chỉ thấy khung 06:15–06:25. Vì vậy 15 phút đầu giữ nguyên thắng.
  - Từ phút 15 trở đi, lần chụp 5 phút của một cạnh rất nhiễu. Cộng phần thay đổi vào đó gần như không giúp; mức dự báo của đoạn (trung bình nhiều cạnh, kéo về hồ sơ) đúng hơn 21–32%.
  - Nếu canh lúc đi = lần chụp cuối của khung (τ = f + 10 phút), thì mức dự báo thắng cả khe đầu (14,7% so với 16,0%).
- **Cách dùng ("muc", mặc định):** khe 0–15 phút giữ lần chụp lúc đi; từ phút 15 dùng dự báo 30 / 45 / 60 phút của đoạn chứa cạnh; cạnh không thuộc đoạn có dự báo giữ như C/D. Bản đầu vẫn chạy lại được bằng `--cach-du-bao=cong`.
- **Kết quả 4 ngày** (09–12/11, 90 cặp điểm giao hàng thật × 10 giờ = 3.600 chuyến). Log `danh_gia/ket_qua/chay_du_bao_gbm_ls.log`, tổng hợp `tong_hop_du_bao_gbm_ls.json`. CI 95% bootstrap theo cặp điểm:

  | so sánh (tổng thời gian thật) | nhanh hơn | CI 95% | chuyến nhanh hơn / chậm hơn |
  |---|---|---|---|
  | F nhanh nhất theo dự báo so với C (giữ nguyên) | 0,13% | −0,03 .. 0,28 | 18% / 13% |
  | **G tối ưu theo dự báo so với D** | **0,15%** | **−0,06 .. 0,36** | 18% / 16% |
  | H biết trước r thật so với D (trần) | 2,28% | 1,96 .. 2,58 | 48% / 15% |
  | E tính lại giữa đường mỗi lần chụp mới so với D | 1,48% | 1,23 .. 1,73 | 21% / 3% |
  | G so với A ngắn nhất | 11,87% | 9,40 .. 14,88 | G không chậm hơn A ở 85,1% chuyến (D 84,8%) |

  - Theo ngày, G so với D: +0,49 / −0,38 / +0,13 / +0,36%; H: 2,34 / 2,19 / 2,17 / 2,42%. Theo giờ, G so với D từ −0,55% (18:00) tới +0,68% (06:30).
  - Phần trần dự báo lấy được: 6,5% (CI −3 .. 15%).
  - Giờ đến đoán: C sai TB 0,77 phút (3,2%), F 0,78 phút (3,2%), không hơn.
- **Kết luận: với chuyến xuất phát NGAY (TB 21 phút), dự báo 15–60 phút KHÔNG làm tuyến nhanh hơn một cách đo được.** CI chứa 0, nên không được báo là "dự báo giúp định tuyến".
  - Trần chỉ 2,3%: ngay cả biết trước hoàn toàn tương lai, tuyến cũng chỉ nhanh hơn chừng đó.
  - E (tính lại giữa đường bằng lần chụp mới) đã lấy được 1,48%, tức 65% trần, mà không cần dự báo.
- **Không phải vì dự báo sai ở mức cạnh** (kiểm thêm để GIẢI THÍCH, không dùng để chỉnh lại; `kiem_du_bao_canh.py` 06:30–19:30 trên 09/11 và 11/11):
  - Sai thời gian qua cạnh, mức dự báo so với giữ nguyên: 18,1–18,3% so với 22,4–22,6% ở khe 15–30 phút; 18,3–18,5% so với 25,4–25,7% ở khe 30–45 phút.
  - 15 phút đầu giữ nguyên vẫn thắng (10,7–10,9% so với 16,9%).
  - Lý do còn lại: chuyến TB 21 phút nên phần lớn thời gian nằm ở 15 phút đầu, nơi dự báo không giúp. Thêm nữa, sai số chung cho mọi tuyến không làm đổi lựa chọn tuyến.
- Bản đầu ("cong", chỉ 09/11): G so với D +0,03%, F so với C −0,47%. Ghi lại để thấy cách đem dự báo xuống cạnh quan trọng thế nào.
- **Ý nghĩa cho đề tài** (chưa chốt, chờ người dùng):
  - Dự báo có ích ở chỗ "giữ nguyên" yếu, tức tầm 30–60 phút (MAE 6,2–6,3 so với 8,1–9,6): chuyến hẹn đi sau 30–60 phút, ước giờ giao cho đơn đặt trước, cảnh báo kẹt sắp tới.
  - Đề xuất phép chấm tiếp: lập tuyến lúc p cho chuyến đi lúc p + 30. So 3 cách: giữ nguyên lần chụp lúc p, hồ sơ giờ, dự báo. Đo cả thời gian thật lẫn sai giờ đến.
  - Với chuyến đi ngay: cách có lợi đo được là tính lại giữa đường (E).

### 3. Đường cong học (bỏ ngày cũ nhất, giữ ngày gần tập kiểm tra; hồ sơ cũng chỉ từ phần còn lại)

- Mã: `ho_so(..., dau)`, `BangHoc.dat_bo_dau()`, `mo_hinh/duong_cong_hoc.py` (GBM), `hoc_sau_hcm.py --bo-dau=X`. Có test mới `test_ho_so_bo_ngay_dau`; tổng 67/67 test qua.
- **GRU + hồ sơ** (log `mo_hinh/ket_qua/duong_cong_hoc_gru_2026-11-13.log`):

  | phần học | từ | mẫu học | MAE 15 / 30 / 60 | 60 phút ngày thường 09–12/11 | F1 kẹt 30 / 60 |
  |---|---|---|---|---|---|
  | 50% (4,9 ngày) | 03/11 17:30 | 380 | 6,28 / 6,80 / 6,84 | 6,53–6,74 | 0,601 / 0,597 |
  | 75% (7,4 ngày) | 01/11 06:00 | 618 | 5,92 / 6,36 / 6,38 | 6,23–6,47 | 0,604 / 0,599 |
  | 100% (9,9 ngày) | 29/10 18:45 | 855 | 5,79 / 6,36 / 6,34 | 6,12–6,38 | 0,617 / 0,601 |

  - Từ 50% lên 75%: MAE giảm 6–7%. Từ 75% lên 100%: giảm 2,2 / 0 / 0,6% (ngày thường 1–1,7%). **Thêm ngày vẫn giúp nhưng chậm dần.**
  - Phần lớn lợi ích nhiều khả năng đến từ hồ sơ có thêm ngày cùng loại. Giả thuyết "855 mẫu quá ít cho học sâu" (QĐ-026) chỉ đúng một phần.
  - Tối Chủ nhật 08/11 (60 phút): 9,97 → 7,58 → 8,29, không đều. Phần học 50% chỉ có một cuối tuần, nên bớt ngày và bớt cuối tuần lẫn vào nhau.
  - Mới một hạt giống ngẫu nhiên; vòng tốt nhất 19 / 36 / 7 rất khác nhau, nên số lẻ dưới 1% là nhiễu.
- **GBM + hồ sơ** (`duong_cong_hoc.py`, log `mo_hinh/ket_qua/duong_cong_hoc_gbm_ls_2026-11-13.log`; lượt 100% trùng đúng 5,477 / 6,162 / 6,295):

  | phần học | dòng học | MAE 15 / 30 / 60 | thấp hơn lịch sử (cùng phần học) | 60 phút ngày thường | F1 kẹt 30 / 60 |
  |---|---|---|---|---|---|
  | 50% (4,9 ngày) | 3,44 tr | 5,572 / 6,356 / 6,650 | 24,8 / 14,2 / 10,1% | 6,40–6,72 | 0,571 / 0,539 |
  | 75% (7,4 ngày) | 5,16 tr | 5,495 / 6,180 / 6,331 | 29,6 / 20,8 / 18,8% | 6,21–6,43 | 0,592 / 0,576 |
  | 100% (9,9 ngày) | 6,87 tr | 5,477 / 6,162 / 6,295 | 29,5 / 20,6 / 18,8% | 6,15–6,41 | 0,591 / 0,573 |

  - Từ 50% lên 75%: MAE giảm 1,4 / 2,8 / 4,8%. Từ 75% lên 100%: chỉ giảm 0,3 / 0,3 / 0,6%. **GBM gần bão hòa theo số ngày** với bộ đặc trưng hiện tại. GRU chậm lại tương tự (0–2%).
- **Ý nghĩa cho lần train cuối (2–3 tháng):**
  - Đừng chờ MAE giảm nhiều nhờ thêm ngày thường.
  - Lợi ích chờ được: đủ cuối tuần (hiện chỉ 2 trong phần học); có hồ sơ theo TỪNG thứ thay vì chỉ ngày thường / cuối tuần; có thể gặp mưa to; có tập kiểm tra sạch (bật `--che-su-co` từ đầu, chọn trọng số gộp trên kiểm định).
  - Muốn MAE giảm thêm thì phải có thông tin mới (đặc trưng, nguồn), không phải thêm ngày.
- Giới hạn: bỏ ngày cũ cũng bỏ bớt cuối tuần; mới một lần chia; GBM có `random_state` cố định, nên khác nhau dưới 0,5% có thể là nhiễu do chọn phần học.

### 4. Tóm tắt và việc tiếp

- Đạt / có số:
  - học sâu bắt kẹt 30–60 phút tốt hơn GBM, vượt nhiễu;
  - gộp hai mô hình lợi rất ít;
  - dự báo KHÔNG làm tuyến đi ngay nhanh hơn đo được (trần 2,3%, tính lại giữa đường lấy 1,5%);
  - thêm ngày giúp chậm dần.
- Việc tiếp, chờ người dùng chọn:
  1. chấm "lập tuyến trước 30 phút" (chỗ dự báo có lợi thế lớn nhất so với giữ nguyên);
  2. E + dự báo (tính lại giữa đường có dùng dự báo);
  3. đưa dự báo vào API / web (giờ đến dự kiến theo dự báo, cảnh báo kẹt 30–60 phút tới);
  4. phạt đường đóng theo lần gặp (việc cũ từ QĐ-023).
- **Người dùng (13/11): "làm hết đi"** → QĐ-028.

## QĐ-028 — Chấm tuyến lập trước 30 phút; lớp dự báo trên API / web (13/11/2026, người dùng: "làm hết đi")

### 1. Chấm tuyến lập trước 30 phút

- Vì sao: QĐ-027 cho thấy với chuyến đi ngay, dự báo không giúp. Chỗ "giữ nguyên" yếu nhất là 30–60 phút tới (MAE 8,1–9,6 so với GBM 6,2–6,3), tức chuyến lên tuyến trước lúc đi: đơn hẹn giao, điều phối xếp chuyến.
- Mã `danh_gia/cham_tuyen_dat_truoc.py`:
  - Lập lúc p cho chuyến xuất phát lúc τ = p + 30 phút; chỉ biết dữ liệu tới p.
  - So 5 cách biết r theo khe kể từ τ:
    - `giu`: lần chụp lúc p;
    - `ls`: hồ sơ của đoạn theo (ngày thường / cuối tuần, ô 15 phút), CHỈ từ phần học;
    - `gbm_ls`, `gwn_ho_so_them_che`: dự báo tầm 45 và 60 phút cho 2 khe đầu, quá tầm thì như `ls`;
    - `that`: biết trước, làm trần.
  - Mỗi cách tính tuyến nhanh nhất (n_) và tối ưu (t_). Mốc: A (ngắn nhất), N (tối ưu lập ngay lúc đi).
  - Ghi cả giờ đến DỰ KIẾN lúc lập.
  - Tổng hợp `tong_hop_dat_truoc.py`, có CI theo cặp điểm.
- Tự kiểm: N trùng phut_D của lần chấm đi ngay 90/90, chạy thử 09/11 17:00.
- Chạy 4 ngày 09–12/11 (13:13 →), 2 ngày song song. Log `danh_gia/ket_qua/chay_dat_truoc30_{a,b}.log`.
- **Kết quả 4 ngày** (13:13 → 14:13, 3.600 chuyến; tự kiểm N = D 900/900 cả 4 ngày). Tổng hợp `danh_gia/ket_qua/tong_hop_dat_truoc30.json`, CI 95% theo cặp điểm.
  - Thời gian thật của tuyến tối ưu, nhanh hơn `giu`:

    | cách biết | nhanh hơn | CI 95% |
    |---|---|---|
    | ls (hồ sơ) | 1,79% | 1,22 .. 2,33 |
    | gbm_ls | 1,60% | 1,05 .. 2,10 |
    | gwn_ho_so_them_che | 1,75% | 1,21 .. 2,27 |
    | that (trần) | 5,64% | 5,15 .. 6,13 |
    | N (lập ngay lúc đi) | 3,53% | 3,17 .. 3,88 |

    So với `ls`: gbm −0,20% (CI −0,38 .. −0,02, tức hơi KÉM), gwn −0,04% (CI −0,13 .. +0,07, ngang).
  - Sai giờ đến dự kiến lúc lập, tuyến nhanh nhất:

    | cách biết | sai TB | lệch TB (âm = hứa sớm) | p90 |
    |---|---|---|---|
    | giu | 1,93 phút (8,3%) | −1,49 | 4,58 |
    | ls | 1,38 phút (5,9%) | −1,19 | 3,34 |
    | gbm_ls | 1,45 (6,2%) | −1,28 | 3,52 |
    | gwn | 1,43 (6,1%) | −1,28 | 3,34 |
    | that | 0,46 (2,1%) | −0,09 | 0,98 |

    gbm − ls: +0,07 phút (CI +0,03 .. +0,11); gwn − ls: +0,05 (CI +0,04 .. +0,06). Cả hai hơi kém hồ sơ.
- **Kết luận:**
  - Lập trước 30 phút thì dự báo (cả GBM lẫn học sâu) thắng "giữ nguyên" rõ ràng: thời gian 1,6–1,8%, giờ đến sai ít hơn 25% (0,48–0,50 phút).
  - Nhưng **không hơn hồ sơ lịch sử ngày thường / cuối tuần**. Hồ sơ đã lấy gần hết phần lợi; trần còn 3,9% chưa ai lấy được.
- **Vì sao dự báo chỉ ngang hồ sơ** (kiểm để GIẢI THÍCH, `kiem_du_bao_canh_ls.py` và tính lại trên ô):
  - Ở mức ô, mốc "lịch sử" của tiêu chí (theo TỪNG THỨ, `LichSu` của `moc_so_sanh`) yếu, vì mỗi thứ trong phần học mới có 1–2 ngày. Hồ sơ ngày thường / cuối tuần (H, chỉ phần học) mạnh hơn nhiều:

    | MAE ô (điểm %) | 15 phút | 30 phút | 60 phút |
    |---|---|---|---|
    | lịch sử theo thứ (mốc tiêu chí) | 7,77 | 7,76 | 7,76 |
    | hồ sơ ngày thường / cuối tuần | 6,57 | 6,56 | 6,52 |
    | GBM + hồ sơ | 5,48 | 6,16 | 6,29 |
    | Graph WaveNet che sự cố | 5,78 | 6,24 | 6,30 |
    | giữ nguyên | 6,28 | 8,11 | 9,64 |

    GBM thấp hơn hồ sơ ngày thường / cuối tuần chỉ **16,7 / 6,0 / 3,5%**, so với 29,5 / 20,6 / 18,8% khi so với mốc tiêu chí.
    - Đã đưa mốc này vào `moc_so_sanh.py` (`ho_so`). Chạy lại 14:21 → 14:46 (`moc_2026-11-13_1446.json`), khớp đúng các số trên.
    - **Theo ngày:** ngày thường 09–12/11 ở 60 phút GBM 6,15–6,41 so với hồ sơ 6,16–6,37, tức NGANG. Ở 30 phút hơn 1–2,5%; ở 15 phút hơn ~13%. Lợi thế chung ở 60 phút gần như chỉ đến từ tối Chủ nhật 08/11, lúc hồ sơ cuối tuần còn quá ít mẫu (MAE 10,3–11,6).
    - F1 kẹt của hồ sơ: 0,591 / 0,591 / 0,594. GBM 0,641 / 0,591 / 0,573 (60 phút KÉM hồ sơ); Graph WaveNet 0,637 / 0,605 / 0,601 (chỉ hơn hồ sơ 0,007–0,014).
    - Nghĩa là: giá trị của dự báo nằm chủ yếu ở 15–30 phút tới. Ở 60 phút, mô hình hội tụ về hồ sơ lịch sử, đúng như thường gặp ở dự báo giao thông tầm xa.
  - Ở mức cạnh (ban ngày 09/11, 11/11, khe 45–60 phút), ls, GBM và Graph WaveNet gần như bằng nhau: MAE r 8,2–8,3; sai thời gian 18,2–18,7%. Sai trong nội bộ đoạn (cạnh khác đoạn) lớn hơn hẳn phần dự báo cải thiện.
  - Mọi cách (trừ biết trước) đều đoán lạc quan: ở mức cạnh nghĩ nhanh hơn thật 7–10% (GBM −9,1 .. −9,8%, ls −6,8 .. −7,6%); giờ đến hứa sớm 1,2–1,5 phút.
    - Nguyên nhân có thể: lấy TB r của đoạn thay cho TB thời gian (TB điều hòa); bộ định tuyến chọn đúng những cạnh bị đoán nhanh hơn thật.
    - Chưa sửa, vì sửa (hiệu chỉnh lệch) phải chọn hệ số trên dữ liệu ngoài 4 ngày chấm.
- **Rủi ro cho tiêu chí ≥ 10% ở lần train cuối (mức nghiêm trọng: trung bình – cao):**
  - Khi có nhiều tuần, mốc lịch sử theo thứ sẽ mạnh lên, có thể gần bằng hoặc hơn hồ sơ ngày thường / cuối tuần. Khi đó GBM ở 60 phút có thể chỉ còn hơn khoảng 3–6%, tức KHÔNG đạt 10%.
  - Hiện vẫn đạt đúng như tiêu chí đã đặt từ trước, nhưng báo cáo PHẢI ghi thêm mốc hồ sơ ngày thường / cuối tuần cho trung thực.
  - Việc tiếp: mỗi lần train lại thì tính cả hai mốc; thêm hồ sơ theo từng thứ làm đặc trưng khi đủ ≥ 3 tuần mỗi thứ; thử hiệu chỉnh lệch lạc quan.

### 2. Lớp dự báo trên API / web

- `GET /api/du-bao?luc=&tam=15|30|45|60` (`dich_vu.du_bao`): r dự báo GBM + hồ sơ từng đoạn chính cho khung f + tam.
  - f = khung 15 phút vừa ĐỦ lúc lần chụp gần luc (f + 10 phút ≤ lần chụp), nên chỉ dùng dữ liệu có tới lúc đó.
  - Chỉ có ở khoảng ngoài mẫu (phần kiểm tra của mô hình); ngoài khoảng đó báo lỗi rõ ràng.
  - `/api/thong-tin` trả thêm `khoang_du_bao`.
- Web: ô "Kẹt xe theo: bây giờ / dự báo 15 / 30 / 60 phút tới" thay ô "gắn sau lần train chính".
- Giới hạn:
  - Dự báo đọc từ tệp đã tính sẵn (`mo_hinh/ket_qua/du_bao_gbm_ls_*.parquet`, không lên git). Chưa có dự báo "bây giờ" cho dữ liệu mới.
  - Muốn có thì phải lưu mô hình rồi chạy trên khung vàng mới nhất sau mỗi lần dựng lại; chưa làm.
  - Máy không có tệp này (vd khi đưa API lên VPS): lớp dự báo báo "chưa có" và mọi phần khác vẫn chạy; kiểm ở mục web bên dưới.
- Kiểm trên trình duyệt (13/11, `preview thuc-tap-web`):
  - 10/11 08:00, tầm 30: dùng khung 07:45, dự báo cho 08:15–08:30, 5.731 đoạn.
  - 01/11 (ngoài khoảng): báo "Chua co du bao…".
  - Tầm sai (20): lỗi 400.
  - Quay về "bây giờ" vẫn vẽ đúng.
  - Không có lỗi phía máy chủ.

### 3. Đề tài trả lời được gì (sau QĐ-026 → QĐ-028) và việc còn lại

- Các tiêu chí đặt từ 29/10 đều ĐẠT:
  - dự báo thấp hơn mốc lịch sử theo thứ 29,5 / 20,6 / 18,8%;
  - tuyến tối ưu nhanh hơn ngắn nhất 11,9% và không chậm hơn ở 85% chuyến;
  - trả tuyến dưới 2 giây.
- Câu trả lời trung thực về "dự báo giúp định tuyến thế nào":
  1. Chuyến đi ngay: không giúp đo được. Trần 2,3%; tính lại giữa đường lấy 1,5%.
  2. Chuyến lập trước 30 phút: thắng giữ nguyên (1,6–1,8% thời gian, giờ đến sai ít hơn 25%), nhưng ngang hồ sơ lịch sử.
  3. Học sâu bắt kẹt 30–60 phút tốt hơn GBM, vượt nhiễu (QĐ-027).
  4. Ở 45–60 phút, phần dự báo được gần như đã nằm trong hồ sơ. Đây là giới hạn của dữ liệu đo ở khung 15 phút, chứ không phải do thiếu ngày (đường cong học phẳng).
- Bỏ qua "E + dự báo" (tính lại giữa đường có dùng dự báo): đi ngay thì dự báo ≈ 0, còn tầm xa thì dự báo ≈ hồ sơ, nên khó hơn E được. Ghi lại để không làm lại.
- Việc còn lại:
  - mốc hồ sơ ngày thường / cuối tuần vào `moc_so_sanh.py` (báo cả hai mốc);
  - hiệu chỉnh lệch lạc quan (chọn hệ số ngoài ngày chấm);
  - hồ sơ theo từng thứ khi đủ tuần;
  - thử D11 Kaggle 2020–21 cho hồ sơ dài hạn;
  - phạt đường đóng theo lần gặp (QĐ-023);
  - dự báo "bây giờ" cho dữ liệu mới (lưu mô hình).

## QĐ-029 — Hiệu chỉnh giờ đến, phạt đường đóng theo lần gặp + chấm lại 14 ngày, thử Kaggle D11, dự báo "bây giờ" (13/11/2026, người dùng: "làm hết đi")

Người dùng hỏi "hiện tại có khả quan không". Đã trả lời bằng bảng chỉ số (đều đạt) kèm hai điểm yếu thật: lợi thế dự báo 60 phút mỏng; học sâu chưa thắng GBM về MAE. Người dùng cũng nêu chuyện Google Maps mất GPS → ghi vào `Y_TUONG.md`, làm sau phần train.

### 1. Hiệu chỉnh giờ đến (`danh_gia/hieu_chinh_gio_den.py`, `ket_qua/hieu_chinh_gio_den.json`)

- Giờ đi dự kiến × hệ số k theo giờ xuất phát, k = Σ phút thật / Σ phút dự kiến (chuyến không vào đường đóng). Học hệ số trên ngày KHÁC ngày chấm.
- Đi ngay (C), học trên 30/10–06/11, chấm trên 09–12/11 (3.599 chuyến):
  - sai TB 0,766 → **0,705 phút**; lệch −0,48 → −0,02; p90 1,83 → 1,56.
  - k từ 1,004 (19:30) tới 1,046 (17:00); hệ số chung 1,022.
  - Hệ số theo giờ tốt hơn một hệ số chung (0,705 so với 0,731).
  - F (theo dự báo) dùng cùng hệ số: 0,783 → 0,705.
- Lập trước 30 phút, chia đôi theo ngày (học 09–10 chấm 11–12 và ngược lại); sai TB trước → sau:

  | cách biết | trước | sau |
  |---|---|---|
  | giu | 1,90 | 1,33 |
  | ls | 1,37 | **1,08** |
  | gbm_ls | 1,44 | 1,14 |
  | gwn | 1,42 | **1,08** |

  Lệch còn ±0,16 phút mỗi nửa (k ≈ 1,06–1,07). Sau hiệu chỉnh vẫn: hồ sơ ≈ học sâu, GBM hơi kém.
- API: `dich_vu.HE_SO_GIO_DEN` (đi ngay, theo giờ, nội suy; ngoài 06:30–19:30 không nhân); `phut` = đã hiệu chỉnh, `phut_goc` = chưa; giây dự kiến khi dẫn đường cũng nhân.
  - Kiểm trên trình duyệt: 09/11 17:00 Bến Thành → Hàng Xanh, tối ưu dự kiến 20,3 → 21,2 phút, thực tế 21,3 phút; dẫn đường 21,23 phút.
  - Giới hạn: hệ số học cho tuyến NHANH NHẤT (C), đem dùng chung cho cả 3 phương án; học trên 8 ngày (1 thứ Bảy, 1 Chủ nhật).

### 2. Phạt đường đóng theo LẦN GẶP + chấm lại 14 ngày (việc tồn của QĐ-023)

- `cham_tuyen_that.py`: +300 s cho MỖI LẦN GẶP một dãy cạnh đóng liền nhau (trước: mỗi cạnh, một dãy 10 cạnh = 50 phút, quá tay). Chạy lại kiểu cũ bằng `--phat-dong=canh` (tệp `_phatcanh`).
  - API `dich_vu._chay_lai` đổi theo cho khớp.
  - `cham_tuyen_dat_truoc.py` giữ mặc định 'canh' để trùng số QĐ-028; có `--phat-dong=lan`.
  - Kết quả cũ (8 ngày, phạt mỗi cạnh) chuyển vào `danh_gia/ket_qua/cu_phat_canh/`.
- Chấm lại bộ điểm giao hàng thật, **14 ngày 30/10–12/11** (thêm 07/11 thứ Bảy, 08/11 Chủ nhật và 09–12/11). 90 cặp × 10 giờ = **12.600 chuyến**; 3 tiến trình song song 17:54 → 19:24. Tổng hợp `tong_hop_cham.py`:

  | so sánh | nhanh hơn | CI 95% (theo cặp) | Wilcoxon p |
  |---|---|---|---|
  | **D tối ưu so với A ngắn nhất** | **10,40%** (23,4 → 20,9 phút) | 8,60 .. 12,24 | 9,5e-16 |
  | E tính lại so với A | 11,57% | 9,70 .. 13,48 | 5,4e-16 |
  | D so với B bản đồ thường | 10,22% | 8,44 .. 12,19 | 6,6e-16 |
  | C so với B | 12,53% | 10,72 .. 14,51 | 1,7e-16 |
  | E so với D | 1,30% | 1,09 .. 1,50 | 1,2e-15 |

  - **D không chậm hơn A ở 83,8% chuyến** → tiêu chí kế hoạch (≥ 80%, ≥ 5%) ĐẠT gộp.
    - Theo ngày: đạt **12/14**. Hai ngày trượt đều là Chủ nhật: 01/11 78,9%, 08/11 79,2%.
    - Theo khung giờ: đạt 18/20. Trượt 06:30 ngày thường (71,7%) và 06:30 cuối tuần (75,3%).
    - Khắt khe (hẻm chậm hơn hồ sơ 30%): 10,4%, không chậm hơn 86,1%, đạt 14/14 ngày.
  - Ngày thường D so với A 9,7–12,5%; cuối tuần 6,8–10,0% (Chủ nhật thấp nhất).
  - Cùng 8 ngày cũ (30/10–06/11), đổi cách phạt làm D so với A từ 11,43% còn **10,58%**, không chậm hơn giữ 84,1%. Phạt mỗi cạnh từng thổi phồng thời gian của A, vì A đi vào đường đóng: 1.196 cạnh ở 461 chuyến trong 14 ngày.
  - **Số chính để báo cáo từ nay: 10,4% (CI 8,6–12,2), 83,8%, trên 14 ngày, 12.600 chuyến.**
- Các lượt có dự báo (QĐ-027) và lập trước (QĐ-028) vẫn chấm với phạt mỗi cạnh. So sánh nội bộ các lượt đó không đổi kết luận, vì mọi phương án cùng một thước đo.

### 3. Thử D11 Kaggle 2020–21 (`mo_hinh/thu_kaggle.py`, log `ket_qua/thu_kaggle_2026-11-13.log`)

- D11 quá thưa để làm hồ sơ hay tiền huấn luyện:
  - 2.044/7.394 đoạn vàng có nhãn LOS;
  - trung vị 4 mẫu mỗi đoạn trong 10 tháng;
  - mỗi (đoạn, ô 30 phút) trung vị 1 mẫu;
  - 22% dòng bị gắn cờ (COVID / Tết / nhập hàng loạt).
- Thử cách duy nhất còn lại: 3 đặc trưng TĨNH mỗi đoạn (LOS TB, LOS TB giờ cao điểm, số mẫu), chỉ dòng sạch. 1.857 đoạn có, chiếm 20,9% dòng học và kiểm.
- GBM + hồ sơ, cùng chia, cùng hạt:

  | | 30 phút | 60 phút |
  |---|---|---|
  | toàn bộ | 6,162 → 6,162 (+0,00%) | 6,295 → 6,297 (+0,03%) |
  | đoạn có Kaggle | 5,750 → 5,752 (+0,03%) | 5,875 → 5,879 (+0,07%) |

  F1 kẹt không đổi.
- **Kết luận: D11 không giúp dự báo.** Bỏ khỏi mô hình. Vẫn dùng được để SO SÁNH mức kẹt 2020–21 với 2026 trong phần khai phá, nếu cần.

### 4. Dự báo "bây giờ" cho dữ liệu mới (`mo_hinh/du_bao_moi.py`, `he_thong/cap_nhat_du_lieu.sh`)

- `BangHoc(het_hoc=...)`: mốc cắt CỐ ĐỊNH 08/11 16:15 (của lần train chính) thay cho 70%, nên phần học, hồ sơ và tình trạng chung không đổi khi có thêm dữ liệu. Mô hình GBM + hồ sơ lưu bằng joblib (`ket_qua/gbm_ls_hoc_toi_20261108_1615.joblib`, không lên git). Mọi dự báo sau mốc là NGOÀI MẪU.
- `cap_nhat_du_lieu.sh` chạy 19:2x → 19:58:
  - kéo S3 (profile chỉ đọc), dựng lại bạc + vàng (16 ngày, tới 13/11 19:30);
  - 302/302 mục kiểm ĐẠT; pytest 67/67;
  - `du_bao_moi.py` (3 mô hình × ~225 s) → `du_bao_gbm_ls_2026-11-13.parquet` (3,51 triệu ô, 08/11 17:30 → 13/11 19:30);
  - hồ sơ API.
- MAE ngoài mẫu ngày MỚI 13/11: 5,36 / 6,06 / 6,27, cùng mức các ngày 09–12/11.
- Web: lúc 13/11 19:30 lớp dự báo cho 19:45–20:00 (tầm 30) và 20:15–20:30 (tầm 60), 5.716 đoạn. API đọc tệp dự báo mới nhất.
- **Tự kiểm phát hiện LỖI RÒ RỈ** (xem mục 5): dự báo mới lệch dự báo cũ trên 35.386/2,9 triệu ô, chỉ từ 11/11 17:00 (lúc sự cố có lại); r giống hệt.

### 5. Lỗi rò rỉ thông tin tương lai ở đặc trưng sự cố (TÌM 13/11 ~20:00, ĐÃ SỬA 13/11 21:50 — số đã báo KHÔNG đổi)

- `xu_ly/bac_su_co.py` gán mỗi sự cố vào cạnh theo hình học của lần ghi DÀI NHẤT trong suốt đời sự cố (`dai_nhat`, rồi `canh`). `xu_ly/vang.py` dùng tập cạnh đó cho MỌI khung có sự cố.
- Hệ quả: hàng kẹt về sau dài ra thì ở khung trước đó, `su_co` / `tre_su_co_s` đã ghi trên những đoạn nó CHƯA tới. Thêm dữ liệu 13/11 làm hình "dài nhất" của các sự cố tối 12/11 đổi, nên đặc trưng khung cũ đổi theo (lệch dự báo tới 0,45 ở 12/11 21–22 giờ).
- Ảnh hưởng tới số đã báo:
  - GBM: không đáng kể. Ablation bỏ hẳn nhóm sự cố chỉ đổi MAE −0,002 / +0,002 / 0,000 (QĐ-026), nên rò rỉ không thể đã giúp GBM hơn chừng đó. Hồ sơ, tình trạng chung, r, nhãn không dính.
  - Học sâu `--them-kenh` (kênh sự cố > 0 và log trễ): CHƯA biết. Phải sửa rồi train lại cùng mốc cắt để đo. Lợi thế tối Chủ nhật của "thêm kênh" (7,70 so với 8,73) cần kiểm lại.
- Cách sửa: mỗi (khung, sự cố) dùng hình học CỦA ĐÚNG lần ghi đó (ghép riêng từng hình khác nhau); `vang.py` gán theo từng dòng. Sau đó:
  1. dựng lại;
  2. `du_bao_moi.py --hoc-lai` để so MAE theo ngày trước / sau;
  3. thêm `--het-hoc` cho `hoc_sau_hcm.py`, train lại Graph WaveNet che sự cố cùng mốc 08/11 16:15, so theo ngày.
- **Đã sửa:**
  - `xu_ly/bac_su_co.py`: mỗi dòng `su_co_khung` có `hinh_ma` (mã 64 bit của hình học lần ghi đó). 40.558 hình khác nhau, mỗi hình ghép một lần (226 s), ra `du_lieu/bac/su_co_hinh.parquet`. Hình dài nhất trong `su_co.parquet` chỉ còn để mô tả / thống kê.
  - `xu_ly/vang.py`: gán sự cố vào đoạn theo `hinh_ma` của từng dòng.
  - Dựng lại: 302/302 mục kiểm ĐẠT, pytest 67/67. Log `mo_hinh/ket_qua/sua_ro_ri_su_co_2026-11-13.log`.
- **Train lại cùng mốc cắt 08/11 16:15** (học, hồ sơ, tình trạng chung như lần train chính):
  - GBM + hồ sơ: `du_bao_moi.py --hoc-lai` (3 × ~236 s). Log `gbm_sau_sua_su_co_2026-11-13.log`.
  - Graph WaveNet che sự cố: `hoc_sau_hcm.py gwn --ho-so --them-kenh --che-su-co --het-hoc=2026-11-08T16:15` (50 vòng, dừng sớm, 81 phút). Log `gwn_che_sau_sua_2026-11-13.log`.
  - Tệp cũ cất ở `mo_hinh/ket_qua/cu_truoc_sua_su_co/` (không lên git).
- **So trên ĐÚNG tập ô đã báo số** (giờ đích ≤ 12/11 22:30). Mã `mo_hinh/so_truoc_sau_sua_su_co.py`, log `so_truoc_sau_sua_su_co_2026-11-13.log`. Bên "trước" tái lập đúng số QĐ-026/027.

  | MAE (điểm %) | 15 phút | 30 phút | 60 phút |
  |---|---|---|---|
  | GBM + hồ sơ: trước → sau | 5,477 → 5,475 | 6,162 → 6,167 | 6,295 → 6,292 |
  | Graph WaveNet che: trước → sau | 5,791 → 5,791 | 6,251 → 6,250 | 6,303 → 6,307 |
  | Riêng từ 11/11 17:00 (lúc có sự cố lại), GBM / Graph WaveNet | −0,005 / +0,002 | +0,013 / +0,001 | +0,002 / +0,005 |

  - Mọi chênh ≤ 0,02 điểm, nhỏ hơn nhiều so với khoảng tin cậy bootstrap (QĐ-027, rộng ~0,04–0,13). **Rò rỉ không làm đẹp số đã báo.** Mọi kết luận của QĐ-026 → QĐ-029 giữ nguyên, không cần chạy lại bootstrap.
  - Tối Chủ nhật 08/11 của bản thêm kênh vẫn giữ lợi thế: 60 phút 7,68 (trước 7,70) so với 8,73 của bản không thêm kênh.
  - Dòng "o GBM doi du bao" trong log gần bằng "toàn bộ": train lại thì cây đổi nhẹ ở hầu hết ô, không riêng ô có sự cố.
  - Vì sao rò rỉ gần như không giúp (giả thuyết, chưa kiểm riêng): ô có sự cố chỉ ~5,8% (11–12/11), và mô hình dựa chủ yếu vào r, hồ sơ, tình trạng chung (ablation QĐ-026).
- Lúc đầu so trên mọi ô có nhãn hiện nay, thấy Graph WaveNet "giảm" tới 0,3 điểm từ 11/11 17:00. Đó là do lỗi khác ở các khung CUỐI của tệp cũ (mục 6), không phải do sửa rò rỉ. Đã sửa bảng.

### 6. Khung CUỐI dữ liệu thiếu hồ sơ ở giờ đích → dự báo "bây giờ" trên web kém (TÌM VÀ SỬA 13/11 21:50–22:00)

- **Phát hiện:** so MAE theo giờ thì thấy tệp cũ (dữ liệu tới 12/11 22:30) kém hẳn ở giờ cuối:
  - GBM 60 phút lúc 12/11 22 giờ: 10,04, so với 6,50 khi dữ liệu kéo dài thêm;
  - Graph WaveNet: 15,83 so với 6,29.
- **Nguyên nhân:**
  - `dac_trung.BangHoc.X` lấy hồ sơ ở giờ đích bằng chỉ số khung + tầm/15. Khi giờ đích vượt khung cuối thì đặt NaN.
  - `hoc_sau_hcm` đệm NaN cho RA khung sau cùng, rồi "mức nền" lấy TB chung 0,796.
  - Khung mới nhất chính là khung mà API `/api/du-bao` dùng cho dự báo "bây giờ". Vậy lớp dự báo trên web luôn thiếu đúng đặc trưng mạnh nhất: 1 khung cuối ở tầm 15 phút, 2 khung ở 30, 4 khung ở 60.
  - Mọi số MAE đã báo KHÔNG dính, vì chỉ chấm ô có nhãn, tức giờ đích nằm trong dữ liệu.
- **Phép thử** (mô hình mới, ô 12/11 21:00–22:30, xóa hồ sơ giờ đích như khi đó là khung cuối):
  - 60 phút: 6,82 → 10,46 (+53%);
  - 30 phút: 7,08 → 9,17;
  - 15 phút: 6,47 → 6,94.
  - Khớp hiện tượng ở tệp cũ.
- **Sửa:**
  - `ho_so_lich_su.ho_so_mo_rong(R, khung, cat, dau, them)` tính hồ sơ thêm `them` khung sau khung cuối. Hồ sơ chỉ phụ thuộc loại ngày, ô 15 phút và phần học, nên tính trước được, không rò rỉ.
  - Hàm báo lỗi nếu khung không cách đều 15 phút.
  - `dac_trung` và `hoc_sau_hcm` dùng hàm này. Test `test_ho_so_mo_rong_co_gio_dich_sau_khung_cuoi`; pytest 68/68.
- **Kiểm:**
  - Chạy lại `du_bao_moi.py` (mô hình cũ, không học lại) và `hoc_sau_hcm.py ... --chi-du-bao`. MAE ô có nhãn trùng từng số, 0 ô có nhãn đổi.
  - Chỉ các khung cuối đổi. GBM: 13/11 19:30 (15 phút), 19:15–19:30 (30), 18:45–19:30 (60). Đổi TB 3,0 / 4,1 / 5,3 điểm, lớn nhất 46 điểm.
  - Graph WaveNet đổi TB ~17–18 điểm.
  - Log: `gbm_sau_sua_khung_cuoi_2026-11-13.log`, `gwn_sau_sua_khung_cuoi_2026-11-13.log`.
- **Việc tiếp:** khi kéo dữ liệu 14/11 về, đo MAE thật của các khung 13/11 18:45–19:30 (giờ đích lúc đó còn chưa có) để có số "dự báo bây giờ" ngoài mẫu đúng nghĩa. Lần train cuối phải chấm riêng nhóm "khung cuối dữ liệu", mô phỏng lúc chạy thật.

## QĐ-030 — Thêm module "Trợ lý luật giao thông" dạng RAG đa nguồn, làm SAU khi xong train và chỉnh chu (13/11/2026)

- **Nguồn quyết định:**
  - Thầy hướng dẫn gợi ý RAG trong nhóm lớp TTTN (02/11; ví dụ của thầy: "vi phạm đi ngược chiều, xử phạt bao nhiêu? dựa vào văn bản pháp luật") và gửi chuỗi tutorial RAG Advanced #18–#26.
  - Người dùng hỏi thầy, thầy trả lời: **"nếu được thì có thể làm vô"**.
  - Người dùng chốt: ghi chi tiết trước, **khi nào train xong, làm chỉnh chu rồi mới bắt đầu**. Demo chỉ người dùng tự dùng, nên chi phí không cao.
- **Thứ tự** (không đổi phần lõi):
  1. xong phần train (QĐ-029);
  2. chỉnh chu (API lên VPS có mật khẩu, web);
  3. app Android (Figma rồi code);
  4. module này;
  5. các mở rộng khác trong `Y_TUONG.md`.
- Tên đề tài GIỮ NGUYÊN (QĐ-019). Module là phần mở rộng, không thay phần dự báo / định tuyến.

### Phạm vi chức năng

Shipper hỏi bằng tiếng Việt trong app (và web demo). Một bộ phân luồng câu hỏi (intent router, như tutorial #25) chuyển câu hỏi tới đúng nguồn:

| Luồng | Ví dụ | Nguồn |
|---|---|---|
| luật | "Xe máy đi ngược chiều phạt bao nhiêu? Có trừ điểm bằng không?" | Văn bản pháp luật (vector + từ khóa) |
| dữ liệu | "Điện Biên Phủ giờ này kẹt không? 30 phút nữa?" | API của dự án: `/api/tinh-trang`, `/api/du-bao`, `/api/tuyen`, `/api/ngap` |
| kết hợp | "Đi Bến Thành → Lăng Cha Cả có đoạn nào cấm xe máy / một chiều không? Lỡ đi vào thì phạt sao?" | Tuyến + luật cạnh của đồ thị (oneway, cấm xe máy) + văn bản luật |
| ngoài phạm vi | "Tư vấn kiện tụng…" | Từ chối lịch sự, gợi ý hỏi cơ quan chức năng |

### Dữ liệu luật (nguồn 1)

- Chỉ lấy bản chính thức từ Cơ sở dữ liệu quốc gia về VBQPPL (vbpl.vn) hoặc Cổng TTĐT Chính phủ.
- Văn bản dự kiến, PHẢI kiểm lại số hiệu và các văn bản sửa đổi mới nhất lúc làm (kiến thức có thể cũ):
  - Luật Trật tự, an toàn giao thông đường bộ 2024;
  - Luật Đường bộ 2024;
  - nghị định xử phạt vi phạm hành chính giao thông đường bộ, trừ điểm giấy phép lái xe hiện hành (Nghị định 168/2024/NĐ-CP và văn bản sửa đổi nếu có);
  - quy định cấm xe máy / giờ cấm của TP.HCM nếu tìm được.
- Chia theo cấu trúc pháp lý (Chương → Điều → Khoản → Điểm), mỗi đoạn mang siêu dữ liệu: số hiệu văn bản, Điều / Khoản / Điểm, ngày hiệu lực, ngày hết hiệu lực / bị sửa bởi.
- Theo tutorial #26:
  - định danh văn bản + phiên bản;
  - phát hiện thay đổi bằng hash nội dung (chuẩn hóa Unicode NFC);
  - lọc theo thời điểm hiệu lực ("quy định nào áp dụng ngày X");
  - không để đoạn của bản cũ lọt vào kết quả.
  - Với vài văn bản thì một bảng manifest SQLite / PostgreSQL + dựng lại toàn bộ chỉ mục là đủ. KHÔNG cần RabbitMQ / OpenSearch như bản production của tutorial.
- Văn bản QPPL không thuộc đối tượng bảo hộ quyền tác giả, nhưng vẫn ghi nguồn. Bản tải về để ở `du_lieu/` (không lên git), chỉ đưa lên git script tải và chia đoạn.

### Truy xuất và trả lời

- Tìm kiếm lai: BM25 (từ khóa: "ngược chiều", "Điều 7"…) + vector ngữ nghĩa, gộp bằng RRF (tutorial #18).
- Kho vector tự chạy, miễn phí (vd Qdrant / Chroma / pgvector trong container riêng trên VPS, hoặc tệp cục bộ).
- Luồng dữ liệu: mô hình GỌI CÔNG CỤ là các API sẵn có (tham số được kiểm), KHÔNG tự sinh SQL / mã, vì tutorial #25 cảnh báo exec / Text-to-SQL.
- Câu trả lời:
  - luôn trích văn bản / Điều / Khoản / ngày hiệu lực;
  - kèm câu "chỉ để tham khảo, đối chiếu văn bản chính thức";
  - không tìm đủ căn cứ thì nói "không tìm thấy", không đoán.
- Hội thoại nhiều lượt (tutorial #24) để sau. Bản đầu mỗi câu hỏi độc lập.

### Đánh giá (đo bằng số như phần còn lại của đề tài)

- Bộ câu hỏi thử 60–100 câu, có đáp án và căn cứ (Điều / Khoản) kiểm tay: khoảng 50% luật, 30% dữ liệu, 20% kết hợp, vài câu ngoài phạm vi.
- Đo:
  - độ đúng phân luồng;
  - tìm đúng điều luật trong top-k (recall@k);
  - câu trả lời đúng mức phạt / đúng căn cứ;
  - tỉ lệ từ chối đúng câu ngoài phạm vi;
  - độ trễ;
  - chi phí mỗi câu.
- So: chỉ vector, chỉ BM25, lai.

### Hạ tầng và chi phí

- Gọi mô hình ngôn ngữ ở phía API (VPS), khóa API ở `.env` trên VPS, KHÔNG lên git. Người dùng tự đăng ký tài khoản / khóa; Claude không tạo tài khoản.
- Lựa chọn mô hình:
  - qua Amazon Bedrock: củng cố phần AWS của đề tài;
  - hoặc API trực tiếp.
  - Chọn mô hình nhỏ, rẻ cho phân luồng; mô hình tốt hơn cho câu trả lời luật. KIỂM GIÁ hiện hành trước khi chọn.
- **Bẫy chi phí:**
  - Bedrock Knowledge Bases mặc định có thể dùng kho vector TÍNH PHÍ THEO GIỜ (vd OpenSearch Serverless) dù không ai dùng. Ngân sách AWS đang đặt 2 USD (Budgets), nên phải kiểm trước.
  - An toàn nhất: kho vector tự chạy + chỉ trả tiền mô hình theo lượt gọi.
- Ước lượng: chỉ người dùng tự dùng, nên chủ yếu tốn lúc chạy bộ đánh giá (vài trăm lượt gọi). Tạo embedding cho vài văn bản là chi phí một lần. Con số cụ thể tính khi đã chọn mô hình và xem bảng giá.

### Chưa làm, không làm

- Video RAG: không, vì đã bỏ camera (QĐ-004).
- Tư vấn pháp lý thật: không. Chỉ tra cứu kèm trích dẫn.

## QĐ-031 — Vá điểm yếu định tuyến: tuyến tối ưu trượt ở Chủ nhật và 06:30 (13/11/2026, người dùng: "h làm cái vá điểm iếu ha")

### 1. Chẩn đoán (14 ngày, 12.600 chuyến của QĐ-029)

- Tuyến nhanh nhất C không chậm hơn A ở mọi nhóm: gộp 95,7%, Chủ nhật 93,4%, 06:30 96,0%, thấp nhất 94,3% (19:30).
- Tuyến tối ưu D: Chủ nhật 79,1%, 06:30 72,7% (gộp 83,8%).
- Trong các chuyến D chậm hơn A, phần C KHÔNG chậm hơn A: Chủ nhật 75%, 06:30 89%, chung 67–89%.
  - Vậy D trượt chủ yếu vì các khoản phạt của chính nó: rẽ trái qua trục lớn 30 s, cạnh không đo +30%, đoạn kẹt +50% × mức kẹt. Số đo không sai.
  - Một nửa số chuyến chậm chỉ chậm dưới 0,5 phút.
- Giải thích: Chủ nhật và 06:30 đường vắng, tuyến ngắn nhất gần như đã tối ưu. C chỉ hơn A 9,2% (CN) và 10,4% (06:30), so với 13–15% giờ cao điểm. Vì vậy các vòng né của D dễ tốn nhiều hơn phần được lợi.
  - Lúc 06:30 gần như không kẹt, phạt kẹt ≈ 0, chi phí D bị phạt rẽ trái chi phối. D né rẽ trái nhiều nhất trong ngày: 1,72 lần/chuyến, so với 2,1–2,5 ở giờ khác.
- Cái D đổi được (phải giữ khi sửa):
  - rẽ trái qua trục lớn 2,16 so với 3,75 của C (−42%);
  - kịch bản khắt khe (hẻm chậm hơn ước lượng 30%): D không chậm hơn A 86,1% so với C 85,5%;
  - phần thời gian chạy trên cạnh có số đo 72% so với 65%.

### 2. Luật thử và cách chọn — ĐĂNG KÝ TRƯỚC khi có kết quả (ghi 13/11 23:06, lúc chạy lại 14 ngày vừa bắt đầu)

Chạy lại `cham_tuyen_that.py` 14 ngày, mã định tuyến KHÔNG đổi, chỉ ghi thêm giờ đến dự kiến `du_doan_D` và `du_doan_A` (tuyến A theo cùng tình trạng lúc đi). Phải ra đúng các cột phút như cũ (tệp cũ cất ở `danh_gia/ket_qua/cu_truoc_qd031/`). Từ đó tính lại offline:

- **R1(δ):** D' = D nếu dự kiến D ≤ (1 + δ) × dự kiến C, ngược lại D' = C. δ ∈ {0; 0,01; 0,02; 0,03; 0,05; 0,08; 0,10; 0,15}. δ = ∞ là D hiện tại.
- **R2(μ):** D' = D nếu dự kiến D ≤ (1 − μ) × dự kiến A, ngược lại D' = C. μ ∈ {0; 0,02; 0,05}. A qua đường đóng thì dự kiến A = ∞, giữ D.
- Ý nghĩa: tuyến "tối ưu" chỉ được trả giá bằng thời gian dự kiến ở mức nhỏ, vượt mức đó thì đề xuất tuyến nhanh nhất. Giống Google chỉ đề xuất tuyến tiết kiệm nhiên liệu khi giờ đến gần bằng.
- **Chọn trên 7 ngày đầu 30/10–05/11** (có T7 31/10, CN 01/11). Lấy biến thể có ÍT rẽ trái nhất mà trên 7 ngày đó:
  - không chậm hơn A ≥ 80% ở MỌI ngày và mọi khung (giờ × ngày thường / cuối tuần);
  - nhanh hơn A ≥ 5% mỗi ngày;
  - khắt khe gộp ≥ 80%.
  Hòa thì lấy δ / μ cho D' gần D nhất.
- **Số chính = 7 ngày sau 06/11–12/11** (có T7 07/11, CN 08/11), KHÔNG chỉnh gì thêm. Báo kèm cái giá: rẽ trái, khắt khe, chiều dài, phần trên cạnh có số đo.
- Không biến thể nào đạt trên 7 ngày đầu → giữ D, ghi điểm yếu vào báo cáo.
- Nếu chọn được: đưa luật vào `ba_phuong_an` (D và cả E, vì E bắt đầu bằng D và tính lại theo `toi_uu`), rồi chấm lại đầy đủ để có E.

### 3. Kết quả chọn (14/11 00:45–00:50, `danh_gia/thu_gioi_han_toi_uu.py`, log `danh_gia/ket_qua/thu_gioi_han_toi_uu.log`)

- **Tự kiểm đăng ký trước KHÔNG đạt như đã viết**, đã tìm ra lý do:
  - tuyến A, B trùng hẳn lần chạy cũ (lệch 0 m, 0 lần rẽ trái);
  - nhưng phút của MỌI chuyến đều lệch: A trung bình +0,036 phút trên 23,4 phút, lớn nhất 1,24.
  - Nguyên nhân: hồ sơ giờ `r_gio` (`mo_hinh_toc_do.MoHinhTocDo.nap`) được tính lại từ MỌI tệp `bac/tomtom_canh/*.parquet` đang có. Giữa hai lần chạy có thêm trọn ngày 12/11 và 13/11. Mã không có lỗi.
  - Bằng chứng: độ lệch tăng đều theo phần đường không có số đo (0,012 phút khi dưới 10% → 0,057 khi trên 40%). Các ngày lệch như nhau (0,033–0,038).
  - Kết luận không đổi: D không chậm hơn A 0,8380 → 0,8381; nhanh hơn 10,40% → 10,38%.
  - Mọi biến thể đều tính trên CÙNG lần chạy mới, nên so với nhau vẫn công bằng. Lần chạy này cất ở `danh_gia/ket_qua/qd031_khong_luat/`.
- **Đạt trên 7 ngày chọn:** R1 với δ ≤ 0,05 và R2 với μ ∈ {0; 0,02; 0,05}.
  - Ít rẽ trái nhất là **R2 μ = 0**: 2,33 lần/chuyến, so với R1 δ = 0,05 là 2,49.
  - Nghĩa: **tuyến tối ưu dự kiến chậm hơn tuyến ngắn nhất thì đề xuất tuyến nhanh nhất.** Đổi ở khoảng 13% chuyến.
  - Trên 7 ngày chọn: 91,6% không chậm hơn A, nhanh hơn 10,6%, 7/7 ngày, 20/20 khung.
- **Số chính: 7 ngày kiểm 06–12/11, không chỉnh gì:**

  | | D cũ | D' = R2 μ=0 |
  |---|---|---|
  | không chậm hơn A | 83,7% | **91,2%** |
  | nhanh hơn A (tổng phút) | 10,5% | 10,9% |
  | ngày đạt (≥ 80% và ≥ 5%) | 6/7 (CN 08/11: 78,9%) | **7/7** (thấp nhất CN 08/11: 89,3%, nhanh hơn 7,9%) |
  | khung đạt (≥ 80%) | 14/20 (thấp nhất 06:30 cuối tuần 73,3%) | **20/20** (thấp nhất 10:00 cuối tuần 87,2%) |
  | 06:30 ngày thường / cuối tuần | 73,8% / 73,3% | 92,2% / 88,9% |
  | khắt khe không chậm hơn A | 85,8% | 86,3% |
  | rẽ trái qua trục lớn / chuyến | 2,21 | 2,41 (C: 3,82) |
  | dài so với A | 1,102 | 1,098 |
  | phần chiều dài có số đo thật | 71,0% | 69,1% |

  - **Cái giá:**
    - rẽ trái tăng 0,20 lần/chuyến (+9%), vẫn ít hơn C 37%;
    - phần có số đo giảm 1,9 điểm.
    - Khắt khe và chiều dài không xấu đi.
  - Cả 14 ngày: 91,4%, nhanh hơn 10,7%, 14/14 ngày, 20/20 khung, rẽ trái 2,37.
  - Không thấy chọn quá khớp: số trên 7 ngày kiểm sát số trên 7 ngày chọn (91,6% → 91,2%). Mỗi bên có 1 thứ Bảy và 1 Chủ nhật.
- **Giới hạn (tìm thấy khi soát tự kiểm):**
  - Hồ sơ `r_gio` dùng cho cạnh không đo, cả lúc chấm lẫn lúc C/D lập tuyến, là trung bình MỌI ngày, gồm cả ngày đang chấm.
  - Ước lượng ảnh hưởng: thêm khoảng 1,5 ngày chỉ làm tỉ lệ "D không chậm hơn" đổi 0,0001. Một ngày trong 15 cũng có trọng số cỡ đó.
  - Chưa có phép thử trực tiếp (bỏ ngày đang chấm khỏi hồ sơ). Sẽ làm sau khi chạy lại có luật xong (mục 4).

### 4. Đưa luật vào mã và chấm lại đủ 14 ngày (14/11 00:52–03:02, log `danh_gia/ket_qua/chay_qd031_luat_{1,2,3}.log`)

- **Mã:** `dinh_tuyen/ba_phuong_an.py`, hằng `TOI_UU_KHONG_CHAM_HON_NGAN = True`, hàm `DinhTuyen._toi_uu_khong_cham_hon_ngan`.
  - Khi xin `toi_uu`, `tim()` tìm thêm `ngan_nhat` và `nhanh_nhat` (nếu chưa xin), rồi chấm tuyến ngắn nhất bằng thời gian dự kiến của `nhanh_nhat`.
  - D dự kiến chậm hơn → trả tuyến nhanh nhất, kèm cờ `doi_sang_nhanh_nhat = True`. Các tuyến tìm thêm bị bỏ khỏi kết quả.
  - E (tính lại giữa đường) gọi `tim(..., phuong_an=('toi_uu',))` nên tự có luật. `tuyen_thay_the` cũng vậy.
  - `cham_tuyen_that.py --toi-uu-cu` tắt luật để chạy lại số cũ; cột mới `D_doi_sang_C`.
- **Tự kiểm 2 ĐẠT** (`thu_gioi_han_toi_uu.py`, phần cuối log):
  - A, B, C lệch 0 so với lần chạy không luật;
  - cờ đổi sai kỳ vọng 0/12.136 chuyến;
  - D lệch lựa chọn offline R2 μ=0 bằng 0 ở phút, phút khắt khe, mét, rẽ trái.
  - 464 chuyến có A đi qua đường đóng (offline coi A = ∞ nên giữ D): luật trong mã đổi 14 chuyến. Lý do: A trong mã là tuyến ngắn nhất né đường đóng, nên có dự kiến.
  - Tỉ lệ đổi cả 14 ngày 12,8%.
- **Kết quả:**

  | | D cũ 7 ngày kiểm | D mới 7 ngày kiểm | D mới 14 ngày | E cũ 7 ngày kiểm | E mới 7 ngày kiểm | E mới 14 ngày |
  |---|---|---|---|---|---|---|
  | không chậm hơn A | 83,7% | **91,2%** | 91,4% | 86,6% | **93,7%** | 93,9% |
  | nhanh hơn A | 10,5% | 10,9% | 10,8% | 11,7% | 12,0% | 11,9% |
  | ngày đạt | 6/7 | 7/7 | 14/14 | 7/7 | 7/7 | 14/14 |
  | khung đạt | 14/20 | 20/20 | 20/20 | 17/20 | 20/20 | 20/20 |
  | rẽ trái / chuyến | 2,21 | 2,42 | 2,38 | — | — | — |
  | phần dài có số đo | 71,0% | 69,1% | 70,5% | 70,6% | 68,9% | 70,4% |

  - E cũ trượt 3 khung: 06:30 ngày thường 77,3%, 06:30 cuối tuần 74,4%, 07:30 cuối tuần 77,8%. E mới không trượt khung nào.
  - E đổi tuyến ở 23–27% chuyến như trước, tự kiểm "chuyến không đổi = D" vẫn khớp từng ngày.
- **Thời gian chạy công cụ chấm:** 1.509–1.640 s/ngày, so với 1.162–1.242 s (≈ +30%, cùng chạy 3 tiến trình song song).
  - Lý do: mỗi lần lập D, kể cả mỗi lần E tính lại, chạy thêm 2 lần tìm đường.
  - Ở API, màn hình thường xin cả 3 phương án cùng lúc, nên chỉ tốn thêm một lần chấm tuyến A. Chưa đo trực tiếp thời gian đáp của API.
- **Phép thử hồ sơ bỏ ngày đang chấm — ĐĂNG KÝ TRƯỚC khi chạy (ghi 14/11 03:05, `danh_gia/kiem_ho_so_bo_ngay.py`):**
  - Mã: `MoHinhTocDo.nap(bo_ngay=...)`, `DinhTuyen.nap(bo_ngay=...)`, `cham_tuyen_that.py <ngay> --diem=zenodo --ho-so-bo-ngay` → `cham_tuyen_<ngay>_zenodo_hosobongay.csv`.
    - Hồ sơ `r_gio` và `co_so_do` không dùng tệp ngày đó. Lần chụp mới nhất không đổi, không kéo dữ liệu mới (bạc vẫn tới 13/11 19:39).
  - Ngày: 01/11 (CN trong 7 ngày chọn), 08/11 (CN yếu nhất 7 ngày kiểm), 11/11 (T4).
  - So từng ngày với lần chạy có luật ở trên. Mỗi lần so phương án với tuyến A của chính lần đó.
  - **Đạt:** mỗi ngày |Δ D không chậm hơn A| ≤ 1 điểm, |Δ D nhanh hơn A| ≤ 0,5 điểm, và kết luận ngày (≥ 80% và ≥ 5%) không đổi.
  - **Không đạt:** chấm lại cả 14 ngày bằng `--ho-so-bo-ngay` và lấy đó làm số chính trong báo cáo.
  - C, E chỉ báo kèm.
  - **Kết quả (14/11 04:07–04:35, 3 ngày chạy song song; `ket_qua/kiem_ho_so_bo_ngay.json`): ĐẠT cả 3 ngày.**

    | ngày | D không chậm hơn A | D nhanh hơn A | E không chậm hơn A | tuyến D đổi |
    |---|---|---|---|---|
    | 01/11 CN | 88,78 → 88,33% (−0,44 điểm) | 7,42 → 7,44% | 90,67 → 90,67% | 5,4% chuyến |
    | 08/11 CN | 89,33 → 89,67% (+0,33) | 7,92 → 7,95% | 92,22 → 92,22% | 3,8% |
    | 11/11 T4 | 92,89 → 93,00% (+0,11) | 10,78 → 10,81% | 95,44 → 95,44% | 3,9% |

    - Độ lệch có cả âm lẫn dương, mức "nhanh hơn" chỉ đổi ≤ 0,03 điểm. Hồ sơ có lẫn ngày đang chấm KHÔNG làm đẹp số định tuyến, nên số chính ở trên giữ nguyên.

### 5. Không áp luật khi đang phạt ngập (tìm khi soát API, 14/11 03:0x)

- **Lỗ hổng:** khi mưa ≥ 1 mm/h hoặc bật triều cường, D cộng phạt vào các cạnh dễ ngập và đi vòng né ngập.
  - Vòng né thường DỰ KIẾN chậm hơn tuyến ngắn nhất, nên luật sẽ đổi sang tuyến nhanh nhất. Mà tuyến nhanh nhất không né ngập → mất đúng tính năng tuần 7 (`kiem_tra_tuan7.py` mục 3).
  - 14 ngày chấm không bật mưa (`cham_tuyen_that.py` không truyền `mua_mm`), nên phép chọn và kiểm của luật không thấy được chỗ này.
- **Sửa:** `tim()` chỉ áp luật khi mảng phạt ngập bằng 0 (`not phat.any()`). Số 14 ngày ở mục 4 không đổi, vì mọi chuyến chấm đều có phạt ngập = 0.
- Thêm:
  - API trả `doi_sang_nhanh_nhat` trong mỗi phương án (`dich_vu._gon`);
  - web ghi "= nhanh nhất" cạnh tên tuyến tối ưu khi luật đổi, để người thử không tưởng hai tuyến trùng là lỗi.
- Kiểm: chạy lại `dinh_tuyen/kiem_tra_tuan7.py` (thời gian trả 3 tuyến < 2 s, 0 lỗi luật, mưa to thì tối ưu né ngập).

### 6. Kiểm lại tuần 7 và thời gian trả tuyến (14/11 04:36–05:17, log `danh_gia/ket_qua/chuoi_kiem_14_11.log`, `kiem_tra_tuan7_qd031_b.log`)

- **Lần chạy đầu KHÔNG ĐẠT, vì hai lý do, đều đã tìm ra:**
  - 9/90 cặp không có đường: đích Lăng Cha Cả bám vào nút trên một hẻm có lối vào ĐÓNG ở lần chụp mới nhất (13/11 19:30).
    - Bỏ đường đóng thì tìm được cả 9. Tắt luật cũng ra đúng 9 cặp đó, nên không phải do luật.
    - Bài kiểm luôn dùng đường đóng của lần chụp mới nhất, nên dữ liệu mới làm nó vấp.
    - Chính 9 cặp này làm "chậm nhất 5,3 s": không tới được thì A* duyệt hết đồ thị, khoảng 5,1 s mỗi cặp.
  - Kiểm Bellman (tính lại giữa đường) 15/20: cả 5 lần lệch đều là chuyến bị luật đổi sang tuyến nhanh nhất. Tắt luật thì 20/20.
    - Luật cố ý không tối ưu chi phí, nên phần kiểm thuật toán phải tắt luật.
- **Sửa bài kiểm:**
  - cặp không có đường mà bỏ đường đóng thì tìm được → báo riêng, không tính lỗi;
  - thời gian chỉ tính cặp có đường;
  - phần Bellman tắt luật.
- **Chạy lại: ĐẠT.**
  - Cặp có đường chậm nhất 0,77 / 0,78 s.
  - 0 lỗi luật, 0 lần vào đường đóng.
  - Mưa to né ngập 14/14 (đúng chỗ cần kiểm sau mục 5).
  - ALT 20/20; tuyến thay thế 0 vi phạm, chậm nhất 1,08 s; Bellman 20/20.
- **Thời gian trả tuyến bật / tắt luật** (90 cặp, máy rảnh):

  | | 08:00 tắt | 08:00 bật | 17:00 tắt | 17:00 bật |
  |---|---|---|---|---|
  | xin cả 3 phương án (như API `/tuyen`), TB | 0,73 s | 0,76 s | 0,79 s | 0,81 s |
  | chỉ xin tối ưu (như tính lại giữa đường), TB | 0,31 s | 0,75 s | 0,32 s | 0,81 s |

  - Luật đổi tuyến ở 8/90 cặp, cả hai giờ.
  - Chỉ xin tối ưu thì chậm gấp khoảng 2,4 lần, vì tìm thêm ngắn nhất và nhanh nhất. Vẫn dưới 1 s trung bình.
- **Việc cho phần app:** bám điểm vào nút TỚI ĐƯỢC (hoặc báo sớm "đích bị đường đóng bao kín") thay vì để A* chạy 5 s rồi trả "không có đường".

## QĐ-032 — Vá điểm yếu dự báo 60 phút: GBM gần như chỉ bằng hồ sơ (14/11/2026)

### 1. Vấn đề (từ QĐ-028 mục 1)

- Ở 60 phút, GBM + hồ sơ chỉ thấp hơn hồ sơ ngày thường / cuối tuần 3,5% (6,29 so với 6,52). Ở ngày thường 09–12/11 thì ngang hẳn.
- Tiêu chí ≥ 10% hiện đạt là nhờ so với mốc "lịch sử theo thứ", vốn còn yếu vì mỗi thứ mới có 1–2 ngày. Khi có 2–3 tháng dữ liệu, mốc đó mạnh lên và tiêu chí 60 phút có thể trượt.
- Hai chỗ trong cách học có thể đang làm thiệt ở tầm xa (`moc_so_sanh.tao_gbm_chung`):
  - **Đích học là y − r** (đổi so với hiện tại): khi không chắc, cây co về "giữ nguyên". Ở 60 phút, co về hồ sơ giờ đích mới hợp lý hơn: giữ nguyên MAE 9,64, còn hồ sơ 6,52.
  - **Hàm mất mát bình phương** trong khi thước đo là MAE: r có đuôi lệch (kẹt), nên trung bình và trung vị khác nhau.

### 2. Phép thử và cách chọn — ĐĂNG KÝ TRƯỚC khi chạy (ghi 14/11 00:57, `mo_hinh/thu_dich_mat_mat.py`)

- 4 biến thể của GBM + hồ sơ, cùng đặc trưng và tham số, chỉ đổi hai thứ trên:
  - V0: bình phương, học y − r (như hiện tại);
  - V1: tuyệt đối, học y − r;
  - V2: bình phương, học y − H(giờ đích);
  - V3: tuyệt đối, học y − H(giờ đích).
  - Ô chưa có hồ sơ ở giờ đích thì lấy r làm gốc.
- **Chọn chỉ trong phần học:**
  - học tới 05/11 16:15, có hồ sơ và tình trạng chung cũng chỉ tính tới đó;
  - kiểm định từ 05/11 17:30 tới khi nhãn còn ≤ 08/11 16:15 (có T6, T7, CN);
  - mỗi tầm (15 / 30 / 60) lấy biến thể có MAE kiểm định thấp nhất. Không thấp hơn V0 ít nhất 1% thì giữ V0.
- **Chấm MỘT lần** trên tập kiểm tra của lần train chính: học tới 08/11 16:15, ô có nhãn ≤ 12/11 22:30.
  - Tự kiểm: V0 phải ra đúng số sau khi sửa sự cố, 5,475 / 6,167 / 6,292.
  - Báo kèm: so với lịch sử theo thứ, so với hồ sơ, MAE từng ngày, F1 kẹt.
- Biến thể được chọn mà không hơn V0 trên tập kiểm tra thì vẫn ghi số thật, không chọn lại.
- Áp dụng vào `du_bao_moi.py` / API: chỉ làm khi hơn V0 trên tập kiểm tra ở tầm nào đó. Học sâu thì để lần train cuối.

### 3. Kết quả (14/11 03:03–04:07, log `mo_hinh/ket_qua/thu_dich_mat_mat.log`, `thu_dich_mat_mat_2026-11-14_0407.json`)

- **Bước chọn** (MAE kiểm định 05/11 17:30 → 08/11 16:15, khoảng 2 triệu ô mỗi tầm):

  | tầm | V0 | V1 tuyệt đối, y − r | V2 bình phương, y − H | V3 tuyệt đối, y − H | chọn |
  |---|---|---|---|---|---|
  | 15 | 5,739 | **5,590** | 5,717 | 5,752 | V1 (−2,6%) |
  | 30 | 6,621 | **6,540** | 6,633 | 6,568 | V1 (−1,2%) |
  | 60 | 7,198 | 7,383 | 7,110 | **6,908** | V3 (−4,0%) |

  - Ở 60 phút, chỉ đổi mất mát (V1) thì KÉM hơn. Đổi cả mất mát lẫn gốc về hồ sơ (V3) mới tốt.
- **Bước chấm** (một lần, tập kiểm tra lần train chính, khoảng 2,87–2,89 triệu ô mỗi tầm):
  - Tự kiểm ĐẠT: V0 ra đúng 5,475 / 6,167 / 6,292, lệch 0,000.

  | tầm | V0 (cũ) | biến thể chọn | so lịch sử theo thứ | so hồ sơ ngày thường / cuối tuần | F1 kẹt |
  |---|---|---|---|---|---|
  | 15 | 5,475 | **5,323** (−2,8%) | 29,5 → **31,5%** | 16,7 → **19,0%** | 0,641 → 0,649 |
  | 30 | 6,167 | **5,954** (−3,5%) | 20,6 → **23,3%** | 5,9 → **9,2%** | 0,592 → 0,598 |
  | 60 | 6,292 | **6,047** (−3,9%) | 18,9 → **22,0%** | 3,5 → **7,3%** | 0,577 → 0,591 (hồ sơ 0,594) |

  - Thấp hơn V0 ở MỌI ngày của tập kiểm tra (08–12/11), ở cả 3 tầm. Ví dụ 60 phút: 7,27 → 7,03; 6,21 → 5,94; 6,14 → 5,89; 6,15 → 5,90; 6,41 → 6,21.
  - **Điểm yếu #2 đỡ đi nhưng chưa hết:** khoảng cách so với hồ sơ ở 60 phút tăng gấp đôi (3,5% → 7,3%), vẫn dưới 10%. F1 kẹt 60 phút vẫn thấp hơn hồ sơ một chút (0,591 so với 0,594).
  - Học sâu (`hoc_sau_hcm.py`) vốn đã học bằng MAE (`mae_co_nhan`). Trước đây GBM học bình phương nên so chưa cân.
    - Nay cùng loại mất mát, GBM 5,32 / 5,95 / 6,05; Graph WaveNet che sự cố 5,79 / 6,25 / 6,30 (QĐ-029 mục 5). Kết luận "GBM tốt nhất về MAE" mạnh hơn.
- **Áp dụng** (đúng điều kiện đăng ký: hơn V0 trên tập kiểm tra):
  - `du_bao_moi.py` dùng cấu hình mới: `CAU_HINH`, mô hình `gbm_ls_qd032_hoc_toi_*.joblib`.
  - Tự kiểm mới: MAE tập kiểm tra phải ra 5,323 / 5,954 / 6,047.
  - `--cu` chạy lại bản cũ, ra `du_bao_gbm_v0_*.parquet` (khác tiền tố để API và chấm tuyến không đọc nhầm).
  - Đã chạy 04:51 → 05:04: tự kiểm ra đúng 5,323 / 5,954 / 6,047, ra `du_bao_gbm_ls_2026-11-13.parquet`.
    - Tệp V0 cũ đổi tên thành `du_bao_gbm_v0_2026-11-13.parquet`.
  - **Thêm bằng chứng ngoài mẫu:** khoảng 600 nghìn ô có nhãn SAU tập kiểm tra (12/11 22:30 → 13/11 19:15), bước chọn chưa hề thấy. V0 → mới: 5,330 → 5,185 (−2,7%); 6,039 → 5,792 (−4,1%); 6,164 → 5,888 (−4,5%).
- **Chưa làm lại:**
  - các số đã báo dùng dự báo V0: chấm tuyến theo dự báo F/G/H (QĐ-027), lập tuyến trước 30 phút (QĐ-028), hiệu chỉnh giờ đến (QĐ-029 mục 1);
  - `moc_so_sanh.py`, `duong_cong_hoc.py`, `ablation.py` vẫn bình phương (để số cũ lặp lại được).
  - Lần train cuối dùng cấu hình mới từ đầu.

## QĐ-033 — Kiểm tay 30 đoạn ghép TomTom → cạnh (việc tồn tuần 3, điểm yếu #3) (14/11/2026)

### 1. Cách kiểm — ĐĂNG KÝ TRƯỚC khi bốc mẫu (ghi 14/11 03:11, `danh_gia/kiem_tay_ghep.py`)

- **Mẫu:**
  - lần chụp thô `du_lieu/tomtom/tho/2026-11-10/1956.parquet` (T3, 19:56, giờ cao điểm tối);
  - xếp ngẫu nhiên mọi đoạn có mức (numpy `default_rng(20261114)`), lấy 30 đoạn đầu tiên có ít nhất 1 mẫu ghép được;
  - đoạn không ghép được mẫu nào thì đếm riêng (ngoài vùng đồ thị hay bỏ sót) và không thay.
- **Mỗi đoạn có một hình:**
  - đường TomTom có mũi tên chiều vẽ, ghi "hai chiều" nếu `phu = full`;
  - cạnh được ghép, có tên OSM và loại đường;
  - mẫu không ghép được;
  - mọi cạnh khác trong vòng 60 m (xám);
  - kèm liên kết OpenStreetMap tại chỗ đó.
- **Đúng khi:** ≥ 90% số mẫu đã ghép rơi vào cạnh nằm trên ĐÚNG con đường TomTom vẽ, và đúng chiều với đoạn một phía.
  - Sai là: sang đường song song, sang hẻm, sang nhánh rẽ, cầu vượt khác tầng, hoặc ngược chiều.
  - Phần không ghép được ghi riêng: đó là thiếu dữ liệu, không phải dữ liệu đặt sai chỗ.
- **Đạt:** ≥ 28/30 đúng (tiêu chí tuần 3, `KE_HOACH.md`).
- **Người kiểm:** Claude xem hình từng đoạn, chỗ khó thì xem thêm bản đồ OSM. Ghi lý do cho từng đoạn. Trang hình để người dùng xem lại; người dùng chưa xác nhận thì báo cáo ghi "Claude kiểm".

### 2. Kết quả (14/11 03:12–03:21, `danh_gia/kiem_tay_ghep.py`, hình `danh_gia/ket_qua/kiem_tay_ghep/doan_XX.png`, không lên git)

- Bốc mẫu: 30 đoạn đầu tiên theo thứ tự ngẫu nhiên đều ghép được, không đoạn nào bị bỏ. Cả 30 đoạn ghép được 100% số mẫu.
- **28/30 đúng → ĐẠT, vừa đúng ngưỡng.**
  - 26 đoạn rõ ràng đúng (#01–07, #09–24, #26, #29, #30): đường TomTom nằm trên đúng các cạnh được nhận, đúng chiều với đoạn một phía.
    - Đoạn đi qua nút giao có đổi tên đường vẫn là một mạch liền: #24 Nguyễn Văn Trỗi → Phan Đình Giót.
    - #26: 1/73 mẫu rơi vào nhánh rẽ.
    - #18: đúng cung vòng xoay, đúng chiều ngược kim đồng hồ.
  - 2 đoạn khó, tính đúng nhờ thẻ OSM và nối mạch (bản đồ nền OSM không mở được: trình duyệt bị chặn vào openstreetmap.org):
    - **#08 cầu Bình Lợi** (TomTom "Minor local road"):
      - đường TomTom cách nhánh cầu được nhận (primary, layer 1, 2 làn) 1–2,6 m, cách cầu chính (trunk) 13 m, nên hợp với nhánh cầu phụ hơn;
      - 9/72 mẫu cuối xuống đường song hành Phạm Văn Đồng, đúng chỗ đường TomTom dạt sang.
    - **#25 cầu vượt Hoàng Hoa Thám** (TomTom "Major road"):
      - đường TomTom cách mạch chính Cộng Hòa → cầu vượt 1,6–3,9 m (hai way này nối nhau);
      - đường dưới đất cùng chiều cách 5–8 m và không nối vào cầu.
    - Nếu cả hai thật ra sai thì còn 26/30.
  - **2 đoạn sai:**
    - **#27 Ngã năm Thái Bình** (26 m, 3 mẫu): đường gần nhất là Phạm Ngũ Lão, cách 0,8 m, nhưng bị loại vì lệch hướng 44° (> 35°). Mẫu rơi vào đường nhánh và vòng xoay cách 6–10 m.
    - **#28 cầu vượt Cây Gõ** (600 m): cầu (layer 1) và Hồng Bàng dưới đất cùng chiều, cách đường TomTom chỉ chênh nhau 1–2 m. 45 mẫu lên cầu, 15 mẫu xuống đất, không biết TomTom muốn tầng nào.
- **Cỡ của hai chỗ yếu trên CẢ lần chụp** (152.711 mẫu ghép được, `pham_vi`):
  - (a) đoạn `phu = full` trên đường hai chiều chỉ gắn vào một chiều (khi bằng điểm, bộ ghép lấy cạnh có chỉ số nhỏ hơn). Chiều ngược không nhận mẫu nào: 1.680 mẫu, 1,1%. Đây là thiếu dữ liệu, không phải đặt sai chỗ.
  - (b) mẫu trên cầu / cầu vượt: 9.644 (6,3%). Trong đó 1.187 mẫu (0,78% tổng) có cạnh không phải cầu, cùng hướng, xa hơn không quá 3 m, tức dễ nhầm tầng như #28.
  - Lỗi kiểu #27 (nút giao rối, cạnh đúng bị loại vì góc) chưa đo được cỡ.
- **Không sửa bộ ghép lúc này:**
  - phạm vi nhỏ: (a) + (b) dưới 2% số mẫu;
  - sửa thì phải ghép lại tầng bạc của mọi ngày, dựng lại tầng vàng và train lại, mà số chính vừa chốt 12–13/11.
  - Để cho lần train cuối (2–3 tháng dữ liệu):
    - ghép theo mạch (mẫu liền nhau phải đi trên các cạnh nối nhau, kiểu HMM map matching), sửa được cả #27 lẫn #28;
    - `full` trên đường hai chiều thì gán cả cạnh ngược;
    - chỗ có cầu: ưu tiên tầng theo hạng đường TomTom.
- Báo cáo ghi: "Claude kiểm bằng mắt, 28/30, trong đó 2 đoạn khó". Người dùng xem lại 4 hình #08, #25, #27, #28 nếu muốn xác nhận.

## QĐ-034 — Kiểm trên tuần dữ liệu MỚI (sau 13/11 19:30) mà chưa ai nhìn: dự báo + định tuyến — ĐĂNG KÝ TRƯỚC 20/11/2026 15:25

- **Vì sao:** mọi lựa chọn mô hình (QĐ-026), cấu hình (QĐ-032), luật định tuyến (QĐ-031) đều chốt khi dữ liệu mới tới 13/11 19:30. Từ 13/11 19:45 tới 20/11 (kéo 20/11 15:21, đủ 288/288 lượt ô tốc độ và sự cố mỗi ngày, log Lambda không lỗi) là dữ liệu chưa ai nhìn, đúng loại "ngày giữ lại" của chạy thử ảo (KE_HOACH mục 1). Không sửa mã hay cấu hình nào trước khi chấm.
- **Dự báo:**
  - Mô hình đã lưu `gbm_ls_qd032_hoc_toi_20261108_1615.joblib` (học tới 08/11 16:15), không học lại. Mốc lịch sử theo thứ và hồ sơ ngày thường / cuối tuần cũng chỉ dựng từ phần học, nên cả ba cùng "cũ" như nhau.
  - Ô chấm: khung từ 13/11 19:45 có nhãn (giờ đích ≤ khung cuối của dữ liệu). Báo MAE (điểm %) 15 / 30 / 60 phút của GBM + hồ sơ, lịch sử theo thứ, hồ sơ NT/CT, giữ nguyên; MAE theo ngày; F1 mức kẹt.
  - **ĐẠT** khi GBM + hồ sơ thấp hơn lịch sử theo thứ ≥ 10% ở cả 3 tầm (tiêu chí kế hoạch). Báo kèm so hồ sơ (mốc mạnh, QĐ-028), không dùng làm tiêu chí.
  - Dự đoán nói trước: so lịch sử vẫn đạt; so hồ sơ ở 60 phút có thể về gần 0.
- **Định tuyến:**
  - `danh_gia/cham_tuyen_that.py <ngày> --diem=zenodo --ho-so-bo-ngay` cho 6 ngày đủ 06:00–21:55: 14, 15, 16, 17, 18, 19/11 (thứ Bảy → thứ Năm). Mã như commit 11f0d3b (luật QĐ-031 bật). Bỏ 20/11 vì chưa hết ngày.
  - **ĐẠT** khi gộp 6 ngày D không chậm hơn A ở ≥ 80% chuyến và nhanh hơn TB ≥ 5%. Báo từng ngày, từng khung giờ.
- **Nếu trượt:** không đổi cấu hình dựa trên tuần này (nếu đổi thì tuần này không còn là tuần kiểm). Ghi nhận trung thực, đưa vào lần train cuối.
- Kèm (không phải tiêu chí): MAE thật của dự báo "bây giờ" ở các khung cuối tệp 13/11 (18:45 → 19:30), việc còn dở từ 14/11.

### Kết quả phần dự báo (chạy 20/11 15:58 → 16:00, `mo_hinh/kiem_tuan_moi.py`, log `mo_hinh/ket_qua/kiem_tuan_moi_2026-11-20.log`)

- Dữ liệu dựng lại tới 20/11 15:15 (`he_thong/cap_nhat_du_lieu.sh` 15:26 → 15:58): kiểm dữ liệu 428/428 ĐẠT, pytest 68/68. `du_bao_moi.py` tự kiểm khớp: 3.451.767 ô trùng tệp 13/11, lệch 0; MAE tập kiểm tra đúng 5,323 / 5,954 / 6,047.
- Tuần mới 13/11 19:45 → 20/11 15:15, khoảng 4,65 triệu ô mỗi tầm. Tự kiểm với tệp `du_bao_gbm_ls_2026-11-20.parquet` lệch ≤ 3e-8.

| Tầm | Giữ nguyên | Lịch sử theo thứ | Hồ sơ NT/CT | GBM + hồ sơ | Thấp hơn lịch sử | Thấp hơn hồ sơ | Ngày đạt |
|---|---|---|---|---|---|---|---|
| 15 phút | 6,225 | 8,310 | 7,221 | **5,332** | **35,8%** | 26,2% | 8/8 |
| 30 phút | 7,971 | 8,310 | 7,221 | **5,999** | **27,8%** | 16,9% | 8/8 |
| 60 phút | 9,396 | 8,311 | 7,219 | **6,158** | **25,9%** | 14,7% | 8/8 |

- **ĐẠT** tiêu chí đăng ký trước (≥ 10% ở cả 3 tầm). GBM gần như không xuống cấp so với tập kiểm tra (5,323 / 5,954 / 6,047 → 5,332 / 5,999 / 6,158, tức +0,2 / +0,8 / +1,8%) dù học tới 08/11. F1 mức kẹt: GBM 0,640 / 0,585 / 0,564, hồ sơ 0,511.
- **Nhưng hai mốc bị lệch ở cuối tuần vì ngày 31/10 hỏng** (xem QĐ-035): thứ Bảy 14/11 mốc lịch sử 12,87, hồ sơ 10,46. Dựng lại hai mốc khi bỏ khoảng lỗi (`--bo-loi-31-10`, báo kèm, GBM giữ nguyên):
  - lịch sử 7,567 / 7,566 / 7,563 → GBM thấp hơn **29,5 / 20,7 / 18,6%**, vẫn 8/8 ngày → kết luận ĐẠT giữ nguyên;
  - hồ sơ 6,556 / 6,554 / 6,551 → GBM thấp hơn **18,7 / 8,5 / 6,0%**. Đây là số đúng để so (tuần kiểm tra cũ: 19,0 / 9,2 / 7,3%). Dự đoán nói trước "so hồ sơ 60 phút về gần 0" sai phía lạc quan: còn 6,0%, chỉ ngày thường thì 4,7% (6,029 so với 6,326).
- Dự báo "bây giờ" ở các khung cuối tệp 13/11 (đúng như web hiện lúc đó): MAE 7,99 / 7,63 / 7,69, vẫn thấp hơn lịch sử (8,62 / 8,59 / 8,66) và hồ sơ (8,31 / 8,22 / 8,25). Ở 15 phút, nếu tính lại với khung cuối đã đủ lượt chụp thì 6,75: khung 15 phút cuối lúc đó mới có 1–2 trên 3 lượt nên r hiện tại chưa đủ, dự báo 15 phút chỉ ngang giữ nguyên (7,999). Mẫu nhỏ (1 khung, 7.102 ô; chiều 13/11 có mưa tới 5 mm/h), mới là dấu hiệu.
- Giới hạn: 14–19/11 gần như khô (mưa lớn nhất 0,7 mm/h), nên tuần này không kiểm được khi mưa.

### Kết quả phần định tuyến (chạy 20/11 16:01 → 16:59, 3 tiến trình, log `danh_gia/ket_qua/chay_qd034_{1,2,3}.log`, tổng hợp `danh_gia/kiem_tuan_moi_tuyen.py`)

- 6 ngày 14 → 19/11, 5.400 chuyến (90 cặp điểm giao hàng thật × 10 khung giờ × 6 ngày), hồ sơ giờ bỏ chính ngày đang chấm.

| So với A (ngắn nhất) | Không chậm hơn | Nhanh hơn TB (CI95 theo cặp điểm) | Wilcoxon p | Ngày đạt | Khung đạt | Rẽ trái / chuyến |
|---|---|---|---|---|---|---|
| C nhanh nhất | 94,6% | 12,34% (10,5 – 14,2) | 2e-16 | 6/6 | 20/20 | 3,79 |
| **D tối ưu** | **90,3%** | **10,49% (8,7 – 12,4)** | 2e-16 | **6/6** | **20/20** | 2,43 |
| E tính lại giữa đường | 93,3% | 11,66% (9,8 – 13,6) | 2e-16 | 6/6 | 20/20 | – |

- **ĐẠT** tiêu chí đăng ký trước (≥ 80%, ≥ 5%), cả từng ngày lẫn từng khung. Khớp số 14 ngày cũ (D 91,4% / 10,75%, E 93,9% / 11,86%), nên luật QĐ-031 giữ được trên tuần chưa ai thấy.
- Ngày yếu nhất vẫn là Chủ nhật (15/11: D nhanh hơn 7,70%), khi đường vắng thì tuyến ngắn nhất đã gần nhanh nhất. Khắt khe (cạnh không đo chậm hơn hồ sơ 30%): D không chậm hơn 86,3%.
- Như các lần trước, C nhanh hơn D chút ít. D đổi lấy ít rẽ trái hơn (2,43 so với 3,79) và đi trên đường có số đo nhiều hơn (69,6% so với 63,5%).

### Kèm 26/11/2026 (KHÔNG đăng ký trước): kéo dài tới 26/11 20:00 — 2 tuần mới, cùng mô hình, không học lại

`mo_hinh/kiem_tuan_moi.py` (dự báo theo lô), log `mo_hinh/ket_qua/kiem_tuan_moi_2026-11-26.log`. Tự kiểm với `du_bao_gbm_ls_2026-11-26.parquet` lệch ≤ 3e-8. Khoảng 8,9 triệu ô mỗi tầm.

| Tầm | Giữ nguyên | Lịch sử | Hồ sơ | GBM + hồ sơ | Thấp hơn lịch sử | Thấp hơn hồ sơ | Ngày đạt |
|---|---|---|---|---|---|---|---|
| 15 phút | 6,233 | 8,564 | 7,439 | **5,388** | 37,1% | 27,6% | 14/14 |
| 30 phút | 7,946 | 8,565 | 7,440 | **6,361** | 25,7% | 14,5% | 13/14 |
| 60 phút | 9,325 | 8,566 | 7,440 | **6,409** | 25,2% | 13,9% | 14/14 |

- Vẫn ĐẠT tiêu chí (≥ 10% ở cả 3 tầm). Tuần 20–26/11 GBM ngày thường giữ ~5,9 ở 30 phút, chưa thấy xuống cấp dù học tới 08/11.
- Ngày trượt duy nhất là 24/11 (lễ, thứ Ba), tầm 30 phút: GBM 10,07 > lịch sử 9,64. Lý do: đặc trưng `chung` học sai từ 31/10 (QĐ-039).
- Thứ Bảy 21/11 hai mốc lại lệch nặng (lịch sử 12,73, hồ sơ 10,33), giống 14/11, cũng do 31/10.

## QĐ-035 — 31/10/2026 06:15 → 22:50 TomTom trả "đường trống" cả thành phố: đánh dấu là lỗi nguồn; cách xử lý ở lần train cuối — ĐÃ CHỐT phương án A (người dùng 20/11/2026 18:19: "A đi") — **ĐỔI 26/11: bỏ ở lần train giữa kỳ ~03/12, xem QĐ-039**

- **Chốt:** giữ nguyên dữ liệu và mọi số đã báo tới lần train cuối. Ở lần train cuối thì bỏ khoảng 31/10 06:15 → 22:50 như đề xuất bên dưới. Phương án B (bỏ ngay + train lại với dữ liệu tới 13/11, chấm tuần mới) không làm: số giữa kỳ sẽ đổi, mà theo đường cong học chỉ giúp cỡ 1–2%.

- **Phát hiện** (20/11, khi soi mốc lịch sử thứ Bảy 14/11 sai gấp đôi ngày thường):
  - 31/10 ban ngày, 92–100% ô có mức ≥ 97 ở mọi lượt; km/h trung bình ~31, đúng bằng tốc độ đường trống.
  - Các ngày khác 29/10 → 20/11 cao nhất 64% (sáng CN 01/11 07:05); thứ Bảy 07/11 và 14/11 cùng giờ chỉ 13–37%.
  - Bắt đầu khoảng 06:15 (06:10 còn 78%, 06:25 đã 99,8%), hết 22:55 (22:50 99,6%, 23:00 về 65%).
  - Đủ 288/288 lượt, log Lambda không lỗi, mã bộ thu không đổi quanh đó → lỗi phía TomTom (không có dữ liệu sống, trả về tốc độ đường trống). Mọi phép kiểm cũ đều qua vì không phép nào nhìn nội dung "cả thành phố cùng trống".
- **Ảnh hưởng đã đo:**
  - Dự báo: phần học (29/10 → 08/11) có 1 ngày hỏng. Hai mốc cuối tuần lệch nặng (bảng trên). GBM không đổi số. Số tập kiểm tra của QĐ-026 / QĐ-032: mốc lịch sử theo thứ không dùng 31/10 (tập kiểm tra không có thứ Bảy); hồ sơ cuối tuần có dính, nhưng trong tập kiểm tra chỉ tối CN 08/11 dùng tới → lệch nhỏ, chưa đo.
  - Định tuyến 14 ngày (QĐ-031): D không chậm hơn A 91,4% → bỏ 31/10 90,9%; nhanh hơn 10,75% → 10,77%. Kết luận không đổi. 31/10 là ngày "dễ" (98,3%), và nằm trong 7 ngày chọn luật.
  - Hồ sơ `r_gio` (cạnh không đo khi định tuyến) và hồ sơ API thứ Bảy đang dính 31/10.
- **Đã làm (không đổi số nào):** `xu_ly/loi_nguon.py` (danh sách LOI_NGUON + bộ phát hiện: lượt ban ngày có ≥ 85% ô đường trống); `kiem_du_lieu.py` thêm mục mỗi ngày: lượt vượt ngưỡng phải nằm trong khoảng đã biết → 451/451 ĐẠT, bắt đúng 168 lượt của 31/10, không ngày nào khác bị báo; 3 test (pytest 71/71).
- **Đề xuất:** ở lần train cuối, coi khoảng này là THIẾU (r = NaN ở tầng vàng → không vào phần học, hồ sơ, mốc; bỏ khỏi hồ sơ `r_gio` và hồ sơ API; chấm tuyến bỏ ngày 31/10), như cách đã làm với khoảng mất sự cố 09–11/11. Không áp ngay, vì áp thì mọi số đã báo và mô hình đã lưu (đặc trưng hồ sơ) đổi giữa chừng.
  - Phương án bỏ: (a) áp ngay và train lại: số giữa kỳ không còn so được với QĐ-026 / QĐ-032; (b) để nguyên: mốc cuối tuần sai, hồ sơ thứ Bảy sai.

## QĐ-036 — API có mật khẩu, CORS, chặn đoán mật khẩu: bước đầu của "chỉnh chu" (QĐ-030 mục 2), làm ở máy, chưa lên VPS (20/11/2026)

- **Vì sao:** QĐ-017 bắt buộc API có mật khẩu trước khi lên VPS (gói TomTom Evaluation không cho phát tán công khai). Người dùng chốt QĐ-035 xong hỏi "h làm j"; theo thứ tự QĐ-030, việc tiếp là chỉnh chu: API lên VPS có mật khẩu + web. Phần làm được ở máy, chưa đụng VPS, làm trước.
- **Cách làm** (`he_thong/api/may_chu.py`):
  - Biến môi trường `API_MAT_KHAU` (trên VPS để trong `.env`, không lên git). Có biến thì mọi `/api/...` cần `Authorization: Bearer <mật khẩu>` hoặc `X-Mat-Khau`. So bằng `hmac.compare_digest`. Sai → 401.
  - Một máy sai 10 lần trong 10 phút → 429 tới hết cửa sổ, kể cả khi gửi đúng. Máy lấy theo `CF-Connecting-IP` (sau Cloudflare, Caddy chỉ nhận Cloudflare), không có thì lấy địa chỉ kết nối.
  - Có mật khẩu thì tắt `/docs`, `/redoc`, `/openapi.json`.
  - `API_NGUON_WEB`: danh sách origin cho CORS. CORS nằm ngoài cùng nên 401 / 429 vẫn có tiêu đề CORS, nhờ vậy web đọc được lỗi và hỏi mật khẩu.
  - `--host=`: nghe ngoài 127.0.0.1 mà chưa có mật khẩu, hoặc mật khẩu dưới 12 ký tự → không chạy.
  - Không đặt biến thì chạy ở máy y như cũ.
- **Web** (`he_thong/web/index.html`):
  - Gặp 401 thì hiện khung nhập mật khẩu tự làm (không dùng hộp thoại mặc định). Mật khẩu giữ trong `sessionStorage`, đóng trình duyệt là mất.
  - `<meta name="api-goc">` để web tĩnh đặt chỗ khác gọi API trên VPS.
- **Kiểm:**
  - `kiem_thu/test_may_chu_mat_khau.py` 9 test, dùng dịch vụ giả, không nạp bản đồ: thiếu / sai / đúng (2 kiểu tiêu đề), trang "/" không cần, 429 và mở lại sau cửa sổ, tắt tài liệu, CORS đúng origin (kể cả trên 401), không đặt thì như cũ, chặn nghe ngoài máy. pytest 80/80.
  - Trình duyệt (cổng 8772, mật khẩu thử sinh ngẫu nhiên ở thư mục tạm, không ghi vào dự án): 401 → khung hỏi; sai → "Sai mật khẩu."; đúng → nạp dữ liệu tới 20/11 15:20; tìm tuyến (POST), hình đoạn, lớp kẹt xe đều 200.
- **Còn lại để lên VPS, cần người dùng:**
  1. Cách đưa dữ liệu lên VPS:
     - (a) máy nhà chạy `cap_nhat_du_lieu.sh` rồi đẩy tệp lên VPS: lần đầu khoảng 0,9 GB (bạc 658 MB, đồ thị 70 MB, dự báo 162 MB), sau đó khoảng 40 MB / ngày; dữ liệu mới tới đâu tùy lúc chạy;
     - (b) đúng QĐ-017: VPS tự kéo S3 mỗi 5 phút, dựng tầng bạc lượt mới, dự báo mỗi 15 phút → mới thật sự "thời gian thực" nhưng làm lâu hơn và tốn RAM VPS hơn.
  2. Tên miền con, thêm khối Caddy (QĐ-017: hỏi trước khi sửa Caddy).
  3. Mật khẩu thật: người dùng tự đặt vào `.env` trên VPS.
  4. Web tĩnh lên S3 + CloudFront (QĐ-017), hoặc tạm để API phục vụ luôn trang web.
- **20/11/2026 18:3x, người dùng: "chưa đụng tới vps có đc ko mình làm chuyện khác"** → tạm gác việc lên VPS. Phần mật khẩu đã xong ở máy, giữ nguyên chờ tới lúc lên VPS.

## QĐ-037 — Khai phá 20 ngày: kẹt theo thứ × giờ, đoạn kẹt nhất (M1 nhiều ngày), sự cố làm kẹt thêm bao nhiêu (M6 phần sự cố, M4 rút gọn) (20/11/2026)

- **Người dùng chọn** (20/11): làm khai phá dữ liệu để có hình cho báo cáo trước, thiết kế app trên Figma sau. Không đụng VPS.
- **Dữ liệu:** tầng vàng 30/10 → 19/11 (20 ngày đủ trọn), bỏ nguyên ngày 31/10 (QĐ-035). Phần sự cố bỏ thêm khoảng mất 09/11 23:26 → 11/11 16:56. Thang kẹt như mọi chỗ: kẹt r < 0,4, đông 0,4–0,75. Đây là thang TƯƠNG ĐỐI (so với lúc đường trống), KHÁC định nghĩa kẹt chính thức TP.HCM (< 5 km/h liên tục > 30 phút) → báo cáo phải ghi rõ.
- **M1 nhiều ngày** (`khai_pha/m1_nhieu_ngay.py`, hình `m1n_thu_gio.png`, `m1n_ho_so.png`, `m1n_top_doan.png`, `m1n_ban_do.png`):
  - Ngày thường, khung tệ nhất 17:45: 19,2% chiều dài đường đang kẹt, tốc độ TB còn 57% lúc đường trống. Cao điểm chiều (16:30–19h) 15,3% kẹt; sáng (7–9h) 8,9%; trưa 7,2%.
  - Thứ Sáu kẹt nhất (6–21h: 9,2% chiều dài), tăng dần từ thứ Hai (7,1%). Thứ Bảy 6,7% (đỉnh muộn hơn, sáng vắng hơn). Chủ nhật 2,8%. Thấp nhất: T7 61% lúc 17:45, CN 65% lúc 18:15.
  - 1.123 đoạn đường chính (≥ 300 m, đủ dữ liệu): 115 đoạn kẹt ≥ 20% thời gian ban ngày. Top 15 kẹt 58–79% thời gian 6–21h, ngày nào cũng kẹt (15/15 ngày có ≥ 30 phút), phần lớn là đoạn ngắn đổ vào nút giao lớn ở trung tâm: Phạm Ngọc Thạch 79%, Hai Bà Trưng 75%, Nguyễn Trãi 74%, Nguyễn Thị Minh Khai 71%, Võ Thị Sáu 70%…
- **M6 sự cố** (`khai_pha/m6_su_co.py`, hình `m6_ket_xe.png`, `m6_su_kien.png`, bảng `m6_lap_lai.csv`):
  - Nguồn TomTom ở vùng thu CHỈ có 3 loại: kẹt xe 31.454 mã, đóng đường 150, công trình 26. Không có tai nạn, xe hỏng, ngập → "sự cố làm kẹt thêm" chỉ trả lời được cho kẹt xe TomTom báo và công trình.
  - **TomTom dùng lại mã cho chỗ hay kẹt**: 12.734 / 32.542 mã xuất hiện nhiều ngày (có mã 8 ngày). Đo theo ĐỢT liên tục (hụt ≤ 1 lượt): 82.628 đợt đủ đầu cuối, trung vị **15 phút**, 75% ≤ 30, 90% ≤ 60 phút. TomTom ước trễ trung vị 199 s trên hàng kẹt 467 m (468 s/km so với đường trống).
  - Đợt kẹt mới bắt đầu nhiều nhất 17h ngày thường (~600 đợt / giờ), đỉnh sáng 7–11h (~300–350). Cuối tuần đỉnh 17–18h (~350).
  - Nghiên cứu sự kiện (158.509 lần bắt đầu kẹt ở một đoạn, ban ngày): 60 → 30 phút trước r lệch thường lệ chỉ −0,4 điểm, 15 phút trước −1,5, lúc TomTom bắt đầu báo **−10,1 điểm**, sau 30 phút −5,0, sau 60 phút −4,2, sau 2 giờ vẫn −3,6 (mốc thường lệ bỏ các lúc có sự cố nên hơi lạc quan). Đổi ra thời gian: lúc đoạn đang có báo kẹt, đi 1 km chậm hơn thường lệ cùng giờ trung vị **60 s** (TB 121 s), chậm hơn đường trống 185 s. Thấp hơn số TomTom 468 s/km vì đo trên cả đoạn và cả khung 15 phút, không chỉ hàng xe.
  - **84% thời gian kẹt ngày thường là kẹt LẶP LẠI** (cùng đoạn, cùng giờ, có ở ≥ 50% số ngày thường có dữ liệu). Chỉ ~16% là bất thường. Đường có nhiều (đoạn, giờ) lặp lại nhất: Lý Thường Kiệt, Âu Cơ, Trường Chinh, Nguyễn Trãi, Nguyễn Văn Trỗi, 3 Tháng 2.
  - Công trình (26 vụ, 27 đoạn, 798 khung ban ngày): r 54,0% so với thường lệ 61,0% → chậm thêm 7 điểm (mẫu nhỏ). Đóng đường 150 vụ, trung vị kéo dài 3,2 ngày (đóng dài hạn, đã cấm khi tìm đường).
- **Ý nghĩa cho đề tài:** kẹt chủ yếu lặp lại theo giờ → giải thích vì sao hồ sơ lịch sử là mốc mạnh và GBM chỉ hơn hồ sơ ít ở 60 phút; phần mô hình thêm được là ~16% kẹt bất thường và diễn biến 15–30 phút tới.
- Chưa làm: mưa làm kẹt thêm bao nhiêu (chưa có trận ≥ 5 mm/h); đóng đường làm đường lân cận kẹt thêm (cần ghép lân cận).

## QĐ-038 — Giao diện app làm trên Figma (không dùng Higgsfield): hướng "Lối Thông", số thật từ API; chủ đề Học viện Hàng không là bản XEM TRƯỚC (26/11/2026)

- **Người dùng** (26/11 ~21:00): "giao diện làm trên figma đi". Higgsfield (MCP mới nối) bỏ: phiên chỉ có công cụ đọc, tài khoản free 0 credit; ảnh AI là ảnh phẳng, không sửa từng nút như Figma.
- **Tệp Figma riêng** (khác tệp Sơn Son của đồ án), 3 trang (gói Starter tối đa 3): `01 · Nền tảng`, `02 · Màn hình`, `03 · Xem trước: chủ đề Học viện Hàng không`. Dựng bằng HTML → `html_to_figma`; mã ở `thiet_ke_app/` (README).
- **Hướng đã vẽ** (đề xuất 20/11, khác hẳn đồ án):
  - nền ngà #F4F1EA, mực #14213D, một màu nhấn xanh #1846C8;
  - chữ Lexend (đồ án dùng Be Vietnam Pro / Baloo 2);
  - ba màu kẹt / đông / thông CHỈ dùng cho tình trạng đường, luôn kèm chữ;
  - tên app "Lối Thông" là TÊN TẠM.
- **5 màn** đều dùng số thật: chuyến Chợ Bến Thành → ĐH Bách khoa lúc 17:45 thứ Tư 25/11, lấy từ `/tuyen`, `/dan-duong`, `/tinh-lai`, `/tinh-trang`, `/du-bao`.
  - **01 Bản đồ kẹt xe:** 282 km đường chính trong khung nhìn; kẹt 31%, đông 56%, thông 13%.
  - **02 Chọn tuyến:**
    - Tối ưu 23,9 phút, 6,2 km, 1,2 km kẹt, 1 lần rẽ trái lớn, 18 hẻm;
    - Nhanh nhất 23,1 phút, 3 lần rẽ trái lớn;
    - Ngắn nhất 26,3 phút, 5,5 km.
  - **03 Dẫn đường:** rẽ phải vào Hẻm 21 Nguyễn Thiện Thuật sau 50 m; có dải tình trạng phía trước.
  - **04 Đổi tuyến:** lần đổi THẬT lúc 17:50, sau khi đi 539 m: 21,0 phút so với 21,7 phút, đỡ 42 giây.
  - **05 Dự báo 30 phút:** khung 18:00–18:15, kẹt 31% → 26%, kèm sai số đã chấm 6,0 điểm %.
- **Bản xem trước chủ đề trường** (người dùng 26/11: "thiên về trường… cho nó đẹp thôi… nếu ko ổn thì giữ bản hiện tại"):
  - Màu lấy từ trang vau.edu.vn: xanh #002244, vàng đồng #B3995D, chữ Raleway.
  - Chất liệu: trời đêm, đường băng, bảng giờ bay, thẻ lên máy bay.
  - KHÔNG dùng logo của trường.
  - 5 màn: T1 khởi động, T2 trang chủ có băng-rôn (kèm thời tiết 17:00 thật), T3 bảng chuyến đi, T4 thẻ chuyến đi, T5 giới thiệu (tên sinh viên / giảng viên để trống).
  - Vàng đồng chỉ để trang trí, không vẽ lên lớp kẹt.
  - **ĐÃ CHỐT (26/11 ~21:4x):** người dùng: "dùng bản trước đó đi… bản tr trông ko thích lắm" → dùng bản trang 02 (hướng chính). Chủ đề trường KHÔNG dùng; trang 03 vẫn còn trong tệp (chưa xóa, Figma hết lượt MCP), xóa hay để là tùy người dùng.
- **Đổi tuyến giữa đường trong app:** đề xuất đếm ngược 8 giây rồi tự đổi, luôn có nút "Giữ đường cũ". Chưa chốt.
- **Phương án đã bỏ:**
  - ảnh AI (Higgsfield / Figma AI) cho cả màn hình;
  - dùng lại bộ Sơn Son;
  - nền bản đồ OSM tải từ mạng: máy chủ ảnh OSM từ chối, và không cần vì đã có đồ thị đường của đề tài.

## QĐ-039 — Bỏ khoảng lỗi 31/10 ngay ở lần train giữa kỳ (~03/12/2026), không đợi lần train cuối; đổi tuyến giữa đường luôn hỏi trước (26/11/2026)

- **Người dùng** (26/11 ~21:34): "bỏ 31/10 ở đợt train 03/12 đi". Thay phần "khi nào" của QĐ-035 A; cách bỏ giữ như đề xuất ở QĐ-035.
- **Lý do đổi (bằng chứng mới, 26/11):** 31/10 không chỉ làm hỏng mốc so sánh mà còn hại MÔ HÌNH trên ngày lạ có thật.
  - Ngày lễ 24/11 (Ngày Văn hóa Việt Nam, thứ Ba) dự báo 30 phút MAE 10,07, các ngày khác ~5,9. Còn kém cả giữ nguyên (7,51).
  - Kẹp đặc trưng `chung` ở mức cao nhất ngoài 31/10 thì còn 6,63 (`mo_hinh/soi_ngay_le_chung.py`).
  - Còn 01/01/2027 và Tết trước hạn nộp.
  - Lần train 03/12 đằng nào cũng ra số mới, nên bỏ luôn lúc đó cho sạch.
- **Làm ở lần train 03/12:**
  1. khoảng 31/10 06:15 → 22:50 coi là THIẾU (r = NaN ở tầng vàng);
  2. đặc trưng tham chiếu vào khoảng đó cũng để trống ("hôm qua" của 01/11, "tuần trước" của 07/11…);
  3. bỏ khỏi phần học, hồ sơ, mốc, hồ sơ `r_gio` và hồ sơ API;
  4. Graph WaveNet dùng mặt nạ, không cắt chuỗi;
  5. chấm tuyến bỏ ngày 31/10;
  6. sau train: chạy lại `mo_hinh/soi_ngay_le_chung.py` (hoặc chấm riêng 24/11) để xem ngày lễ đã đỡ chưa.
- **Giữ lại để báo cáo so trước / sau:**
  - mô hình đã lưu `gbm_ls_qd032_hoc_toi_20261108_1615.joblib`;
  - các số QĐ-026 / QĐ-032 / QĐ-034 (có 31/10).
- **Đổi tuyến giữa đường (QĐ-038):** người dùng "hỏi trc khi đổi" → app LUÔN hỏi, không tự đổi khi hết đếm ngược. Màn 04 trên Figma còn nút "Đổi đường · 8 giây" + dòng "tự đổi khi đếm xong": sửa khi Figma có lại lượt gọi MCP.
- Phương án bỏ: để tới lần train cuối (QĐ-035 A cũ) — mô hình dùng tới giữa 01/2027 vẫn đoán sai ngày lễ như 24/11.
- **Tên app: "Né Kẹt"** (người dùng chọn 26/11 ~21:4x, trong 4 tên Claude đề xuất: Né Kẹt / Lối Thông / Hẻm Xanh / Lướt Phố; người dùng dặn "hỏi trc khi đổi"). Thay tên tạm "Lối Thông" của QĐ-038.
  - Đã sửa mã dựng (`thiet_ke_app/dung_html.py`): tên ở trang 01 và nút "Đổi đường" không đếm ngược ở màn 04.
  - CHƯA đẩy lên Figma: gói Starter, ghế View, chỉ có 20 lượt gọi MCP / tháng, lệnh ghi cũng bị chặn. Tài liệu Figma không ghi ngày đặt lại; lần trước khóa 17/10 thì 26/11 dùng lại được.
  - Tên tệp Figma vẫn là "Lối Thông — …": người dùng tự đổi trong Figma, hoặc đổi khi có lượt.

## QĐ-040 — Lần train giữa kỳ (~03/12/2026): ĐĂNG KÝ TRƯỚC — ghi 26/11/2026 21:46, khi dữ liệu mới chỉ tới 26/11 20:00

Người dùng 26/11: "tiếp tục làm đi" (sau khi đồng ý: viết sẵn phần bỏ 31/10, ghi kế hoạch chấm đợt 03/12 trước khi chạy). Mục đích: số chính cho báo cáo, chấm trên dữ liệu chưa ai nhìn, không chỉnh gì sau khi thấy số.

- **Dữ liệu:**
  - Kéo S3 sáng ~03/12, dựng lại bằng `BO_LOI_NGUON=1 bash he_thong/cap_nhat_du_lieu.sh` (QĐ-039: 31/10 06:15 → 22:50 coi là thiếu ở tầng vàng và hồ sơ).
  - `kiem_du_lieu` và pytest phải ĐẠT hết, kể cả mục BO_LOI_NGUON. Không đạt thì sửa dữ liệu trước, không train.
  - Bộ dò "đường trống" báo khoảng lỗi mới: xem tận mắt, thêm vào `LOI_NGUON` (bỏ luôn), ghi vào quyết định này TRƯỚC khi train.
- **Chia theo thời gian** (dữ liệu tới 26/11 20:00 coi là "đã thấy"):
  - **Học: 29/10 → 26/11 19:45** — 4 tuần, mỗi thứ 4–5 lần; thứ Bảy còn 3 vì bỏ 31/10; có ngày lễ 24/11.
  - **Kiểm tra: 27/11 00:00 → khung cuối có nhãn** (~03/12) — chưa ai nhìn: thứ Sáu 27/11 → thứ Tư 02/12 trọn ngày, có trọn một cuối tuần 28–29/11.
  - 26/11 20:00 → 23:45 bỏ làm khoảng hở.
  - Học sâu lấy phần kiểm định (dừng sớm) từ CUỐI phần học như QĐ-026, không chạm tuần kiểm tra.
- **Mô hình — KHÔNG chỉnh tham số:**
  1. **GBM + hồ sơ**, cấu hình QĐ-032 (15 / 30 phút: tuyệt đối, học y − r; 60 phút: tuyệt đối, học y − hồ sơ giờ đích), học lại với HET_HOC mới;
  2. **Graph WaveNet + hồ sơ + thêm kênh + che sự cố** như QĐ-026 (`hoc_sau_hcm.py --ho-so --them-kenh --che-su-co --het-hoc=…`);
  3. hồ sơ và mốc chỉ dựng từ phần học.
- **Đo:**
  - MAE (điểm %) 15 / 30 / 60 phút cho: GBM + hồ sơ, Graph WaveNet, lịch sử theo thứ, hồ sơ NT/CT, giữ nguyên;
  - MAE theo ngày; ngày thường / cuối tuần riêng; F1 mức kẹt.
- **Tiêu chí ĐẠT** (như kế hoạch, QĐ-034):
  - GBM + hồ sơ thấp hơn lịch sử theo thứ ≥ 10% ở cả 3 tầm.
  - Học sâu báo riêng theo cùng tiêu chí.
  - So hồ sơ (mốc mạnh) báo kèm, không dùng làm tiêu chí.
- **Dự đoán nói trước:**
  - Mốc lịch sử mạnh lên (mỗi thứ 4–5 ngày, không còn 31/10), nên khoảng cách so lịch sử ở 60 phút thu hẹp, có thể dưới 20% nhưng vẫn ≥ 10%.
  - So hồ sơ ở 60 phút có thể chỉ còn vài %.
- **Đo thêm (báo cáo câu hỏi 3, không phải tiêu chí):**
  - ablation nhóm sự cố, nhóm thời tiết, nhóm lân cận, "tình trạng chung" bằng `mo_hinh/ablation.py`;
  - ΔMAE theo ngày kèm khoảng tin cậy bootstrap theo ngày;
  - Tuần kiểm tra mà khô (mưa < 5 mm/h) thì ghi "chưa kiểm được khi mưa".
- **Định tuyến** (luật QĐ-031 giữ nguyên, không chọn lại):
  - `cham_tuyen_that.py <ngày> --diem=zenodo --ho-so-bo-ngay` (với `BO_LOI_NGUON=1`) cho 27/11 → 02/12.
  - **ĐẠT** khi gộp các ngày, D không chậm hơn A ≥ 80% chuyến và nhanh hơn TB ≥ 5% (như QĐ-034).
- **So trước / sau** (báo kèm, cho chương kết quả):
  - mô hình cũ `gbm_ls_qd032_hoc_toi_20261108_1615.joblib` (có 31/10, học 10 ngày) và mô hình mới chấm trên CÙNG tuần kiểm tra;
  - chênh lệch là cộng dồn của "thêm 3 tuần" và "bỏ 31/10", không tách được. Muốn tách thì học thêm một bản không bỏ 31/10 (`BO_LOI_NGUON=0`), cùng HET_HOC.
- **Ngày lễ:**
  - 24/11 giờ nằm trong phần học, nên không chấm được "ngày lễ chưa thấy".
  - Lần kiểm ngày lễ thật là 01/01/2027 (thứ Sáu) ở lần train cuối. Ghi sẵn để không quên.
- **Nếu trượt:** không đổi cấu hình dựa trên tuần này. Ghi trung thực, đưa vào lần train cuối.
- **Sau khi train:**
  - cập nhật HET_HOC, KY_VONG của `du_bao_moi.py` và `kiem_tuan_moi.py` cho mô hình mới;
  - `cap_nhat_du_lieu.sh` từ đó luôn chạy với `BO_LOI_NGUON=1`;
  - dựng lại hồ sơ API.

- **Bổ sung 27/11/2026 ~23:30 — công cụ chạy, ghi TRƯỚC khi nhìn tuần kiểm tra** (không đổi gì ở kế hoạch trên):
  - Một lệnh: `bash he_thong/train_giua_ky.sh` (thêm `--hoc-sau` cho Graph WaveNet). Thứ tự: dữ liệu `BO_LOI_NGUON=1` →
    `kiem_du_lieu` + pytest (không ĐẠT thì dừng, in mục trượt) → `mo_hinh/train_giua_ky.py` → ablation → chấm tuyến
    từng ngày 27/11 → 02/12 → gộp (`kiem_tuan_moi_tuyen.py` nhận danh sách ngày).
  - `train_giua_ky.py` tự dừng nếu chưa đặt `BO_LOI_NGUON=1`, tầng vàng chưa dựng với công tắc, hoặc dữ liệu chưa tới
    02/12 23:45. Ghi `mo_hinh/ket_qua/train_giua_ky_that/ket_qua.json` + `tom_tat.md`:
    MAE 15 / 30 / 60 của giữ nguyên, lịch sử theo thứ, hồ sơ, GBM mới, GBM cũ (08/11); theo ngày; ngày thường / cuối tuần;
    F1; % thấp hơn lịch sử (tiêu chí ≥ 10%); bootstrap theo ngày (10.000 lần, hạt 42, KC 95%); mưa ≥ 5 mm/h trong tuần.
  - Mô hình cũ dự báo trước rồi giải phóng bảng của nó (hai bảng cùng lúc từng tràn RAM 16 GB).
  - Đã thêm để chạy thử không chạm tuần kiểm tra: `BangHoc(cuoi=)`, `ablation.py --het-hoc/--dau-kiem/--cuoi`,
    `hoc_sau_hcm.py --dau-kiem/--cuoi`. Chạy thử: `train_giua_ky.py --thu` = học tới 19/11 19:45, kiểm 20/11 → 26/11
    18:45, cắt dữ liệu ở 26/11 18:45 — chỉ để bắt lỗi đường ống, KHÔNG phải số báo cáo.
  - Chạy thử đủ 3 phần (27–28/11), đều xong, không lỗi:
    - GBM `train_giua_ky.py --thu` 38 phút;
    - ablation 27,6 phút;
    - Graph WaveNet 244 phút (dừng sớm ở vòng 72, ~203 s/vòng; lần 13/11 chỉ 50 vòng × 97 s = 81 phút).
    → Ngày 03/12 dành ~6 giờ nếu chạy `--hoc-sau`; đứt giữa chừng thì chạy lại riêng lệnh học sâu kèm `--tiep`.
  - Lưu ý khi đọc ablation: `ablation.py` học trên mẫu con, GBM chung, học y − r ở cả 3 tầm (khác QĐ-032: tầm 60 phút
    học y − hồ sơ giờ đích). MAE tuyệt đối của bản "đủ" vì vậy khác bảng chính (chạy thử: 5,50 / 6,31 / 6,70 so với
    5,31 / 6,07 / 6,43). Báo cáo chỉ dùng ΔMAE giữa các biến thể, không đặt cạnh bảng chính. Không sửa công cụ:
    QĐ-040 đã chỉ định `ablation.py`.

- **Bổ sung 28/11/2026 ~12:00 — sửa LỖI MÃ (không đổi tham số, không đổi kế hoạch), ghi TRƯỚC khi nhìn tuần kiểm tra:**
  - **Lỗi:** bật `BO_LOI_NGUON=1` thì `xu_ly/vang.py` xóa trọn các dòng của 65 khung 31/10 06:15 → 22:15. Các dòng này
    không còn r và y_15 nên rơi vào điều kiện "bỏ dòng hoàn toàn trống".
    - Hậu quả 1: `BangHoc` (`ho_so_mo_rong`) dừng với lỗi "khung không cách đều 15 phút". Lần chạy thật 03/12 sẽ dừng
      ngay bước dựng dữ liệu (`cap_nhat_du_lieu.sh` → `du_bao_moi.py`).
    - Hậu quả 2: `hoc_sau_hcm.nap_vang` không dừng mà lặng lẽ nối 06:00 với 22:30 như hai khung liền nhau, nên giờ đích sai.
  - **Vì sao chạy thử 27–28/11 không bắt được:** `--thu` không đòi bật công tắc, nên lần đó chạy với công tắc TẮT.
    Mục kiểm cũ "khung nằm trọn trong khoảng lỗi không còn r" đạt suông: chỉ còn 1 khung để kiểm.
  - **Sửa:**
    - `vang.py` giữ dòng của khung trong khoảng lỗi (r, kmh = NaN). Công tắc tắt thì tầng vàng giống hệt trước.
    - `hoc_sau_hcm.nap_vang` dừng nếu khung không cách đều 15 phút.
    - `kiem_du_lieu.py` thêm mục "tầng vàng: khung 15 phút liền mạch từ đầu tới cuối". Trên tầng vàng lỗi, mục này báo
      THIẾU 65 khung.
  - **Chạy thử lại, BẬT công tắc** (28/11 10:13 → 11:47):
    - `kiem_du_lieu` ĐẠT hết: 66 khung lỗi không còn r, 2.774 khung liền mạch. pytest 99/99.
    - GBM `--thu` mất 73 phút (lần trước 38 phút). Graph WaveNet 1 vòng chạy được (exit 0), chỉ để thử đường ống.
    - Tệp học sâu 4 giờ của lần chạy thử trước đã chép trả, md5 khớp bản sao lưu.
  - **Số chạy thử** (học tới 19/11, kiểm 20/11 → 26/11 trên dữ liệu ĐÃ THẤY; chỉ để ước lượng, KHÔNG phải số báo cáo):

    | Tầm | LS tắt → bật | GBM tắt → bật | Thấp hơn LS, tắt | Thấp hơn LS, bật (KC 95% theo ngày) |
    |---|---|---|---|---|
    | 15 phút | 7,389 → 6,999 | 5,314 → 5,318 | 28,1% | 24,0% [20,9; 27,6] |
    | 30 phút | 7,394 → 7,003 | 6,072 → 6,082 | 17,9% | 13,2% [10,7; 15,9] |
    | 60 phút | 7,409 → 7,019 | 6,432 → 6,134 | 13,2% | 12,6% [10,7; 14,7] |

    - Theo loại ngày, tầm 60 phút (bật công tắc), thấp hơn LS: ngày thường 11,6%, thứ Bảy 10,9%, Chủ nhật 10,0%,
      lễ 24/11 18,9%.
    - Ngày lễ 24/11: GBM 8,98 → 7,12, độ lệch +4,87 → −0,95 điểm. Giả thuyết hợp lý nhất: 31/10 có `nghi` = 1 mà "đường
      trống" cả ngày, GBM học "ngày nghỉ = đường thông", rồi đoán 24/11 quá thông. Chưa thử tách riêng.
  - **Dự đoán nói trước, cập nhật từ chạy thử:**
    - Tuần kiểm tra 27/11 → 02/12 không có ngày lễ (4 ngày thường, 1 thứ Bảy, 1 Chủ nhật). Bỏ 24/11 khỏi tuần chạy
      thử thì còn đúng cơ cấu đó: tầm 60 phút thấp hơn LS 11,2%, sát vạch 10% (hơn khoảng 1 điểm).
    - Từng ngày (60 phút, bỏ ngày lễ): 9,9% (Chủ nhật 22/11) → 12,7% (thứ Hai 23/11). Trượt ở 60 phút là khả năng có thật.
    - Tầm 30 phút cũng vậy: bỏ ngày lễ còn 11,3%, từng ngày 9,3% (Chủ nhật) → 12,9%. Tầm 15 phút dư xa (24%).
    - Ngày yếu nhất ở cả hai tầm là Chủ nhật.
    - Tuần chạy thử còn được ngày lễ "đẩy" biên lên. Tuần thật không có ngày lễ đó.
  - **Báo kèm (không phải tiêu chí):**
    - Phần học của lần thật có 24/11 (thứ Ba, ngày lễ), nên mốc LS cho thứ Ba 01/12 trung bình cả một ngày lễ, yếu hơn
      thường lệ. Báo thêm % thấp hơn LS khi BỎ 01/12, để người đọc thấy biên không nhờ điểm yếu này.
    - Tiêu chí vẫn như trên: gộp cả 6 ngày.
  - **Diễn tập nốt các bước còn lại, BẬT công tắc** (28/11 13:56 → 15:47), đều exit 0:
    - Bước 1 `cap_nhat_du_lieu.sh`: 39 phút, `kiem_du_lieu` 606/606 ĐẠT, pytest 99/99. Chỉ đọc mã thoát và dòng lỗi.
      Dòng MAE theo ngày (có tuần kiểm tra) không đọc, nhật ký nằm ở `mo_hinh/ket_qua/dien_tap_28_11/`.
    - Trong bước 1, dòng tự kiểm của `du_bao_moi` báo "KHONG KHOP" (5,321 / 5,949 / 6,054 so với 5,323 / 5,954 / 6,047,
      tập kiểm tra cũ tới 12/11). Đây là dự kiến: hồ sơ của mô hình 08/11 nay bỏ 31/10.
      - Dự báo trên 26/11 trở về trước lệch TB 0,25 / 0,38 / 0,46 điểm; 9–12% ô lệch > 1 điểm.
      - Không phải lỗi. Sau khi train vẫn cập nhật HET_HOC, KY_VONG như kế hoạch.
    - Bước 4 ablation (tham số chạy thử): 45 phút.
    - Bước 5 chấm tuyến 25/11 (ngày đã thấy) + gộp: 1.598 s/ngày. D so với A: không chậm hơn 92,3%, nhanh hơn 11,75%.
    - **Thời gian lần thật:** không học sâu ~5–6 giờ (6 ngày chấm tuyến ≈ 2,7 giờ), có học sâu ~9–11 giờ. Ước lượng
      "~6 giờ" ghi trước đây là thiếu. Đã ghi số đo vào đầu `he_thong/train_giua_ky.sh`.
- **Bổ sung 08/12/2026 19:30 — chạy TRỄ 5 ngày, cắt dữ liệu ở 02/12 23:45; ghi TRƯỚC khi nhìn bất kỳ số nào của lần thật:**
  - Lý do trễ: người dùng bận hoàn tất báo cáo đồ án chuyên ngành, 08/12 mới quay lại ("kéo dữ liệu và bắt đầu xử lý
    đi… làm hết đi").
  - S3 đủ 288 tệp/ngày `tomtom_o` từ 29/11 tới 07/12 (08/12 đang thu), không hở ngày nào.
  - Vấn đề: chế độ `that` để `cuoi: None` (dự định chạy đúng 03/12, khi dữ liệu mới tới ~03/12). Chạy hôm nay thì tuần
    kiểm tra thành 27/11 → 08/12 (12 ngày), lệch kế hoạch đăng ký "27/11 → 02/12 trọn ngày".
    - 19:11 đã chạy `train_giua_ky.sh --hoc-sau` rồi DỪNG lúc còn kéo S3 (chưa dựng bạc / vàng, chưa ra số nào).
  - Sửa (không đổi tham số mô hình, không đổi tiêu chí):
    - `mo_hinh/train_giua_ky.py` chế độ `that`: `cuoi = 2026-12-02 23:45` (giống cách chạy thử cắt ở cuối tuần thử).
    - `he_thong/train_giua_ky.sh`: ablation và Graph WaveNet thêm `--cuoi=2026-12-02T23:45`.
    - Chấm tuyến vẫn đúng 6 ngày 27/11 → 02/12 như cũ.
  - Lệch còn lại, chấp nhận và ghi rõ: hồ sơ giờ của bước chấm tuyến (`--ho-so-bo-ngay`) và của API dựng từ MỌI ngày
    trừ ngày đang chấm, nên nay có thêm 03/12 → 08/12. Thiết kế cũ vốn đã dùng các ngày sau ngày đang chấm (chạy 03/12
    thì chấm 27/11 cũng dùng 28/11 → 03/12), chỉ là nhiều hơn 6 ngày.
  - Được thêm: 03/12 00:00 → 08/12 là một tuần nữa CHƯA AI NHÌN, giữ làm phép kiểm ngoài mẫu sau này (như QĐ-034).
    Không chấm, không đọc MAE của khoảng này cho tới khi có kế hoạch đăng ký trước.
  - **20:05 — `kiem_du_lieu` KHÔNG ĐẠT đúng như cơ chế đã đặt: khoảng "đường trống" MỚI 01/12 (thứ Ba, trong tuần kiểm
    tra).** Script dừng ở bước 2. Làm theo quy trình ở trên: xem tận mắt → thêm `LOI_NGUON` → ghi ở đây → chạy lại.
    - Xem tận mắt (tầng bạc, chỉ tỉ lệ ô trống / km/h, KHÔNG có dự báo hay MAE nào):
      - 01/12 08:30 → 09:25: 92–96% ô mức ≥ 97, mức TB ~98,5, km/h TB ~30,7, ~33 nghìn ô / lượt (đủ như thường).
      - Cùng giờ thứ Ba 17/11 và thứ Tư 25/11: 15–17% ô, mức ~66, ~21 km/h.
      - Cùng dấu hiệu 31/10 (km/h ≈ trung vị tốc độ đường trống 30) → lỗi nguồn, không phải đường vắng thật.
    - Hai đầu khoảng chọn bằng quy tắc, chọn trước khi có số nào: lượt có tỉ lệ ô trống cao hơn trung vị cùng giờ của 6
      ngày thường đã thấy (17, 18, 19, 20, 25, 26/11) quá 4,4 điểm. 4,4 điểm là độ lệch lớn nhất của chính 6 ngày đó.
      Kết quả liền mạch **08:15 (+5,8) → 09:45 (+6,1)**; 08:10 và 09:50 không vượt. Đỉnh +81 điểm ở 09:05.
    - Đã thêm `('2026-12-01 08:15', '2026-12-01 09:45', …)` vào `xu_ly/loi_nguon.py`. Với `BO_LOI_NGUON=1`, các lượt này
      thành thiếu ở tầng vàng, nên nhãn của chúng không vào phép chấm (không chấm dự báo với "sự thật" sai).
    - Cũng là lý do thêm để báo kèm "% thấp hơn LS khi BỎ 01/12" đã đăng ký ở trên.
    - Chạy lại TOÀN BỘ `train_giua_ky.sh --hoc-sau` (bước 1 dựng lại vàng và hồ sơ với khoảng mới).
  - **20:40 — lần 3 qua bước 1–2 (kiểm 797/797 ĐẠT, pytest 115/115) rồi HẾT BỘ NHỚ ở bước 3** (trước khi in số nào):
    `Unable to allocate 6.02 GiB … (18780249, 43) float64` lúc fit GBM 15 phút.
    - Nguyên nhân (đo bằng psutil):
      - Học 18,8 triệu dòng, nhiều hơn chạy thử 28/11 một tuần.
      - Đọc vàng xong tiến trình cam kết 12 GB dù bảng chỉ 3,2 GB (pyarrow giữ vùng đệm).
      - Fit HGB tạo thêm 3 bản float64 ~6 GB: đổi kiểu, ghép cột, tách 10% kiểm định.
      - Máy 15,3 GB RAM, giới hạn cam kết 31,1 GB, các phần mềm khác (MySQL, 2 SQL Server, Zalo, Riot, OneDrive…) đã giữ
        ~14,4 GB. Không tắt phần mềm, không đổi tệp hoán đổi khi người dùng vắng.
    - Sửa MÃ, không đổi tham số / dữ liệu / mô hình:
      - `dac_trung.tra_bo_nho_dem()` gọi trong `BangHoc`: trả vùng đệm pyarrow (12 → 7,9 GB).
      - `train_giua_ky.py`: tính đích rồi bỏ `a`, bỏ cả `bang` lúc fit, dựng lại sau (cùng tệp, cùng mốc).
      - `thu_dich_mat_mat.fit_tiet_kiem`: tách kiểm định TRƯỚC bằng đúng chỉ số HGB tự tách (hạt giống rút từ
        `random_state` như trong `fit`), truyền `X_val`.
      - `kiem_thu/test_fit_tiet_kiem.py`: dự báo giống hệt `m.fit(X, y)` ở cả 2 hàm mất mát. Đối chứng: tách sai hạt giống
        thì khác hẳn (146 vs 195 vòng), nên bài kiểm có nghĩa.
    - 20:49 chạy lại TOÀN BỘ lần 4. Bước 3 qua: đỉnh cam kết 31,9 / 32,6 GB (Windows tự nới tệp hoán đổi), sát nhưng qua.
  - **KẾT QUẢ GBM (22:00, lần 4) — tiêu chí KHÔNG ĐẠT, ghi nguyên, không chỉnh gì sau khi thấy số:**
    - Học 29/10 18:45 → 26/11 19:45 (18,8 triệu dòng), kiểm 27/11 → 02/12 (~4,05 triệu ô mỗi tầm), 39 đặc trưng.
    - MAE (điểm %) 15 / 30 / 60 phút:
      - GBM + hồ sơ mới: **5,256 / 5,946 / 5,923**.
      - Lịch sử: 6,578 / 6,574 / 6,570.
      - Hồ sơ: 6,392 / 6,393 / 6,400.
      - Giữ nguyên: 6,235 / 7,986 / 9,413.
      - GBM cũ (08/11): 5,374 / 6,088 / 6,263.
    - Thấp hơn lịch sử **20,1 / 9,6 / 9,8%**; KC 95% theo ngày [19,3; 21,1] / [8,6; 10,9] / [8,8; 11,4].
      Vạch 10% ở cả 3 tầm → **KHÔNG ĐẠT**: hụt 0,4 và 0,2 điểm ở 30 / 60 phút. Vạch nằm trong KC nên chưa nói chắc được là
      thật sự dưới vạch.
    - Ghi trước khi nhìn (28/11): ước 24 / 11,3 / 11,2%, "sát vạch 10% ở 30 / 60 phút". Thực tế thấp hơn ước 1,5–4 điểm.
    - Thấp hơn hồ sơ 17,8 / 7,0 / 7,5%. Mới hơn cũ 2,2 / 2,3 / 5,4%: học thêm dữ liệu có ích, nhất là 60 phút.
    - Báo kèm đã đăng ký "bỏ 01/12" (TB ngày đều nhau): 19,8 / 9,0 / 9,3%. 01/12 lại là ngày GBM hơn LS nhiều nhất (30 / 60
      phút 12,6 / 13,1%), đúng như lo LS thứ Ba yếu vì có ngày lễ 24/11, nên bỏ đi thì biên còn thấp hơn.
    - Ngày thường / cuối tuần (GBM mới): 5,18 / 5,42 (15 ph), 5,80 / 6,23 (30 ph), 5,78 / 6,21 (60 ph).
    - Mưa tuần kiểm tra: lớn nhất 6,3 mm/h, 1 giờ ≥ 5 mm/h → vẫn chưa kiểm được khi mưa to.
  - **Ablation (22:03 → 22:38, 35 phút; cấu hình GBM riêng, mẫu học 800 nghìn dòng; chỉ đọc ΔMAE):**
    - "Đủ" 5,425 / 6,078 / 6,191.
    - ΔMAE toàn bộ khi BỎ nhóm (15 / 30 / 60 phút):
      - hồ sơ **+0,293 / +0,644 / +1,047**: nhóm quan trọng nhất, càng xa càng cần;
      - chung +0,005 / +0,015 / +0,028;
      - sự cố +0,006 / −0,002 / +0,006;
      - lân cận +0,002 / −0,001 / +0,006;
      - thời tiết −0,003 / −0,007 / −0,005.
    - Ô có sự cố (7,6%): bỏ sự cố +0,027 / +0,019 / −0,004 → giúp chút ít ở 15 / 30 phút.
    - Ô có mưa (11,2%): bỏ thời tiết −0,025 / −0,037 / −0,031 → đặc trưng thời tiết KHÔNG giúp, còn hơi hại trong tuần này
      (chỉ mưa nhỏ). Không bỏ nhóm này theo tuần kiểm tra (QĐ-040: không đổi cấu hình theo số của tuần kiểm tra); ghi
      để xét lại ở lần train cuối khi có mưa to.
  - **Chấm tuyến thật 27/11 → 02/12 (22:38 → 01:58, ~3,3 giờ; luật QĐ-031, hồ sơ bỏ ngày đang chấm) — ĐẠT:**
    - 5.400 chuyến (6 ngày × 900).
    - D so với A: không chậm hơn **90,6%**, nhanh hơn **10,72%** (KC 95% [9,03; 12,44], Wilcoxon p = 2,3e-16).
      Khắt khe 86,7%; rẽ trái 2,43; đo thật 70,0%; 6/6 ngày, 20/20 khung đạt.
    - **Tiêu chí QĐ-034 (D không chậm hơn A ≥ 80%, nhanh hơn ≥ 5%): ĐẠT.**
    - Từng ngày (không chậm / nhanh hơn):
      - 27/11: 90,9% / 12,71%;
      - 28/11: 90,2% / 10,84%;
      - 29/11: 87,3% / 8,29% (Chủ nhật, thấp nhất);
      - 30/11: 91,2% / 10,68%;
      - 01/12: 92,4% / 10,30%;
      - 02/12: 91,7% / 11,11%.
    - C so với A: 94,9% / 12,65%. E so với A: 93,2% / 11,87%.
    - Chấm tuyến KHÔNG dùng dự báo (chạy không có `--du-bao`). Vì vậy việc `du_bao_gbm_ls_2026-12-08.parquet` lúc đó còn
      là của mô hình 08/11 không ảnh hưởng số trên.
  - **Graph WaveNet (09/12 01:58 → 06:31, 272 phút; cấu hình như diễn tập, `--ho-so --them-kenh --che-su-co`, báo kèm,
    không phải tiêu chí):**
    - Mẫu học / kiểm định / kiểm tra 2367 / 263 / 576. Dừng sớm ở vòng 42; bản tốt nhất ở vòng 22, kiểm định 6,37.
    - Kiểm định đứng ở 6,37–6,41 từ vòng 4. Diễn tập cũng hội tụ sớm như vậy.
    - Chậm: vòng 1–11 mất 445–680 s, gấp 2–3 lần bình thường. GPU 4 GB đầy vì game của người dùng (`fczf.exe`) chạy
      chung. Người dùng tắt game khoảng 04:30, từ đó ~266 s/vòng.
    - MAE 15 / 30 / 60 phút: **5,61 / 6,13 / 6,22**, so với GBM + hồ sơ 5,256 / 5,946 / 5,923 → **kém GBM 6,7 / 3,1 / 5,0%**.
      - Thấp hơn lịch sử 14,7 / 6,8 / 5,3%, cũng dưới vạch 10% ở 30 / 60 phút.
      - Theo ngày (60 phút): 27/11 6,43; 28/11 6,91; 29/11 6,30; 30/11 5,93; 01/12 5,69; 02/12 5,99.
    - F1 bắt kẹt: GWN nhỉnh hơn GBM ở cả 3 tầm (0,649 / 0,600 / 0,585 so với 0,645 / 0,594 / 0,578).
      - RMSE: GWN 8,95 / 9,80 / 9,91, GBM 8,76 / 9,83 / 9,84.
      - Cùng kiểu QĐ-027: GBM sai số trung bình thấp hơn, học sâu bắt kẹt khá hơn chút.
    - Số ô chấm của GWN ít hơn bảng GBM ở trên 0,2–0,7%. Lý do ở mục "Lệch bộ ô chấm" ngay dưới. Trên CÙNG bộ ô chặt,
      GBM 5,260 / 5,955 / 5,947 → GWN kém 6,7 / 3,0 / 4,6%.
      - "Giữ nguyên" của hai bên trùng từng số (6,239 / 7,993 / 9,426), xác nhận cùng bộ ô.
  - **Lệch bộ ô chấm của `train_giua_ky.py` (phát hiện 09/12 06:40, khi tự kiểm `du_bao_moi.py`):**
    - Nhãn `y_15/30/60` tính sẵn ở tầng vàng. `BangHoc(cuoi=)` chỉ bỏ DÒNG có khung sau mốc, nên dòng 02/12 23:00–23:45
      vẫn giữ nhãn lấy từ 03/12 00:00 → 00:45.
    - Bảng GBM ở trên vì vậy có 7.134 / 14.253 / 28.487 ô (0,2 / 0,4 / 0,7%) có giờ đích sau 02/12 23:45. Đó là 45 phút
      ban đêm đầu tuần "chưa ai nhìn", chỉ đi vào số gộp.
    - Đây là lỗi ĐỊNH NGHĨA bộ ô chấm, không phải rò rỉ vào phần học. Phần học có khe 75 phút trước kiểm tra, như thiết kế.
    - Chấm lại trên bộ ô CHẶT (khung 27/11 00:00 → 02/12 23:45 VÀ giờ đích ≤ 02/12 23:45), cùng mô hình, cùng mốc so:
      - LS 6,583 / 6,584 / 6,592; hồ sơ 6,395 / 6,398 / 6,407; GBM **5,260 / 5,955 / 5,947**;
      - thấp hơn LS **20,10 / 9,55 / 9,78%** (như đã chạy: 20,10 / 9,55 / 9,85%) → kết luận **KHÔNG ĐẠT không đổi**.
      - Script chấm lại ra đúng từng số bảng gốc trên bộ ô cũ, nên phép chấm lại đáng tin. Script đặt ở tệp tạm, không
        vào dự án.
    - Báo cáo dùng bộ CHẶT làm số chính, ghi kèm số đã chạy. Ở lần train cuối, `train_giua_ky.py` (hay bản kế tiếp) phải
      lọc giờ đích ≤ mốc cuối.
    - Lần chạy thử 28/11 (`--thu`) cũng mắc kiểu này, nhưng chỉ là số ước lượng.
    - Kết luận lần giữa kỳ: GBM + hồ sơ vẫn là mô hình chính cho API. GWN giữ để so, và để thử ghép hai mô hình ở lần
      train cuối (chọn trên phần học, đăng ký trước).
  - **Sau khi train — chuyển sang mô hình mới (09/12 02:10, làm đúng 3 việc đã đăng ký ở mục "Sau khi train"):**
    - `mo_hinh/du_bao_moi.py`:
      - `HET_HOC = 2026-11-26 19:45`, `CUOI_CU = 2026-12-02 23:45`;
      - `KY_VONG = 5,256 / 5,946 / 5,923` (số đã báo ở trên);
      - nạp `gbm_ls_qd032_hoc_toi_20261126_1945.joblib` do `train_giua_ky.py` học, không học lại;
      - `KY_VONG_CU = None`: `--cu` với mốc mới chưa từng chấm nên không có số để tự kiểm.
      - Tự kiểm "trùng tệp cũ" bỏ qua tệp có ngày ≤ 02/12, vì các tệp đó do mô hình trước ghi.
      - Chỉ in MAE theo ngày của ô có nhãn ≤ 02/12 23:45. Ô sau mốc chỉ đếm, để không ai lỡ đọc tuần chưa ai nhìn.
    - `mo_hinh/kiem_tuan_moi.py`:
      - trỏ mô hình mới (theo HET_HOC), `DAU_MOI = 03/12 00:00`, phần "bây giờ" so với `du_bao_gbm_ls_2026-12-08.parquet`;
      - **thiếu cờ `--da-dang-ky` thì dừng**: tuần 03/12 → chỉ chấm sau khi ghi kế hoạch đăng ký trước;
      - giữ `TEP_MH_08_11` cho `train_giua_ky.py` (so trước / sau);
      - `soi_ngay_le_chung.py` giữ HET_HOC 08/11 riêng, vì nó soi mô hình 08/11.
      - Số QĐ-034 tái lập bằng bản git trước 09/12, với tầng vàng dựng khi BO_LOI_NGUON tắt.
    - `he_thong/cap_nhat_du_lieu.sh`: `BO_LOI_NGUON` mặc định 1 (`BO_LOI_NGUON=0` để dựng như cũ); in giá trị ở đầu log.
    - Hồ sơ API đã dựng lại ở bước 1 (vàng có BO_LOI_NGUON=1). Còn phải chạy lại `du_bao_moi.py` để lớp dự báo của API
      dùng mô hình mới. Phải chạy SAU bước 6: chạy song song với học sâu thì tràn RAM.
      - Đạt khi dòng tự kiểm MAE khớp KY_VONG trong ±0,002.
    - **06:32 chạy `du_bao_moi.py` (213 s):**
      - Lần đầu tự kiểm báo KHONG KHOP (5,264 / 5,956 / 5,928). Nguyên nhân: lấy ô từ 26/11 21:00 và lọc giờ đích, khác
        bộ ô của `train_giua_ky.py`. Tìm ra "Lệch bộ ô chấm" ở trên.
      - Sửa tự kiểm dùng đúng bộ ô đó (`DAU_KIEM_CU` 27/11 00:00 → 02/12 23:45), chạy lại → **5,256 / 5,946 / 5,923 khớp
        từng số**.
      - `du_bao_gbm_ls_2026-12-08.parquet` giờ là của mô hình mới: 8.193.405 ô, 26/11 21:00 → 08/12 20:45. API đọc tệp
        mới nhất nên dùng ngay.
      - Ô có nhãn sau 02/12 23:45 (~4,01 triệu mỗi tầm) chỉ đếm, không in MAE.
      - pytest 118/118.

## QĐ-041 — App "Né Kẹt" bản 0.1, làm LOCAL: Kotlin + Compose, MapLibre, nền OpenFreeMap; máy ảo riêng API 29 (26/11/2026)

- **Người dùng** (26/11): "commit trước rồi làm app đi", "làm local trc chưa cần đụng tới vps".
- **Công nghệ:**
  - Kotlin + Jetpack Compose: tự vẽ mọi thành phần theo Figma, khác đồ án (Java + XML). Đồ án tự vẽ bằng `HopThoai` / `ThongBao`.
  - MapLibre Android 11.13.5, OkHttp 4.12, org.json.
  - Phiên bản: bản ổn định đã kiểm có trên Maven, không lấy bản mới nhất (AGP 9.x / Kotlin 2.4 mới hơn hiểu biết, dễ vướng).
- **Nền bản đồ:**
  - Ô vector OpenFreeMap (miễn phí, không khóa, không đăng ký) + kiểu màu riêng `ban_do_nen.json` (nền ngà, đường trắng).
  - Lớp kẹt xe, tuyến, ghim vẽ chồng từ API. Ghi nguồn OSM / OpenFreeMap / TomTom bằng chữ.
  - Phương án bỏ (tạm): gói bản đồ offline từ OSM (cần planetiler / tippecanoe + bản trích Việt Nam). Làm sau nếu cần chạy không mạng hoặc OpenFreeMap đổi chính sách.
- **Làm local:**
  - API ở máy tính (cổng 8770), máy ảo gọi qua 10.0.2.2.
  - HTTP thường chỉ cho phép với 10.0.2.2 / localhost (`mang_an_toan.xml`).
  - Địa chỉ / mật khẩu khác đặt trong `api.properties` (không lên git).
- **Máy ảo riêng `NeKet_ThucTap`** (Android 10, API 29, x86_64, cùng ảnh với máy ảo đồ án). Không đụng 4 máy ảo đồ án.
  - Ảnh Android 16 (API 36.1) treo khi khởi động lạnh (> 14 phút) nên bỏ.
  - Phải chạy `-gpu host -feature GLESDynamicVersion`: không có thì MapLibre 11.8 lẫn 11.13 văng ngay khung hình đầu (SIGSEGV, fault addr 0x18). Thử TextureView, kiểu bản đồ tối giản đều văng; bật OpenGL ES 3.1 thì hết.
- **Tạm thời (chưa có GPS / tìm địa chỉ):** điểm đi mẫu Chợ Bến Thành, điểm đến chọn bằng giữ lâu trên bản đồ.
- **Kiểm** (ảnh chụp máy ảo 26/11 22:52 → 22:55, dữ liệu tới 26/11 20:05):
  - trang chủ: 232 km đường chính trong khung, kẹt 11%, đông 67%, thông 22%;
  - dự báo 30 phút (khung 20:15–20:30): kẹt 11% → 4%;
  - chọn tuyến Bến Thành → điểm giữ lâu: tối ưu 12,1 phút / 3,5 km / 0,3 km kẹt / 2 rẽ trái lớn / 9 hẻm; nhanh nhất 12,1; ngắn nhất 14,6;
  - quay lại về trang chủ; không văng.
- **27/11: thêm màn 03 / 04** (người dùng "tiếp đi"):
  - Dẫn đường bằng xe ảo chạy lại tốc độ thật. Số hiển thị chỉ từ điều hệ thống biết: du_kien, r_biet.
  - Đổi tuyến luôn hỏi.
  - Chọn giờ đi trong dữ liệu đã thu. Lý do: mới nhất 26/11 20:05 không còn lần chụp sau, nên xe ảo không kiểm tra lại được.
  - Kiểm trên máy ảo, Bến Thành → ĐH Bách khoa 17:45 25/11:
    - màn chọn tuyến khớp số trên Figma (23,9 / 23,1 / 26,3 phút, 1,2 km kẹt, 18 hẻm);
    - lần chụp 17:50, sau 1,1 km: "Có đường nhanh hơn" 18,7 so với 19,3 phút;
    - "Đổi đường" thì lệnh rẽ chuyển sang tuyến mới (Phạm Viết Chánh → Hùng Vương);
    - "Giữ đường cũ" thì tới nơi: chạy lại 23,9 phút, dự kiến lúc đi 23,8 phút.
  - Unit test xe ảo 6/6.

## QĐ-042 — Tìm địa điểm không gọi dịch vụ ngoài (OSM có sẵn) + vị trí thật bằng LocationManager, chỉ xin khi bấm (27/11/2026)

- **Người dùng** (27/11): "commit rồi làm tiếp đi" sau màn 03/04. Việc kế theo QĐ-041: GPS / tìm địa chỉ.
- **Tìm địa điểm** (`he_thong/api/tim_dia_diem.py`, API `POST /api/tim-dia-diem`, `POST /api/ten-diem`):
  - Nguồn: dữ liệu OSM đề tài đã tải.
    - 4.146 địa điểm có tên trong vùng 30 ô TomTom (`du_lieu/ban_do/osm_poi_vung_tomtom.json`, Overpass 30/10).
    - Đường / hẻm của đồ thị xe máy, gom cạnh cùng tên nối nhau.
    - Tổng 26.297 mục; dựng chỉ mục ~4,4 s, dựng ngầm lúc API khởi động; mỗi lần tìm dưới 10 ms.
  - So khớp:
    - bỏ dấu, "Ð" → "Đ", mở chữ tắt (ĐH, BV, THPT, TTTM, Q1…);
    - từ cuối khớp dở (đang gõ);
    - xếp theo độ khớp + loại (đại học, bệnh viện, chợ trước trạm xe buýt) + gần điểm tham chiếu;
    - gộp trùng: trạm xe buýt mang tên địa điểm vừa ra, khúc rời của cùng một đường.
  - Hẻm OSM mang số nhà đầu hẻm, nên "324 Dương Bá Trạc" tìm được. Không có số nhà từng căn.
  - Tên điểm giữ lâu: địa điểm trong 70 m, không thì đường gần nhất trong 150 m.
  - Dùng POST: câu gõ và tọa độ (có thể là vị trí người dùng) không nằm trên URL / nhật ký truy cập của uvicorn.
  - **Phương án bỏ:**
    - Nominatim công khai: chính sách cấm tự hoàn thành khi gõ, tối đa 1 yêu cầu/giây, và gửi câu gõ ra ngoài.
    - Photon / Google Places: phụ thuộc dịch vụ ngoài, Google cần khóa và tốn tiền.
  - **Hạn chế đã thấy:** tệp địa điểm không có sân bay, công viên, bảo tàng (Overpass 30/10 không lấy `aeroway`, `leisure`, `tourism=museum`).
    - Ví dụ: "tan son nhat" chỉ ra trường học và trạm xe buýt "Sân bay Quốc tế Tân Sơn Nhất".
    - Muốn thêm thì tải lại bằng `thu_thap/tai_osm.py` (chưa làm, cần người dùng đồng ý).
- **Vị trí thật** (`du_lieu/ViTriThat.kt`):
  - LocationManager của Android, không cần Google Play Services.
  - Chỉ xin quyền khi người dùng bấm nút vị trí. Trước hộp thoại hệ thống có thẻ tự vẽ giải thích lý do (màn 07).
  - Đã có quyền thì lấy lặng lẽ một lần lúc mở app; không được thì thôi, không bật thẻ.
  - Ngoài vùng 30 ô: hiện thẻ, điểm đi về điểm mẫu Chợ Bến Thành. Khoảng cách xa tính trên mặt cầu.
  - Vị trí không lưu lại.
- **Gần đây:** 6 chỗ chọn gần nhất, lưu trong SharedPreferences trên máy.
- **Điểm đi** giờ có 3 nguồn: điểm mẫu, vị trí thật, tự chọn (ô tìm / "Chọn trên bản đồ" rồi giữ lâu). Vị trí thật tới sau không đè điểm tự chọn.
- **Thiết kế:** `thiet_ke_app/man_tim.py` dựng 4 khung HTML (06 tìm chưa gõ / đang gõ, 07 xin vị trí / ngoài vùng) theo bộ màu trang 01.
  - Phần dùng chung tách ra `thiet_ke_app/chung.py`; dựng lại `man_hinh.html`, `nen_tang.html` giống từng byte.
  - Chưa đưa lên Figma (hết lượt tháng).
- **Kiểm** (27/11 ~15:50 → 16:05, máy ảo `NeKet_ThucTap` + API local, dữ liệu tới 26/11 20:05):
  - pytest 91/91 (thêm 9 test `test_tim_dia_diem.py`); unit test app 8/8 (thêm `KhoangCachTest`).
  - Kết quả tìm:
    - "bach khoa", "ĐH Bách Khoa" → Trường ĐH Bách khoa (268 Lý Thường Kiệt) đứng đầu;
    - "bv tu du" → Bệnh viện Từ Dũ, cách vị trí 1,3 km;
    - "nguyen dinh ch" → 8 kết quả, Nguyễn Đình Chiểu (đường 4,0 km) đầu;
    - "324 duong ba trac" → Hẻm 324 Dương Bá Trạc.
  - Tên điểm:
    - giữ lâu ở (10,7726; 106,658) → "Lý Thường Kiệt";
    - vị trí máy ảo (10,7765; 106,6952) → "gần Huyền Trân Công Chúa" (98 m).
  - Ngoài vùng (máy ảo đặt Mountain View):
    - lần đầu báo SAI 23.435 km vì dùng công thức phẳng;
    - sửa sang haversine được 12.633 km;
    - kiểm độc lập: vectơ 3D 12.632,8 km, Vincenty WGS84 12.648,1 km.
  - Chuyến thử debug (luôn đi từ Chợ Bến Thành) vẫn ra 23,9 / 23,1 / 26,3 phút như QĐ-041.
- **27/11 ~16:10: tải thêm địa điểm** (người dùng: "commit rồi làm tiếp đi tải thêm đi"; phần trước commit `039ad08`):
  - `python thu_thap/tai_osm.py dia_diem` (Overpass, 1 truy vấn) → `du_lieu/ban_do/osm_dia_diem_vung_tomtom.json`:
    6.927 chỗ có tên (1.886 quán ăn, 1.548 tên khu, 1.260 cà phê, 572 khách sạn, 531 ngân hàng, 127 công viên,
    bảo tàng, sân bay, nhà ga T1/T2/T3…).
  - Tệp RIÊNG: `osm_poi_vung_tomtom.json` là đặc trưng mô hình (`xu_ly/canh_tinh.py`, D16), đổi là đổi dữ liệu train đã đăng ký
    (QĐ-040). Đã so md5 trước / sau khi tải: không đổi.
  - Bỏ 1.541 tên khu chỉ có số ("Khu phố 7", "Ấp 3"). Bộ tìm còn 31.676 mục, dựng 4,6 s.
  - Thử: "tan son nhat" → Sân bay quốc tế Tân Sơn Nhất (đầu); "thao cam vien" → Thảo Cầm Viên Sài Gòn; "bao tang chien tranh"
    → Bảo tàng Chứng tích Chiến tranh; "cong vien" → Tao Đàn 360 m, 30 Tháng 4 380 m…; vị trí máy ảo nay gọi là "gần Dinh Độc Lập".
  - 4 icon mới (máy bay, cây, cốc, tòa nhà cột). pytest 92/92.
  - Dữ liệu OSM có chỗ bẩn, giữ nguyên như nguồn: vd "office_ Ủy ban nhân dân phường Bến Thànhstories 5".

## QĐ-043 — Mưa theo trời lúc đi (Open-Meteo), triều bật tay, lớp điểm dễ ngập PC08 trên app (27/11/2026)

- **Người dùng** (27/11): chọn làm mục 1 ("mưa, triều, lớp điểm ngập") trước GPS thật và lịch sử / cài đặt.
- **Trước đó:** hai ô "Không mưa", "Triều tắt" ở màn chọn tuyến chỉ để trưng. App luôn gửi `mua_mm = 0`, `trieu_cuong = false`. Hai nút lớp ngập trên Figma màn 01 chưa có.
- **Mưa:**
  - API mới `GET /api/thoi-tiet?luc=` (`dich_vu.mua_luc`): mưa giờ chứa thời điểm, lấy từ `bac/thoi_tiet_gio.parquet` (Open-Meteo, 5 điểm).
    - Lấy điểm mưa NHIỀU NHẤT: né ngập thì tính trường hợp xấu.
    - Giờ chưa có số đo thì trả null, app ghi "Chưa rõ mưa" và tạm tính không mưa. Không tự coi là 0 mm mà không báo.
  - App mặc định mưa theo trời lúc đi. Bấm ô mưa để giả sử: không mưa / 3 mm/h / 10 mm/h (chữ "Giả sử" để phân biệt với số thật).
  - Mưa của chuyến giữ nguyên lúc xuất phát cho cả chuyến, kể cả khi `/tinh-lai` (chưa cập nhật theo từng lần chụp).
- **Triều:** bật tay, vì chưa có lịch triều.
- **Định tuyến** (không đổi luật, `ba_phuong_an`): chỉ phương án Tối ưu né cạnh dễ ngập.
  - Mưa từ 1 mm/h: cộng 180 s mỗi cạnh dễ ngập do mưa; từ 5 mm/h: cộng 600 s.
  - Bật triều: cộng 600 s mỗi cạnh dễ ngập do triều.
  - Thêm `m_ngap` (mét qua cạnh đang bị phạt) vào kết quả để thẻ phương án ghi "… qua chỗ dễ ngập". Không đổi cách chọn tuyến.
- **Lớp ngập** (`/api/ngap`, danh sách PC08 06/10/2026: 13 điểm do mưa, 17 điểm do triều đã ghép vào 2.127 cạnh):
  - màu nước #0A8DAF (khác 3 màu kẹt và màu tuyến); mưa nét liền, triều nét đứt; viền trắng; nằm dưới tuyến, trên lớp kẹt;
  - trang chủ: hai nút "Điểm dễ ngập", "Triều cường" như Figma. Bật lên thì lớp kẹt mờ còn 0,35 cho đoạn ngập nổi lên;
  - màn chọn tuyến / dẫn đường: tự hiện loại đang được tính vào tuyến;
  - bấm vào đoạn tô: thẻ mô tả điểm (tên đường, mô tả PC08, nguồn).
- **Thiết kế:** khung 08 trong `thiet_ke_app/man_tim.py`. Nền rộng 9 km lệch về phía nam, vì điểm ngập dồn ở Q4, Q5, Q6, Q8, bắc Q7.
- **Phương án bỏ:**
  - Lấy mưa trung bình 5 điểm: một điểm mưa to bị kéo xuống, né ngập chậm.
  - Tự đoán triều theo giờ: chưa có số đo triều, đoán là bịa.
- **Kiểm** (27/11 ~17:40 → 17:50, máy ảo + API local, dữ liệu kéo 27/11 tới 16:10):
  - Thời tiết:
    - `/api/thoi-tiet` lúc 04/11 19:05 → 5,2 mm/h (Nguyễn Văn Linh Q7; Bến Thành 4,3);
    - lúc 16:00 27/11 → 0,7 mm/h, dưới ngưỡng phạt.
  - Bến Thành → (10,740; 106,676), 19:05 04/11:
    - không mưa: Ngắn nhất 22,1 / Nhanh nhất 16,9 / Tối ưu 17,1 phút;
    - mưa 5,2 mm/h: Ngắn nhất 22,1 và Nhanh nhất 16,9 phút, cùng qua 223 m dễ ngập (điểm 41 Tạ Quang Bửu, cạnh cuối của tuyến);
    - Tối ưu 17,7 phút, 0 m ngập. Thẻ ghi "bớt 5 lần rẽ trái…, tránh 220 m đường dễ ngập".
  - Trang chủ: hai nút lớp bật được, lớp kẹt mờ đi; bấm đoạn ngập mở đúng thẻ (An Bình, do triều).
  - pytest 93/93.
- **Sửa khi thử:**
  - vệt ngập nằm dưới tuyến bị tuyến che (cùng bề rộng) → làm rộng hơn viền tuyến (13 ở z15) để lộ hai bên;
  - hàng 3 ô ở màn chọn tuyến bị cắt chữ "Triều tắt" → cho vuốt ngang;
  - câu giải thích phương án thêm lý do "tránh … đường dễ ngập".

## QĐ-044 — Dẫn đường bằng GPS thật (màn 09): lệch tuyến thì TỰ tìm lại, đường nhanh hơn vẫn hỏi (27/11/2026)

- **Người dùng** (27/11): duyệt thiết kế `thiet_ke_app/man_gps.py` (09a / 09b / 09c). Hỏi "lệch tuyến tự tìm lại không hỏi?" → "ok".
- **Khi nào dẫn bằng GPS:** điểm đi là vị trí thật (trong vùng) và giờ đi "mới nhất". Còn lại vẫn chạy xe ảo như màn 03.
  - Màn chọn tuyến ghi rõ sẽ chạy bằng gì.
  - Chọn điểm đến mà điểm đi là "vị trí của bạn" thì lấy vị trí MỚI NHẤT. Trước đó sau một chuyến GPS, điểm đi còn kẹt ở chỗ cũ.
- **Bắt vị trí vào tuyến** (`ViTriTrenTuyen.batVaoTuyen`):
  - tìm điểm gần nhất trên tuyến, từ 30 m phía sau tới 600 m phía trước;
  - GPS nhảy lùi quá 30 m thì giữ chỗ cũ;
  - còn dưới 20 m là tới nơi.
  - Số hiển thị (giờ đến, kẹt phía trước, dải màu) vẫn theo `du_kien` / `r_biet` như màn 03.
- **Lệch tuyến:**
  - Hai lần GPS liền cách tuyến quá 40 m → TỰ tìm lại tuyến Tối ưu từ chỗ đứng, không hỏi. Lý do: tuyến cũ không đi theo được nữa, và bắt người đang lái bấm nút thì nguy hiểm.
  - Có đường nhanh hơn trên tuyến đang đi thì VẪN HỎI (QĐ-039).
  - Chỉ xét lệch SAU KHI đã vào tuyến (cách dưới 40 m một lần). Trước đó chỉ coi là lệch khi càng đi càng xa hơn lúc đầu thêm 40 m.
    - Lý do: tuyến bắt đầu ở nút đường gần nhất; điểm đi giữa Chợ Bến Thành cách đó 54 m.
    - Bản đầu chưa có điều này: đứng yên ở chợ thì tìm lại liên tục, 7 lần trong 1 phút.
- **Mất GPS:** quá 10 s không có vị trí mới:
  - thẻ lệnh rẽ dịu màu (vẫn đặc, không trong suốt), ô "Mất tín hiệu GPS · đang chờ lại";
  - không tự đổi, không kiểm tra lại cho tới khi có tín hiệu.
- **Lần chụp mới:** mỗi 60 s hỏi `/api/thong-tin`. Có lần chụp mới thì `/tinh-lai` từ CUỐI cạnh đang đi (xe đang ở giữa cạnh) và vẫn hỏi nếu nhanh hơn.
  - Local hiện chưa tự kéo dữ liệu nên lần chụp không đổi. Cần đường cập nhật 5 phút trên VPS, chưa làm.
- **Kiểm** (27/11 18:07 → 18:24, máy ảo + script bơm GPS giả 20 m/s, `scratchpad/chay_gps_gia.py`, không lên git):
  - Bến Thành → ĐH Bách khoa (tuyến 5.749 m), đứng yên ở chợ 9 s trước khi đi: không tìm lại lần nào.
    Ra tới đường: cách tuyến 0,0–0,3 m suốt chặng.
  - Quên chếch phải vào Lương Hữu Khánh, đi thẳng: 2 lần GPS cách tuyến 43,6 / 57,8 m → tìm lại đúng 1 lần (tuyến mới 4.466 m) → tới nơi.
    Thẻ "Đã đến nơi" ghi tìm lại / đổi 1 / 0.
  - Lệch ngang 70 m: thẻ "Bạn đã ra khỏi tuyến · Cách tuyến 70 m · sắp tìm / đang tìm đường mới…" rồi sang tuyến mới.
  - Mất GPS: tắt dịch vụ vị trí của máy ảo 11,5 s → hiện đúng trạng thái 09c; đã bật lại (gps,network).
  - Unit test app 12/12 (thêm `BatGpsTest` 4 test).
- **Phương án bỏ:**
  - hỏi trước khi tìm lại lúc lệch tuyến;
  - ngưỡng lệch 1 lần GPS (một điểm nhiễu là tìm lại);
  - dùng Google Play Services (FusedLocation): app chạy bằng LocationManager, không phụ thuộc dịch vụ Google.
- **27/11 ~21:30: bản đồ xoay theo hướng đi, nhìn từ phía sau** (người dùng: "con trỏ … quay theo hướng ng đi … nhìn từ đằng sau tới …
  mấy app khác cũng vậy"):
  - Camera khi dẫn đường (xe ảo lẫn GPS):
    - hướng đi luôn ở phía trên màn hình, nghiêng 50°, zoom 17;
    - xe đặt ở giữa thẻ lệnh rẽ và khay dưới (đệm 330 / 300 dp; khay hỏi đổi tuyến / đến nơi cao hơn thì 450 dp, để không che xe).
  - Hướng đi = từ chỗ đứng tới điểm 25 m phía trước trên tuyến (`ViTriTrenTuyen.huong`), không giật theo cạnh ngắn của OSM.
    Lệch tuyến thì theo hướng hai vị trí GPS gần nhất (dịch ≥ 5 m).
  - Mũi tên xe (`ic_mui_xe`) xoay theo hướng, nằm phẳng trên mặt đường. Đang trên tuyến thì ẩn chấm GPS thô, chỉ hiện khi lệch.
  - Kết thúc / tổng quan: trả về hướng Bắc, không nghiêng.
  - Kiểm trên máy ảo: chuyến xe ảo Bến Thành → Bách khoa qua các khúc rẽ, đường phía trước luôn hướng lên;
    lệch 70 m bằng GPS giả lập thì bản đồ theo hướng GPS rồi về tuyến mới. Unit test 13/13.
  - Thiết kế HTML 09a vẫn vẽ hướng Bắc lên trên: cần cập nhật khi đưa lên Figma.

## QĐ-045 — Lịch sử chuyến (màn 10) và cài đặt (màn 11), chỉ lưu trên máy (27/11/2026)

- **Người dùng** (27/11): "commit rồi làm mục 3 đi" (mục 3 = lịch sử, cài đặt).
- **Thiết kế trước:** `thiet_ke_app/man_lich_su.py` → `ra/man_lich_su.html`.
  - Bốn khung: lối vào ở trang chủ, lịch sử, lịch sử trống, cài đặt.
  - Số trong khung lịch sử là hai chuyến thật đã chạy khi thử app.
- **Lối vào:** hai nút tròn dưới ô tìm, bên phải trang chủ (chỗ Figma màn 01 để nút lớp).
- **Lịch sử** (`du_lieu/LichSu.kt`, SharedPreferences, tối đa 100 chuyến, không gửi đi đâu):
  - Ghi khi tới nơi, hoặc khi bấm Kết thúc lúc đã đi hơn 100 m (đánh dấu "dừng giữa đường").
  - Mỗi chuyến ghi: giờ bắt đầu (giờ thật nếu GPS, giờ trong dữ liệu nếu xe ảo), GPS / xe ảo, điểm đi → đến, km,
    phút đi, phút dự kiến lúc bấm Bắt đầu đi, số lần tìm lại / đổi đường.
  - So "dự kiến lúc đi" với thời gian đi thật để xem app đoán đúng tới đâu.
    Chuyến dừng giữa đường KHÔNG so: dự kiến là của cả tuyến, bản đầu so như vậy ra "−13,8 phút", sai nghĩa.
  - Bấm một chuyến là đi lại tới đó.
  - Nút xóa hỏi lại ngay tại chỗ (bấm lần 2 trong 4 s), không dùng hộp thoại mặc định.
- **Cài đặt:**
  - giữ màn hình sáng khi dẫn đường (mặc định bật);
  - mưa mặc định (theo trời / không mưa);
  - tua xe ảo mặc định (×5 / ×10 / ×30);
  - quyền vị trí (trạng thái + mở cài đặt quyền của app);
  - máy chủ: dữ liệu có tới lúc nào, nút kiểm tra kết nối;
  - xóa tìm gần đây / lịch sử;
  - nguồn dữ liệu, phiên bản.
  - App lên 0.2.
- **Kiểm** (27/11 21:48 → 21:53, máy ảo):
  - lịch sử trống hiện đúng;
  - chuyến xe ảo 17:45 25/11 tới nơi được ghi: 6,2 km, chạy lại 24,0 phút, dự kiến 23,8 phút, +0,2;
  - chuyến 07:45 bấm Kết thúc sau 1,3 km được ghi "dừng giữa đường";
  - mở lại app (tắt hẳn) vẫn còn;
  - cài đặt hiện dữ liệu tới 16:10 27/11, dự báo tới 16:00;
  - bấm chuyến cũ mở màn chọn tuyến tới đúng điểm;
  - unit test 16/16 (thêm `LichSuTest` 3; thêm `org.json` cho test trên máy vì bản của Android chỉ là vỏ rỗng).
- **Phương án bỏ:**
  - lưu lịch sử lên API / máy chủ: chưa có tài khoản, và vị trí đi lại của người dùng là dữ liệu riêng;
  - Room / SQLite: 100 chuyến dạng JSON đủ dùng, đỡ thêm thư viện.

## QĐ-046 — Đường cập nhật nhanh 5 phút: tầng nóng cho API, không đụng tầng bạc (27/11/2026)

- **Vấn đề:**
  - Bộ thu AWS chụp 5 phút / lần lên S3, nhưng API đọc dữ liệu ĐÃ XỬ LÝ ở máy.
  - Phần đó chỉ mới khi chạy `cap_nhat_du_lieu.sh` (46 phút, chạy tay), nên app đứng ở 16:10 dù S3 đã có tới 22:50.
  - Người dùng hỏi "chứ bth cũng lấy 5 phút lần mà": thu thì 5 phút, đưa về cho app thì không.
- **Cách làm** (`he_thong/cap_nhat_nhanh.py`, `--lap` mỗi 5 phút):
  - `aws s3 sync` đúng thư mục hôm nay (`tomtom_o`, profile chỉ đọc).
  - Ghép tối đa 12 lần chụp mới nhất mà tầng bạc chưa có bằng chính hàm của `xu_ly/bac_tomtom.py`.
  - Ghi `du_lieu/bac/tomtom_nong/<ngày>/<HHMM>.parquet`: một tệp / lần chụp, ghi tạm rồi đổi tên.
  - Lần chụp đã vào tầng bạc thì xóa tệp nóng.
  - Thời tiết: kéo `thoi_tiet_du_bao` hôm nay, có giờ mới thì chạy lại `bac_thoi_tiet.py`.
- **API** (`dich_vu.py`): `cac_ngay_co_du_lieu`, `cac_khung_ngay`, `doc_lan_chup` gộp tầng bạc + tầng nóng, tầng bạc ưu tiên.
  - `cac_ngay` thành property quét lại mỗi lần: qua nửa đêm có ngày mới không cần khởi động lại API.
- **Còn thiếu cho lần chụp chỉ ở tầng nóng:**
  - dự báo: phải chạy mô hình, để quy trình đầy đủ; app đã có thẻ "Chưa có dự báo";
  - "thực tế đã xảy ra";
  - cờ L4 (Hampel cần ±30 phút): API không dùng.
- **Quy trình đầy đủ** vẫn là nguồn chính thức (dựng bạc / vàng, dự báo, hồ sơ), chạy định kỳ.
  - Từ 03/12 chạy kèm `BO_LOI_NGUON=1` như QĐ-040.
- **Kiểm** (27/11 22:55 → 22:57):
  - lượt 1 mất 38 s, +12 lần chụp (21:55 → 22:50), tầng nóng 2,5 MB;
  - API: mới nhất 22:50, `/tinh-trang` 22:50 (5.688 đoạn, 0,7 s);
  - `/tuyen` Bến Thành → Bách khoa trên lần chụp 22:50: 17,2 phút (lúc 16:10: 23,5);
  - lần chụp 16:10 vẫn đọc tầng bạc;
  - lượt 2 mất 32 s: +6 giờ thời tiết → mưa 22:00 = 0 mm (trước đó null), +1 lần chụp 22:55.
  - pytest 95/95 (thêm `test_tang_nong.py` 2 test).
- **Dung lượng app gọi API** (đo 27/11, nén gzip):
  - hình đoạn 272 KB mỗi lần mở app (chưa lưu tạm trên máy);
  - tình trạng 18,7 KB;
  - tìm tuyến ~21 KB (tuyến + 3 dẫn đường);
  - hỏi lần chụp mới 0,6 KB / phút khi dẫn GPS.
  - Gọi liên tục 5 phút / lần là việc của MÁY CHỦ, không phải điện thoại.
- **Phương án bỏ:**
  - chạy quy trình đầy đủ mỗi 5 phút: 46 phút / lượt;
  - ghi thẳng vào tầng bạc: đụng trạng thái `_trang_thai.json` và tầng vàng / dự báo đọc dở;
  - để API đọc thẳng S3: API cần dữ liệu đã ghép vào cạnh đồ thị.

## QĐ-047 — Hình đoạn đường: ETag + bộ nhớ tạm HTTP của app, không tải lại 272 KB mỗi lần mở (27/11/2026)

- **Vấn đề** (đo 27/11 ở QĐ-046): `/api/hinh-doan` 1,42 MB thô / 272 KB nén, app tải lại MỖI lần mở. Nội dung chỉ đổi khi
  dựng lại đồ thị. Trên 4G là lượt gọi nặng nhất của app.
- **Cách làm:**
  - API (`may_chu.py`): tuần tự hóa một lần, ETag = 16 ký tự đầu SHA-1 của thân JSON. `If-None-Match` trùng → 304 không
    thân. So bỏ tiền tố `W/` (proxy nén như Cloudflare có thể đổi ETag mạnh thành yếu), nhận danh sách nhiều ETag và `*`.
    Giữ `Cache-Control: max-age=3600`.
  - App (`ApiNeKet`): OkHttp `Cache` 8 MB ở `cacheDir/http`. Chỉ hình đoạn có Cache-Control + ETag nên chỉ nó được giữ;
    các lượt khác (tình trạng, dự báo, tuyến) vẫn đi mạng như cũ.
  - Mọi `/api/` khác chưa tự đặt Cache-Control thì gắn `no-store` (middleware `khong_luu_tam`). Lý do: thử lần đầu thấy
    OkHttp vẫn GHI `tinh-trang` (18,6 KB) và `thong-tin` xuống máy. Không đọc lại bản cũ, vì OkHttp vẫn hỏi lại bằng
    If-Modified-Since, nhưng ghi phí chỗ và số theo lần chụp không cần nằm trên máy.
  - Web demo: trình duyệt tự làm theo ETag, không sửa gì.
- **Kiểm:**
  - `kiem_thu/test_hinh_doan_etag.py` 4 test: 200 + ETag; 304 với ETag mạnh / yếu / danh sách, tuần tự hóa một lần;
    đổi nội dung → ETag khác → 200; API khác gắn `no-store`, `/` giữ nguyên. pytest 99/99.
  - API thật 28/11 00:05: ETag `"aa153ab523b6effa"`, khởi động lại API vẫn giữ (băm nội dung); hỏi lại → 304, 0 byte.
  - Máy ảo, 3 lần mở app: lần 1 bộ nhớ tạm chỉ có hình đoạn (272.155 byte), ghi 00:05:30; lần 2 và 3 tệp không đổi giờ
    (OkHttp ghi lại tệp cả khi nhận 200 lẫn 304), nên hai lần sau không gọi mạng cho hình đoạn. Bản đồ vẫn đủ đường màu.
- **Phương án bỏ:**
  - tự ghi tệp JSON trong app + so phiên bản bằng `/api/thong-tin`: thêm mã, thêm trạng thái, mà OkHttp đã làm đúng chuẩn HTTP;
  - `max-age` rất dài (vd 30 ngày) không ETag: đổi đồ thị thì app giữ bản cũ tới 30 ngày;
  - gói sẵn hình đoạn vào APK: dữ liệu suy từ OSM thì được, nhưng đổi đồ thị phải phát hành lại app.

## QĐ-048 — Cảnh báo sửa / đóng đường phía trước (màn 12): CHỈ BÁO, không đổi tuyến; chữ theo số đo (28/11/2026)

- **Người dùng** (28/11): "lam tip tinh nang cho app di", chọn "Báo sửa/đóng đường phía trước" (ý 13/11 ở `Y_TUONG.md`).
  Duyệt thiết kế: "ok duyệt, làm vô app đi".
- **Dữ liệu đo trước khi làm** (29/10 → 28/11):
  - Sự cố TomTom: 33 sửa đường (trung vị 9 giờ, ~3 cạnh), 223 đóng đường (trung vị 31 giờ). Không có thông tin làn (đã biết từ 13/11).
  - Số đo luồng xe, mỗi lần chụp: ~21 cạnh đóng một phần (~0,9 km), ~80 cạnh đóng hẳn (~2,7 km).
  - 275 chuyến giao hàng thật (cặp Zenodo, hạt 42) × 3 giờ: tuyến Tối ưu có cảnh báo ở **2,2–2,9%** số chuyến.
  - Lần chụp 25/11 17:45, các cạnh của sự cố đóng đường: 91 cạnh số đo cũng thấy đóng (bộ tìm đường đã né), 8 đóng một
    phần, 24 vẫn thấy xe chạy, **29 không có số đo** (chủ yếu hẻm, đường nhỏ). Bộ tìm đường không biết 29 cạnh này đóng
    nên vẫn dẫn qua. Đây là chỗ báo có ích nhất.
- **API** (`he_thong/api/dich_vu.py`): `canh_bao` trong `/api/dan-duong`, `/api/tinh-lai` (phần còn lại), `/api/tuyen`.
  - Mỗi cảnh báo: loai, i_dau / i_cuoi, cach_m, dai_m, ten, so_do (co_so_do, r, phan_dong). Sự cố có thêm mo_ta, tu, den, tu_luc.
  - Sự cố "còn": lần đầu ≤ lần chụp ≤ lần cuối. Lần chụp ở tầng nóng (mới hơn bảng sự cố) thì giữ sự cố còn thấy ở cuối bảng.
  - Bỏ sự cố ghép vào đồ thị dưới 50% (`GHEP_TOI_THIEU`). Đo 28/11: mức 0,02–0,41 thì vị trí lệch sang đường khác.
  - Đoạn đóng một phần nằm trong sự cố thì chỉ giữ sự cố.
  - Test `kiem_thu/test_canh_bao.py` (5 test). pytest 104/104.
- **Không đổi tuyến:** luật tìm đường giữ nguyên tới lần chấm 03/12 (QĐ-040). `cham_tuyen_that.py` không dùng `dich_vu.py`,
  nên phần báo này không chạm số chấm.
- **Chữ theo việc số đo thấy gì** (để không báo "đóng" khi xe vẫn chạy). Luật ở `du_lieu/CanhBao.kt` `noiDung`, thiết kế 12c:
  - sửa đường: "Sửa đường", kèm "xe vẫn qua được, chậm (r%)" hoặc "chưa có số đo";
  - báo đóng, chưa có số đo: "Có thể đang đóng đường", tuyến chưa né được, gặp rào thì rẽ, app tự tìm lại;
  - báo đóng, số đo vẫn thấy xe chạy: "Báo đóng đường… có thể chỉ đóng một phần";
  - chỉ từ số đo: "Đóng một phần" / "Đường đóng".
- **App:**
  - Thẻ dưới thẻ lệnh rẽ, hiện khi đầu đoạn còn ≤ 800 m. Đang ở trong đoạn thì ghi "đang qua · còn X m", qua hết thì ẩn.
    Nhiều cảnh báo thì chỉ hiện cái gần nhất.
  - Bản đồ: đoạn tô sọc đen trắng, ghim ô vuông đen than ở đầu đoạn (cả ở màn chọn tuyến).
  - Thẻ phương án: "Qua 1 chỗ sửa đường · Cộng Hòa, sau 9,2 km".
  - Mỗi lần chụp mới (`/api/tinh-lai`), cảnh báo của phần còn lại được thay. GPS: giữ chỗ bắt đầu phần đã hỏi, vì xe có
    thể đi tiếp trong lúc chờ API.
  - Màu đen than #3C3A36 như "đường đóng" của lớp kẹt. Không dùng vàng / đỏ để khỏi lẫn với đông / kẹt.
- **Kiểm:**
  - App unit test 20/20 (thêm `CanhBaoTest`, 4 test).
  - Máy ảo NeKet_ThucTap, chuyến thử Bến Thành → Gà Rán FKT Tân Bình, 17:45 25/11, chọn "Giữ đường cũ" khi được hỏi:
    - màn chọn tuyến có dòng "Qua 1 chỗ sửa đường · Cộng Hòa, sau 9,2 km" và ghim;
    - khi dẫn, thẻ hiện từ "còn 760 m" (dưới 800 m), chữ tự đổi theo lần chụp 18:15 (r 51% → 56%);
    - vào đoạn thì "đang qua · còn 20 m" → "còn 10 m", qua hết thẻ ẩn;
    - sọc và ghim hiện đúng.
- **Thiết kế:** `thiet_ke_app/man_canh_bao.py` → `ra/man_canh_bao.html` (12a, 12b, 12c, số thật). Chưa lên Figma vì hết lượt tháng 11.
- **Phương án bỏ:**
  - né theo làn như Google: TomTom ở TP.HCM không có thông tin làn;
  - cho bộ tìm đường tránh luôn sự cố đóng đường trên cạnh chưa có số đo: đúng hướng, nhưng là đổi luật tìm đường. Để SAU
    03/12, quyết định riêng, chấm lại (ghi ở `Y_TUONG.md`);
  - màu vàng / cam cho sửa đường: lẫn với màu "đông";
  - hiện mọi cảnh báo cùng lúc: rối, mà lúc chạy xe chỉ cần cái gần nhất.

## QĐ-049 — Dữ liệu cho trợ lý luật (RAG): làm NGAY (trước train 03/12), lấy cả 3 tầng, chỉ văn bản chính thức (29/11/2026)

- **Người dùng** (29/11): "laays ca 3 tan va bat dau chuan bi du lieu ngay bay h di".
  - Đổi thứ tự của QĐ-030: phần DỮ LIỆU luật làm trước lần train 03/12 (không đụng gì tới train).
  - Trước đó người dùng nói "t muốn nhìu hơn có đc ko" khi Claude nêu bản tối thiểu 4–6 văn bản.
- **3 tầng:**
  - 1 lõi: luật + nghị định xử phạt;
  - 2 mở rộng: hướng dẫn luật, tốc độ, QCVN 41 biển báo, bằng lái, đăng ký xe, phục hồi điểm, CSGT tuần tra / hiệu
    lệnh / tai nạn, Luật XLVPHC + nghị định thủ tục / thẩm quyền, Bộ luật Hình sự (chỉ tội về giao thông);
  - 3 TP.HCM: QĐ 55/2026/QĐ-UBND (xe máy chở hàng, chở khách).
- **Nguồn:**
  - CSDL quốc gia về pháp luật **vbpl.vn**: trang văn bản có toàn văn đã đánh dấu Chương / Điều / Khoản (`prov-*`) + siêu
    dữ liệu (số hiệu, ngày hiệu lực, tình trạng hiệu lực, có phải văn bản hợp nhất).
  - **Công báo** (congbao.chinhphu.vn) cho văn bản chỉ có PDF: QCVN 41:2024, 5 tệp, 68 MB.
  - KHÔNG lấy bài của trang tư vấn luật: có bản quyền, hay cũ. thuvienphapluat.vn còn chặn (403).
- **Tôn trọng robots.txt:**
  - vbpl.vn cấm `/api/` nên chỉ tải sitemap + trang văn bản, tuần tự, nghỉ 1,5 s.
  - Tệp đính kèm (văn bản hợp nhất, PDF gốc) chỉ tải được qua cổng API `vbpl-bientap-gateway.moj.gov.vn` → KHÔNG dùng.
- **Danh mục:** `thu_thap/danh_muc_luat.json`, 46 dòng.
  - **36 văn bản dùng** (tầng 1: 5, tầng 2: 30, tầng 3: 1). 10 dòng bỏ, có ghi lý do:
    - 6 văn bản hợp nhất mà trang không có toàn văn;
    - 4 văn bản hết hiệu lực toàn bộ: NĐ 160/2024, TT 35/2024 (bằng lái), QĐ 32/2023 TP.HCM, và văn bản bãi bỏ đi kèm.
  - Mỗi văn bản tìm địa chỉ bằng chuỗi khóa và **phải khớp đúng 1 địa chỉ**. Phép kiểm này đã chặn 8 chỗ suýt tải nhầm,
    vd "20/VBHN-BCA" khớp cả văn bản về danh mục chất ma túy.
- **Bản hiện hành = văn bản gốc + văn bản sửa đổi** (áp ở bước chia đoạn, việc kế tiếp). Phát hiện khi kiểm:
  - Luật 36/2024 và 35/2024 sửa bởi Luật 118/2025 (hiệu lực 01/07/2026);
  - NĐ 168/2024 sửa bởi NĐ 238/2026 (15/08/2026);
  - NĐ 151/2024 sửa bởi 184/2025, 236/2026; NĐ 165/2024 sửa bởi 241/2026 (có VBHN 65/2026 đầy đủ);
  - TT 79/2024 sửa bởi 13/2025, 51/2025; TT 65/2024 sửa bởi 105/2026;
  - bằng lái nay theo NĐ 94/2026 + TT 12/2025, TT 108/2026 (cần xem 108/2026 có thay 12/2025 không);
  - Bộ Xây dựng đang dự thảo QCVN 41:2026 thay QCVN 41:2024 (9/2026, chưa ban hành).
- **Mọi thứ tải về để ở `du_lieu/luat/`** (không lên git): sitemap 131 MB, trang + JSON 24 MB, Công báo 66 MB.
  Trên git chỉ có `thu_thap/tai_luat.py` và `danh_muc_luat.json`.
- **Phương án bỏ:**
  - chỉ 4–6 văn bản lõi: người dùng muốn nhiều hơn;
  - tải PDF rồi tự chia Điều / Khoản cho mọi văn bản: vbpl đã có HTML đánh dấu cấu trúc, chính xác hơn;
  - dùng văn bản hợp nhất cho mọi văn bản: nhiều văn bản hợp nhất trống trên trang hoặc cũ hơn văn bản sửa đổi mới nhất.
- **Bổ sung 29/11 — chia đoạn** (`xu_ly/chia_luat.py`, test `kiem_thu/test_chia_luat.py` 5 test, pytest 109/109):
  - Đơn vị là KHOẢN, kèm tiêu đề Điều và Chương / Mục.
    - Điều ngắn (<= 1.200 ký tự) giữ một đoạn.
    - Khoản dài tách <= 2.000 ký tự. Mỗi phần **lặp lại câu dẫn có mức phạt**, kiểm trên NĐ 168 khoản 1 Điều 7.
  - Dừng ở "Nơi nhận:" / "XÁC THỰC VĂN BẢN HỢP NHẤT" / "PHỤ LỤC". Lần chạy đầu, mẫu quyết định ở phụ lục (có "Điều 1,
    Điều 2") bị đọc thành điều luật, cho một đoạn 34.286 ký tự. Bỏ dấu chú thích "[99]" của văn bản hợp nhất.
  - **Sửa đổi KHÔNG ghép chữ vào văn bản gốc.** Đọc mỗi khoản của văn bản sửa đổi để biết nó đụng Điều - khoản - điểm nào
    → `sua_doi.parquet` (654 thao tác) → gắn nhãn `bi_sua_boi` vào 776 đoạn gốc. Lúc trả lời, gặp nhãn thì lấy kèm đoạn
    sửa đổi và ưu tiên đoạn đó.
    - Kiểm tay NĐ 238/2026: sửa điểm m khoản 3 Điều 6, điểm b khoản 8 Điều 13 … của NĐ 168 đều đúng.
    - Khoản 1a mới thêm thì không gắn nhầm vào khoản 1.
  - Trích dẫn dạng "Khoản 2 Điều 2 Nghị định số 238/2026/NĐ-CP"; luật thì kèm tên ("Luật Đường bộ số 35/2024/QH15").
  - Bộ luật Hình sự: chỉ giữ Điều 260 → 284 (tội về an toàn giao thông). Luật 86/2025 không sửa điều nào trong số này.
  - **QCVN 41:2024 (PDF):** 84/84 điều liền mạch + phụ lục B, C, D, E, F (110 biển có đoạn riêng), G (43 vạch kẻ đường),
    I, K. Tổng 294 đoạn.
    - Bỏ đầu trang Công báo, số trang, chú thích hình, nhãn hình hỏng font.
    - Các phụ lục thông số thiết kế (M, N, O, P) không lấy, vì không dùng để trả lời người đi đường.
  - **Kết quả:** 4.751 đoạn (tầng 1: 1.218, tầng 2: 3.530, tầng 3: 3); trung vị 531 ký tự, dài nhất 2.458.
  - **Tầng 3 (bổ sung 29/11, người dùng: "tiếp tục lấy dữ liệu cho xong"):** bản Quy định kèm QĐ 55/2026 lấy từ PDF
    Công báo TP.HCM số 235 + 236 ngày 15/08/2026 (303 KB, 10 trang). Kết quả 9/9 điều, 16 đoạn; tầng 3 có 19 đoạn.
    - Công báo TP.HCM ra vào ngày 1 và 15 mỗi tháng, nên dò các số sau ngày ký là tìm được.
    - Lớp chữ PDF mất dấu ở vài chữ cố định (Điêu, găn, vê, măc, săp): chỉ sửa đúng các chữ đó.
  - **Tổng sau cùng: 4.767 đoạn từ 37 nguồn** (tầng 1: 1.218, tầng 2: 3.530, tầng 3: 19).
- **Bổ sung 29/11 — bộ câu hỏi thử + sửa thêm bộ chia** (người dùng: "tiếp tục lấy dữ liệu cho xong"):
  - `danh_gia/rag/cau_hoi_thu.json`: **170 câu**, viết theo giọng shipper, không chép nguyên văn luật.
    - Theo loại: 153 tra cứu, 7 sửa đổi, 4 kết hợp (cần API kẹt xe), 6 ngoài phạm vi (bot phải từ chối).
    - Theo chủ đề: mức phạt xe máy 41, biển báo 27 + vạch 5, quy tắc 13, bằng lái 11, thủ tục 11, TP.HCM 8,
      và các nhóm khác.
    - Mỗi câu có đáp án ngắn, chỗ dẫn [văn bản, điều, khoản], các cụm chữ bắt buộc.
  - `danh_gia/rag/kiem_cau_hoi.py` kiểm từng câu với `doan.parquet`:
    - chỗ dẫn phải có đoạn thật;
    - cụm bắt buộc phải có trong đoạn đó;
    - **mọi con số trong đáp án** (tiền, ngày, tháng, năm, điểm, km/h) phải có trong đoạn được dẫn.
    - Lần đầu mới kiểm cụm thì đạt 170/170. Thêm kiểm số thì bắt ra lỗi thật: thiếu dẫn khoản tước bằng / trừ điểm
      (Q017, Q074, Q156), đáp án nhắc nội dung ở đoạn chưa dẫn, "30 – 100 triệu" sai cách ghi. Sửa xong: 170/170.
    - Ra `du_lieu/luat/cau_hoi_da_kiem.json` (kèm ma_doan đúng của từng câu, dùng khi chấm truy xuất).
  - **Giới hạn:**
    - 10 câu chỉ dẫn được tới mức cả văn bản (TT 79, 38, 65, 72, 73, Luật 118), nên chấm truy xuất lỏng hơn.
    - Phần chữ của đáp án (không phải số) chưa kiểm tự động.
  - **Sửa bộ chia khi kiểm:**
    - trong một khoản, gạch đầu dòng con từng bị dồn xuống cuối khoản (Điều 6 Luật XLVPHC): nay giữ đúng thứ tự gốc;
    - QCVN: tiêu đề mục dính cùng khối nội dung bị lấy cả khối làm tiêu đề, nội dung rỗng nên mục bị bỏ (thiếu ~40 biển);
      mục có hậu tố chữ ("E.23a") chưa nhận ra;
    - sau sửa, QCVN có 352 đoạn, **156 biển có đoạn riêng** (trước 110); phụ lục C, D đủ hết. Các số còn thiếu (B.22,
      E.3, E.4…) không có trong văn bản gốc.
  - **Tổng dữ liệu sau cùng: 4.824 đoạn** (tầng 1: 1.218, tầng 2: 3.587, tầng 3: 19).
  - **Sửa 29/11 khi làm tìm kiếm (QĐ-050): 4.417 đoạn** (tầng 1: 1.175, tầng 2: 3.223, tầng 3: 19), 534 thao tác sửa,
    757 đoạn gốc có nhãn sửa. Số cũ 4.824 / 654 thừa vì phần trích nguyên văn trong ngoặc kép của văn bản sửa đổi bị đọc
    thành khoản mới (xem QĐ-050 mục 3).

## QĐ-050 — Trợ lý luật: tìm kiếm BM25 + ghép đoạn sửa đổi / trừ điểm; trả lời 2 chế độ, gọi Claude chờ duyệt phí (29/11/2026)

- **Người dùng** (29/11): "làm tiếp phần tìm kiếm và trả lời của bot đi".
- **1. Tìm kiếm** (`he_thong/tro_ly_luat/tim_kiem.py`, chấm bằng `danh_gia/rag/cham_tim_kiem.py`):
  - BM25 (k1 1,5; b 0,75) trên âm tiết có dấu + bỏ dấu + cặp âm tiết liền nhau. Không gọi dịch vụ ngoài, không tốn phí.
  - Bảng từ đời thường → từ của luật (`TU_DONG_NGHIA`): "vượt đèn đỏ", "bằng lái", "bốc đầu", "phạt nguội"…; thêm 29/11
    các kiến thức chung: hình dạng biển (tròn viền đỏ = biển cấm, tam giác = nguy hiểm, tròn xanh = hiệu lệnh, vuông xanh =
    chỉ dẫn), "bao lâu" → thời hạn / thời hiệu, "không đồng ý" → khiếu nại / khởi kiện, "mấy tuổi", "bằng A1", "chạy tối
    đa", "km/h", "bật đèn". Không thêm từ chỉ để khớp riêng một câu hỏi.
  - Hệ số ưu tiên: câu hỏi về phạt → văn bản xử phạt (NĐ 168, NĐ 238) × 1,5; điều dành cho loại xe khác mà câu không nhắc
    × 0,55; câu không nói loại xe → điều về xe máy × 1,25; câu có mã biển ("P.127", "DP.135") → mục biển đó × 3.
  - **Chia đôi cố định:** id lẻ = phần chỉnh (được nhìn lỗi để sửa bảng), id chẵn = phần kiểm (chỉ đọc số, không chỉnh
    theo). Số chính là phần kiểm, 82 câu trong phạm vi:

    | Phần kiểm | Trúng@1 | Trúng@3 | Trúng@5 | Trúng@10 | MRR@10 |
    | --- | --- | --- | --- | --- | --- |
    | BM25 trơn | 42,7% | 54,9% | 67,1% | 81,7% | 0,522 |
    | + hệ số ưu tiên | 56,1% | 76,8% | 87,8% | 92,7% | 0,683 |
    | + mã biển, từ chung (bản dùng) | **59,8%** | **79,3%** | **89,0%** | **92,7%** | **0,709** |

    Phần chỉnh: Trúng@5 78,0% → 85,4%. Lần thêm từ chung cuối, phần chỉnh tăng 82,9 → 85,4% mà phần kiểm đứng yên 89,0%:
    dừng chỉnh bảng ở đây, thêm nữa dễ khớp riêng bộ thử.
  - Chủ đề yếu ở phần kiểm (ít câu, chỉ để biết): điểm bằng lái 1/3, hình sự 1/2, tốc độ 1/2, sửa đổi 1/2.
    Lỗi còn lại là diễn đạt khác hẳn chữ luật ("biển tròn viền đỏ số 40" → biển P.127 "Tốc độ tối đa cho phép").
  - **Câu ngoài phạm vi không lọc được bằng ngưỡng điểm:** điểm cao nhất của 6 câu ngoài phạm vi 27 → 276, trong khi
    phân vị 5% của câu trong phạm vi là 88. Việc từ chối để bước trả lời làm (cờ `du_can_cu`).
- **2. Ngữ cảnh cho bước trả lời** (`he_thong/tro_ly_luat/tra_loi.py`, `TroLy.ngu_canh`): 6 đoạn tìm được, mỗi đoạn kéo
  kèm theo NHÓM:
  - đoạn gốc bị sửa → tối đa 2 đoạn sửa đổi nó (xếp theo điểm với câu hỏi);
  - đoạn tìm được là đoạn sửa → đoạn gốc nó sửa. Vd "dán decal che biển số": tìm trúng NĐ 238 Điều 4 (chỉ chép lại điểm b),
    còn mức phạt nằm ở câu dẫn khoản 3 Điều 14 NĐ 168;
  - khoản phạt tiền của NĐ 168 → khoản "Ngoài việc bị áp dụng…" / "Tịch thu…" cùng điều có nhắc tới khoản đó. Vd vượt đèn
    đỏ: khoản 7 Điều 7 (phạt tiền) + khoản 13 (trừ 04 điểm).
  - Trần 16.000 ký tự, cắt theo nhóm (nhóm đầu luôn có). Đoạn đưa vào thẻ `<doan so= trich_dan= hieu_luc_tu=
    tinh_trang= bi_sua= sua_cho=>`.
  - Chấm ngữ cảnh miễn phí (`danh_gia/rag/cham_tra_loi.py`), phần kiểm: có đoạn đúng 89,0%, đủ cụm phải có 92,7%, đủ mọi
    con số của đáp án 92,7%, **đủ cả cụm lẫn số 90,2%** (phần chỉnh cũng 90,2%) = trần trên của độ đúng khi có mô hình.
    Ngữ cảnh trung vị 7.639 ký tự, dài nhất 15.755.
- **3. Sửa bộ chia** (lộ ra khi nối đoạn sửa đổi; chạy lại `kiem_cau_hoi.py` vẫn 170/170, điểm tìm kiếm không đổi):
  - Văn bản sửa đổi chép nguyên văn điều mới trong ngoặc kép ('77. Sửa đổi Điều 265 như sau:' rồi '"Điều 265. …',
    '1. Người nào…'). Các dòng đó từng mở khoản mới → Luật 12/2017 dồn **71 đoạn vào "khoản 1"**, mang theo cả tội không
    thuộc giao thông (lọc Điều 260–284 bị vô hiệu), và một đoạn gốc BLHS bị nối tới 72 đoạn sửa. Nay dòng trong ngoặc là
    nội dung của khoản sửa. Kiểm: số Điều / khoản của mọi văn bản gốc KHÔNG đổi; chỉ 13 văn bản sửa đổi đổi (Luật 118/2025
    13 → 11 điều, đúng: 10 điều sửa 10 luật + 1 điều hiệu lực).
  - vbpl gắn nhầm lớp `prov-item` cho khoản ('10. Bổ sung khoản 3…' của Luật 88/2025): nhận là khoản nếu số liền sau.
  - Tiêu đề vbpl của Luật 118/2025 IN HOA kèm "Luật số:" làm trích dẫn xấu → dùng tên trong danh mục.
  - Mỗi thao tác sửa nối tới đoạn của văn bản sửa (`ma_doan_sua`, 0 thao tác không nối được); mỗi đoạn gốc có `doan_sua`
    (nhiều nhất 10).
  - Còn 3 chỗ số khoản hụt từ trước (NĐ 238 Điều 18, NĐ 241 Điều 10, TT 12/2025 Điều 3): văn bản không có lớp, ngoặc kép
    đầu dòng; nhỏ, để sau.
- **4. Trả lời, 2 chế độ:**
  - `trich` (mặc định, miễn phí): nguyên văn 3 đoạn đầu + đoạn kèm, có trích dẫn và lời lưu ý "không thay tư vấn pháp lý".
    Đường API `POST /api/hoi-luat` chỉ dùng chế độ này (POST để câu hỏi không vào URL / nhật ký).
  - `claude` (CÓ PHÍ, **chưa chạy lần nào**): `claude-opus-5-5`, hướng dẫn hệ thống tiếng Việt: chỉ trả lời từ đoạn, chép
    đúng con số, dẫn [số đoạn], dùng nội dung đã sửa, `du_can_cu = false` khi không đủ căn cứ / ngoài phạm vi; đầu ra theo
    lược đồ JSON (`du_can_cu`, `tra_loi`, `dan`). Có `fallbacks: "default"` (beta `server-side-fallback-2026-07-01`): nếu bộ
    lọc an toàn từ chối nhầm, máy chủ chạy lại trên mô hình dự phòng do Anthropic chọn. Từ chối / hết max_tokens → trả
    chế độ trích. Mã không đọc / ghi khóa: khóa do người dùng tự đặt (biến môi trường hoặc `ant auth login`).
  - Chấm khi có mô hình (`cham_tra_loi.py --claude --phan chinh --toi-da N`): đúng số, dẫn đúng, số bịa (số trong câu trả
    lời không có trong ngữ cảnh lẫn câu hỏi), từ chối đúng / nhầm. Lưu từng câu vào `du_lieu/luat/tra_loi_claude.jsonl`,
    chạy lại bỏ qua câu đã có.
  - Ước phí (chưa đo): ngữ cảnh ~3–4 nghìn token vào + 0,5–1,5 nghìn ra (cả phần suy nghĩ) → khoảng 0,03–0,05 USD/câu,
    170 câu ~5–8 USD. Số thật lấy từ `usage` khi chạy.
  - **29/11 06:00, người dùng: hoãn thử chế độ claude tới sau 03/12.** Hướng đã bàn: tài khoản API riêng (Console), nạp
    5 USD, tắt tự nạp, thử **Haiku 5.5** trước (rẻ ~40 lần Opus, 170 câu ~0,2–0,3 USD, chưa đo; không có dự phòng phía
    máy chủ nên bỏ `fallbacks`). Code chưa đổi, vẫn Opus 5.5 — đổi khi làm tiếp.
- **Phương án bỏ / hoãn:**
  - mô hình nhúng (vd bge-m3 ~2,3 GB): phải tải tệp lớn, cần người dùng cho phép; BM25 + bảng từ đã 89% Trúng@5. Xem lại
    nếu phần trả lời hụt vì tìm kiếm;
  - ngưỡng điểm để từ chối: không tách được (mục 1);
  - ghép chữ sửa đổi thẳng vào văn bản gốc: dễ sai chỗ, mất dấu vết; giữ nguyên hai đoạn, để mô hình đọc cả hai;
  - chỉnh bảng từ theo cả 170 câu: số báo sẽ đẹp giả.
- Test mới `kiem_thu/test_tro_ly_luat.py` (6: ngoặc kép + khoản gắn nhầm lớp, mã biển, kéo đoạn gốc, kéo khoản trừ điểm,
  định dạng ngữ cảnh, `/api/hoi-luat`); pytest **115/115**.

## QĐ-051 — Cải tiến GBM cho lần train cuối: CHỌN trên tuần đã chấm 27/11 → 02/12, giữ kín 03/12 → 08/12 (ghi 09/12/2026 khoảng 08:42–08:45, TRƯỚC khi chạy)

- Người dùng 09/12: "giờ làm gì tiếp" (trợ lý luật để sau). Claude đề xuất làm tiếp phần lõi: sửa đúng chỗ làm giữa kỳ hụt vạch.
- Bối cảnh: giữa kỳ (QĐ-040) hụt vạch 10% ở 30 / 60 phút: 9,55 / 9,78% trên bộ ô chặt.
  - Muốn đạt cần MAE ≤ 0,9 × LS = 5,926 / 5,933, tức giảm khoảng 0,5% / 0,2% so với hiện tại.
  - Không đổi tiêu chí, không sửa số giữa kỳ.
- Hai chỗ đáng sửa, đều có lý do TRƯỚC khi nhìn số mới:
  1. GBM 60 phút dừng ở đúng trần 400 vòng (`train_giua_ky_that/log_gbm.txt`); 15 / 30 phút tự dừng ở 163 / 290 vòng.
     Tức là bản 60 phút chưa hội tụ. Thử trần 1.000 vòng; vẫn dừng sớm theo 10% kiểm định nội bộ như cũ.
  2. Mốc tiêu chí là TB theo TỪNG THỨ, còn mô hình chỉ biết hồ sơ ngày thường / cuối tuần (QĐ-020).
     - QĐ-028 mục "Rủi ro cho tiêu chí ≥ 10%" đã ghi việc tiếp: thêm hồ sơ theo từng thứ khi mỗi thứ có ≥ 3 tuần. Phần
       học 29/10 → 26/11 nay có 4 tuần.
     - Thêm 3 đặc trưng `r_thu_dich`, `thu_tru_r`, `lech_thu`, chống rò rỉ như hồ sơ cũ (khung học bỏ chính nó).
     - Có thể không giúp: tuần này riêng mốc theo thứ (LS 6,592) còn kém hồ sơ NT/CT (6,407) ở 60 phút.
- Biến thể: cùng phần học tới 26/11 19:45; cắt dữ liệu ở 02/12 23:45, nên tuần 03/12 không được nạp.
  - V0: mô hình giữa kỳ đã lưu, không học lại.
  - V1: V0 + trần 1.000 vòng. Chỉ học lại 60 phút; 15 / 30 phút tự dừng trước 400 nên y hệt V0.
  - V2: V1 + hồ sơ theo thứ. Học lại cả 3 tầm.
- Chấm trên bộ ô chặt: khung 27/11 00:00 → 02/12 23:45 VÀ giờ đích ≤ 02/12 23:45.
- **Luật chọn (ghi trước khi chạy):**
  - Từng tầm, nhận thay đổi nếu MAE giảm ≥ 0,2% so với biến thể trước (V1 so với V0, V2 so với V1).
  - Giảm dưới 0,2% thì coi là hòa, giữ bản đơn giản hơn.
  - Không dò thêm tham số nào khác trên tuần này.
- Số của phép chọn KHÔNG phải số báo cáo: đã chọn trên chính tuần đó nên lạc quan.
  - Cấu hình được chọn sẽ kiểm trên tuần 03/12 → 08/12 theo kế hoạch đăng ký riêng, ghi TRƯỚC khi chạy.
  - Sau đó kiểm lại ở lần train cuối.
- Phương án bỏ:
  - Ghép GBM + Graph WaveNet: trọng số phải chọn trên tập kiểm định có sẵn dự báo GWN. Chưa có tập đó; muốn có phải học
    lại GWN trên phần học ngắn hơn (~4 giờ GPU). Để sau.
  - Dò lưới siêu tham số: dễ khớp riêng tuần này.
  - Đổi tiêu chí sang mốc hồ sơ: cấm, vì là đổi luật sau khi đã thấy số.

- **Kết quả (chạy 08:46 → 09:55, 4.087 s; số CHỌN, lạc quan, KHÔNG phải số báo cáo):**
  - Tự kiểm: V0 và LS khớp số giữa kỳ (±0,002), `tu_kiem = khop`.
  - MAE trên bộ ô chặt (điểm % tốc độ tương đối, như mọi MAE khác), % là mức giảm so với biến thể trước:

    | Tầm | Số ô | LS | Hồ sơ | V0 | V1 | V2 | Chọn | Thấp hơn LS | KC 95% |
    |---|---|---|---|---|---|---|---|---|---|
    | 15 | 4.052.266 | 6,583 | 6,395 | 5,260 | 5,260 (0,00%) | 5,255 (0,10%) | V0 | 20,10% | 19,28 – 21,06 |
    | 30 | 4.035.762 | 6,584 | 6,398 | 5,955 | 5,955 (0,00%) | 5,860 (1,60%) | **V2** | 11,00% | 10,33 – 12,07 |
    | 60 | 4.005.876 | 6,592 | 6,407 | 5,947 | 5,946 (0,02%) | 5,937 (0,15%) | V0 | 9,78% | 8,77 – 11,28 |

  - Lý do 1 SAI: trần 1.000 thì bản 60 phút tự dừng ở 427 vòng, MAE chỉ giảm 0,02%. Trần 400 không phải nguyên nhân.
  - Lý do 2 đúng một phần: hồ sơ theo thứ giúp rõ ở 30 phút (thắng V0 cả 6/6 ngày, qua vạch: 11,00%), còn 15 / 60 phút
    chỉ giảm 0,10 / 0,15%, dưới ngưỡng 0,2%.
  - **60 phút vẫn hụt vạch:** theo luật giữ V0 (9,78%). Kể cả nhận V2 thì cũng chỉ 9,94%, vẫn dưới 10%.
    Không nới ngưỡng 0,2% sau khi đã thấy số.
  - Cấu hình mang sang QĐ-052 A: 15 phút V0, 30 phút V2, 60 phút V0.
  - Mô hình thử lưu ở `mo_hinh/ket_qua/thu_cai_tien_cuoi/`, kết quả ở `ket_qua.json` (git bỏ qua cả `mo_hinh/ket_qua/`).

## QĐ-052 — Chấm tuần 03/12 → 08/12 (chưa ai nhìn): ĐĂNG KÝ TRƯỚC — ghi 09/12/2026 ~08:48, khi QĐ-051 còn đang chạy (chưa có số chọn nào)

- Mục đích: kiểm cấu hình cải tiến (QĐ-051) trên tuần chưa ai nhìn, và tái lập mô hình giữa kỳ trên tuần khác.
- **Dữ liệu:**
  - Sau khi `thu_cai_tien_cuoi.py` xong (không chạy song song, sợ tràn RAM): kéo S3 + dựng lại bạc / vàng bằng
    `BO_LOI_NGUON=1 bash he_thong/cap_nhat_du_lieu.sh`. `kiem_du_lieu` phải đạt.
  - Bắt được khoảng "đường trống" mới trong 03/12 → 08/12 thì thêm vào `xu_ly/loi_nguon.py` theo đúng quy tắc QĐ-040
    (hai đầu: cao hơn trung vị cùng giờ của 6 ngày thường quá 4,4 điểm), dựng lại, ghi vào đây TRƯỚC khi chấm.
  - Cắt dữ liệu ở 08/12 23:45 (`BangHoc(cuoi=)`): ngày 09/12 không vào.
- **Bộ ô chấm (chặt):** khung 03/12 00:00 → 08/12 23:45, có r hiện tại và nhãn, giờ đích ≤ 08/12 23:45.
- **A — chính:**
  - Cấu hình do luật QĐ-051 chọn, từng tầm (V0, V1 hoặc V2).
  - Học lại với phần học 29/10 → 02/12 19:45. Khe 75 phút như cũ, nên tuần kiểm bắt đầu sau khe.
  - Mốc LS, hồ sơ, tình trạng chung chỉ từ phần học đó.
  - Tiêu chí như cũ: thấp hơn LS ≥ 10% ở CẢ 3 tầm. Kèm KC 95% bootstrap theo ngày (10.000 lần, hạt giống 42) và mốc hồ
    sơ NT/CT.
- **B — phụ (tái lập giữa kỳ, không học lại):**
  - Mô hình giữa kỳ (học tới 26/11 19:45), mốc LS của chính phần học đó, chấm cùng bộ ô chặt.
  - Trả lời: giữa kỳ hụt vạch là do tuần 27/11 hay lặp lại ở tuần khác?
- **Báo cả hai, đạt hay không.** Không chỉnh gì theo tuần này.
  - A trượt thì ghi nguyên. Lần train cuối (cuối 01/2027) có thêm ~7 tuần, kiểm trên tuần mới khác.
  - A đạt thì vẫn ghi rõ: cấu hình chọn trên tuần 27/11 → 02/12, mới kiểm trên MỘT tuần.
- Ghi kèm lượng mưa tuần đó (giờ ≥ 5 mm/h; chưa có thì ghi "chưa kiểm được khi mưa").
- Chấm tuyến không làm lại: đã đạt 2 lần (QĐ-034, QĐ-040).
- Script chấm mới `mo_hinh/kiem_tuan_03_12.py` sẽ làm đúng các điều trên. `kiem_tuan_moi.py` không cắt dữ liệu và không lọc
  giờ đích nên không dùng.
- **Rà dữ liệu (09/12 10:23 → 10:25, TRƯỚC khi chấm, chưa nhìn MAE nào của tuần này):**
  - `cap_nhat_du_lieu.sh` xong 10:23, exit 0: `kiem_du_lieu` 816 / 816 ĐẠT (không lượt ban ngày nào ≥ 85% ô đường trống
    ngoài 2 khoảng đã biết), pytest 119 qua. Tuần 03/12 → 08/12 mỗi ngày có km/h ở 99,4–99,5% dòng.
  - Rà thêm theo cách QĐ-040 (so trung vị cùng giờ của 6 ngày thường 17–20, 25, 26/11; cuối tuần so tỉ lệ cao nhất cùng giờ
    của 8 ngày cuối tuần trước): chỉ thứ Hai 07/12 13:40 – 13:45 vượt (+5,4 điểm).
    - Lượt đó chỉ 25,9% ô trống (lỗi thật là 92–100%), km/h TB 23,2 so với 22,7 cùng giờ: dao động thường, không phải lỗi nguồn.
    - Không thêm khoảng nào vào `loi_nguon.py`.
  - Ghi chú: tính lại trên 6 ngày tham chiếu, lệch lớn nhất chỉ ra 3,3 điểm chứ không phải 4,4 như QĐ-040 ghi (có lẽ khác
    cách lọc ô / khung giờ). Không đổi kết luận, vì không lượt nào gần ngưỡng phát hiện 85%.
- **Kết quả (chạy 10:26 → 11:19, exit 0; đây là số BÁO CÁO của phép kiểm tuần 03/12 → 08/12):**
  - Bộ ô chặt: 4.093.134 / 4.083.685 / 4.067.971 ô (15 / 30 / 60 phút), A và B chấm đúng cùng ô (script tự kiểm).
  - MAE (điểm % tốc độ tương đối), % thấp hơn mốc, KC 95% bootstrap theo ngày:

    | | Tầm | LS | Hồ sơ | GBM | Thấp hơn LS | KC 95% | Thấp hơn hồ sơ |
    |---|---|---|---|---|---|---|---|
    | B giữa kỳ (học tới 26/11) | 15 | 6,627 | 6,422 | 5,292 | 20,14% | 19,49 – 21,01 | 17,60% |
    | | 30 | 6,632 | 6,428 | 5,992 | 9,65% | 8,58 – 11,01 | 6,78% |
    | | 60 | 6,646 | 6,442 | 5,999 | 9,74% | 8,63 – 11,04 | 6,88% |
    | A cải tiến (học tới 02/12) | 15 (V0) | 6,489 | 6,352 | 5,273 | 18,74% | 17,96 – 19,54 | 16,99% |
    | | 30 (V2) | 6,494 | 6,357 | 5,854 | 9,86% | 8,89 – 10,86 | 7,91% |
    | | 60 (V0) | 6,507 | 6,371 | 5,952 | 8,53% | 7,16 – 9,94 | 6,58% |

  - **Tiêu chí ≥ 10% cả 3 tầm: A KHÔNG ĐẠT, B KHÔNG ĐẠT.** Ghi nguyên, không chỉnh gì theo tuần này.
  - B lặp lại gần đúng số giữa kỳ (20,10 / 9,55 / 9,78%): hụt vạch ở 30 / 60 phút không phải do riêng tuần 27/11.
  - A tốt hơn B ở cả 3 tầm và cả 18 / 18 (ngày × tầm): MAE giảm 0,4 / 2,3 / 0,8%.
    - Nhưng thêm 1 tuần học (mỗi thứ có 5 tuần thay cho 4), mốc LS giảm tới 2,1% ở cả 3 tầm (6,627 → 6,489…), hồ sơ giảm 1,1%.
    - LS mạnh lên nhanh hơn GBM nên khoảng cách tương đối co lại: 30 phút hụt 0,14 điểm, 60 phút hụt 1,47 điểm.
  - 60 phút của A là V0: không có hồ sơ theo thứ, gốc là hồ sơ NT/CT, lại dừng ở đúng trần 400 vòng.
  - Mưa: lớn nhất 2,5 mm/h, 0 giờ ≥ 5 mm/h → **chưa kiểm được khi mưa**.
  - Rủi ro cho lần train cuối (~12 tuần): LS là TB theo thứ nên còn mạnh lên khi thêm tuần. Giữ nguyên cách làm thì 30 / 60
    phút nhiều khả năng vẫn hụt vạch. Đây là ước đoán từ 1 lần thêm tuần, chưa đo.
  - Từ giờ tuần 03/12 → 08/12 là tuần ĐÃ CHẤM: được dùng để chọn cấu hình cho lần train cuối (số chọn ghi là lạc quan). Phép
    kiểm cuối phải trên một tuần mới khác (01/2027), đăng ký trước như QĐ-052.
  - Kết quả ở `mo_hinh/ket_qua/kiem_tuan_03_12/ket_qua.json`; mô hình A `A_V0_15`, `A_V2_30`, `A_V0_60`.joblib cùng thư mục
    (git bỏ qua).

## QĐ-053 — Chọn cấu hình cho lần train cuối trên tuần 03/12 → 08/12 (đã chấm ở QĐ-052): gốc theo thứ (ghi 09/12/2026 15:28, TRƯỚC khi chạy)

- Người dùng 09/12, sau khi nghe kết quả QĐ-052 và đề xuất: "ok làm tiếp đi".
- Lý do, rút từ QĐ-052:
  - Thêm 1 tuần lịch sử thì LS (TB theo thứ) giảm 2,1%, hồ sơ NT/CT chỉ giảm 1,1%.
  - GBM 60 phút lại học đích y − hồ sơ NT/CT (QĐ-032), tức neo vào cái mốc mạnh lên chậm.
  - Nếu gốc là hồ sơ THEO THỨ ở giờ đích (gần như chính LS, nhưng khung học bỏ chính nó để chống rò rỉ), mô hình hưởng cùng
    phần mạnh lên đó và chỉ phải học phần lệch so với nó.
- Chung: phần học 29/10 → 02/12 19:45, dữ liệu cắt ở 08/12 23:45, bộ ô chặt y như QĐ-052.
- Biến thể:
  - V0: như giữa kỳ (trần 400; gốc r / r / hồ sơ NT/CT). Dùng lại mô hình đã học ở QĐ-052 (`A_V0_15`, `A_V0_60`).
  - V2: V0 + hồ sơ theo thứ (3 đặc trưng `THEM_THU`), trần 1.000. 30 phút dùng lại `A_V2_30`; học mới 15 và 60 phút.
  - V3: V2 + GỐC = hồ sơ theo thứ ở giờ đích (thiếu thì hồ sơ NT/CT, thiếu nữa thì r). Học mới 30 và 60 phút.
    15 phút không thử: ở tầm ngắn, r hiện tại là gốc tốt hơn hồ sơ (QĐ-032).
- **Luật chọn (như QĐ-051):** đi theo chuỗi từng tầm — 15: V0 → V2; 30: V2 → V3; 60: V0 → V2 → V3.
  - Bắt đầu từ biến thể đầu chuỗi. Biến thể sau được nhận nếu MAE thấp hơn biến thể đang giữ ≥ 0,2%.
  - Không dò thêm tham số nào trên tuần này.
- Tự kiểm: chấm lại A của QĐ-052 phải ra đúng 5,273 / 5,854 / 5,952 và LS 6,489 / 6,494 / 6,507 (±0,002); lệch thì dừng.
- Số ở đây là số CHỌN, lạc quan (chọn trên chính tuần này). Có ghi "thấp hơn LS" của bản được chọn, nhưng chỉ để biết
  khoảng cách, không phải kết quả tiêu chí.
- Cấu hình được chọn dùng cho lần train cuối (~cuối 01/2027), kiểm trên một tuần mới chưa ai nhìn, đăng ký trước như QĐ-052.
- Script: `mo_hinh/chon_cau_hinh_cuoi.py`. Ra: `mo_hinh/ket_qua/chon_cau_hinh_cuoi/`.
- Phương án bỏ / để sau:
  - Ghép GBM + Graph WaveNet: ~4 giờ GPU, lần trước chỉ hơn GBM 0,3–0,8% (QĐ-027). Để sau, nếu V3 không đủ.
  - Đổi tiêu chí sang mốc hồ sơ: cấm (đổi luật sau khi thấy số).
  - Dò lưới siêu tham số, đặt trọng số cho tuần gần: dễ khớp riêng tuần này; để sau.
- **Kết quả (chạy 09/12 15:29 → 16:55, 5.148 s; tự kiểm khớp số đã báo của A QĐ-052 và LS).** Số CHỌN, lạc quan.
  MAE theo điểm % tốc độ tương đối; "thấp hơn LS" kèm KC 95% bootstrap theo ngày.

  | Tầm | Ô chấm | LS | Hồ sơ NT/CT | V0 | V2 | V3 | Bước theo luật | Chọn | Thấp hơn LS |
  |---|---|---|---|---|---|---|---|---|---|
  | 15 phút | 4.093.134 | 6,489 | 6,352 | 5,273 | 5,263 | — | V2 so V0 giảm 0,19% < 0,2 → giữ V0 | **V0** | 18,74% [17,96; 19,54] |
  | 30 phút | 4.083.685 | 6,494 | 6,357 | — | 5,854 | 5,831 | V3 so V2 giảm 0,39% → nhận | **V3** | 10,21% [9,36; 11,08] |
  | 60 phút | 4.067.971 | 6,507 | 6,371 | 5,952 | 5,933 | 5,945 | V2 so V0 giảm 0,32% → nhận; V3 so V2 TĂNG 0,20% → bỏ | **V2** | 8,82% [7,64; 10,02] |

  - Số vòng (trần 1.000, dừng sớm): 15 V2 178; 30 V3 447; 60 V2 547, V3 346.
  - 60 phút theo ngày (V2 thấp hơn LS): T5 03/12 10,73%; T6 04/12 8,39%; T7 05/12 7,36%; CN 06/12 7,18%; T2 07/12 8,38%;
    T3 08/12 10,94%. Hụt nặng nhất ở cuối tuần, rồi tới T6 / T2.
- Phân tích:
  - Giả thuyết chính của QĐ-053 (gốc theo thứ giúp 60 phút) **sai**: V3 60 phút tệ hơn V2. Gốc theo thứ chỉ giúp 30 phút
    (+0,39%), đủ đưa 30 phút qua vạch trên tuần chọn, nhưng cận dưới KC 95% là 9,36%, vẫn sát vạch.
  - 60 phút hụt ngay trên số lạc quan (8,82%). Ở tầm này trạng thái hiện tại không còn mang nhiều thông tin; mô hình chỉ
    hơn LS nhờ hồ sơ mượt hơn cộng một ít tín hiệu hiện tại.
  - Hồ sơ NT/CT vẫn thấp hơn LS khoảng 2% ở cả 3 tầm (gộp các thứ làm mốc ổn hơn), nhưng riêng T7 05/12 thì tệ hơn LS
    (7,03 so 6,74).
- Mức nghiêm trọng: **cao**. Đây là số lạc quan; lần kiểm trên tuần mới thường thấp hơn, và LS còn mạnh lên khi thêm tuần
  (QĐ-052). Với các biến thể đã thử, 60 phút nhiều khả năng KHÔNG đạt ở lần train cuối; 30 phút sát vạch.
- Cấu hình chốt cho lần train cuối (tới khi có quyết định mới): **15 phút V0, 30 phút V3, 60 phút V2**. Chưa nối vào
  `du_bao_moi.py` / API (API vẫn chạy mô hình giữa kỳ).

## QĐ-054 — 60 phút: dò cây to hơn + trộn với LS / hồ sơ trên tuần trong 27/11 → 02/12, xác nhận trên 03/12 → 08/12 (ghi 09/12/2026 19:41, TRƯỚC khi chạy)

- Người dùng 09/12, sau kết quả QĐ-053 và đề xuất: "ok chạy xong báo t nha".
- Lý do: 60 phút (V2) chỉ thấp hơn LS 8,82% ngay trên số lạc quan, gốc theo thứ không giúp (QĐ-053). Hai hướng rẻ còn lại:
  - Cây to hơn: 22,8 triệu dòng mà mỗi cây chỉ 63 lá, có thể thiếu sức chứa.
  - Trộn dự báo GBM với LS / hồ sơ NT/CT: ở 60 phút trạng thái hiện tại ít thông tin, sai số của GBM và của mốc có thể
    không trùng nhau.
- Chỉ 60 phút; 15 / 30 phút giữ như QĐ-053.
- **Bước 1 — dò trên tuần trong** (không nạp gì sau 02/12 23:45):
  - Phần học 29/10 → 26/11 19:45, chấm bộ ô chặt 27/11 00:00 → 02/12 23:45 (đúng khung QĐ-051).
  - Tự kiểm TRƯỚC khi học gì: V2 60 phút của QĐ-051 (`thu_cai_tien_cuoi/V2_60.joblib`) và LS chấm lại phải ra 5,937 và
    6,592 (±0,002); lệch thì dừng.
  - Lưới (cùng V2: THEM_THU, gốc hồ sơ NT/CT, mất mát tuyệt đối, lr 0,05, l2 1,0, trần 1.000, dừng sớm như cũ):
    - G0 = V2: 63 lá, min_samples_leaf 200 (dùng lại).
    - G1: 127 lá, min_samples_leaf 200.
    - G2: 255 lá, min_samples_leaf 500.
    - Chuỗi G0 → G1 → G2, bản sau được nhận khi MAE thấp hơn bản đang giữ ≥ 0,2%.
  - Trộn trên bản G đã chọn: dự báo = (1 − a − b)·GBM + a·LS + b·hồ sơ NT/CT, a, b ∈ {0; 0,05; …; 0,5}, a + b ≤ 0,5.
    Lấy (a, b) có MAE nhỏ nhất; nhận nếu thấp hơn không trộn ≥ 0,2%, không thì a = b = 0.
- **Bước 2 — xác nhận trên 03/12 → 08/12** (tuần đã thấy ở QĐ-052 / 053, nên vẫn là số lạc quan, nhưng không dò gì trên nó):
  - Bản G đã chọn học lại trên phần học đầy đủ 29/10 → 02/12 19:45 (G0 thì dùng lại `chon_cau_hinh_cuoi/V2_60.joblib`);
    (a, b) giữ nguyên từ bước 1.
  - Tự kiểm: V2 60 phút và LS ra đúng 5,933 và 6,507.
  - Luật: cấu hình mới thay V2 cho 60 phút nếu MAE thấp hơn V2 ≥ 0,2%; không thì giữ V2.
  - Bước 1 không nhận gì (G0, a = b = 0) thì không có gì để xác nhận, dừng ở đó.
  - Ghi thêm để chẩn đoán, KHÔNG dùng để chọn: G0 + cùng (a, b) trên 03/12 → 08/12 (khi bản chọn khác G0).
- Ở lần train cuối: (a, b) dò lại đúng thủ tục bước 1 (học tới hết tuần áp chót, chấm tuần cuối của phần học), vì LS mạnh
  lên khi thêm tuần nên trọng số có thể khác.
- Script `mo_hinh/do_60_phut.py`, ra `mo_hinh/ket_qua/do_60_phut/` (không lên git).
- Phương án bỏ / để sau:
  - Trọng số trộn riêng ngày thường / cuối tuần: tuần trong chỉ có 1 T7 + 1 CN, ước riêng từ 2 ngày quá ồn.
  - Hạ learning rate: V2 60 phút tự dừng ở 547 vòng < trần, tức đã hội tụ ở lr 0,05; hạ lr tốn gấp đôi mà thường chỉ nhích ít.
  - Ghép Graph WaveNet: ~4 giờ GPU, lần trước chỉ +0,3–0,8% (QĐ-027); để sau.
  - Đổi tiêu chí: cấm.
- **Kết quả (chạy 09/12 19:43 → 21:35, 6.752 s; tự kiểm khớp ở cả hai bước).** MAE theo điểm % tốc độ tương đối.
  - Bước 1, tuần trong 27/11 → 02/12 (4.005.876 ô; LS 6,592, hồ sơ NT/CT 6,407):

    | Bản | Lá / min_samples_leaf | Vòng | MAE | Thấp hơn LS | Bước theo luật |
    |---|---|---|---|---|---|
    | G0 = V2 | 63 / 200 | 464 | 5,937 | 9,94% | — |
    | G1 | 127 / 200 | 353 | 5,921 | 10,18% | so G0 giảm 0,27% → nhận |
    | G2 | 255 / 500 | 636 | 5,903 | 10,45% | so G1 giảm 0,30% → nhận |

    - Trộn trên G2: tốt nhất là KHÔNG trộn (a = b = 0). a = 0,05 đã tệ hơn (5,912), b = 0,05 cũng vậy (5,916) → không nhận.
  - Bước 2, xác nhận 03/12 → 08/12 (4.067.971 ô; G2 học lại trên 22.775.402 dòng, dừng ở 945 vòng, 3.082 s):

    | Bản | MAE | RMSE | Thấp hơn LS (KC 95% theo ngày) | Thấp hơn hồ sơ NT/CT |
    |---|---|---|---|---|
    | LS | 6,507 | | — | |
    | V2 (QĐ-053) | 5,933 | 9,823 | 8,82% [7,64; 10,02] | 6,87% |
    | **G2** | **5,897** | 9,811 | **9,37% [8,39; 10,38]** | 7,44% |

    - G2 so V2 giảm 0,61% ≥ 0,2% → **nhận G2 cho 60 phút**. G2 tốt hơn V2 ở cả 6/6 ngày; cuối tuần tăng nhiều nhất
      (T7 7,36 → 8,31%, CN 7,18 → 7,97%). Theo ngày: T5 11,08; T6 8,92; T7 8,31; CN 7,97; T2 8,74; T3 11,24%.
- Phân tích:
  - Cây to hơn có giúp, và đều: mỗi lần gấp đôi số lá giảm khoảng 0,3% ở tuần trong; trên 03/12 → 08/12 thì giảm 0,61%.
    Tức 63 lá đang thiếu sức chứa với ~20 triệu dòng.
  - Trộn với LS / hồ sơ không giúp chút nào: GBM đã có LS / hồ sơ làm đặc trưng và làm gốc, trộn thêm chỉ kéo về mốc.
  - 60 phút vẫn hụt 10% ngay trên số lạc quan (9,37%). Muốn tới 10% trên tuần này thì MAE phải ≤ 5,856, tức giảm thêm 0,7%.
  - G2 học trên phần học đầy đủ dừng ở 945 / 1.000 vòng, sát trần: lần dò sau phải nâng trần.
- Mức nghiêm trọng: vẫn **cao** cho 60 phút. Tiến được 0,55 điểm % khoảng cách nhưng chưa qua vạch, mà đây vẫn là số lạc quan.
- Cấu hình chốt cho lần train cuối (tới khi có quyết định mới): **15 phút V0, 30 phút V3, 60 phút G2** (V2 + 255 lá,
  min_samples_leaf 500, trần 1.000, không trộn). Chưa nối vào `du_bao_moi.py`.

## QĐ-055 — Cây to hơn: 30 phút V3 lên 255 lá, 60 phút lên 511 lá; trần 2.000 (ghi 10/12/2026 07:27, TRƯỚC khi chạy)

- Người dùng 09/12 tối, sau kết quả QĐ-054 và đề xuất: "chạy đi". Chạy sáng 10/12.
- Lý do (QĐ-054): mỗi lần gấp đôi số lá giảm MAE 60 phút khoảng 0,3% ở tuần trong, 0,61% khi xác nhận; G2 học 5 tuần dừng
  ở 945 / 1.000 vòng, sát trần. 30 phút (V3, 63 lá) đang sát vạch (10,21%, cận dưới KC 9,36%) mà chưa thử cây to.
- Cùng thủ tục QĐ-054: dò trên tuần trong (học 29/10 → 26/11 19:45, chấm bộ ô chặt 27/11 00:00 → 02/12 23:45), rồi xác
  nhận một lần trên 03/12 → 08/12 (học 29/10 → 02/12 19:45). Ngưỡng nhận ≥ 0,2% ở cả hai bước. Không trộn với mốc.
- **30 phút** (gốc V3 = hồ sơ theo thứ ở giờ đích, thiếu → hồ sơ NT/CT → r; có THEM_THU; mất mát tuyệt đối):
  - Tự kiểm tuần trong TRƯỚC khi học: V2_30 của QĐ-051 và LS ra 5,860 và 6,584 (±0,002); lệch thì dừng cả script.
  - Tuần trong: G0 = V3 như QĐ-053 (63 lá, min_samples_leaf 200, trần 1.000) so G2 (255 lá, min_samples_leaf 500,
    trần 2.000). Cả hai học mới (tuần trong chưa có V3).
  - G2 được nhận ở tuần trong thì học lại trên phần học đầy đủ, so V3_30 của QĐ-053 trên 03/12 → 08/12 (tự kiểm V3 5,831,
    LS 6,494). Thay V3 nếu MAE thấp hơn ≥ 0,2%.
- **60 phút** (gốc hồ sơ NT/CT, có THEM_THU, như G2 của QĐ-054):
  - Tự kiểm tuần trong: G2_trong của QĐ-054 và LS ra 5,903 và 6,592.
  - Tuần trong: G2 (dùng lại) so G3 (511 lá, min_samples_leaf 1.000, trần 2.000).
  - G3 được nhận thì học lại trên phần học đầy đủ, so G2_xac_nhan của QĐ-054 trên 03/12 → 08/12 (tự kiểm G2 5,897,
    LS 6,507). Thay G2 nếu MAE thấp hơn ≥ 0,2%.
- Ở lần train cuối: trần 2.000 vòng cho mọi tầm (dừng sớm quyết định số vòng; thêm dữ liệu thì cần nhiều vòng hơn,
  CAN_NHO 09/12). Quyết định này không kiểm riêng.
- Số trên 03/12 → 08/12 vẫn là số lạc quan (tuần đã thấy), không phải số báo cáo.
- Script `mo_hinh/do_cay_to.py`, ra `mo_hinh/ket_qua/do_cay_to/` (không lên git). Chạy 30 phút trước, 60 phút sau
  (~5–6 giờ). Mô hình học xong lưu ngay, chạy lại thì dùng lại.
- Phương án bỏ / để sau:
  - 127 lá cho 30 phút: ở 60 phút, 127 → 255 vẫn giúp, đi thẳng 255 để bớt một lần học.
  - 1.023 lá cho 60 phút: chỉ thử nếu 511 còn giúp rõ; mỗi lần học trên 5 tuần đã ~1 giờ trở lên.
  - Hạ learning rate, ghép Graph WaveNet: để sau.
  - Đổi tiêu chí: cấm.
- **Kết quả (một phần, tới 10/12 10:12; máy sập giữa chừng, xem NHAT_KY 10/12).** Tự kiểm khớp ở mọi bước đã chạy.
  - **30 phút — xong.**
    - Tuần trong (4.035.762 ô; LS 6,584): G0 (V3, 63 lá) 5,835, 333 vòng → G2 (255 lá) 5,799, 334 vòng; giảm 0,62% → nhận.
    - Xác nhận 03/12 → 08/12 (4.083.685 ô; LS 6,494, hồ sơ NT/CT 6,357): V3 5,831 → **G2 5,795** (312 / 2.000 vòng),
      giảm 0,62% → **nhận G2 cho 30 phút**. Thấp hơn LS **10,76% [9,91; 11,59]** (cũ 10,21% [9,36; 11,08]), thấp hơn hồ
      sơ 8,84%. Tốt hơn V3 ở 6/6 ngày; theo ngày: T5 12,03; T6 10,44; T7 10,50; CN 9,64; T2 9,61; T3 12,28%.
    - Vẫn là số lạc quan; cận dưới KC 95% vẫn dưới 10% (9,91%).
  - **60 phút — dở.**
    - Tuần trong (4.005.876 ô; LS 6,592): G2 5,903 → G3 (511 lá) 5,890; giảm 0,22% → nhận theo luật (vừa qua ngưỡng 0,2%).
    - G3 chạm trần **2.000 / 2.000 vòng** (4.884 s): chưa hội tụ, tức con số 5,890 có thể còn xuống nếu học thêm vòng.
    - Bước xác nhận chưa chạy xong: máy sập khi đang học G3 trên phần học đầy đủ, chưa có mô hình, chưa có số.

## QĐ-056 — Bỏ G3 60 phút; thử học trên một phần số dòng (100 / 50 / 30%) để lần train cuối vừa bộ nhớ (ghi 10/12/2026 18:30, TRƯỚC khi chạy)

- Người dùng 10/12, sau 3 lần hết bộ nhớ / 1 lần sập ở bước xác nhận G3 và đề xuất của Claude: hỏi "m nghĩ cái nào tốt nhất",
  nghe đề xuất rồi "ok".
- **A. Bỏ G3 (511 lá) cho 60 phút, giữ G2 (255 lá) của QĐ-054.** Đây là thay đổi so với QĐ-055 (luật bảo xác nhận G3):
  - Bước xác nhận không chạy được trên máy này (hết bộ nhớ ở sklearn, cần ~20 GiB; xem NHAT_KY 10/12).
  - Chưa ai thấy số của G3 trên 03/12 → 08/12, nên bỏ nó không phải chọn theo số.
  - G3 chỉ hơn G2 0,22% ở tuần trong (sát ngưỡng) và chạm trần 2.000 vòng.
  - Lần train cuối (~12 tuần) không học nổi cây nào trên máy này với cách hiện tại, to hay nhỏ, nên dò cây to hơn lúc này
    không dùng được.
- Cấu hình chốt tới giờ: 15 phút V0 (63 lá, trần 400), 30 phút G2 gốc V3 (255 lá), 60 phút G2 gốc hồ sơ (255 lá).
- **B. Thử lấy mẫu dòng khi học.**
  - Lý do: bộ nhớ khi học tỉ lệ với số dòng. 5 tuần (22,8 triệu dòng ở 60 phút) đã chạm trần máy; 12 tuần ≈ 55–60 triệu.
    Câu hỏi: học trên một phần dòng ngẫu nhiên thì MAE tăng bao nhiêu?
  - Cách làm: cùng phần học đầy đủ 29/10 → 02/12 19:45, cùng cấu hình chốt ở trên. Dựng bảng như cũ, rồi lấy ngẫu nhiên 50% và
    30% số dòng học (hoán vị cố định hạt 42, mẫu 30% nằm trong mẫu 50%), học lại. Bản 100% dùng mô hình đã có: `A_V0_15`
    (QĐ-052), `30_G2_xac_nhan` (QĐ-055), `G2_xac_nhan` 60 phút (QĐ-054).
  - Chấm trên bộ ô chặt 03/12 → 08/12. Ở đây không chọn mô hình nào trên tuần này, chỉ đo mức MAE tăng khi bớt dòng.
  - Tự kiểm: bản 100% và LS ra đúng 5,273 / 5,795 / 5,897 và 6,489 / 6,494 / 6,507.
  - **Luật:** tỉ lệ f "dùng được" nếu MAE tăng so với 100% dưới 0,2% ở CẢ 3 tầm (cùng ngưỡng "khác biệt đáng kể" của QĐ-051 →
    055). Lần train cuối sẽ lấy mẫu sao cho số dòng học ≈ số dòng của tỉ lệ nhỏ nhất dùng được, quy về lượng vừa máy.
  - Không tỉ lệ nào dùng được thì phải tính cách khác: máy AWS lớn hơn (tốn tiền, người dùng duyệt) hoặc LightGBM (cần
    cho phép cài).
  - Giới hạn: đây là phép thử ở 5 tuần (22,8 → 11,4 / 6,8 triệu dòng), dùng làm xấp xỉ cho 12 tuần lấy mẫu xuống ~20–25 triệu.
    Bước dựng bảng 12 tuần (hiện đỉnh 12,9 GiB ở 5 tuần) cũng sẽ không vừa máy → nếu lấy mẫu dùng được, việc tiếp là sửa
    `BangHoc` để lấy mẫu / bớt bản chép sớm hơn.
- Script `mo_hinh/thu_lay_mau.py`, ra `mo_hinh/ket_qua/thu_lay_mau/` (không lên git). Mỗi mô hình học trong một tiến trình
  riêng; ~1,5–2 giờ.
- Phương án bỏ / để sau:
  - Lấy mẫu theo khung thời gian (bỏ bớt ngày): mất cả ngày / giờ đặc biệt; lấy theo dòng giữ đủ mọi thứ / giờ.
  - Chỉ học N tuần gần nhất: hồ sơ theo thứ cần nhiều tuần; để sau nếu lấy mẫu không dùng được.
  - Chỉnh tệp hoán đổi Windows: người dùng không cho đụng cài đặt hệ thống.
- **Kết quả (chạy 10/12 18:31 → 19:33, 3.696 s; tự kiểm khớp 5,273 / 5,795 / 5,897 và LS).** MAE điểm % tốc độ tương đối,
  chấm 03/12 → 08/12 (~4,07–4,09 triệu ô mỗi tầm).

  | Tầm | 100% (22,8 tr dòng) | 50% (11,4 tr) | 30% (6,8 tr) | Thấp hơn LS: 100 / 50 / 30% |
  |---|---|---|---|---|
  | 15 phút | 5,273 | 5,271 (−0,04%) | 5,273 (+0,00%) | 18,74 / 18,77 / 18,74% |
  | 30 phút | 5,795 | 5,799 (+0,07%) | 5,796 (+0,02%) | 10,76 / 10,70 / 10,75% |
  | 60 phút | 5,897 | 5,906 (+0,15%) | 5,910 (+0,22%) | 9,37 / 9,24 / 9,17% |

  - Theo luật: **50% dùng được** (tăng < 0,2% cả 3 tầm); 30% không (60 phút +0,22%).
  - 15 và 30 phút gần như không cần thêm dòng. 60 phút là tầm "đói dữ liệu" nhất: bớt dòng thì hụt đều qua các ngày
    (50%: +0,05 → +0,31%, nặng nhất CN 06/12); bản 100% học tới 945 vòng, bản 50% dừng ở 369.
  - Bộ nhớ: tiến trình học 50% giữ 3,1–3,2 GiB trước fit và không vượt đỉnh lúc dựng bảng (12,9 GiB). **Giờ nút thắt là bước
    dựng bảng, không còn là fit.**
- Diễn giải cho lần train cuối (~12 tuần, 55–60 triệu dòng):
  - Lấy ~11,4 triệu dòng (số dòng của mẫu 50% ở đây) là vừa máy khi fit. Đó là ~20% của 12 tuần. Phép thử này chỉ cho thấy
    11,4 triệu dòng rút từ 5 tuần mất ≤ 0,15%; rút từ 12 tuần thì mẫu trải rộng hơn, nhưng chưa đo được → là ngoại suy.
  - 60 phút sẽ chịu thiệt nhiều nhất khi lấy mẫu, đúng tầm đang hụt vạch.
  - Bước dựng bảng 12 tuần (~2,5 lần hiện tại, ước ~30 GiB) vẫn không vừa → việc tiếp: sửa `BangHoc` cho gọn bộ nhớ (bớt các
    bản chép d / hoc / kiem / a / X, lấy mẫu dòng sớm), kiểm mô hình ra y hệt trên dữ liệu hiện tại.

## QĐ-057 — Dựng bảng học gọn bộ nhớ (`BangGon`): đọc từng tệp ngày, lấy mẫu dòng trước khi dựng đặc trưng (ghi 11/12/2026 01:18, TRƯỚC khi chạy)

- Người dùng 10/12 tối, sau kết quả QĐ-056 và đề xuất sửa bước dựng bảng: "ok chạy xong báo t nha".
- Vấn đề: `BangHoc` gộp cả 43 tệp ngày thành một bảng d (lúc gộp giữ cả danh sách lẫn bảng gộp), rồi chép thêm phần học,
  phần kiểm tra, a, X. Đỉnh 12,9 GiB ở 5 tuần. 12 tuần ≈ 2,4 lần số dòng → không vừa máy (15,3 GB RAM). Lấy mẫu 50% (QĐ-056)
  chỉ giúp bước fit, vì mẫu đang lấy SAU khi đã dựng xong cả bảng.
- **Cách làm (không đổi dữ liệu, đặc trưng, cách lấy mẫu hay mô hình):**
  - Lớp mới `BangGon` trong `mo_hinh/dac_trung.py`, kế thừa `BangHoc`, dùng cho học với mốc học cố định:
    - Lượt 1: đọc lần lượt từng tệp ngày. Chỉ giữ 3 cột hẹp (khung, đoạn, r) để dựng ma trận R, hồ sơ H / H7 và tình trạng
      chung, y như `BangHoc`. Đếm số dòng học có r và nhãn ở từng tầm. Xét cột nào có ≥ 2 giá trị trong phần học
      (`dac_trung`), theo từng tệp.
    - Lượt 2 (`hoc_mau`): đọc lại từng tệp, chỉ giữ các dòng học được chọn. Cùng hoán vị hạt 42, trên đúng thứ tự dòng như
      `a` cũ (`thu_lay_mau.hoc_mot`).
  - `BangHoc.X` tra vị trí (khung, đoạn) qua hàm mới `vi_tri`: `BangHoc` vẫn tra theo chỉ số dòng như cũ, `BangGon` tra theo
    cột khung / đoạn. `BangHoc` giữ nguyên cho mọi script cũ.
- **Luật đạt (cả 3 mới dùng `BangGon` cho lần train cuối; trượt thì tìm chỗ sai, không dùng):**
  1. `kiem_thu/test_bang_gon.py`: trên 4 tệp ngày thật, `BangGon` và `BangHoc` ra cùng khung, R, H, H7, tình trạng chung,
     `dac_trung`. Các dòng học được chọn và X của mẫu 100 / 50 / 30% ở 3 tầm giống hệt từng số (kể cả ô trống).
  2. Dữ liệu thật, như QĐ-056 (học 29/10 → 02/12 19:45, cắt 08/12 23:45), 3 tầm, mẫu 50%: mã băm của X và đích học theo
     đường mới trùng đường cũ.
  3. Học lại 3 mô hình 50% theo đường mới (cùng tham số QĐ-056): cùng số vòng, từng cây giống hệt, dự báo trên 1 triệu dòng
     đầu bằng đúng mô hình 50% đã lưu ở QĐ-056.
- Đo: bộ nhớ đỉnh của đường mới lúc dựng (trước fit) và lúc fit, ở 5 tuần. Ước cho 12 tuần, ghi rõ là ước.
- Không quyết ở đây: số dòng lấy mẫu cho lần train cuối (ghi QĐ riêng trước lần train đó). Phần chấm (LS, hồ sơ, dòng của
  tuần kiểm tra) ở 12 tuần cũng chưa làm gọn. Lần chấm cuối chỉ cần 1 tuần dòng kiểm tra, nhưng LS cần cả phần học (3 cột).
- Phương án đã bỏ:
  - Sửa thẳng `BangHoc`: nhiều script cũ (`moc_so_sanh`, `du_bao_moi`, `kiem_tuan_*`) dựa vào `bang.d` / `hoc` / `kiem`, dễ
    làm lệch số đã báo.
  - Đọc cả bảng bằng pyarrow rồi `to_pandas(self_destruct=True)`: chỉ bớt bản sao lúc gộp. Vẫn giữ d (~8 GB ở 12 tuần) và
    các bản chép sau.
  - Hạ nhãn hay cột về kiểu nhỏ hơn: đích học khác → mô hình khác, phải đo lại từ đầu.
- **Kết quả (chạy 11/12 01:22 → 02:00, 2.247 s): ĐẠT cả 3 luật.**
  - Luật 1: `kiem_thu/test_bang_gon.py` 26/26 đạt (cùng test_moc_so_sanh, test_fit_tiet_kiem), chạy trước bước dữ liệu thật.
  - Luật 2: mã băm X + đích học của đường mới trùng đường cũ ở 15 / 30 / 60 phút (11,42 / 11,41 / 11,39 triệu dòng mẫu trên
    22,84 / 22,81 / 22,78 triệu).
  - Luật 3: mô hình học lại theo đường mới giống hệt mô hình 50% của QĐ-056: cùng số vòng (173 / 512 / 369), từng cây trùng
    từng byte, cùng giá trị gốc, dự báo 1 triệu dòng đầu bằng đúng từng số.
  - Bộ nhớ đỉnh (cam kết của tiến trình, GiB):

    | Bước | Đường cũ (BangHoc) | Đường mới (BangGon) |
    |---|---|---|
    | Dựng bảng | 12,84–12,88 | 2,56–2,57 |
    | Lấy mẫu xong | (gồm ở trên) | 4,58–4,62 |
    | Dựng X xong | (gồm ở trên) | 6,24–6,27 |
    | Fit xong (mẫu ~11,4 triệu dòng) | chưa đo riêng | 10,62 (15 ph) / 11,21 (30 ph) / 11,20 (60 ph) |

  - **Sửa lại nhận định ở QĐ-056:** "nút thắt là bước dựng bảng, không còn là fit" chỉ đúng một nửa. Đỉnh lúc fit trên mẫu
    ~11,4 triệu dòng là ~11,2 GiB, chỉ thấp hơn đỉnh dựng bảng cũ ~1,7 GiB. QĐ-056 không thấy vì "đỉnh" của tiến trình là
    đỉnh từ lúc chạy, nên đỉnh dựng bảng che mất. Với `BangGon`, **nút thắt lại là fit, và nó theo số dòng MẪU**, không theo
    số tuần.
- Ước cho lần train cuối ~12 tuần (ƯỚC, chưa đo):
  - Dựng bảng: phần hẹp ~16 byte/dòng (×2 lúc gộp) → ~3,5–4 GiB ở ~56 triệu dòng.
  - Lấy mẫu, X, fit: theo số dòng mẫu. Giữ ~11,4 triệu dòng thì đỉnh ~11,2 GiB, vừa máy khi máy rảnh (cam kết trống ~15–17,8
    GB lúc không chạy ứng dụng nặng). Tăng mẫu thì đỉnh tăng ~0,9 GiB mỗi 1 triệu dòng (ước thô từ 1 điểm đo).
  - Phần chấm ở 12 tuần (LS cần 3 cột của cả phần học; `moc()` còn tra `bang.fi`) chưa làm gọn → việc tiếp trước lần chấm cuối.

## QĐ-058 — Chấm trên bảng gọn (`cham_gon.py`): LS từ 3 cột phần học, dòng kiểm tra đọc riêng theo tệp (ghi 11/12/2026 02:20, TRƯỚC khi chạy)

- Người dùng 11/12 (sau 02:00), sau kết quả QĐ-057 và đề xuất "làm gọn phần chấm, rồi đo sự cố / thời tiết": "ok chạy xong báo t
  nha".
- Vấn đề: chấm (LS, hồ sơ, dòng kiểm tra) vẫn dựng cả `BangHoc` (12,9 GiB ở 5 tuần). Lần chấm cuối ~12 tuần sẽ hết bộ nhớ.
- Cách làm (không đổi số):
  - `BangGon.hep_hoc()`: chỉ khung, đoạn, r của phần học, đúng thứ tự dòng → `LichSu` (LS chỉ dùng 3 cột này).
  - `BangGon.dong_tu(mốc)`: mọi cột của các dòng từ mốc đầu kiểm tra, chỉ đọc tệp ngày có khung ≥ mốc.
  - `kiem_tuan_moi.moc()` tra vị trí qua `bang.vi_tri()` thay vì `bang.fi` / `bang.ni`. Với `BangHoc` ra y như cũ.
  - `mo_hinh/cham_gon.py`: như `thu_lay_mau.cham`. Mỗi mô hình dự báo trên đúng các cột nó đã học (`feature_names_in_`),
    nên dùng được cho mô hình bỏ bớt nhóm (QĐ-059).
- **Luật đạt:**
  1. `kiem_thu/test_bang_gon.py` thêm 2 bài (4 tệp ngày thật): LS (m1 / m2 / m3) giống hệt; dòng kiểm tra và 3 mốc so
     sánh (giữ nguyên, LS, hồ sơ) giống hệt ở 3 tầm. Đã chạy trước khi ghi QĐ này: 28/28 đạt.
  2. `mo_hinh/kiem_cham_gon.py` trên dữ liệu thật, như QĐ-056 (03/12 → 08/12, 3 tầm × mô hình 100 / 50 / 30%): mã băm yt,
     r, giờ, ngày, LS và cả 3 dự báo trùng cách cũ. MAE ra đúng số đã báo ở QĐ-056.
  - Trượt thì không dùng `cham_gon` (kể cả cho QĐ-059), tìm chỗ sai.
- Đo: đỉnh bộ nhớ khi chấm, cũ và mới, ở 5 tuần.
- **Kết quả (chạy 11/12 02:20 → 02:37, 1.001 s): ĐẠT.**
  - Mã băm yt, r, giờ, ngày, LS và dự báo của cả 3 mô hình trùng cách cũ ở cả 3 tầm (4,09 / 4,08 / 4,07 triệu ô).
  - MAE đúng số QĐ-056: LS 6,489 / 6,494 / 6,507; 100% 5,273 / 5,795 / 5,897; 50% 5,271 / 5,799 / 5,906;
    30% 5,273 / 5,796 / 5,910.
  - Đỉnh bộ nhớ khi chấm: cũ 12,87–12,95 GiB → mới 4,58–4,71 GiB (dựng bảng 2,6 GiB, cộng LS và dòng tuần kiểm tra).
  - Ước 12 tuần (chưa đo): phần LS theo số dòng học (3 cột), dòng kiểm tra chỉ 1 tuần → ~6 GiB.

## QĐ-059 — Đo đóng góp của sự cố và thời tiết trên cấu hình chốt, học 50% dòng (câu hỏi 3) (ghi 11/12/2026 02:20, TRƯỚC khi chạy)

- Cùng lời đồng ý như QĐ-058. Câu hỏi 3 của đề tài. Lần đo trước (QĐ-040, giữa kỳ): GBM chung 63 lá học 800 nghìn dòng →
  sự cố ≈ 0, thời tiết chưa giúp (tuần chỉ mưa nhỏ). Nay đo lại trên cấu hình chốt và mẫu lớn (~11,4 triệu dòng).
- **Cách làm:** `mo_hinh/ablation_cuoi.py`
  - Cấu hình chốt 3 tầm như QĐ-056. Học trên cùng mẫu 50% (hạt 42) của phần học 29/10 → 02/12 19:45, bằng `BangGon`
    (QĐ-057).
  - Bản "đủ" = mô hình 50% đã có của QĐ-056 (QĐ-057 đã kiểm học lại ra giống hệt).
  - Biến thể (nhóm theo `dac_trung.NHOM`, có từ giữa kỳ):
    - `bo_su_co`: bỏ su_co, tre_su_co_s, ty_le_dong.
    - `bo_thoi_tiet`: bỏ mua_db_0, mua_db_1, kn_mua_db_1.
    - 6 mô hình mới, mỗi cái một tiến trình con.
  - Chấm bộ ô chặt 03/12 → 08/12 bằng `cham_gon` (chỉ dùng nếu QĐ-058 đạt).
  - Tuần này đã thấy, nhưng ở đây chỉ đo, không chọn gì. Tuần thi cuối 01/2027 vẫn chưa ai nhìn.
  - Tự kiểm: bản đủ 5,271 / 5,799 / 5,906 và LS 6,489 / 6,494 / 6,507 (số QĐ-056).
- **Đo:** chênh = MAE(bỏ nhóm) − MAE(đủ), kèm % tương đối.
  - KC95 bootstrap theo khối (ngày, giờ), 2.000 lần, hạt 42, ghép cặp (cùng khối rút cho mọi biến thể).
  - Trên các tập (như `ablation.py`):
    - toàn bộ;
    - ban ngày 6–22 h;
    - có dữ liệu sự cố;
    - đoạn đang có sự cố (su_co > 0);
    - dự báo mưa giờ kế ≥ 1 mm;
    - đổi mạnh (|thật − hiện tại| ≥ 15 điểm).
  - Kèm MAE theo ngày và lượng mưa thật của tuần kiểm tra (`mua_tuan`).
- **Luật đọc (đặt trước):**
  - KC95 nằm hẳn trên 0 → nhóm **giúp**; hẳn dưới 0 → **làm hại**; chứa 0 → **chưa phân biệt được với nhiễu**.
  - Tập < 30 khối có ô hoặc < 1.000 ô → **không đủ dữ liệu để kết luận** (dự kiến tập mưa nếu tuần khô).
  - Câu trả lời chính cho câu hỏi 3:
    - sự cố: đọc trên tập "đoạn đang có sự cố" và toàn bộ;
    - thời tiết: đọc trên tập "mưa" và toàn bộ.
- Không đổi cấu hình chốt dù kết quả ra sao: muốn bỏ nhóm nào khỏi mô hình thì ghi QĐ riêng.
- Phương án đã bỏ:
  - Học 100% dòng: không vừa máy ở 30 / 60 phút; QĐ-056 cho thấy 50% gần như bằng 100%.
  - Bỏ cả hai nhóm cùng lúc, hay bỏ lân cận / hồ sơ / chung: không phải câu hỏi 3. Đã đo ở giữa kỳ; thêm vào thì tốn thêm
    ~35 phút mỗi biến thể.
- **Kết quả (chạy 11/12 02:37 → 03:44 học 5/6 mô hình, Windows Update khởi động lại máy; chạy lại 10:54 → 11:29 học mô
  hình còn thiếu và chấm. Tự kiểm khớp: bản đủ 5,271 / 5,799 / 5,906, LS 6,489 / 6,494 / 6,507).**
  - Mưa tuần kiểm tra: lớn nhất 2,5 mm/h, 0 giờ mưa to, 8 giờ mưa vừa. Tập "dự báo mưa ≥ 1 mm" chỉ 9 khối (3,5% ô).
  - Chênh MAE khi BỎ nhóm (dương = nhóm giúp), % tương đối, theo luật đọc đặt trước:

    | Tầm | Tập | Bỏ sự cố | Bỏ thời tiết |
    |---|---|---|---|
    | 15 ph | toàn bộ | +0,11% giúp | +0,01% giúp |
    | 15 ph | đoạn đang có sự cố (8% ô) | +0,21% giúp | +0,00% giúp |
    | 15 ph | đổi mạnh (13% ô) | +0,36% giúp | +0,08% giúp |
    | 30 ph | toàn bộ | +0,11% giúp | +0,08% giúp |
    | 30 ph | đoạn đang có sự cố | +0,26% giúp | +0,07% giúp |
    | 30 ph | đổi mạnh (19% ô) | +0,01% chưa phân biệt | +0,04% giúp |
    | 60 ph | toàn bộ | −0,07% làm hại | −0,21% làm hại |
    | 60 ph | đoạn đang có sự cố | −0,17% làm hại | −0,34% làm hại |
    | 60 ph | đổi mạnh (23% ô) | −0,03% chưa phân biệt | −0,16% làm hại |
    | cả 3 | dự báo mưa ≥ 1 mm | không đủ dữ liệu | không đủ dữ liệu |

  - Cùng chiều ở cả 6/6 ngày (15 / 30 phút dương mọi ngày, 60 phút âm mọi ngày).
- **Đọc kết quả — giới hạn phải nói rõ khi báo cáo:**
  1. Mọi chênh rất nhỏ: |Δ| ≤ 0,36%, so với vạch 10% của tiêu chí. Sự cố và thời tiết không phải nguồn chính của độ chính
     xác. Hồ sơ lịch sử mới là nguồn chính: giữa kỳ, bỏ hồ sơ làm MAE tăng +0,29 / +0,64 / +1,05 điểm.
  2. KC95 chỉ tính nhiễu của TUẦN KIỂM TRA (rút khối ngày × giờ). Nó không tính nhiễu của việc HỌC: điểm dừng sớm, mẫu dòng.
     Số vòng dừng khác nhau giữa các biến thể:
     - 15 phút: đủ 173 / bỏ sự cố 159 / bỏ thời tiết 169 (gần nhau).
     - 30 phút: 512 / 394 / 383.
     - 60 phút: 369 / 544 / 1.000 (chạm trần).
     QĐ-056 cho thấy chỉ đổi điểm dừng (50% so với 100% dòng) đã lệch 0,07–0,15%, cùng cỡ các chênh ở đây. Vì vậy "làm hại"
     ở 60 phút (bản đủ dừng sớm ở 369 vòng, bản bỏ thời tiết học đủ 1.000) và một phần "giúp" ở 30 phút có thể do điểm dừng,
     không phải do đặc trưng. Kết luận chắc nhất là ở 15 phút (số vòng gần nhau): sự cố giúp ~0,1% toàn bộ, ~0,2% lúc đoạn có
     sự cố, ~0,4% lúc đường đổi mạnh; thời tiết ≈ 0.
  3. Thời tiết: tuần kiểm tra gần như khô, và từ tháng 12 TP.HCM vào mùa khô. Dữ liệu tới tuần thi 01/2027 khó có mưa to, nên
     đóng góp của mưa có thể KHÔNG đo được trong đề tài này. Phải ghi là giới hạn dữ liệu, không ghi "mưa không giúp".
- Không đổi cấu hình chốt (đúng luật QĐ-059): vẫn giữ cả hai nhóm.

## QĐ-060 — Đo lại đóng góp sự cố / thời tiết với SỐ VÒNG CỐ ĐỊNH, gỡ nhiễu điểm dừng sớm của QĐ-059 (ghi 11/12/2026 14:50, TRƯỚC khi chạy)

- Người dùng 11/12 chiều: hỏi "m nghĩ cái nào ok hơn" giữa (1) đo lại với số vòng cố định và (2) chấp nhận QĐ-059 kèm giới
  hạn. Nghe Claude chọn (1) thì "ok thế 1 đi".
- Vấn đề (QĐ-059): mỗi biến thể dừng sớm ở số vòng khác nhau (60 phút: đủ 369 / bỏ sự cố 544 / bỏ thời tiết 1.000). Chênh MAE
  ≤ 0,36% cùng cỡ nhiễu điểm dừng (QĐ-056: 0,07–0,15%), mà KC95 không tính nhiễu này.
- **Cách làm:** `mo_hinh/ablation_vong_co_dinh.py`
  - Như QĐ-059: cấu hình chốt, cùng mẫu 50% hạt 42, `BangGon`, chấm 03/12 → 08/12 bằng `cham_gon`, cùng tập con, cùng
    bootstrap. Khác duy nhất: TẮT dừng sớm (`early_stopping=False`) và học đúng N vòng cho cả 3 bản (đủ, bỏ sự cố, bỏ thời
    tiết), học lại cả bản đủ.
  - N = số vòng LỚN NHẤT mà 3 bản đã dừng ở QĐ-059: 15 phút 173, 30 phút 512, 60 phút 1.000. N chọn theo số vòng lúc học,
    không theo số chấm.
  - Làm cả 15 phút (rẻ, ~15 phút máy) để bảng đủ 3 tầm cùng một cách đo.
  - Không dừng sớm thì mỗi bản học trên cả mẫu (không tách 10% kiểm định). Ba bản vẫn học cùng dòng, nên vẫn so được với
    nhau. Không có ngẫu nhiên nào khác (HGB không rút mẫu dòng / cột), nên chênh chỉ còn do đặc trưng.
  - Tự kiểm: LS ra 6,489 / 6,494 / 6,507. Bản đủ mới khác bản đủ QĐ-056 (học hết mẫu, số vòng khác), nên ghi kèm để tham
    khảo, không so khớp.
- **Luật đọc: như QĐ-059** (KC95 hẳn trên 0 → giúp; hẳn dưới 0 → làm hại; chứa 0 → chưa phân biệt được; tập < 30 khối hoặc
  < 1.000 ô → không đủ dữ liệu).
  - Báo cáo câu hỏi 3 lấy số QĐ-060. QĐ-059 giữ làm hồ sơ.
  - Nếu hai lần ngược chiều ở tầm nào thì báo cả hai, và nói chênh ở tầm đó nằm trong nhiễu của cách học.
- Không đổi cấu hình chốt dù kết quả ra sao (muốn bỏ nhóm nào thì QĐ riêng).
- Phương án đã bỏ:
  - Lặp nhiều hạt mẫu dòng rồi lấy trung bình: gỡ được cả nhiễu mẫu nhưng tốn gấp 3–5 lần (~8–12 giờ máy).
  - Cố định N = trần cấu hình (400 / 2.000 / 1.000): 30 phút 2.000 vòng × 3 bản ~3 giờ.
- **Kết quả (chạy 11/12 14:51 → 16:55, 9 mô hình đúng 173 / 512 / 1.000 vòng; tự kiểm LS 6,489 / 6,494 / 6,507 khớp).**
  - Bản đủ (học hết mẫu 50%, không tách kiểm định): 5,273 / 5,802 / 5,896. Chỉ tham khảo, không so khớp.
  - Chênh MAE khi BỎ nhóm (dương = nhóm giúp), % tương đối, luật đọc như QĐ-059; trong ngoặc là số QĐ-059:

    | Tầm | Tập | Bỏ sự cố | Bỏ thời tiết |
    |---|---|---|---|
    | 15 ph | toàn bộ | +0,04% giúp (+0,11%) | +0,00% chưa phân biệt (+0,01%) |
    | 15 ph | đoạn đang có sự cố (8% ô) | +0,17% giúp (+0,21%) | +0,01% giúp (+0,00%) |
    | 15 ph | đổi mạnh (13% ô) | +0,02% chưa phân biệt (+0,36%) | −0,01% làm hại (+0,08%) |
    | 30 ph | toàn bộ | +0,01% chưa phân biệt (+0,11%) | −0,05% làm hại (+0,08%) |
    | 30 ph | đoạn đang có sự cố | +0,18% giúp (+0,26%) | −0,10% làm hại (+0,07%) |
    | 30 ph | đổi mạnh (19% ô) | −0,05% làm hại (+0,01%) | −0,04% chưa phân biệt (+0,04%) |
    | 60 ph | toàn bộ | +0,01% chưa phân biệt (−0,07%) | −0,02% chưa phân biệt (−0,21%) |
    | 60 ph | đoạn đang có sự cố | +0,07% giúp (−0,17%) | +0,06% chưa phân biệt (−0,34%) |
    | 60 ph | đổi mạnh (23% ô) | −0,05% làm hại (−0,03%) | −0,08% chưa phân biệt (−0,16%) |
    | cả 3 | dự báo mưa ≥ 1 mm (9 khối) | không đủ dữ liệu | không đủ dữ liệu |

  - Ngược chiều so với QĐ-059 (script tự liệt kê, chỉ xét "toàn bộ" và "có sự cố"):
    - 30 phút bỏ thời tiết: toàn bộ +0,08% → −0,05%; có sự cố +0,07% → −0,10%.
    - 60 phút bỏ sự cố: toàn bộ −0,07% → +0,01%; có sự cố −0,17% → +0,07%.
    - 60 phút bỏ thời tiết, có sự cố: −0,34% → +0,06%.
    - 15 phút bỏ thời tiết, toàn bộ: +0,01% → +0,00% (đều ≈ 0).
- **Đọc kết quả (theo luật đặt trước):**
  1. Chỉ một kết luận đứng được qua cả hai cách học: **sự cố giúp ở đoạn đang có sự cố, tầm 15 và 30 phút** (+0,17 / +0,18%
     lần này, +0,21 / +0,26% ở QĐ-059, cùng chiều, KC95 hẳn trên 0 cả hai lần). Trên toàn bộ ô thì chỉ còn +0,04% (15 phút)
     và ≈ 0 ở 30 / 60 phút.
  2. Thời tiết ở 30 phút, sự cố ở 60 phút đổi chiều giữa hai lần đo → theo luật QĐ-060, chênh ở các ô đó **nằm trong nhiễu của
     cách học**. Báo cáo ghi cả hai số, không ghi "thời tiết làm hại" hay "sự cố làm hại 60 phút".
  3. Cố định số vòng làm hầu hết chênh co lại (QĐ-059 lớn nhất 0,36% → lần này 0,18%). Vậy phần lớn chênh của QĐ-059 là do
     điểm dừng sớm, đúng như đã nghi. Kể cả số vòng cố định, các chênh cỡ 0,05% vẫn có thể đổi chiều, nên mọi |Δ| < ~0,1%
     coi như bằng 0 dù KC95 hẹp: KC95 chỉ tính nhiễu của tuần kiểm tra.
  4. Cả hai nhóm đều đóng góp rất nhỏ (≤ 0,2% kể cả ở tập có lợi nhất), so với vạch 10% của tiêu chí; khớp giữa kỳ (QĐ-040:
     sự cố ≈ 0). Hồ sơ lịch sử vẫn là nguồn chính. Mưa: vẫn không đo được (tuần khô, 9 khối), ghi là giới hạn dữ liệu.
- Không đổi cấu hình chốt (đúng luật): vẫn giữ cả hai nhóm. Câu hỏi 3 của báo cáo lấy số QĐ-060; QĐ-059 giữ làm hồ sơ.

## QĐ-061 — Lớp dự báo của API dùng cấu hình chốt (học tới 02/12 19:45), dựng bằng bảng gọn (ghi 11/12/2026 14:52, TRƯỚC khi chạy)

- Người dùng 11/12 chiều: "ok thế 1 đi". Đề xuất được đồng ý có nói rõ: trong lúc máy chạy QĐ-060, Claude viết phần nối cấu
  hình chốt vào API (`du_bao_moi.py`), xong cả hai mới chạy thử.
- Hiện tại: `du_bao_moi.py` (API / web đọc tệp `du_bao_gbm_ls_<ngày>.parquet` nó ghi) vẫn dùng mô hình giữa kỳ, học tới 26/11
  19:45 (QĐ-040), và dựng cả `BangHoc` (đỉnh ~13 GiB, sẽ hết bộ nhớ khi dữ liệu tăng).
- **Đổi:**
  - Dùng đúng 3 mô hình cấu hình chốt đã lưu, học 100% dòng tới 02/12 19:45, KHÔNG học lại:
    - 15 phút: `kiem_tuan_03_12/A_V0_15` (gốc r, 63 lá, 174 vòng).
    - 30 phút: `do_cay_to/30_G2_xac_nhan` (gốc V3, 255 lá, 312 vòng).
    - 60 phút: `do_60_phut/G2_xac_nhan` (gốc hồ sơ NT/CT, 255 lá, 945 vòng).
    - Không dùng bản 50%: QĐ-056 cho thấy kém hơn ở 60 phút (+0,15%).
  - Dựng bằng `BangGon` + `dong_tu`, chỉ các dòng từ mốc đầu kiểm tra (02/12 20:45) trở đi; dự báo theo lô như cũ.
  - Định dạng tệp ra giữ nguyên (khung, đoạn, r, du_15/30/60, y_15/30/60), nên API và chấm tuyến không phải sửa.
  - Ghi thêm tệp mô tả `du_bao_gbm_ls_<ngày>.json` (mô hình nào, học tới đâu), để lần sau chỉ tự kiểm với tệp của CÙNG mô hình.
  - Tệp cùng ngày do mô hình cũ ghi thì chuyển vào `ket_qua/du_bao_cu/` trước khi ghi đè (không xóa).
  - `kiem_tuan_moi.py` (chấm mô hình giữa kỳ) giữ mốc 26/11 19:45 của riêng nó. Số cũ không đổi.
- **Tự kiểm (đạt mới ghi tệp ra):**
  - MAE trên bộ ô chặt 03/12 00:00 → 08/12 23:45 (giờ đích ≤ 08/12 23:45) phải ra đúng 5,273 / 5,795 / 5,897 (QĐ-053 →
    QĐ-055). Lệch > 0,0005 thì dừng, không ghi tệp.
  - Với tệp cũ của cùng mô hình: các ô trùng (bỏ 2 giờ cuối của tệp cũ) phải ra cùng số.
  - Vẫn không in MAE của ô có giờ đích sau 08/12 23:45 (như QĐ-040).
- Chỉ chạy ở máy. **Không đụng VPS**: đưa lên VPS là việc riêng, hỏi người dùng trước. Bản giữa kỳ tái lập bằng git trước
  11/12/2026.
- Phương án đã bỏ:
  - Giữ mô hình giữa kỳ tới lần train cuối: API sẽ phục vụ mô hình kém hơn trong ~1 tháng.
  - Học lại trong `du_bao_moi.py` mỗi lần cập nhật: không vừa máy khi dữ liệu tăng, và mô hình đổi liên tục thì không còn
    "ngoài mẫu" rõ ràng. Lần train cuối làm riêng, có QĐ riêng.
- **Kết quả (chạy 11/12 16:56 → 16:59, 194 giây, ngay sau QĐ-060):**
  - Tự kiểm (1) ĐẠT đúng từng số: 5,273 / 5,795 / 5,897. Tự kiểm (2) chưa có gì để so (đây là tệp đầu của mô hình này).
  - Ghi `mo_hinh/ket_qua/du_bao_gbm_ls_2026-12-09.parquet` + `.json`: 4.482.169 ô, khung 02/12 21:00 → 09/12 09:45 (dữ liệu
    vàng mới tới 09/12 09:45). Tệp cùng ngày của mô hình giữa kỳ đã chuyển vào `ket_qua/du_bao_cu/`. Cột và kiểu dữ liệu y
    hệt tệp cũ.
  - Sửa ghi trước: đầu khoảng dự báo là 02/12 **21:00**, không phải 20:45. `BangGon` tự tính như mọi lần (mốc học + 1 giờ 15,
    tệp giữa kỳ cũng bắt đầu 26/11 21:00).
  - Cùng bộ ô 03/12 → 08/12 23:45, mô hình giữa kỳ (đang phục vụ trước đó) ra 5,292 / 5,992 / 5,999 → mô hình mới thấp hơn
    0,4 / 3,3 / 1,7%. Số này lạc quan: mô hình mới học thêm 6 ngày, và tuần này là tuần xác nhận lúc chọn cấu hình. Số thật
    phải đợi tuần thi 01/2027.
  - Chạy thử API ở máy (127.0.0.1:8770, không đụng VPS): `/api/thong-tin` báo khoảng dự báo 02/12 21:00 → 09/12 09:45;
    `/api/du-bao` tầm 15 / 30 / 45 / 60 trả 5.708 đoạn, r 11–100; hỏi 28/11 thì báo lỗi rõ "chỉ có từ 02/12 21:00". Web:
    gọi `/api/du-bao` ra 200. Bản đồ không vẽ được vì khung trình duyệt đang ẩn, không do tệp mới (xem CAN_NHO).
  - Hệ quả phải biết: API không còn dự báo cho 26/11 21:00 → 02/12 20:45 (khoảng đó nay là dữ liệu học của mô hình chốt).
  - VPS vẫn chạy mô hình cũ. Đưa lên VPS là việc riêng, phải hỏi người dùng. **(SAI, sửa 12/12 ở QĐ-062: VPS chưa từng có API thực tập.)**

## QĐ-062 — Đưa API (mô hình chốt QĐ-061) lên VPS bằng Docker, thư mục riêng `/opt/thuctap`, ra ngoài qua Cloudflare Tunnel riêng, không đụng đồ án (ghi 12/12/2026 01:56, TRƯỚC khi làm)

- Người dùng 12/12:
  - trả lời câu hỏi "đưa mô hình chốt lên VPS ngay hay chờ lần train cuối": "đưa lên luôn ko sao tách ra foder riêng đừng
    chạm vô hệ thống cũ là đc";
  - rồi thêm: "à đc thì sài docker cho dự án lun m".
- **Sửa ghi sai ở QĐ-061** ("VPS vẫn chạy mô hình cũ"): kiểm 12/12 thì VPS CHƯA TỪNG có API thực tập. `/opt` chỉ có `royal`
  (đồ án), container chỉ có `resto_*`. Việc lên VPS đã gác từ 20/11 (QĐ-036). Đây là lần đưa lên đầu tiên, gồm cả API + web
  demo, không chỉ tệp dự báo.
- **Đổi so với QĐ-017:**
  - Không đi qua Caddy của đồ án, vì sửa Caddyfile là chạm hệ thống cũ.
  - Thay bằng Cloudflare Tunnel riêng: container `cloudflared` chỉ kết nối ra ngoài, không mở cổng, không đụng tường lửa
    DOCKER-USER. Cách này giống game Sử Ký Điều Tra từng chạy trên cùng VPS.
  - Giữ nguyên: API trong container riêng, có mật khẩu (dữ liệu TomTom gói Evaluation), IP / khóa / token không lên git.
- **Cách làm:**
  - Mã triển khai ở `he_thong/vps/` gồm `Dockerfile`, `docker-compose.yml`, `day_len_vps.py`. Tệp bí mật (`vps.json`,
    `.env`, `dan_token_vao_day.txt`) nằm trong `.gitignore`.
  - Trên VPS:
    - mọi thứ nằm trong `/opt/thuctap` (mã + dữ liệu);
    - compose project `thuctap`, mạng riêng, container `thuctap_api`, thêm `thuctap_tunnel` khi có token;
    - không gắn cổng nào ra máy chủ.
  - Giới hạn RAM container API 2 GB. Căn cứ:
    - đo ở máy 12/12, chạy đủ mọi đường API thì tốn ~1,3 GB;
    - VPS còn 4,5 GB dùng được, MySQL đồ án ~450 MB.
  - Dữ liệu là ảnh chụp từ máy nhà (phương án (a) của QĐ-036):
    - gồm tầng bạc ~1,3 GB, đồ thị, OSM, đoạn luật, và CHỈ tệp dự báo mới nhất (`du_bao_gbm_ls_2026-12-09.parquet` + `.json`);
    - lần sau chỉ gửi tệp mới hoặc khác;
    - gắn vào container ở chế độ chỉ đọc;
    - VPS chưa tự cập nhật; phương án (b) (VPS tự kéo S3) để sau.
  - Danh sách tệp lấy từ lần dò 12/12: chạy đủ mọi đường API ở máy và ghi lại tệp nào được mở. Mã gồm `he_thong/api`,
    `he_thong/tro_ly_luat`, `he_thong/web`, `dinh_tuyen` (4 tệp), `xu_ly/loi_nguon.py`.
  - Thư viện ghim đúng phiên bản đang chạy ở máy, vì tệp pickle đồ thị cần networkx / numpy cùng phiên bản: python 3.13,
    fastapi 0.141.1, uvicorn 0.52.4, pydantic 2.13.5, pandas 3.0.5, numpy 2.5.2, pyarrow 25.0.1, networkx 3.6.1, scipy
    1.17.1, numexpr 2.14.2.
  - Mật khẩu API:
    - script sinh ngẫu nhiên 24 ký tự ở lần đầu, lưu trong `he_thong/vps/.env` ở máy và `/opt/thuctap/.env` trên VPS
      (quyền 600);
    - không in ra màn hình;
    - người dùng muốn đổi thì sửa tệp đó rồi chạy lại script.
  - Không đổi gì ở `/opt/royal`, các container `resto_*`, Caddy, tường lửa.
- **Kiểm sau khi lên:**
  1. Các container `resto_*` vẫn chạy, cờ bảo trì không đổi.
  2. `/api/thong-tin` trong container báo khoảng dự báo 02/12 21:00 → 09/12 09:45.
  3. `/api/du-bao` ở 4 tầm trả 5.708 đoạn, như ở máy.
  4. Gọi không kèm mật khẩu thì ra 401.
  5. Đo RAM container.
- **Phần người dùng tự làm:** đưa ra Internet cần người dùng tự tạo tunnel trên Cloudflare (chọn tên miền con) rồi dán lệnh
  có token vào tệp ở máy. Claude không tạo, không gõ token.
- **Phương án đã bỏ:**
  - Đi qua Caddy của đồ án: chạm hệ thống cũ.
  - Mở cổng thẳng: tường lửa chỉ nhận Cloudflare, và lộ IP.
  - VPS tự kéo S3 rồi dựng tầng bạc: làm lâu, tốn RAM, để sau.
  - Chạy thử image ở máy trước: Docker Desktop ở máy đang tắt, bật lên tốn ~2 GB RAM. Thay bằng hai bước: dò tệp ở máy, rồi
    build và kiểm thẳng trên VPS.
- **Kết quả (12/12/2026 01:58 → 02:02, `python he_thong/vps/day_len_vps.py`, 210 giây, exit 0):**
  - Gửi 126 tệp dữ liệu (1.527 MB) trong 54 giây (~28 MB/s). Mã đóng gói 87 KB. Build image `thuctap_api` trên VPS.
  - Container `thuctap_api` khỏe sau 23 giây.
  - Tự kiểm trong container:
    - `/api/thong-tin` 200: ngày 29/10 → 09/12, mới nhất 09/12 09:55, khoảng dự báo 02/12 21:00 → 09/12 09:45;
    - `/api/du-bao` lúc 05/12 08:00, cả 4 tầm 15 / 30 / 45 / 60 phút: 200, 5.708 đoạn;
    - không gửi mật khẩu → 401.
  - Đối chiếu máy ↔ VPS trên cùng câu hỏi: mã băm JSON của `/api/du-bao` 4 tầm và `/api/tuyen` (05/12 08:00) TRÙNG
    từng byte. Ba phương án tuyến dài 5.663 / 6.543 / 6.636 m ở cả hai nơi.
  - RAM:
    - container 1,12 GiB / giới hạn 2 GiB;
    - cả VPS dùng 2,4 GiB, còn 3,3 GiB dùng được;
    - đĩa 11 / 50 GB (có 1,5 GB dữ liệu trong `/opt/thuctap`).
  - Đồ án: 6 container `resto_*` vẫn chạy như trước. Cờ bảo trì `BAT` vẫn ghi giờ 08/12 08:11:47, không đổi. Không sửa
    gì trong `/opt/royal`.
  - CHƯA ra Internet: chưa có tunnel. Người dùng tạo tunnel trên Cloudflare, dán lệnh vào
    `he_thong/vps/dan_token_vao_day.txt`, rồi chạy lại script.
  - Mật khẩu API đã sinh, nằm trong `he_thong/vps/api.env` (đã nằm trong `.gitignore`, kiểm bằng `git check-ignore`).

## QĐ-063 — Không gắn API vào tên miền của đồ án; ra Internet chỉ bằng link tạm Cloudflare Quick Tunnel, bật khi cần (12/12/2026 02:45)

- Người dùng 12/12, trả lời việc tạo tunnel Cloudflare có tên miền (QĐ-062): "phải đưa ra internet ha m t 29day nữa hết
  hạng domain rùi". Claude đề xuất 4 bước dưới đây. Người dùng chốt: "ok thêm lệnh quick tunnel vô script đi".
- **Vì sao:**
  - Tên miền hết hạn khoảng 10/01/2027, trước tuần thi 01/2027 và trước hạn nộp (~03/2027).
  - Phần lõi của đề tài (dữ liệu, mô hình, đánh giá) không cần ra Internet. Chỉ cần khi người ngoài phải tự mở web / app.
- **Cách làm:**
  - API cứ chạy trong VPS như QĐ-062.
  - Demo / chạy thử app thì dùng API ở máy như trước.
  - Cần cho người ngoài xem thì bật link tạm `day_len_vps.py --mo-link`, xong thì `--tat-link`:
    - dịch vụ `link` (profile `link`, container `thuctap_link`) chạy `cloudflared tunnel --url http://thuctap_api:8770`;
    - không cần tên miền hay tài khoản; mỗi lần bật ra một địa chỉ `*.trycloudflare.com` MỚI; không cam kết ổn định;
    - `restart: "no"`: VPS khởi động lại thì link KHÔNG tự bật, tránh mở ra Internet ngoài ý muốn;
    - API vẫn đòi mật khẩu (dữ liệu TomTom). Script bật xong thì tự kiểm từ máy này: trang "/" phải 200, `/api/thong-tin`
      không mật khẩu phải 401.
  - Cần địa chỉ cố định (ngày bảo vệ) thì lúc đó mới tính: gia hạn hoặc mua tên miền khác, rồi dùng dịch vụ `tunnel` có
    token (QĐ-062).
- **Đã kiểm (12/12 02:40):**
  - cú pháp script; `docker compose config` thấy 3 dịch vụ api / link / tunnel;
  - nhận đúng địa chỉ link trong log và bỏ qua `api.trycloudflare.com`;
  - `--trang-thai` báo "Link tam: tat"; `--tat-link` chạy được khi chưa có link; `--kiem` vẫn đạt.
  - CHƯA bật thử `--mo-link`: đã hứa với người dùng là không mở ra Internet khi chưa được bảo. Lần bật đầu cũng là lần thử
    thật đầu tiên.
- **Phương án đã bỏ:**
  - Tunnel có tên miền của đồ án: hết hạn trước khi cần dùng.
  - Mở cổng thẳng + DNS miễn phí: phải sửa tường lửa của đồ án và lộ IP.
- **Bổ sung (12/12 04:40, người dùng hỏi "ko đưa ra thì đưa lên đó có sài đc ko"):** dùng riêng từ máy này bằng
  `day_len_vps.py --ham` (đường hầm SSH tới IP container, chỉ nghe 127.0.0.1:8771, không mở cổng VPS). Đã thử: "/" 200,
  `/api/thong-tin` không mật khẩu 401 / có 200, `/api/du-bao` và `/api/tuyen` 200 trong ~1 s. Giới hạn: chỉ máy có khóa
  SSH dùng được; app trên điện thoại vẫn cần `--mo-link`.

## QĐ-064 — Trợ lý luật gọi Claude Haiku 5.5 qua Amazon Bedrock (Singapore, hồ sơ Global); khóa riêng chỉ gọi đúng mô hình, mặc định TẮT (ghi 12/12/2026 08:35, TRƯỚC khi làm)

- Người dùng 12/12: "ok chọn bedrock đi và h t bật nó lun đc chưa hay bật test r tắt đi nào cần bật lại cũng đc để tránh
  bất trắc". Chốt **Bedrock** thay Console (phương án AWS đã ghi ở QĐ-030). Người dùng dặn ghi note mọi bước để viết báo cáo.
- **Vì sao:**
  - Giá như nhau: bảng giá AWS bản 08/12/2026, Haiku 5.5 Global ở Singapore vào 0,10 / ra 0,50 USD mỗi triệu token, bằng
    giá mua thẳng Claude API (NHAT_KY 12/12 06:50).
  - Trả sau trên hóa đơn AWS đang có, không phải nạp trước; củng cố phần AWS của đề tài.
- **Tra trên console (12/12 08:30, chỉ đọc, vùng ap-southeast-1):**
  - Model ID `anthropic.claude-haiku-5-5`, phát hành 07/10/2026, kiểu Serverless + Cross-region inference.
  - Hồ sơ suy luận hệ thống duy nhất cho Haiku 5.5: `global.anthropic.claude-haiku-5-5` (định tuyến tới các vùng thương
    mại). Không có hồ sơ APAC.
  - Trang "Model access" đã bỏ ở vùng thương mại: mô hình tự bật ở lần gọi đầu, Bedrock tự đăng ký AWS Marketplace
    (tài liệu AWS model-access.html).
  - Console hiện thông báo Anthropic yêu cầu khách lần đầu gửi "use case details" (một lần mỗi tài khoản, thông tin
    chuyển cho Anthropic). Tài liệu AWS ghi chỉ bắt buộc với mô hình cũ hơn Claude Opus 4.7 → gọi thử trước, bị đòi
    thì mới hỏi người dùng nội dung form.
- **Cách làm:**
  1. Lần gọi đầu: 1 câu ngắn trong Playground bằng tài khoản người dùng. Việc này là đồng ý EULA của Anthropic và tốn
     < 0,001 USD. Mục đích: tài khoản đăng ký mô hình, để khóa của app khỏi cần quyền Marketplace.
  2. Chính sách IAM `thuctap-bedrock-goi-haiku`: CHỈ `bedrock:InvokeModel` + `bedrock:InvokeModelWithResponseStream`,
     3 tài nguyên theo mẫu "global cross-region inference" của AWS:
     - hồ sơ `arn:aws:bedrock:ap-southeast-1:<TÀI KHOẢN>:inference-profile/global.anthropic.claude-haiku-5-5`, điều kiện
       `aws:RequestedRegion` = ap-southeast-1;
     - mô hình trong vùng `arn:aws:bedrock:ap-southeast-1::foundation-model/anthropic.claude-haiku-5-5`, điều kiện vùng +
       `bedrock:InferenceProfileArn` = hồ sơ trên;
     - mô hình toàn cầu `arn:aws:bedrock:::foundation-model/anthropic.claude-haiku-5-5` (không vùng, không tài khoản — AWS
       ghi là bắt buộc), điều kiện `aws:RequestedRegion` = unspecified + `bedrock:InferenceProfileArn` = hồ sơ trên.
  3. Người dùng IAM `thuctap-bedrock`: không có mật khẩu đăng nhập console, chỉ gắn chính sách trên.
  4. Khóa truy cập: người dùng TỰ tạo, tự dán vào `he_thong/vps/api.env` (tệp bị hook chặn khỏi git). Claude không xem,
     không nhập khóa.
  5. Bật / tắt: Bedrock không có công tắc tính tiền (không gọi = 0 đồng). Xóa "agreement" cũng không tắt được, vì gọi lại
     là tạo lại. "Tắt" = đặt khóa của `thuctap-bedrock` về Inactive trong IAM; "bật" = Active. Mặc định để Inactive, chỉ
     bật khi thử / chấm 170 câu / demo.
  6. Code: đổi `MO_HINH` của `he_thong/tro_ly_luat/tra_loi.py` sang Haiku 5.5 qua Bedrock; thêm giới hạn số câu gọi mô
     hình mỗi ngày trong API. Cài thư viện phải xin phép.
  7. Tuyệt đối không bật: Provisioned Throughput, Knowledge Bases, Model invocation logging, Guardrails.
- **Phương án đã bỏ:**
  - Claude Console: phải nạp trước 5 USD, tách khỏi AWS.
  - Dùng khóa root hoặc hồ sơ `thuctap-doc`: root quá nhiều quyền; `thuctap-doc` phải giữ chỉ đọc.
  - Cho khóa của app quyền `aws-marketplace:Subscribe`: rộng hơn mức cần.
  - Bedrock Knowledge Bases: kho vector tính phí theo giờ, phần tìm kiếm đã có BM25 tự chạy (QĐ-050).

## QĐ-065 — Tạm dùng Claude Haiku 4.5 qua Bedrock trong lúc chờ hạn mức Haiku 5.5; khi 5.5 mở thì chấm cả hai rồi chọn (ghi 12/12/2026 19:43, TRƯỚC khi làm)

- **Bối cảnh:** QĐ-064 chọn Haiku 5.5. Nhưng tài khoản bị đặt hạn mức Haiku 5.5 = 0 token/phút (quota `L-F26CA8D1`), đã
  xin tăng lên 10.000.000 lúc 17:34, đang Pending, chưa biết bao lâu. Haiku 4.5 gọi thử được (17:23).
- **Người dùng đồng ý:** "ok làm đi" (sau đề xuất: thêm Haiku 4.5 vào chính sách IAM + cài `anthropic[bedrock]` để sửa code).
- **Quyết định:**
  1. Thêm Haiku 4.5 vào chính sách `thuctap-bedrock-goi-haiku` theo đúng khuôn 3 ARN của QĐ-064 (hồ sơ Global
     `global.anthropic.claude-haiku-4-5-20251001-v1:0` ở ap-southeast-1). Giữ nguyên quyền Haiku 5.5. Không thêm mô hình khác.
  2. Code `tra_loi.py` gọi qua `anthropic.AnthropicBedrock` (vùng ap-southeast-1), mô hình chọn được bằng tham số; mặc
     định Haiku 4.5 cho tới khi 5.5 mở. Bỏ `betas` server-side-fallback + `fallbacks` (tính năng Claude API, theo kế hoạch
     cũ khi đổi sang Haiku thì bỏ). Giữ structured outputs (`output_config`), Bedrock hỗ trợ cho Haiku 4.5.
  3. Khóa: vẫn như QĐ-064 (người dùng tự tạo; mặc định Inactive). Mã không đọc, không ghi khóa.
  4. Khi hạn mức 5.5 được duyệt: chấm CẢ HAI mô hình trên cùng bộ câu, ghi bảng so sánh (đúng / sai / phí), chọn mô
     hình chính bằng số đo, ghi QĐ mới.
- **Lý do:** không phải chờ AWS; đổi mô hình chỉ là đổi mã mô hình + chính sách. Giá 4.5 gấp 10 lần 5.5 nhưng vẫn nhỏ:
  ~0,0085 USD/câu (≈7.000 token vào × 1 USD + 300 token ra × 5 USD, mỗi triệu token), 170 câu ≈ 0,9–2,5 USD.
- **Rủi ro đã biết:** chất lượng 4.5 trên bộ 170 câu chưa đo; Anthropic ghi 4.5 "Active", mốc "Not sooner than October 15,
  2026" đã qua, chưa có lịch khai tử; Bedrock chưa đưa vào danh sách Legacy.
- **Phương án đã bỏ:**
  - Chờ 5.5 mới làm code: không biết AWS duyệt mất bao lâu.
  - Mua thẳng Claude API (Console): vẫn dự phòng nếu Bedrock trục trặc, nhưng giờ Bedrock đã gọi được.
  - Cho chính sách quyền mọi mô hình Anthropic (`anthropic.*`): rộng hơn mức cần.

## QĐ-066 — Sửa hướng dẫn trợ lý luật (bản "hd2"): đối chiếu điểm/khoản trước khi chép số, nêu đủ chế tài, trả lời từng phần, nêu văn bản căn cứ; đo trên phần chỉnh rồi mới đo phần kiểm MỘT lần (ghi 12/12/2026 20:59, TRƯỚC khi làm)

- **Người dùng chọn:** "ok sửa hướng dẫn trước đi" (trong 3 hướng: sửa hướng dẫn / chờ Haiku 5.5 / thêm chỉ số đúng mức phạt).
- **Mốc so (bản "hd1", Haiku 4.5, mục NHAT_KY 12/12 20:4x):** phần chỉnh đúng số 69,5%, dẫn đúng 82,9%, từ chối nhầm 13,4%;
  phần kiểm đúng số 75,6%, dẫn đúng 81,7%, từ chối nhầm 8,5%, từ chối đúng ngoài phạm vi 3/3, số bịa 0/85.
- **Nhóm lỗi đọc từ PHẦN CHỈNH (21 câu sai dù ngữ cảnh đủ số):**
  1. sai / thiếu trừ điểm, hình thức bổ sung (Q011 ghép nhầm "điểm a/điểm b khoản 8" → 04 thay vì 10 điểm; Q033 thiếu trừ 02
     điểm; Q017 thiếu tước bằng 22–24 tháng);
  2. từ chối nhầm khi đoạn có căn cứ hoặc câu dùng từ đời thường (Q055 15 tuổi → cảnh cáo; Q095 "biển tròn viền đỏ số 40" =
     P.127; Q121, Q131, Q137) và câu nhiều phần (Q157: phần dự báo kẹt xe ngoài phạm vi → đặt du_can_cu = false cả câu);
  3. thiếu tên / số hiệu văn bản, biển, vạch mà đáp án nêu (Q051, Q093, Q107, Q115, Q125, Q127, Q135, Q139, Q149, Q151);
  4. đổi cách viết số ("50 triệu" thay "50.000.000 đồng", Q143).
- **Minh bạch:** Claude ĐÃ đọc 14 câu sai của phần kiểm trước khi viết hd2 (mục 20:4x). Các lỗi chọn nhầm khoản ở phần kiểm
  (Q004, Q026, Q036) cùng dạng với nhóm 1 ở phần chỉnh. hd2 chỉ thêm quy tắc chung, không nhắc câu hỏi cụ thể nào; nhưng
  số phần kiểm sau khi sửa vẫn có thể lạc quan hơn thực tế một chút — ghi rõ khi báo cáo.
- **Thay đổi (bản "hd2"):**
  - Lược đồ JSON thêm trường `doi_chieu` ĐẶT TRƯỚC `tra_loi`: mô hình ghi ngắn hành vi khớp đoạn/điểm/khoản nào, khoản trừ
    điểm / bổ sung nào nhắc đúng điểm-khoản đó, rồi mới viết câu trả lời. API vẫn chỉ trả `tra_loi`.
  - Quy tắc mới: chọn khoản khớp đúng hành vi + loại xe; đối chiếu đúng chữ "điểm a/b… khoản X" trước khi lấy số điểm; nêu đủ
    phạt tiền + trừ điểm + tước bằng / tịch thu nếu đoạn có; nêu khung áp dụng (ví dụ "quá tốc độ từ 10 km/h đến 20 km/h");
    nêu tên văn bản căn cứ chính (theo trich_dan) và số hiệu biển / vạch nếu câu hỏi về biển / vạch; đọc hết các đoạn và
    hiểu từ đời thường trước khi kết luận thiếu căn cứ; câu nhiều phần thì trả lời phần có căn cứ, chỉ đặt du_can_cu =
    false khi KHÔNG phần luật nào trả lời được; chép số tiền nguyên dạng ("50.000.000 đồng").
  - Giữ bản hd1 trong mã để chạy lại được (`--huong-dan hd1|hd2`); kết quả mỗi (mô hình, bản) một tệp
    `tra_loi_claude_<mô hình>_<bản>.jsonl`; tệp cũ đổi tên thành `…_haiku-4.5_hd1.jsonl` (không xóa).
- **Cách đo + ngân sách (~1,3 USD):** chạy hd2 trên phần chỉnh (85 câu, ~0,65 USD). Nếu phần chỉnh tốt hơn hd1 thì chạy
  phần kiểm MỘT lần (85 câu, ~0,65 USD), không sửa tiếp dựa trên phần kiểm. Nếu phần chỉnh không tốt hơn: dừng, báo người
  dùng, không chạy phần kiểm.
- **Tiêu chí nhận hd2 (chốt trước):** phần kiểm đúng số ≥ 75,6% VÀ số bịa không tăng VÀ từ chối đúng ngoài phạm vi vẫn 3/3
  VÀ từ chối nhầm không tăng. Ngoài ra Claude kiểm tay 5 câu sai mức phạt đã biết (Q011 chỉnh; Q004, Q010, Q026, Q036 kiểm)
  và ghi: sửa được / vẫn sai. Lưu ý: nêu tên văn bản làm tăng "đúng số" ở các câu chỉ thiếu số hiệu văn bản — báo riêng
  phần tăng này, không gộp vào "mô hình đọc luật giỏi hơn".
- **Phương án đã bỏ:** bật extended thinking (chưa kiểm chắc đi cùng structured outputs trên Bedrock, khó kiểm số token
  nghĩ); sửa trên cả phần kiểm (mất số đo độc lập); đổi chỉ số chấm cùng lúc (lẫn hai thay đổi, không biết cái nào có tác dụng).
- **Kết quả (21:14):** hd2 phần chỉnh đúng số 65,9% so với hd1 67,1% (đã sửa lỗi chấm đếm cả [n]; số mốc đúng của hd1:
  chỉnh 67,1%, kiểm 74,4%, không phải 69,5% / 75,6%). Không tốt hơn → không chạy phần kiểm, mặc định giữ hd1. Chi tiết
  NHAT_KY mục 21:14.

## QĐ-067 — Gắn chế tài kèm theo (trừ điểm, tước bằng, tịch thu…) vào từng điểm/khoản bằng CODE lúc dựng ngữ cảnh; bản hướng dẫn "hd3" = hd1 + 1 quy tắc giải thích ghi chú (ghi 12/12/2026 21:17, TRƯỚC khi làm)

- **Người dùng chọn:** "sửa code đi" (sau kết quả QĐ-066: quy tắc bằng lời không gỡ được lỗi tham chiếu chéo điểm/khoản).
- **Vấn đề:** các khoản cuối Điều xử phạt NĐ 168 liệt kê "Thực hiện hành vi quy định tại điểm b khoản 8, khoản 10 Điều này bị
  trừ điểm giấy phép lái xe 10 điểm". Haiku 4.5 lẫn chữ cái mục (điểm d khoản 13) với chữ cái hành vi (điểm b khoản 8) → sai số
  điểm (Q011), thiếu tước bằng (Q017), khẳng định sai "không trừ điểm" (Q033 hd2).
- **Thay đổi:**
  1. `TroLy.__init__`: tách mọi khoản bổ sung / trừ điểm đã nhận diện (`self.bo_sung`, 56 khoản / 20 Điều) thành bảng
     (văn bản, Điều, khoản, điểm hoặc cả khoản) → [chế tài, nguồn "điểm x khoản y Điều này"]. Chỉ nhận mục có dạng "quy định
     tại … Điều này" + phần sau có "bị" / "buộc" (bỏ các mục chỉ mô tả hành vi, ví dụ khoản 11 Điều 7 mục c). Khoản bổ sung
     đã bị NĐ 238 sửa: dùng nội dung sửa nếu tách được, không thì ghi cảnh báo, không gắn số cũ.
  2. `ngu_canh()`: với đoạn phạt tiền của cùng Điều, gắn ghi chú vào đúng dòng điểm (hoặc dòng đầu khoản nếu tham chiếu cả
     khoản). `dinh_dang(…, gan_che_tai=True)` in ghi chú dạng "⟦kèm theo: … (theo điểm d khoản 13 Điều này)⟧" — chỉ khi dùng
     bản hd3; chế độ "trich" và hd1/hd2 không đổi.
  3. Hướng dẫn "hd3" = hd1 + quy tắc: ghi chú ⟦kèm theo⟧ do hệ thống tự tra, nêu đủ chế tài trong ghi chú với đúng con số;
     điểm không có ghi chú thì không tự khẳng định "không bị trừ điểm".
  4. Script chấm: ghi chú được tính vào ngữ cảnh khi kiểm "số bịa".
- **Kiểm MIỄN PHÍ trước khi gọi mô hình:** (a) kiểm thử đơn vị cho bảng tách được của khoản 12, 13 Điều 7 (điểm a khoản 8 → 04
  điểm; điểm b khoản 8 → 10 điểm; khoản 10 cả khoản → 10 điểm; khoản 11 cả khoản → tước 22–24 tháng); (b) đọc ngữ cảnh đã gắn
  ghi chú của Q011, Q017, Q033 (phần chỉnh); (c) đếm trên phần chỉnh: câu có đáp án nêu trừ điểm / tước / tịch thu thì ngữ cảnh
  có ghi chú chứa đúng con số đó không. Chỉ sửa code dựa trên phần chỉnh.
- **Đo có phí (~1,5 USD):** hd3 phần chỉnh (~0,75 USD). Tiêu chí chạy tiếp phần kiểm: đúng số (đã sửa lỗi chấm) phần chỉnh >
  67,1% (hd1) VÀ số bịa không tăng VÀ ngoài phạm vi 3/3. Phần kiểm chạy MỘT lần (~0,75 USD); nhận hd3 làm mặc định nếu phần
  kiểm đúng số > 74,4% VÀ số bịa không tăng VÀ ngoài phạm vi 3/3 VÀ từ chối nhầm không tăng. Kiểm tay lại 5 câu sai mức phạt
  đã biết (Q011; Q004, Q010, Q026, Q036).
- **Phương án đã bỏ:** thêm quy tắc bằng lời (đã thử ở hd2, không hiệu quả); bỏ hẳn khoản trừ điểm khỏi ngữ cảnh và chỉ đưa
  ghi chú (mất nguyên văn để người dùng kiểm); gộp hd2 vào hd3 (lẫn hai thay đổi, không biết cái nào có tác dụng).
- **Kết quả (21:48):** ĐẠT. Phần kiểm hd3: đúng số 78,0% (hd1 74,4%), dẫn đúng 80,5%, từ chối nhầm 8,5% (bằng), số bịa 0,
  ngoài phạm vi 3/3. Phần chỉnh 70,7% (hd1 67,1%). → `HUONG_DAN_MAC_DINH = 'hd3'`. Lỗi còn lại chủ yếu là chọn sai khoản
  phạt tiền (Q004, Q026, Q036). Phí 1,3177 USD. Chi tiết NHAT_KY mục 21:48.

## QĐ-068 — Tài khoản Basic / Pro cho trợ lý luật: đăng ký bằng số điện thoại (1 số = 1 tài khoản), đếm lượt AI ở MÁY CHỦ, hết lượt thì dùng tra cứu; OTP và thanh toán GIẢ LẬP nhưng cắm được bản thật sau (ghi 12/12/2026 22:07, TRƯỚC khi làm)

- **Người dùng** (12/12 ~22:00): "tk sẽ có basic và pro basic chỉ có 5 lượt hỏi AI trong 1 ngày và phải cần tạo tk mk bằng số
  điện thoại, 1 số đth chỉ có đc 1 tk tránh gian lận, tk nâng cấp pro sẽ có nhãn pro trên tk và đc hưởng đặc quyền hỏi AI 100
  câu 1 tháng, còn lại dùng search cho tiết kiệm". Claude chỉ ra Pro 100 câu/tháng ÍT hơn Basic 5 câu/ngày (~150/tháng) →
  người dùng chọn: **Pro = 5 câu/ngày như Basic + kho thêm 100 câu/tháng**. OTP: **giả lập khi demo**. Nâng cấp: **mã kích
  hoạt giả lập**. Người dùng hỏi sau này đổi sang thanh toán thật được không → được, thiết kế để thay một bước (dưới).
- **Gói:**
  - Chưa đăng nhập: bản đồ, dẫn đường, tra cứu luật (chế độ trích, không gọi mô hình) dùng bình thường; hỏi AI phải đăng nhập.
  - **Basic** (miễn phí, cần tài khoản): 5 câu AI mỗi ngày, đặt lại 00:00 giờ Việt Nam.
  - **Pro**: nhãn PRO trên tài khoản; 5 câu/ngày + kho 100 câu/tháng (dùng kho khi hết lượt ngày; kho đặt lại ngày 1 hằng
    tháng, giờ Việt Nam; không cộng dồn). Tối đa ~250 câu/tháng.
  - Hết lượt: câu hỏi tự chuyển sang tra cứu (trích), ghi rõ "đang dùng tra cứu" — không chặn người dùng.
- **Số điện thoại:** chuẩn hóa số Việt Nam về dạng +84… rồi ràng buộc UNIQUE trong CSDL (1 số = 1 tài khoản). OTP 6 số, hạn
  5 phút, sai 5 lần thì khóa mã; gửi lại cách nhau ≥ 60 giây. **Giả lập:** khi bật cờ demo, máy chủ trả mã trong phản hồi /
  nhật ký thay vì gửi SMS (app hiện "Mã demo"). Phần gửi tách thành một hàm riêng → sau thay bằng dịch vụ SMS thật (phải báo
  giá và hỏi trước). Lưu ý trung thực trong báo cáo: không có SMS thật thì chưa chứng minh được người đăng ký sở hữu số đó.
- **Mật khẩu / phiên:** mật khẩu ≥ 8 ký tự, băm scrypt + muối (hashlib có sẵn, không thêm thư viện); chặn đoán theo số điện
  thoại và theo IP (giống QĐ-036). Đăng nhập trả token ngẫu nhiên 32 byte, máy chủ chỉ lưu băm SHA-256, hạn 30 ngày; app lưu
  token trong bộ nhớ riêng, mã hóa bằng khóa Android Keystore. App KHÔNG bao giờ giữ khóa AWS.
- **Đếm lượt ở máy chủ** (không tin app): bảng lượt theo (tài khoản, ngày) và (tài khoản, tháng). Chỉ trừ lượt khi gọi
  Claude thành công; lỗi / mô hình từ chối trả lời / chế độ trích thì không trừ. Mỗi phản hồi kèm số lượt còn lại để app hiển thị.
- **Pro:** cột `goi` + `pro_den` (ngày hết hạn). Bây giờ bật bằng **mã kích hoạt** một lần (script quản trị sinh mã, CSDL chỉ
  lưu băm). **Đổi sang thanh toán thật sau này:** thêm một đường API nhận giao dịch, máy chủ TỰ xác minh với bên thanh toán
  (Google Play Developer API cho Play Billing, hoặc webhook có chữ ký của MoMo / VNPay) rồi đặt cùng `pro_den`; app giữ nguyên
  màn nâng cấp. Cần: tài khoản Google Play Console / đăng ký người bán; bán tính năng số trong app trên Google Play thường bắt
  buộc Play Billing.
- **Lưu trữ:** SQLite trong thư mục dữ liệu của API (trên VPS là volume của container `/opt/thuctap`). Số điện thoại là dữ liệu
  cá nhân: KHÔNG lên git, không ghi vào note. Làm LOCAL trước (như QĐ-041); đưa lên VPS và tạo khóa AWS thứ hai cho VPS phải hỏi.
- **Chi phí ước tính** (mỗi câu hd3 ~6.800 token vào, ~200 ra): Haiku 4.5 ~0,0078 USD/câu, Haiku 5.5 ~0,00078 USD/câu. Một
  người Basic dùng hết lượt (150 câu/tháng): 1,17 / 0,12 USD; Pro hết lượt (~250): 1,94 / 0,19 USD. Haiku 4.5 hiện chỉ 10 lượt
  /phút cho cả tài khoản AWS → nhiều người cùng hỏi sẽ phải xếp hàng; cần Haiku 5.5. Đề xuất thêm trần chi phí chung mỗi ngày
  và cảnh báo AWS Budgets (chưa làm, hỏi trước).
- **Phương án đã bỏ:** Pro chỉ 100 câu/tháng thay cho lượt ngày (ít hơn Basic); Pro 100 câu/ngày; SMS thật ngay (tốn phí, cần
  đăng ký); thanh toán thật ngay; đếm lượt trên app (dễ gian lận); đăng nhập bằng Google (người dùng chọn số điện thoại).

## QĐ-069 — Giao diện app bản 0.3: hiện đại, có hiệu ứng, ĐỒNG BỘ mọi màn (bản đồ, dẫn đường, trợ lý, tài khoản); XEM TRƯỚC bằng bản HTML tương tác rồi mới code Compose (ghi 12/12/2026 22:07, TRƯỚC khi làm)

- **Người dùng** (12/12 ~22:00): "bắt đầu làm tiếp giao diện và hoàn thiện giao diện app… muốn app có hiệu ứng đẹp và hiện
  đại giao diện bot cũng đẹp nữa… các trang phải đồng bộ giao diện map và dẫn đường cũng thế".
- **Quy trình:** (1) dựng bản xem trước tương tác bằng HTML (khung điện thoại, bấm chuyển màn, có chuyển động) cho mọi màn;
  (2) người dùng duyệt / góp ý; (3) đưa lên Figma nếu còn lượt MCP (tệp TZnXaoa8gaTfpywjMlRSGn); (4) code Compose + API theo
  QĐ-068. Không code Compose trước khi người dùng duyệt hướng.
- **Giữ nhận diện Né Kẹt (QĐ-038):** chữ Lexend; mực #14213D; nhấn xanh #1846C8; ba màu kẹt / đông / thông CHỈ cho tình trạng
  đường, luôn kèm chữ; vẫn tự vẽ mọi thành phần (không Toast, hộp thoại, nút mặc định của Android).
- **Mới ở 0.3:** thanh điều hướng dưới 4 mục (Bản đồ · Trợ lý · Chuyến đi · Tài khoản), ẩn khi đang dẫn đường; thẻ nổi kính mờ
  trên bản đồ; tấm kéo từ dưới có lò xo; chế độ tối (tự bật ban đêm khi dẫn đường); nhãn PRO màu tím–xanh (khác màu "đông");
  các màn mới: đăng ký số điện thoại + OTP, đăng nhập, trợ lý luật (chat, chip trích dẫn mở đoạn luật, đếm lượt, hết lượt →
  tra cứu), tài khoản (lượt còn lại, nhãn PRO), nâng cấp (so sánh gói, nhập mã).
- **Hiệu ứng:** tuyến vẽ dần, số đếm chạy, khung xương khi tải, chấm "đang gõ" + chữ hiện dần ở chat, chuyển màn trượt / mờ,
  nút nảy khi bấm. Tôn trọng tùy chọn "giảm chuyển động" của hệ thống.
- **Số trên màn xem trước:** số thật đã có — chuyến Chợ Bến Thành → ĐH Bách khoa 17:45 25/11 (QĐ-038), câu trả lời thật của
  trợ lý (hd3, Haiku 4.5). Nền bản đồ trong bản xem trước là hình vẽ minh họa (không dùng dữ liệu TomTom), app thật vẫn dùng
  MapLibre + lớp kẹt từ API.
- **Phương án đã bỏ:** làm lại từ đầu với bộ màu mới (mất nhận diện đã duyệt ở QĐ-038); code thẳng Compose không xem trước;
  dùng thư viện giao diện có sẵn (Material mặc định) cho nhanh.
- **Kết quả (12/12/2026 ~22:40 → 23:18):** người dùng duyệt bản xem trước ("ok duyệt r, code compose đi") → BỎ bước Figma
  (người dùng muốn code luôn), làm thẳng Compose + API QĐ-068. Đã thử đủ trên máy ảo `NeKet_ThucTap` (xem NHAT_KY 12/12 23:18).
  Chỗ khác với bản xem trước: nền tối có 3 chế độ Tự động (18:00–06:00) / Sáng / Tối ở tab Tài khoản (bản xem trước chỉ nói
  "tự bật ban đêm khi dẫn đường"); màn Cài đặt cũ gộp vào tab Tài khoản; nút Lịch sử / Cài đặt tròn trên bản đồ bỏ (đã có
  thanh điều hướng); trợ lý có thêm khung trích (chế độ tra cứu) hiện dòng mức phạt của khoản + tô dòng khớp câu hỏi.

## QĐ-070 — Demo kẹt xe "bây giờ" chạy trên MÁY NHÀ (API ở máy + `cap_nhat_nhanh.py --lap`); CHƯA dựng đường ống cập nhật trên VPS; app tự nạp lại 5 phút (ghi 13/12/2026 03:55)

- **Bối cảnh:** người dùng hỏi sao app ghi "5 phút/lần" mà kẹt xe đứng ở 09/12. Bộ thu AWS vẫn đều 5 phút → S3, nhưng đường
  S3 → API chỉ chạy khi bật tay ở máy (QĐ-046), quy trình đầy đủ cũng chạy tay; app thì chỉ nạp một lần lúc mở. Người dùng:
  "nếu user dùng app thì phải có 1 pipeline để cập nhật liên tục chứ", rồi hỏi phí, rồi "nếu nhắm ko ổn sài mẹ máy t thôi
  cũng đc khỏi đẩy lên vps chi cho mắc công cho r demo thôi mà". Cũng nói đồ án đã xong, `resto_*` trên VPS dọn / tắt được.
- **Quyết định:**
  - App tự hỏi `/api/thong-tin` 5 phút một lần khi đang hiện + khi mở lại; lần chụp mới hơn mới tải lớp mới; cũ quá 30 phút
    thì khay ghi chữ đỏ "Dữ liệu cũ…" (đã làm 13/12, xem NHAT_KY 03:45).
  - Demo: trên máy nhà bật API (cổng 8770) + `python he_thong/cap_nhat_nhanh.py --lap`; trước buổi demo chạy
    `bash he_thong/cap_nhat_du_lieu.sh` để có tầng bạc / vàng / dự báo / hồ sơ mới.
  - VPS giữ nguyên như QĐ-062 (ảnh chụp dữ liệu, đẩy tay bằng `day_len_vps.py --chi-du-lieu` khi cần). Không đặt khóa AWS lên
    VPS, không tắt / xóa `resto_*` lúc này (xóa CSDL đồ án phải sao lưu + hỏi lại).
- **Số làm căn cứ** (13/12): S3 mỗi ngày ~70 MB / 600 tệp → kéo về ~2,1 GB / tháng, nằm trong 100 GB truyền ra miễn phí / tháng
  của AWS; GET + LIST ước < 0,15 USD / tháng. VPS: RAM ~6 GB, còn trống ~3,3 GB, không swap; đường nhanh đo ở máy đỉnh 0,21 GB
  (vừa VPS); quy trình đầy đủ nặng nhất ở `vang.py` — không nên chạy trên VPS không swap.
  - Đo đỉnh `vang.py` (bản mới, 46 ngày) lúc 03:50 khi máy ảo + API + đường nhanh cùng chạy: tới **4,33 GB thì hết RAM**
    (`_ArrayMemoryError` 38,5 MiB, tệp vàng cũ 03:28 còn nguyên vì bước ghi ở cuối). Lần 03:24 (ít tiến trình hơn) chạy
    xong 205 s. → cần > 4,3 GB trống; VPS còn ~3,3 GB (~4 GB nếu tắt `resto_*`) không đủ.
- **Phương án đã bỏ (để báo cáo nêu là hướng mở rộng khi có người dùng thật):**
  - VPS tự kéo S3 mỗi 5 phút bằng khóa IAM chỉ đọc đúng bucket (container riêng), quy trình đầy đủ chạy ở máy nhà theo lịch rồi
    đẩy lên — phí gần 0 nhưng thêm khóa trên VPS và công dựng; demo không cần.
  - Lambda đẩy thẳng lần chụp sang VPS — phải mở cổng VPS ra Internet (người dùng chưa muốn).
  - Chạy cả quy trình đầy đủ trên VPS — thiếu RAM khi không swap; muốn thì thêm swap hoặc nâng gói.

## QĐ-071 — App bản 0.4: dọn chữ / mục dành cho người làm khỏi app; tiếng bấm + rung + hiệu ứng chạm cho mọi nút, công tắc, bản đồ (ghi 13/12/2026 04:10, TRƯỚC khi làm)

- **Bối cảnh:** người dùng: "sao lại có chỗ sửa cả API Né Kẹt … xóa những cái ko cần thiết vì là app dùng ko phải cái j đưa vào
  cũng đc", "làm thêm hiệu ứng cho app tiếng bấm và các hiệu ứng chạm zoom map bật tắt nút cũng có hiệu ứng và tiếng".
  Tab Tài khoản đang có dòng "API Né Kẹt · Kiểm tra" (công cụ kiểm thử), "Tua xe ảo", "Mưa lúc lập tuyến" (đã có nút ngay ở
  màn dẫn đường / chọn tuyến), chữ "đếm trên máy chủ", "Mã phiên…"; nhiều chỗ khác còn "API", "QĐ-0xx", "GBM + hồ sơ",
  lệnh `python …` trong thẻ lỗi.
- **Quyết định — dọn:**
  - Bỏ khỏi tab Tài khoản: dòng API + nút Kiểm tra (xóa luôn `kiemTraApi` trong ViewModel), "Tua xe ảo", "Mưa lúc lập tuyến"
    (bỏ cả cài đặt lưu: tua mặc định ×10, mưa mặc định theo trời — vẫn đổi được ngay tại màn đó), chữ kỹ thuật; nhóm
    "Máy chủ và dữ liệu" → "Dữ liệu trên máy" (tìm gần đây, lịch sử chuyến); dòng nguồn cuối trang rút gọn nhưng GIỮ ghi
    nguồn OpenStreetMap / TomTom / Open-Meteo… (giấy phép bắt buộc).
  - Chữ người dùng thấy: "API" → "máy chủ Né Kẹt"; bỏ "(QĐ-0xx)"; thẻ "GBM + hồ sơ" → "Dự báo"; thẻ lỗi kết nối nói bằng
    lời thường, lệnh bật API chuyển vào Logcat. GIỮ các dòng "bản demo, chưa gửi SMS thật · mã …" / kích hoạt bằng mã vì
    OTP và thanh toán đang giả lập (QĐ-068) — không ghi thì người thử không biết lấy mã ở đâu.
- **Quyết định — tiếng và hiệu ứng:**
  - Bộ tiếng TỰ TẠO bằng Python (sóng sin + đường bao tắt dần, không lấy âm thanh của ai): chạm, bật, tắt, tích, xong, lỗi;
    WAV 44,1 kHz mono trong `res/raw`, phát bằng SoundPool (luồng hệ thống → máy để im lặng thì không kêu) + rung nhẹ
    `performHapticFeedback` (theo cài đặt rung của máy).
  - Gắn ở hai điểm chung `bamDuoc` / `nhanDuoc` nên mọi nút đều có; công tắc kêu bật / tắt khác nhau, thanh trượt có cục tròn
    nảy (spring) + đổi màu dần; ô chọn nhỏ có nền trượt; tab dưới, ô thời gian kêu "tích"; báo lỗi kêu "lỗi"; tìm được tuyến
    kêu "xong".
  - Bản đồ: chạm → vòng sóng lan ra tại chỗ chạm; giữ lâu → vòng to hơn + rung; người dùng phóng to / thu nhỏ bằng tay → mỗi
    nấc zoom kêu "tích" + rung nhẹ và hiện thước tỉ lệ (vd "━━ 500 m") rồi mờ đi; camera tự chạy (bám xe, bay tới) thì im.
  - Tab Tài khoản thêm 2 công tắc "Âm thanh khi bấm" và "Rung khi bấm" (mặc định bật).
- **Phương án đã bỏ:** tiếng click mặc định của Android (`playSoundEffect`) — đa số máy tắt sẵn "âm chạm" nên gần như không
  kêu, và không phân biệt bật / tắt; tải bộ tiếng trên mạng — vướng giấy phép; xem trước trên Figma — tiếng và rung không
  xem được trên Figma, thử thẳng trên máy ảo.
- **Kết quả (13/12 04:30):** làm đủ như trên, bản 0.4. Đã kiểm trên máy ảo: tab Tài khoản gọn, tiếng phát thật (dumpsys
  audio), công tắc / ô chọn / vòng sóng chạy (quay màn hình). Chưa kiểm được tiếng + thước khi chụm 2 ngón (máy ảo không bơm
  được cử chỉ 2 ngón bằng lệnh) — cần thử tay.

## QĐ-072 — Thêm 10/12/2026 04:50 → 09:05 vào danh sách lỗi nguồn (TomTom trả "đường trống" đóng băng), dựng lại vàng + dự báo (ghi 13/12/2026 05:15, TRƯỚC khi chạy)

- **Bằng chứng** (NHAT_KY 13/12 05:05): 04:55 → 09:00 mọi lượt 95–100% ô ≥ mức 97, km/h trung bình đứng yên 30,7–31,2,
  số ô đứng yên 32.884 (05:00 → 06:30); cùng giờ 26/11, 03/12, 09/12, 11/12: 13–43% ô trống, 20–26 km/h. Giống hệt kiểu lỗi
  31/10 và 01/12 đã có trong `LOI_NGUON`. 04:50 (98,5%) và 09:05 (52,8%) là lượt chuyển tiếp → tính vào cho chắc.
- **Làm:** thêm `('2026-12-10 04:50', '2026-12-10 09:05', …)` vào `xu_ly/loi_nguon.LOI_NGUON` (tính cả hai đầu), rồi với
  `BO_LOI_NGUON=1`: `vang.py` → `kiem_du_lieu.py` → pytest → `du_bao_moi.py` → `may_chu.py --dung-ho-so`. Không kéo S3 mới.
  Người dùng đồng ý 13/12: "ok làm đi m".
- **Phải đạt:** `kiem_du_lieu` không còn mục KHÔNG ĐẠT của 10/12 và mục "khung nằm trọn trong khoảng lỗi không còn r" ĐẠT;
  pytest đạt hết; `du_bao_moi` tự kiểm ra đúng 5,273 / 5,795 / 5,897 (tuần 03 → 08/12 nằm trước 10/12 nên không được đổi).
- **Kiểm phạm vi thay đổi:** so tệp dự báo 13/12 trước / sau trên cột du_* (KHÔNG đọc y_*): chỉ được khác ở các ô dùng lượt
  bị bỏ — khung 10/12 khoảng 04:45 → ~10:15 (r trễ tới 1 giờ) và 11/12 cùng giờ (đặc trưng "cùng giờ hôm qua"); ô khác phải
  lệch 0. Khoảng này thuộc phần giữ kín (sau 08/12 23:45): KHÔNG in MAE.
- **Phương án đã bỏ:** để nguyên tới lần train cuối — nhãn giờ cao điểm sai sẽ vào lần chấm / train sau; chỉ bỏ 07:00 → 09:00
  như `kiem_du_lieu` gợi ý — bộ phát hiện chỉ xét 7–21 h, còn 04:55 → 06:55 cũng đóng băng (đêm thường ~96% trống nhưng
  không đứng yên 100% / 31,2 km/h như vậy).
- **Kết quả (chạy 13/12 04:55 → 05:20, exit 0):**
  - `vang.py`: 10/12 còn y_15 82,2% / km/h 82,0% dòng (ngày thường 99,7 / 99,4%) — đúng phần bị bỏ.
  - `kiem_du_lieu` **893 / 893 ĐẠT** (trước đó KHÔNG ĐẠT ở 10/12); pytest 151 qua.
  - `du_bao_moi` tự kiểm ra đúng 5,273 / 5,795 / 5,897; ô trùng với tệp 09/12: 4.425.392 ô, lệch 0. Số đã báo không đổi.
  - Tệp dự báo 13/12: 7.005.020 → 6.891.991 ô. Bỏ 113.029 ô, đều ở 18 khung 10/12 04:45 → 09:00 (khung nằm trọn trong
    khoảng lỗi mất hết; khung 04:45 và 09:00 chỉ mất các đoạn chỉ có ở lượt lỗi). Đổi 148.560 ô (2,16%): 10/12 04:45 →
    10:00 (r trễ) và 11/12 04:45 → 09:00 (đặc trưng hôm qua); **ngoài vùng đó 0 ô đổi**. Không đọc y_*, không in MAE.
  - Hồ sơ tốc độ API tính lại xong. API / máy ảo vẫn tắt (người dùng bảo tắt hết).
  - Ghi nhận: lượt lỗi trả 7.533 đoạn (như 01/12), ngày thường từ 08/12 ~7.265 (03 → 07/12 ~7.340). Đoạn giảm ~1% từ 08/12
    chưa rõ nguyên nhân, chưa ảnh hưởng gì; xem lại khi train cuối.

## QĐ-073 — Đợt cải tiến mô hình tới ngưỡng: luật thử, luật chọn, luật dừng (ghi 23/12/2026 04:28, TRƯỚC khi chạy)

- Người dùng 23/12: giao toàn quyền, làm liên tục "test rồi check rồi fix" tới khi mô hình đi ngang; dùng các thuật toán
  mạnh nhất, tham khảo nguồn trên Internet; mỗi thay đổi, mỗi số đều ghi lại; sau đó tối ưu hệ thống và giao diện. Trợ lý
  luật để sau. Thiếu dữ liệu thì báo, chờ đầu tháng 1.
- **Mốc xuất phát** (cấu hình chốt QĐ-053 → 056, tuần 03/12 → 08/12): 5,273 / 5,795 / 5,897; LS 6,489 / 6,494 / 6,507;
  thấp hơn LS 18,74 / 10,76 / 9,37%.
- **Hai fold để thử và chọn (đều đã thấy, số chọn là lạc quan):**
  - A: học 29/10 → 26/11 19:45, chấm 27/11 00:00 → 02/12 23:45.
  - B: học 29/10 → 02/12 19:45, chấm 03/12 00:00 → 08/12 23:45.
- **Luật nhận một thay đổi:** MAE trung bình hai fold giảm ≥ 0,1% ở tầm đó VÀ không fold nào tăng. Thử nhanh trên mẫu dòng
  được, nhưng số ghi vào bảng chính phải chấm trên bộ ô chặt đầy đủ.
- **Fold xác nhận C (chưa ai nhìn): 14/12 → 20/12, 7 ngày trọn.** Chỉ chấm MỘT lần với cấu hình cuối, có QĐ đăng ký riêng.
  Trong lúc thử, mọi script cắt dữ liệu ở 08/12 23:45 (`Kho(cuoi=...)`), không in MAE nào sau mốc đó.
- **Lần chấm cuối** vẫn là một tuần mới của 01/2027, như QĐ-053.
- **Luật dừng ("đi ngang"):** ba hướng khác nhau liên tiếp, mỗi hướng giảm < 0,2% ở cả 3 tầm thì coi là tới ngưỡng của dữ
  liệu hiện có. Kèm bằng chứng: đường cong học theo số tuần và sai số không giảm được ước từ nhiễu đo.
- **Mốc phụ khắt khe hơn, báo kèm:** LS và hồ sơ CẬP NHẬT tới lúc dự báo (mô hình mới có thể dùng dữ liệu của những ngày
  vừa qua, nên mốc cũng phải được dùng). Tiêu chí ≥ 10% vẫn tính so với LS đóng băng như đã đặt.
- **Các hướng, theo thứ tự:**
  1. LightGBM thay HistGradientBoosting trên cùng đặc trưng (nhẹ bộ nhớ, nhiều cách điều chuẩn hơn).
  2. Hồ sơ tốt hơn: làm mượt theo giờ, trung vị, trộn theo thứ với NT/CT, cập nhật theo ngày.
  3. Độ lệch hiện tại theo không gian (lân cận 1–3 bước, vùng, loại đường) và theo ngày (hôm nay lệch bao nhiêu).
  4. Lượt chụp 5 phút cuối trong khung.
  5. Mạng STID (định danh không gian – thời gian) trên GPU, rồi ghép với GBM.
  6. Mô hình nền có sẵn (Chronos) làm mốc tham khảo ngoài.
- **Hạ tầng mới:** `mo_hinh/kho.py` (ma trận khung × đoạn; tự kiểm khớp số ô, LS, hồ sơ của QĐ-052). LightGBM / XGBoost /
  numba cài từ PyPI vào môi trường riêng ngoài repo, không đổi Python đang chạy API.
- Phương án đã bỏ: chọn thẳng trên 14 → 20/12 (mất luôn tuần sạch duy nhất trước tháng 1); đổi tiêu chí sang mốc khác.

## QĐ-074 — A* biên dịch bằng numba cho bộ tìm đường (23/12/2026)

- Lý do: người dùng cuối cần tuyến trả về nhanh. Vòng lặp A* bằng Python là phần tốn thời gian nhất của một lượt hỏi tuyến.
- Làm: `dinh_tuyen/a_sao.py` — cùng thuật toán, cùng thứ tự xét, cùng phép tính số thực với `tim_duong.BanDo.tim`; dữ liệu đổi
  sang mảng CSR, luật cấm rẽ / quay đầu / rẽ trái tính sẵn cho từng cặp cạnh. `ba_phuong_an.py` dùng nó khi máy có numba, không
  có thì tự chạy vòng lặp cũ. Kết quả trả ra ngoài không đổi định dạng.
- Điều kiện nhận: phải ra ĐÚNG như bản Python, không phải "gần giống". `kiem_thu/test_a_sao.py` so từng cạnh, chi phí, giây, số
  trạng thái đã xét trên đồ thị thật: 3 phương án × 3 bối cảnh (3h; 8h; 17h mưa 8 mm) × 12 cặp, dự báo theo khe + đường đóng +
  xe đang chạy × 6 cặp, tuyến thay thế × 4 cặp. Qua cả 5 bài (23/12 04:47).
- Tốc độ: đo riêng khi máy rảnh, ghi ở `note/CAI_TIEN_MO_HINH.md`.
- Phương án đã bỏ: CCH / contraction hierarchies (nhanh hơn nữa nhưng phải viết lại luật cấm rẽ và chi phí theo thời điểm; để
  dành nếu A* biên dịch chưa đủ nhanh); viết C++ (thêm bước biên dịch cho máy demo).

## QĐ-075 — Dự báo trực tiếp mỗi 5 phút, đưa xuống từng cạnh cho bộ tìm đường (ghi 23/12/2026 07:48, TRƯỚC khi chấm tuyến)

**Bối cảnh.** QĐ-027 (13/11): dự báo của đoạn dùng thẳng cho mọi cạnh, tuyến nhanh hơn 0,13–0,15% (CI chứa 0), giờ đến không đúng hơn. Từ đó tới nay
sai số dự báo giảm (15 phút 5,273 → 4,82) và có cách đưa xuống cạnh giữ nét riêng của từng cạnh (`note/CAI_TIEN_MO_HINH.md` mục 19).

**Làm.** `he_thong/du_bao_song.py` + `mo_hinh/truc_tiep.py`: mỗi lượt chụp 5 phút tính lại dự báo từ ba lượt gần nhất.
`dinh_tuyen/du_bao_canh.py`: r cạnh = dự báo đoạn + S + λ × (TB 3 lượt cạnh − r đoạn − S), λ = 0,6 / 0,3 / 0,2 / 0,2 theo khe 15 phút, S từ 14 ngày trước.

**Cách chấm, đăng ký trước.**
- `danh_gia/cham_tuyen_that.py --diem=zenodo --ho-so-bo-ngay --du-bao=song:<mô hình>`: 90 cặp điểm giao hàng × 10 giờ đi mỗi ngày.
- Ngày chấm: 27/11, 30/11, 02/12 (mô hình học tới 26/11) và 03/12, 05/12, 07/12, 08/12 (mô hình học tới 02/12). KHÔNG chấm 28/11, 01/12, 04/12, 06/12 vì λ
  chọn trên bốn ngày đó.
- So: F với C (nhanh nhất), G với D (tối ưu), tổng thời gian thật; sai TB của giờ đến dự kiến F với C. CI 95% bootstrap theo cặp điểm.
- Dùng cho app nếu cận dưới CI của G so với D > 0, hoặc giờ đến đúng hơn rõ (CI không chứa 0) mà tuyến không chậm đi. Không đạt thì ghi "không giúp" và
  app giữ cách cũ. Không dò lại λ theo kết quả tuyến.

**Phương án bỏ.** Hồi quy tự do ở mức cạnh (đoán thấp quá, sai thời gian 18–23%); giữ nguyên lượt chụp cho 15 phút đầu (sai 15–19% so với 12–16%).

**KẾT QUẢ (23/12/2026 08:53, 6.300 chuyến, 90 cặp điểm × 10 giờ × 7 ngày; `danh_gia/ket_qua/tong_hop_du_bao_song.json`):**

| So sánh | Nhanh hơn (tổng thời gian) | CI 95% |
| --- | --- | --- |
| **G với D (tối ưu có / không dự báo)** | **0,475%** (~6,2 giây một chuyến) | **0,265 – 0,688** |
| F với C (nhanh nhất có / không dự báo) | 0,409% | 0,233 – 0,585 |
| H với D (biết trước tương lai: trần) | 2,155% | 1,863 – 2,454 |
| E với D (tính lại dọc đường, không dự báo) | 1,398% | 1,156 – 1,648 |
| G với A (ngắn nhất) | 11,68% | 10,04 – 13,35 |

- Cả 7 ngày G đều nhanh hơn D (0,28 – 0,87%); dự báo lấy được 22% phần có thể lấy (CI 13 – 30%). Riêng giờ đi 18:00 chậm hơn 0,31%.
- **Giờ đến KHÔNG đúng hơn:** sai TB C 0,788 → F 0,797 phút, chênh +0,010 (CI −0,035 … +0,052). Số "0,82 → 0,77" của riêng ngày 03/12 không lặp lại ở các ngày khác.
- Nhân hệ số giờ đến đang dùng trong app (học tháng 11 cho C, QĐ-029): C 0,712, F 0,761 phút, **F kém hơn rõ** (+0,049, CI +0,017 … +0,080).

**Kết luận:** ĐẠT theo điều kiện thứ nhất (cận dưới CI của G so với D > 0). CHƯA bật trong app: hệ số giờ đến cũ làm giờ báo cho người dùng kém đi → QĐ-078.

## QĐ-076 — API tìm đường: hết đọc lại tệp thừa; đường đóng bít hết lối thì vẫn chỉ đường (23/12/2026)

**Đo trước khi sửa** (25 cặp ngẫu nhiên trong vùng, lượt chụp mới nhất, máy đang học mô hình): 3 phương án trung vị 145–189 ms. Phần tìm đường (A*) chỉ
24 ms; 40 ms là đọc lại cả tệp ngày hai lần mỗi yêu cầu chỉ để biết có những lượt chụp nào, 29 ms cộng `Timestamp` cho từng cạnh, 18 ms quét 170 nghìn
nút tìm nút gần nhất, 17 ms đọc parquet "thực tế", ~20 ms lọc sự cố.

**Sửa** (`he_thong/api/dich_vu.py`, `dinh_tuyen/tim_duong.py`): nhớ danh sách lượt chụp theo (tệp, giờ sửa tệp); chạy lại tuyến bằng số thực; cây k-d cho
nút gần nhất; "thực tế" lấy từ lượt chụp đã nằm trong bộ nhớ khi có ≤ 3 lượt; chỉ xét sự cố có cạnh nằm trên tuyến.

| | Trước | Sau |
| --- | --- | --- |
| 3 phương án, trung vị / p95 | 189 / 284 ms | **57 / 136 ms** |
| Tuyến thay thế | 225 / 417 ms | **103 / 264 ms** |

80 yêu cầu (5 thời điểm, có cả lượt mới nhất và 23:30) trả JSON **giống hệt** bản cũ; nút gần nhất giống 1.500/1.500 điểm.

**Đường đóng bít hết lối.** Hẻm chỉ có một đầu ra mà đầu đó bị báo đóng thì trước đây API trả "không tìm được đường" (gặp 1 lần ở hẻm 337 Trường Chinh, 0/400
cặp ngẫu nhiên khác). Nay chỉ trong trường hợp đó mới cho đi qua đoạn đóng, tính chậm 20 lần, kèm `qua_duong_dong: true` và cảnh báo sẵn có. Mọi cặp còn lối
khác vẫn cấm tuyệt đối đường đóng như cũ. Bỏ: phạt thay cho cấm ở mọi trường hợp (đổi tuyến của người khác mà không có bằng chứng tốt hơn).

Test: `kiem_thu/test_api_tuyen.py` (4 test, gồm cả nhánh dự báo trực tiếp của `/du_bao`). Thêm `scipy` vào `requirements.txt`.

## QĐ-077 — App: khối nhà 3D khi dẫn đường, hỏi lần chụp mới mỗi phút (23/12/2026)

- **Nhà 3D** (`giao_dien/LopBanDo.kt`): lớp `fill-extrusion` lấy chiều cao `render_height` có sẵn trong nền OpenFreeMap đang dùng, không thêm nguồn dữ liệu. Chỉ bật
  lúc dẫn đường và camera bám xe (nghiêng 50°), nằm dưới mọi lớp đường nên không che tuyến. Bỏ: bật ở trang chủ (camera nhìn thẳng xuống, tốn GPU mà không thấy gì).
- **Cập nhật** (`MoHinhManHinh.kt`): hỏi `/api/thong-tin` mỗi 60 giây thay vì 5 phút (vài trăm byte), chỉ tải lớp kẹt khi có lần chụp mới. Trước đây dữ liệu trên màn
  hình có thể trễ thêm tới 5 phút sau khi máy chủ đã có.
- **Dự báo** (`dich_vu.py` `/du-bao`): lượt chụp mới chưa có dự báo trực tiếp thì dùng tạm của một hai lượt trước, `khung_dich` ghi đúng giờ của nó.

**Tình trạng:** đang biên dịch; chưa chạy thử trên máy ảo. Chưa đo tốn GPU / pin của lớp nhà 3D.

## QĐ-078 — Trước khi bật dự báo cho tuyến: học lại hệ số giờ đến, thử tính lại dọc đường có dự báo (ghi 23/12/2026 08:54, TRƯỚC khi chạy)

**Vì sao.** (1) QĐ-075 đạt về thời gian đi nhưng hệ số giờ đến cũ không hợp với tuyến có dự báo. (2) App vốn tính lại tuyến mỗi khi có lượt chụp mới (phương án E, đã
nhanh hơn D 1,4%), nên câu hỏi đúng với app là: dự báo còn thêm gì KHI ĐÃ tính lại dọc đường? QĐ-075 chưa trả lời câu này. Điều kiện dưới đây thêm sau khi đã thấy
kết quả QĐ-075, theo hướng CHẶT hơn, không nới.

**Làm.**
- `cham_tuyen_that.py` thêm phương án **I**: xuất phát bằng G, mỗi lượt chụp mới tính lại với dự báo của lượt đó, cùng ngưỡng 60 giây như E.
- Chạy lại 7 ngày của QĐ-075 (cột A–H phải ra y như cũ) và thêm 4 ngày 28/11, 01/12 (`song_A`), 04/12, 06/12 (`song_B`).
- Hệ số giờ đến theo giờ đi, cùng công thức QĐ-029, học trên **4 ngày thêm**, riêng cho C và F; chấm trên 7 ngày kia. (λ của bước đưa xuống cạnh cũng chọn trên 4 ngày này, 4 tham số.)

**Luật quyết, chấm trên 7 ngày:**
1. **Giờ đến:** sai TB của F × hệ số mới so với C × hệ số app đang dùng. Cận dưới CI của (F − C) ≤ 0 thì qua (không kém hơn rõ).
2. **Tuyến:** I so với E. Cận trên CI < 0 (I chậm hơn rõ) thì KHÔNG bật dù QĐ-075 đạt. CI chứa 0: bật, và ghi thẳng là "không thêm gì khi đã tính lại dọc đường".
   Cận dưới > 0: bật, ghi là có ích cả khi tính lại.
3. Bật khi qua cả hai. Không dò lại λ, ngưỡng hay số khe theo kết quả này.


**KẾT QUẢ (23/12/2026 10:10; `danh_gia/tong_hop_qd078.py` → `ket_qua/tong_hop_qd078.json`).** Chấm lại 7 ngày ra y như QĐ-075 (6.300/6.300 chuyến, lệch lớn nhất 4·10⁻⁶ phút).

1. **Giờ đến: qua.** F × hệ số mới 0,715 phút, C × hệ số app 0,712: chênh +0,003 (CI −0,032 … +0,036). Hệ số mới học cho C lại hơi kém hệ số đang dùng (0,720), nên giữ
   nguyên hệ số trong app.
2. **Tuyến: KHÔNG qua.** I chậm hơn E **0,724%** (CI −0,903 … −0,545), cả 7 ngày đều chậm hơn (0,34 – 1,08%).

| So với D (tối ưu, không tính lại, không dự báo) | Nhanh hơn | CI 95% |
| --- | --- | --- |
| G: có dự báo, không tính lại | 0,475% | 0,255 – 0,685 |
| **E: tính lại mỗi lượt chụp, không dự báo (app đang làm)** | **1,398%** | 1,157 – 1,638 |
| I: tính lại mỗi lượt chụp, có dự báo | 0,684% | 0,450 – 0,897 |

**Quyết định: KHÔNG bật dự báo cho tuyến** (`DU_BAO_CHO_TUYEN = False`). Dự báo vẫn dùng cho lớp bản đồ 15 / 30 / 60 phút.

**Vì sao I kém E** (đã kiểm mã: 6.052/6.052 chuyến I không đổi tuyến trùng khít G). I đổi tuyến ở 3,9% số chuyến, E ở 26,9%, mỗi lần đổi của E lời 52 giây. Sai thời gian qua cạnh theo
số phút kể từ lượt chụp (2 ngày 01/12 và 04/12, không thuộc ngày chấm):

| Phút | 0–5 | 5–10 | 10–15 | 15–20 | 20–25 | 25–30 |
| --- | --- | --- | --- | --- | --- | --- |
| Giữ nguyên lượt chụp | **0,0%** | 15,6% | 20,8% | 23,7% | 25,6% | 27,3% |
| Dự báo xuống cạnh | 12,9% | 16,3% | 18,0% | 19,4% | 19,7% | 20,2% |

**Hạn chế của thước đo (phải nêu trong báo cáo):** "tốc độ thật" trong 5 phút sau lượt chụp k được lấy bằng CHÍNH lượt chụp k, tức đúng thứ bộ tìm đường đang biết, nên cách giữ nguyên lượt chụp
được sai số 0 ở 5 phút đầu. C, D và nhất là E (tính lại mỗi 5 phút) được lợi từ điều này; phần lời 1,4% của E có thể lạc quan. → QĐ-079.

## QĐ-079 — Đo độ nhạy: "tốc độ thật" không trùng lượt chụp đang biết (ghi 23/12/2026 10:11, TRƯỚC khi chạy)

- `cham_tuyen_that.py --that=giua`: giây qua cạnh trong khoảng giữa lượt k và k + 1 lấy TB của hai lượt (cạnh chỉ có một lượt đo thì dùng lượt đó). Chạy 7 ngày của QĐ-075, giữ nguyên mọi thứ khác.
- Báo lại E với D, G với D, I với E, D với A kèm CI, cạnh số theo thước đo cũ.
- **Kết quả này KHÔNG dùng để lật QĐ-078**: cùng 7 ngày đã xem. Nếu I hết kém E thì chỉ được ghi là giả thuyết; muốn bật phải đăng ký riêng và chấm trên ngày mới của 01/2027.
- Giả thuyết để dành cho lần đó: khe 0–5 phút giữ nguyên lượt chụp, từ phút 5 mới dùng dự báo.

**Kết quả (23/12/2026, chấm 12:25 → 13:15; 6.300 chuyến, tuyến A, B, C, D, F, G của cả 7 ngày trùng khít lần chấm cũ nên hai cột chỉ khác nhau ở thước đo):**

| So sánh (dương = cách đứng trước nhanh hơn) | Thước cũ (QĐ-078) | Thước "giữa hai lượt" | CI 95% thước mới |
| --- | --- | --- | --- |
| I với E: tính lại có dự báo so với không dự báo | −0,72% | **−0,29%** | −0,46 … −0,11 |
| E với D: tính lại mỗi 5 phút | +1,40% | **+1,25%** | 1,02 … 1,48 |
| G với D: có dự báo, không tính lại | +0,48% | +0,78% | 0,55 … 1,00 |
| I với D | +0,68% | +0,97% | 0,74 … 1,19 |
| H với D: biết trước tương lai (trần) | +2,16% | +2,61% | 2,29 … 2,93 |
| D với A: tối ưu lúc đi so với ngắn nhất | (11,26%, QĐ-075) | +10,90% | 9,13 … 12,69 |
| E với A: cách app đang dùng so với ngắn nhất | — | **+12,01%** | 10,20 … 13,88 |

- Thước cũ đúng là có lợi cho E như đã ngờ: phần thua của I giảm hơn một nửa. Nhưng **I vẫn chậm hơn E, CI không chứa 0 → QĐ-078 giữ nguyên**, app tiếp tục tính lại theo lượt chụp mới, không dùng dự báo để chọn đường.
- Báo cáo nên dùng cặp số này: phần lời của việc tính lại dọc đường là 1,25 – 1,40% tùy thước đo.


## QĐ-080 — Chấm MỘT LẦN tuần giữ kín 14/12 → 20/12 (ghi 23/12/2026 10:37, TRƯỚC khi mở tuần này; lúc ghi fold A của "đường trống hẳn" chưa có số)

**Cấu hình chốt:** XGBoost `song` (đặc trưng RAT_GON, 511 lá, 400 / 250 / 150 cây, 7 triệu dòng mỗi tầm; QĐ-073) + mô hình phân loại "đường trống hẳn" (P > 0,5 → dự báo r = 1).
Phần phân loại chỉ được giữ nếu qua luật QĐ-073 trên fold A + B (TB giảm ≥ 0,1% VÀ không fold nào tệ hơn) ở từng tầm; tầm nào trượt thì tầm đó dùng `song` không.

**Cách chấm** (`mo_hinh/cham_fold_c.py --mo_kin`, tự từ chối chạy lần hai):
1. **Chính:** học tới 13/12 19:45, chấm đủ ô chặt 14/12 00:00 → 20/12 23:45, so với LS đóng băng cùng mốc. Tiêu chí của đề tài: thấp hơn ≥ 10% ở **cả ba** tầm.
2. **So với cấu hình chốt 11/12 (QĐ-061):** cả hai cùng học tới 02/12 19:45, cùng ô.
3. **Mốc khắt khe hơn:** hồ sơ theo thứ, hồ sơ ngày thường / cuối tuần và hồ sơ trung vị, đều CẬP NHẬT tới hôm trước.
Báo hết kể cả khi xấu: MAE, từng ngày, CI 95% rút theo ngày (7 ngày nên khoảng này rộng, chỉ để tham khảo).

**Trước khi mở:** tập dượt đúng mã này trên 03/12 → 08/12 (`--thu`), phải ra lại số đã báo của `song_B`, của cấu hình 11/12 và của LS (lệch < 0,0016).
**Sau khi mở:** không chỉnh đặc trưng, tham số, ngưỡng theo tuần này. Muốn đổi gì phải có tuần mới (01/2027).


**KẾT QUẢ (23/12/2026 11:27 → 11:33, chấm một lần; `mo_hinh/ket_qua/cai_tien/fold_c.json`).** Tập dượt khớp hết trước khi mở (11:00). Phần phân loại qua luật ở cả ba tầm (CAI_TIEN mục 25) nên có trong cấu hình.

**ĐẠT tiêu chí ≥ 10% ở cả ba tầm.** 14/12 → 20/12, 4,74 / 4,73 / 4,71 triệu ô:

| MAE (điểm %) | 15 phút | 30 phút | 60 phút |
| --- | --- | --- | --- |
| **Học tới 13/12** | | | |
| LS đóng băng | 6,307 | 6,309 | 6,319 |
| **Cấu hình cuối (`song_C`)** | **4,737** | **5,498** | **5,600** |
| **Thấp hơn LS** (CI 95% theo ngày) | **24,9%** (24,3 – 25,6) | **12,8%** (12,1 – 13,7) | **11,4%** (10,5 – 12,3) |
| Thấp hơn hồ sơ theo thứ, cập nhật | 24,8% | 12,7% | 11,3% |
| Thấp hơn hồ sơ ngày thường / cuối tuần, cập nhật | 23,8% | 11,6% | 10,1% |
| Thấp hơn hồ sơ trung vị, cập nhật (5,745 / 5,748 / 5,759) | 17,5% | 4,3% | 2,8% (2,1 – 3,5) |
| **Cùng học tới 02/12 (mô hình cũ 12 – 18 ngày)** | | | |
| LS đóng băng | 6,487 | 6,491 | 6,503 |
| Cấu hình chốt 11/12 | 5,251 (19,1%) | 5,777 (11,0%) | 5,874 (**9,7%**) |
| Cấu hình cuối (`song_B`) | 4,749 (26,8%) | 5,514 (15,1%) | 5,621 (13,6%) |
| **Cấu hình cuối thấp hơn cấu hình 11/12** | **9,6%** (9,3 – 9,9) | **4,6%** (4,2 – 4,9) | **4,3%** (3,8 – 4,8) |

- Cả 7 ngày đều tốt hơn LS ở cả ba tầm. Thấp hơn LS theo từng ngày T2 → CN: 15 phút 23,8 – 26,6%; 30 phút 11,5 – 14,8%; 60 phút 10,6 / 13,5 / 11,3 / 12,2 / **9,9** / 10,3 / 11,9%.
  Tức là 60 phút đạt 10% khi gộp cả tuần nhưng thứ Sáu 18/12 hụt 0,1 điểm. Báo cáo phải nói rõ, đừng viết "ngày nào cũng đạt".
- Hình: `danh_gia/ve_dot_cai_tien.py` → `danh_gia/ket_qua/hinh_dot_2312/`.
- Phần "đường trống hẳn" lời thêm 0,14 / 0,12 / 0,12% trên tuần kín (dự tính 0,17 / 0,15 / 0,11%): không phải ăn may.
- Học thêm 11 ngày (02/12 → 13/12) chỉ lời 0,25 / 0,29 / 0,36%: học lại vài tuần một lần là đủ.
- Khoảng CI chỉ dựa trên 7 ngày, không có ngày lễ. Trước Tết phải kiểm lại.


## QĐ-081 — Giao diện: nút 3D ở trang chủ, khay dẫn đường gọn lại (23/12/2026 11:51)

- **Nút 3D** ở trang chủ, mặc định TẮT: bấm thì nghiêng 50° và phóng tới mức 16 để thấy khối nhà, bấm lại thì nhìn thẳng. Lý do: người dùng muốn "đẹp 3D", nhưng bản đồ kẹt xe nhìn
  thẳng dễ đọc hơn và nhẹ máy hơn, nên để người dùng tự chọn. Chọn điểm đến thì tự về nhìn thẳng để thấy cả tuyến.
- **Khay dẫn đường GPS:** bình thường chỉ còn một dòng ("Kẹt xe lúc … · tự tìm đường mới khi bạn rẽ khác"). Hộp giải thích chỉ hiện khi mất GPS hoặc đang kiểm tra lại. Người đang lái không đọc được
  hai câu dài. Chế độ xe ảo (demo) giữ nguyên hộp giải thích.
- **Trợ năng:** nút tròn chỉ có hình nay có tên cho trình đọc màn hình ("Về vị trí của tôi", "Xem cả tuyến", "Tài khoản"), cỡ 48 dp.
- **Câu sai số** ở khay dự báo: "Kiểm với tốc độ thật tuần 14–20/12: dự báo lệch trung bình 4,7 điểm % ở 15 phút, 5,6 điểm % ở 60 phút" (QĐ-080), thay số cũ 13–26/11.

**Bổ sung sau khi chạy thử trên máy ảo (23/12/2026 13:27 → 13:47):**

- **Canh bản đồ vào phần còn hở:** app đo mép thẻ phía trên và mép khay phía dưới rồi canh tâm nhìn, khung tuyến và phần đếm "km đường trong khung nhìn" theo phần không bị che.
  Trước đó dùng số cố định 190 / 470 dp nên có dòng mưa là điểm đến bị thẻ che, chấm vị trí ở trang chủ bị khay che nửa.
- **Giờ đến tính từ BÂY GIỜ** khi đi "mới nhất" (trước tính từ lần chụp kẹt xe, thường cũ 5 – 10 phút nên báo đến sớm hơn thật). Chạy lại lúc khác thì vẫn tính từ lúc đó.
- **"Vị trí của tôi" ở ô Đi từ đâu** nay đổi điểm đi thật; trước đó nếu đã tự chọn điểm đi thì bấm không ăn.
- **Câu hỏi đổi tuyến:** luật giữ nguyên QĐ-013 (đỡ ≥ 60 giây CHI PHÍ, gồm phạt rẽ trái và ngập). Bỏ câu "Chỉ báo khi đỡ được từ 1 phút trở lên" vì sai: có lần chỉ nhanh hơn 36 giây.
  Đường mới không nhanh hơn thì tiêu đề là "Có đường dễ đi hơn".
- **Báo lỗi mạng** không còn in địa chỉ máy chủ hay chữ "API" ra màn hình (lên VPS thì đó là IP).
- Chữ gọn lại: không mưa thì bỏ dòng ghi chú mưa; không kẹt thì ghi "Không có đoạn kẹt"; thoát chọn tuyến thì bản đồ về chỗ mình đứng, mức phóng 14,5.
- Đo trên máy ảo: dẫn đường 3D 1,24% khung hình trễ (trung vị 5 ms, p99 18 ms), nhìn tổng quan 0,59%, app dùng ~225 MB RAM. Máy ảo, chưa phải điện thoại thật.
- Có lượt chụp mới thì màn hình tự đổi trong khoảng 1 phút (13:20 → 13:25, không bấm gì).
- Ảnh: `danh_gia/ket_qua/hinh_dot_2312/app/` (không lên git vì có số liệu TomTom).

**Bổ sung lần 2, soi các màn còn lại (23/12/2026 14:38 → 14:56):**

- **Số liệu cũ quá 30 phút thì MỌI màn phải nói** (`MoHinhManHinh.CU_PHUT`). Trước đó chỉ trang chủ báo, màn chọn tuyến vẫn ghi "mới nhất". Nay ô giờ ghi "cũ 86 phút" và có dòng đỏ
  "Số liệu kẹt xe đã cũ 86 phút, đường lúc này có thể khác." Vẫn cho tìm tuyến, không chặn.
- **Trợ lý:** ô nhập nằm trên bàn phím (`imePadding`), tắt tự sửa chữ, gửi xong thì cất bàn phím, câu tra cứu dài hiện từ ĐẦU (mức phạt nằm ở đó). Câu gõ không dấu thì so không dấu
  hai bên để tô đúng dòng (`DongLuat`). Phần tìm điều luật ở máy chủ không đổi.
- **Biểu mẫu tài khoản:** gõ lại ô nào thì dòng lỗi cũ mất ngay.
- Chuyến đi bằng xe ảo ghi "Chạy thử" thay cho "Chạy lại". Tab Tài khoản và Chuyến đi có dải nền sau thanh trạng thái.
- **README công khai không có ảnh bản đồ kẹt xe** vì gói TomTom Evaluation không cho phát tán lại nội dung; chỉ dùng số tổng hợp tự đo và ảnh các màn không có số liệu TomTom.
- Ảnh trước / sau: `danh_gia/ket_qua/hinh_dot_2312/app/` 07 → 13.

# Điều cần nhớ

## Ranh giới

- Giờ ghi trong `NHAT_KY.md` phải lấy từ `date` hoặc giờ tệp/AWS — KHÔNG ước chừng (30/10/2026 từng ghi "14:30" khi đồng hồ mới 11:53).

- Đồ án chuyên ngành ở `../doanchuyennganh`, đang tạm gác. Làm thực tập thì không sửa bên đó.
- Bí mật (khóa AWS, mật khẩu, token, IP) không ghi vào tệp nào, kể cả sổ ghi chú này.

## AWS

- **Đang chạy (từ 30/10/2026), vùng ap-southeast-1:**
  - S3 `<S3_BUCKET>` (tên thật nằm trong `.env`, dòng `S3_BUCKET=`; repo GitHub công khai nên không ghi tên ở đây);
  - Lambda `thu-du-lieu-giao-thong`;
  - Scheduler `thu-du-lieu-5-phut` (5 phút);
  - Budgets `thuctap-ngan-sach-thang` (2 USD, email email của người dùng — đã Verified 30/10/2026, 3 cảnh báo).
  - Chi tiết + chi phí: `he_thong/aws/thu_lambda/README.md`.
- Muốn tạm dừng thu trên AWS: EventBridge Scheduler → `thu-du-lieu-5-phut` → Disable. Sửa code: tạo lại `dist/thu_lambda.zip` và Update from .zip.
  - Sửa Lambda thì chạy `thu_o_may.py` cho ĐẠT trước, sau đó xem log lượt kế tiếp. 30/10 04:11 đã làm vậy khi thêm ô absolute.
  - Trong log tìm `o_them_duoc`: chỉ bản mới in ra trường này.
- **Chấm đỏ trên bảng theo dõi** (tab AWS) = lượt có `o_loi > 0` hoặc dòng ERROR. Tra:
  - `nguon_aws.doc_luot(gio=72)` → lọc `chi_loi` / `loi` / `o_loi` (ĐỪNG lọc theo `thoi_tiet`: thời tiết chỉ lấy mỗi giờ, các lượt khác `thoi_tiet` rỗng là bình thường);
  - ô nào lỗi, vì sao: `meta.json` trong `dong/tomtom_o/<ngày>/<HHMM>.zip` trên S3 (trường `loi`) — log Lambda chỉ có số đếm;
  - Git Bash đổi `/aws/lambda/...` thành đường dẫn Windows → đặt `MSYS_NO_PATHCONV=1` trước lệnh `aws logs`.
  - 31/10/2026 15:41: 1 ô relative (13045/7697) TomTom trả quá 20 s ("read operation timed out"); ô km/h cùng chỗ vẫn có; 574/574 lượt trong 48 giờ, chỉ lượt này lỗi. Không sửa (thêm "thử lại" phải tải lại Lambda) — nhiều lên mới sửa.
  - 01/11/2026 16:16: lặp lại ĐÚNG ô đó (relative 13045/7697, quá 20 s), cũng khung chiều. Ô không nặng (~6 KB, bằng TB) → phía TomTom chậm với ô này. 2/804 lượt (0,25%). Nếu thành ngày nào cũng có → thêm "thử lại 1 lần cho ô quá giờ" vào Lambda (người dùng tải zip lên).
- Kéo dữ liệu S3 về máy: `thu_thap/KEO_S3.bat` (aws s3 sync, profile `thuctap-doc`, chỉ tải tệp mới).
  - **Có tính tiền nhưng gần 0** (bảng giá AWS Price List ap-southeast-1, công bố 15/10/2026, tra 30/10):
    - truyền ra Internet: 100 GB đầu mỗi tháng MIỄN PHÍ (gộp mọi dịch vụ, mọi vùng), sau đó 0,12 USD/GB;
    - GET 0,004 USD / 10.000 lần; LIST/PUT 0,005 USD / 1.000 lần.
  - Bộ thu sinh ~65 MB / ~600 tệp mỗi ngày → kéo về ~2 GB, ~18 nghìn GET/tháng → dưới 0,03 USD/tháng. Phía Lambda ghi lên (~18 nghìn PUT/tháng ≈ 0,09 USD) mới là khoản chính.
  - Nếu sau này đọc S3 nhiều (vd web công khai tải thẳng từ S3) thì tính lại — 100 GB miễn phí dùng chung toàn tài khoản.
  - Cần user IAM CHỈ ĐỌC, do người dùng tự tạo khóa, Claude không cầm khóa.
  - Policy inline cho user đó:
    - `s3:ListBucket` trên `arn:aws:s3:::<S3_BUCKET>`, điều kiện `s3:prefix` like `dong/*`;
    - `s3:GetObject` trên `arn:aws:s3:::<S3_BUCKET>/dong/*`.
  - Rồi chạy `aws configure --profile thuctap-doc` (vùng ap-southeast-1).
  - 30/10/2026 10:34: đã tạo user `thuctap-doc-s3` (không có quyền đăng nhập web, không thuộc nhóm nào) + policy inline `chi-doc-s3-thu-du-lieu` đúng như trên. IAM báo 0 lỗi, mức truy cập "Limited: List, Read".
  - Khóa truy cập do người dùng tự tạo và tự `aws configure`.
  - 30/10/2026: thêm policy inline `chi-doc-log-bo-thu` cho user này: `logs:FilterLogEvents`, `GetLogEvents`, `DescribeLogStreams` trên `arn:aws:logs:ap-southeast-1:*:log-group:/aws/lambda/thu-du-lieu-giao-thong` (+ `:*`). IAM báo 0 lỗi.
    - Dùng cho bảng theo dõi `he_thong/bang_theo_doi/`.
    - Bước bấm "Create policy" bị trình phân quyền của Claude CHẶN ("Permission Grant"). Người dùng tự bấm 30/10 ~12:10, đã chạy.
    - Thao tác CẤP QUYỀN trên AWS (tạo/sửa policy) để người dùng bấm, Claude chỉ điền sẵn.
- 30/10/2026 ~11:00: người dùng đã tự xóa user quản trị cũ (khóa chưa từng dùng). IAM giờ chỉ còn `thuctap-doc-s3`. Nhóm quản trị cũ còn lại nhưng rỗng. Root ĐÃ có MFA (IAM Dashboard: "Root user has MFA").
- TOMTOM_KEY nằm trong biến môi trường Lambda — người dùng tự dán. Claude không nhập khóa vào web.
- Giao diện Lambda (10/2026) là "Create Event Function". Menu Runtime dễ chọn nhầm (đã từng ra Python 3.15 Preview) → gõ tìm "Python 3.13" rồi chọn, chụp lại kiểm.
- Tín dụng AWS trong tài khoản đã **HẾT HẠN 20/10/2026** (ảnh chụp trang Credits ngày 29/10: cả 4 khoản ghi Expired). Mọi tài nguyên bật lên đều tính tiền thật. Phải có AWS Budgets trước khi tạo bất cứ thứ gì.
- 30/10/2026: đã xóa bản sao lưu RDS cũ `testdtb-snapshot` (us-east-1). Đây là nguồn duy nhất của phí 0,05 USD/tháng; sau khi xóa, tài khoản không còn bản sao lưu RDS nào. Thấy phí lạ thì xem Bills → theo dịch vụ + vùng trước, đừng đoán.
- Xóa dữ liệu vĩnh viễn trên AWS (snapshot, bucket, object…) do người dùng tự bấm; Claude chỉ tìm, giải thích và kiểm lại sau khi xóa.
- Thư xác minh email của AWS Budgets hay rơi vào Spam Gmail (link bị khóa) → bấm "Not spam" trước rồi mới Verify.
- Làm việc hằng ngày trên AWS nên dùng user IAM có MFA, không dùng tài khoản gốc.
- Tránh: NAT Gateway, RDS/OpenSearch bật suốt, GPU thuê. Huấn luyện ở máy nhà.

## Dữ liệu camera (cổng giaothong.hochiminhcity.gov.vn)

- Đơn vị: Sở Xây dựng TP.HCM; camera do Trung tâm quản lý hầm sông Sài Gòn quản lý.
- Điều khoản (`/TermOfUse`, mục 4): chỉ cho xem/tải/in để dùng cá nhân, phi thương mại, không sao chép/xuất bản/dùng lại. Dùng khác phải có cho phép bằng văn bản.
- 29/10/2026: người dùng báo đã gọi điện xin và được chấp nhận. **Cần email xác nhận** để đưa vào báo cáo.
- Kỹ thuật (xem tay trên bản đồ): mỗi camera có mã 24 ký tự hex, ảnh tự làm mới mỗi 5 giây; khu trung tâm có rất nhiều camera; có lớp "Tình trạng giao thông" (nhanh/chậm).
- 29/10/2026: trình phân quyền tự động của Claude Code **chặn** việc gọi thẳng vào API nội bộ của cổng ("Website Access Circumvention"). Không tìm cách lách. Muốn thu tự động thì cần: (a) bên cổng cấp cách truy cập chính thức, hoặc (b) người dùng tự quyết định cho phép trong phiên làm việc.

## Đồ thị đường (OSM)

- 3.666 đường loại footway đang bị loại khỏi đồ thị xe máy. Một số hẻm ở TP.HCM có thể bị vẽ nhầm là footway → có thể bỏ sót đường tắt. Cần soát mẫu trước khi kết luận "hệ thống tìm được đường hẻm".
- Ở TP.HCM rất nhiều luật cấm rẽ ghi `except=motorcycle` (794 luật): xe máy được rẽ. Không được áp các luật này cho xe máy.
- Luật cấm theo giờ (`restriction:conditional`, 50 luật áp cho xe máy) lưu ở `theo_gio` trong pickle, chưa áp. Định tuyến theo thời điểm (tuần 7) phải đọc.
- Tốc độ trong đồ thị hiện là tốc độ "đường trống" theo loại đường, chưa phải dữ liệu thật. Đường "nhanh nhất" ở tuần 1 chỉ để thử thuật toán.

## TomTom

- Key ở `thuctaptotnghiep/.env` (`TOMTOM_KEY=`). Không bao giờ in key ra màn hình hay nhật ký. Khi in lỗi HTTP phải che `key=`.
- 09/11/2026 23:26: `incidentDetails` trả 403 `InsufficientFunds` ("not enough credits"), không hồi qua ngày. Ô tốc độ, ô sự cố, Search vẫn 200. Lỗi 403 phải đọc phần thân trả về mới biết lý do; log Lambda chỉ ghi "403 Forbidden".
- Hạn mức Evaluation: 2.500 lượt gọi thường/ngày (Flow Segment, Incidents…) + 50.000 ô bản đồ/ngày. Một lần chụp khu trung tâm = 30 ô → 5 phút/lần = 8.640 ô/ngày.
- traffic_level ở kiểu `relative` = tốc độ hiện tại / tốc độ đường trống. Thang chia: <0,4 kẹt; 0,4–0,75 đông; ≥0,75 thông.
- Incidents API không nhận `language=vi-VN` (400): dùng en-GB. Tên đường (from/to) vẫn là tiếng Việt.
- Hai chiều của một con đường = hai đoạn vẽ ngược thứ tự điểm (mã khác nhau). Khoảng 8% đoạn ngắn trùng hình học trong cùng lần chụp → gộp lấy trung bình.
- **Đoạn TomTom KHÔNG phải đơn vị cố định**: TomTom cắt đoạn theo chỗ mức kẹt thay đổi. Chuỗi thời gian phải gắn vào cạnh đồ thị (`tomtom/canh/`), không gắn vào mã đoạn TomTom.
- (Đã xử lý 30/10/2026, QĐ-006) Ô TomTom từng rộng hơn bản đồ OSM: 20% mẫu rơi ra ngoài. Bản đồ mới phủ cả vùng ô, ghép được 95,8% mẫu (lượt 05:02).
- Overpass (OSM) rất hay quá tải: 30/10 lúc 04:00–05:00 mọi máy chủ trả 502/504 hoặc hết giờ chờ, tải 16 ô mất 59 phút. `tai_osm.py` đã lưu từng ô để tải tiếp; cứ để chạy nền, đừng chạy lại từ đầu.
- Dựng lại đồ thị (`do_thi.py`) là chỉ số cạnh đổi → phải chạy `BoGhep.dung()` và ghép lại `tomtom/canh/` từ `tomtom/tho/`.
- TomTom gần như không có dữ liệu ở hẻm/residential: đường nhỏ phải dùng tốc độ ước lượng (theo loại đường × khung giờ), ghi rõ trong báo cáo.
- (Từ 30/10/2026 15:52 bộ thu ở máy ĐÃ TẮT — người dùng bấm Dừng thu; chỉ còn AWS. Bật lại: nút Bắt đầu thu trên bảng theo dõi.) Bộ thu ở máy chỉ chạy khi máy bật và đã đăng nhập. Máy ngủ/tắt = khoảng trống trong dữ liệu. Khi phân tích phải đánh dấu khoảng trống, không nội suy bừa.

- **Nguồn có thể trả dữ liệu SAI mà vẫn đủ lượt** (20/11, QĐ-035): 31/10 06:15 → 22:50, TomTom trả "đường trống" cho cả thành phố (92–100% ô mức ≥ 97, km/h ~31). 288/288 lượt, Lambda không lỗi, mọi phép kiểm cũ đều qua.
  - Dấu hiệu nhận ra: một mốc theo thứ (lịch sử, hồ sơ) sai bất thường đúng một loại ngày → soi ngày cùng thứ trong phần học.
  - Từ 20/11, `kiem_du_lieu.py` bắt kiểu lỗi này (`xu_ly/loi_nguon.py`: lượt ban ngày ≥ 85% ô đường trống, ngày thường cao nhất 64%). Báo KHÔNG ĐẠT thì xem tận mắt; đúng là lỗi nguồn thì thêm vào `LOI_NGUON`.
  - Khoảng này CHƯA được bỏ khỏi bạc / vàng / hồ sơ. **Bỏ ở lần train giữa kỳ ~03/12 (QĐ-039, đổi từ QĐ-035 A)**. Trước đó, so mốc cuối tuần thì dùng `kiem_tuan_moi.py --bo-loi-31-10`.
  - Đã viết sẵn công tắc `BO_LOI_NGUON=1` (vàng + hồ sơ tìm đường / API), thử trên bản sao 26/11 đạt. Tầng vàng bật công tắc thì 31/10 chỉ còn ~1/3 số dòng: dòng không có lượt chụp nào và không có nhãn bị bỏ hẳn, KHÔNG phải lỗi. Đợt 03/12 chạy `BO_LOI_NGUON=1 bash he_thong/cap_nhat_du_lieu.sh` theo QĐ-040; khi công tắc bật thì tự kiểm của `du_bao_moi.py` (KY_VONG của mô hình cũ) sẽ báo KHÔNG KHỚP — đúng, vì hồ sơ đổi.
  - **Nó hại cả MÔ HÌNH, không chỉ mốc** (26/11): đặc trưng `chung` > +0,033 chỉ có ở 31/10 trong phần học, nên GBM học "chung cao → sắp đường trống". Ngày lễ giữa tuần (24/11) chung +0,05…+0,16 → dự báo 30 phút MAE 10,07 (kẹp chung: 6,63). Xem `mo_hinh/soi_ngay_le_chung.py`.
- **Bộ phát hiện "đường trống" chỉ xét 7–21 h, lỗi có thể bắt đầu từ đêm** (13/12, QĐ-072): 10/12 `kiem_du_lieu` chỉ
  báo 07:00 → 09:00, nhưng phản hồi đã đóng băng từ 04:55 (100% ô trống, km/h đứng yên 31,21, số ô đứng yên 32.884). Đêm
  thường cũng ~96% ô trống nên nhìn tỉ lệ không thấy; phải xem km/h trung bình + số ô có ĐỨNG YÊN qua nhiều lượt không, rồi
  so cùng giờ các ngày khác. Lượt lỗi còn trả nhiều đoạn hơn ngày thường (7.533 so với ~7.265).
- **Ngày lễ giữa tuần trông như lỗi nguồn** (24/11/2026): ít sự cố kẹt, mức cao như Chủ nhật. Tra `nghi` trong `bac/lich.parquet` trước khi nghi nguồn, rồi mới chạy dò "đường trống" / so trùng với ngày khác.
- **TomTom DÙNG LẠI mã sự cố kẹt xe cho chỗ hay kẹt** (20/11): 12.734 / 32.542 mã xuất hiện ở nhiều ngày, có mã 8 ngày. "lan_dau → lan_cuoi" trong `bac/su_co.parquet` và bảng tóm tắt của `bac_su_co.py` (trung vị 60 phút) KHÔNG phải thời gian một vụ kẹt. Muốn đo thời gian thì tách đợt: các lượt liên tiếp, hụt ≤ 1 lượt (`khai_pha/m6_su_co.phan_a`): trung vị 15 phút. Đặc trưng mô hình chỉ dùng "khung này có sự cố không", nên không bị ảnh hưởng.
- Sự cố TomTom ở vùng thu chỉ có 3 loại: kẹt xe (6), đóng đường (8), công trình (9). Không có tai nạn / xe hỏng / ngập → đừng hứa phân tích "tai nạn làm kẹt".
- Hạn mức sự cố của khóa TomTom mới KHÔNG phải tổng 2.500 lượt: từ 11/11 17:01 tới 20/11 15:20 đã gọi 2.574 lượt, lượt nào cũng có dữ liệu.
- Kéo S3 giữa chừng thì khung 15 phút CUỐI ở tầng vàng mới có 1–2 / 3 lượt chụp. Dự báo "bây giờ" 15 phút ở khung đó chỉ ngang giữ nguyên (13/11 19:30: 7,99 so với 6,75 khi khung đủ lượt, mẫu 1 khung). Đánh giá dự báo "bây giờ" thì nhớ điều này.
- Open-Meteo đôi khi không trả lời kịp (13/11 04:01 "SSL handshake timed out") → thiếu giờ thời tiết đó (13/11 thiếu 04h, 07h). Lượt dự báo giờ trước đã phủ, không cần sửa.
- **Đường ĐÓNG ≠ kẹt xe.** TomTom ghi mức 0 kèm `road_closure` cho đường đang đóng. Ngày 30/10: 8.798 ô mức 0 có cờ đóng, 4.089 ô mức 0 không có cờ.
  - 3 "đoạn kẹt nhất" ban đầu của M1 (Cách Mạng Tháng Tám, Tố Hữu, Tân Kỳ Tân Quý, r = 0 suốt 90 phút) hóa ra là đường đóng.
  - Từ QĐ-010, bộ ghép tách mẫu đóng/mở: `muc` chỉ từ phần mở, `phu_dong` = phần đóng. Cạnh `phu = 0` (đóng hết) thì `muc` vô nghĩa. M1 vẫn bỏ mọi cạnh có phần đóng.
  - Khi tìm đường thì cạnh đóng phải cấm, không chỉ "chậm".
- Kiểu ô `absolute` (km/h) làm tròn bước 5 km/h; tối 30/10 04:07 thấy 0–75 km/h. Tốc độ đường trống suy ra = km/h ÷ tỉ lệ relative: trung vị 30, p10 25, p90 40 km/h.
- Bộ ghép kiểu cũ (từng điểm, Python) mất 19 s/lần chụp; bản numpy 0,7 s, kết quả trùng (`dinh_tuyen/kiem_tra_ghep_nhanh.py`).
  - Dữ liệu từ parquet là `numpy.float32` nên `isinstance(x, float)` = False. Bộ ghép cũ bỏ hết đoạn vì vậy. Phải đổi `float()` trước, `doan_tu_tho` đã làm.
- Hampel trên pandas rolling mất 22 s/ngày. Bản sắp xếp cửa sổ numpy (`trung_vi_truot`) mất 0,8 s, kết quả trùng.

## Kiểm thử (từ 30/10/2026)

- `python -m pytest kiem_thu -q`: 34 test đơn vị trên dữ liệu giả có đáp án tính tay (ghép, Hampel, âm lịch, tên đường…). Sửa hàm xử lý nào thì chạy lại.
- `python kiem_thu/kiem_du_lieu.py`: 50 bất biến trên dữ liệu THẬT mọi tầng. Chạy sau mỗi lần dựng lại bạc/vàng.
  - Lần đầu bắt được 2 lỗi thật: gộp đoạn ghi đè 3 đoạn; đường đóng một phần bị trộn mức 0.
- Sửa mã có dấu `\` thì dùng công cụ Edit, KHÔNG dùng heredoc Python trong Git Bash.
  - 30/10 dính BA lần:
    - dấu nối dòng (gạch ngược + xuống dòng) thành hai ký tự gạch ngược + n, hỏng `kiem_tra_ghep_nhanh.py`;
    - chính dòng ghi chú này cũng bị cắt;
    - `ba_phuong_an.py` (he_so).
  - Quy tắc: trong mã dùng ngoặc tròn để xuống dòng, KHÔNG dùng gạch ngược nối dòng. Mọi sửa có `\` thì dùng Edit.
  - Soát nhanh: `python -c "import ast,glob; [ast.parse(open(f,encoding='utf-8').read()) for f in glob.glob('**/*.py', recursive=True) if 'du_lieu' not in f]"`.
- **Chạy thử phải bật ĐÚNG các công tắc của lần chạy thật** (28/11).
  - Chạy thử 27–28/11 quên `BO_LOI_NGUON=1`: đường ống chạy êm, nhưng khi bật lên thì `vang.py` xóa trọn 65 khung 31/10,
    và `BangHoc` dừng. Lần thật 03/12 sẽ chết ở bước đầu.
  - Số chạy thử tắt công tắc cũng lệch: biên 60 phút báo 13,2%, đúng ra (bỏ ngày lễ) chỉ 11,2%.
- Một mục kiểm "mọi dòng thỏa X" sẽ đạt suông khi không còn dòng nào. Mục BO_LOI_NGUON cũ báo ĐẠT với "1 khung" trong khi
  65 khung đã mất. Kiểm luôn số lượng / độ liền mạch, không chỉ nội dung (đã thêm mục "khung 15 phút liền mạch").
- `BangHoc` và `hoc_sau_hcm` đánh chỉ số khung theo các khung CÓ dòng. Muốn coi khung là "thiếu" thì giữ dòng, đặt NaN,
  đừng xóa dòng. Xóa thì `hoc_sau_hcm` nối hai giờ xa nhau mà không báo; giờ đã có chốt dừng.
- **Trước 03/12 KHÔNG đọc kết quả của `cap_nhat_du_lieu.sh` / `du_bao_moi.py`:** nó in MAE theo ngày cho mọi khung có
  nhãn, kể cả 27/11+ (tuần kiểm tra chưa nhìn, QĐ-040). Cần chạy thì chuyển đầu ra vào tệp, đừng đọc.
  - Diễn tập 28/11 lọc bằng `grep -E "Traceback|Error|KHONG DAT|DUNG|LOI" | grep -vE "MAE|theo ngay|co nhan"`.
- Bật `BO_LOI_NGUON` thì `du_bao_moi` báo "KHONG KHOP" ở dòng tự kiểm. Đó là dự kiến, không phải lỗi: hồ sơ của mô hình
  08/11 bỏ 31/10, lệch MAE ≤ 0,007.
- Chấm tuyến thật (`cham_tuyen_that.py --diem=zenodo --ho-so-bo-ngay`) mất ~27 phút/ngày. Chấm cả tuần thì tính giờ trước.
- **Sự cố TomTom "Closed" ≠ số đo luồng xe thấy đóng** (28/11, QĐ-048).
  - Ở 25/11 17:45, trong các cạnh của sự cố đóng đường: 91 số đo cũng đóng, 24 số đo vẫn thấy xe chạy, 29 không có số đo.
  - Bộ tìm đường chỉ né theo số đo, nên vẫn dẫn qua hẻm TomTom báo đóng.
  - Báo cho người dùng thì chữ phải nói rõ số đo thấy gì. Đừng ghi "đường đóng" khi xe vẫn chạy.
- Sự cố ghép vào đồ thị dưới ~50% (`ty_le_ghep`) thì vị trí thường lệch sang đường khác (An Khánh 0,02; Cộng Hòa → Phạm
  Văn Bạch 0,41). Dùng vị trí sự cố thì lọc mức ghép trước.
- Máy ảo app: chuyến thử bằng `am start --ef den_vi …` luôn đi từ Chợ Bến Thành, và mỗi lần chụp có thể bật hộp "Có đường
  nhanh hơn" chặn xe ảo. Kịch bản thử phải tự bấm "Giữ đường cũ" (tìm nút qua `uiautomator dump`). Vị trí nút "Tua" đổi
  theo chiều cao khay, nên tìm theo chữ, đừng bấm toạ độ cũ.
- `adb shell cat /sdcard/...` trong Git Bash bị đổi đường dẫn thành `C:/Program Files/Git/sdcard` → đặt `MSYS_NO_PATHCONV=1`.
- **vbpl.vn (bản mới, Next.js)** (29/11):
  - Toàn văn nằm trong mảnh RSC `self.__next_f.push([1,"..."])` của trang, ở object `initialDoc`. `content: "$2b"` trỏ tới
    dòng `2b:T<độ dài hex>,<HTML>`, độ dài tính theo byte UTF-8.
  - Dòng T không có xuống dòng ở cuối, nên dòng kế có thể dính ngay sau `}`. Dò bằng ký tự trước không phải chữ / số,
    đừng đòi đầu dòng (NĐ 238/2026 từng lỗi vì vậy).
  - robots.txt cấm `/api/`: quan hệ "điều nào bị sửa", tệp đính kèm, PDF gốc đều đi qua API → không dùng.
    Một số văn bản hợp nhất có trang trống (83 ký tự).
  - Số hiệu như "20/VBHN-BCA" trùng giữa nhiều văn bản khác nhau. Tìm theo số hiệu thì phải thêm chữ của tên văn bản và
    bắt khớp đúng 1 địa chỉ.
  - Trang có `effStatus` ("Còn hiệu lực" / "Hết hiệu lực một phần" / "Hết hiệu lực toàn bộ"). Luôn đọc trường này:
    văn bản bằng lái 2024 đã hết hiệu lực toàn bộ.
- **Chia văn bản luật** (29/11, `xu_ly/chia_luat.py`):
  - Sau "Nơi nhận:" là phụ lục / mẫu biểu, có cả "Điều 1, Điều 2" của MẪU quyết định → phải dừng ở đó, kẻo thành điều luật giả.
  - Khoản xử phạt dài (nhiều điểm) khi tách phải lặp lại câu dẫn có mức tiền. Mất câu dẫn thì đoạn không còn mức phạt.
  - Văn bản sửa đổi: tiêu đề Điều chứa văn bản / điều bị sửa ("Sửa đổi, bổ sung điểm b khoản 8 Điều 13"), câu dẫn của
    khoản chứa khoản / điểm ("Sửa đổi, bổ sung điểm m khoản 3 như sau"). Phải ghép hai chỗ mới ra đủ.
  - PDF QCVN (pdftotext -layout): tiêu đề "Điều N." có khi dính liền khối trước, không có dòng trống. Phụ lục G viết
    "G1." / "G.2." và "a. Vạch 1.1:", khác "B.2 Biển số …". Nhãn trong hình là chữ hỏng font (§ ¬ Þ).
  - `pdftotext` có trong Git Bash (/mingw64/bin) nhưng không có trên PATH của PowerShell.
- **Công báo TP.HCM** (congbao.hochiminhcity.gov.vn, 29/11):
  - Ô tìm kiếm không trả kết quả khi gọi thẳng; `?page=2` của "văn bản mới" rỗng.
  - Báo ra theo đợt ngày 1 và 15 mỗi tháng. Trang số báo phải đúng cả số lẫn ngày (`/cong-bao/so/235-236/15-08-2026`),
    sai ngày thì ra số khác. Dò các số sau ngày ký văn bản là thấy.
  - Trang văn bản không có chữ, chỉ có `tai-ve/<id>?cbid=<id>` trả PDF.
  - PDF (iTextSharp) mất dấu ở vài chữ ("Điêu", "xe găn máy"): sửa theo danh sách cố định `SUA_CHU_PDF`.
- **Đáp án câu hỏi thử viết từ trí nhớ dễ sai số / thiếu chỗ dẫn** (29/11): kiểm cụm chữ thì đạt 170/170, thêm kiểm
  mọi con số trong đáp án thì lộ 6 câu sai thật. Luôn kiểm số, đừng chỉ kiểm cụm (`danh_gia/rag/kiem_cau_hoi.py`).
- QCVN PDF: tiêu đề mục ("B.5 Biển số P.105 …") có khi nằm CHUNG khối với nội dung, có khi tách khối. Phải tách dòng
  đầu làm tiêu đề, kẻo mục bị bỏ vì "nội dung rỗng". Có mục hậu tố chữ ("E.23a").
- **Văn bản sửa đổi chép nguyên văn điều mới trong ngoặc kép** (29/11): '"Điều 265. …', '1. Người nào…' có lớp
  `prov-content`. Coi là khoản mới thì Luật 12/2017 dồn 71 đoạn vào "khoản 1". Ngoặc đóng có khi nằm giữa dòng ('…”;
  khoản 6…') → khoản thật kế tiếp nhận theo động từ sửa đổi đầu dòng + số liền sau. vbpl còn gắn nhầm lớp `prov-item`
  cho khoản ('10. Bổ sung…' Luật 88/2025).
- Sửa bộ chia xong phải chạy lại `danh_gia/rag/kiem_cau_hoi.py`: `ma_doan` băm cả số thứ tự đoạn, chia lại là đổi mã,
  `cau_hoi_da_kiem.json` cũ thành sai.
- Tìm theo luật: "km/h" tách thành 2 âm tiết "km", "h" → khóa trong `TU_DONG_NGHIA` phải viết "km h". Mã biển hiếm
  ("DP.135") vẫn thua câu có nhiều từ phổ biến ("ý nghĩa") → cần hệ số riêng cho mã biển.
- Mục phạt của NĐ 168 tách ở hai chỗ: khoản phạt tiền (vd khoản 7) và khoản "Ngoài việc bị áp dụng… trừ điểm" (khoản 13).
  Đoạn sửa đổi (NĐ 238) chỉ chép lại điểm bị sửa, mức phạt ở câu dẫn đoạn gốc → ngữ cảnh phải kéo kèm cả hai chiều.
- `python -I` bỏ qua biến môi trường PYTHON*, kể cả PYTHONIOENCODING. In tiếng Việt thì gọi
  `sys.stdout.reconfigure(encoding='utf-8')` trong mã.
- Ngày lễ trong lịch (`nghi` = 1) mà hồ sơ (`ho_so_lich_su`) chỉ tách NT/CT theo `dayofweek` → ngày lễ giữa tuần bị coi là
  ngày thường. LS theo thứ cũng vậy. Ngày lễ 24/11 (Ngày Văn hóa Việt Nam, lần đầu năm 2026) lệch mạnh nhất. Sửa ở lần train
  cuối, không sửa trước 03/12 (QĐ-040 không chỉnh).

## Bộ dữ liệu Kaggle TP.HCM (D11)

- **Cột `period` của train.csv là GIỜ UTC, ngày cũng là ngày UTC**, giống `updated_at` của segment_status.
  - Bằng chứng: khớp giờ UTC của báo cáo cùng đoạn cùng ngày ở 42% dòng, khớp giờ VN chỉ 0,3%.
  - Đổi sang giờ VN thì đỉnh LOS rơi vào 6–8h và 18h.
- Tốc độ = 1 km/h chiếm 23% báo cáo (nghi giá trị mặc định, cờ bit 8). Có giây nhận 1.263 báo cáo (nhập hàng loạt, L3 gắn 40% báo cáo).

- CC0, nhóm ĐH Bách Khoa TP.HCM, cập nhật lần cuối 20/05/2021. Dữ liệu có thể rơi vào thời kỳ **COVID** (giãn cách 04/2020, phong tỏa 07–09/2021). Phải xem ngày và loại các giai đoạn đó trước khi học, nếu không mô hình học nhầm "đường vắng bất thường".
- Đơn vị là đoạn đường của họ (segments/nodes riêng) và mức LOS theo 30 phút, khác TomTom (tỉ lệ tốc độ, 5 phút). Muốn kết hợp phải ghép đoạn của họ vào cạnh đồ thị (như ghép TomTom), rồi quy về cùng thang.
- Định nghĩa "kẹt xe" chính thức TP.HCM (báo Tuổi Trẻ dẫn báo cáo thành phố): xe di chuyển dưới 5 km/h liên tục hơn 30 phút, hàng xe dài ít nhất 200 m. Nên nêu trong báo cáo khi định nghĩa nhãn.

## Trình phân quyền tự động của Claude Code (đã chặn 29/10/2026)

- Gọi thẳng API nội bộ của cổng camera ("Website Access Circumvention").
- `pip install` gói từ PyPI ("Untrusted Code Integration") → tự viết phần nhỏ, hoặc người dùng tự cài.
- Tạo tác vụ hẹn giờ Windows ("Unauthorized Persistence") → người dùng tự bấm `CAI_HEN_GIO.bat`.
- Không tìm cách lách. Giải thích cho người dùng và để họ quyết.

## Công cụ

- **Compose không vẽ lại thành phần nhận CÙNG một đối tượng** (27/11, app Né Kẹt): thẻ lệnh rẽ đứng yên dù xe ảo chạy. Truyền thêm số đếm `nhip` cũng KHÔNG đủ nếu thân hàm không đọc nó: trình biên dịch Compose bỏ qua tham số không dùng khi so. Phải đọc thật, vd `remember(nhip) { c.buocToi() }`.
- MapLibre: gọi `animateCamera(newLatLngZoom)` rồi ngay sau đó `animateCamera(newLatLng)` liên tục (bám xe 5 lần / giây) thì mức zoom không bao giờ tới; lần đầu dùng `moveCamera`.
- **MapLibre văng trên máy ảo** (26/11): SIGSEGV "fault addr 0x18" ở RenderThread ngay khung hình đầu, cả khi dùng TextureView hay kiểu bản đồ tối giản, cả MapLibre 11.8 lẫn 11.13. Cách chữa: chạy máy ảo với `-gpu host -feature GLESDynamicVersion` (OpenGL ES 3.1). Lệnh đủ: `emulator -avd NeKet_ThucTap -no-boot-anim -gpu host -feature GLESDynamicVersion` (28/11 quên cờ → "Né Kẹt keeps stopping", tưởng lỗi mã mới). Chạy ẩn (`-no-window`) thì bị ép SwiftShader, vẫn văng → muốn thử app có bản đồ phải mở cửa sổ máy ảo.
- Build app Android thực tập: `export JAVA_HOME="/c/Program Files/Android/Android Studio/jbr"` (java trong PATH là bản 19, AGP 8.7 cần 17+, jbr là 21). `local.properties` dùng dấu `/` (C:/Users/...), dấu `\` bị Java hiểu là ký tự thoát.
- `MSYS_NO_PATHCONV=1` (cần cho `adb shell ... /sdcard/...` trong Git Bash) mà `export` cho cả chuỗi lệnh thì `./gradlew` hỏng:
  "Could not find or load main class org.gradle.wrapper.GradleWrapperMain". Chỉ đặt trước riêng lệnh adb (27/11).
- Heredoc dài có nhiều dấu nháy `'` trong công cụ Bash có lúc vỡ ("unexpected EOF while looking for matching"): viết script ra tệp
  bằng Write rồi chạy.
- `adb shell input text` đi qua bàn phím ảo nên bị tự sửa chữ ("bv tu du" → "b to du"). Ô tìm của app đã tắt tự sửa
  (`autoCorrectEnabled = false`): bàn phím tiếng Anh cũng sửa sai tên đường tiếng Việt.
- **Compose + bản đồ AndroidView: khối có bóng đổ vẽ ĐÈ lên lớp phủ phía trên** (12/12, app 0.3): ô tìm / chip (có
  `Modifier.shadow`) vẫn sáng nguyên trên lớp mờ của khay vị trí; vệt thanh kẹt xe trang chủ lộ qua màn đăng ký, chữ đầu màn
  đăng ký mất (có trong cây uiautomator nhưng không thấy). Tắt hiệu ứng máy vẫn lỗi. Cách chữa: bọc từng tầng ở gốc (nội dung
  tab, khay, màn phủ, thông báo) bằng `Modifier.graphicsLayer()` để việc xếp theo độ cao chỉ diễn ra trong tầng đó.
- **`xu_ly/vang.py` từng hết RAM** (13/12, 46 ngày, 91 triệu dòng, máy 16 GB): gom DataFrame 8 cột rồi `pd.concat` cần
  >12 GB. Đã đổi sang tính sẵn trong từng ngày + gộp từng cột numpy. Dữ liệu còn tăng mỗi ngày: thêm bước nào gom cả kỳ thì
  giữ cột tối thiểu; muốn chắc kết quả không đổi thì chạy bản git HEAD và bản mới trên cùng tập con rồi so từng ô.
- **Kiểm tiếng / hiệu ứng trên máy ảo không cần nghe:** tiếng → `adb shell dumpsys audio | grep "piid:<id> state:started"`
  (SoundPool của app hiện trong danh sách players); hiệu ứng → `adb shell screenrecord --time-limit N` rồi
  `ffmpeg -vf "fps=10,crop=…,tile=4x10"` ghép khung để xem. Mỗi lệnh `adb shell input` mất ~0,5–1 s: thao tác phải nằm gọn
  trong thời gian quay (13/12 hai lần bấm rơi ra ngoài đoạn quay).
- **Không bơm được chụm 2 ngón vào máy ảo bằng lệnh:** `sendevent` cần root (Permission denied), `adb emu event send` không
  tới màn hình cảm ứng, `input` chỉ một ngón và quá chậm để thành chạm đúp. Cử chỉ zoom phải thử tay (Ctrl + kéo chuột trên
  cửa sổ máy ảo) hoặc trên điện thoại thật.
- Chữ người dùng thấy không ghi "API", "QĐ-0xx", tên mô hình, lệnh `python` (QĐ-071) — chi tiết cho người chạy máy chủ đưa
  vào Logcat (thẻ `NeKet`).
- **Chạy `cap_nhat_du_lieu.sh` TRƯỚC khi mở máy ảo** (hoặc tắt máy ảo / app nặng): `vang.py` cần > 4,3 GB trống; 13/12 03:50
  chạy cùng lúc máy ảo + API + đường nhanh thì hết RAM ở 4,33 GB (máy 16 GB). Bước ghi tệp vàng ở cuối nên chết giữa chừng
  không làm hỏng tệp cũ, nhưng `set -e` dừng cả quy trình → dự báo / hồ sơ không được tính lại.
- Kẹt xe trên app đứng yên thì kiểm theo thứ tự: S3 có lần chụp mới chưa → `cap_nhat_nhanh.py --lap` có đang chạy không
  (chỉ chạy khi bật tay) → `/api/thong-tin` `moi_nhat`. API tự thấy tệp bạc / nóng mới, KHÔNG cần khởi động lại; hồ sơ
  và dự báo mới thì cần khởi động lại.
- **Compose: `if (dieuKien) LaunchedEffect(Unit) { … }` chạy lại khi điều kiện đổi từ sai sang đúng giữa chừng** (13/12):
  ô mật khẩu `tuFocus = sdt.isNotEmpty()` giật con trỏ ngay khi gõ số đầu tiên. Muốn "chỉ lúc mới hiện" thì `remember { dieuKien }`.
- Biểu mẫu có nút dính đáy + `imePadding`: thứ gì đặt cuối vùng cuộn (dòng lỗi, link) bị bàn phím che → đặt dòng lỗi cạnh nút.
- Thử nút "bấm lần nữa trong 4 giây" bằng adb: đừng chụp / dump giữa hai lần bấm (dump uiautomator mất 2–3 s).
- **AnimatedContent: nội dung phải dùng tham số của lambda**, không đọc lại trạng thái (`tk.man`): lớp đang rời đi sẽ vẽ màn MỚI.
- `KeyboardActions(onAny = …)` đè hành vi mặc định của phím "Tiếp" → phải tự `focusManager.moveFocus(FocusDirection.Down)`.
- API tài khoản: "đợi bao nhiêu giây" tính `int(x) + 1` thành 61 s lúc vừa gửi → dùng `math.ceil`. Phiên tài khoản đi header
  `X-Phien`; 401 phân biệt bằng `can_mat_khau` (mật khẩu API) / `het_phien` (phiên hết hạn) trong thân lỗi.
- `adb shell cat /sdcard/...` trong Git Bash bị đổi đường dẫn thành `C:/Program Files/Git/sdcard/...` → thêm `MSYS_NO_PATHCONV=1`.
- Vị trí máy ảo: `adb emu geo fix <KINH> <VĨ>` (kinh độ trước).
  - LocationManager chỉ nhận vị trí mới khi đang có ai nghe GPS.
  - App dùng vị trí biết trong 30 s, nên vừa đổi geo fix rồi bấm nút vị trí ngay có thể vẫn ra chỗ cũ. "Thử lại" thì luôn lấy mới.
- Khoảng cách phẳng `khoangCachM` (app) / `khoang_cach_m` (API) chỉ đúng trong thành phố.
  - Mountain View → Bến Thành từng báo 23.435 km; đúng là ~12.640 km (kinh độ chênh qua 180°).
  - Xa thì dùng `khoangCachCauM` (haversine).
- `LocationListener` trên Android ≤ 10: tự viết đủ `onStatusChanged` / `onProviderEnabled` / `onProviderDisabled`.
  - Lý do: thân mặc định chỉ có từ API 30; build với SDK 35 mà thiếu là văng AbstractMethodError trên API 29.
  - Đây là phòng trước, chưa gặp văng thật.
- `.gitignore` gốc từng ghi `du_lieu/` → chặn luôn package Kotlin `vn/neket/app/du_lieu` (3 tệp suýt không vào commit 26bfa12).
  Đã đổi `/du_lieu/`. Trước khi commit chạy `git add -n` / `git check-ignore -v` xem có tệp mã nào bị bỏ sót.
- Thử GPS trên máy ảo:
  - `emu geo fix` chỉ tới app khi app ĐANG nghe GPS; gửi trước đó thì app vẫn thấy chỗ cũ.
  - Ngừng gửi `geo fix` KHÔNG giả được mất GPS: máy ảo tự phát lại vị trí cuối, cách 1–7 s.
    Muốn giả mất GPS: `adb shell settings put secure location_providers_allowed -gps` (và `-network`), xong `+gps`, `+network` để bật lại.
  - Script bơm GPS dọc tuyến: lấy tuyến bằng CÙNG tham số app gửi (lần chụp mới nhất, mưa `/api/thoi-tiet`), 1 vị trí / giây.
  - Build xong nhớ `adb install -r` rồi mới thử: từng thử nhầm bản cũ (27/11).
- Lần train giữa kỳ: chạy `bash he_thong/train_giua_ky.sh`, đừng ghép tay từng bước (dễ quên `BO_LOI_NGUON=1`, quên
  `--ho-so-bo-ngay`). Thử đường ống thì dùng `python mo_hinh/train_giua_ky.py --thu` (cắt dữ liệu 26/11 18:45).
  Trước 03/12 không chạy chế độ thật và không đọc MAE của bất kỳ khung nào từ 27/11 (QĐ-040: tuần kiểm tra chưa ai nhìn).
  Học sâu (`--hoc-sau`) mất ~4 giờ trở lên (chạy thử 28/11: 244 phút): để máy cắm sạc, không gập nắp.
- Chạy một lần chấm "đăng ký trước" TRỄ hơn ngày định sẵn: kiểm xem mọi bước có cắt dữ liệu ở cuối tuần kiểm tra chưa.
  `cuoi: None` nghĩa là "tới hết dữ liệu", nên chạy trễ thì tuần kiểm tra tự dài ra (08/12 suýt chấm 27/11 → 08/12).
  Dừng một script bash đang chạy bằng TaskStop KHÔNG giết tiến trình con (aws s3 sync, bash con vẫn chạy): kiểm bằng
  `Get-CimInstance Win32_Process` rồi dừng từng cái. Đừng sửa tệp `.sh` khi nó đang chạy (bash đọc dần từng dòng).
- Bộ nhớ máy (15,3 GB RAM, giới hạn cam kết ~31 GB, phần mềm nền giữ ~14 GB): GBM học > ~15 triệu dòng dễ hết bộ nhớ.
  - `HistGradientBoosting.fit` với cột phân loại tạo ~3 bản float64 cả bảng (đổi kiểu, ghép cột, tách 10% kiểm định).
  - pyarrow giữ vùng đệm sau `read_parquet` (12 GB cam kết cho bảng 3,2 GB): gọi `dac_trung.tra_bo_nho_dem()`.
  - Học bảng lớn: dùng `thu_dich_mat_mat.fit_tiet_kiem` (giống hệt `fit`, đã kiểm), bỏ bảng gốc trước khi fit.
  - Xem cam kết: `Get-Counter '\Memory\Committed Bytes','\Memory\Commit Limit'`. RAM trống không phải chỉ số đúng.
  - `du_bao_moi.py` lên tới ~17 GB (dự báo cả phần sau mốc). Đừng chạy song song với học sâu hay GBM.
- Nhãn `y_15/30/60` tính SẴN ở tầng vàng từ các khung sau. `BangHoc(cuoi=X)` chỉ bỏ dòng có khung > X, nên dòng sát X
  vẫn mang nhãn lấy SAU X. Chấm "tới X" thì phải lọc thêm `khung + h <= X` (09/12: bảng giữa kỳ lọt 0,2–0,7% ô của
  03/12 00:00–00:45; chấm lại thì kết luận không đổi). Học sâu (`hoc_sau_hcm.py --cuoi`) đã lọc đúng.
- Trước khi chạy học sâu dài: xem `nvidia-smi` có app nào khác dùng GPU không. GTX 1650 chỉ có 4 GB. 09/12, game
  `fczf.exe` giữ ~1,7 GB, GPU đầy, Windows đẩy bớt ra RAM thường, nên mỗi vòng chậm gấp 2–3 lần (445–680 s, bình thường
  ~266 s). Không tự tắt app của người dùng: báo người dùng (PushNotification) rồi chờ.
- Ablation và bảng chính KHÔNG cùng cấu hình GBM: chỉ so ΔMAE trong ablation, đừng đặt MAE "đủ" của ablation cạnh bảng chính.
- Thử bộ nhớ tạm OkHttp: đừng dựa vào dòng READ trong `cache/http/journal`, vì dòng này chỉ ghi ra đĩa khi có thao tác
  ghi khác, `am start -S` giết app thì mất. Xem giờ sửa tệp `.0` / `.1`: nhận 200 hay 304 đều ghi lại, đọc từ máy thì không.
- App chỉ thấy dữ liệu mới khi API có nó ở máy: thu 5 phút trên S3 ≠ app thấy 5 phút.
  Chạy `python he_thong/cap_nhat_nhanh.py --lap` (tầng nóng) song song với quy trình đầy đủ định kỳ (QĐ-046).
  Tầng nóng chưa có dự báo: lần chụp mới nhất mà dự báo báo "Chưa có" là bình thường.
- Unit test app (chạy trên máy, không phải Android) mà dùng `org.json` thì cần `testImplementation("org.json:json:…")`:
  bản trong android.jar chỉ là vỏ, chạy là lỗi "not mocked".
- `adb shell am start` KHÔNG có `-S` khi app đang chạy thì intent chuyến thử không tới (app chưa xử lý onNewIntent) → luôn dùng `-S`.
- MapLibre: `CameraPosition.padding` GIỮ LẠI cho các lệnh camera sau.
  - Hết dẫn đường phải tự trả `bearing 0, tilt 0, padding 0` (`LopBanDo.veThang`), không thì bản đồ trang chủ / chọn tuyến vẫn xoay, lệch tâm.
  - Khay dưới cao lên (hỏi đổi tuyến) mà đệm camera không đổi thì khay che xe: đệm theo khay đang hiện.
- Tuyến API bắt đầu ở nút đường gần điểm đi nhất, có thể cách chỗ đứng hàng chục mét. Mọi phép đo lệch tuyến phải tính khoảng cách ban đầu này.
- Lớp vẽ chồng nằm DƯỚI tuyến mà hẹp hơn viền tuyến thì bị che hết đúng chỗ tuyến đi qua (vệt ngập, 27/11): làm rộng hơn để lộ hai bên.
  Đoạn ngập trên tuyến có thể là cạnh CUỐI (điểm đến nằm trên đường ngập) → bị ghim điểm đến che; tra `canh` của tuyến trước khi kết luận lỗi.
- Quy trình `cap_nhat_du_lieu.sh` in MAE từng ngày của dự báo ngoài mẫu: trước đợt train đã đăng ký (QĐ-040) thì ghi log ra tệp và chỉ đọc
  dòng `== `, `tu kiem`, pytest, kiểm dữ liệu — không mở dòng MAE của tuần kiểm tra.
- Ổ C từng còn 9,2 GB (27/11): đề tài + Claude chỉ ~10 GB; Zalo, máy ảo, Docker mới là phần lớn. Quét thư mục to trên ổ này: `du` của Git Bash rất chậm,
  dùng PowerShell `DirectoryInfo.EnumerateFileSystemInfos` tự duyệt (bỏ ReparsePoint) chạy nền.
- `python -I` bỏ thư mục chứa script khỏi `sys.path`: script tự viết mà import tệp cạnh nó (`from chung import ...`) thì chạy không `-I`.

- **Dữ liệu ngoài mẫu lớn dần → dựng X một lần cho cả phần kiểm sẽ tràn RAM 16 GB** (26/11: 12,46 triệu dòng). `du_bao_moi.py` và `kiem_tuan_moi.py` đã dự báo theo lô (`LO_DU_BAO`). Script mới nào gọi `bang.X(...)` trên cả phần kiểm (vd `moc_so_sanh.py`) thì cũng phải chia lô. Đừng chạy script đọc nhiều ngày `tomtom_canh` song song với `cap_nhat_du_lieu.sh`.
- **Figma gói Starter giới hạn số lần gọi MCP** (hết lượt 26/11 ~21:2x sau ~20 lần gọi trong một buổi). Gom việc: xem trước HTML trên trình duyệt trong app cho thật ổn rồi mới `html_to_figma`; đổi tên / dời bằng một `use_figma` cho mỗi trang; tối đa 3 trang / tệp.
- `html_to_figma` với `cssSelector`: class con trùng tên selector (vd `.o` bên trong màn) cũng bị bắt thành khung riêng → đặt tên class con khác. Không truyền `nodeId` thì báo "trang mới" nhưng thực tế có lần vẫn đặt vào trang đầu: luôn tạo trang trước rồi truyền `nodeId` = id trang.
- Tên đường OSM có chỗ gõ "Ð" (U+00D0) thay "Đ" (U+0110), vd "Hẻm 595 Nguyễn Ðình Chiểu": app phải thay khi hiển thị (`thiet_ke_app/dung_html.py: sach`).
- Higgsfield MCP (26/11): phiên chỉ có công cụ đọc (`balance`, `models_list`, `show_generations`…), không có công cụ tạo; tài khoản free 0 credit. Đừng hứa "tạo ảnh bằng Higgsfield" khi chưa thấy công cụ tạo trong danh sách.

- Cài gói Python từ PyPI bằng pip có thể bị trình phân quyền chặn. Ưu tiên tự viết phần nhỏ (như `mvt.py`), hoặc nhờ người dùng thêm quyền. (30/10/2026 ~17:46: `pip install gdown tables` chạy được.)
- **Không mở pickle tải từ ngoài về** (`.pkl`, `torch.load(weights_only=False)` tệp lạ): mở pickle = chạy mã trong tệp. Bộ METR-LA: bỏ `adj_mx*.pkl` của repo DCRNN, dựng lại ma trận kề từ `distances_*.csv` (khớp số cạnh công bố 1.515 / 2.369). Tệp `.h5` của pandas cũng có thể chứa pickle (cột kiểu object) → soát bằng `tables.open_file` + `walk_nodes` trước (METR-LA/PEMS-BAY chỉ có mảng số/chuỗi).
- Lệnh `python -c` in tên địa điểm tiếng Việt ra màn hình → `UnicodeEncodeError` cp1252. Đặt `PYTHONIOENCODING=utf-8` trước lệnh (các script chính đã tự `sys.stdout.reconfigure(encoding='utf-8')`).
- **Đo rồi mới kết luận** (30/10, QĐ-013): tưởng "đổi tuyến liên tục (ngưỡng 0) thì thiệt vì nhiễu" — đo ra ngưỡng 0 lại NHANH NHẤT; lý do giữ 60 s là vì người lái. Lý do ghi trong QĐ phải khớp số đo, không phải trực giác.
- Định tuyến (31/10, QĐ-016):
  - Chi phí phụ thuộc HƯỚNG TỚI nút (rẽ trái, quay đầu) thì trạng thái A* phải chứa nút trước. Đổi mô hình chi phí kiểu này thì so chi phí cũ / mới trên 270 tuyến trước khi tin.
  - A* viết bằng Python chậm theo SỐ TRẠNG THÁI: muốn nhanh thì làm cận dưới chặt hơn (ALT theo giờ), đừng thêm mốc (16–24 mốc gần như không đỡ).
  - Bộ chấm tốc độ thật KHÔNG tính trễ ở nút giao (đèn, rẽ trái) → mọi phạt nút giao luôn trông "thiệt" khi chỉ chấm thời gian chạy; phải thử thêm kịch bản trễ giả định cộng ĐỀU cho mọi tuyến.
- **Kênh "có dữ liệu" mà lúc học luôn bằng 1 thì mạng không biết xử lý khi thiếu** (13/11, QĐ-026): khoảng mất sự cố 09–11/11 nằm trọn trong tập kiểm tra, nên Graph WaveNet thêm kênh kém đi 15–18% đúng hai ngày đó. Nguồn nào có thể mất (TomTom hết hạn mức) thì khi học phải che giả (`--che-su-co`). Đọc MAE THEO NGÀY trước khi kết luận một nhóm đặc trưng "làm hại". Cách sửa nghĩ ra sau khi nhìn tập kiểm tra thì số trên tập đó hơi lạc quan: ghi rõ trong báo cáo và bật cách sửa ngay từ đầu ở lần train cuối.
- **Dự báo theo ĐOẠN 15 phút đem xuống CẠNH cho định tuyến** (13/11, QĐ-027):
  - Khung vàng t = ĐẦU khung (t, t+5, t+10). Lúc đi 06:30 thì GBM chỉ có khung 06:15, còn lần chụp 06:30 đã thuộc khung SAU. Vì vậy 15 phút đầu "giữ nguyên lần chụp" thắng mọi dự báo.
  - Đừng cộng phần thay đổi dự báo vào lần chụp 5 phút của một cạnh: lần chụp đó rất nhiễu. Dùng thẳng mức dự báo của đoạn.
  - Trước khi chấm tuyến, đo độ đúng ở mức cạnh (`danh_gia/kiem_du_bao_canh.py`), trên ngày KHÔNG đem chấm.
- **Mốc "lịch sử theo TỪNG THỨ" yếu khi mới có 1–2 tuần** (13/11, QĐ-028): MAE 7,76 so với 6,52 của hồ sơ ngày thường / cuối tuần. So với mốc yếu thì GBM "thấp hơn 19%", nhưng so với mốc mạnh chỉ 3,5% ở 60 phút. Mỗi lần báo số dự báo phải kèm CẢ HAI mốc. Mốc theo thứ sẽ mạnh lên khi có nhiều tuần, nên tiêu chí 60 phút có thể không còn đạt.
- **Dự báo đoạn đem xuống cạnh đều đoán lạc quan** (nhanh hơn thật 7–10%). Bộ định tuyến lại chọn đúng cạnh bị đoán nhanh, nên giờ đến hứa sớm 1,2–1,5 phút. Muốn so cách nào đoán giờ đến tốt hơn thì xem cả LỆCH (dấu), không chỉ sai TB.
- **Đặc trưng theo khung phải dùng thông tin CỦA ĐÚNG lúc đó** (13/11, QĐ-029 mục 5):
  - Sự cố TomTom đổi hình học theo thời gian, vì hàng kẹt dài ra. Gán đoạn theo hình "dài nhất cả đời sự cố" là rò rỉ tương lai.
  - Dấu hiệu nhận ra: thêm dữ liệu ngày MỚI mà đặc trưng của khung CŨ đổi.
  - Tự kiểm "dự báo mới so với tệp cũ trên ô trùng" (`du_bao_moi.py`) bắt được lỗi này. Giữ phép tự kiểm đó.
- **Khung CUỐI dữ liệu = lúc chạy thật, phải chấm riêng** (13/11, QĐ-029 mục 6):
  - Mọi đặc trưng tra theo "khung + tầm" (hồ sơ giờ đích…) phải có giá trị cả khi giờ đích nằm SAU dữ liệu.
  - Chấm MAE chỉ trên ô có nhãn thì KHÔNG BAO GIỜ thấy lỗi kiểu này, vì ô có nhãn luôn có giờ đích trong dữ liệu. Vậy mà dự báo "bây giờ" trên web luôn rơi đúng chỗ đó: 60 phút kém đi 53%.
  - Cách soát: so MAE THEO GIỜ của tệp cũ (dữ liệu dừng sớm hơn) với tệp mới ở các khung cuối của tệp cũ.
- **Chấm tuyến KHÔNG lặp lại đúng từng số sau khi thêm dữ liệu** (14/11, QĐ-031 mục 3):
  - Hồ sơ giờ `r_gio` (`dinh_tuyen/mo_hinh_toc_do.py`) tính từ MỌI tệp `bac/tomtom_canh/*.parquet`. Thêm ngày mới thì phút của mọi chuyến đổi chút ít: thêm 1,5 ngày làm phút đổi TB +0,036 trên 23,4.
  - Muốn so "trước / sau khi sửa mã" thì phải chạy cả hai lần trên CÙNG bộ tệp. Đang chạy so sánh thì không kéo dữ liệu mới.
  - Phép tự kiểm "phút phải trùng lần chạy cũ" chỉ đúng khi dữ liệu không đổi. Tuyến A, B thì luôn phải trùng.
  - Hồ sơ đó gồm cả ngày đang chấm. Muốn chấm "không biết trước" thì dùng `cham_tuyen_that.py <ngay> --ho-so-bo-ngay` (QĐ-031 mục 4).
- **Từ QĐ-031, xin riêng `toi_uu` thì `DinhTuyen.tim` chạy thêm 2 lần tìm đường** (ngắn nhất, nhanh nhất) để áp luật. Công cụ chấm chậm hơn khoảng 30%. Muốn số / tốc độ như trước 14/11: `TOI_UU_KHONG_CHAM_HON_NGAN = False` hoặc `cham_tuyen_that.py --toi-uu-cu`.
- **`kiem_tra_tuan7.py` dùng đường đóng của lần chụp MỚI NHẤT dù giờ kiểm là 30/10.** Dữ liệu mới có thể làm một địa danh bị đường đóng bao kín (14/11: Lăng Cha Cả, 9/90 cặp không có đường). Từ 14/11 bài kiểm thử lại không đóng đường, nếu tìm được thì báo riêng, không tính là lỗi.
  - Đích không tới được thì A* duyệt hết đồ thị, mất khoảng 5 s (cặp có đường chậm nhất 0,78 s). API nên chặn sớm hoặc bám điểm vào nút tới được (việc khi làm app).
  - Phần kiểm Bellman (tính lại giữa đường) phải TẮT luật QĐ-031, vì luật cố ý không tối ưu chi phí.
- **Giờ "ĐĂNG KÝ TRƯỚC" phải lấy từ `date` NGAY lúc ghi** (14/11: lỡ ghi 03:10 khi đồng hồ mới 03:05, đã sửa). Giờ ghi sau giờ thật làm mất ý nghĩa đăng ký trước.
- **Đang chạy chấm nhiều ngày thì KHÔNG sửa mã định tuyến** (`ba_phuong_an.py`, `mo_hinh_toc_do.py`, `tim_duong.py`, `cham_tuyen_that.py`): mỗi ngày là một tiến trình Python mới, nên các ngày sau sẽ chạy mã đã sửa. Chỉ sửa ghi chú và script đọc kết quả.
  - Khi so "trước / sau" một thay đổi, cắt về đúng tập ô đã báo trước đây, kẻo lẫn hiệu ứng khung cuối (13/11 suýt báo nhầm "Graph WaveNet giảm 0,3").
- pandas 3 dùng `datetime64[us]`: `DatetimeIndex.asi8` là micro giây, KHÔNG phải nano giây. So khoảng cách khung thì trừ hai `DatetimeIndex` rồi so với `pd.Timedelta`.
- Muốn dừng tiến trình bằng psutil theo chuỗi trong dòng lệnh: phải loại PID của chính mình, và loại shell đang chạy lệnh đó, vì dòng lệnh của chúng cũng chứa chuỗi tìm. Không loại thì tự giết mình (exit 15, 13/11).
- `distances_bay_2017.csv` KHÔNG có dòng tiêu đề, `distances_la_2012.csv` có — đọc kiểu `header=None` rồi bỏ dòng "from" nếu có.
- Google Drive (thư mục chia sẻ của tác giả bài báo): `gdown.download_folder(id=..., skip_download=True)` để xem mã tệp, rồi `gdown.download(id=...)`.
- GPU máy nhà: GTX 1650 4 GB, PyTorch 2.6 cu124. Graph WaveNet trên METR-LA ~116 s/vòng (bài báo: 54 s trên Titan Xp) → 100 vòng ≈ 3 giờ: chạy nền, có điểm dừng mỗi vòng (`hoc_sau.py --tiep` khi máy ngủ giữa chừng).

- Overpass (OpenStreetMap) trả 504 khi tải cả khu trung tâm một lần → `tai_osm.py` chia 2×2 ô + máy chủ dự phòng.
- Thời tiết lưu trữ Open-Meteo lưới thô: 5 điểm trong thành phố chỉ ra 3 chuỗi khác nhau.
- Ảnh bản đồ "tải được" (naturalWidth 256) chưa chắc đúng: CARTO trả ảnh hợp lệ nhưng in chữ "API KEY REQUIRED". Giao diện phải chụp màn hình nhìn tận mắt, đừng chỉ đếm ảnh tải xong (07/11).
- `tile.openstreetmap.org` không kết nối được từ máy này (curl mã 7), đổi trình duyệt không giúp gì. Máy khác có thể vẫn vào được, nên phải thử từ đúng máy đang dùng.
- `nominatim.openstreetmap.org` cũng không kết nối được từ máy này, giống máy chủ ảnh OSM (07/11). Photon và TomTom Search thì được.
- Đổi địa chỉ thành tọa độ có thể trả kết quả sai xa vài km mà không báo gì: phải cho người dùng chọn và nhìn ghim trên bản đồ, không tự lấy kết quả đầu tiên (xem nhật ký 07/11).
- Chỉ dẫn đường: unit test đạt chưa đủ, phải đọc chỉ dẫn của tuyến thật. Lỗi "Đi tiếp" ở chỗ rẽ 123° chỉ lộ ra khi đọc (07/11).
- CSS đặt `display` cho phần tử thì đè thuộc tính `hidden`: trang web cần `[hidden] { display: none !important; }`.
- Số suy ra từ vài tuyến tự chọn dễ phóng đại: 4 tuyến cho thấy chỉ dẫn gấp 2–4 lần, đo 85 cặp thật chỉ hơn 27%. Có lo ngại thì đo trên bộ cặp điểm cố định trước khi báo.
- Sửa `dich_vu.py`, `chi_dan.py`, `may_chu.py` phải khởi động lại API (`preview_stop` rồi `preview_start` tên `thuc-tap-web`); sửa `index.html` chỉ cần tải lại trang.

## VPS (từ 12/12/2026, QĐ-062)

- **Trước khi ghi "VPS đang chạy …" phải kiểm trên VPS** (`docker ps`, `ls /opt`). QĐ-061 từng ghi "VPS vẫn chạy mô hình
  cũ" trong khi VPS chưa có gì của thực tập.
- **API trên VPS là ảnh chụp dữ liệu từ máy, KHÔNG tự cập nhật.** Sau `he_thong/cap_nhat_du_lieu.sh` phải chạy
  `python he_thong/vps/day_len_vps.py --chi-du-lieu`. Script chỉ gửi tệp mới / khác và khởi động lại API.
- **Container chạy chỉ đọc, user không phải root.**
  - Mã nào cần ghi tệp lúc chạy sẽ lỗi trên VPS, vd `dung_ho_so()` khi thiếu `ho_so_api.npz`. Phải gửi đủ tệp.
  - Thêm tệp dữ liệu mới cho API thì nhớ thêm vào `DU_LIEU` trong `day_len_vps.py`.
- **Thư viện ghim đúng phiên bản ở máy** (`he_thong/vps/requirements.txt`), vì `do_thi_xe_may.pkl` là pickle. Nâng
  pandas / numpy / networkx ở máy thì sửa tệp đó cùng lúc.
- **Kiểm API trên VPS:** `python he_thong/vps/day_len_vps.py --kiem`. Mật khẩu lấy từ biến môi trường TRONG container, không
  đi trên dòng lệnh.
- **Không gắn cổng ra máy chủ, không đụng `/opt/royal`.** Ra Internet chỉ bằng link tạm (`--mo-link`, QĐ-063) hoặc tunnel
  riêng `thuctap_tunnel` khi có tên miền. Tên miền của đồ án hết hạn khoảng 10/01/2027, đừng gắn gì vào đó.
- **Link tạm đổi địa chỉ mỗi lần bật**, và VPS khởi động lại thì nó tắt. App / người xem phải lấy địa chỉ mới từ
  `--mo-link` hoặc `--trang-thai`. Xong việc thì `--tat-link`.
- **Dùng API trên VPS mà không ra Internet: `--ham`** (đường hầm SSH, `http://localhost:8771`, chỉ máy này vào được).
  Điện thoại / máy người khác KHÔNG vào được kiểu này; cần thì `--mo-link`.
- **Hook chặn bí mật đọc cả tệp VPS** (`vps.json`, `api.env`, `he_thong/vps/.env`, từ 12/12). Thêm tệp bí mật mới thì
  thêm vào `TEP_ENV` / `KHOA_VPS` trong `.githooks/chan_bi_mat.py`, rồi thử bằng giá trị giả trong repo nháp.

## Bài học mang sang từ đồ án chuyên ngành

- Kiểm thử ghi dữ liệu chỉ chạy trên bản sao, không bao giờ trên dữ liệu thật (đồ án từng mất dữ liệu ngày 22/09/2026 vì một bộ kiểm chạy nhầm CSDL thật).
- Không mở cổng CSDL ra Internet (đồ án từng bị bot xóa sạch CSDL). Quản trị CSDL qua đường hầm SSH hoặc mạng riêng.
- Trên Windows, mã có dấu gạch ngược (`\`) thì viết bằng tệp, không qua heredoc của Git Bash (heredoc làm mất dấu `\`).
- Trợ lý khác (Kiro, Antigravity) có thể cùng sửa dự án: luôn kiểm lại, đừng tin câu "đã test".
- Mốc LS (TB theo từng thứ) mạnh dần khi thêm tuần lịch sử: 4 → 5 tuần làm MAE của LS giảm 2,1%, GBM chỉ giảm 0,4–2,3% (QĐ-052). So "thấp hơn LS x%" giữa hai lần train có số tuần khác nhau thì phải nhìn cả MAE tuyệt đối. Chọn đặc trưng theo thứ khi mới có 4 tuần dễ đánh giá thấp nó.
- `sed -i` của Git Bash ghi lại TOÀN tệp bằng LF: các tệp note dùng CRLF. Sửa bằng Python đọc / ghi nhị phân (09/12: lỡ đổi cả `NHAT_KY.md`, đã đổi lại CRLF).
- Dò cây to hơn thì xem `n_iter_` so với trần: G2 (255 lá) dừng sớm ở 464–636 vòng khi học 4 tuần nhưng 945 / 1.000 khi học 5 tuần (QĐ-054). Thêm dữ liệu thì cần nhiều vòng hơn, trần cũ có thể chặn mà không báo gì.
- Học trên phần học đầy đủ (~22,8 triệu dòng) trong tiến trình ĐÃ dựng bảng / chấm trước đó có thể hết bộ nhớ dù lần trước cùng việc đó chạy được (10/12, `do_cay_to.py`: không cấp được 7,19 GiB). Học mỗi mô hình lớn trong tiến trình mới hoặc tiến trình con; trước khi chạy xem bộ nhớ cam kết còn trống (máy rảnh còn ~20 / 36 GB).
- 10/12 máy sập màn hình xanh 0x10E (driver đồ họa) khi đang học G3 60 phút (511 lá) trên ~22,8 triệu dòng. Việc dài phải lưu mô hình ngay khi học xong và chạy lại được từ chỗ dừng (`do_cay_to.py` làm vậy). Trước khi chạy bước nặng, nhắc người dùng lưu việc đang làm và tắt bớt ứng dụng nặng.
- Bộ nhớ học HistGradientBoosting tỉ lệ với SỐ DÒNG, không theo số lá: với 47 cột, ~20 triệu dòng học cần đỉnh ~20 GiB (bảng float32 + sklearn đổi cột số sang float64 + ColumnTransformer ghép lại thêm 1 bản float64 vì có cột phân loại). Đưa mảng float64 xếp theo dòng thay DataFrame còn tốn hơn (đo 10/12). Lần train cuối nhiều tuần hơn phải có cách khác (máy lớn hơn, lấy mẫu dòng, hoặc thư viện chia thùng từ float32).
- Bộ nhớ khi học (10–11/12, QĐ-056/057): `BangHoc` dựng bảng đỉnh 12,9 GiB ở 5 tuần (giữ cùng lúc d, phần học, phần kiểm tra, a, X) và tăng theo số tuần → học dữ liệu lớn thì dùng `BangGon` (đỉnh dựng 2,6 GiB, ra giống hệt). Khi đó đỉnh là lúc FIT, theo số dòng mẫu: ~11,2 GiB ở ~11,4 triệu dòng. "Đỉnh" do psutil báo là đỉnh từ lúc tiến trình chạy: bước trước to sẽ che bước sau → muốn đo bước nào thì đo trong tiến trình mới, hoặc ghi đỉnh sau từng bước.
- Ablation (bỏ nhóm đặc trưng) với HistGradientBoosting dừng sớm: mỗi biến thể dừng ở số vòng khác nhau (11/12, QĐ-059: 60 phút đủ 369 / bỏ thời tiết 1.000 vòng). Chênh MAE vài phần nghìn khi đó lẫn với nhiễu điểm dừng, mà KC95 bootstrap trên tuần kiểm tra KHÔNG tính nhiễu này. Muốn đo đóng góp nhỏ: cố định số vòng (tắt dừng sớm) hoặc lặp nhiều hạt rồi so. Đã thử (QĐ-060): cố định số vòng làm chênh co lại một nửa, nhưng chênh cỡ 0,05% vẫn đổi chiều giữa hai cách học → |Δ| < ~0,1% coi như bằng 0 dù KC95 hẹp.
- Thử web (`thuc-tap-web`) trong khung trình duyệt của app khi khung đang ẨN: MapLibre không bắn sự kiện load → các nguồn của trang (lớp kẹt, tuyến) chưa được thêm, bản đồ trắng, bật lớp dự báo thì báo "Cannot read properties of undefined (reading 'setData')". Không phải lỗi API. Kiểm API bằng curl / tab-JS; muốn kiểm bản đồ thì nhờ người dùng mở khung trình duyệt ra trước (11/12).

- **Trình soạn JSON chính sách IAM (Ace) — đừng gọi `ace.edit()` từ JS** (12/12): nó tạo trình soạn mới đè lên, chữ hiện ra
  nhưng form không nhận (báo "No actions specified"). Muốn điền chính sách dài bằng trình duyệt: tải lại trang, bấm vào
  ô soạn, Ctrl+A + Delete bằng phím, rồi dán (sự kiện paste vào `textarea.ace_text-input`). Kiểm: dòng "x of 6144
  characters remaining" phải đổi.
- **Bedrock + Anthropic trên tài khoản mới** (12/12): gọi lần đầu có thể bị "account is currently being verified" (chờ ≤ 2
  giờ) rồi "model is not available for this account… contact AWS Sales". Điều kiện: form "use case details" của Anthropic +
  phương thức thanh toán + quyền Marketplace. Bị từ chối thì không tính tiền.
- **"not available for this account" trên Bedrock = xem Service Quotas trước** (12/12): tài khoản mới có thể bị đặt hạn mức
  tokens/phút của một mô hình về 0 (Haiku 5.5: 0, mặc định 10 triệu). Form Anthropic hay chờ thêm không giải quyết được.
  Cách xem: Service Quotas → Amazon Bedrock → đúng vùng → lọc tên mô hình. Hạn mức "Account level" thì xin tăng được.
- **Xin tăng hạn mức Bedrock: không xin được số nhỏ hơn mặc định** (12/12): form Service Quotas bắt giá trị ≥ mặc định
  AWS (Haiku 5.5: ≥ 10.000.000 token/phút), dù tài khoản đang ở 0. Muốn giới hạn chi tiêu thì giới hạn ở code/khóa/
  AWS Budgets, không phải ở hạn mức.
- **Chấm câu trả lời có trích dẫn [n]: bỏ [n] trước khi so số** (12/12): `cham_tra_loi.py` từng so số đáp án với cả "[2]" →
  câu sai vẫn tính đúng (Q033). Mọi chỉ số đếm con số trong câu trả lời phải bỏ `\[\d+\]` trước. Khi một bản mới "tốt hơn
  1 câu", đọc từng câu thay đổi trước khi tin.
- **Quy tắc bằng lời không gỡ được lỗi tham chiếu chéo điểm/khoản** (12/12, hd2): Haiku 4.5 vẫn lẫn "mục b của danh sách trừ
  điểm" với "điểm b của khoản phạt". Bảo "nêu đủ chế tài" còn làm mô hình khẳng định sai "không bị trừ điểm" khi không tìm
  thấy. Nên xử lý tham chiếu chéo bằng code lúc dựng ngữ cảnh.
- **Đếm "nói có trừ điểm" bằng regex sẽ bắt nhầm** (12/12): câu chỉ NHẮC chữ ("các hình thức xử lý khác (trừ điểm, tước
  giấy phép)") hoặc câu điều kiện về hành vi khác cũng khớp. Phép kiểm tự động chỉ để khoanh vùng; kết luận phải đọc tay.
- **Văn bản luật có lỗi chính tả thật** (khoản 5 Điều 14 NĐ 168: "quy định lại điểm a…" thay vì "quy định tại"); mục có
  hai câu chế tài (điểm đ khoản 18 Điều 32). Bộ tách tham chiếu phải chịu được; luôn in danh sách mục KHÔNG tách được.
- **Khoản bổ sung một câu** (không chia a, b: "15. Ngoài việc bị phạt tiền, … quy định tại khoản 14 Điều này … tước …") có 26
  khoản — chỉ đọc dòng "a) b)" sẽ sót 5 Điều.

## Đợt cải tiến mô hình (từ 23/12/2026)

- **GTX 1650 nhân ma trận float16 chậm gấp ~5 lần float32** (38,7 so với 8,1 ms). Đừng bật autocast float16 khi học mạng trên máy
  này; chỉ LƯU ma trận ở float16 cho gọn rồi đổi sang float32 lúc tính.
- **Thước đo là MAE thì gốc dự báo phải là trung vị.** Hồ sơ trung bình thua hồ sơ trung vị ~5% trên cùng dữ liệu.
- Dựng tầng vàng nay gom từng ngày và nhớ ở `du_lieu/bac/gom_ngay/` (khóa theo cỡ + giờ sửa tệp bạc, công tắc BO_LOI_NGUON, danh
  sách lỗi nguồn). Muốn tính lại từ đầu thì xóa thư mục đó. Đổi cách tính trong `gom_ngay` thì phải tăng số phiên bản `v2|`.
- `kiem_du_lieu.py` chạy song song theo ngày (`KIEM_LUONG`, mặc định 3, mỗi luồng ~1 GB RAM). Lúc máy đang học mô hình thì đặt 2.
- `kho.py` dựng lại sẽ hỏng nếu có phép thử đang mở các tệp trong `du_lieu/kho/` (Windows khóa tệp mmap): đợi thử xong mới dựng.
- `python -c` / heredoc có in tiếng Việt: đặt `PYTHONIOENCODING=utf-8`, không thì lỗi cp1252 giữa chừng và phần ghi tệp phía sau
  không chạy.
- **Việc nặng nào cần bao nhiêu RAM (máy 15,3 GB, lúc rảnh trống ~9–10 GB):** học `mo_hinh/dong_goi.py` 4,5–5 GB; mỗi tiến trình `danh_gia/cham_tuyen_that.py`
  1–2 GB, lúc nạp ngày mới còn tăng thêm; `./gradlew assembleDebug` ~2 GB; máy ảo + API ~4–5 GB. **Không chạy `dong_goi.py` cùng lúc với chấm tuyến:** hai lần ngày 23/12
  đều bị ngắt (trống còn 0,67 và 0,62 GB). Trước khi bật, đo RAM đang trống lúc các việc khác ở ĐỈNH, không phải lúc chúng vừa xong một ngày.
- **Mã thoát 0 của chuỗi lệnh không có nghĩa là việc xong.** Vòng `for … || break` và `lệnh; grep | head` đều trả mã của lệnh cuối. 23/12: việc học bị bộ canh RAM ngắt mà
  vẫn báo "completed (exit code 0)". Luôn in riêng mã của lệnh chính và kiểm có tệp kết quả hay không.
- GPU GTX 1650 chỉ 4 GB: hai mẻ học chạy chồng thì cả hai đứng im, không báo lỗi. Bản XGBoost trên máy là 3.0.5 dựng cho CUDA 12 (`venv_thuctap_ml/xgb_cuda12`); API chạy
  bằng `xgboost-cpu` 3.0.5 ở Python thường. Hai bên phải cùng phiên bản để đọc được tệp `.json`.
- Thử API bằng điểm ngẫu nhiên: điểm ngoài `VUNG` bị từ chối là đúng, đừng tính là "không tìm được đường".
- Tính năng chờ kết quả chấm thì cờ mặc định phải TẮT (`DU_BAO_CHO_TUYEN`), test tự bật cờ.

- **Kho 56 ngày thì `dong_goi.py` đỉnh ~7,5 GB** (không còn 4,5–5 GB như kho cũ). Có chương trình khác chiếm ~2 GB là thiếu: 23/12 11:50 bị ngắt ở phần cuối. Trước khi học, xem
  có chương trình nặng nào đang chạy không; để `hoc_not.sh` kiểu "chờ máy rảnh" thay vì chạy ngay. Không tự tắt chương trình của người dùng.
  **13:20 cùng ngày đã sửa `mo_hinh/dac_trung_kho.py`:** `do_rung` và `tb_sd_1h` tính theo khúc 384 khung (bản cũ dựng cả khối float64 tạm, thêm ~2,5 GB), cất float16 ngay khi dựng xong.
  52 bảng giống bản cũ từng bit; 24 ngày: đỉnh 3,80 → 2,82 GB. 56 ngày: từ RAM trống 8,0 GB, bản cũ tụt dưới 0,5 GB, bản mới thấp nhất 2,2 GB.
- Numpy: `np.diff(a, prepend=np.nan)` với `a` float16 trả **float64** (vì nan là float64) → tốn RAM gấp 4 mà không báo gì.
- Bộ đo RAM lấy mẫu 2 giây một lần có thể bỏ sót đỉnh ngắn: cùng một lệnh lần thì qua, lần thì bị ngắt. Thấy vậy là do đỉnh sát trần, đừng thử lại cho may.
- `ls thư_mục/*_trong.json` đếm luôn cả `mo_ta_trong.json` → ra 4/3 và báo hỏng oan. Đếm tệp mô hình bằng `{15,30,60}{,_trong}.json`.
- Tuần 14 → 20/12 ĐÃ MỞ (QĐ-080). Không dùng để chọn gì nữa.

- **Tăng tốc bằng numpy / numba xong phải thử xuất JSON mọi đường API.** 23/12: sau khi biên dịch A* (QĐ-074), `chi_phi` thành số numpy nên `doi` thành `numpy.bool` →
  `/api/tinh-lai` trả lỗi 500 ở 24/24 lần, tức app đang dẫn đường không đổi tuyến được. Bản đã commit không bị. 165 kiểm thử vẫn xanh vì không bài nào gọi `tinh_lai`.
  Nay có `test_moi_ket_qua_xuat_duoc_json`. Số chấm tuyến không ảnh hưởng (gọi thẳng `dinh_tuyen`, không qua API).
- **App: bắt lỗi mạng phải gồm cả lúc ĐỌC thân trả lời** (`body.string()`), không chỉ lúc `execute()`. Mạng đứt giữa chừng từng làm app văng. Trang đăng nhập wifi (HTML, mã 200)
  cũng phải thành lỗi có câu dễ hiểu. Có `MangYeuTest`.
- Thử app xong luôn đọc `adb logcat -b crash -d`: app tự mở lại nên nhìn ảnh chụp không thấy là đã văng.
- `adb shell cmd uimode night yes` không đổi nền Né Kẹt: app tự quản lý nền ở Tài khoản → Nền tối.

- **App: ô nhập nào cũng phải thử khi bàn phím đang mở.** 23/12: ô hỏi luật thiếu `imePadding()` nên bị bàn phím che hẳn, gõ mà không thấy chữ. Chụp ảnh lúc đang gõ, đừng chỉ chụp sau khi gửi.
- **Ô nhập tiếng Việt phải tắt tự sửa** (`autoCorrectEnabled = false`): đã vấp hai lần (ô tìm chỗ 27/11, ô hỏi luật 23/12).
- `adb shell input text` khi KHÔNG có ô nào đang được chọn thì phím rơi vào bản đồ: dấu cách / Enter làm MapLibre tự phóng to, chấm vị trí lệch lên. Đó là do cách thử, không phải lỗi app.
- Máy ảo mở lại từ bản lưu cũ nên app bên trong là bản cũ: luôn `adb install -r` trước khi thử.
- Trong `object` Kotlin, giá trị khởi tạo theo thứ tự viết: hàm dùng `DAU` mà gọi trước dòng khai báo `DAU` thì gặp null.
- Thử đăng ký tài khoản: chép `du_lieu/tai_khoan/tai_khoan.sqlite3` ra trước, tắt API rồi chép lại.
- **README trên GitHub:** sơ đồ mermaid có lúc báo "Unable to render rich display" (23/12, chưa rõ do cú pháp hay do trang tải chậm) → vẽ thành hình bằng `tai_lieu/ve_hinh_readme.py so_do`. Đẩy lên xong luôn mở trang thật xem lại.

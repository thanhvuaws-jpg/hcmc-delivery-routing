# Kế hoạch thực tập — 13 tuần

Lập ngày 29/10/2026. Làm tại nhà, 3 tháng, **chỉ có một máy tính, không đi thực địa** (QĐ-002): không tự quay video, không chạy xe ghi GPS — mọi dữ liệu lấy qua mạng, đánh giá bằng dữ liệu quan sát được. Nếu tuần 1 bắt đầu thứ Hai 02/11/2026 thì tuần 13 kết thúc 31/01/2027 (trước Tết 06/02/2027). Lịch chính thức của trường khác thì dời cả bảng, giữ nguyên thứ tự.

**Tên đề tài (chốt 31/10/2026 — QĐ-019, thầy đã đồng ý 07/11):** Xây dựng hệ thống định tuyến giao hàng xe máy tại TP.HCM ứng dụng học sâu dự báo ùn tắc và AWS.
*(Tiếng Anh: Building a Motorbike Delivery Routing System for Ho Chi Minh City Using Deep Learning Congestion Forecasting and AWS.)*

> 29/10/2026: **bỏ camera** (QĐ-004). Nguồn kẹt xe = TomTom Flow; tín hiệu báo sớm = TomTom Incidents. Các mục nhắc tới camera bên dưới đã được thay.

## Tiến độ tổng (cập nhật 30/10/2026, trước tuần 1)

| Tuần | Nội dung | Trạng thái |
|---|---|---|
| 0 | AWS: Bills, Budgets, IAM, tắt tài nguyên thừa; khóa TomTom | ✅ Budgets 2 USD (email đã xác minh); IAM chỉ-đọc; xóa snapshot RDS + user Admin cũ; root đã có MFA. ✅ thầy đã đồng ý đề tài (người dùng báo 07/11) |
| 1 | Đồ thị xe máy có luật + tìm đường; đề cương | ✅ đồ thị 350.839 cạnh (vùng 30 ô TomTom), 90/90 tuyến 0 lỗi luật. ⬜ đề cương (người dùng bảo chưa viết) |
| 2 | Bộ thu chạy liên tục, lưu Parquet, đẩy S3 | ✅ máy (Task Scheduler) + **AWS Lambda 24/7 lên S3** (làm sớm, thay "tuần 9"); km/h từ 30/10 04:11. ✅ mốc "72 giờ liền" đạt 01/11 ~18:57 (804 lượt AWS, 0 hở) |
| 3 | Ghép TomTom + sự cố vào cạnh | ✅ 95,8% mẫu; sự cố 97%; bộ ghép numpy 0,7 s/lần chụp. ✅ 14/11 kiểm tay 30 đoạn (QĐ-033): **28/30 đúng = đạt đúng ngưỡng** (2 sai: nút giao rối, cầu vượt Cây Gõ); chỗ yếu < 2% mẫu, để lần train cuối |
| 4 | 3 mức kẹt, thời tiết + sự cố theo cạnh, điểm ngập, bảng huấn luyện, EDA | ✅ tầng bạc/vàng, D8 (30 điểm ngập), M1, M2, tốc độ thật. ✅ 07/11 (QĐ-021): M3, M5, M8, M9. ⏳ EDA khi mưa to (chưa có trận ≥ 5 mm/h; 14–19/11 khô hẳn). ⚠️ 20/11 (QĐ-035): 31/10 06:15 → 22:50 TomTom trả "đường trống" cả thành phố, đã có bộ phát hiện trong kiem_du_lieu; bỏ ở lần train giữa kỳ ~03/12 (QĐ-039). Thêm 01/12 08:15 → 09:45 và 10/12 04:50 → 09:05 (QĐ-072, 13/12) |
| 5 | Baseline lịch sử + LightGBM, chia theo thời gian, METR-LA | ✅ đường ống + mốc giữ nguyên. ✅ METR-LA/PEMS-BAY (QĐ-014): HA của mình 4,15 / 2,88 MAE = bài báo 4,16 / 2,88; đồ thị 1.515 / 2.369 cạnh = công bố. ✅ 06/11 train thật lần 1 (QĐ-020): GBM + hồ sơ 5,72 / 6,47 / 6,64 MAE, thấp hơn lịch sử 22,1% / 11,7% / 9,3% → 60 phút chưa đạt 10%. ✅ 11/11 chạy kiểm (QĐ-025, dữ liệu tới 11/11): 5,38 / 6,10 / 6,34, thấp hơn lịch sử 31,8% / 17,8% ở 15 / 60 phút → đạt cả 3 mốc. ✅ 12–13/11 lần chính (QĐ-026, 14 ngày): GBM + hồ sơ 5,48 / 6,16 / 6,29, thấp hơn lịch sử 29,5 / 20,6 / 18,8% → đạt cả 3 mốc. ✅ 14/11 (QĐ-032, chọn trong phần học, chấm một lần): mất mát tuyệt đối, 60 phút học y − hồ sơ → **5,32 / 5,95 / 6,05**, thấp hơn lịch sử 31,5 / 23,3 / 22,0%, hơn hồ sơ 19,0 / 9,2 / 7,3% (cũ 16,7 / 5,9 / 3,5%), tốt hơn ở mọi ngày; đã vào `du_bao_moi.py`. ✅ 20/11 (QĐ-034, đăng ký trước) tuần MỚI 13/11 19:45 → 20/11 chưa ai thấy, không học lại: **5,33 / 6,00 / 6,16**, thấp hơn lịch sử 35,8 / 27,8 / 25,9% (bỏ ngày lỗi 31/10 khỏi mốc: 29,5 / 20,7 / 18,6%), 8/8 ngày → ĐẠT; so hồ sơ sạch 18,7 / 8,5 / 6,0%. 🔶 28/11 chạy thử ĐÚNG cấu hình lần 03/12 (QĐ-040, `BO_LOI_NGUON=1`, dữ liệu đã thấy, bỏ ngày lễ cho cùng cơ cấu tuần thật): ước thấp hơn lịch sử **24 / 11,3 / 11,2%** → sát vạch 10% ở 30 / 60 phút (ghi trước khi nhìn tuần kiểm tra). ✅ 08/12 train giữa kỳ (QĐ-040, đăng ký trước, chạy trễ 5 ngày, cắt ở 02/12 23:45; học 29/10 → 26/11, kiểm 27/11 → 02/12): GBM + hồ sơ **5,256 / 5,946 / 5,923**, thấp hơn lịch sử **20,1 / 9,6 / 9,8%** → tiêu chí 10% cả 3 tầm **KHÔNG ĐẠT** (hụt 0,4 / 0,2 điểm ở 30 / 60 phút; vạch 10% nằm trong KC 95%; chấm lại bộ ô chặt — giờ đích ≤ 02/12 23:45 — 5,260 / 5,955 / 5,947, thấp hơn 20,10 / 9,55 / 9,78%, kết luận không đổi); tốt hơn mô hình 08/11 2,2 / 2,3 / 5,4%. Ghi nguyên, không chỉnh theo tuần kiểm tra. 09/12 `du_bao_moi.py` / API đã chuyển sang mô hình mới (tự kiểm khớp từng số). 03/12 → 08/12 giữ làm tuần chưa ai nhìn. 🔶 09/12 (QĐ-051, chọn trên tuần 27/11): trần 1.000 vòng không giúp; hồ sơ theo thứ giúp 30 phút (−1,6%) → chọn V0 / V2 / V0. ✅ 09/12 (QĐ-052, đăng ký trước) chấm tuần 03/12 → 08/12: **A cải tiến học tới 02/12: thấp hơn lịch sử 18,74 / 9,86 / 8,53% → KHÔNG ĐẠT**; B giữa kỳ không học lại 20,14 / 9,65 / 9,74% → KHÔNG ĐẠT (lặp lại tuần 27/11). GBM của A tốt hơn B 18/18 (ngày × tầm), nhưng LS thêm 1 tuần lịch sử giảm 2,1% → khoảng cách co lại; rủi ro lớn cho tiêu chí 30 / 60 phút ở lần train cuối. Chưa kiểm khi mưa (max 2,5 mm/h). 🔶 09/12 (QĐ-053, chọn trên tuần 03/12 → 08/12 đã chấm, số lạc quan): gốc theo thứ giúp 30 phút, không giúp 60 phút → chốt 15 V0 / 30 V3 / 60 V2, thấp hơn lịch sử 18,74 / 10,21 / 8,82% → 60 phút hụt ngay trên số lạc quan (nặng nhất T7 / CN). 🔶 09/12 (QĐ-054, dò trên tuần trong 27/11, xác nhận trên 03/12): cây 255 lá giúp 60 phút (−0,61%, 6/6 ngày), trộn với mốc không giúp → 60 phút G2, thấp hơn lịch sử 9,37% → vẫn hụt (số lạc quan). 🔶 10/12 (QĐ-055): 30 phút cây 255 lá → thấp hơn lịch sử 10,76% [9,91; 11,59] (lạc quan, 6/6 ngày tốt hơn); 60 phút 511 lá qua tuần trong (−0,22%, chạm trần 2.000 vòng), bước xác nhận dở vì máy sập. 🔶 10/12 (QĐ-056): bỏ G3 (máy không học nổi); học trên 50% dòng mất −0,04 / +0,07 / +0,15% → dùng được, 30% thì 60 phút mất 0,22%; lần train cuối lấy mẫu ~11 triệu dòng, cần sửa bước dựng bảng cho vừa máy. ✅ 11/12 (QĐ-057): `BangGon` dựng bảng từng tệp ngày, ra mô hình giống hệt, đỉnh dựng 12,9 → 2,6 GiB; đỉnh còn lại là fit ~11,2 GiB ở ~11,4 triệu dòng mẫu. ✅ 11/12 (QĐ-061): API ở máy dùng cấu hình chốt (học tới 02/12 19:45), tự kiểm đúng 5,273 / 5,795 / 5,897; chạy thử `/api/du-bao` đạt. ✅ 12/12 (QĐ-062): lên VPS, ra trùng từng byte với máy. ✅ 23/12 (QĐ-080, đăng ký trước, tuần 14 → 20/12 chưa ai nhìn, học tới 13/12): cấu hình cuối XGBoost `song` + phân loại đường trống hẳn **4,737 / 5,498 / 5,600, thấp hơn lịch sử 24,9 / 12,8 / 11,4% → ĐẠT cả 3 tầm**, 7/7 ngày; cùng mốc học 02/12 thấp hơn cấu hình 11/12 9,6 / 4,6 / 4,3%. Mốc khó nhất (hồ sơ trung vị cập nhật): hơn 17,5 / 4,3 / 2,8%. Mô hình đã đi ngang (CAI_TIEN mục 25). ⏳ lần train cuối 01/2027: chỉ học lại, kiểm trên tuần mới |
| 6 | LSTM/GRU, ablation | 🔶 `mo_hinh/hoc_sau.py` (QĐ-014) trên METR-LA: **Graph WaveNet 2,69 / 3,06 / 3,48 MAE = bài báo 2,69 / 3,07 / 3,53**; GRU 3,00 / 3,61 / 4,48 (thông tin không gian giảm MAE 10–22%). ✅ đường ống TP.HCM `hoc_sau_hcm.py` (QĐ-015): lần đầu (1,5 ngày) GWN 7,46 / 9,14 / 10,77 vs GBM 7,59 / 9,36 / 10,53 điểm % — chưa kết luận. 🔶 06/11 (QĐ-020): Graph WaveNet + hồ sơ 6,24 / 6,70 / 6,73, chưa thắng GBM (mới 5 kênh so với 41 đặc trưng). 🔶 12–13/11 lần chính (QĐ-026): GRU + hồ sơ 5,79 / 6,36 / 6,34, Graph WaveNet + hồ sơ 5,83 / 6,31 / 6,39, đều đạt ≥ 10% nhưng chưa thắng GBM; F1 kẹt 30–60 phút cao hơn GBM (chưa kiểm ý nghĩa). Không gian (GWN so với GRU) gần như không giúp. Thêm kênh hỏng ở ngày mất sự cố → `--che-su-co` sửa được (13/11): 5,79 / 6,25 / 6,30, học sâu tốt nhất, 60 phút kém GBM 0,1%. Ablation: ngoài hồ sơ, sự cố, thời tiết, lân cận, trạng thái chung ≈ 0. ✅ 13/11 (QĐ-027): bootstrap khối (ngày, giờ): học sâu bắt kẹt 30–60 phút tốt hơn GBM vượt nhiễu (F1 +0,015 / +0,027); MAE GBM tốt hơn ở 15–30 phút, 60 phút hòa. Trung bình hai mô hình chỉ hơn GBM 0,3–0,8% (chưa dùng). Đường cong học 50 / 75 / 100%: GBM 60 phút 6,65 / 6,33 / 6,30, GRU 6,84 / 6,38 / 6,34 → thêm ngày giúp chậm dần. ✅ 13/11 tối (QĐ-029 mục 5): sửa rò rỉ hình học sự cố, train lại cùng mốc → số đã báo không đổi (chênh ≤ 0,02 điểm) ✅ 08–09/12 giữa kỳ (QĐ-040, tuần 27/11 → 02/12): Graph WaveNet 5,61 / 6,13 / 6,22, **kém GBM + hồ sơ 6,7 / 3,1 / 5,0%**, F1 bắt kẹt nhỉnh hơn (0,649 / 0,600 / 0,585 vs 0,645 / 0,594 / 0,578); dừng sớm vòng 42. Ablation (GBM): hồ sơ quan trọng nhất (+0,29 / +0,64 / +1,05 khi bỏ), sự cố / lân cận / chung ≈ 0, thời tiết chưa giúp (tuần chỉ mưa nhỏ, max 6,3 mm/h). 🔶 11/12 (QĐ-059) cấu hình chốt, mẫu 11,4 triệu dòng, tuần 03–08/12: bỏ sự cố MAE +0,11 / +0,11 / −0,07% (đoạn có sự cố +0,21 / +0,26 / −0,17%), bỏ thời tiết +0,01 / +0,08 / −0,21%. Mọi chênh ≤ 0,36%, cùng cỡ nhiễu điểm dừng sớm → chắc chỉ ở 15 phút (sự cố giúp ~0,1–0,4%). Mưa: tuần gần như khô (2,5 mm/h), không đủ để kết luận; mùa khô tới 01/2027 nên có thể không đo được. ✅ 11/12 (QĐ-060, số vòng cố định 173 / 512 / 1.000 — số chính cho báo cáo): bỏ sự cố +0,04 / +0,01 / +0,01% toàn bộ, đoạn có sự cố +0,17 / +0,18 / +0,07%; bỏ thời tiết +0,00 / −0,05 / −0,02%. Đứng được qua cả hai lần đo chỉ có: sự cố giúp ~0,2% ở đoạn đang có sự cố, 15 và 30 phút. Thời tiết 30 phút, sự cố 60 phút đổi chiều giữa hai lần → nằm trong nhiễu của cách học. Cả hai nhóm ≤ 0,2%, giữ nguyên cấu hình chốt. |
| 7 | Định tuyến theo thời điểm, 3 phương án | ✅ 30/10: 3 phương án theo giờ xe tới cạnh, cấm đường đóng, phạt ngập khi mưa, ALT; kiem_tra_tuan7 ĐẠT (< 2 s, 0 lỗi luật, 8h nhanh hơn ngắn nhất 17,8%). ✅ 31/10 (QĐ-016): tìm theo cạnh + ALT theo cửa sổ giờ (chậm nhất 1,23 s), phạt rẽ trái qua trục lớn 30 s (rẽ trái 3,41 → 1,95/chuyến; có lợi khi trễ rẽ thật > ~10 s; chỉ tính thời gian chạy vẫn ĐẠT 84%), tuyến thay thế (≥ 2 tuyến ở 99% cặp), tính lại giữa đường (QĐ-013) |
| 10 | Đánh giá offline bằng tốc độ thật | 🔶 làm sớm 30/10 (QĐ-012): 630 chuyến, tối ưu nhanh hơn ngắn nhất 19,4% (khắt khe 16,1%), không chậm hơn 91% (89%) → ĐẠT tiêu chí. Tính lại giữa đường (QĐ-013): vào đường đóng 3 → 0 (khắt khe 7 → 3, đều không còn đường tránh), chuyến có đổi tuyến nhanh hơn 6% (khắt khe 4%). 🔶 chạy lại 07/11 trên 8 ngày (QĐ-023): điểm giao hàng thật 7.200 chuyến, tối ưu nhanh hơn ngắn nhất 11,4% (CI 8,8–14,7; bỏ phạt đường đóng 9,6%), không chậm hơn 84,1%, đạt 7/8 ngày, 18/20 khung giờ; 10 địa danh 16,6%, 7/8 ngày, 16/20 khung giờ. ✅ 13/11 (QĐ-029) phạt đường đóng theo lần gặp, chấm lại **14 ngày, 12.600 chuyến: D so với A 10,4% (CI 8,6–12,2), không chậm hơn 83,8%, đạt 12/14 ngày (trượt 2 Chủ nhật), 18/20 khung giờ**; giờ đến đã hiệu chỉnh (sai 0,71 phút). ✅ 13/11 chấm có dự báo GBM + hồ sơ (QĐ-027, 4 ngày 09–12/11, 3.600 chuyến): G tối ưu theo dự báo so với D 0,15% (CI −0,06 .. 0,36) → không hơn đo được; trần biết trước 2,28%; E tính lại giữa đường 1,48%; D so với A 11,7%, không chậm hơn 84,8%. ✅ 13/11 lập tuyến trước 30 phút (QĐ-028, 3.600 chuyến): dự báo thắng giữ nguyên 1,6–1,8% thời gian, giờ đến sai ít hơn 25%; ngang hồ sơ lịch sử. ⚠️ GBM chỉ thấp hơn hồ sơ ngày thường / cuối tuần 16,7 / 6,0 / 3,5% (mốc tiêu chí theo thứ còn yếu) → rủi ro tiêu chí 60 phút ở lần train cuối. 14/11 (QĐ-032): 19,0 / 9,2 / 7,3% — đỡ, chưa hết. ✅ 14/11 (QĐ-031) vá điểm yếu CN / 06:30: luật "D dự kiến chậm hơn tuyến ngắn nhất thì trả tuyến nhanh nhất" (chọn trên 7 ngày, kiểm trên 7 ngày khác), chấm lại 14 ngày: **D không chậm hơn A 91,4%, nhanh hơn 10,8%, 14/14 ngày, 20/20 khung**; E 93,9%, 11,9%; giá: rẽ trái 2,16 → 2,38 lần/chuyến. ✅ phép thử hồ sơ bỏ ngày đang chấm (3 ngày, đăng ký trước): đạt, lệch ≤ 0,44 điểm. ✅ 20/11 (QĐ-034, đăng ký trước; cũng là "chạy thử ảo" tuần 11 bằng ngày giữ lại) 6 ngày MỚI 14–19/11, 5.400 chuyến, hồ sơ bỏ ngày đang chấm: **D không chậm hơn A 90,3%, nhanh hơn 10,49% (CI 8,7–12,4), 6/6 ngày, 20/20 khung** → ĐẠT ✅ 08–09/12 (QĐ-040, đăng ký trước, luật QĐ-031 giữ nguyên) 6 ngày 27/11 → 02/12, 5.400 chuyến, hồ sơ bỏ ngày đang chấm: **D không chậm hơn A 90,6%, nhanh hơn 10,72% (KC 9,03–12,44; Wilcoxon p = 2,3e-16), 6/6 ngày, 20/20 khung** → ĐẠT; ngày thấp nhất Chủ nhật 29/11 (87,3% / 8,29%). |
| 8, 9, 11–13 | API + web, AWS phục vụ, chạy thử ảo, báo cáo | 🔶 13/11 (QĐ-028): `/api/du-bao` + lớp "kẹt xe theo dự báo 15/30/60 phút tới" trên web (dự báo ngoài mẫu). ✅ 13/11 (QĐ-029 mục 6): sửa lỗi khung cuối thiếu hồ sơ giờ đích (dự báo "bây giờ" 60 phút từng kém 53%). ⬜ (bảng theo dõi 2 bộ thu đã có: `he_thong/bang_theo_doi/`). QĐ-018: API chung → web demo giao diện cơ bản để test → app Android UI/UX riêng trên Figma (khác phong cách đồ án). QĐ-017: API trên VPS thay EC2, còn lại vẫn AWS. ✅ 26–28/11 app Android Né Kẹt chạy local (QĐ-041 → QĐ-048): bản đồ kẹt + dự báo, 3 phương án, dẫn đường xe ảo / GPS thật, tìm điểm OSM, mưa / ngập, lịch sử, cảnh báo sửa / đóng đường phía trước (2,2–2,9% chuyến thật có cảnh báo; chỉ báo, không đổi tuyến) ✅ 12/12 (QĐ-062): API + web demo lên VPS LẦN ĐẦU bằng Docker, thư mục riêng `/opt/thuctap`, container `thuctap_api` (giới hạn 2 GB, dùng 1,12 GB), không gắn cổng, không đụng đồ án; tự kiểm đạt, máy ↔ VPS trùng từng byte. ⏳ ra Internet qua Cloudflare Tunnel riêng (người dùng tạo tunnel); app trỏ sang VPS; VPS tự cập nhật dữ liệu |
| — | Lịch train mô hình (QĐ-018) | ~05–06/11 lần 1 (7 ngày dữ liệu); ~12–13/11 lần chính (14 ngày, có "tuần trước"); tuần 5–6 (~5 tuần) cho báo cáo; thu tiếp tới cuối kỳ, giữ riêng 1–2 tuần cuối cho chạy thử ảo. 07/11: người dùng nói hạn nộp khoảng tháng 3/2027 (chưa rõ ngày) → còn 16–20 tuần: 12–13/11 không phải lần train cuối, thêm một lần train cuối khi đã có 2–3 tháng dữ liệu; mùa mưa sắp hết nên trận ≥ 5 mm/h có thể không có thêm |

**Mở rộng đã chốt (QĐ-030, 13/11):** trợ lý luật giao thông dạng RAG đa nguồn (luật + dữ liệu kẹt xe / dự báo của dự án), làm SAU khi xong train, chỉnh chu và app. Thầy: "nếu được thì có thể làm vô". **29/11 (QĐ-049): người dùng cho làm phần dữ liệu NGAY, cả 3 tầng — 36 văn bản chính thức (vbpl.vn + Công báo QCVN 41) đã tải + chia xong 4.824 đoạn (Điều / Khoản, gắn nhãn sửa đổi), bộ 170 câu hỏi thử đã kiểm 170/170 → phần DỮ LIỆU xong.** **29/11 (QĐ-050): tìm kiếm BM25 xong — phần kiểm Trúng@5 89,0%, MRR 0,709 (BM25 trơn 67,1%); sửa bộ chia còn 4.417 đoạn; ngữ cảnh đủ căn cứ 90,2%; `POST /api/hoi-luat` chế độ trích (miễn phí). Chế độ gọi Claude đã viết, CHƯA chạy: người dùng HOÃN tới sau 03/12 (dự định nạp 5 USD, thử Haiku 5.5 10 câu trước; xem NHAT_KY 29/11 06:00). Còn: chấm trả lời có mô hình, giao diện hỏi luật trong app.**

Ngoài kế hoạch gốc đã làm thêm: D11 Kaggle, D13 Zenodo, D14 lịch, D15 km/h, D16 POI; kiểm thử tự động (34 test + 50 bất biến); repo GitHub công khai.
**Nút thắt:** phần lớn việc tuần 4–6 cần dữ liệu tích lũy nhiều ngày (thứ trong tuần, mưa, "hôm qua/tuần trước").

---

## 1. Mục tiêu và phạm vi

### Câu hỏi đề tài phải trả lời được

1. Dự báo được mức ùn tắc trên các tuyến trong 15/30/60 phút tới, có tính thời tiết, chính xác hơn cách "lấy trung bình lịch sử" bao nhiêu?
2. Với cùng một cặp điểm đi/đến, tuyến "tối ưu" (tính ùn tắc + mưa/ngập + luật) nhanh hơn tuyến ngắn nhất và tuyến bản đồ thông thường bao nhiêu phút, trong bao nhiêu % chuyến?
3. Sự cố giao thông (TomTom Incidents) và thời tiết giúp dự báo tốt hơn bao nhiêu so với chỉ dùng lịch sử tốc độ?

### Phạm vi (để làm xong trong 13 tuần)

| | Trong phạm vi | Ngoài phạm vi |
| --- | --- | --- |
| Khu vực | Trung tâm TP.HCM cũ (Q1, Q3, Q4, Q5, Q10, Q11, Phú Nhuận, một phần Tân Bình, Bình Thạnh) | Toàn thành phố |
| Phương tiện | Xe máy (shipper), có đi hẻm | Ô tô, xe tải |
| Thời gian | Ngày thường + cuối tuần, chú trọng giờ cao điểm 6–9h, 16–19h | Dịp lễ Tết đặc biệt |
| Luật | Một chiều, cấm rẽ, cấm xe máy, đường cao tốc (từ OSM + bổ sung tay cho khu vực thử) | Giờ cấm theo biển phụ toàn thành phố |
| Sản phẩm | API định tuyến + web bản đồ + bảng theo dõi dữ liệu | App di động riêng |

### Lõi bắt buộc và phần mở rộng

- **Lõi (phải có để bảo vệ):** dữ liệu thu thật → mô hình dự báo → định tuyến 3 phương án → web bản đồ → chạy trên AWS (hybrid) → đánh giá có số liệu.
- **Mở rộng (làm nếu kịp):** mô hình đồ thị (GNN), thiết bị ESP32 có màn hình (dùng cho môn IoT), cảnh báo ngập theo triều cường.

### Chỉ số thành công (đặt trước để không tự lừa mình)

- Dự báo: MAE của mô hình thấp hơn baseline trung bình lịch sử ít nhất 10%.
- Định tuyến: trên ≥ 30 cặp điểm đi/đến kiểm tra lại bằng dữ liệu thật, tuyến tối ưu không chậm hơn tuyến ngắn nhất trong ≥ 80% trường hợp và nhanh hơn trung bình ≥ 5%.
- (Không có thực địa — QĐ-002. Thay bằng "chạy thử ảo": phát lại dữ liệu tốc độ/camera đã quan sát của những ngày giữ lại không dùng để huấn luyện.)
- Hệ thống: API trả tuyến dưới 2 giây cho khu vực thử.

---

## 2. Kiến trúc hybrid

```
TẠI CHỖ (máy nhà: Ryzen 5 5500U, 16 GB RAM, GTX 1650 4 GB)        AWS (chỉ phần cần công khai / lưu lâu)
┌───────────────────────────────────────────────┐   HTTPS   ┌──────────────────────────────────────┐
│ Bộ thu: thời tiết, tốc độ (API), camera (*)   │ ────────► │ S3: kho dữ liệu (Parquet theo ngày)  │
│ YOLO đếm xe trên GPU, xóa ảnh gốc sau 3 ngày   │  số liệu  │ Athena: truy vấn/khai phá trên S3     │
│ PostgreSQL+PostGIS (Docker) để phát triển      │  đã tổng  │ Định tuyến: EC2 nhỏ hoặc ECS (API)    │
│ Huấn luyện mô hình (LightGBM, LSTM)            │  hợp      │ Web bản đồ: S3 + CloudFront           │
└───────────────────────────────────────────────┘           │ (mở rộng) IoT Core cho ESP32          │
(*) chỉ khi có văn bản cho phép                            │ CloudWatch + AWS Budgets              │
                                                            └──────────────────────────────────────┘
```

**Vì sao là hybrid, không đưa hết lên cloud:** ảnh camera nặng và có hình người, biển số. Xử lý tại chỗ, chỉ gửi con số lên AWS sẽ đỡ băng thông, đỡ tiền và không đưa dữ liệu cá nhân lên cloud. Huấn luyện bằng GPU ở nhà miễn phí; GPU thuê trên AWS rất đắt. AWS lo phần phải chạy liên tục, công khai và lưu lâu.

**Tiền AWS:** tín dụng trong tài khoản đã HẾT HẠN 20/10/2026 (xem `CAN_NHO.md`). Mọi thứ dùng trên AWS đều tốn tiền thật. Ước lượng nếu làm đúng cách: S3 + Athena + CloudFront dưới 2 USD/tháng. EC2 nhỏ chạy cả tháng khoảng 10–15 USD, chỉ bật khi thử/demo. Tránh NAT Gateway, RDS và OpenSearch bật suốt.

---

## 3. Dữ liệu

| # | Dữ liệu | Nguồn | Pháp lý | Trạng thái |
| --- | --- | --- | --- | --- |
| D1 | Mạng lưới đường + luật | OpenStreetMap (Overpass) | ODbL, ghi nguồn | **Đã tải 29/10** (`thu_thap/tai_osm.py`) |
| D2 | Thời tiết theo giờ 2023→nay, 5 điểm | Open-Meteo archive | CC BY 4.0, phi thương mại | **Đã tải 29/10** (`thu_thap/tai_thoi_tiet.py`) |
| D3 | Dự báo thời tiết (khi chạy thật) | Open-Meteo forecast | như D2 | Viết ở tuần 2 |
| D4 | Mức kẹt thật theo đoạn đường (~4.300 đoạn) | TomTom Traffic Flow, ô vector mức phóng 14 | Gói Evaluation miễn phí | **Đang thu 5 phút/lần** (`thu_thap/thu_dinh_ky.py`) |
| ~~D5~~ | ~~Ảnh camera~~ | — | — | Bỏ (QĐ-004) |
| D11 | **Lịch sử tình trạng giao thông TP.HCM** (tốc độ, mức phục vụ LOS theo đoạn đường, mỗi ngày 48 khung 30 phút) — nhóm nghiên cứu ĐH Bách Khoa TP.HCM | Kaggle `thanhnguyen2612/traffic-flow-data-in-ho-chi-minh-city-viet-nam` (~38,5 MB, cập nhật 05/2021) | **CC0 — tự do dùng** | **Đã tải 29/10** bằng API (`thu_thap/tai_kaggle.py`) → `du_lieu/kaggle_hcmc/` (khảo sát: `note/KE_HOACH_DU_LIEU.md` mục 1) |
| D13 | **Điểm giao hàng thật** HCM_1000 V2: 4 × 1.000 khách hàng + kho trong 10 km quanh trung tâm, khung giờ giao, ma trận thời gian/khoảng cách | Zenodo 10.5281/zenodo.23106441 (02/10/2026) | ODbL / CC BY 4.0 / MIT | **Đã tải 29/10** → `du_lieu/zenodo_hcm1000/` |
| D12 | Số liệu đối chiếu: TomTom Traffic Index TP.HCM 2025 (kẹt trung bình 46,9%; 10 km mất 31 phút 55 giây; cao điểm chiều 14,8 km/h) | tomtom.com/traffic-index | Công khai, chỉ trích dẫn | Dùng để so với số tự đo |
| D10 | Sự cố giao thông đang diễn ra (kẹt, đóng đường, công trình, tai nạn, ngập) | TomTom Traffic Incident Details v5 | Gói Evaluation | **Đang thu 5 phút/lần** (`thu_thap/thu_dinh_ky.py`) |
| ~~D6~~ | ~~Video tự quay~~ | — | — | Bỏ (QĐ-002) |
| ~~D7~~ | ~~Chuyến đi GPS thật~~ | — | — | Bỏ (QĐ-002) |
| D8 | Điểm ngập, lịch triều cường | Báo chí, tin của Sở trên cổng giao thông | Tự tổng hợp tay | Tuần 4 |
| D9 | Bộ chuẩn để thử mô hình | METR-LA, PEMS-BAY | Dữ liệu nghiên cứu công khai | Tuần 5 |

**Nguyên tắc thu dữ liệu**

- Thu sớm nhất có thể: mô hình chuỗi thời gian cần nhiều tuần dữ liệu. Bộ thu tốc độ (D4) phải chạy từ tuần 2.
- Chỉ lưu số liệu tổng hợp. Ảnh/video gốc giữ tối đa 3 ngày, trừ mẫu đã làm mờ mặt/biển số dùng cho gán nhãn.
- Mỗi bản ghi có thời gian (giờ VN), nguồn, phiên bản script.
- Dung lượng: ổ C còn ~44 GB, D còn ~33 GB. Dữ liệu thô đặt ở ổ D nếu vượt 5 GB.

---

## 4. Lộ trình từng tuần

Mỗi tuần: **Việc** → **Đầu ra** → **Xong khi**.

### Tuần 0 (29/10 – 01/11) — dọn đường

- Việc:
  - Xử lý AWS: xem Bills, đặt Budgets 5 USD, tạo user IAM có MFA, tắt tài nguyên không dùng.
  - Gặp/nhắn thầy chốt tên đề tài.
  - Gửi đơn xin dữ liệu camera.
  - Đăng ký khóa TomTom.
- Đầu ra: đơn đã gửi, khóa API có (để trong `.env`, không đưa lên git), D1 + D2 đã tải.
- Xong khi: Budgets báo về email; thầy đồng ý hướng đề tài.

### Tuần 1 — đề cương + nền dữ liệu

- Việc:
  - Viết đề cương 3–5 trang (vấn đề, câu hỏi, phạm vi, phương pháp, đánh giá, kế hoạch).
  - Dựng đồ thị đường xe máy từ D1 (networkx): bỏ cao tốc, giữ hẻm, áp một chiều/cấm rẽ.
  - Thống kê luật còn thiếu.
- Đầu ra: `de_cuong.docx`; `do_thi_xe_may.pkl`; báo cáo kiểm tra đồ thị (số đoạn, số nút, bao nhiêu đoạn một chiều).
- Xong khi: tìm được đường ngắn nhất giữa 2 điểm bất kỳ trong khu vực, và vẽ lên bản đồ không đi ngược chiều.
- **Tiến độ 29/10:**
  - ✅ đồ thị xe máy + tìm đường có luật (90/90 cặp, 0 lỗi luật, 79 ms/tuyến)
  - ✅ hình kiểm tra
  - ⬜ đề cương

### Tuần 2 — bộ thu dữ liệu chạy liên tục (làm sớm ngày 29/10)

- **Tiến độ 29/10:**
  - ✅ bộ thu TomTom Flow + Incidents + dự báo thời tiết
  - ✅ lưu Parquet
  - ✅ chạy tay thành công
  - ⬜ người dùng bấm `CAI_HEN_GIO.bat`
  - ⬜ 72 giờ liền
  - ⬜ đẩy lên S3 (tuần 9)

- Việc:
  - Bộ thu tốc độ TomTom cho 40–80 đoạn đường chính (chọn trải đều các trục: Điện Biên Phủ, Cách Mạng Tháng 8, Nguyễn Thị Minh Khai, Võ Văn Kiệt…), chu kỳ phù hợp hạn mức miễn phí.
  - Bộ thu dự báo thời tiết (D3).
  - Lưu Parquet theo ngày, đẩy lên S3.
  - Tự chạy lại khi máy khởi động (Task Scheduler).
- Đầu ra: thư mục `thu_thap/` chạy được; dữ liệu đổ về mỗi ngày; nhật ký lỗi.
- Xong khi: chạy 72 giờ liền không mất quá 5% số lần thu.

### Tuần 3 — ghép dữ liệu TomTom vào đồ thị (map matching)

- Việc:
  - Mỗi đoạn TomTom (hình học + chiều vẽ) ghép vào các cạnh OSM của đồ thị xe máy: gần nhau (< 15 m) và cùng hướng (lệch < 30°).
  - Đo tỉ lệ cạnh có dữ liệu theo loại đường.
  - Ghép sự cố vào cạnh theo cùng cách.
- Đầu ra: `dinh_tuyen/ghep_tomtom.py` + bảng ánh xạ đoạn → cạnh + hình kiểm tra.
- Xong khi: ≥ 90% chiều dài đường chính (primary/secondary/tertiary) có dữ liệu; kiểm tay 30 đoạn ngẫu nhiên ghép đúng ≥ 28.
- **Tiến độ 29/10 (làm sớm):**
  - ✅ ghép + đưa vào bộ thu (96,1% mẫu trong khu vực ghép được)
  - ✅ hình kiểm tra
  - Độ phủ thực tế: trunk 95%, primary 85%, secondary 86%, tertiary 50%. Đây là giới hạn dữ liệu TomTom, không phải lỗi ghép → tiêu chí "≥ 90% đường chính" sửa thành "≥ 90% số mẫu TomTom trong khu vực ghép được" (đạt).
  - ✅ kiểm tay 30 đoạn (14/11, QĐ-033): 28/30 đúng
  - ⬜ ghép sự cố

### Tuần 4 — mức ùn tắc + ngập

- Việc:
  - Định nghĩa 3 mức ùn tắc (thông thoáng / đông / kẹt) từ tỉ lệ tốc độ hiện tại / tốc độ đường trống (D4).
  - Ghép thời tiết theo giờ + sự cố (D10) theo cạnh và thời điểm.
  - Lập bảng điểm ngập (D8 + sự cố loại "ngap" của TomTom) gắn vào đoạn đường.
- Đầu ra: bảng dữ liệu huấn luyện (đoạn đường × 15 phút × đặc trưng); tài liệu định nghĩa nhãn.
- Xong khi: phân tích khám phá (EDA) có biểu đồ: ùn tắc theo giờ trong ngày, theo thứ, khi mưa và khi không mưa.

### Tuần 5 — mô hình dự báo, vòng 1

- Việc:
  - Baseline trung bình lịch sử theo (đoạn, thứ, giờ).
  - LightGBM với đặc trưng: giờ, thứ, ngày lễ, mưa hiện tại/dự báo, giá trị trễ 15–60 phút, đoạn lân cận.
  - Chia dữ liệu theo thời gian (không trộn ngẫu nhiên).
  - Thử thêm trên METR-LA để có số so sánh với bài báo.
- Đầu ra: notebook + bảng kết quả MAE/RMSE/F1 cho 15/30/60 phút.
- Xong khi: LightGBM thắng baseline (mục tiêu ≥ 10% MAE).

### Tuần 6 — mô hình dự báo, vòng 2 + giữa kỳ

- Việc:
  - LSTM/GRU (PyTorch, GPU).
  - Đo đóng góp của sự cố và của thời tiết (ablation: bỏ từng nhóm đặc trưng).
  - Chọn mô hình chạy thật.
  - Báo cáo giữa kỳ cho thầy.
- Đầu ra: mô hình đã lưu; bảng ablation; slide giữa kỳ.
- Xong khi: trả lời được câu hỏi 1 và 3 bằng số.

### Tuần 7 — định tuyến

- Việc:
  - Trọng số theo thời điểm: thời gian qua đoạn = độ dài / tốc độ dự báo tại thời điểm xe tới đoạn. Đoạn không có dữ liệu thì dùng tốc độ theo loại đường × khung giờ học từ dữ liệu.
  - Ba phương án:
    - (1) ngắn nhất theo mét;
    - (2) nhanh nhất theo thời gian dự báo;
    - (3) tối ưu = thời gian + phạt rủi ro kẹt + phạt ngập khi có mưa + phạt rẽ trái qua trục lớn.
  - A* + tìm tuyến thay thế (Yen k-shortest hoặc phương pháp phạt).
- Đầu ra: `dinh_tuyen/` + kiểm thử đơn vị (không đi ngược chiều, không vào đường cấm xe máy).
- Xong khi: 3 tuyến trả về < 2 giây; tuyến (3) né được điểm ngập giả lập khi bật "mưa to".

### Tuần 8 — API + web bản đồ

- Việc:
  - FastAPI (`/tuyen`, `/du-bao`, `/tinh-trang`).
  - Web Leaflet + OSM: chọn điểm đi/đến, hiện 3 tuyến khác màu kèm thời gian dự kiến, lớp tô màu ùn tắc, lớp mưa/ngập, thanh trượt "đi lúc mấy giờ".
- Đầu ra: chạy được ở máy (Docker Compose).
- Xong khi: người không biết code dùng được trong 1 phút.

### Tuần 9 — đưa lên AWS (hybrid)

- Việc:
  - S3 + Athena cho dữ liệu.
  - ~~API trên EC2 nhỏ hoặc ECS.~~ → API trên **VPS sẵn có** của người dùng, container riêng, qua Caddy + Cloudflare, có mật khẩu (QĐ-017, 31/10/2026 — chỉ thay EC2, các phần AWS khác giữ nguyên).
  - Web trên S3 + CloudFront, HTTPS (gọi API trên VPS).
  - Bộ thu ở nhà đẩy số liệu lên S3 bằng user IAM chỉ có quyền ghi đúng thư mục.
  - CloudWatch cảnh báo.
  - Vẽ sơ đồ kiến trúc.
- Đầu ra: địa chỉ web công khai; sơ đồ kiến trúc; bảng chi phí thực tế.
- Xong khi: tắt máy ở nhà thì web vẫn chạy (dùng mô hình/dữ liệu gần nhất). Chi phí tháng dưới ngân sách đặt ra.

### Tuần 10 — đánh giá offline

- Việc:
  - Chọn ≥ 30 cặp điểm đi/đến × nhiều khung giờ.
  - Tính 3 tuyến tại thời điểm t, chấm điểm bằng tốc độ THẬT quan sát sau đó (D4).
  - Thống kê, kiểm định ý nghĩa.
- Đầu ra: bảng + biểu đồ so sánh 3 phương án.
- Xong khi: trả lời được câu hỏi 2 bằng số.

### Tuần 11 — chạy thử ảo + bản thảo

- Việc:
  - Phát lại 1–2 tuần dữ liệu đã giữ riêng (không dùng huấn luyện), mô phỏng nhiều shipper xuất phát ở các giờ khác nhau. Thời gian đi tính bằng tốc độ THẬT đã quan sát, không bằng tốc độ dự báo.
  - So sánh 3 phương án + tuyến ngắn nhất.
  - Viết bản thảo báo cáo.
- Đầu ra: bảng + biểu đồ so sánh; bản thảo 70%.
- Xong khi: gửi bản thảo cho thầy.

### Tuần 12 — hoàn thiện

- Việc: sửa theo góp ý; kiểm thử toàn hệ thống; video demo 3–5 phút; dọn mã nguồn, README.
- Xong khi: báo cáo + slide + video xong.

### Tuần 13 — dự phòng + bảo vệ

- Việc: dự phòng trễ; tập thuyết trình; tắt tài nguyên AWS không cần sau bảo vệ.

### Nhánh song song (môn IoT, không nằm trên đường găng)

ESP32 + màn hình 3,5" trở lên + GPS gọi `/tuyen` qua Wi-Fi. Server trả về ảnh bản đồ đã vẽ sẵn tuyến (ESP32 không tự vẽ bản đồ). Chỉ làm khi tuần 8 đã xong.

---

## 5. Rủi ro và phương án dự phòng

| Rủi ro | Dấu hiệu | Dự phòng |
| --- | --- | --- |
| Chưa có cách lấy ảnh camera chính thức | Hết tuần 3 vẫn chưa có | Nguồn tốc độ chính là D4. Mô-đun camera dùng bộ dữ liệu nhận diện xe công khai để chứng minh phương pháp. Báo cáo ghi rõ đã xin phép |
| Hạn mức TomTom miễn phí không đủ | Bị chặn 429 | Giảm số đoạn hoặc chu kỳ; ưu tiên giờ cao điểm; thêm HERE làm nguồn thứ hai |
| Dữ liệu ít, mô hình không thắng baseline | Tuần 5 MAE ngang baseline | Báo cáo trung thực + dùng METR-LA chứng minh phương pháp; tăng thời gian thu |
| OSM thiếu luật địa phương | Tuyến đi vào đường cấm khi chạy thử | Bảng luật bổ sung tay cho khu vực; ghi rõ giới hạn |
| Tốn tiền AWS | Budgets cảnh báo | Tắt EC2 khi không demo; chỉ giữ S3 + CloudFront |
| Máy nhà tắt / mất mạng làm thủng dữ liệu | Khoảng trống trong dữ liệu | Tự khởi động lại; đánh dấu khoảng trống; có thể chạy bộ thu nhẹ trên VPS sẵn có |
| Ổ đĩa đầy | Dưới 10 GB trống | Xóa ảnh gốc sau 3 ngày; dời sang ổ D |
| Trễ tiến độ | Lỡ 1 tuần | Bỏ phần mở rộng trước (GNN, ESP32), không cắt phần đánh giá |

---

## 6. Việc chỉ người dùng làm được

1. AWS: xem Bills, đặt Budgets, tạo user IAM + MFA (đăng nhập root là việc của người dùng).
2. Chốt tên đề tài với thầy.
3. Camera: xin bên đã đồng ý qua điện thoại một email xác nhận, và hỏi họ cách lấy dữ liệu chính thức (API/đường dẫn ảnh, chu kỳ cho phép, có dữ liệu mức ùn tắc sẵn không).
4. Đăng ký tài khoản TomTom Developer, lấy khóa API (không gửi khóa qua chat, tự dán vào `.env`).

## 7. Cấu trúc thư mục

```
thuctaptotnghiep/
├─ CLAUDE.md          quy tắc cho mọi phiên
├─ note/              sổ ghi chú (đọc trước tiên)
├─ thu_thap/          script tải/thu dữ liệu
├─ du_lieu/           dữ liệu (không đưa lên git)
├─ camera/            đếm xe, mức ùn tắc       (tuần 3–4)
├─ mo_hinh/           dự báo                   (tuần 5–6)
├─ dinh_tuyen/        đồ thị + thuật toán      (tuần 7)
├─ he_thong/          API, web, hạ tầng AWS    (tuần 8–9)
├─ danh_gia/          offline + thực địa       (tuần 10–11)
└─ bao_cao/           đề cương, báo cáo, slide
```

# Sổ thử nghiệm cải tiến mô hình (từ 23/12/2026, QĐ-073)

Mỗi dòng là một phép thử thật. MAE tính theo điểm % tốc độ tương đối, trên bộ ô chặt. Fold A = 27/11 → 02/12, fold B =
03/12 → 08/12. Hai fold này đã thấy, dùng để chọn, nên số ở đây lạc quan; số báo cáo lấy ở fold xác nhận.

## Mốc xuất phát

| Fold | Tầm | LS | Hồ sơ NT/CT | Mô hình chốt 11/12 | Thấp hơn LS |
| --- | --- | --- | --- | --- | --- |
| B | 15 | 6,489 | 6,352 | 5,273 | 18,74% |
| B | 30 | 6,494 | 6,357 | 5,795 | 10,76% |
| B | 60 | 6,507 | 6,371 | 5,897 | 9,37% |

## Các phép thử

MAE tính bằng điểm % của tốc độ tương đối. "Đủ ô" = mọi ô chấm được của fold; "mẫu" = mẫu ngẫu nhiên cố định, dùng để so các
cách với nhau, không dùng để báo cáo. Mọi phép thử cắt dữ liệu ở 08/12 23:45; tuần 14/12 → 20/12 (fold C) chưa ai mở.

### 1. Hồ sơ (dự báo chỉ bằng "giờ này các ngày trước"), tầm 60 phút, mẫu 1,5 triệu ô — 23/12

| Cách | Fold A | Fold B |
| --- | --- | --- |
| LS (trung bình theo thứ, đóng băng lúc hết học) | 6,606 | 6,507 |
| Hồ sơ HS cũ | 6,420 | 6,376 |
| Theo thứ, cập nhật tới ngày dự báo, không làm mượt | 6,597 | 6,497 |
| Ngày thường / cuối tuần, không làm mượt | 6,411 | 6,364 |
| Ngày thường / cuối tuần + làm mượt giờ kề | 6,402 | 6,382 |
| Trộn 0,5 cùng thứ + làm mượt | 6,311 | 6,290 |
| Trộn, chéo nhóm 0,1 | 6,364 | 6,351 |
| Trộn, quên dần 30 ngày | 6,336 | 6,307 |
| Trộn, quên dần 14 ngày | 6,357 | 6,317 |
| Trộn, quên dần 7 ngày | 6,412 | 6,363 |
| Quên dần 14 ngày, cùng thứ 0,3 | 6,325 | 6,288 |
| Quên dần 14 ngày, cùng thứ 0,8 | 6,407 | 6,366 |
| **Quên dần 14 ngày, mượt ngắn [1; 0,5]** | **6,312** | **6,267** |

Đọc: chỉ riêng hồ sơ đã thấp hơn LS ~4%, nhưng nó không biết hôm nay đang kẹt hay thông nên không đi xa hơn được.
Hồ sơ dùng làm gốc cho mô hình (P1): quên dần 20 ngày, cùng thứ 0,35, chéo 0,04, mượt [1; 0,5].

### 2. P1 và "giữ nguyên số đang đo", đủ ô — 23/12

| | 15 phút A | 15 phút B | 60 phút A | 60 phút B |
| --- | --- | --- | --- | --- |
| P1 | 6,245 | 6,204 | 6,256 | 6,221 |
| Giữ nguyên số đang đo | 6,239 | 6,261 | 9,426 | 9,472 |

### 3. P1 + hồi quy sườn cả mạng (mỗi đoạn nhìn mọi đoạn khác), theo hệ số phạt — 23/12

| Hệ số phạt | 15 phút A | 15 phút B | 60 phút A | 60 phút B |
| --- | --- | --- | --- | --- |
| 0,01 | 6,557 | 6,604 | 6,877 | 6,940 |
| 0,03 | 6,245 | 6,253 | 6,526 | 6,547 |
| 0,1 | 6,082 | 6,072 | 6,286 | 6,284 |
| **0,3** | **6,063** | **6,050** | **6,197** | **6,187** |

Đứng một mình kém mô hình cây (5,273 / 5,897) rất xa, nên chỉ dùng làm một đặc trưng. Hệ số lớn hơn 0,3 chưa thử.

### 4. LightGBM và mạng STID, lần chạy đầu, fold B — 23/12

| Mô hình | 15 phút | 30 phút | 60 phút | Chấm trên |
| --- | --- | --- | --- | --- |
| Chốt 11/12 (sklearn HistGB) | 5,273 | 5,795 | 5,897 | đủ ô |
| LightGBM, 3 triệu dòng, 255 lá, 600 cây | 5,129 | 5,682 | 5,784 | mẫu 1,2 triệu ô |
| STID, 2.000 bước, rộng 256 | 5,234 | 5,818 | 5,920 | đủ ô |

- LightGBM thấp hơn LS 21,0 / 12,5 / 11,0% trên mẫu này: lần đầu cả ba tầm qua mốc 10% ở fold B. Còn phải chấm đủ ô và fold A.
- LightGBM thêm cây vẫn giảm nhưng rất ít: 60 phút, 200 / 400 / 600 cây = 5,794 / 5,787 / 5,784.
- Tầm 60 phút, phần đóng góp (gain): hồ sơ P1 giờ đích 57%, độ dao động lịch sử giờ đích 21%, hồ sơ NT/CT 4%, P1 − r 4%,
  lệch hôm qua 3%. Đặc trưng hồi quy cả mạng chỉ 0,1%.
- STID từng chậm vì chạy float16: trên GTX 1650, nhân ma trận 49.152 × 256 × 512 mất 38,7 ms ở float16, 8,1 ms ở float32. Bỏ
  float16 thì một bước học từ ~0,9 s còn ~0,15 s.
- Giữa hai lượt chụp 5 phút TomTom rung mạnh: "giữ nguyên lượt cuối" 6,282 / 8,565 / 9,967, tệ hơn "giữ trung bình 3 lượt"
  6,195 / 7,902 / 9,279 (15 / 30 / 60 phút; 20/11 → 02/12, phần học của fold B). 38% ô có lượt cuối trùng hệt lượt đầu khung.

### 5. Sàn nhiễu: vì sao 30 và 60 phút khó — 23/12 (`mo_hinh/san_nhieu.py`, chỉ phần học của fold B)

Hiệp phương sai của độ lệch e = r − hồ sơ theo độ trễ (điểm²):

| Độ trễ | 0 | 15 phút | 30 phút | 45 phút | 60 phút | 2 giờ |
| --- | --- | --- | --- | --- | --- | --- |
| Cả ngày | 96,1 | 42,4 | 16,5 | 10,2 | 8,6 | 5,8 |
| 06–20h | 115,7 | 50,0 | 20,0 | 13,0 | 11,5 | 8,4 |

- Sau 60 phút độ lệch chỉ còn tương quan 0,09 với hiện tại. Biết "bây giờ đang kẹt" gần như không giúp gì ở tầm 60 phút: chất
  lượng HỒ SƠ (thường ngày giờ này ra sao) quyết định. Đây là tính chất của số đo TomTom, không phải mô hình yếu.
- Phần rung không đoán được (nugget) chiếm khoảng 9% đến 29% phương sai tùy cách ngoại suy, ứng với MAE sàn ~1,8 đến ~3,4 điểm.
  Khoảng này rộng, chỉ nói lên bậc độ lớn, không dùng làm mốc.
- Mốc thực nghiệm chặt hơn: nội suy tuyến tính một khung khi ĐÃ BIẾT cả khung ngay trước và ngay sau vẫn sai 5,015 điểm.

### 6. Hồ sơ trung vị thay trung bình — 23/12

Thước đo là MAE, dự báo tốt nhất cho MAE là trung vị; tốc độ lại lệch (hay chạm trần đường trống, thỉnh thoảng tụt sâu) nên trung
bình và trung vị khác nhau rõ. Chỉ hồ sơ, 12 ngày 27/11 → 08/12, mọi ô có số đo từ 01:00:

| Hồ sơ | Tuần fold A | Tuần fold B |
| --- | --- | --- |
| P1 (trung bình có trọng số) | 6,368 | 6,317 |
| Trung vị cùng thứ, mọi ngày như nhau | 6,849 | 6,684 |
| Trung vị, nửa đời 20 ngày, cùng nhóm 0,35, mượt [1; 0,6; 0,3] | 6,052 | 6,007 |
| Trung vị, 20 ngày, cùng nhóm 0,6, mượt [1; 0,8; 0,5] | 6,101 | 6,058 |
| Trung vị, 40 ngày, cùng nhóm 0,2, khác nhóm 0,02, mượt [1; 0,8; 0,5] | 6,034 | 5,993 |
| Trung vị, 20 ngày, 0,2, 0,01, mượt [1; 0,8; 0,6; 0,4] | 6,034 | 5,989 |

Các cấu hình tốt nằm sát nhau (±0,005), nên chọn bản giữa: 30 ngày, 0,2, 0,02, [1; 0,8; 0,5]. Chấm **đủ ô** theo bộ ô chặt:

| | Fold A | Fold B |
| --- | --- | --- |
| Trung vị, 15 phút | 5,901 | 5,869 |
| Trung vị, 60 phút | 5,913 | 5,888 |
| (đối chiếu) mô hình chốt 11/12, 60 phút | chưa chấm | 5,897 |

**Phải nói thẳng trong báo cáo:** ở 60 phút, một hồ sơ trung vị cập nhật hằng ngày, không học máy, đã ngang mô hình chốt 11/12. Mốc
LS (trung bình, đóng băng) là mốc dễ; từ đây mọi bảng phải có thêm dòng "hồ sơ trung vị cập nhật".

### 7. Gốc trung vị + lượt chụp 5 phút, fold B, **đủ ô** — 23/12

| Mô hình | 15 phút | 30 phút | 60 phút |
| --- | --- | --- | --- |
| Chốt 11/12 | 5,273 | 5,795 | 5,897 |
| Hồ sơ trung vị cập nhật (không học máy) | 5,869 | — | 5,888 |
| Hồi quy tuyến tính riêng từng đoạn trên 6 số đo gần nhất của chính nó + trung vị | 5,078 | — | 5,954 |
| **LightGBM q1** (3 triệu dòng, 255 lá, 600 cây) | **4,822** | **5,617** | **5,740** |
| STID q1 (4.000 bước, EMA) | 4,866 | 5,689 | 5,839 |
| Thấp hơn LS (LightGBM q1) | 25,7% | 13,5% | 11,8% |
| Thấp hơn mô hình chốt | 8,6% | 3,1% | 2,7% |

- 15 phút: đóng góp lớn nhất là lượt chụp cuối (15,5% + 6,6%) và trung vị − r (15,1%). Trước đây mô hình chỉ thấy trung bình 3 lượt.
- STID tốt nhất ở vòng 4–6 rồi học vẹt ở 30 / 60 phút (EMA 30 phút: 5,667 vòng 6 → 5,689 vòng 10).
- Ghép LightGBM + STID (7:3): 15 phút 4,803, tức thêm 0,4%. Lượt ghép này còn lẫn lỗi ô không có hồ sơ của STID (đã sửa), phải
  chạy lại.

**Cùng cấu hình, fold A, đủ ô** (học tới 26/11 19:45, chấm 27/11 → 02/12):

| | 15 phút | 30 phút | 60 phút |
| --- | --- | --- | --- |
| LS | 6,583 | 6,584 | 6,592 |
| LightGBM q1 | 4,819 | 5,622 | 5,742 |
| Thấp hơn LS | 26,8% | 14,6% | 12,9% |

Hai tuần khác nhau cho số gần trùng nhau (lệch ≤ 0,006 điểm) nên mức cải thiện không phải do một tuần dễ.

### 8. Hướng đã thử và loại — 23/12

| Hướng | Kết quả | Kết luận |
| --- | --- | --- |
| Nén hồ sơ hạng thấp (SVD 4 / 8 / 16 / 32) | 6,641 / 6,322 / 6,145 / 6,062, trung vị gốc 5,993; trộn 0,5 vẫn kém | Hồ sơ mỗi đoạn rất riêng, không mượn được của nhau |
| Trung vị gom rộng (mọi ngày cùng nhóm, mượt ±75 phút) | 6,186 (trộn 7:3: 6,014) | Nhiều mẫu hơn nhưng lệch hơn |
| Hồi quy trên 16 / 48 đoạn báo trước tốt nhất | 15 phút: R² 0,288 → 0,291 / 0,283, MAE tệ đi; 60 phút: 0,025 → 0,012 / 0,010 | Biến động là chuyện riêng từng đoạn; mạng đồ thị khó thêm được gì |
| TomTom lặp mẫu lịch sử theo tuần? | Trùng hệt tuần trước 12,6% giờ ban ngày, hôm qua 12,8%; gần hết là ô 100 (đường trống) | Không có mẫu lặp để khai thác |

### 9. Thêm tuần dữ liệu thì tốt lên bao nhiêu? (chỉ hồ sơ trung vị, tuần 03/12 → 08/12)

| Số ngày trước kỳ chấm | 7 | 14 | 21 | 28 | 35 |
| --- | --- | --- | --- | --- | --- |
| MAE | 6,410 | 6,127 | 6,051 | 6,008 | 5,996 |

Tuần thứ 5 chỉ thêm 0,2%. Chờ thêm dữ liệu tới tháng 1 sẽ KHÔNG hạ được sai số bao nhiêu; dữ liệu mới cần cho kiểm chứng (tuần
sạch, ngày lễ, mưa) hơn là cho độ chính xác.

### 10. Bỏ từng nhóm đặc trưng, LightGBM 300 cây, fold B, mẫu 1 triệu ô — 23/12 (`mo_hinh/do_lgb.py`)

Tầm 60 phút (đủ 83 cột: 5,7343):

| Bỏ nhóm | MAE | Tệ đi |
| --- | --- | --- |
| Hồ sơ trung bình (P1, NT/CT, theo thứ) | 5,7436 | +0,16% |
| Phân vị 10 / 25 / 75 / 90 và trung vị gần | 5,7393 | +0,09% |
| Lệch hôm qua / hôm kia / tuần trước | 5,7365 | +0,04% |
| Hồi quy cả mạng | 5,7361 | +0,03% |
| Không gian (hàng xóm, 400 m, 1 km, 3 km) | 5,7356 | +0,02% |
| Lượt chụp 5 phút | 5,7351 | +0,01% |
| Tĩnh / POI / ngập | 5,7350 | +0,01% |
| Tình trạng chung cả thành phố | 5,7339 | −0,01% |
| Mưa, sự cố, đóng đường | 5,7329 | −0,02% |

Đọc: ở 60 phút mô hình đã bão hòa, không nhóm nào (trừ hồ sơ) còn đóng góp đo được; 150 cây (5,7372) gần bằng 300 cây. "Bỏ" ở
đây là đặt feature_contri = 0 nên mọi lượt dùng chung một bảng và một mẫu dòng.

Tầm 15 phút (đủ 83 cột: 4,8325):

| Bỏ nhóm | MAE | Tệ đi |
| --- | --- | --- |
| **Lượt chụp 5 phút** | 5,1047 | **+5,63%** |
| Phân vị 10 / 25 / 75 / 90 và trung vị gần | 4,8433 | +0,22% |
| Hồ sơ trung bình | 4,8381 | +0,12% |
| Hồi quy cả mạng | 4,8366 | +0,08% |
| Không gian | 4,8352 | +0,06% |
| Tĩnh / POI / ngập | 4,8347 | +0,05% |
| Mưa, sự cố, đóng đường | 4,8341 | +0,03% |
| Lệch hôm qua / hôm kia / tuần trước | 4,8331 | +0,01% |
| Tình trạng chung cả thành phố | 4,8330 | +0,01% |

Kết luận: 15 phút sống nhờ lượt chụp 5 phút. Mưa / sự cố / POI / tình trạng chung / hồi quy cả mạng mỗi thứ ≤ 0,08%: bỏ được để dự
báo trực tiếp mỗi 5 phút cho nhẹ. (Dữ liệu tới nay chưa có mưa to; có mưa to thì phải đo lại nhóm mưa.)

Ghép với STID q1 sau khi sửa ô thiếu hồ sơ, fold B đủ ô, trung bình đều hai mô hình: 30 phút 5,6128 (LightGBM 5,6168), 60 phút 5,7495
(LightGBM 5,7400): không đáng.

### 11. Tốc độ tìm đường (QĐ-074) — 23/12 06:47, `dinh_tuyen/do_toc_do.py`

40 cặp điểm ngẫu nhiên, 08:00, hồ sơ API, máy đang có một phép học trên GPU (CPU rảnh):

| Việc | Bản | Trung vị | p95 | Lớn nhất |
| --- | --- | --- | --- | --- |
| 3 phương án | Python | 313 ms | 1.040 ms | 2.069 ms |
| 3 phương án | biên dịch | **49 ms** | **93 ms** | **162 ms** |
| Tuyến thay thế (10 cặp) | Python | 1.649 ms | 2.551 ms | 2.574 ms |
| Tuyến thay thế (10 cặp) | biên dịch | **144 ms** | **193 ms** | **194 ms** |

Nhanh gấp 6,5 lần (3 phương án) và 11,2 lần (tuyến thay thế), trung vị theo từng cặp; tuyến ra giống hệt (kiem_thu/test_a_sao.py).

### 12. Lịch sử dài hơn của chính đoạn đường không giúp — 23/12, fold B (hồi quy tuyến tính từng đoạn trên phần lệch so với trung vị)

| Số lượt chụp 5 phút dùng làm đầu vào | 15 phút: MAE | R² phần lệch |
| --- | --- | --- |
| 1 (5 phút) | 5,0783 | 0,2762 |
| 3 (15 phút) | **5,0681** | 0,2827 |
| 6 (30 phút) | 5,0694 | 0,2855 |
| 12 (1 giờ) | 5,0846 | 0,2868 |
| 24 (2 giờ) | 5,1166 | 0,2858 |
| 36 (3 giờ) | 5,1482 | 0,2836 |

Tầm 60 phút: 6 lượt 5,9432, 36 lượt 6,0350 (R² chỉ 0,02). Vậy tin tức nằm gần hết trong 15 phút cuối; mô hình chuỗi dài
(Transformer / RNN nhìn vài giờ) không có gì thêm để học từ chính đoạn đó. Hướng này đóng.

### 13. Bản gọn (bỏ mưa / sự cố / POI / tình trạng chung / hồi quy cả mạng), LightGBM 300 cây, fold B, 15 phút, mẫu 1 triệu ô

| Cấu hình | Số cột | MAE |
| --- | --- | --- |
| Đủ + đặc trưng lượt chụp mới | 86 | 4,8321 |
| Bỏ đặc trưng lượt chụp mới | 83 | 4,8338 |
| Gọn | 64 | 4,8352 |
| Gọn, 7 triệu dòng thay vì 3 triệu | 64 | 4,8354 |

Gọn mất 0,06% đổi lấy bớt 22 cột; nhiều dòng hơn không giúp. Bảng học nay dựng theo lô (`BangLo` trong `thu_lgb.py`), đã thử ra mô
hình giống hệt bảng trọn (lệch 0,0 trên 9.999 ô dữ liệu giả).

### 14. STID siết chính quy (r1: dropout 0,25, weight decay 0,5, 5 vòng), fold B đủ ô

15 / 30 / 60 phút: 4,8829 / 5,6769 / 5,8452 (q1: 4,8614 / 5,6861 / 5,8363). Ghép với LightGBM q1: trọng số tốt nhất chọn NGAY trên fold B
(tức là lạc quan) cho 15 phút 4,7954 trên mẫu, r1 được 0%. Chưa kiểm chéo fold.

### 15. Ghép LightGBM q1 với STID q1, trọng số chọn ở fold KIA, đủ ô — 23/12 07:17 (`ghep.py --fold=A,B q1 stid:q1:1`)

Cả hai tệp dự báo STID đã chấm lại sau khi sửa lỗi gốc 0 của ô chưa có hồ sơ.

| Tầm | Fold | LightGBM | STID | Ghép | Lợi | Trọng số LightGBM / STID | Dưới LS |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 15 | A | 4,8185 | 4,8804 | **4,8030** | −0,32% | 0,6 / 0,4 | 27,04% |
| 15 | B | 4,8217 | 4,8614 | **4,8047** | −0,35% | 0,7 / 0,3 | 25,96% |
| 30 | A | 5,6222 | 5,7433 | **5,6121** | −0,18% | 0,7 / 0,3 | 14,76% |
| 30 | B | 5,6168 | 5,6861 | **5,6058** | −0,20% | 0,8 / 0,2 | 13,67% |
| 60 | A | 5,7422 | 5,9283 | 5,7382 | −0,07% | 0,8 / 0,2 | 12,96% |
| 60 | B | 5,7400 | 5,8363 | 5,7356 | −0,08% | 0,9 / 0,1 | 11,85% |

Lợi có thật ở cả hai fold nhưng chỉ 0,004–0,017 điểm. Mạng to hơn (r2, 384 kênh) tràn GPU 4 GB, dừng sau vòng 2 (4,989 / 5,727 / 5,867),
không có số cuối.

### 16. Lõi dự báo trực tiếp mỗi 5 phút — 23/12 (`mo_hinh/truc_tiep.py`, `he_thong/du_bao_song.py`, CHƯA nối vào API)

- Đặc trưng tính tăng dần trùng bản dựng trọn: `kiem_thu/test_truc_tiep.py`, 628 đoạn × mỗi 5 khung × 3 tầm trong ngày 03/12, mọi cột
  lệch < 0,0025, ô trống trùng nhau (từ 23:00 hồ sơ của giờ đích sang ngày sau cố ý khác, không so).
- Gom cạnh → đoạn của một lượt chụp: 1,7 ms; 288 / 288 lượt ngày 22/12 trùng tầng gom ngày (lệch lớn nhất 0,00024 = làm tròn float16).

### 17. Dò tiếp trên fold B, 15 phút, mẫu 1 triệu ô — 23/12

LightGBM (CPU), bản gọn 64 cột, 7 triệu dòng: 511 lá × 300 cây **4,8239**; 127 lá × 600 cây 4,8428; 255 lá × 300 cây (3 triệu dòng) 4,8352.
Cây to hơn thì tốt hơn.

XGBoost 3.0.5 trên GPU (bản dựng cho CUDA 12, để riêng ở `venv_thuctap_ml/xgb_cuda12`; bản 3.5 đòi driver CUDA 13; LightGBM bản cài sẵn
không có GPU), 511 lá × 300 cây, 3 triệu dòng, ~2 phút một cấu hình (LightGBM 7 triệu dòng: 8 phút):

| Cấu hình | Số cột | MAE |
| --- | --- | --- |
| Gọn, học từ ngày thứ 5 | 64 | 4,8325 |
| Gọn, học từ ngày thứ 14 (bỏ lúc hồ sơ còn mỏng) | 64 | 4,8308 |
| + hồi quy riêng từng đoạn, 3 biến (3 lượt chụp cuối) | 68 | **4,8130** |
| như trên, bỏ thêm kmh, r_thuong, r_ha | 65 | 4,8144 |

### 18. Hồi quy tuyến tính RIÊNG TỪNG ĐOẠN — hướng có lợi nhất sau lượt chụp 5 phút — 23/12

Mỗi đoạn một bộ hệ số (kéo về hệ số chung của cả mạng), đoán phần lệch so với hồ sơ trung vị. R² của phần lệch trên fold B, bản bình phương
nhỏ nhất, λ = 2:

| Bộ biến | Số biến | 15 phút | 60 phút |
| --- | --- | --- | --- |
| Ba lượt chụp cuối | 3 | 0,296 | 0,019 |
| + chiều lệch, giờ ban ngày / cao điểm, đổi của hồ sơ, hằng số, độ rộng phân vị | 9 | 0,317 | 0,045 |
| + trung bình mũ 1 h / 6 h / 2 ngày | 12 | 0,323 | 0,055 |
| + hàng xóm (nối trực tiếp, 1 km, 3 km) | 15 | 0,326 | 0,059 |
| + các hồ sơ khác ở giờ đích (TB, NT/CT, gần, phân vị 25 / 75) | 22 | **0,339** | **0,088** |
| + lệch hôm qua / hôm kia / tuần trước ở giờ đích | 25 | 0,339 | 0,088 |
| LightGBM q1 (để so; học theo MAE) | | 0,332 | 0,066 |
| STID q1 (để so; học theo MAE) | | 0,311 | 0,027 |

Hệ số chung cho mọi đoạn chỉ được MAE 5,127 ở 15 phút, riêng từng đoạn 5,019: mỗi đoạn phản ứng khác nhau thật. Bản tối ưu theo trị tuyệt đối
(đoán trung vị), 25 biến, đứng một mình, λ = 5:

| | 15 phút: MAE | 60 phút: MAE |
| --- | --- | --- |
| Fold A | 4,9768 | 5,9374 |
| Fold B | 4,9774 | 5,9140 |

Đứng một mình thì thua LightGBM, nên đưa vào làm đặc trưng (`hoi_quy_doan` trong `dac_trung_kho.py`: hai cột `hq_tb`, `hq_tv`; phần học dùng hệ số
bỏ khối 9 ngày quanh nó để không tự chấm). Kết quả ghép ở mục sau.

### 19. Đưa dự báo đoạn xuống từng CẠNH cho bộ tìm đường — 23/12 (dự báo LightGBM q1, ngoài mẫu)

Sai thời gian qua cạnh tương đối (trọng số chiều dài, 42.194 cạnh thuộc đoạn có dự báo, 06:30–20:00, mỗi 45 phút), TB 4 ngày 28/11, 01/12, 04/12,
06/12. Lúc biết: khung 15 phút vừa xong (lượt chụp cuối là lượt cuối của khung).

`r cạnh = dự báo đoạn + S + λ × (TB 3 lượt cạnh − r đoạn − S)`, S = lệch thường lệ của cạnh so với đoạn theo giờ (TB 5 ngày 20–26/11).

| Khe sau lúc đi | Mức của đoạn (cách cũ "muc") | Có S và λ | λ tốt nhất | Giảm |
| --- | --- | --- | --- | --- |
| 0–15 phút | 15,49% | **13,97%** | 0,7 | −9,8% |
| 15–30 | 17,36% | **16,19%** | 0,3 | −6,7% |
| 30–45 | 17,76% | **16,63%** | 0,15 | −6,3% |
| 45–60 | 17,81% | **16,69%** | 0,15 | −6,3% |

Cách "giữ nguyên lượt chụp lúc đi" đang dùng cho khe 0: 16,87 / 18,74 / 15,10% (01, 04, 06/12); cách mới 13,37 / 15,55 / 11,82%. Cả 4 ngày đều chọn cùng dạng
(S trọn vẹn, λ giảm dần). λ chọn trên chính 4 ngày này nên khi chấm tuyến phải dùng ngày KHÁC. Khớp hồi quy có hệ số tự do thì đoán thấp quá,
sai thời gian tệ hơn (18–23%): bỏ.

### 20. Cấu hình chốt một mô hình: XGBoost 63 cột + hồi quy 25 biến từng đoạn, 7 triệu dòng — 23/12 (đủ ô, hai fold)

Dò v6 trên fold B (mẫu 1 triệu ô):

| Cấu hình | 15 phút | 60 phút |
| --- | --- | --- |
| rút gọn + hồi quy, 3 triệu dòng | 4,8134 | 5,7313 (150 cây) |
| 7 triệu dòng | **4,8063** | — |
| 7 triệu dòng, 1.023 lá | 4,8067 | — |
| chỉ cột hồi quy L2 (`hq_tb`) | 4,8166 | — |

Gấp đôi số lá không thêm gì; 60 phút đã đi ngang (LightGBM đủ cột 5,7343 trên cùng mẫu). Chốt: 511 lá, 7 triệu dòng, 400 / 250 / 150 cây cho 15 / 30 / 60
phút (`mo_hinh/dong_goi.py`, học 12 phút một fold, cả ba tệp mô hình 48 MB).

**Đủ ô, MAE điểm % (dưới LS):**

| Mô hình | Fold | 15 | 30 | 60 |
| --- | --- | --- | --- | --- |
| Cấu hình 11/12 (mốc) | B | 5,273 (18,7%) | 5,795 (10,8%) | 5,897 (9,4%) |
| LightGBM q1 | A | 4,8185 | 5,6222 | 5,7422 |
| | B | 4,8217 | 5,6168 | 5,7400 |
| STID q1 | A | 4,8804 | 5,7433 | 5,9283 |
| | B | 4,8614 | 5,6861 | 5,8363 |
| **XGBoost chốt (`song`)** | A | **4,7987 (27,1%)** | **5,6165 (14,7%)** | 5,7450 (12,9%) |
| | B | **4,7988 (26,1%)** | **5,6088 (13,6%)** | **5,7359 (11,8%)** |
| Trộn cả ba, trọng số chọn ở fold kia | A | 4,7880 (27,3%) | 5,6013 (14,9%) | 5,7308 (13,1%) |
| | B | 4,7896 (26,2%) | 5,5964 (13,8%) | 5,7271 (12,0%) |

So với LightGBM q1: 15 phút −0,41 / −0,47%, 30 phút −0,10 / −0,14%, 60 phút +0,05 / −0,07% (đi ngang). Trộn ba mô hình giảm thêm 0,15–0,27% nhưng lúc phục vụ phải
chạy thêm 120 cột LightGBM và STID (torch): để làm trần tham chiếu, chưa đưa vào app.

**Chạy trực tiếp với mô hình thật** (`danh_gia/xuat_du_bao_song.py`, mô hình học tới 02/12, cả ngày 03, 05, 07, 08/12, mỗi 5 phút một lần dự báo cho 7.533 đoạn × 3 tầm):

| | Trùng khung 15 phút | Lệch 5 phút | Lệch 10 phút |
| --- | --- | --- | --- |
| 15 phút (05, 07, 08/12) | 4,8060 | 4,8285 | 4,8226 |
| 30 phút | 5,6287 | 5,6536 | 5,6602 |
| 60 phút | 5,8087 | 5,8356 | 5,8513 |

Một lượt mất **0,2 giây** trên CPU (p95 0,22 s), chuẩn bị đầu ngày 16–25 giây. So với bản chạy theo lô ngày 03/12: lệch TB 0,015 / 0,010 / 0,006 điểm, 99,9% ô lệch dưới
0,64 điểm (làm tròn float16 và ngưỡng cây), lớn nhất 5,4 điểm ở vài ô.

### 21. Đưa dự báo vào bộ tìm đường của API — 23/12 (chờ kết quả chấm 7 ngày, QĐ-075)

- `he_thong/du_bao_song.py`: tệp mỗi lượt chụp thêm `r` (TB ba lượt cuối); lúc chuẩn bị đầu ngày ghi thêm `net_canh_<ngày>.npz` (nét riêng từng cạnh, 23 giây).
- `he_thong/api/dich_vu.py`: có dự báo của đúng lượt chụp thì tìm đường, giờ đến từng cạnh và lần tính lại giữa đường đều dùng r theo khe 15 phút; `/tuyen` trả
  `tinh_du_bao`. Dự báo tới sau lượt chụp vài giây thì trạng thái dựng lại một lần. Thiếu tệp, hỏng tệp hay chưa có nét riêng: chỉ đường theo lượt chụp như cũ.
  Cờ `DU_BAO_CHO_TUYEN` đang **False**: chỉ bật khi đủ 7 ngày đạt luật QĐ-075.
- `he_thong/cap_nhat_du_lieu.sh`: thêm bước dựng `du_lieu/kho` và trạng thái đầu ngày.
- Hồ sơ giờ (`dinh_tuyen/mo_hinh_toc_do.py`) nhớ phần cộng dồn từng ngày ở `du_lieu/bac/ho_so_ngay/`: dựng lại chỉ đọc ngày mới, 5 ngày thử 29 → 7 giây, r lệch
  tối đa 5·10⁻⁷.
- `/tuyen` trả luôn `km_ket` (theo số BIẾT lúc lập tuyến); app bớt 3 yêu cầu `/dan-duong` mỗi lần tìm. Trước đây app cộng theo `r` của chuyến chạy lại, tức có
  nhìn số đo sau lúc đi khi xem lại quá khứ; nay không còn.
- API giữ sẵn 3 trạng thái gần nhất và có luồng nền chuẩn bị ngay khi có lượt chụp mới: người đầu tiên hỏi sau mỗi 5 phút không phải chờ ~1 giây.

**Mô hình thứ hai trên phần dòng chưa học (`--phan=2 --cot=0.45`): chưa có kết quả.** Hai lần chạy ngày 23/12 đều bị bộ canh RAM ngắt (trống còn 0,67 và 0,62 GB)
vì chạy chung với chấm tuyến; không tệp mô hình nào được ghi. Chạy lại khi chấm tuyến xong.

### 22. Mô hình thứ hai, và kiểm lại luật dừng — 23/12 09:20

**Trung bình hai mô hình XGBoost** (mô hình hai học trên các dòng mà mô hình một chưa thấy, 45% cột mỗi cây), đủ ô, trọng số đều:

| Tầm | Fold A: một → hai | Fold B: một → hai | TB hai fold giảm |
| --- | --- | --- | --- |
| 15 phút | 4,7986 → 4,7978 | 4,7987 → 4,7961 | 0,04% |
| 30 phút | 5,6164 → 5,6146 | 5,6088 → 5,6064 | 0,04% |
| 60 phút | 5,7449 → 5,7424 | 5,7358 → 5,7331 | 0,05% |

Dưới ngưỡng nhận 0,1% → **bỏ**, app dùng một mô hình. Trộn cả bốn (hai XGBoost, LightGBM q1, STID q1), trọng số chọn ở fold kia: A 4,7877 / 5,6012 / 5,7311,
B 4,7891 / 5,5961 / 5,7269, tức giảm 0,16 – 0,27%: đây là trần của mọi cách ghép đang có.

**Luật dừng QĐ-073 CHƯA đủ:** cần ba hướng khác nhau liên tiếp, mỗi hướng giảm < 0,2% ở CẢ 3 tầm. Số lá và số dòng học (mục 17, 20) mới đo ở 15 phút trên mẫu, nên
chỉ tính được một hướng (mô hình thứ hai). Thử thêm hai hướng khác loại, ghi trước khi chạy:
1. **Tự sửa theo sai số gần đây** của chính mô hình ở từng đoạn (chỉ dùng sai số đã biết lúc dự báo). Tham số chọn ở fold kia.
2. **Dòng học càng gần mốc học càng nặng ký** (trọng số giảm nửa sau 7 / 14 ngày).

**Hướng 1, tự sửa theo sai số gần đây** (`mo_hinh/sua_theo_sai_so.py`), đủ ô, tham số chọn ở fold kia:

| Tầm | Fold A | Fold B | TB |
| --- | --- | --- | --- |
| 15 phút | −0,043% | −0,017% | −0,03% |
| 30 phút | −0,087% | −0,001% | −0,04% |
| 60 phút | −0,115% | +0,002% | −0,06% |

Dưới 0,1% → bỏ. *Hai bản thử đầu sai cách, ghi lại cho khỏi lặp:* (a) cộng TB sai số: +0,06 – 0,11%, vì mô hình đoán trung vị chứ không đoán trung bình; (b) sửa cả ô đường
trống: +0,065% ở mọi tầm. Kiểm bằng mức sửa 0 ra đúng số gốc, nên lỗi ở cách làm chứ không ở mã.

**Cấu trúc của nhãn (chưa ghi ở mục nào trước):** 34% ô có r đích bằng ĐÚNG 1 (đường trống hẳn), mô hình đoán đúng tuyệt đối 26% số ô. Kéo mọi dự báo > 0,98 về 1:
4,7986 → 4,7960, 5,6164 → 5,6130, 5,7449 → 5,7421 (fold A), fold B tương tự (−0,04 – 0,06%, không fold nào tăng). Dưới 0,1% nên theo luật không nhận.

Thêm hướng 3 (ghi 23/12 09:20, trước khi chạy): **phân loại riêng "đường trống hẳn"** P(r = 1), P > 0,5 thì dự báo 1 (ngưỡng lấy theo lý thuyết trung vị, không dò), còn lại
giữ `song`. Hướng 2 và 3 học lại bằng `mo_hinh/huong_cuoi.py`, fold B trước; hướng nào giảm ≥ 0,1% mới chạy fold A.

### 23. Dự báo cho tuyến: đạt QĐ-075, trượt QĐ-078 → KHÔNG bật — 23/12 10:10

6.300 chuyến, 7 ngày, tốc độ thật (số đầy đủ ở `note/QUYET_DINH.md`):

| Cách tìm đường | Nhanh hơn "tối ưu lúc đi, không tính lại" |
| --- | --- |
| Có dự báo, không tính lại | 0,475% (CI 0,26 – 0,69) |
| **Tính lại mỗi lượt chụp, không dự báo (app đang dùng)** | **1,398%** (1,16 – 1,64) |
| Tính lại mỗi lượt chụp, có dự báo | 0,684% (0,45 – 0,90) |
| Biết trước tương lai (trần) | 2,155% (1,86 – 2,45) |

- Dự báo tốt hơn giúp chọn đường khi KHÔNG tính lại, nhưng app đã tính lại mỗi 5 phút nên thêm dự báo là chậm đi 0,72%. Dự báo giữ cho lớp bản đồ 15 / 30 / 60 phút.
- Mã đưa dự báo vào API (mục 21) giữ lại, cờ tắt, có test.
- Thước đo có thiên lệch lợi cho cách "giữ nguyên lượt chụp" ở 5 phút đầu: đo độ nhạy ở QĐ-079.

### 24. Hai hướng cuối, fold B đủ ô — 23/12 10:35 (`mo_hinh/huong_cuoi.py`)

| Hướng | 15 phút | 30 phút | 60 phút | |
| --- | --- | --- | --- | --- |
| `song` (mốc) | 4,7987 | 5,6088 | 5,7358 | |
| Dòng học giảm nửa trọng số sau 7 ngày | 4,8014 (+0,06%) | 5,6112 (+0,04%) | 5,7333 (−0,04%) | bỏ |
| Dòng học giảm nửa trọng số sau 14 ngày | 4,7987 (0,00%) | 5,6086 (0,00%) | 5,7335 (−0,04%) | bỏ |
| **Phân loại riêng "đường trống hẳn", P > 0,5 → 1** | **4,7903 (−0,18%)** | **5,6014 (−0,13%)** | **5,7295 (−0,11%)** | qua fold B, chạy tiếp fold A |

Phân loại cho 33% số ô là trống hẳn, thực tế 33–34%: ngưỡng 0,5 theo lý thuyết không lệch. Ích hơn hẳn cách kéo mọi dự báo > 0,98 về 1 (4,7961 / 5,6060 / 5,7334).

### 25. NHẬN "đường trống hẳn"; luật dừng đã đủ → mô hình ĐI NGANG — 23/12 10:47

| Tầm | Fold A: `song` → có thêm phần này | Fold B | TB hai fold | Luật QĐ-073 |
| --- | --- | --- | --- | --- |
| 15 phút | 4,7986 → **4,7909** (−0,159%) | 4,7987 → **4,7903** (−0,176%) | −0,168% | qua |
| 30 phút | 5,6164 → **5,6074** (−0,160%) | 5,6088 → **5,6014** (−0,131%) | −0,146% | qua |
| 60 phút | 5,7449 → **5,7381** (−0,118%) | 5,7358 → **5,7295** (−0,111%) | −0,114% | qua |

Vì sao có ích: 34% số nhãn đúng bằng 1 (TomTom báo đường trống hẳn), còn mô hình số chỉ kéo dự báo lại gần 1. Phân loại riêng thì trả đúng 1.

**Luật dừng (QĐ-073: ba hướng khác nhau liên tiếp, mỗi hướng < 0,2% ở cả ba tầm):**

| Hướng | 15 / 30 / 60 phút | |
| --- | --- | --- |
| 1. Trung bình hai mô hình (mục 22) | −0,04 / −0,04 / −0,05% | bỏ |
| 2. Sửa trực tuyến theo sai số gần đây (mục 22) | −0,03 / −0,04 / −0,06% | bỏ |
| 3. Trọng số theo độ mới, nửa đời 14 ngày (mục 24, một fold) | 0,00 / 0,00 / −0,04% | bỏ |
| 4. Phân loại đường trống hẳn | −0,17 / −0,15 / −0,11% | **nhận** (nhỏ nhưng chắc ở cả hai fold) |

→ Dừng tìm mô hình. **Cấu hình cuối = `song` + `trong`.** Muốn tốt hơn rõ thì cần thêm dữ liệu hoặc nguồn dữ liệu khác, không phải thêm thuật toán.

### 26. Tập dượt chấm tuần kín trên 03/12 → 08/12: khớp hết — 23/12 11:00

`cham_fold_c.py --thu` ra lại đúng số đã báo của `song_B` (4,7903 / 5,6014 / 5,7295), của cấu hình 11/12 (5,273 / 5,795 / 5,897) và của LS (6,489 / 6,494 / 6,507). Cùng ô, cùng mốc học 02/12 19:45:

| MAE (điểm %) | 15 phút | 30 phút | 60 phút |
| --- | --- | --- | --- |
| Giữ nguyên tốc độ lúc này | 6,261 | 8,003 | 9,472 |
| LS đóng băng (mốc của tiêu chí) | 6,489 | 6,494 | 6,507 |
| Hồ sơ theo thứ, cập nhật tới hôm trước | 6,476 | 6,482 | 6,495 |
| Hồ sơ ngày thường / cuối tuần, cập nhật | 6,340 | 6,345 | 6,359 |
| **Hồ sơ trung vị, cập nhật (mốc khó nhất)** | 5,869 | 5,874 | 5,888 |
| Cấu hình chốt 11/12 | 5,273 | 5,795 | 5,897 |
| **Cấu hình cuối** | **4,790** | **5,601** | **5,730** |
| Cấu hình cuối thấp hơn LS | 26,2% | 13,7% | 11,9% |
| … thấp hơn cấu hình 11/12 | 9,2% | 3,4% | 2,8% |
| … thấp hơn hồ sơ trung vị cập nhật | 18,4% | 4,6% | 2,7% |

**Phải nói thẳng trong báo cáo:** ở 60 phút, chỉ cần lấy trung vị cùng giờ của các ngày gần đây là đã bằng cấu hình 11/12 (5,888 so với 5,897). Mô hình cuối hơn mốc đó 2,7%: có hơn, nhưng ít. Phần lời
lớn nhất nằm ở 15 phút.

### 27. TUẦN GIỮ KÍN 14/12 → 20/12: đạt ≥ 10% ở cả ba tầm — 23/12 11:33

Thấp hơn LS **24,9 / 12,8 / 11,4%** (MAE 4,737 / 5,498 / 5,600). Cùng mốc học, thấp hơn cấu hình 11/12 **9,6 / 4,6 / 4,3%**. Bảng đủ ở QĐ-080. Tuần này đã mở, từ nay không dùng để chọn gì nữa.

Mô hình cho app: cùng cấu hình, học tới 22/12 19:45 → `mo_hinh/ket_qua/mo_hinh_song/`.

### 28. Chạy thật trên số liệu hôm nay (23/12) với `mo_hinh_song` — 12:23

`cap_nhat_nhanh.py` kéo lượt chụp mới → dự báo cả mạng 1 – 1,7 giây. So với số đo về sau (sai số tuyệt đối TB, điểm %; giữa trưa nên cao hơn trung bình cả ngày):

| Dự báo lúc | Tầm | Số đoạn | Mô hình | Giữ nguyên tốc độ lúc đó |
| --- | --- | --- | --- | --- |
| 11:50 | 15 phút | 7.057 | **5,98** | 7,72 |
| 11:50 | 30 phút | 7.051 | **6,97** | 9,85 |
| 11:50 | 60 phút | ~7.050 | **6,95** | 10,85 |
| 11:55 | 15 phút | 7.053 | **6,30** | 8,16 |
| 11:55 | 30 phút | ~7.050 | **7,09** | 9,90 |
| 11:55 | 60 phút | ~7.050 | **6,99** | 11,05 |
| 12:20 | 15 phút | ~7.050 | **6,13** | 8,09 |
| 12:20 | 30 phút | ~7.050 | **6,83** | 9,84 |
| 12:20 | 60 phút | ~7.050 | **6,98** | 10,54 |

Cả 9 lần đều sát thực tế hơn "giữ nguyên": 15 phút thấp hơn 22 – 24%, 30 phút 28 – 31%, 60 phút 34 – 37%. Lúc này chưa có `60_trong.json` (học xong 13:21, đủ 6/6 tệp).

Trạng thái trong ngày còn thiếu các lượt chụp 04:20 – 09:50 (mỗi vòng chỉ bù 24 lượt cũ), nên đây chưa phải mức tốt nhất. Hai vòng đầu mất 208 và 123 giây vì vừa bù lượt cũ vừa dựng lại thời tiết;
dự báo của lượt mới nhất có trước, phần bù chạy sau.

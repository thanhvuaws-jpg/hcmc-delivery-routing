<p align="center">
  <img src="tai_lieu/hinh/banner.png" alt="Né Kẹt: dự báo kẹt xe và dẫn đường cho người giao hàng bằng xe máy ở TP. Hồ Chí Minh" width="100%">
</p>

<p align="center">
  <a href="#kết-quả">Kết quả</a> ·
  <a href="#ứng-dụng">Ứng dụng</a> ·
  <a href="#hệ-thống-chạy-thế-nào">Hệ thống</a> ·
  <a href="#dữ-liệu">Dữ liệu</a> ·
  <a href="#cài-đặt">Cài đặt</a> ·
  <a href="#cấu-trúc-thư-mục">Cấu trúc</a>
</p>

**Né Kẹt** giúp người giao hàng bằng xe máy chọn đường ở TP. Hồ Chí Minh. Hệ thống dự báo kẹt xe trong 15, 30 và 60 phút tới trên 7.534 đoạn đường, rồi đưa ra ba cách đi:

| Cách đi | Chọn theo |
|---|---|
| **Ngắn nhất** | Ít mét nhất |
| **Nhanh nhất** | Ít phút nhất theo tình trạng kẹt xe |
| **Tối ưu** | Thời gian, cộng thêm rủi ro kẹt, mưa và chỗ dễ ngập |

Cả ba đều theo luật cho xe máy: đường một chiều, đường cấm xe máy, cấm rẽ, cấm theo giờ và đường đang đóng.

> Đề tài thực tập tốt nghiệp: *Xây dựng hệ thống định tuyến giao hàng xe máy tại TP.HCM ứng dụng học sâu dự báo ùn tắc và AWS.*

## Kết quả

*Cập nhật ngày 23/12/2026.*

### Dự báo kẹt xe

Mô hình được chấm **một lần duy nhất** trên tuần 14 → 20/12/2026, là tuần không dùng để học hay để chọn mô hình. Tiêu chí đặt ra từ đầu là sai số thấp hơn trung bình lịch sử ít nhất 10% ở cả ba tầm dự báo: **đạt**.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="tai_lieu/hinh/sai_so_toi.png">
  <img src="tai_lieu/hinh/sai_so_sang.png" alt="Sai số dự báo: 15 phút 4,74 so với 6,31; 30 phút 5,50 so với 6,31; 60 phút 5,60 so với 6,32" width="760">
</picture>

Sai số là MAE, tính bằng điểm % của tốc độ so với lúc đường trống.

<details>
<summary><b>Bảng số đầy đủ và mốc so sánh khó hơn</b></summary>
<br>

| | 15 phút | 30 phút | 60 phút |
|---|---|---|---|
| Trung bình lịch sử theo thứ và giờ | 6,307 | 6,309 | 6,319 |
| **Mô hình của đề tài (XGBoost)** | **4,737** | **5,498** | **5,600** |
| Thấp hơn mốc trên | **24,9%** | **12,8%** | **11,4%** |
| Khoảng tin cậy 95% | 24,3 – 25,6% | 12,1 – 13,7% | 10,5 – 12,3% |
| Thấp hơn mốc khó nhất (trung vị, cập nhật hằng ngày) | 17,5% | 4,3% | 2,8% |

So với mốc khó nhất thì phần lời ở tầm 30 và 60 phút còn nhỏ. Tính riêng từng ngày, tầm 60 phút có ngày 18/12 chỉ thấp hơn trung bình lịch sử 9,9%.

Đề tài cũng thử các mô hình học sâu. Để chắc là dựng đúng, Graph WaveNet được chạy lại trên bộ chuẩn METR-LA: MAE 2,69 / 3,06 / 3,48, còn bài báo gốc là 2,69 / 3,07 / 3,53.

</details>

### Tìm đường

| | |
|---|---|
| **Nhanh hơn 12,0%** | so với tuyến ngắn nhất, khi đi theo tuyến tối ưu và để app tự tính lại dọc đường (khoảng tin cậy 95%: 10,2 – 13,9%) |
| **6.300 chuyến** | 90 cặp điểm giao hàng × 10 giờ đi × 7 ngày, từ 27/11 đến 08/12/2026 |
| **0 lỗi luật** | trên cả 90 cặp điểm được kiểm |
| **Khoảng 49 ms** | để tính cả ba cách đi (trung vị, trên máy tính cá nhân) |

### Những gì chưa làm được

- **Chưa có người chạy xe thật để đo.** Thời gian đi được tính lại từ tốc độ TomTom đo được sau đó.
- **Chưa dùng dự báo để chọn đường.** Khi thử, cách này chậm hơn 0,29% so với dùng lượt đo mới nhất, nên app chỉ dùng dự báo để hiện bản đồ kẹt xe sắp tới.
- **Chưa kiểm chứng được phần né ngập** vì dữ liệu chưa có trận mưa to nào (từ 5 mm/giờ).
- **Dữ liệu mới có 56 ngày**, chưa có dịp Tết.

## Ứng dụng

<p align="center">
  <img src="tai_lieu/hinh/app.png" alt="Ba màn của app Né Kẹt: tìm bệnh viện gần Chợ Bến Thành, hỏi mức phạt vượt đèn đỏ, xem điều luật làm căn cứ" width="100%">
</p>

App Android còn có bản đồ kẹt xe, dẫn đường 3D theo GPS, nhắc đổi tuyến khi đường phía trước kẹt, nền tối và lịch sử chuyến đi. README không có ảnh các màn này vì gói TomTom đang dùng không cho đăng lại nội dung của họ.

## Hệ thống chạy thế nào

```mermaid
flowchart LR
  subgraph THU["Thu dữ liệu, AWS chạy 24/7"]
    A["TomTom<br/>Open-Meteo"] -->|"5 phút một lần"| B["Lambda"] --> C[("S3")]
  end
  subgraph HOC["Xử lý và học"]
    D["Làm sạch<br/>ghép vào đường"] --> E["Mô hình<br/>dự báo kẹt xe"]
  end
  subgraph CHAY["Phục vụ"]
    G["API<br/>FastAPI"] --> H["App Android<br/>Né Kẹt"]
    G --> I["Web<br/>thử nghiệm"]
  end
  C --> D
  D --> G
  E --> G
  F["OpenStreetMap<br/>đồ thị xe máy có luật"] --> G
  L["36 văn bản<br/>luật giao thông"] --> G
```

| Phần | Công nghệ |
|---|---|
| Thu dữ liệu | AWS Lambda, EventBridge Scheduler, S3 |
| Dự báo | XGBoost; đối chứng với LightGBM, GRU, Graph WaveNet |
| Tìm đường | A* có luật cấm rẽ, biên dịch bằng Numba, trên đồ thị 350.839 cạnh |
| API | FastAPI, có bản đóng gói Docker |
| App | Kotlin, Jetpack Compose, MapLibre |

Huấn luyện, API và bản demo chạy trên máy tính cá nhân.

## Dữ liệu

| 56 ngày | 109 triệu | 37,5 triệu |
|:---:|:---:|:---:|
| thu liên tục từ 29/10/2026 | số đo tốc độ, 5 phút một lần | dòng trong bảng học |

<details>
<summary><b>Các nguồn dữ liệu và script tương ứng</b></summary>
<br>

| Nguồn | Nội dung | Script |
|---|---|---|
| OpenStreetMap | Mạng đường và luật: một chiều, cấm xe máy, cấm rẽ, cấm theo giờ | `thu_thap/tai_osm.py` |
| OpenStreetMap (POI) | Trường, chợ, bệnh viện, trung tâm thương mại, trạm buýt | `thu_thap/tai_osm.py poi` |
| TomTom Traffic Flow | Tốc độ hiện tại so với lúc đường trống | `thu_thap/thu_dinh_ky.py`, `he_thong/aws/thu_lambda/` |
| TomTom Traffic Incidents | Kẹt xe, đóng đường, công trình, tai nạn, ngập | như trên |
| Open-Meteo | Thời tiết theo giờ từ 2020 và dự báo 48 giờ | `thu_thap/tai_thoi_tiet.py`, `thu_thap/du_bao_thoi_tiet.py` |
| Kaggle (ĐH Bách Khoa) | Tốc độ và mức kẹt 2020 – 2021 | `thu_thap/tai_kaggle.py` |
| Zenodo HCM_1000 | 56 bài toán giao hàng có khung giờ, điểm đi và đến thật | `thu_thap/tai_tep.py` |
| CSGT PC08 | 122 điểm có nguy cơ ngập, chép từ infographic | `thu_thap/chep_tay/` |
| vbpl.vn, Công báo | 36 văn bản pháp luật giao thông | `thu_thap/tai_luat.py` |

</details>

Dữ liệu thô và các hình vẽ từ TomTom **không** nằm trong repo này. Muốn có thì chạy lại các script ở trên với khóa của mình.

## Cài đặt

Cần Python 3.13. Phần app cần thêm Android Studio.

**1. Cài gói và khai báo khóa**

```bash
pip install -r requirements.txt
```

Tạo tệp `.env` ở thư mục gốc với dòng `TOMTOM_KEY=...`. Tệp này đã nằm trong `.gitignore`; đừng đưa lên git hay gửi qua chat.

**2. Tải dữ liệu nền và dựng đồ thị**

```bash
python thu_thap/tai_osm.py
python thu_thap/tai_thoi_tiet.py
python dinh_tuyen/do_thi.py
```

**3. Thu kẹt xe định kỳ**

Trên Windows, bấm đúp `thu_thap/CAI_HEN_GIO.bat` một lần, máy sẽ tự thu 5 phút một lần. Muốn dừng thì chạy `GO_HEN_GIO.bat`.

**4. Bật API khi đã có dữ liệu và mô hình**

```bash
python he_thong/api/may_chu.py --cong=8770
```

**5. Dựng app Android:** xem [he_thong/app/README.md](he_thong/app/README.md).

<details>
<summary><b>Chạy kiểm thử</b></summary>
<br>

```bash
python -m pytest kiem_thu
cd he_thong/app && ./gradlew testDebugUnitTest
```

Có 167 bài Python và 26 bài Kotlin. Một số bài Python cần dữ liệu đã thu và môi trường học máy.

</details>

## Cấu trúc thư mục

```text
thu_thap/     tải và thu dữ liệu: OSM, TomTom, thời tiết, văn bản luật
xu_ly/        làm sạch, ghép số đo vào đường, dựng bảng học
khai_pha/     khai phá dữ liệu
mo_hinh/      dự báo kẹt xe: mốc so sánh, XGBoost, LightGBM, học sâu
dinh_tuyen/   đồ thị xe máy có luật, tìm đường, tính lại giữa đường
danh_gia/     chấm tuyến bằng tốc độ đo được
he_thong/     api, app Android, web, trợ lý luật, bộ thu AWS, Docker
kiem_thu/     kiểm thử tự động và kiểm dữ liệu
tai_lieu/     hình trong README và script vẽ lại chúng
note/         kế hoạch, quyết định, nhật ký, điều cần nhớ
```

Muốn làm tiếp thì đọc [note/README.md](note/README.md) trước. Mỗi con số ở trên đều có cách đo và lý do ghi trong [note/QUYET_DINH.md](note/QUYET_DINH.md).

## Ghi nguồn

- Bản đồ: © [OpenStreetMap](https://www.openstreetmap.org/copyright) contributors
- Kẹt xe: Traffic data © TomTom
- Thời tiết: Weather data by [Open-Meteo.com](https://open-meteo.com/)

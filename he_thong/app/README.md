# App Android "Né Kẹt" (QĐ-038, QĐ-041)

Kotlin + Jetpack Compose, bản đồ MapLibre. Giao diện theo Figma trang 01–02 (mã dựng thiết kế: `thiet_ke_app/`).
Làm LOCAL: app gọi API chạy trên máy tính, chưa đụng VPS.

## Chạy thử (Git Bash)

1. Bật API ở máy tính (cổng 8770). Trong Claude Code dùng cấu hình `thuc-tap-web` của `.claude/launch.json`, hoặc:
   `python he_thong/api/may_chu.py --cong=8770`
2. Bật máy ảo riêng của đề tài (Android 10, API 29). **Phải có `-gpu host -feature GLESDynamicVersion`**, nếu không
   MapLibre văng ngay khung hình đầu (SIGSEGV RenderThread, CAN_NHO 26/11):
   `"$LOCALAPPDATA/Android/Sdk/emulator/emulator.exe" -avd NeKet_ThucTap -port 5600 -gpu host -feature GLESDynamicVersion -no-snapshot-save`
3. Build và cài:
   ```
   cd he_thong/app
   export JAVA_HOME="/c/Program Files/Android/Android Studio/jbr"
   ./gradlew assembleDebug
   "$LOCALAPPDATA/Android/Sdk/platform-tools/adb.exe" -s emulator-5600 install -r app/build/outputs/apk/debug/app-debug.apk
   ```

Máy ảo gọi máy tính qua `10.0.2.2`. Điện thoại thật / VPS: tạo `api.properties` (không lên git), ghi `api.goc=...`
(và `api.mat_khau=...` nếu API đặt mật khẩu, QĐ-036).

## Đã có (bản 0.1, 26/11/2026)

- Màn 01 / 05: bản đồ kẹt xe bây giờ, dự báo 15 / 30 / 60 phút.
  - `/api/tinh-trang`, `/api/du-bao`, `/api/hinh-doan`.
  - Tỉ lệ kẹt / đông / thông tính theo chiều dài đường chính trong khung nhìn.
- Màn 02: chọn tuyến.
  - Điểm đến chọn bằng **giữ lâu trên bản đồ**; điểm đi tạm là Chợ Bến Thành.
  - 3 phương án từ `/api/tuyen`; km đang kẹt từ `/api/dan-duong`; số hẻm; câu giải thích khi tối ưu chậm hơn nhanh nhất.
- Thẻ báo lỗi tự vẽ khi chưa bật API. Không dùng Toast, hộp thoại hay nút mặc định của Android.

- Màn 03 / 04 (27/11): dẫn đường bằng **xe ảo chạy lại tốc độ thật** (chưa có GPS).
  - Xe đi theo `giay` của `/api/dan-duong`. Giờ đến, kẹt phía trước, màu đường lấy từ `du_kien` / `r_biet`.
  - Mỗi lần chụp mới (5 phút giờ chạy lại) xe hỏi `/api/tinh-lai`. Có đường nhanh hơn thì **hỏi**, không tự đổi (QĐ-039).
  - Chọn giờ đi bằng ô giờ ở màn chọn tuyến: mới nhất / 17:45 / 07:45 thứ Tư 25/11. Dữ liệu mới nhất không còn lần chụp sau nên không đổi tuyến được.
  - Tua ×5 / ×10 / ×30; nút tổng quan; thẻ "Đã đến nơi".
  - Logic xe ảo: `du_lieu/ViTriTrenTuyen.kt`, unit test `ViTriTrenTuyenTest` (6 test).

Chuyến thử (chỉ bản debug), mở thẳng không cần giữ lâu trên bản đồ:
```
adb -s emulator-5600 shell "am start -S -n vn.neket.app/.ManHinhChinh --ef den_vi 10.7726 --ef den_kinh 106.658 --es gio_di '2026-11-25 17:45:00'"
```
(Bến Thành → ĐH Bách khoa 17:45 25/11: lần chụp 17:50 có đường nhanh hơn 36 giây. Chuyến thử luôn đi từ Chợ Bến Thành,
kể cả khi máy ảo đã có vị trí.)

- Màn 06 / 07 (27/11, QĐ-042): **tìm điểm** và **vị trí thật**.
  - Bấm ô "Giao tới đâu?" để tìm. Bấm dòng điểm đi / đến ở màn chọn tuyến để đổi. Tìm trên API bằng dữ liệu OSM, không gọi dịch vụ ngoài.
  - Gõ không dấu, viết tắt (ĐH, BV, THPT) và số nhà đầu hẻm đều được. "Gần đây" lưu trên máy (tối đa 6).
  - "Chọn trên bản đồ" rồi giữ lâu để đặt điểm đi hoặc điểm giao.
  - Nút vị trí:
    - lần đầu hiện thẻ giải thích, rồi tới hộp thoại quyền của Android;
    - có vị trí trong vùng thì điểm đi là chỗ bạn đứng ("gần …");
    - ngoài vùng thì hiện thẻ và dùng điểm mẫu.
  - Thử trên máy ảo: `adb -s emulator-5600 emu geo fix 106.6952 10.7765` (kinh độ trước). Máy ảo mặc định ở Mỹ nên sẽ ra thẻ "ngoài vùng".
  - Unit test thêm `KhoangCachTest` (2 test).

- Mưa, triều, điểm dễ ngập (27/11):
  - Ô mưa ở màn chọn tuyến mặc định lấy mưa thật giờ đi (`/api/thoi-tiet`, Open-Meteo, điểm mưa nhiều nhất trong 5 điểm).
    Bấm để giả sử không mưa, mưa 3 mm/h hoặc mưa 10 mm/h. Ô triều bấm để bật triều cường (bật tay, chưa có lịch triều).
  - Từ 1 mm/h hoặc bật triều: tuyến Tối ưu né cạnh dễ ngập; thẻ phương án ghi số mét qua chỗ dễ ngập.
  - Trang chủ có hai nút "Điểm dễ ngập", "Triều cường" để vẽ lớp ngập (danh sách PC08 06/10/2026, `/api/ngap`).
    Mưa nét liền, triều nét đứt. Bấm vào đoạn tô để đọc mô tả.

- Dẫn đường bằng GPS thật (27/11, QĐ-044):
  - Điểm đi là vị trí của bạn và giờ đi "mới nhất" thì dẫn theo GPS; còn lại vẫn xe ảo.
  - Lệch tuyến quá 40 m (2 lần liền) thì tự tìm đường mới. Có đường nhanh hơn thì vẫn hỏi.
  - Quá 10 giây không có GPS: báo mất tín hiệu, không tự đổi tuyến.
  - Thử trên máy ảo: bơm vị trí bằng `adb emu geo fix <kinh> <vĩ>` mỗi giây dọc tuyến. Giả mất GPS bằng cách tắt dịch vụ vị trí
    (`settings put secure location_providers_allowed -gps`), xem `note/CAN_NHO.md`.

- Khi dẫn đường, bản đồ xoay theo hướng đi và nghiêng nhìn từ phía sau xe; mũi tên xe chỉ hướng. Kết thúc thì trả về hướng Bắc.

- Lịch sử chuyến và cài đặt (27/11, QĐ-045): hai nút tròn dưới ô tìm ở trang chủ. Lịch sử chỉ lưu trên máy (tối đa 100 chuyến).

- Cảnh báo sửa / đóng đường phía trước (28/11, QĐ-048, màn 12): chỉ báo, không đổi tuyến.
  - Thẻ dưới thẻ lệnh rẽ khi đầu đoạn còn ≤ 800 m; "đang qua · còn X m"; qua hết thì ẩn.
  - Chữ đổi theo việc số đo có thấy xe chạy không (`du_lieu/CanhBao.kt`, `noiDung`).
  - Bản đồ: đoạn sọc đen trắng + ghim ô vuông ở đầu đoạn. Thẻ phương án ghi "Qua 1 chỗ sửa đường · …".
  - Chuyến thử có cảnh báo: `--ef den_vi 10.81624 --ef den_kinh 106.63584 --es gio_di '2026-11-25 17:45:00'`
    (Cộng Hòa sau 9,2 km; khi được hỏi đổi đường thì bấm "Giữ đường cũ").
  - Unit test `CanhBaoTest` (4 test).

- **Bản 0.3 (12/12, QĐ-068 / QĐ-069): tài khoản + giao diện mới.**
  - Thanh điều hướng 4 mục: Bản đồ · Trợ lý · Chuyến đi · Tài khoản (ẩn khi dẫn đường, khi gõ phím, khi mở tấm căn cứ).
    Màn Cài đặt cũ gộp vào tab Tài khoản; hai nút tròn Lịch sử / Cài đặt ở trang chủ đã bỏ.
  - Nền tối: Tự động (18:00–06:00) / Sáng / Tối, đổi cả màu lớp nền bản đồ (`LopBanDo.datNenToi`).
  - Tài khoản bằng số điện thoại + mật khẩu, OTP (API bật `OTP_DEMO=1` thì màn OTP hiện ô mã demo, bấm là điền).
    Basic 5 câu AI / ngày; Pro thêm 100 câu / tháng, kích hoạt bằng mã. Lượt đếm ở máy chủ, phiên gửi header `X-Phien`,
    lưu trên máy mã hóa bằng khóa AndroidKeyStore. Chưa đăng nhập vẫn tra cứu nhanh (miễn phí) được.
  - Trợ lý luật: chế độ "AI trả lời" (số [n] bấm mở đoạn luật) và "Tra cứu nhanh" (khung trích dòng mức phạt + tô dòng khớp).
    AI lỗi thì tự chuyển tra cứu, không trừ lượt.
  - Kẹt xe tự nạp lại: đang mở thì 5 phút hỏi API một lần, mở lại app cũng hỏi; dữ liệu cũ quá 30 phút thì khay ghi
    chữ đỏ "Dữ liệu cũ…". API chỉ có lần chụp mới khi máy chủ chạy `he_thong/cap_nhat_nhanh.py --lap` (QĐ-046).
  - Thử bằng API ở máy: `OTP_DEMO=1 python he_thong/api/may_chu.py --cong=8770`; mã kích hoạt thử:
    `python he_thong/api/tai_khoan.py --sinh-ma 1 --so-ngay 30` (in ra màn hình, đừng chép vào tệp).

## Bản 0.4 (13/12, QĐ-071)

- Tab Tài khoản bỏ mục kỹ thuật (API, tua xe ảo, mưa mặc định); chữ người dùng thấy không còn "API", "QĐ", lệnh python.
- Tiếng bấm + rung cho mọi nút (`giao_dien/PhanHoi.kt`, tiếng tự tạo bằng `cong_cu/tao_tieng.py` → `res/raw/tieng_*.wav`);
  tắt được ở tab Tài khoản. Công tắc trượt có nảy, ô chọn có nền trượt.
- Bản đồ: vòng sóng khi chạm / giữ lâu; zoom bằng tay thì kêu "tích" mỗi nấc + hiện thước tỉ lệ.

## Cập nhật 23/12/2026 (QĐ-077, QĐ-081)

- Dẫn đường có khối nhà 3D; canh bản đồ vào phần không bị thẻ che; hỏi lần chụp mới mỗi phút.
- Số liệu cũ quá 30 phút thì màn nào cũng báo, không ghi "mới nhất" nữa.
- Trợ lý luật: ô nhập nằm trên bàn phím, câu gõ không dấu vẫn tô đúng dòng (`du_lieu/DongLuat.kt`, unit test `DongLuatTest`).
- 26 unit test: `./gradlew testDebugUnitTest`.

## Chưa có (bước sau)

- Bộ tìm đường tránh sự cố đóng đường trên cạnh chưa có số đo (để sau lần chấm 03/12).

- Đường cập nhật 5 phút trên máy chủ (để lần chụp mới tới được app khi dẫn GPS).
- Gói bản đồ offline.

## Ghi chú

- Font Lexend (© The Lexend Project Authors) theo SIL Open Font License 1.1: nguyên văn giấy phép ở
  `app/src/main/assets/giay_phep/OFL_Lexend.txt` (tải từ github.com/googlefonts/lexend, đi kèm trong APK). Dùng nguyên tệp font, không sửa.

- Nền bản đồ: ô vector OpenFreeMap (miễn phí, không khóa), kiểu màu riêng `app/src/main/assets/ban_do_nen.json`.
  Ghi nguồn bằng chữ trong khay dưới.
- Phiên bản thư viện chọn bản ổn định đã kiểm có trên Maven: AGP 8.7.3, Kotlin 2.0.21, Compose BOM 2024.12.01,
  MapLibre 11.13.5.

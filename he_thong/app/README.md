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
(Bến Thành → ĐH Bách khoa 17:45 25/11: lần chụp 17:50 có đường nhanh hơn 36 giây.)

## Chưa có (bước sau)

- GPS thật, tìm địa chỉ.
- Lịch sử, cài đặt.
- Lớp điểm ngập.
- Gói bản đồ offline.

## Ghi chú

- Nền bản đồ: ô vector OpenFreeMap (miễn phí, không khóa), kiểu màu riêng `app/src/main/assets/ban_do_nen.json`.
  Ghi nguồn bằng chữ trong khay dưới.
- Phiên bản thư viện chọn bản ổn định đã kiểm có trên Maven: AGP 8.7.3, Kotlin 2.0.21, Compose BOM 2024.12.01,
  MapLibre 11.13.5.

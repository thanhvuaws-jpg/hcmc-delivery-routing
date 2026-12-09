#!/bin/bash
# Lần train giữa kỳ (~03/12/2026) đúng kế hoạch ĐĂNG KÝ TRƯỚC QĐ-040 — chạy một lệnh (Git Bash, từ bất kỳ đâu):
#     bash he_thong/train_giua_ky.sh              GBM + mốc + so trước/sau + ablation + chấm tuyến 27/11 → 02/12
#     bash he_thong/train_giua_ky.sh --hoc-sau    thêm Graph WaveNet (~3–6 giờ: chạy thử 28/11 ~203 s/vòng, quá 52 vòng
#                                                 vẫn còn nhích; dừng sớm khi 20 vòng liền không tốt hơn). Máy ngủ giữa
#                                                 chừng: chạy lại RIÊNG lệnh hoc_sau_hcm.py ở bước 6 kèm --tiep.
# Thời gian đo khi diễn tập 28/11 (BO_LOI_NGUON=1, dữ liệu học ít hơn lần thật 1 tuần): 1. dữ liệu ~40 phút; 2. kiểm +
# pytest ~7 phút; 3. GBM 38–73 phút; 4. ablation 28–45 phút; 5. chấm tuyến ~27 phút/ngày × 6 ≈ 2,7 giờ; 6. học sâu ~4 giờ.
# → không học sâu ~5–6 giờ, có học sâu ~9–11 giờ. Bước 1 in MAE theo ngày CẢ tuần kiểm tra và "KHONG KHOP" ở dòng tự
# kiểm của du_bao_moi (hồ sơ bỏ 31/10 nên mô hình 08/11 ra số hơi khác): đều đúng dự kiến, không phải lỗi.
# Không chỉnh tham số sau khi thấy số; trượt thì ghi trung thực, không đổi cấu hình theo tuần này (QĐ-040).
# Dừng ngay nếu: kiểm dữ liệu hoặc pytest không ĐẠT, hoặc dữ liệu chưa phủ tới 02/12 23:45 (train_giua_ky.py tự kiểm).
# Nhật ký từng bước: mo_hinh/ket_qua/train_giua_ky_that/log_<bước>.txt; tóm tắt: .../tom_tat.md (không lên git).
set -e
export BO_LOI_NGUON=1 PYTHONIOENCODING=utf-8 MSYS_NO_PATHCONV=1
cd "$(dirname "$0")/.."
RA=mo_hinh/ket_qua/train_giua_ky_that
mkdir -p "$RA"
NGAY="2026-11-27 2026-11-28 2026-11-29 2026-11-30 2026-12-01 2026-12-02"
# Chạy trễ (08/12, dữ liệu đã quá 02/12): cắt mọi bước chấm ở cuối tuần kiểm tra đã đăng ký (QĐ-040 bổ sung 08/12).
CUOI=2026-12-02T23:45
buoc() { echo "== $1 $(date '+%d/%m %H:%M:%S')"; }

buoc "1. du lieu (BO_LOI_NGUON=1)"
bash he_thong/cap_nhat_du_lieu.sh > "$RA/log_du_lieu.txt" 2>&1
buoc "2. kiem du lieu + pytest (phai DAT het)"
python kiem_thu/kiem_du_lieu.py > "$RA/log_kiem_du_lieu.txt" 2>&1 || {
  echo "DUNG: kiem du lieu KHONG DAT:"; grep "KHONG DAT" "$RA/log_kiem_du_lieu.txt"
  echo "  Muc 'duong trong' MOI: xem tan mat, them vao xu_ly/loi_nguon.py LOI_NGUON, ghi vao QĐ-040 roi chay lai (QĐ-040)."
  exit 1; }
tail -1 "$RA/log_kiem_du_lieu.txt"
python -m pytest -q kiem_thu > "$RA/log_pytest.txt" 2>&1 || { echo "DUNG: pytest KHONG DAT (xem $RA/log_pytest.txt)"; exit 1; }
tail -1 "$RA/log_pytest.txt"
buoc "3. GBM + ho so, cac moc, so truoc/sau"
(cd mo_hinh && python train_giua_ky.py) > "$RA/log_gbm.txt" 2>&1 || { echo "DUNG: train_giua_ky.py loi (xem $RA/log_gbm.txt)"; exit 1; }
tail -8 "$RA/log_gbm.txt"
buoc "4. ablation"
(cd mo_hinh && python ablation.py --het-hoc=2026-11-26T19:45 --dau-kiem=2026-11-27T00:00 --cuoi=$CUOI) > "$RA/log_ablation.txt" 2>&1
buoc "5. cham tuyen tung ngay (luat QĐ-031, ho so bo ngay dang cham)"
for n in $NGAY; do
  (cd danh_gia && python cham_tuyen_that.py "$n" --diem=zenodo --ho-so-bo-ngay) > "$RA/log_tuyen_$n.txt" 2>&1
  echo "   $n xong"
done
(cd danh_gia && python kiem_tuan_moi_tuyen.py $NGAY) > "$RA/log_tuyen_gop.txt" 2>&1
grep -E "TIEU CHI" "$RA/log_tuyen_gop.txt" || true
if [ "$1" = "--hoc-sau" ]; then
  buoc "6. Graph WaveNet (lau)"
  (cd mo_hinh && python hoc_sau_hcm.py gwn --ho-so --them-kenh --che-su-co --het-hoc=2026-11-26T19:45 \
      --dau-kiem=2026-11-27T00:00 --cuoi=$CUOI) > "$RA/log_hoc_sau.txt" 2>&1
fi
buoc "xong — tom tat: $RA/tom_tat.md; sau do doi HET_HOC / KY_VONG cua du_bao_moi.py, kiem_tuan_moi.py (QĐ-040)"

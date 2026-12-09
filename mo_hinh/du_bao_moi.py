"""
Dự báo NGOÀI MẪU cho mọi khung từ sau mốc cắt học tới dữ liệu mới nhất (QĐ-029): để lớp dự báo của API / web có số cả
cho những ngày thu về SAU lần train chính, tức dự báo "bây giờ".

Mô hình: GBM + hồ sơ, học trên phần học CỐ ĐỊNH (tới HET_HOC).
  Từ 09/12/2026 (QĐ-040, sau lần train giữa kỳ): HET_HOC = 26/11 19:45, mô hình gbm_ls_qd032_hoc_toi_20261126_1945.joblib
  do mo_hinh/train_giua_ky.py học (dữ liệu BO_LOI_NGUON=1). MAE tuần kiểm tra 27/11 → 02/12: 5,256 / 5,946 / 5,923.
  Trước đó (QĐ-026, 13/11 → 08/12): học tới 08/11 16:15, MAE 5,323 / 5,954 / 6,047 tới 12/11 22:30; bản đó tái lập bằng
  git trước 09/12/2026 và BO_LOI_NGUON tắt.
  Cấu hình QĐ-032 (chọn trong phần học rồi chấm một lần): 15 / 30 phút mất mát TUYỆT ĐỐI, học y − r; 60 phút mất mát
  tuyệt đối, học y − hồ sơ giờ đích (r_ls_dich, ô chưa có hồ sơ lấy r). --cu: như moc_so_sanh (bình phương, y − r), ra
  du_bao_gbm_v0_<ngày>.parquet (với mốc mới chưa có số đã báo để tự kiểm). Không học lại khi có dữ liệu mới, nên mọi dự báo
  sau mốc đều là ngoài mẫu. Hồ sơ và tình trạng chung cũng chỉ dựng từ phần học. Mô hình lưu bằng joblib, lần sau chỉ cần
  dự báo (vài phút thay vì ~15 phút).
Tự kiểm: (1) trên các ô trùng với tệp dự báo cũ CÙNG mô hình phải ra cùng số (bỏ các khung cuối của tệp cũ, nơi dữ liệu
lúc đó chưa đủ; tệp có ngày ≤ CUOI_CU là của mô hình trước, bỏ qua); (2) MAE trên đúng bộ ô train_giua_ky.py đã chấm
(khung DAU_KIEM_CU → CUOI_CU) phải ra đúng số đã báo (KY_VONG). Bộ ô đó có 0,2–0,7% ô giờ đích sau CUOI_CU (03/12 00:00 →
00:45, nhãn tính sẵn ở tầng vàng); bộ CHẶT (giờ đích ≤ CUOI_CU) ra 5,260 / 5,955 / 5,947 — QĐ-040 ghi cả hai.
Không in MAE của các ô nhãn SAU CUOI_CU: từ 03/12 là tuần chưa ai nhìn, chỉ chấm theo kế hoạch đăng ký trước (QĐ-040).

Chạy:  python du_bao_moi.py [--hoc-lai] [--cu]
Ra:    mo_hinh/ket_qua/du_bao_gbm_ls_<ngày cuối dữ liệu>.parquet (API / chấm tuyến đọc tệp này),
       gbm_ls_qd032_hoc_toi_<mốc>.joblib (đều không lên git)
Sau khi kéo dữ liệu mới: he_thong/cap_nhat_du_lieu.sh chạy cả chuỗi.
"""
import glob
import os
import sys
import time

import joblib
import numpy as np
import pandas as pd

from dac_trung import NHAN, BangHoc
from moc_so_sanh import RA, danh_gia, mae_theo_ngay, tao_gbm_chung
from thu_dich_mat_mat import tao_gbm

HET_HOC = '2026-11-26 19:45'            # mốc cắt của lần train giữa kỳ (QĐ-040); trước 09/12: '2026-11-08 16:15' (QĐ-026)
CUOI_CU = pd.Timestamp('2026-12-02 23:45')   # cuối tuần kiểm tra của lần train đó; trước 09/12: 12/11 22:30
DAU_KIEM_CU = pd.Timestamp('2026-11-27 00:00')   # đầu tuần kiểm tra đó (train_giua_ky CHE_DO['that']['dau_kiem'])
# tầm -> (mất mát, gốc của đích học), QĐ-032; None = như moc_so_sanh (bình phương, gốc r).
CAU_HINH = {'15': ('absolute_error', 'r'), '30': ('absolute_error', 'r'), '60': ('absolute_error', 'ho_so')}
KY_VONG = {'15': 5.256, '30': 5.946, '60': 5.923}   # train_giua_ky_that/ket_qua.json, gbm_ls_moi
KY_VONG_CU = None                       # --cu với mốc 26/11 chưa từng chấm (mốc 08/11: 5,475 / 6,167 / 6,292)
LO_DU_BAO = 2_000_000                   # số dòng mỗi lô khi dự báo


def goc(bang, d, h, X=None, cau_hinh=None):
    """Gốc của đích học / dự báo: r hiện tại, hoặc hồ sơ giờ đích (ô chưa có hồ sơ -> r)."""
    if cau_hinh is None or cau_hinh[h][1] == 'r':
        return d['r'].to_numpy()
    X = bang.X(d, int(h)) if X is None else X
    hs = X['r_ls_dich'].to_numpy()
    return np.where(np.isnan(hs), d['r'].to_numpy(), hs)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    t0 = time.time()
    bang = BangHoc(het_hoc=HET_HOC)
    print(f'hoc toi {bang.het_hoc}, kiem tu {bang.dau_kiem}, du lieu toi {bang.khung[-1]}; {len(bang.dac_trung)} dac trung',
          flush=True)
    cu = '--cu' in sys.argv
    cau_hinh = None if cu else CAU_HINH
    ky_vong = KY_VONG_CU if cu else KY_VONG
    ten_mh = 'gbm_ls' if cu else 'gbm_ls_qd032'
    tep_mh = os.path.join(RA, f'{ten_mh}_hoc_toi_{pd.Timestamp(HET_HOC):%Y%m%d_%H%M}.joblib')
    mh = joblib.load(tep_mh) if os.path.exists(tep_mh) and '--hoc-lai' not in sys.argv else None
    if mh is not None and mh['dac_trung'] != bang.dac_trung:
        print('dac trung khac luc luu mo hinh -> hoc lai')
        mh = None
    if mh is None:
        mh = {'dac_trung': bang.dac_trung, 'het_hoc': HET_HOC, 'cau_hinh': cau_hinh}
        for h, y in NHAN.items():
            t = time.time()
            a = bang.nhan(bang.hoc, y)
            Xa = bang.X(a, int(h))
            m = (tao_gbm_chung(bang.dac_trung.index('loai')) if cu else
                 tao_gbm(cau_hinh[h][0], bang.dac_trung.index('loai')))
            m.fit(Xa, a[y].to_numpy() - goc(bang, a, h, Xa, cau_hinh))
            mh[h] = m
            del a, Xa
            print(f'hoc GBM + ho so {h} phut: {time.time() - t:.0f}s', flush=True)
        joblib.dump(mh, tep_mh)
    b = bang.kiem[bang.kiem['r'].notna()]
    ra = pd.DataFrame({'khung': b['khung'].to_numpy(), 'doan': b['doan'].to_numpy(), 'r': b['r'].to_numpy()})
    for h, y in NHAN.items():
        # Dự báo theo LÔ dòng: mỗi dòng dự báo độc lập nên số không đổi. Dựng X một lần cho cả phần kiểm thì
        # 26/11/2026 (12,46 triệu dòng) tràn RAM 16 GB.
        du = np.empty(len(b), np.float32)
        for i in range(0, len(b), LO_DU_BAO):
            bi = b.iloc[i:i + LO_DU_BAO]
            Xb = bang.X(bi, int(h))
            du[i:i + len(bi)] = np.clip(goc(bang, bi, h, Xb, cau_hinh) + mh[h].predict(Xb), 0, 1)
            del Xb
        ra[f'du_{h}'] = du
        ra[y] = b[y].to_numpy()
    cuoi = pd.Timestamp(bang.khung[-1])
    tien_to = 'du_bao_gbm_v0_' if cu else 'du_bao_gbm_ls_'
    tep = os.path.join(RA, f'{tien_to}{cuoi:%Y-%m-%d}.parquet')

    # Tự kiểm với tệp cũ (bỏ 2 giờ cuối của tệp cũ: lúc đó khung cuối có thể chưa đủ lần chụp).
    # Tệp có ngày ≤ CUOI_CU do mô hình TRƯỚC ghi (lúc đó chưa có mô hình này), so với nó chỉ ra lệch "đổi mô hình" -> bỏ.
    for tep_cu in sorted(glob.glob(os.path.join(RA, f'{tien_to}*.parquet'))):
        if os.path.abspath(tep_cu) == os.path.abspath(tep):
            continue
        if pd.Timestamp(os.path.basename(tep_cu)[len(tien_to):-len('.parquet')]) <= CUOI_CU.normalize():
            continue
        c = pd.read_parquet(tep_cu, columns=['khung', 'doan', 'du_15', 'du_30', 'du_60'])
        c = c[c['khung'] <= c['khung'].max() - pd.Timedelta(hours=2)]
        m = c.merge(ra, on=['khung', 'doan'], suffixes=('_cu', ''))
        lech = max(float((m[f'du_{h}_cu'] - m[f'du_{h}']).abs().max()) for h in NHAN)
        print(f'tu kiem voi {os.path.basename(tep_cu)}: {len(m):,}/{len(c):,} o trung, lech lon nhat {lech:.2e}')
    for h, y in NHAN.items():
        x = ra[ra[y].notna() & (ra['khung'] >= DAU_KIEM_CU) & (ra['khung'] <= CUOI_CU)]   # đúng bộ ô train_giua_ky
        mae = danh_gia(x[y].to_numpy(), x[f'du_{h}'].to_numpy(), x['r'].to_numpy(), x['khung'].dt.hour.to_numpy())['mae']
        if ky_vong is None:
            print(f'tu kiem MAE tap kiem tra {h} phut: {mae:.3f} (chua co so da bao cho moc nay)')
            continue
        print(f'tu kiem MAE tap kiem tra {h} phut: {mae:.3f} (da bao {ky_vong[h]}'
              f'{", KHONG KHOP" if abs(mae - ky_vong[h]) > 0.002 else ""})')

    ra.to_parquet(tep, index=False)
    print(f'{len(ra):,} o, khung {ra["khung"].min()} -> {ra["khung"].max()} -> {tep}')
    # Chỉ in MAE theo ngày của tuần kiểm tra đã chấm (nhãn ≤ CUOI_CU). Ô nhãn sau CUOI_CU: chỉ đếm, không in MAE (QĐ-040).
    for h, y in NHAN.items():
        co_nhan = ra[y].notna()
        trong = ra['khung'] + pd.Timedelta(minutes=int(h)) <= CUOI_CU
        x = ra[co_nhan & trong]
        ngay = x['khung'].dt.strftime('%Y-%m-%d').to_numpy()
        print(f'  {h} phut (o co nhan <= {CUOI_CU:%d/%m %H:%M}): MAE {danh_gia(x[y].to_numpy(), x[f"du_{h}"].to_numpy(), x["r"].to_numpy(), x["khung"].dt.hour.to_numpy())["mae"]:.3f}'
              f' | theo ngay {mae_theo_ngay(x[y].to_numpy(), x[f"du_{h}"].to_numpy(), ngay)}'
              f' | sau moc (khong in MAE): {int((co_nhan & ~trong).sum()):,} o')
    print(f'({time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()

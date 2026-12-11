"""
Dự báo NGOÀI MẪU cho mọi khung từ sau mốc cắt học tới dữ liệu mới nhất (QĐ-029): để lớp dự báo của API / web có số cả
cho những ngày thu về SAU lần train, tức dự báo "bây giờ".

Mô hình — từ 11/12/2026 (QĐ-061): CẤU HÌNH CHỐT (QĐ-053 → QĐ-056), học 100% dòng tới HET_HOC = 02/12 19:45, KHÔNG học lại:
  15 phút  kiem_tuan_03_12/A_V0_15.joblib       gốc r (V0), 63 lá
  30 phút  do_cay_to/30_G2_xac_nhan.joblib      gốc hồ sơ theo thứ → hồ sơ NT/CT → r (V3), 255 lá
  60 phút  do_60_phut/G2_xac_nhan.joblib        gốc hồ sơ NT/CT → r (V2), 255 lá
  Mỗi mô hình dự báo trên đúng các cột nó đã học. Bảng dựng bằng BangGon (đọc từng tệp ngày, QĐ-057/058): hồ sơ và tình
  trạng chung chỉ từ phần học, nên mọi dự báo sau mốc đều là ngoài mẫu.
  Trước đó: mô hình giữa kỳ học tới 26/11 19:45 (QĐ-040, 09/12 → 11/12) và mô hình QĐ-026 học tới 08/11 16:15 (13/11 →
  08/12) — tái lập bằng git trước 11/12/2026 (và trước 09/12 với BO_LOI_NGUON tắt).
CAU_HINH / goc / LO_DU_BAO bên dưới giữ nguyên: các script đo trước đây dùng chúng để tái lập số cũ.

Tự kiểm (trượt thì dừng, KHÔNG ghi tệp ra):
  (1) MAE trên bộ ô chặt DAU_KIEM_CU → CUOI_CU (giờ đích ≤ CUOI_CU) phải ra đúng số đã báo (KY_VONG, QĐ-053 → QĐ-055).
  (2) Với tệp cũ của CÙNG mô hình (tệp mô tả .json cùng mã mô hình): ô trùng (bỏ 2 giờ cuối của tệp cũ, lúc đó khung cuối
      có thể chưa đủ lần chụp) phải ra cùng số. Tệp cũ không có mô tả là của mô hình trước → bỏ qua.
Không in MAE của ô có giờ đích SAU CUOI_CU (QĐ-040).

Chạy:  python du_bao_moi.py
Ra:    mo_hinh/ket_qua/du_bao_gbm_ls_<ngày cuối dữ liệu>.parquet (API / chấm tuyến đọc tệp này) + .json mô tả; tệp cùng tên
       của mô hình khác được chuyển vào ket_qua/du_bao_cu/ (đều không lên git)
Sau khi kéo dữ liệu mới: he_thong/cap_nhat_du_lieu.sh chạy cả chuỗi.
"""
import glob
import json
import os
import shutil
import sys
import time

import joblib
import numpy as np
import pandas as pd

from dac_trung import NHAN, BangGon
from moc_so_sanh import RA, danh_gia, mae_theo_ngay

HET_HOC = '2026-12-02 19:45'            # mốc cắt của cấu hình chốt (QĐ-061); 09/12 → 11/12: '2026-11-26 19:45' (QĐ-040)
CUOI_CU = pd.Timestamp('2026-12-08 23:45')   # cuối tuần xác nhận của cấu hình chốt (QĐ-053 → QĐ-055)
DAU_KIEM_CU = pd.Timestamp('2026-12-03 00:00')   # đầu tuần đó
# tầm -> (mất mát, gốc của đích học), QĐ-032 — GIỮ NGUYÊN cho các script đo cũ; mô hình đang phục vụ dùng MO_HINH.
CAU_HINH = {'15': ('absolute_error', 'r'), '30': ('absolute_error', 'r'), '60': ('absolute_error', 'ho_so')}
# tầm -> (tệp mô hình, gốc theo chon_cau_hinh_cuoi.goc_bt), QĐ-061
MO_HINH = {'15': (os.path.join(RA, 'kiem_tuan_03_12', 'A_V0_15.joblib'), 'V0'),
           '30': (os.path.join(RA, 'do_cay_to', '30_G2_xac_nhan.joblib'), 'V3'),
           '60': (os.path.join(RA, 'do_60_phut', 'G2_xac_nhan.joblib'), 'V2')}
MA_MO_HINH = 'cau_hinh_chot_hoc_toi_20261202_1945'
KY_VONG = {'15': 5.273, '30': 5.795, '60': 5.897}   # bộ ô chặt 03/12 → 08/12 (kiem_tuan_03_12, do_cay_to, do_60_phut)
LO_DU_BAO = 2_000_000                   # số dòng mỗi lô khi dự báo
TIEN_TO = 'du_bao_gbm_ls_'


def goc(bang, d, h, X=None, cau_hinh=None):
    """Gốc của đích học / dự báo: r hiện tại, hoặc hồ sơ giờ đích (ô chưa có hồ sơ -> r). Dùng bởi các script đo cũ."""
    if cau_hinh is None or cau_hinh[h][1] == 'r':
        return d['r'].to_numpy()
    X = bang.X(d, int(h)) if X is None else X
    hs = X['r_ls_dich'].to_numpy()
    return np.where(np.isnan(hs), d['r'].to_numpy(), hs)


def main():
    from chon_cau_hinh_cuoi import goc_bt     # nhập ở đây: chon_cau_hinh_cuoi nhập ngược du_bao_moi
    sys.stdout.reconfigure(encoding='utf-8')
    t0 = time.time()
    mh = {h: joblib.load(tep) for h, (tep, _) in MO_HINH.items()}
    bang = BangGon(het_hoc=HET_HOC, ho_so_thu=True)
    if str(pd.Timestamp(bang.het_hoc)) != str(pd.Timestamp(HET_HOC)):
        sys.exit(f'LOI: khung hoc cuoi {bang.het_hoc} khac HET_HOC {HET_HOC}')
    print(f'hoc toi {bang.het_hoc}, kiem tu {bang.dau_kiem}, du lieu toi {bang.khung[-1]}; mo hinh {MA_MO_HINH}', flush=True)
    b = bang.dong_tu(bang.dau_kiem)
    b = b[b['r'].notna()]
    co = set(bang.X(b.iloc[:1000], 15).columns)
    thieu = {h: [c for c in m.feature_names_in_ if c not in co] for h, m in mh.items()}
    if any(thieu.values()):
        sys.exit(f'LOI: dac trung mo hinh can ma bang khong co -> khong du bao (khong hoc lai): {thieu}')
    ra = pd.DataFrame({'khung': b['khung'].to_numpy(), 'doan': b['doan'].to_numpy(), 'r': b['r'].to_numpy()})
    du64 = {}                               # bản float64 để tự kiểm đúng như lúc báo số (tệp ra lưu float32)
    for h, y in NHAN.items():
        # Theo LÔ dòng: mỗi dòng dự báo độc lập nên số không đổi; dựng X một lần cho cả phần mới thì tràn RAM.
        du = np.empty(len(b), np.float64)
        cot = list(mh[h].feature_names_in_)
        for i in range(0, len(b), LO_DU_BAO):
            bi = b.iloc[i:i + LO_DU_BAO]
            Xb = bang.X(bi, int(h))
            du[i:i + len(bi)] = np.clip(goc_bt(MO_HINH[h][1], h, bi, Xb) + mh[h].predict(Xb[cot]), 0, 1)
            del Xb
        du64[h] = du
        ra[f'du_{h}'] = du.astype(np.float32)
        ra[y] = b[y].to_numpy()
    del b
    cuoi = pd.Timestamp(bang.khung[-1])
    tep = os.path.join(RA, f'{TIEN_TO}{cuoi:%Y-%m-%d}.parquet')

    # (1) Số đã báo trên bộ ô chặt của tuần xác nhận, tính như lúc báo (dự báo float64, cùng thứ tự ô).
    lech = []
    for h, y in NHAN.items():
        chon = (ra[y].notna() & (ra['khung'] >= DAU_KIEM_CU)
                & (ra['khung'] + pd.Timedelta(minutes=int(h)) <= CUOI_CU)).to_numpy()
        mae = round(float(np.abs(ra[y].to_numpy()[chon] - du64[h][chon]).mean() * 100), 3)
        print(f'tu kiem MAE bo o chat {DAU_KIEM_CU:%d/%m} -> {CUOI_CU:%d/%m %H:%M} {h} phut: {mae:.3f} '
              f'(da bao {KY_VONG[h]}){"  KHONG KHOP" if abs(mae - KY_VONG[h]) > 0.0005 else ""}', flush=True)
        if abs(mae - KY_VONG[h]) > 0.0005:
            lech.append(f'{h} phut {mae} (da bao {KY_VONG[h]})')
    if lech:
        sys.exit('KHONG KHOP so da bao -> khong ghi tep: ' + '; '.join(lech))
    del du64

    # (2) Tệp cũ của cùng mô hình.
    for tep_cu in sorted(glob.glob(os.path.join(RA, f'{TIEN_TO}*.parquet'))):
        mo_ta = tep_cu[:-len('.parquet')] + '.json'
        if os.path.abspath(tep_cu) == os.path.abspath(tep) or not os.path.exists(mo_ta):
            continue
        with open(mo_ta, encoding='utf-8') as g:
            if json.load(g).get('mo_hinh') != MA_MO_HINH:
                continue
        c = pd.read_parquet(tep_cu, columns=['khung', 'doan', 'du_15', 'du_30', 'du_60'])
        c = c[c['khung'] <= c['khung'].max() - pd.Timedelta(hours=2)]
        m = c.merge(ra, on=['khung', 'doan'], suffixes=('_cu', ''))
        lech_lon = max(float((m[f'du_{h}_cu'] - m[f'du_{h}']).abs().max()) for h in NHAN)
        print(f'tu kiem voi {os.path.basename(tep_cu)}: {len(m):,}/{len(c):,} o trung, lech lon nhat {lech_lon:.2e}')

    if os.path.exists(tep):
        mo_ta = tep[:-len('.parquet')] + '.json'
        cung = os.path.exists(mo_ta) and json.load(open(mo_ta, encoding='utf-8')).get('mo_hinh') == MA_MO_HINH
        if not cung:                       # tệp cùng ngày do mô hình khác ghi: giữ lại, không ghi đè mất
            cat = os.path.join(RA, 'du_bao_cu')
            os.makedirs(cat, exist_ok=True)
            shutil.move(tep, os.path.join(cat, os.path.basename(tep)))
            print(f'chuyen tep cua mo hinh truoc -> du_bao_cu/{os.path.basename(tep)}')
    ra.to_parquet(tep, index=False)
    with open(tep[:-len('.parquet')] + '.json', 'w', encoding='utf-8') as g:
        json.dump({'mo_hinh': MA_MO_HINH, 'het_hoc': HET_HOC, 'tep_mo_hinh': {h: os.path.relpath(t, RA) for h, (t, _) in
                                                                               MO_HINH.items()},
                   'goc': {h: g_ for h, (_, g_) in MO_HINH.items()}, 'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'),
                   'o': int(len(ra)), 'khung_dau': str(ra['khung'].min()), 'khung_cuoi': str(ra['khung'].max())},
                  g, ensure_ascii=False, indent=1)
    print(f'{len(ra):,} o, khung {ra["khung"].min()} -> {ra["khung"].max()} -> {tep}')
    # Chỉ in MAE theo ngày của tuần đã chấm (giờ đích ≤ CUOI_CU). Ô giờ đích sau CUOI_CU: chỉ đếm, không in MAE (QĐ-040).
    for h, y in NHAN.items():
        co_nhan = ra[y].notna()
        trong = ra['khung'] + pd.Timedelta(minutes=int(h)) <= CUOI_CU
        x = ra[co_nhan & trong]
        ngay = x['khung'].dt.strftime('%Y-%m-%d').to_numpy()
        print(f'  {h} phut (o co nhan, gio dich <= {CUOI_CU:%d/%m %H:%M}): MAE '
              f'{danh_gia(x[y].to_numpy(), x[f"du_{h}"].to_numpy(), x["r"].to_numpy(), x["khung"].dt.hour.to_numpy())["mae"]:.3f}'
              f' | theo ngay {mae_theo_ngay(x[y].to_numpy(), x[f"du_{h}"].to_numpy(), ngay)}'
              f' | sau moc (khong in MAE): {int((co_nhan & ~trong).sum()):,} o')
    print(f'({time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()

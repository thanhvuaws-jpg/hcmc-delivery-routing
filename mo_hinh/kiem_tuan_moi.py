"""
TỪ 09/12/2026 (QĐ-040, sau lần train giữa kỳ): mô hình là gbm_ls_qd032_hoc_toi_20261126_1945.joblib (HET_HOC lấy từ
du_bao_moi.py), chấm từ DAU_MOI = 03/12 00:00 — tuần CHƯA AI NHÌN. Chỉ chạy khi đã ghi kế hoạch chấm đăng ký trước trong
note/QUYET_DINH.md, và phải thêm cờ --da-dang-ky (không có cờ thì dừng, để không ai lỡ tay đọc MAE tuần đó).
Phần "bây giờ" so với tệp dự báo đầu tiên của mô hình mới (du_bao_gbm_ls_2026-12-08.parquet). Số QĐ-034 bên dưới (mô
hình 08/11, chấm từ 13/11 19:45) tái lập bằng bản git trước 09/12/2026, với tầng vàng dựng khi BO_LOI_NGUON tắt.

QĐ-034 (đăng ký trước 20/11/2026 15:25): chấm dự báo trên dữ liệu MỚI, khung từ 13/11 19:45, mà lúc chốt mô hình
(QĐ-026) và cấu hình (QĐ-032) chưa ai thấy. Mô hình đã lưu (du_bao_moi.py, học tới 08/11 16:15), KHÔNG học lại; mốc lịch
sử theo thứ và hồ sơ ngày thường / cuối tuần cũng chỉ dựng từ phần học, nên cả ba cùng "cũ" như nhau.

So 4 cách trên cùng các ô (có r hiện tại và có nhãn):
  giu_nguyen   y(t+h) = r(t)
  lich_su      TB theo (đoạn, thứ, ô 15 phút) — mốc của tiêu chí kế hoạch (thấp hơn ≥ 10% ở cả 3 tầm = ĐẠT)
  ho_so        hồ sơ NT/CT ở giờ đích — mốc mạnh (QĐ-028), báo kèm, không phải tiêu chí
  gbm_ls       GBM + hồ sơ, cấu hình QĐ-032
Tự kiểm: dự báo GBM ở đây phải trùng tệp du_bao_gbm_ls_<ngày cuối>.parquet do du_bao_moi.py ghi.

Kèm (việc còn dở 14/11): MAE THẬT của dự báo "bây giờ" ở các khung cuối tệp 13/11, tức các ô mà lúc đó giờ đích còn nằm
sau dữ liệu (khung + h > khung cuối tệp cũ). So với chính các ô đó dự báo lại bây giờ và với hai mốc.

--bo-loi-31-10 (báo kèm, KHÔNG phải số đăng ký trước): dựng lại hai MỐC (lịch sử, hồ sơ) khi bỏ khoảng TomTom trả "đường
trống" cho cả thành phố 31/10 06:15 → 22:50 (phát hiện 20/11: 99–100% ô ≥ 0,97, km/h ~31 = tốc độ đường trống). GBM giữ
nguyên (đặc trưng hồ sơ của nó vẫn như lúc học), chỉ mốc đổi.

Chạy:  python kiem_tuan_moi.py --da-dang-ky [--bo-loi-31-10]
Ra:    mo_hinh/ket_qua/kiem_tuan_moi_<ngày cuối dữ liệu>[_bo_loi_31_10].json (không lên git)
"""
import json
import os
import sys
import time

import joblib
import numpy as np
import pandas as pd

from dac_trung import KHOANG_HO, NHAN, BangHoc
from du_bao_moi import CAU_HINH, LO_DU_BAO, goc
from ho_so_lich_su import ho_so_mo_rong
from moc_so_sanh import RA, LichSu, danh_gia, mae_theo_ngay

HET_HOC = '2026-11-26 19:45'   # mốc của mô hình giữa kỳ; du_bao_moi.HET_HOC đổi sang 02/12 19:45 từ 11/12/2026 (QĐ-061)
DAU_MOI = pd.Timestamp('2026-12-03 00:00')        # QĐ-034: 13/11 19:45
TEP_MH = os.path.join(RA, f'gbm_ls_qd032_hoc_toi_{pd.Timestamp(HET_HOC):%Y%m%d_%H%M}.joblib')
TEP_MH_08_11 = os.path.join(RA, 'gbm_ls_qd032_hoc_toi_20261108_1615.joblib')   # mô hình QĐ-026 (train_giua_ky so trước/sau)
TEP_CU = os.path.join(RA, 'du_bao_gbm_ls_2026-12-08.parquet')   # QĐ-034: du_bao_gbm_ls_2026-11-13.parquet
TIEU_CHI = 10.0          # % thấp hơn lịch sử theo thứ
LOI_31_10 = (pd.Timestamp('2026-10-31 06:15'), pd.Timestamp('2026-10-31 22:45'))   # khung 15 phút đầu / cuối bị ảnh hưởng


def moc(bang, lich_su, b, h, H=None):
    """Dự báo của giữ nguyên, lịch sử theo thứ, hồ sơ NT/CT cho các dòng b (như moc_so_sanh.py)."""
    H = bang.H if H is None else H
    r = b['r'].to_numpy()
    ls, dung_thu = lich_su.du_bao(b, int(h))
    fi, ni = bang.vi_tri(b)            # BangHoc: theo chỉ số dòng; BangGon: theo cột khung, đoạn (QĐ-058)
    dich = np.minimum(fi + int(h) // 15, len(bang.khung) - 1)
    hs = H[dich, ni]
    return {'giu_nguyen': r, 'lich_su': ls, 'ho_so': np.where(np.isnan(hs), r, hs)}, dung_thu


def du_gbm(bang, mh, b, h):
    """Theo lô dòng như du_bao_moi.py (số không đổi; dựng X một lần cho cả phần mới thì tràn RAM từ 26/11/2026)."""
    du = np.empty(len(b), np.float64)
    for i in range(0, len(b), LO_DU_BAO):
        bi = b.iloc[i:i + LO_DU_BAO]
        Xb = bang.X(bi, int(h))
        du[i:i + len(bi)] = np.clip(goc(bang, bi, h, Xb, CAU_HINH) + mh[h].predict(Xb), 0, 1)
        del Xb
    return du


def thap_hon(a, b):
    return round(100 * (1 - a / b), 2)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if '--da-dang-ky' not in sys.argv:
        sys.exit(f'DUNG: tu {DAU_MOI:%d/%m/%Y} la tuan CHUA AI NHIN. Ghi ke hoach cham dang ky truoc vao '
                 'note/QUYET_DINH.md roi chay lai voi --da-dang-ky (QĐ-040).')
    t0 = time.time()
    bang = BangHoc(het_hoc=HET_HOC)
    mh = joblib.load(TEP_MH)
    if mh['dac_trung'] != bang.dac_trung:
        sys.exit('LOI: dac trung khac luc luu mo hinh -> khong cham (QĐ-034: khong hoc lai)')
    bo_loi = '--bo-loi-31-10' in sys.argv
    H = None
    if bo_loi:
        loi = (bang.d['khung'] >= LOI_31_10[0]) & (bang.d['khung'] <= LOI_31_10[1])
        lich_su = LichSu(bang.hoc[~loi.loc[bang.hoc.index]])
        kh = pd.DatetimeIndex(bang.khung)
        R = bang.R.copy()
        R[(kh >= LOI_31_10[0]) & (kh <= LOI_31_10[1])] = np.nan
        H = ho_so_mo_rong(R, kh, bang.cat, bang.dau, KHOANG_HO)
        print(f'bo {int(loi.sum()):,} dong loi 31/10 khoi hai moc (GBM giu nguyen)', flush=True)
    else:
        lich_su = LichSu(bang.hoc)
    cuoi = pd.Timestamp(bang.khung[-1])
    print(f'hoc toi {bang.het_hoc}, du lieu toi {cuoi}; cham tu {DAU_MOI}', flush=True)
    moi = bang.kiem[bang.kiem['khung'] >= DAU_MOI]
    tep_moi = os.path.join(RA, f'du_bao_gbm_ls_{cuoi:%Y-%m-%d}.parquet')
    ghi = pd.read_parquet(tep_moi) if os.path.exists(tep_moi) else None
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'hoc_toi': str(bang.het_hoc), 'cham_tu': str(DAU_MOI),
          'du_lieu_toi': str(cuoi), 'tuan_moi': {}, 'tep_bay_gio': os.path.basename(TEP_CU), 'bay_gio': {}}

    ket_luan = []
    for h, y in NHAN.items():
        b = bang.nhan(moi, y)
        du = du_gbm(bang, mh, b, h)
        m, dung_thu = moc(bang, lich_su, b, h, H)
        m['gbm_ls'] = du
        yt, r, gio = b[y].to_numpy(), b['r'].to_numpy(), b['khung'].dt.hour.to_numpy()
        ngay = b['khung'].dt.strftime('%Y-%m-%d').to_numpy()
        cuoi_tuan = b['khung'].dt.dayofweek.to_numpy() >= 5
        g = {k: danh_gia(yt, v, r, gio) for k, v in m.items()}
        g['theo_ngay'] = {k: mae_theo_ngay(yt, v, ngay) for k, v in m.items()}
        g['ngay_thuong'] = {k: round(float(np.abs(yt - v)[~cuoi_tuan].mean() * 100), 3) for k, v in m.items()}
        g['cuoi_tuan'] = {k: round(float(np.abs(yt - v)[cuoi_tuan].mean() * 100), 3) for k, v in m.items()}
        g['lich_su_dung_thu'] = round(dung_thu, 4)
        # tự kiểm với tệp du_bao_moi.py vừa ghi
        if ghi is not None:
            x = pd.DataFrame({'khung': b['khung'].to_numpy(), 'doan': b['doan'].to_numpy(), 'du': du}).merge(
                ghi[['khung', 'doan', f'du_{h}']], on=['khung', 'doan'])
            g['tu_kiem'] = {'o_trung': len(x), 'o_cham': len(b),
                            'lech_lon_nhat': float((x['du'] - x[f'du_{h}']).abs().max())}
        so_ls = thap_hon(g['gbm_ls']['mae'], g['lich_su']['mae'])
        so_hs = thap_hon(g['gbm_ls']['mae'], g['ho_so']['mae'])
        ngay_dat = sum(1 for k, v in g['theo_ngay']['gbm_ls'].items()
                       if 100 * (1 - v / g['theo_ngay']['lich_su'][k]) >= TIEU_CHI)
        g['thap_hon_lich_su_pt'], g['thap_hon_ho_so_pt'] = so_ls, so_hs
        g['ngay_dat_tieu_chi'] = f'{ngay_dat}/{len(g["theo_ngay"]["gbm_ls"])}'
        kq['tuan_moi'][h] = g
        ket_luan.append(so_ls >= TIEU_CHI)
        print(f'{h:>2} phut | {len(b):,} o | giu nguyen {g["giu_nguyen"]["mae"]:.3f} | lich su {g["lich_su"]["mae"]:.3f} '
              f'(dung thu {dung_thu:.0%}) | ho so {g["ho_so"]["mae"]:.3f} | GBM+ho so {g["gbm_ls"]["mae"]:.3f} -> thap hon '
              f'lich su {so_ls:.1f}%, ho so {so_hs:.1f}% | ngay dat {g["ngay_dat_tieu_chi"]}', flush=True)
        print(f'        F1 ket: lich su {g["lich_su"]["f1_ket"]:.3f} ho so {g["ho_so"]["f1_ket"]:.3f} '
              f'GBM {g["gbm_ls"]["f1_ket"]:.3f} | ngay thuong {g["ngay_thuong"]} | cuoi tuan {g["cuoi_tuan"]}')
        print(f'        theo ngay GBM {g["theo_ngay"]["gbm_ls"]}')
        print(f'        theo ngay LS  {g["theo_ngay"]["lich_su"]}')
        print(f'        theo ngay HS  {g["theo_ngay"]["ho_so"]}')
        if 'tu_kiem' in g:
            print(f'        tu kiem voi {os.path.basename(tep_moi)}: {g["tu_kiem"]}')
    kq['dat'] = all(ket_luan)
    print('TIEU CHI (GBM+ho so thap hon lich su >= 10% o ca 3 tam):', 'DAT' if kq['dat'] else 'KHONG DAT')

    # Dự báo "bây giờ" ở các khung cuối của tệp TEP_CU (QĐ-034: tệp 13/11).
    if os.path.exists(TEP_CU) and not bo_loi:
        c = pd.read_parquet(TEP_CU, columns=['khung', 'doan', 'du_15', 'du_30', 'du_60'])
        cuoi_cu = c['khung'].max()
        d = bang.d[['khung', 'doan']].reset_index().merge(c, on=['khung', 'doan'])
        for h, y in NHAN.items():
            x = d[d['khung'] + pd.Timedelta(minutes=int(h)) > cuoi_cu]
            b = bang.nhan(bang.d.loc[x['index'].to_numpy()], y)
            if not len(b):
                continue
            luc_do = x.set_index('index').loc[b.index, f'du_{h}'].to_numpy()
            m, _ = moc(bang, lich_su, b, h)
            m['gbm_ls_luc_do'] = luc_do
            m['gbm_ls_tinh_lai'] = du_gbm(bang, mh, b, h)
            yt, r, gio = b[y].to_numpy(), b['r'].to_numpy(), b['khung'].dt.hour.to_numpy()
            g = {k: danh_gia(yt, v, r, gio)['mae'] for k, v in m.items()}
            g['khung'] = f'{b["khung"].min():%d/%m %H:%M} -> {b["khung"].max():%H:%M}'
            g['o'] = int(len(b))
            g['lech_luc_do_tinh_lai_lon_nhat'] = float(np.abs(luc_do - m['gbm_ls_tinh_lai']).max())
            kq['bay_gio'][h] = g
            print(f'bay gio {os.path.basename(TEP_CU)[14:24]} {h:>2} phut | {g["khung"]} | {g["o"]:,} o | MAE luc do {g["gbm_ls_luc_do"]:.3f} | '
                  f'tinh lai {g["gbm_ls_tinh_lai"]:.3f} (lech max {g["lech_luc_do_tinh_lai_lon_nhat"]:.2e}) | '
                  f'lich su {g["lich_su"]:.3f} | ho so {g["ho_so"]:.3f} | giu nguyen {g["giu_nguyen"]:.3f}')

    tep = os.path.join(RA, f'kiem_tuan_moi_{cuoi:%Y-%m-%d}{"_bo_loi_31_10" if bo_loi else ""}.json')
    with open(tep, 'w', encoding='utf-8') as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)
    print(f'-> {tep} ({time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()

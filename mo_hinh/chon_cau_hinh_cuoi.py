"""
QĐ-053 (ghi 09/12/2026 15:28, TRƯỚC khi chạy): chọn cấu hình cho lần train cuối trên tuần 03/12 → 08/12 — tuần ĐÃ chấm ở
QĐ-052. Cùng phần học 29/10 → 02/12 19:45, dữ liệu cắt ở 08/12 23:45, cùng bộ ô chặt với QĐ-052.

  V0  như giữa kỳ (trần 400; gốc r / r / hồ sơ NT/CT): dùng lại A_V0_15, A_V0_60 của QĐ-052.
  V2  V0 + hồ sơ theo thứ (THEM_THU), trần 1.000: dùng lại A_V2_30; học mới 15, 60 phút.
  V3  V2 + GỐC = hồ sơ theo thứ ở giờ đích (thiếu -> hồ sơ NT/CT -> r): học mới 30, 60 phút.
Luật: chuỗi từng tầm 15: V0 → V2; 30: V2 → V3; 60: V0 → V2 → V3. Biến thể sau được nhận khi MAE thấp hơn biến thể đang
giữ ≥ 0,2%. Tự kiểm: A của QĐ-052 và LS chấm lại phải ra đúng số đã báo. Số ở đây là số CHỌN (lạc quan).

Chạy:  BO_LOI_NGUON=1 python chon_cau_hinh_cuoi.py     (~1,5–2 giờ; mô hình lưu ngay, chạy lại thì dùng lại, --hoc-lai để học lại)
Ra:    mo_hinh/ket_qua/chon_cau_hinh_cuoi/ket_qua.json, *.joblib (không lên git)
"""
import json
import os
import sys
import time

import joblib
import numpy as np
import pandas as pd

from dac_trung import NHAN, THEM_THU, BangHoc, tra_bo_nho_dem
from du_bao_moi import CAU_HINH, LO_DU_BAO
from kiem_tuan_moi import moc, thap_hon
from moc_so_sanh import RA, LichSu, danh_gia, mae_theo_ngay
from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm
from train_giua_ky import TIEU_CHI, bootstrap_ngay

DAU = pd.Timestamp('2026-12-03 00:00')
CUOI = pd.Timestamp('2026-12-08 23:45')
HET_HOC = '2026-12-02 19:45'
RA_QD52 = os.path.join(RA, 'kiem_tuan_03_12')
RA_C = os.path.join(RA, 'chon_cau_hinh_cuoi')
NGUONG = 0.2                                       # % MAE — như QĐ-051
TRAN = {'V0': 400, 'V2': 1000, 'V3': 1000}
CHUOI = {'15': ['V0', 'V2'], '30': ['V2', 'V3'], '60': ['V0', 'V2', 'V3']}
A_QD52 = {'15': 'V0', '30': 'V2', '60': 'V0'}      # mô hình A đã học ở QĐ-052
DA_BAO = {'A': {'15': 5.273, '30': 5.854, '60': 5.952}, 'lich_su': {'15': 6.489, '30': 6.494, '60': 6.507}}
HOC = [('V2', '15'), ('V3', '30'), ('V2', '60'), ('V3', '60')]   # ngắn trước


def goc_bt(bt, h, d, X):
    """Gốc của đích học / dự báo. V0, V2: như du_bao_moi.goc (r, hoặc hồ sơ NT/CT ở giờ đích, thiếu -> r).
    V3: hồ sơ theo thứ ở giờ đích, thiếu -> hồ sơ NT/CT -> r."""
    r = d['r'].to_numpy()
    if bt == 'V3':
        hs = X['r_thu_dich'].to_numpy()
        hs = np.where(np.isnan(hs), X['r_ls_dich'].to_numpy(), hs)
    elif CAU_HINH[h][1] == 'r':
        return r
    else:
        hs = X['r_ls_dich'].to_numpy()
    return np.where(np.isnan(hs), r, hs)


def hoc(bt, h):
    """Học V2 / V3 cho tầm h: dựng bảng ở đây và bỏ hẳn trước khi fit (không ai khác giữ tham chiếu)."""
    bang = BangHoc(het_hoc=HET_HOC, cuoi=CUOI, ho_so_thu=True)
    y = NHAN[h]
    a = bang.nhan(bang.hoc, y)
    X = bang.X(a, int(h))
    dich, n = a[y].to_numpy() - goc_bt(bt, h, a, X), len(a)
    kho = [X]
    cot_loai = list(X.columns).index('loai')
    del a, X, bang
    tra_bo_nho_dem()
    m = tao_gbm(CAU_HINH[h][0], cot_loai)
    m.set_params(max_iter=TRAN[bt])
    fit_tiet_kiem(m, kho, dich)
    return m, n


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    t0 = time.time()
    os.makedirs(RA_C, exist_ok=True)
    mh = {h: {} for h in NHAN}
    for h, bt in A_QD52.items():
        mh[h][bt] = joblib.load(os.path.join(RA_QD52, f'A_{bt}_{h}.joblib'))
    for bt, h in HOC:
        tep = os.path.join(RA_C, f'{bt}_{h}.joblib')
        if os.path.exists(tep) and '--hoc-lai' not in sys.argv:
            mh[h][bt] = joblib.load(tep)
            print(f'dung lai {os.path.basename(tep)} ({mh[h][bt].n_iter_} vong)', flush=True)
            continue
        t = time.time()
        m, n = hoc(bt, h)
        joblib.dump(m, tep)
        mh[h][bt] = m
        print(f'hoc {bt} {h} phut: {n:,} dong, {m.n_iter_} vong, {time.time() - t:.0f}s', flush=True)
        tra_bo_nho_dem()

    bang = BangHoc(het_hoc=HET_HOC, cuoi=CUOI, ho_so_thu=True)
    if pd.Timestamp(bang.khung[-1]) < CUOI:
        sys.exit(f'DUNG: du lieu moi toi {pd.Timestamp(bang.khung[-1])}, can toi {CUOI}')
    lich_su = LichSu(bang.hoc)
    kiem = bang.kiem[bang.kiem['khung'] >= DAU]
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'hoc_toi': str(bang.het_hoc), 'kiem_tu': str(DAU),
          'kiem_toi': str(CUOI), 'nguong_chon_pt': NGUONG, 'chuoi': CHUOI,
          'so_vong': {h: {bt: int(m.n_iter_) for bt, m in d.items()} for h, d in mh.items()}, 'tam': {}}
    lech = []
    for h, y in NHAN.items():
        b = bang.nhan(kiem, y)
        b = b[b['khung'] + pd.Timedelta(minutes=int(h)) <= CUOI]
        du = {bt: np.empty(len(b)) for bt in mh[h]}
        for i in range(0, len(b), LO_DU_BAO):
            bi = b.iloc[i:i + LO_DU_BAO]
            Xb = bang.X(bi, int(h))
            X0 = Xb.drop(columns=THEM_THU)
            for bt, m in mh[h].items():
                du[bt][i:i + len(bi)] = np.clip(goc_bt(bt, h, bi, Xb) + m.predict(X0 if bt == 'V0' else Xb), 0, 1)
            del Xb, X0
        mo, dung_thu = moc(bang, lich_su, b, h)
        yt, r, gio = b[y].to_numpy(), b['r'].to_numpy(), b['khung'].dt.hour.to_numpy()
        ngay = b['khung'].dt.strftime('%Y-%m-%d').to_numpy()
        tat_ca = {'lich_su': mo['lich_su'], 'ho_so': mo['ho_so'], **du}
        g = {k: danh_gia(yt, v, r, gio) for k, v in tat_ca.items()}
        mae = {k: g[k]['mae'] for k in tat_ca}
        theo_ngay = {k: mae_theo_ngay(yt, v, ngay) for k, v in tat_ca.items()}
        if abs(mae[A_QD52[h]] - DA_BAO['A'][h]) > 0.002:
            lech.append(f'A {A_QD52[h]} {h} phut {mae[A_QD52[h]]} (da bao {DA_BAO["A"][h]})')
        if abs(mae['lich_su'] - DA_BAO['lich_su'][h]) > 0.002:
            lech.append(f'LS {h} phut {mae["lich_su"]} (da bao {DA_BAO["lich_su"][h]})')
        giu, buoc = CHUOI[h][0], []
        for bt in CHUOI[h][1:]:
            giam = thap_hon(mae[bt], mae[giu])
            buoc.append({'thu': bt, 'so_voi': giu, 'giam_pt': giam, 'nhan': bool(giam >= NGUONG)})
            if giam >= NGUONG:
                giu = bt
        kq['tam'][h] = {
            'o': int(len(b)), 'lich_su_dung_thu': round(dung_thu, 4), 'danh_gia': g, 'mae': mae, 'theo_ngay': theo_ngay,
            'thap_hon_lich_su_pt': {bt: thap_hon(mae[bt], mae['lich_su']) for bt in mh[h]},
            'thap_hon_ho_so_pt': {bt: thap_hon(mae[bt], mae['ho_so']) for bt in mh[h]},
            'bootstrap_so_lich_su': {bt: bootstrap_ngay(theo_ngay[bt], theo_ngay['lich_su']) for bt in mh[h]},
            'buoc': buoc, 'chon': giu}
        print(f'{h:>2} phut | {len(b):,} o | LS {mae["lich_su"]:.3f} | HS {mae["ho_so"]:.3f} | '
              + ' | '.join(f'{bt} {mae[bt]:.3f}' for bt in CHUOI[h])
              + ' | ' + ', '.join(f'{s["thu"]} so {s["so_voi"]} {s["giam_pt"]:+.2f}%{" NHAN" if s["nhan"] else ""}'
                                  for s in buoc)
              + f' -> chon {giu}, thap hon LS {kq["tam"][h]["thap_hon_lich_su_pt"][giu]:.2f}% (so CHON, lac quan)',
              flush=True)
        del b, du, mo
    kq['chon'] = {h: kq['tam'][h]['chon'] for h in NHAN}
    kq['chon_qua_vach_tuan_nay'] = all(kq['tam'][h]['thap_hon_lich_su_pt'][kq['chon'][h]] >= TIEU_CHI for h in NHAN)
    kq['tu_kiem'] = 'khop' if not lech else lech
    with open(os.path.join(RA_C, 'ket_qua.json'), 'w', encoding='utf-8') as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)
    if lech:
        sys.exit('KHONG KHOP so da bao -> dung, khong dung ket qua chon: ' + '; '.join(lech))
    print(f'tu kiem A / LS khop so da bao. chon {kq["chon"]} -> {RA_C} ({time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()

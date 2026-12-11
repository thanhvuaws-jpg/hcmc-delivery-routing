"""
QĐ-056 (ghi 10/12/2026 18:30, TRƯỚC khi chạy): học trên một phần số dòng thì MAE tăng bao nhiêu? — để lần train cuối
(~12 tuần, 55–60 triệu dòng) vừa bộ nhớ máy.
  Cấu hình chốt: 15 phút V0 (63 lá, trần 400, không THEM_THU, gốc r); 30 phút G2 gốc V3 (255 lá, msl 500, trần 2.000);
  60 phút G2 gốc hồ sơ NT/CT (255 lá, msl 500, trần 1.000 — như mô hình 100% đã có).
  Phần học 29/10 → 02/12 19:45; lấy ngẫu nhiên 50% và 30% dòng học (hoán vị hạt 42, mẫu 30% nằm trong mẫu 50%).
  Bản 100% là mô hình đã có (A_V0_15, 30_G2_xac_nhan, G2_xac_nhan 60 phút).
  Chấm bộ ô chặt 03/12 → 08/12; tự kiểm bản 100% / LS = 5,273 / 5,795 / 5,897 và 6,489 / 6,494 / 6,507.
  Luật: tỉ lệ f dùng được nếu MAE tăng so với 100% dưới 0,2% ở CẢ 3 tầm.

Chạy:  BO_LOI_NGUON=1 python thu_lay_mau.py      (~1,5–2 giờ; mỗi mô hình học trong tiến trình riêng, lưu ngay, chạy lại
       thì dùng lại)
Ra:    mo_hinh/ket_qua/thu_lay_mau/ket_qua.json, *.joblib (không lên git)
"""
import json
import os
import subprocess
import sys
import time

import joblib
import numpy as np
import pandas as pd

from chon_cau_hinh_cuoi import goc_bt
from dac_trung import NHAN, THEM_THU, BangHoc, tra_bo_nho_dem
from do_cay_to import XAC, bo_nho
from du_bao_moi import CAU_HINH, LO_DU_BAO
from kiem_tuan_moi import moc, thap_hon
from moc_so_sanh import RA, LichSu, danh_gia, mae_theo_ngay
from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm

RA_L = os.path.join(RA, 'thu_lay_mau')
TY_LE = [0.5, 0.3]
HAT = 42
NGUONG = 0.2
CAU = {
    '15': {'goc': 'V0', 'bo_thu': True, 'tham_so': {'max_iter': 400},
           'tep_100': os.path.join(RA, 'kiem_tuan_03_12', 'A_V0_15.joblib'), 'da_bao': 5.273, 'ls': 6.489},
    '30': {'goc': 'V3', 'bo_thu': False, 'tham_so': {'max_leaf_nodes': 255, 'min_samples_leaf': 500, 'max_iter': 2000},
           'tep_100': os.path.join(RA, 'do_cay_to', '30_G2_xac_nhan.joblib'), 'da_bao': 5.795, 'ls': 6.494},
    '60': {'goc': 'V2', 'bo_thu': False, 'tham_so': {'max_leaf_nodes': 255, 'min_samples_leaf': 500, 'max_iter': 1000},
           'tep_100': os.path.join(RA, 'do_60_phut', 'G2_xac_nhan.joblib'), 'da_bao': 5.897, 'ls': 6.507},
}


def tep(h, f):
    return os.path.join(RA_L, f'{h}_{int(round(f * 100))}.joblib')


def mae(yt, du):
    return round(float(np.abs(yt - du).mean() * 100), 3)


def hoc_mot(h, f):
    """Tiến trình con: dựng bảng, lấy mẫu f dòng học, học, lưu."""
    f = float(f)
    cf = CAU[h]
    t = time.time()
    bang = BangHoc(het_hoc=XAC['het_hoc'], cuoi=XAC['cuoi'], ho_so_thu=True)
    y = NHAN[h]
    a = bang.nhan(bang.hoc, y)
    bang.d = bang.hoc = bang.kiem = None
    tra_bo_nho_dem()
    X = bang.X(a, int(h))
    dich = a[y].to_numpy() - goc_bt(cf['goc'], h, a, X)
    if cf['bo_thu']:
        X = X.drop(columns=THEM_THU)
    n_du = len(a)
    del a, bang
    hv = np.random.default_rng(HAT).permutation(n_du)
    chon = np.sort(hv[:int(round(f * n_du))])
    kho = [X.iloc[chon]]
    dich = dich[chon]
    cot_loai = list(kho[0].columns).index('loai')
    del X, hv
    tra_bo_nho_dem()
    bo_nho(f'{h} phut {f:.0%}: con {len(chon):,} / {n_du:,} dong truoc khi fit')
    m = tao_gbm(CAU_HINH[h][0], cot_loai).set_params(**cf['tham_so'])
    fit_tiet_kiem(m, kho, dich)
    bo_nho(f'{h} phut {f:.0%}: fit xong')
    joblib.dump(m, tep(h, f))
    with open(tep(h, f) + '.json', 'w', encoding='utf-8') as g:
        json.dump({'dong': int(len(chon)), 'dong_du': int(n_du), 'vong': int(m.n_iter_), 'giay': round(time.time() - t)}, g)
    print(f'  (con) {h} phut {f:.0%}: {len(chon):,} / {n_du:,} dong, {m.n_iter_} vong, {time.time() - t:.0f}s', flush=True)


def cham(h, mh):
    """mh: {nhãn: mô hình}. Dự báo trên bộ ô chặt 03/12 → 08/12, kèm LS / hồ sơ NT/CT."""
    cf = CAU[h]
    bang = BangHoc(het_hoc=XAC['het_hoc'], cuoi=XAC['cuoi'], ho_so_thu=True)
    if pd.Timestamp(bang.khung[-1]) < XAC['cuoi']:
        sys.exit(f'DUNG: du lieu moi toi {pd.Timestamp(bang.khung[-1])}, can toi {XAC["cuoi"]}')
    lich_su = LichSu(bang.hoc)
    y = NHAN[h]
    kiem = bang.kiem[bang.kiem['khung'] >= XAC['dau']]
    b = bang.nhan(kiem, y)
    b = b[b['khung'] + pd.Timedelta(minutes=int(h)) <= XAC['cuoi']]
    du = {k: np.empty(len(b)) for k in mh}
    for i in range(0, len(b), LO_DU_BAO):
        bi = b.iloc[i:i + LO_DU_BAO]
        Xb = bang.X(bi, int(h))
        g = goc_bt(cf['goc'], h, bi, Xb)
        if cf['bo_thu']:
            Xb = Xb.drop(columns=THEM_THU)
        for k, m in mh.items():
            du[k][i:i + len(bi)] = np.clip(g + m.predict(Xb), 0, 1)
        del Xb
    mo, _ = moc(bang, lich_su, b, h)
    kq = {'yt': b[y].to_numpy(), 'r': b['r'].to_numpy(), 'gio': b['khung'].dt.hour.to_numpy(),
          'ngay': b['khung'].dt.strftime('%Y-%m-%d').to_numpy(), 'ls': np.asarray(mo['lich_su'], np.float64), 'du': du}
    del bang, lich_su, kiem, b, mo
    tra_bo_nho_dem()
    return kq


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if '--hoc' in sys.argv:
        i = sys.argv.index('--hoc')
        hoc_mot(sys.argv[i + 1], sys.argv[i + 2])
        return
    t0 = time.time()
    os.makedirs(RA_L, exist_ok=True)
    # Học hết trước (mỗi mô hình một tiến trình con, tiến trình mẹ chưa dựng bảng nào), rồi mới chấm.
    for h in CAU:
        for f in TY_LE:
            if not os.path.exists(tep(h, f)):
                t = time.time()
                subprocess.run([sys.executable, os.path.abspath(__file__), '--hoc', h, str(f)], check=True)
                print(f'hoc {h} phut {f:.0%} xong ({time.time() - t:.0f}s)', flush=True)
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'hoc_toi': XAC['het_hoc'], 'kiem_tu': str(XAC['dau']),
          'kiem_toi': str(XAC['cuoi']), 'ty_le': [1.0] + TY_LE, 'hat': HAT, 'nguong_pt': NGUONG, 'tam': {}}
    lech = []
    for h, cf in CAU.items():
        mh = {'100': joblib.load(cf['tep_100'])}
        hoc_info = {'100': {'vong': int(mh['100'].n_iter_)}}
        for f in TY_LE:
            k = str(int(round(f * 100)))
            mh[k] = joblib.load(tep(h, f))
            with open(tep(h, f) + '.json', encoding='utf-8') as g:
                hoc_info[k] = json.load(g)
        c = cham(h, mh)
        yt = c['yt']
        me = {k: mae(yt, v) for k, v in c['du'].items()}
        mls = mae(yt, c['ls'])
        if abs(me['100'] - cf['da_bao']) > 0.002:
            lech.append(f'{h} phut 100%: {me["100"]} (da bao {cf["da_bao"]})')
        if abs(mls - cf['ls']) > 0.002:
            lech.append(f'{h} phut LS: {mls} (da bao {cf["ls"]})')
        tang = {k: round(100 * (me[k] / me['100'] - 1), 2) for k in me if k != '100'}
        kq['tam'][h] = {
            'o': int(len(yt)), 'hoc': hoc_info, 'mae': {'lich_su': mls, **me}, 'tang_so_100_pt': tang,
            'thap_hon_lich_su_pt': {k: thap_hon(me[k], mls) for k in me},
            'danh_gia': {k: danh_gia(yt, v, c['r'], c['gio']) for k, v in c['du'].items()},
            'theo_ngay': {k: mae_theo_ngay(yt, v, c['ngay']) for k, v in {'lich_su': c['ls'], **c['du']}.items()}}
        print(f'{h} phut | {len(yt):,} o | LS {mls:.3f} | 100% {me["100"]:.3f} | '
              + ' | '.join(f'{k}% {me[k]:.3f} ({tang[k]:+.2f}%, {hoc_info[k]["dong"]:,} dong, {hoc_info[k]["vong"]} vong)'
                           for k in tang), flush=True)
        del c, mh
        tra_bo_nho_dem()
    kq['dung_duoc'] = {str(int(round(f * 100))): all(kq['tam'][h]['tang_so_100_pt'][str(int(round(f * 100)))] < NGUONG
                                                      for h in CAU) for f in TY_LE}
    kq['tu_kiem'] = 'khop' if not lech else lech
    with open(os.path.join(RA_L, 'ket_qua.json'), 'w', encoding='utf-8') as g:
        json.dump(kq, g, ensure_ascii=False, indent=1)
    if lech:
        sys.exit('KHONG KHOP so da bao -> khong dung ket qua: ' + '; '.join(lech))
    print(f'tu kiem khop. dung duoc (tang < {NGUONG}% ca 3 tam): {kq["dung_duoc"]} -> {RA_L} ({time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()

"""
QĐ-054 (ghi 09/12/2026 19:41, TRƯỚC khi chạy): chỉ 60 phút — dò cây to hơn và trộn với LS / hồ sơ NT/CT trên TUẦN TRONG
27/11 → 02/12 (học tới 26/11 19:45), rồi xác nhận một lần trên 03/12 → 08/12 (học tới 02/12 19:45).
  Bước 1  tự kiểm V2_60 của QĐ-051 / LS = 5,937 / 6,592 TRƯỚC khi học; học G1 (127 lá), G2 (255 lá, msl 500);
          chuỗi G0 → G1 → G2 (nhận khi MAE giảm ≥ 0,2%); trộn (1 − a − b)·GBM + a·LS + b·HS trên bản đã chọn.
  Bước 2  học lại bản G đã chọn trên phần học đầy đủ (G0 thì dùng lại V2_60 của QĐ-053), giữ (a, b);
          tự kiểm V2 / LS = 5,933 / 6,507; thay V2 nếu MAE thấp hơn ≥ 0,2%.
Số ở đây vẫn là số lạc quan (03/12 → 08/12 đã thấy), không phải số báo cáo.

Chạy:  BO_LOI_NGUON=1 python do_60_phut.py      (~2–2,5 giờ; mô hình lưu ngay, chạy lại thì dùng lại, --hoc-lai để học lại)
Ra:    mo_hinh/ket_qua/do_60_phut/ket_qua.json, *.joblib (không lên git)
"""
import json
import os
import sys
import time

import joblib
import numpy as np
import pandas as pd

from dac_trung import NHAN, BangHoc, tra_bo_nho_dem
from du_bao_moi import CAU_HINH, LO_DU_BAO, goc
from kiem_tuan_moi import moc, thap_hon
from moc_so_sanh import RA, LichSu, danh_gia, mae_theo_ngay
from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm
from train_giua_ky import TIEU_CHI, bootstrap_ngay

H = '60'
RA_D = os.path.join(RA, 'do_60_phut')
NGUONG = 0.2                                       # % MAE — như QĐ-051 / 053
TRAN = 1000
LUOI = {'G0': {}, 'G1': {'max_leaf_nodes': 127, 'min_samples_leaf': 200},
        'G2': {'max_leaf_nodes': 255, 'min_samples_leaf': 500}}
CHUOI = ['G0', 'G1', 'G2']
BUOC_TRON = [round(0.05 * i, 2) for i in range(11)]  # 0 → 0,5
TRAN_TRON = 0.5
TRONG = {'ten': 'trong', 'het_hoc': '2026-11-26 19:45', 'dau': pd.Timestamp('2026-11-27 00:00'),
         'cuoi': pd.Timestamp('2026-12-02 23:45'), 'g0': os.path.join(RA, 'thu_cai_tien_cuoi', 'V2_60.joblib'),
         'da_bao': {'G0': 5.937, 'lich_su': 6.592}}
XAC = {'ten': 'xac_nhan', 'het_hoc': '2026-12-02 19:45', 'dau': pd.Timestamp('2026-12-03 00:00'),
       'cuoi': pd.Timestamp('2026-12-08 23:45'), 'g0': os.path.join(RA, 'chon_cau_hinh_cuoi', 'V2_60.joblib'),
       'da_bao': {'G0': 5.933, 'lich_su': 6.507}}


def mae(yt, du):
    return round(float(np.abs(yt - du).mean() * 100), 3)


def hoc(moc_, g):
    """Học bản g của lưới (như V2 60 phút): dựng bảng ở đây và bỏ hẳn trước khi fit."""
    bang = BangHoc(het_hoc=moc_['het_hoc'], cuoi=moc_['cuoi'], ho_so_thu=True)
    y = NHAN[H]
    a = bang.nhan(bang.hoc, y)
    X = bang.X(a, int(H))
    dich, n = a[y].to_numpy() - goc(bang, a, H, X, CAU_HINH), len(a)
    kho = [X]
    cot_loai = list(X.columns).index('loai')
    del a, X, bang
    tra_bo_nho_dem()
    m = tao_gbm(CAU_HINH[H][0], cot_loai)
    m.set_params(max_iter=TRAN, **LUOI[g])
    fit_tiet_kiem(m, kho, dich)
    return m, n


def lay_mo_hinh(moc_, g):
    if g == 'G0':
        return joblib.load(moc_['g0'])
    tep = os.path.join(RA_D, f'{g}_{moc_["ten"]}.joblib')
    if os.path.exists(tep) and '--hoc-lai' not in sys.argv:
        m = joblib.load(tep)
        print(f'dung lai {os.path.basename(tep)} ({m.n_iter_} vong)', flush=True)
        return m
    t = time.time()
    m, n = hoc(moc_, g)
    joblib.dump(m, tep)
    print(f'hoc {g} ({moc_["ten"]}): {n:,} dong, {m.n_iter_} vong, {time.time() - t:.0f}s', flush=True)
    tra_bo_nho_dem()
    return m


def cham(moc_, mh):
    """Dự báo các mô hình mh trên bộ ô chặt của moc_ (khung ≥ dau, giờ đích ≤ cuoi), kèm LS / hồ sơ NT/CT."""
    bang = BangHoc(het_hoc=moc_['het_hoc'], cuoi=moc_['cuoi'], ho_so_thu=True)
    if pd.Timestamp(bang.khung[-1]) < moc_['cuoi']:
        sys.exit(f'DUNG: du lieu moi toi {pd.Timestamp(bang.khung[-1])}, can toi {moc_["cuoi"]}')
    lich_su = LichSu(bang.hoc)
    y = NHAN[H]
    kiem = bang.kiem[bang.kiem['khung'] >= moc_['dau']]
    b = bang.nhan(kiem, y)
    b = b[b['khung'] + pd.Timedelta(minutes=int(H)) <= moc_['cuoi']]
    du = {g: np.empty(len(b)) for g in mh}
    for i in range(0, len(b), LO_DU_BAO):
        bi = b.iloc[i:i + LO_DU_BAO]
        Xb = bang.X(bi, int(H))
        g0 = goc(bang, bi, H, Xb, CAU_HINH)
        for g, m in mh.items():
            du[g][i:i + len(bi)] = np.clip(g0 + m.predict(Xb), 0, 1)
        del Xb
    mo, dung_thu = moc(bang, lich_su, b, H)
    kq = {'yt': b[y].to_numpy(), 'r': b['r'].to_numpy(), 'gio': b['khung'].dt.hour.to_numpy(),
          'ngay': b['khung'].dt.strftime('%Y-%m-%d').to_numpy(), 'ls': np.asarray(mo['lich_su'], np.float64),
          'hs': np.asarray(mo['ho_so'], np.float64), 'du': du, 'dung_thu': round(float(dung_thu), 4)}
    if np.isnan(kq['ls']).any() or np.isnan(kq['hs']).any():
        sys.exit('DUNG: LS / ho so co NaN -> khong tron duoc')
    del bang, lich_su, kiem, b, mo
    tra_bo_nho_dem()
    return kq


def tron(du, ls, hs, a, b):
    return (1 - a - b) * du + a * ls + b * hs


def do_tron(yt, du, ls, hs):
    """Lưới (a, b), a + b ≤ 0,5; trả (a, b) có MAE nhỏ nhất (hòa thì giữ cái gặp trước, tức ít trộn hơn) và cả bảng."""
    tot, bang_tron = (mae(yt, du), 0.0, 0.0), []
    for a in BUOC_TRON:
        for b in BUOC_TRON:
            if a + b > TRAN_TRON + 1e-9:
                continue
            e = mae(yt, tron(du, ls, hs, a, b))
            bang_tron.append([a, b, e])
            if e < tot[0]:
                tot = (e, a, b)
    return tot, bang_tron


def tu_kiem(moc_, m_g0, m_ls):
    lech = []
    if abs(m_g0 - moc_['da_bao']['G0']) > 0.002:
        lech.append(f'G0 ({moc_["ten"]}) {m_g0} (da bao {moc_["da_bao"]["G0"]})')
    if abs(m_ls - moc_['da_bao']['lich_su']) > 0.002:
        lech.append(f'LS ({moc_["ten"]}) {m_ls} (da bao {moc_["da_bao"]["lich_su"]})')
    return lech


def luu(kq):
    with open(os.path.join(RA_D, 'ket_qua.json'), 'w', encoding='utf-8') as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    t0 = time.time()
    os.makedirs(RA_D, exist_ok=True)
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'tam': H, 'nguong_chon_pt': NGUONG, 'luoi': LUOI,
          'chuoi': CHUOI, 'tron': {'buoc': BUOC_TRON, 'a_cong_b_toi_da': TRAN_TRON}}

    # ---- Bước 1a: tự kiểm trên tuần trong, TRƯỚC khi học gì
    mh = {'G0': lay_mo_hinh(TRONG, 'G0')}
    c = cham(TRONG, mh)
    yt = c['yt']
    m0, mls = mae(yt, c['du']['G0']), mae(yt, c['ls'])
    lech = tu_kiem(TRONG, m0, mls)
    kq['trong'] = {'hoc_toi': TRONG['het_hoc'], 'kiem_tu': str(TRONG['dau']), 'kiem_toi': str(TRONG['cuoi']), 'o': int(len(yt)),
                   'lich_su_dung_thu': c['dung_thu'], 'tu_kiem': 'khop' if not lech else lech}
    if lech:
        luu(kq)
        sys.exit('KHONG KHOP so da bao (tuan trong) -> dung truoc khi hoc: ' + '; '.join(lech))
    print(f'tu kiem tuan trong khop: G0 {m0:.3f}, LS {mls:.3f} ({len(yt):,} o)', flush=True)

    # ---- Bước 1b: học G1, G2 trên phần học trong, chấm cùng bộ ô
    for g in CHUOI[1:]:
        mh_g = lay_mo_hinh(TRONG, g)
        c2 = cham(TRONG, {g: mh_g})
        if len(c2['yt']) != len(yt) or not np.array_equal(c2['yt'], yt):
            sys.exit('DUNG: bo o tuan trong khac giua hai lan cham')
        c['du'][g] = c2['du'][g]
        kq['trong'].setdefault('so_vong', {})[g] = int(mh_g.n_iter_)
        del mh_g, c2
        tra_bo_nho_dem()
    kq['trong']['so_vong']['G0'] = int(mh['G0'].n_iter_)
    del mh
    ma = {g: mae(yt, c['du'][g]) for g in CHUOI}
    giu, buoc = CHUOI[0], []
    for g in CHUOI[1:]:
        giam = thap_hon(ma[g], ma[giu])
        buoc.append({'thu': g, 'so_voi': giu, 'giam_pt': giam, 'nhan': bool(giam >= NGUONG)})
        if giam >= NGUONG:
            giu = g
    (e_tron, a, b), bang_tron = do_tron(yt, c['du'][giu], c['ls'], c['hs'])
    a_tot, b_tot = a, b
    giam_tron = thap_hon(e_tron, ma[giu])
    nhan_tron = bool(giam_tron >= NGUONG and (a, b) != (0.0, 0.0))
    if not nhan_tron:
        a, b = 0.0, 0.0
    du_chon = tron(c['du'][giu], c['ls'], c['hs'], a, b)
    m_chon = mae(yt, du_chon)
    kq['trong'].update({
        'mae': {'lich_su': mls, 'ho_so': mae(yt, c['hs']), **ma, 'chon_sau_tron': m_chon},
        'buoc_luoi': buoc, 'chon_luoi': giu,
        'tron_tot_nhat': {'a_ls': a_tot, 'b_hs': b_tot, 'mae': e_tron, 'giam_pt': giam_tron},
        'nhan_tron': nhan_tron, 'a_ls': a, 'b_hs': b, 'bang_tron': bang_tron,
        'thap_hon_lich_su_pt': {**{g: thap_hon(ma[g], mls) for g in CHUOI}, 'chon_sau_tron': thap_hon(m_chon, mls)},
        'theo_ngay': {'lich_su': mae_theo_ngay(yt, c['ls'], c['ngay']), 'chon_sau_tron': mae_theo_ngay(yt, du_chon, c['ngay']),
                      **{g: mae_theo_ngay(yt, c['du'][g], c['ngay']) for g in CHUOI}}})
    print('tuan trong | LS {:.3f} | HS {:.3f} | '.format(mls, kq['trong']['mae']['ho_so'])
          + ' | '.join(f'{g} {ma[g]:.3f}' for g in CHUOI) + ' | '
          + ', '.join(f'{s["thu"]} so {s["so_voi"]} {s["giam_pt"]:+.2f}%{" NHAN" if s["nhan"] else ""}' for s in buoc)
          + f' -> chon {giu}; tron tot nhat a={kq["trong"]["tron_tot_nhat"]["a_ls"]} b={kq["trong"]["tron_tot_nhat"]["b_hs"]}'
            f' MAE {e_tron:.3f} ({giam_tron:+.2f}%){" NHAN" if nhan_tron else " -> khong tron"}'
          + f' | thap hon LS {thap_hon(m_chon, mls):.2f}%', flush=True)
    del c, du_chon
    tra_bo_nho_dem()

    if giu == 'G0' and not nhan_tron:
        kq['ket_luan'] = 'buoc 1 khong nhan gi -> giu V2, khong co gi de xac nhan'
        luu(kq)
        print(f'{kq["ket_luan"]} ({time.time() - t0:.0f}s)')
        return

    # ---- Bước 2: học lại bản đã chọn trên phần học đầy đủ, xác nhận một lần trên 03/12 → 08/12
    mh = {'V2': lay_mo_hinh(XAC, 'G0')}
    if giu != 'G0':
        mh[giu] = lay_mo_hinh(XAC, giu)
    c = cham(XAC, mh)
    yt = c['yt']
    mv2, mls = mae(yt, c['du']['V2']), mae(yt, c['ls'])
    lech = tu_kiem(XAC, mv2, mls)
    du = {'lich_su': c['ls'], 'ho_so': c['hs'], 'V2': c['du']['V2'],
          'moi': tron(c['du'][giu if giu != 'G0' else 'V2'], c['ls'], c['hs'], a, b)}
    if giu != 'G0':
        du['chan_doan_G0_tron'] = tron(c['du']['V2'], c['ls'], c['hs'], a, b)
    g_all = {k: danh_gia(yt, v, c['r'], c['gio']) for k, v in du.items()}
    me = {k: g_all[k]['mae'] for k in du}
    theo_ngay = {k: mae_theo_ngay(yt, v, c['ngay']) for k, v in du.items()}
    giam = thap_hon(me['moi'], me['V2'])
    chon = 'moi' if giam >= NGUONG else 'V2'
    kq['xac_nhan'] = {
        'hoc_toi': XAC['het_hoc'], 'kiem_tu': str(XAC['dau']), 'kiem_toi': str(XAC['cuoi']), 'o': int(len(yt)),
        'lich_su_dung_thu': c['dung_thu'], 'cau_hinh_moi': {'luoi': giu, 'a_ls': a, 'b_hs': b},
        'so_vong': {k: int(m.n_iter_) for k, m in mh.items()}, 'danh_gia': g_all, 'mae': me, 'theo_ngay': theo_ngay,
        'thap_hon_lich_su_pt': {k: thap_hon(me[k], me['lich_su']) for k in du if k not in ('lich_su',)},
        'thap_hon_ho_so_pt': {k: thap_hon(me[k], me['ho_so']) for k in du if k not in ('lich_su', 'ho_so')},
        'bootstrap_so_lich_su': {k: bootstrap_ngay(theo_ngay[k], theo_ngay['lich_su']) for k in du
                                 if k not in ('lich_su', 'ho_so')},
        'moi_so_V2_giam_pt': giam, 'chon': chon,
        'chon_qua_vach': bool(thap_hon(me[chon], me['lich_su']) >= TIEU_CHI),
        'tu_kiem': 'khop' if not lech else lech}
    luu(kq)
    if lech:
        sys.exit('KHONG KHOP so da bao (03/12 -> 08/12) -> khong dung ket qua: ' + '; '.join(lech))
    print(f'xac nhan 03/12 -> 08/12 | {len(yt):,} o | LS {me["lich_su"]:.3f} | HS {me["ho_so"]:.3f} | V2 {me["V2"]:.3f} | '
          f'moi ({giu}, a={a}, b={b}) {me["moi"]:.3f} ({giam:+.2f}%)'
          + (f' | chan doan G0+tron {me["chan_doan_G0_tron"]:.3f}' if 'chan_doan_G0_tron' in me else '')
          + f' -> chon {chon}, thap hon LS {thap_hon(me[chon], me["lich_su"]):.2f}% (so lac quan)', flush=True)
    print(f'tu kiem khop. -> {RA_D} ({time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()

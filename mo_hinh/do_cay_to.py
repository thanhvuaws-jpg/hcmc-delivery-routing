"""
QĐ-055 (ghi 10/12/2026 07:27, TRƯỚC khi chạy): cây to hơn, cùng thủ tục QĐ-054 — dò trên TUẦN TRONG 27/11 → 02/12
(học tới 26/11 19:45), xác nhận một lần trên 03/12 → 08/12 (học tới 02/12 19:45), ngưỡng nhận ≥ 0,2% ở cả hai bước.
  30 phút  gốc V3. Tự kiểm V2_30 (QĐ-051) / LS = 5,860 / 6,584. Tuần trong: G0 (63 lá, msl 200, trần 1.000) so
           G2 (255 lá, msl 500, trần 2.000). Xác nhận: G2 học lại so V3_30 của QĐ-053 (tự kiểm 5,831 / 6,494).
  60 phút  gốc hồ sơ NT/CT. Tự kiểm G2_trong (QĐ-054) / LS = 5,903 / 6,592. Tuần trong: G2 so G3 (511 lá, msl 1.000,
           trần 2.000). Xác nhận: G3 học lại so G2_xac_nhan của QĐ-054 (tự kiểm 5,897 / 6,507).
Số trên 03/12 → 08/12 vẫn là số lạc quan (tuần đã thấy), không phải số báo cáo.

Chạy:  BO_LOI_NGUON=1 python do_cay_to.py      (~5–6 giờ; mô hình lưu ngay, chạy lại thì dùng lại, --hoc-lai để học lại)
Ra:    mo_hinh/ket_qua/do_cay_to/ket_qua.json, *.joblib (không lên git)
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
from dac_trung import NHAN, BangHoc, tra_bo_nho_dem
from du_bao_moi import CAU_HINH, LO_DU_BAO
from kiem_tuan_moi import moc, thap_hon
from moc_so_sanh import RA, LichSu, danh_gia, mae_theo_ngay
from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm
from train_giua_ky import TIEU_CHI, bootstrap_ngay

RA_D = os.path.join(RA, 'do_cay_to')
NGUONG = 0.2
LUOI = {'G0': {'max_leaf_nodes': 63, 'min_samples_leaf': 200, 'max_iter': 1000},
        'G2': {'max_leaf_nodes': 255, 'min_samples_leaf': 500, 'max_iter': 2000},
        'G3': {'max_leaf_nodes': 511, 'min_samples_leaf': 1000, 'max_iter': 2000}}
TRONG = {'ten': 'trong', 'het_hoc': '2026-11-26 19:45', 'dau': pd.Timestamp('2026-11-27 00:00'),
         'cuoi': pd.Timestamp('2026-12-02 23:45')}
XAC = {'ten': 'xac_nhan', 'het_hoc': '2026-12-02 19:45', 'dau': pd.Timestamp('2026-12-03 00:00'),
       'cuoi': pd.Timestamp('2026-12-08 23:45')}
# Mỗi tầm: gốc của các bản dò, mô hình tự kiểm tuần trong, chuỗi dò (bản nào đã có thì dùng lại), bản cũ để xác nhận.
TAM = {
    '30': {'goc': 'V3',
           'kiem_trong': ('V2', os.path.join(RA, 'thu_cai_tien_cuoi', 'V2_30.joblib'), 5.860, 6.584),
           'chuoi': ['G0', 'G2'], 'co_san_trong': {},
           'cu_xac': ('V3', os.path.join(RA, 'chon_cau_hinh_cuoi', 'V3_30.joblib'), 5.831, 6.494)},
    '60': {'goc': 'V2',
           'kiem_trong': ('V2', os.path.join(RA, 'do_60_phut', 'G2_trong.joblib'), 5.903, 6.592),
           'chuoi': ['G2', 'G3'], 'co_san_trong': {'G2': os.path.join(RA, 'do_60_phut', 'G2_trong.joblib')},
           'cu_xac': ('V2', os.path.join(RA, 'do_60_phut', 'G2_xac_nhan.joblib'), 5.897, 6.507)},
}


def mae(yt, du):
    return round(float(np.abs(yt - du).mean() * 100), 3)


def bo_nho(nhan):
    """In bộ nhớ cam kết của tiến trình (hiện tại / đỉnh) và phần còn trống của cả máy — để biết hết bộ nhớ ở bước nào."""
    try:
        import psutil
        mi, vm = psutil.Process().memory_info(), psutil.virtual_memory()
        dinh = getattr(mi, 'peak_pagefile', 0)
        print(f'  [bo nho] {nhan}: giu {mi.private / 2**30:.1f} GiB, dinh {dinh / 2**30:.1f} GiB; '
              f'may con {vm.available / 2**30:.1f} GiB RAM', flush=True)
    except Exception:
        pass


def hoc(moc_, h, bt, g):
    """Học bản g của lưới cho tầm h, gốc bt: dựng bảng ở đây và bỏ hẳn trước khi fit.
    10/12 17:33: lần chạy lại hết bộ nhớ ngay lúc dựng X (2,04 GiB) — lúc đó còn giữ cả bảng d, bản chép phần học, phần
    kiểm tra lẫn a. bang.X chỉ cần dac_trung / fi / ni / H / H7 / chung, nên bỏ d, hoc, kiem ngay sau khi có a. Dữ liệu và
    mô hình không đổi."""
    bang = BangHoc(het_hoc=moc_['het_hoc'], cuoi=moc_['cuoi'], ho_so_thu=True)
    bo_nho('dung xong bang')
    y = NHAN[h]
    a = bang.nhan(bang.hoc, y)
    bang.d = bang.hoc = bang.kiem = None
    tra_bo_nho_dem()
    bo_nho('co a, da bo d / hoc / kiem')
    X = bang.X(a, int(h))
    dich, n = a[y].to_numpy() - goc_bt(bt, h, a, X), len(a)
    kho = [X]
    cot_loai = list(X.columns).index('loai')
    del a, X, bang
    tra_bo_nho_dem()
    bo_nho('chi con X truoc khi fit')
    m = tao_gbm(CAU_HINH[h][0], cot_loai)
    m.set_params(**LUOI[g])
    fit_tiet_kiem(m, kho, dich)
    bo_nho('fit xong')
    return m, n


def tep_mh(moc_, h, g):
    return os.path.join(RA_D, f'{h}_{g}_{moc_["ten"]}.joblib')


def lay(moc_, h, bt, g):
    """Mô hình đã lưu thì dùng lại; chưa có thì học trong TIẾN TRÌNH CON rồi nạp.
    10/12 08:12: học 30 phút G2 trên 22,8 triệu dòng NGAY trong tiến trình đã chấm 2 lần thì hết bộ nhớ (không cấp được
    7,19 GiB) — phần bộ nhớ các lần chấm để lại không trả hết. Tiến trình con chỉ dựng bảng của nó nên đỉnh như lúc học
    trong một tiến trình mới (như chon_cau_hinh_cuoi.py). Mô hình ra y hệt (cùng hàm hoc, cùng random_state)."""
    tep = tep_mh(moc_, h, g)
    if os.path.exists(tep) and '--hoc-lai' not in sys.argv:
        m = joblib.load(tep)
        print(f'dung lai {os.path.basename(tep)} ({m.n_iter_} vong)', flush=True)
        return m
    t = time.time()
    tra_bo_nho_dem()
    try:
        import psutil
        print(f'  (tien trinh me dang giu {psutil.Process().memory_info().private / 2**30:.1f} GiB truoc khi hoc)', flush=True)
    except Exception:
        pass
    subprocess.run([sys.executable, os.path.abspath(__file__), '--hoc', moc_['ten'], h, bt, g], check=True)
    m = joblib.load(tep)
    print(f'hoc {h} phut {g} ({moc_["ten"]}): {m.n_iter_} / {LUOI[g]["max_iter"]} vong, {time.time() - t:.0f}s',
          flush=True)
    return m


def hoc_mot(ten, h, bt, g):
    """Phần tiến trình con: học một mô hình, lưu, thoát."""
    moc_ = TRONG if ten == 'trong' else XAC
    m, n = hoc(moc_, h, bt, g)
    joblib.dump(m, tep_mh(moc_, h, g))
    print(f'  (con) {h} phut {g} ({ten}): {n:,} dong', flush=True)


def cham(moc_, h, mh):
    """mh: {tên: (mô hình, gốc)}. Dự báo trên bộ ô chặt của moc_ (khung ≥ dau, giờ đích ≤ cuoi), kèm LS / hồ sơ NT/CT."""
    bang = BangHoc(het_hoc=moc_['het_hoc'], cuoi=moc_['cuoi'], ho_so_thu=True)
    if pd.Timestamp(bang.khung[-1]) < moc_['cuoi']:
        sys.exit(f'DUNG: du lieu moi toi {pd.Timestamp(bang.khung[-1])}, can toi {moc_["cuoi"]}')
    lich_su = LichSu(bang.hoc)
    y = NHAN[h]
    kiem = bang.kiem[bang.kiem['khung'] >= moc_['dau']]
    b = bang.nhan(kiem, y)
    b = b[b['khung'] + pd.Timedelta(minutes=int(h)) <= moc_['cuoi']]
    du = {k: np.empty(len(b)) for k in mh}
    for i in range(0, len(b), LO_DU_BAO):
        bi = b.iloc[i:i + LO_DU_BAO]
        Xb = bang.X(bi, int(h))
        for k, (m, bt) in mh.items():
            du[k][i:i + len(bi)] = np.clip(goc_bt(bt, h, bi, Xb) + m.predict(Xb), 0, 1)
        del Xb
    mo, dung_thu = moc(bang, lich_su, b, h)
    kq = {'yt': b[y].to_numpy(), 'r': b['r'].to_numpy(), 'gio': b['khung'].dt.hour.to_numpy(),
          'ngay': b['khung'].dt.strftime('%Y-%m-%d').to_numpy(), 'ls': np.asarray(mo['lich_su'], np.float64),
          'hs': np.asarray(mo['ho_so'], np.float64), 'du': du, 'dung_thu': round(float(dung_thu), 4)}
    del bang, lich_su, kiem, b, mo
    tra_bo_nho_dem()
    return kq


def tu_kiem(ten, m_mh, m_ls, da_mh, da_ls):
    lech = []
    if abs(m_mh - da_mh) > 0.002:
        lech.append(f'{ten}: mo hinh {m_mh} (da bao {da_mh})')
    if abs(m_ls - da_ls) > 0.002:
        lech.append(f'{ten}: LS {m_ls} (da bao {da_ls})')
    return lech


def luu(kq):
    with open(os.path.join(RA_D, 'ket_qua.json'), 'w', encoding='utf-8') as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)


def mot_tam(h, kq):
    cf = TAM[h]
    bt = cf['goc']
    out = kq['tam'][h] = {'goc': bt, 'chuoi': cf['chuoi']}

    # ---- Tự kiểm tuần trong, TRƯỚC khi học gì
    bt_k, tep_k, da_k, da_ls = cf['kiem_trong']
    c = cham(TRONG, h, {'kiem': (joblib.load(tep_k), bt_k)})
    yt = c['yt']
    lech = tu_kiem(f'{h} phut tuan trong', mae(yt, c['du']['kiem']), mae(yt, c['ls']), da_k, da_ls)
    out['trong'] = {'o': int(len(yt)), 'lich_su_dung_thu': c['dung_thu'], 'tu_kiem': 'khop' if not lech else lech}
    if lech:
        luu(kq)
        sys.exit('KHONG KHOP so da bao -> dung truoc khi hoc: ' + '; '.join(lech))
    print(f'{h} phut: tu kiem tuan trong khop ({mae(yt, c["du"]["kiem"]):.3f} / LS {mae(yt, c["ls"]):.3f}, {len(yt):,} o)',
          flush=True)
    del c
    tra_bo_nho_dem()

    # ---- Dò trên tuần trong
    mh = {}
    for g in cf['chuoi']:
        mh[g] = (joblib.load(cf['co_san_trong'][g]) if g in cf['co_san_trong'] else lay(TRONG, h, bt, g), bt)
    c = cham(TRONG, h, mh)
    if not np.array_equal(c['yt'], yt):
        sys.exit('DUNG: bo o tuan trong khac giua hai lan cham')
    ma = {g: mae(yt, c['du'][g]) for g in cf['chuoi']}
    ma['lich_su'], ma['ho_so'] = mae(yt, c['ls']), mae(yt, c['hs'])
    giu, buoc = cf['chuoi'][0], []
    for g in cf['chuoi'][1:]:
        giam = thap_hon(ma[g], ma[giu])
        buoc.append({'thu': g, 'so_voi': giu, 'giam_pt': giam, 'nhan': bool(giam >= NGUONG)})
        if giam >= NGUONG:
            giu = g
    out['trong'].update({
        'so_vong': {g: int(m.n_iter_) for g, (m, _) in mh.items()}, 'mae': ma, 'buoc': buoc, 'chon': giu,
        'thap_hon_lich_su_pt': {g: thap_hon(ma[g], ma['lich_su']) for g in cf['chuoi']},
        'theo_ngay': {k: mae_theo_ngay(yt, v, c['ngay']) for k, v in {'lich_su': c['ls'], **c['du']}.items()}})
    print(f'{h} phut tuan trong | LS {ma["lich_su"]:.3f} | HS {ma["ho_so"]:.3f} | '
          + ' | '.join(f'{g} {ma[g]:.3f} ({out["trong"]["so_vong"][g]} vong)' for g in cf['chuoi']) + ' | '
          + ', '.join(f'{s["thu"]} so {s["so_voi"]} {s["giam_pt"]:+.2f}%{" NHAN" if s["nhan"] else ""}' for s in buoc)
          + f' -> chon {giu}', flush=True)
    del c, mh
    tra_bo_nho_dem()
    luu(kq)
    moi = [s['thu'] for s in buoc if s['nhan']]
    if not moi:
        out['ket_luan'] = 'tuan trong khong nhan ban to hon -> giu cau hinh cu, khong xac nhan'
        luu(kq)
        print(f'{h} phut: {out["ket_luan"]}', flush=True)
        return

    # ---- Xác nhận một lần trên 03/12 → 08/12
    bt_c, tep_c, da_c, da_lsx = cf['cu_xac']
    mh = {'cu': (joblib.load(tep_c), bt_c), 'moi': (lay(XAC, h, bt, giu), bt)}
    c = cham(XAC, h, mh)
    yt = c['yt']
    du = {'lich_su': c['ls'], 'ho_so': c['hs'], 'cu': c['du']['cu'], 'moi': c['du']['moi']}
    g_all = {k: danh_gia(yt, v, c['r'], c['gio']) for k, v in du.items()}
    me = {k: g_all[k]['mae'] for k in du}
    lech = tu_kiem(f'{h} phut 03/12 -> 08/12', mae(yt, du['cu']), mae(yt, du['lich_su']), da_c, da_lsx)
    theo_ngay = {k: mae_theo_ngay(yt, v, c['ngay']) for k, v in du.items()}
    giam = thap_hon(me['moi'], me['cu'])
    chon = 'moi' if giam >= NGUONG else 'cu'
    out['xac_nhan'] = {
        'o': int(len(yt)), 'lich_su_dung_thu': c['dung_thu'], 'ban_moi': giu,
        'so_vong': {k: int(m.n_iter_) for k, (m, _) in mh.items()}, 'tran_moi': LUOI[giu]['max_iter'],
        'danh_gia': g_all, 'mae': me, 'theo_ngay': theo_ngay,
        'thap_hon_lich_su_pt': {k: thap_hon(me[k], me['lich_su']) for k in ('ho_so', 'cu', 'moi')},
        'thap_hon_ho_so_pt': {k: thap_hon(me[k], me['ho_so']) for k in ('cu', 'moi')},
        'bootstrap_so_lich_su': {k: bootstrap_ngay(theo_ngay[k], theo_ngay['lich_su']) for k in ('cu', 'moi')},
        'moi_so_cu_giam_pt': giam, 'chon': chon,
        'chon_qua_vach': bool(thap_hon(me[chon], me['lich_su']) >= TIEU_CHI), 'tu_kiem': 'khop' if not lech else lech}
    luu(kq)
    if lech:
        sys.exit('KHONG KHOP so da bao (03/12 -> 08/12) -> khong dung ket qua: ' + '; '.join(lech))
    print(f'{h} phut xac nhan 03/12 -> 08/12 | {len(yt):,} o | LS {me["lich_su"]:.3f} | HS {me["ho_so"]:.3f} | '
          f'cu {me["cu"]:.3f} | moi {giu} {me["moi"]:.3f} ({out["xac_nhan"]["so_vong"]["moi"]} vong, {giam:+.2f}%) '
          f'-> chon {chon}, thap hon LS {thap_hon(me[chon], me["lich_su"]):.2f}% (so lac quan)', flush=True)
    del c, mh, du
    tra_bo_nho_dem()


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if '--hoc' in sys.argv:
        i = sys.argv.index('--hoc')
        hoc_mot(*sys.argv[i + 1:i + 5])
        return
    t0 = time.time()
    os.makedirs(RA_D, exist_ok=True)
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'nguong_chon_pt': NGUONG, 'luoi': LUOI,
          'trong': {k: str(v) for k, v in TRONG.items()}, 'xac_nhan': {k: str(v) for k, v in XAC.items()}, 'tam': {}}
    for h in ('30', '60'):
        mot_tam(h, kq)
    kq['xong_luc'] = time.strftime('%Y-%m-%d %H:%M:%S')
    luu(kq)
    print(f'xong -> {RA_D} ({time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()

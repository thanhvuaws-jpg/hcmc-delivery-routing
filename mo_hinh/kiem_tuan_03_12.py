"""
QĐ-052 (ĐĂNG KÝ TRƯỚC 09/12/2026 ~08:48): chấm tuần 03/12 00:00 → 08/12 23:45 — tuần chưa ai nhìn.

  A (chính)  cấu hình do luật QĐ-051 chọn từng tầm (thu_cai_tien_cuoi/ket_qua.json, mục "chon"), HỌC LẠI với phần học
             29/10 → 02/12 19:45. V0 = như giữa kỳ (trần 400 vòng); V1 = trần 1.000; V2 = trần 1.000 + hồ sơ theo thứ.
  B (phụ)    mô hình giữa kỳ (học tới 26/11 19:45) không học lại, mốc của chính phần học đó — tái lập giữa kỳ.
Bộ ô CHẶT: khung 03/12 00:00 → 08/12 23:45, có r và nhãn, giờ đích ≤ 08/12 23:45. Dữ liệu cắt ở 08/12 23:45.
Tiêu chí: thấp hơn LS (TB theo thứ, chỉ phần học) ≥ 10% ở cả 3 tầm; kèm KC 95% bootstrap theo ngày, mốc hồ sơ NT/CT.
Không chỉnh gì theo tuần này.

Chạy (SAU `BO_LOI_NGUON=1 bash he_thong/cap_nhat_du_lieu.sh` có kiem_du_lieu ĐẠT):
       BO_LOI_NGUON=1 python kiem_tuan_03_12.py --da-dang-ky      (~1,5 giờ; mô hình A lưu ngay, chạy lại thì dùng lại)
Ra:    mo_hinh/ket_qua/kiem_tuan_03_12/ket_qua.json (không lên git)
"""
import gc
import json
import os
import sys
import time

import joblib
import numpy as np
import pandas as pd

from dac_trung import NHAN, THEM_THU, BangHoc, tra_bo_nho_dem
from du_bao_moi import CAU_HINH, LO_DU_BAO, goc
from kiem_tuan_moi import moc, thap_hon
from moc_so_sanh import RA, LichSu, danh_gia, mae_theo_ngay
from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm
from train_giua_ky import TIEU_CHI, bootstrap_ngay, kiem_dieu_kien, mua_tuan

DAU = pd.Timestamp('2026-12-03 00:00')
CUOI = pd.Timestamp('2026-12-08 23:45')
HET_HOC_A = '2026-12-02 19:45'
HET_HOC_B = '2026-11-26 19:45'
TEP_B = os.path.join(RA, 'gbm_ls_qd032_hoc_toi_20261126_1945.joblib')
TEP_CHON = os.path.join(RA, 'thu_cai_tien_cuoi', 'ket_qua.json')
RA_K = os.path.join(RA, 'kiem_tuan_03_12')
TRAN = {'V0': 400, 'V1': 1000, 'V2': 1000}


def bo_o(bang, h):
    """Bộ ô chặt của tầm h."""
    b = bang.nhan(bang.kiem[bang.kiem['khung'] >= DAU], NHAN[h])
    return b[b['khung'] + pd.Timedelta(minutes=int(h)) <= CUOI]


def du_bao(bang, mo_hinh, b, h, co_thu):
    du = np.empty(len(b))
    for i in range(0, len(b), LO_DU_BAO):
        bi = b.iloc[i:i + LO_DU_BAO]
        X = bang.X(bi, int(h))
        g = goc(bang, bi, h, X, CAU_HINH)
        if bang.ho_so_thu and not co_thu:
            X = X.drop(columns=THEM_THU)
        du[i:i + len(bi)] = np.clip(g + mo_hinh.predict(X), 0, 1)
        del X
    return du


def cham_mot(bang, mo_hinh, co_thu, o_chuan=None):
    """Dự báo + chấm từng tầm (không giữ bảng ô của các tầm cùng lúc), cùng hai mốc của chính phần học của bảng.
    o_chuan: chỉ số ô của lần chấm trước — phải trùng (A và B chấm đúng cùng ô)."""
    lich_su = LichSu(bang.hoc)
    kq, o = {}, {}
    for h in NHAN:
        b = bo_o(bang, h)
        if o_chuan is not None and not b.index.equals(o_chuan[h]):
            sys.exit(f'LOI: bo o khac lan cham truoc o tam {h} phut')
        o[h] = b.index
        m, dung_thu = moc(bang, lich_su, b, h)
        m['gbm'] = du_bao(bang, mo_hinh[h], b, h, co_thu[h])
        yt, r, gio = b[NHAN[h]].to_numpy(), b['r'].to_numpy(), b['khung'].dt.hour.to_numpy()
        ngay = b['khung'].dt.strftime('%Y-%m-%d').to_numpy()
        g = {k: danh_gia(yt, v, r, gio) for k, v in m.items()}
        theo_ngay = {k: mae_theo_ngay(yt, v, ngay) for k, v in m.items()}
        g.update({'o': int(len(b)), 'theo_ngay': theo_ngay, 'lich_su_dung_thu': round(dung_thu, 4),
                  'thap_hon_lich_su_pt': thap_hon(g['gbm']['mae'], g['lich_su']['mae']),
                  'thap_hon_ho_so_pt': thap_hon(g['gbm']['mae'], g['ho_so']['mae']),
                  'bootstrap_so_lich_su': bootstrap_ngay(theo_ngay['gbm'], theo_ngay['lich_su'])})
        kq[h] = g
        del b, m
    kq['dat'] = all(kq[h]['thap_hon_lich_su_pt'] >= TIEU_CHI for h in NHAN)
    return kq, o


def in_ra(ten, kq):
    for h in NHAN:
        g = kq[h]
        print(f'[{ten}] {h:>2} phut | {g["o"]:,} o | LS {g["lich_su"]["mae"]:.3f} | HS {g["ho_so"]["mae"]:.3f} | '
              f'GBM {g["gbm"]["mae"]:.3f} -> thap hon LS {g["thap_hon_lich_su_pt"]:.2f}% '
              f'(KC95 theo ngay {g["bootstrap_so_lich_su"]["kc95"]}), thap hon HS {g["thap_hon_ho_so_pt"]:.2f}%', flush=True)
    print(f'[{ten}] tieu chi >= {TIEU_CHI}% ca 3 tam: {"DAT" if kq["dat"] else "KHONG DAT"}', flush=True)


def hoc_a(h, bt):
    """Học cấu hình bt cho tầm h với phần học A; dựng bảng ở đây và bỏ hẳn trước khi fit."""
    bang = BangHoc(het_hoc=HET_HOC_A, cuoi=CUOI, ho_so_thu=(bt == 'V2'))
    y = NHAN[h]
    a = bang.nhan(bang.hoc, y)
    X = bang.X(a, int(h))
    kho = [X]
    dich, n = a[y].to_numpy() - goc(bang, a, h, X, CAU_HINH), len(a)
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
    if '--da-dang-ky' not in sys.argv:
        sys.exit('DUNG: tuan 03/12 -> 08/12 CHUA AI NHIN; chi chay theo QĐ-052 voi --da-dang-ky.')
    loi = kiem_dieu_kien(None)
    chon_kq = json.load(open(TEP_CHON, encoding='utf-8')) if os.path.exists(TEP_CHON) else None
    if chon_kq is None or chon_kq.get('tu_kiem') != 'khop':
        loi.append('chua co ket qua QĐ-051 tu kiem khop (thu_cai_tien_cuoi.py)')
    if loi:
        sys.exit('DUNG (QĐ-052): ' + '; '.join(loi))
    chon = {h: chon_kq['tam'][h]['chon'] for h in NHAN}
    os.makedirs(RA_K, exist_ok=True)
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'kiem_tu': str(DAU), 'kiem_toi': str(CUOI), 'chon_a': chon}
    print(f'cau hinh A (QĐ-051): {chon}', flush=True)

    # B: mô hình giữa kỳ, không học lại
    bang = BangHoc(het_hoc=HET_HOC_B, cuoi=CUOI)
    if pd.Timestamp(bang.khung[-1]) < CUOI:
        sys.exit(f'DUNG (QĐ-052): du lieu moi toi {pd.Timestamp(bang.khung[-1])}, can toi {CUOI}')
    mh_b = joblib.load(TEP_B)
    if mh_b['dac_trung'] != bang.dac_trung:
        sys.exit('LOI: dac trung khac luc luu mo hinh giua ky -> khong cham B')
    kq['B'], o_b = cham_mot(bang, mh_b, {h: False for h in NHAN})
    kq['B']['hoc_toi'] = str(bang.het_hoc)
    in_ra('B giua ky', kq['B'])
    del bang, mh_b
    gc.collect()
    tra_bo_nho_dem()

    # A: học lại cấu hình đã chọn với phần học tới 02/12 19:45
    mh_a = {}
    for h in NHAN:
        tep = os.path.join(RA_K, f'A_{chon[h]}_{h}.joblib')
        if os.path.exists(tep) and '--hoc-lai' not in sys.argv:
            mh_a[h] = joblib.load(tep)
            print(f'dung lai {os.path.basename(tep)}', flush=True)
            continue
        t = time.time()
        m, n = hoc_a(h, chon[h])
        joblib.dump(m, tep)
        mh_a[h] = m
        print(f'hoc A {chon[h]} {h} phut: {n:,} dong, {m.n_iter_} vong, {time.time() - t:.0f}s', flush=True)
        tra_bo_nho_dem()
    bang = BangHoc(het_hoc=HET_HOC_A, cuoi=CUOI, ho_so_thu=any(v == 'V2' for v in chon.values()))
    kq['A'], _ = cham_mot(bang, mh_a, {h: chon[h] == 'V2' for h in NHAN}, o_b)
    kq['A']['hoc_toi'] = str(bang.het_hoc)
    kq['A']['so_vong'] = {h: int(m.n_iter_) for h, m in mh_a.items()}
    in_ra('A cai tien', kq['A'])
    kq['mua'] = mua_tuan(DAU, CUOI)
    kq['chua_kiem_duoc_khi_mua'] = kq['mua']['gio_mua_to'] == 0
    print(f'mua tuan kiem: {kq["mua"]}', flush=True)
    with open(os.path.join(RA_K, 'ket_qua.json'), 'w', encoding='utf-8') as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)
    print(f'-> {RA_K} ({time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()

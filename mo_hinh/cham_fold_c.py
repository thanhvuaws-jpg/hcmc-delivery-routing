"""
QĐ-080: chấm MỘT LẦN tuần giữ kín 14/12 → 20/12 (fold C của QĐ-073). Không dò, không chọn gì theo kết quả.
  Chính : cấu hình chốt học tới 13/12 19:45 (dong_goi.py --ten=song_C) so với LS đóng băng ở cùng mốc; tiêu chí ≥ 10% ở cả ba tầm.
  Phụ 1 : cùng mốc học 02/12 19:45, cấu hình mới (song_B) so với cấu hình chốt 11/12 (tệp của du_bao_moi.py) và LS đóng băng ở 02/12.
  Phụ 2 : mốc khắt khe hơn, CẬP NHẬT tới ngày trước: hồ sơ theo thứ, hồ sơ NT/CT, hồ sơ trung vị.
Có MAE từng ngày và CI 95% bootstrap theo NGÀY × ĐOẠN gộp khối (rút ngày có hoàn lại; 7 ngày nên khoảng này chỉ để tham khảo).
Tập dượt (KHÔNG đụng tuần kín): python cham_fold_c.py --thu   chấm 03/12 → 08/12, phải ra đúng số đã báo của song_B và của cấu hình 11/12.
Chạy (môi trường ML):  python cham_fold_c.py --mo_kin          Ra: ket_qua/cai_tien/fold_c.json (có rồi thì từ chối chạy lại)
"""
import gc
import glob
import json
import os
import sys
import time

import numpy as np
import pandas as pd

import do_xgb as dx
from dac_trung_kho import DacTrung
from kho import GOC, O, Kho, moc_ls
from thu_lgb import RA

THU = '--thu' in sys.argv
DAU, CUOI = ('2026-12-03 00:00', '2026-12-08 23:45') if THU else ('2026-12-14 00:00', '2026-12-20 23:45')
DA_BIET = {'song_B_khong_trong': (4.7988, 5.6088, 5.7359), 'song_B': (4.7903, 5.6014, 5.7295), 'cau_hinh_11_12': (5.273, 5.795, 5.897), 'LS_12-02': (6.489, 6.494, 6.507)}
KQ = os.path.join(GOC, 'mo_hinh', 'ket_qua')
MOC = (('song_B', '2026-12-02 19:45'),) if THU else (('song_C', '2026-12-13 19:45'), ('song_B', '2026-12-02 19:45'))


def nap_mo_hinh(ten, h, duoi=''):
    m = dx.xgb.Booster(model_file=os.path.join(KQ, ten, f'{h}{duoi}.json'))
    m.set_param({'device': 'cuda'})
    return m


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ra_tep = os.path.join(RA, 'fold_c_tap_duot.json' if THU else 'fold_c.json')
    if not THU and '--mo_kin' not in sys.argv:
        sys.exit('tuan giu kin (QD-073, QD-080): can --mo_kin')
    if os.path.exists(ra_tep) and not THU:
        sys.exit(f'da cham roi, chi cham MOT lan: {ra_tep}')
    thieu = [t for ten, _ in MOC for h in (15, 30, 60) for t in (f'{ten}/{h}.json', f'{ten}/{h}_trong.json') if not os.path.exists(os.path.join(KQ, t))]
    assert not thieu, f'chua hoc xong: {thieu}'
    kho = Kho(CUOI)
    cu = sorted(t for t in glob.glob(os.path.join(KQ, 'du_bao_gbm_ls_*.parquet')) if os.path.basename(t)[14:24] >= ('2026-12-13' if THU else '2026-12-20'))
    assert cu, 'chua co du bao cua cau hinh 11/12 cho tuan nay (chay du_bao_moi.py)'
    cu = pd.read_parquet(cu[-1], columns=['khung', 'doan', 'du_15', 'du_30', 'du_60'],
                         filters=[('khung', '>=', pd.Timestamp(DAU)), ('khung', '<=', pd.Timestamp(CUOI))])
    fcu, ncu = kho.khung.get_indexer(cu['khung']), np.searchsorted(kho.doan, cu['doan'])
    assert (fcu >= 0).all() and (kho.doan[ncu] == cu['doan'].to_numpy()).all()
    nd = (kho.moc(CUOI) - kho.moc(DAU) + 1) // O
    f0, T = kho.moc(DAU), kho.moc(CUOI) - kho.moc(DAU) + 1
    sai, o = {}, {}                                                # {(tầm, tên): (ngày) tổng |sai|, số ô}
    for ten, hoc in MOC:
        t0 = time.time()
        cat = kho.moc(hoc) + 1
        dt = DacTrung(kho, cat, (15, 30, 60), co_var=False)
        with np.load(os.path.join(KQ, ten, 'doan_f.npz')) as z:    # đúng mốc học: hệ số từng đoạn phải trùng bản đóng gói
            cot = np.isin(kho.doan, z['doan'])
            for h in (15, 30, 60):
                lech = float(np.abs(dt.he_so[h][:, cot] - z[f'hs_{h}'][:, np.isin(z['doan'], kho.doan)]).max())
                print(f'{ten} {h}: he so tung doan lech lon nhat {lech:.2e}', flush=True)
        ls = moc_ls(kho, cat)[0]
        for h in (15, 30, 60):
            f, n = kho.o_cham(DAU, CUOI, h)
            k, r = h // 15, kho.R[f, n]
            y, ngay = kho.R[f + k, n].astype(np.float64), (f + k - f0) // O
            m = nap_mo_hinh(ten, h)
            du = {ten: dx.du(m, dt, f, n, h, dx.RAT_GON, mt=nap_mo_hinh(ten, h, '_trong')), f'{ten}_khong_trong': dx.du(m, dt, f, n, h, dx.RAT_GON),
                  f'LS_{hoc[5:10]}': ls(f + k, n)}
            if ten == MOC[0][0]:
                du |= {'thu_cap_nhat': dt.P['p3'][f + k, n].astype(np.float32), 'ntct_cap_nhat': dt.P['p2'][f + k, n].astype(np.float32),
                       'trung_vi_cap_nhat': dt.goc(f, n, h), 'giu_nguyen': r}
            if ten == 'song_B':
                L = np.full((T, kho.N), np.nan, np.float32)
                L[fcu - f0, ncu] = cu[f'du_{h}']
                du['cau_hinh_11_12'] = L[f - f0, n]
                thieu = np.isnan(du['cau_hinh_11_12'])
                print(f'cau hinh 11/12, {h} phut: thieu du bao o {thieu.sum():,} / {len(f):,} o (lay r hien tai)', flush=True)
            o[h] = np.bincount(ngay, minlength=nd)
            for t, q in du.items():
                q = np.where(np.isnan(q), r, q).astype(np.float64)
                sai[h, t] = np.bincount(ngay, np.abs(y - q), nd) * 100
        del dt
        gc.collect()
        print(f'{ten} xong {time.time() - t0:.0f}s', flush=True)
    rng = np.random.default_rng(42)
    W = np.stack([np.bincount(rng.integers(0, nd, nd), minlength=nd) for _ in range(5000)])
    kq = {'dau': DAU, 'cuoi': CUOI, 'luc': time.strftime('%Y-%m-%d %H:%M'), 'so_o': {h: int(v.sum()) for h, v in o.items()}, 'mae': {}, 'theo_ngay': {}, 'so_sanh': {}}
    for (h, t), v in sai.items():
        kq['mae'].setdefault(h, {})[t] = round(v.sum() / o[h].sum(), 4)
        kq['theo_ngay'].setdefault(h, {})[t] = [round(x, 3) for x in v / o[h]]
    for h in (15, 30, 60):
        for a, b in (('song_C', 'LS_12-13'), ('song_B', 'LS_12-02'), ('cau_hinh_11_12', 'LS_12-02'), ('song_B', 'cau_hinh_11_12'), ('song_C', 'song_B'),
                     ('song_C', 'thu_cap_nhat'), ('song_C', 'ntct_cap_nhat'), ('song_C', 'trung_vi_cap_nhat')):
            if (h, a) not in sai or (h, b) not in sai:
                continue
            x, z = sai[h, a], sai[h, b]
            kq['so_sanh'].setdefault(h, {})[f'{a} duoi {b}'] = [round(100 * (1 - x.sum() / z.sum()), 2), [round(float(q), 2) for q in np.percentile(100 * (1 - (W @ x) / (W @ z)), [2.5, 97.5])]]
    if THU:
        kq['khop'] = {t: bool(all(abs(kq['mae'][h][t] - v) < .0016 for h, v in zip((15, 30, 60), b))) for t, b in DA_BIET.items()}
    else:
        kq['tieu_chi_10'] = {h: bool(kq['so_sanh'][h]['song_C duoi LS_12-13'][0] >= 10) for h in (15, 30, 60)}
    chu = json.dumps(kq, ensure_ascii=False, indent=1)             # dựng chuỗi trước: lỗi kiểu dữ liệu thì không để lại tệp dở
    print(chu, flush=True)
    with open(ra_tep, 'w', encoding='utf-8') as g:
        g.write(chu)


if __name__ == '__main__':
    main()

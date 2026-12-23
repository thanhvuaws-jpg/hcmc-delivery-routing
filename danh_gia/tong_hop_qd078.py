"""
QĐ-078: có bật dự báo cho tuyến trong app không. Đọc cham_tuyen_<ngày>_zenodo_hosobongay_dubao-song-song_[AB].csv (có phương án I).
  - Hệ số giờ đến theo giờ đi (công thức QĐ-029) học trên 4 ngày NGÀY_HỌC, chấm trên 7 ngày của QĐ-075.
  - I (tính lại dọc đường có dự báo) so với E (tính lại, không dự báo), CI 95% bootstrap theo cặp điểm.
  - Cột A–H của 7 ngày phải trùng bản chấm QĐ-075 đã cất ở ket_qua/qd075/ (kiểm tính lặp lại).
Chạy:  python tong_hop_qd078.py        Ra: danh_gia/ket_qua/tong_hop_qd078.json
       python tong_hop_qd078.py --that=giua   (QĐ-079, chỉ so tuyến)   Ra: tong_hop_qd079.json
"""
import glob
import json
import os
import re
import sys

import numpy as np
import pandas as pd

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
RA = os.path.join(GOC, 'danh_gia', 'ket_qua')
sys.path.insert(0, os.path.join(GOC, 'he_thong', 'api'))
NGAY_HOC = ('2026-11-28', '2026-12-01', '2026-12-04', '2026-12-06')
NGAY_CHAM = ('2026-11-27', '2026-11-30', '2026-12-02', '2026-12-03', '2026-12-05', '2026-12-07', '2026-12-08')
GIUA = '--that=giua' in sys.argv
MAU = f'cham_tuyen_*_zenodo_hosobongay{"_thatgiua" if GIUA else ""}_dubao-song-song_[AB].csv'


def nap(thu_muc=RA):
    ds = [pd.read_csv(t).assign(ngay=re.search(r'\d{4}-\d\d-\d\d', os.path.basename(t))[0]) for t in sorted(glob.glob(os.path.join(thu_muc, MAU)))]
    return pd.concat(ds, ignore_index=True)


def he_so_app():
    """HE_SO_GIO_DEN đang dùng, đọc từ mã nguồn (không nạp cả API)."""
    s = open(os.path.join(GOC, 'he_thong', 'api', 'dich_vu.py'), encoding='utf-8').read()
    return dict(eval(re.search(r'^HE_SO_GIO_DEN = (\(.*?\)\))$', s, re.S | re.M)[1]))        # noqa: S307 — hằng số của chính dự án


def hoc(g, k):
    g = g[g[f'vao_dong_{k}'] == 0]
    t = g.groupby('gio')[[f'phut_{k}', f'du_doan_{k}']].sum()
    return {int(h[:2]) + int(h[3:]) / 60: round(float(v), 4) for h, v in (t[f'phut_{k}'] / t[f'du_doan_{k}']).items()}


def nhan(g, hs):
    gio = g['gio'].str[:2].astype(int) + g['gio'].str[3:].astype(int) / 60
    return np.interp(gio, list(hs), list(hs.values()))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    kq = nap()
    hoc_, kiem = kq[kq['ngay'].isin(NGAY_HOC)], kq[kq['ngay'].isin(NGAY_CHAM)].reset_index(drop=True)
    assert (GIUA or set(hoc_['ngay']) == set(NGAY_HOC)) and set(kiem['ngay']) == set(NGAY_CHAM), 'chua du ngay'
    assert kq['phut_I'].notna().all(), 'thieu cot I'
    lech = {}
    if not GIUA:
        cu = nap(os.path.join(RA, 'qd075'))
        x = cu.merge(kiem, on=['ngay', 'gio', 'di', 'den'], suffixes=('_cu', ''), validate='1:1')
        lech = {p: float((x[f'phut_{p}'] - x[f'phut_{p}_cu']).abs().max()) for p in 'ABCDEFGH'}
        print(f'{len(hoc_)} chuyen hoc he so, {len(kiem)} chuyen cham; trung ban QD-075: {len(x)}/{len(cu)} chuyen, lech lon nhat {max(lech.values()):.2e} phut')

    cap = kiem.groupby(['di', 'den']).ngroup().to_numpy()
    n, rng = cap.max() + 1, np.random.default_rng(42)
    W = np.stack([np.bincount(rng.integers(0, n, n), minlength=n) for _ in range(2000)])

    def tong(v):
        return np.bincount(cap, v, n)

    def ci_tb(v):
        v = np.asarray(v, float)
        return round(float(v.mean()), 4), [round(float(q), 4) for q in np.percentile((W @ tong(v)) / (W @ np.bincount(cap, minlength=n)), [2.5, 97.5])]

    def ci_nhanh(cham, nhanh):
        a, b = tong(kiem[f'phut_{cham}']), tong(kiem[f'phut_{nhanh}'])
        return round(100 * (1 - b.sum() / a.sum()), 3), [round(float(q), 3) for q in np.percentile(100 * (1 - (W @ b) / (W @ a)), [2.5, 97.5])]

    if GIUA:
        ra = {'so_chuyen': len(kiem)} | {f'{b}_so_{a}': ci_nhanh(a, b) for a, b in (('E', 'I'), ('D', 'E'), ('D', 'G'), ('D', 'I'), ('A', 'D'), ('A', 'E'), ('D', 'H'))}
        for k, v in ra.items():
            print(f'{k}: {v}')
        return json.dump(ra, open(os.path.join(RA, 'tong_hop_qd079.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    ra = {'lech_voi_qd075': lech}
    app, hs = he_so_app(), {k: hoc(hoc_, k) for k in 'CF'}
    ra['he_so'] = {'app_dang_dung': app, 'C_moi': hs['C'], 'F_moi': hs['F']}
    e = {'C x app': kiem['du_doan_C'] * nhan(kiem, app) - kiem['phut_C'], 'C x moi': kiem['du_doan_C'] * nhan(kiem, hs['C']) - kiem['phut_C'],
         'F x app': kiem['du_doan_F'] * nhan(kiem, app) - kiem['phut_F'], 'F x moi': kiem['du_doan_F'] * nhan(kiem, hs['F']) - kiem['phut_F']}
    ra['gio_den'] = {k: {'sai_tb': round(float(v.abs().mean()), 4), 'lech': round(float(v.mean()), 4), 'p90': round(float(v.abs().quantile(.9)), 3)} for k, v in e.items()}
    ra['F_moi_tru_C_app'] = ci_tb(e['F x moi'].abs() - e['C x app'].abs())
    ra['F_moi_tru_C_moi'] = ci_tb(e['F x moi'].abs() - e['C x moi'].abs())
    for a, b in (('E', 'I'), ('D', 'E'), ('D', 'G'), ('D', 'I'), ('G', 'I'), ('A', 'I'), ('H', 'I')):
        ra[f'{b}_so_{a}'] = ci_nhanh(a, b)
    ra['I_so_E_theo_ngay'] = {t: round(100 * (1 - g['phut_I'].sum() / g['phut_E'].sum()), 3) for t, g in kiem.groupby('ngay')}
    ra['I_so_E_theo_gio'] = {t: round(100 * (1 - g['phut_I'].sum() / g['phut_E'].sum()), 3) for t, g in kiem.groupby('gio')}
    ra['so_lan_doi'] = {k: round(float(kiem[f'so_doi_{k}'].mean()), 3) for k in 'EI'}
    dat1, dat2 = ra['F_moi_tru_C_app'][1][0] <= 0, ra['I_so_E'][1][1] >= 0
    ra['luat'] = {'gio_den_khong_kem_ro': dat1, 'I_khong_cham_ro': dat2, 'bat': dat1 and dat2, 'I_nhanh_hon_ro': ra['I_so_E'][1][0] > 0}
    for k, v in ra.items():
        print(f'{k}: {v}')
    json.dump(ra, open(os.path.join(RA, 'tong_hop_qd078.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()

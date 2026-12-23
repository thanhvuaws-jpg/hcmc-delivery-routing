"""
QĐ-074: đo tốc độ tìm 3 phương án, A* biên dịch (numba) so với vòng lặp Python, trên cùng các cặp điểm và cùng tình trạng.
Chạy:  python do_toc_do.py [--cap=40]      Ra: bảng ms (trung vị, p95, lớn nhất) — máy phải đang rảnh thì số mới có nghĩa.
"""
import datetime as dt
import os
import sys
import time

import numpy as np

from ba_phuong_an import GOC, DinhTuyen


def do(d, cap, luc, viec):
    t = []
    for di, den in cap:
        t0 = time.perf_counter()
        viec(d, di, den, luc)
        t.append(1000 * (time.perf_counter() - t0))
    return np.array(t)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    so = int(next((x[6:] for x in sys.argv if x.startswith('--cap=')), 40))
    d = DinhTuyen.nap(tep_ho_so=os.path.join(GOC, 'du_lieu', 'bac', 'ho_so_api.npz'))
    t = d.bd._toa_do
    cap = [(tuple(t[i]), tuple(t[j])) for i, j in np.random.default_rng(2026).integers(0, len(t), (so, 2))]
    luc = dt.datetime(2026, 12, 8, 8, 0)
    ba = lambda d, a, b, l: d.tim(a, b, l)
    thay = lambda d, a, b, l: d.tuyen_thay_the(a, b, l)
    nhanh = d.nhanh
    for ten, viec, n in (('3 phuong an', ba, so), ('tuyen thay the', thay, max(so // 4, 5))):
        kq = {}
        for ban, x in (('bien dich', nhanh), ('Python', None)):
            d.nhanh, d._cache = x, {}
            viec(d, *cap[0], luc)                              # làm nóng: bảng giờ, bảng ALT, biên dịch
            kq[ban] = do(d, cap[:n], luc, viec)
            v = kq[ban]
            print(f'{ten:15s} {ban:10s} n={n}: trung vi {np.median(v):7.1f} ms, p95 {np.percentile(v, 95):7.1f}, lon nhat {v.max():7.1f}')
        print(f'   nhanh gap {np.median(kq["Python"] / kq["bien dich"]):.1f} lan (trung vi tung cap)')
    d.nhanh, d._cache = nhanh, {}


if __name__ == '__main__':
    main()

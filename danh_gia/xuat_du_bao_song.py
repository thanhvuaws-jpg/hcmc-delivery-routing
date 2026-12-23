"""
Chạy lại dự báo TRỰC TIẾP (mo_hinh/truc_tiep.py) cho cả một ngày đúng như lúc phục vụ: mỗi lượt chụp 5 phút một lần dự báo, trạng thái đầu ngày
chỉ từ các ngày trước. Đo độ đúng theo ba pha của khung lăn (pha 0 = trùng khung 15 phút lúc học) và thời gian tính.
Chạy:  python xuat_du_bao_song.py --mo_hinh=song_B --ngay=2026-12-03,2026-12-04
Ra:    danh_gia/ket_qua/du_bao_song/<mô hình>_<ngày>.npz  (doan, r, du_15 / 30 / 60: 288 × N float16) cho cham_tuyen_that.py --du-bao=song:<mô hình>
Từ chối ngày sau 08/12/2026 (phần giữ kín, QĐ-073) trừ khi có --mo_kin.
"""
import os
import sys
import time

import numpy as np
import pandas as pd

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path[:0] = [os.path.join(GOC, 'he_thong'), os.path.join(GOC, 'mo_hinh')]
from du_bao_song import TAM, DuBaoSong  # noqa: E402
from kho import Kho  # noqa: E402

RA = os.path.join(GOC, 'danh_gia', 'ket_qua', 'du_bao_song')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = dict(x[2:].split('=', 1) if '=' in x else (x[2:], '1') for x in sys.argv[1:])
    os.makedirs(RA, exist_ok=True)
    tong = {}
    for ngay in a['ngay'].split(','):
        if ngay > '2026-12-08' and 'mo_kin' not in a:
            sys.exit(f'{ngay}: phan giu kin (QD-073)')
        t0 = time.time()
        s = DuBaoSong(ngay, os.path.join(GOC, 'mo_hinh', 'ket_qua', a['mo_hinh']))
        t1 = time.time()
        kho = Kho(f'{ngay} 23:45')
        assert np.array_equal(kho.doan, s.doan)
        r5 = np.asarray(kho.doc('r5', 3)[-288:]).astype(np.float32)
        N = kho.N
        ra = {h: np.full((288, N), np.nan, np.float16) for h in TAM}
        R, lau = np.full((288, N), np.nan, np.float32), []
        for j in range(288):
            t = time.perf_counter()
            s.tt.them(pd.Timestamp(ngay) + pd.Timedelta(minutes=5 * j), r5[j])
            if j >= 2:
                for h, q in s.tt.du_bao().items():
                    ra[h][j] = q
                R[j] = s.tt.p.R[-1]
                lau.append(time.perf_counter() - t)
        for h in TAM:
            k = h // 5
            for j in range(2, 288 - k):                            # nhãn: TB ba lượt j + k − 2 … j + k, như khung 15 phút của kho
                ba = r5[j + k - 2:j + k + 1]
                dem = (~np.isnan(ba)).sum(0)
                y = np.where(dem > 0, np.nansum(ba, 0) / np.maximum(dem, 1), np.nan)
                m = ~np.isnan(y) & ~np.isnan(R[j])
                x = tong.setdefault((h, (j - 2) % 3), [0., 0])
                x[0] += float(np.abs(y[m] - ra[h][j][m].astype(np.float32)).sum())
                x[1] += int(m.sum())
        np.savez(os.path.join(RA, f'{a["mo_hinh"]}_{ngay}.npz'), doan=kho.doan, r=R.astype(np.float16), **{f'du_{h}': m for h, m in ra.items()})
        print(f'{ngay}: chuan bi {t1 - t0:.0f}s, mot luot du bao trung vi {1000 * np.median(lau):.0f} ms, p95 {1000 * np.percentile(lau, 95):.0f} ms', flush=True)
    for h in TAM:
        print(f'{h} phut: ' + ', '.join(f'pha {p} MAE {100 * tong[h, p][0] / tong[h, p][1]:.4f} ({tong[h, p][1]:,} o)' for p in range(3)))


if __name__ == '__main__':
    main()

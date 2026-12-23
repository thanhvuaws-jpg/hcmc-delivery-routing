"""
QĐ-073: ghép dự báo đã lưu của các mô hình trên một fold (du_<tên>_<fold>_<tầm>.npy của thu_lgb.py, stid_<tên><fold>_<hạt>.npz).
Trọng số KHÔNG được chọn trên chính fold đang chấm: fold A chấm bằng trọng số tìm ở fold B và ngược lại; có cả TB đều.
Chạy:  python ghep.py --fold=A,B l2 stid:v2:1        (stid:<tên>:<hạt>)
"""
import itertools
import os
import sys

import numpy as np

from kho import GOC, Kho, mae, moc_ls
from thu_ho_so import FOLD

RA = os.path.join(GOC, 'mo_hinh', 'ket_qua', 'cai_tien')


def nap(ten, fo, h):
    if ten.startswith('stid:'):
        _, t, hat = ten.split(':')
        with np.load(os.path.join(RA, f'stid_{t}{fo}_{hat}.npz')) as z:
            return z['du'][:, :, (15, 30, 60).index(h)]
    return np.load(os.path.join(RA, f'du_{ten}_{fo}_{h}.npy'))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ten = [x for x in sys.argv[1:] if not x.startswith('--')]
    folds = next((x[7:] for x in sys.argv if x.startswith('--fold=')), 'A,B').split(',')
    kho = Kho('2026-12-08 23:45')
    luoi = [w for w in itertools.product(np.arange(0, 1.01, .1), repeat=len(ten)) if abs(sum(w) - 1) < 1e-6]
    bang = {}
    for fo in folds:
        hoc_toi, dau, cuoi = FOLD[fo]
        ls = moc_ls(kho, kho.moc(hoc_toi) + 1)[0]
        for h in (15, 30, 60):
            f, n = kho.o_cham(dau, cuoi, h)
            f0, y = kho.moc(dau), kho.R[f + h // 15, n]
            Q = np.stack([nap(t, fo, h)[f - f0, n].astype(np.float32) for t in ten])
            l = ls(f + h // 15, n)
            l = mae(y, np.where(np.isnan(l), kho.R[f, n], l))
            don, deu = [mae(y, q) for q in Q], mae(y, Q.mean(0))
            m = np.random.default_rng(3).choice(len(f), min(len(f), 600_000), replace=False)
            do = [mae(y[m], np.tensordot(w, Q[:, m], 1)) for w in luoi]
            bang[fo, h] = (luoi[int(np.argmin(do))], Q, y, l, don, deu)
            print(f'fold {fo} {h:2d}: ' + ', '.join(f'{t} {d:.4f}' for t, d in zip(ten, don))
                  + f' | TB deu {deu:.4f} (duoi LS {100 * (1 - deu / l):.2f}%) | tot nhat tai cho {min(do):.4f} o {np.round(luoi[int(np.argmin(do))], 1)}',
                  flush=True)
            if len(folds) == 1:
                bang[fo, h] = None
    if len(folds) == 2:
        for (fo, h), (_, Q, y, l, _, _) in bang.items():
            w = bang[folds[1 - folds.index(fo)], h][0]
            x = mae(y, np.tensordot(w, Q, 1))
            print(f'cheo: fold {fo} {h}: {x:.4f}, duoi LS {100 * (1 - x / l):.2f}%, trong so {np.round(w, 1)} (chon o fold kia)')


if __name__ == '__main__':
    main()

"""
QĐ-073: thử LightGBM trên đặc trưng của dac_trung_kho.py. Học trên mẫu dòng, chấm trên mẫu 1,2 triệu ô (dò) hoặc đủ ô (--du).
Chạy (môi trường ML):  python thu_lgb.py --fold=B --tam=60 --dong=3e6 --vong=600 --la=255 [--bo=var,e_g*] [--du]
Ghi thêm một dòng vào ket_qua/cai_tien/thu.jsonl cho mỗi lần chạy.
"""
import json
import os
import sys
import time

import lightgbm as lgb
import numpy as np

from dac_trung_kho import DacTrung
from kho import GOC, O, Kho, mae, moc_ls
from thu_ho_so import FOLD

RA = os.path.join(GOC, 'mo_hinh', 'ket_qua', 'cai_tien')


def mau_hoc(kho, cat, h, so, tu_ngay=5, hat=42, con_lai=False):
    """`so` dòng học ngẫu nhiên; con_lai=True: đúng phần KHÔNG được chọn (mô hình thứ hai của túi học trên đó)."""
    k = h // 15
    co = ~np.isnan(kho.R[:cat])
    f, n = np.nonzero(co[tu_ngay * O:cat - k] & co[tu_ngay * O + k:cat])
    if so < len(f):
        ch = np.sort(np.random.default_rng(hat).choice(len(f), int(so), replace=False))
        if con_lai:
            giu = np.ones(len(f), dtype=bool)
            giu[ch] = False
            ch = np.flatnonzero(giu)
        f, n = f[ch], n[ch]
    return (f + tu_ngay * O).astype(np.int32), n.astype(np.int32)


def tham_so(la=255, lr=0.05, ti_le=0.6, la_min=500, **k):
    return {'objective': 'l1', 'num_leaves': la, 'learning_rate': lr, 'min_data_in_leaf': la_min, 'feature_fraction': ti_le,
            'bagging_fraction': 0.8, 'bagging_freq': 1, 'lambda_l2': 1.0, 'max_bin': 255, 'num_threads': 6, 'verbose': -1,
            'seed': 42, **k}


class BangLo(lgb.Sequence):
    """Bảng đặc trưng dựng theo LÔ khi LightGBM hỏi tới: không bao giờ giữ cả bảng float32 (7 triệu × 86 cột = 2,4 GB) trong RAM.
    LightGBM đọc hai lượt: lấy mẫu từng dòng để chia bin (chỉ số tăng dần nên nhớ một lô là đủ), rồi đọc trọn theo lô."""

    def __init__(self, dt, f, n, h, bo=(), lo=250_000):
        self.dt, self.f, self.n, self.h, self.bo, self.batch_size, self._nho = dt, f, n, h, bo, lo, (-1, None)

    def __len__(self):
        return len(self.f)

    def _lo(self, i):
        if self._nho[0] != i:
            s = slice(i * self.batch_size, (i + 1) * self.batch_size)
            self._nho = (i, self.dt.X(self.f[s], self.n[s], self.h, self.bo)[0])
        return self._nho[1]

    def __getitem__(self, k):
        if isinstance(k, (int, np.integer)):
            return self._lo(k // self.batch_size)[k % self.batch_size].astype(np.float64)      # LightGBM đòi mẫu float64
        if isinstance(k, slice) and k.start % self.batch_size == 0 and k.stop <= k.start + self.batch_size:
            return self._lo(k.start // self.batch_size)[:k.stop - k.start]
        k = np.arange(len(self))[k]
        return self.dt.X(self.f[k], self.n[k], self.h, self.bo)[0]


def bang_lgb(dt, f, n, h, bo=(), ts=None):
    ten = dt.X(f[:2], n[:2], h, bo)[1]
    y = np.concatenate([dt.kho.R[f[i:i + 1_000_000] + h // 15, n[i:i + 1_000_000]] - dt.goc(f[i:i + 1_000_000], n[i:i + 1_000_000], h)
                        for i in range(0, len(f), 1_000_000)])
    return lgb.Dataset(BangLo(dt, f, n, h, bo), y, feature_name=ten, categorical_feature=['loai'],
                       params=(ts or tham_so()) | {'feature_pre_filter': False}).construct(), ten


def hoc(dt, h, so, vong, bo=(), ts=None, hat=42):
    f, n = mau_hoc(dt.kho, dt.cat, h, so, hat=hat)
    ds, ten = bang_lgb(dt, f, n, h, bo, ts)
    m = lgb.train((ts or tham_so()) | {'feature_pre_filter': False}, ds, vong)
    return m, ten


def du(m, dt, f, n, h, bo=(), vong=None, lo=400_000):
    ra = np.empty(len(f), np.float32)
    for i in range(0, len(f), lo):
        s = slice(i, i + lo)
        X, _ = dt.X(f[s], n[s], h, bo)
        ra[s] = np.clip(dt.goc(f[s], n[s], h) + m.predict(X, num_iteration=vong), 0, 1)
    return ra


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = dict(x[2:].split('=', 1) if '=' in x else (x[2:], '1') for x in sys.argv[1:])
    os.makedirs(RA, exist_ok=True)
    tam = [int(x) for x in a.get('tam', '15,30,60').split(',')]
    bo = tuple(x for x in a.get('bo', '').split(',') if x)
    kho = Kho('2026-12-08 23:45')
    for fo in a.get('fold', 'A,B').split(','):
        t0 = time.time()
        hoc_toi, dau, cuoi = FOLD[fo]
        dt = DacTrung(kho, kho.moc(hoc_toi) + 1, tam)
        ls, _ = moc_ls(kho, dt.cat)
        print(f'fold {fo}: dac trung {time.time() - t0:.0f}s', flush=True)
        for h in tam:
            t0 = time.time()
            m, ten = hoc(dt, h, float(a.get('dong', 3e6)), int(a.get('vong', 600)), bo,
                         tham_so(int(a.get('la', 255)), float(a.get('lr', .05)), float(a.get('cot', .6)), int(a.get('lamin', 500))))
            t1 = time.time()
            f, n = kho.o_cham(dau, cuoi, h)
            if 'du' not in a:
                ch = np.random.default_rng(1).choice(len(f), 1_200_000, replace=False)
                f, n = f[ch], n[ch]
            y = kho.R[f + h // 15, n]
            l = ls(f + h // 15, n)
            l = mae(y, np.where(np.isnan(l), kho.R[f, n], l))
            V = int(a.get('vong', 600))
            if 'du' in a:                                          # đủ ô: chỉ chấm vòng cuối, giữ dự báo để ghép (ghep.py)
                q = du(m, dt, f, n, h, bo, V)
                kq = {V: round(mae(y, q), 4)}
                f0 = kho.moc(dau)
                luoi = np.full((kho.moc(cuoi) - f0 + 1, kho.N), np.nan, np.float16)
                luoi[f - f0, n] = q
                np.save(os.path.join(RA, f'du_{a.get("luu", "lgb")}_{fo}_{h}.npy'), luoi)
                del q, luoi
            else:
                kq = {v: round(mae(y, du(m, dt, f, n, h, bo, v)), 4) for v in sorted({V // 3, 2 * V // 3, V})}
            dong = {'luc': time.strftime('%Y-%m-%d %H:%M'), 'fold': fo, 'tam': h, 'ls': round(l, 4), 'mae': kq, 'cot': len(ten),
                    'thap_hon_ls': round(100 * (1 - min(kq.values()) / l), 2), 'hoc_s': round(t1 - t0), 'o': len(f), 'tham_so': a}
            open(os.path.join(RA, 'thu.jsonl'), 'a', encoding='utf-8').write(json.dumps(dong, ensure_ascii=False) + '\n')
            print(fo, h, kq, 'LS', round(l, 3), 'thap hon', dong['thap_hon_ls'], f'% hoc {t1 - t0:.0f}s cham {time.time() - t1:.0f}s', flush=True)
            if 'quan_trong' in a:
                g = m.feature_importance('gain')
                print('   ', ', '.join(f'{ten[i]} {100 * g[i] / g.sum():.1f}' for i in np.argsort(-g)[:25]))
            if 'luu' in a:
                m.save_model(os.path.join(RA, f'{a["luu"]}_{fo}_{h}.txt'))
        del dt


if __name__ == '__main__':
    main()

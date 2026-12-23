"""
QĐ-073: dò đặc trưng / cỡ cây bằng XGBoost trên GPU (nhanh gấp ~3 lần LightGBM trên CPU với cây 511 lá), một lần dựng đặc trưng.
Chấm trên mẫu cố định 1 triệu ô của fold, cùng mẫu với do_lgb.py — chỉ để so các cách; cấu hình được chọn phải chấm lại đủ ô.
Bản XGBoost 3.0.5 dựng cho CUDA 12 nằm riêng ở venv_thuctap_ml/xgb_cuda12 (bản 3.5 đòi driver CUDA 13).
Chạy (môi trường ML):  python do_xgb.py --fold=B --tam=15,60 --bo_cach=v5 [--chi=chuỗi] [--luu=x5]
  --luu: lưu mô hình (json) và dự báo ĐỦ Ô của cách đó cho ghep.py.
"""
import gc
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(sys.prefix, 'xgb_cuda12'))
import numpy as np  # noqa: E402
import xgboost as xgb  # noqa: E402

from dac_trung_kho import DacTrung  # noqa: E402
from kho import O, Kho, mae  # noqa: E402
from thu_ho_so import FOLD  # noqa: E402
from thu_lgb import RA, mau_hoc  # noqa: E402

GON = ('var', 'chung*', 'poi_*', 'trung_gian', 'so_lan', 'de_ngap*', 'mua*', 'kn_*', 'su_co', 'tre_*', 'ty_le*')
RAT_GON = GON + ('kmh', 'r_thuong', 'r_ha')
CACH = {                                                           # tên: (tham số, số cây, số dòng, học từ ngày thứ, bỏ cột)
    'v6': {                                                        # hồi quy riêng từng đoạn 25 biến (hq_tb, hq_tv)
        'rat gon + hq': ({}, 300, 3e6, 14, RAT_GON),
        '7 trieu dong + hq': ({}, 300, 7e6, 14, RAT_GON),
        '7 trieu, 1023 la + hq': ({'max_leaves': 1023, 'min_child_weight': 1000}, 300, 7e6, 14, RAT_GON),
        'chi hq_tb': ({}, 300, 3e6, 14, RAT_GON + ('hq_tv',)),
    },
}


def tham_so(**k):
    return {'device': 'cuda', 'tree_method': 'hist', 'objective': 'reg:absoluteerror', 'grow_policy': 'lossguide', 'max_leaves': 511,
            'max_depth': 0, 'learning_rate': .05, 'max_bin': 255, 'subsample': .8, 'colsample_bytree': .6, 'min_child_weight': 500,
            'lambda': 1, 'seed': 42, 'nthread': 6, **k}


class Lo(xgb.DataIter):
    """Đưa bảng đặc trưng cho XGBoost theo lô: không giữ cả bảng float32 trong RAM."""

    def __init__(self, dt, f, n, h, bo, lo=250_000):
        self.a, self.lo, self.i = (dt, f, n, h, bo), lo, 0
        super().__init__()

    def reset(self):
        self.i = 0

    def next(self, dua):
        dt, f, n, h, bo = self.a
        s = slice(self.i * self.lo, (self.i + 1) * self.lo)
        if s.start >= len(f):
            return False
        X, ten = dt.X(f[s], n[s], h, bo)
        dua(data=X, label=dt.kho.R[f[s] + h // 15, n[s]] - dt.goc(f[s], n[s], h), feature_names=ten)
        self.i += 1
        return True


def du(m, dt, f, n, h, bo, vong=0, lo=500_000, mt=None):
    """mt: mô hình phân loại "đường trống hẳn"; P > 0,5 thì dự báo 1."""
    ra = np.empty(len(f), np.float32)
    for i in range(0, len(f), lo):
        s = slice(i, i + lo)
        X = dt.X(f[s], n[s], h, bo)[0]
        ra[s] = np.clip(dt.goc(f[s], n[s], h) + m.inplace_predict(X, iteration_range=(0, vong), validate_features=False), 0, 1)
        if mt is not None:
            ra[s][mt.inplace_predict(X, validate_features=False) > .5] = 1
    return ra


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = dict(x[2:].split('=', 1) if '=' in x else (x[2:], '1') for x in sys.argv[1:])
    tam = [int(x) for x in a.get('tam', '15').split(',')]
    kho, cach = Kho('2026-12-08 23:45'), CACH[a.get('bo_cach', 'v5')]
    for fo in a.get('fold', 'B').split(','):
        t0 = time.time()
        dt = DacTrung(kho, kho.moc(FOLD[fo][0]) + 1, tam, co_var=False)
        gc.collect()
        print(f'{fo}: dac trung {time.time() - t0:.0f}s', flush=True)
        for h in tam:                                              # hồi quy riêng từng đoạn đứng một mình
            f, n = kho.o_cham(*FOLD[fo][1:], h)
            y, g = kho.R[f + h // 15, n], dt.goc(f, n, h)
            for t, m in zip(('hq_tb', 'hq_tv'), dt.A[h]):
                p = m[f, n].astype(np.float32)
                print(f'{fo} {h} {t}: MAE {mae(y, np.clip(g + p, 0, 1)):.4f}, R2 phan lech {1 - ((y - g - p) ** 2).sum() / ((y - g) ** 2).sum():.4f}', flush=True)
        for h in tam:
            f, n = kho.o_cham(*FOLD[fo][1:], h)
            ch = np.sort(np.random.default_rng(1).choice(len(f), 1_000_000, replace=False))
            fc, nc = f[ch], n[ch]
            y = kho.R[fc + h // 15, nc]
            nho = {}                                               # bảng GPU của lần trước, dùng lại khi cùng dòng cùng cột
            for ten_c, (ts, vong, dong, tu, bo) in cach.items():
                if 'chi' in a and not any(x in ten_c for x in a['chi'].split(',')):
                    continue
                t0, khoa = time.time(), (dong, tu, bo)
                if khoa not in nho:
                    nho.clear()
                    gc.collect()
                    fh, nh = mau_hoc(kho, dt.cat, h, dong, tu)
                    nho[khoa] = xgb.QuantileDMatrix(Lo(dt, fh, nh, h, bo), max_bin=255)
                t1 = time.time()
                m = xgb.train(tham_so(**ts), nho[khoa], vong)
                t2 = time.time()
                kq = {v: round(mae(y, du(m, dt, fc, nc, h, bo, v)), 4) for v in (vong // 2, vong)}
                print(f'{fo} {h} {ten_c:36s} {nho[khoa].num_col()} cot {nho[khoa].num_row():,} dong {kq} bang {t1 - t0:.0f}s hoc {t2 - t1:.0f}s',
                      flush=True)
                open(os.path.join(RA, 'do.jsonl'), 'a', encoding='utf-8').write(json.dumps(
                    {'luc': time.strftime('%Y-%m-%d %H:%M'), 'may': 'xgb', 'fold': fo, 'tam': h, 'cach': ten_c, 'mae': kq, 'vong': vong,
                     'dong': dong, 'tu_ngay': tu}, ensure_ascii=False) + '\n')
                if 'luu' in a:
                    m.save_model(os.path.join(RA, f'{a["luu"]}_{fo}_{h}.json'))
                    q, f0 = du(m, dt, f, n, h, bo, vong), kho.moc(FOLD[fo][1])
                    print(f'   du o: {mae(kho.R[f + h // 15, n], q):.4f}', flush=True)
                    luoi = np.full((kho.moc(FOLD[fo][2]) - f0 + 1, kho.N), np.nan, np.float16)
                    luoi[f - f0, n] = q
                    np.save(os.path.join(RA, f'du_{a["luu"]}_{fo}_{h}.npy'), luoi)
                del m
            nho.clear()
        del dt
        gc.collect()


if __name__ == '__main__':
    main()

"""
QĐ-073, mục 22: hai hướng cuối trước khi kết luận "đi ngang", chấm ĐỦ Ô, cùng dòng / cột / số cây với mô hình chốt `song`.
  gan7, gan14 : dòng học có trọng số giảm nửa sau 7 / 14 ngày kể từ mốc học.
  trong       : mô hình phân loại P(r đích = 1) ("đường trống hẳn", 34% số ô); P > 0,5 thì dự báo 1 (đúng lý thuyết trung vị, không dò ngưỡng),
                còn lại giữ dự báo của `song`.
Chạy (môi trường ML):  python huong_cuoi.py --fold=B [--cach=gan7,gan14,trong]
Ra: ket_qua/cai_tien/du_<cách>_<fold>_<tầm>.npy và một dòng trong do.jsonl mỗi cách.
"""
import gc
import json
import os
import sys
import time

import numpy as np

import do_xgb as dx
from dac_trung_kho import DacTrung
from kho import O, Kho, mae
from thu_ho_so import FOLD
from thu_lgb import RA, mau_hoc

CAY = {15: 400, 30: 250, 60: 150}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = dict(x[2:].split('=', 1) for x in sys.argv[1:])
    fo, cach = a.get('fold', 'B'), a.get('cach', 'gan7,gan14,trong').split(',')
    kho = Kho('2026-12-08 23:45')
    t0 = time.time()
    dt = DacTrung(kho, kho.moc(FOLD[fo][0]) + 1, tuple(CAY), co_var=False)
    gc.collect()
    print(f'{fo}: dac trung {time.time() - t0:.0f}s', flush=True)
    for h, cay in CAY.items():
        f, n = mau_hoc(kho, dt.cat, h, 7e6, 14)
        ds = dx.xgb.QuantileDMatrix(dx.Lo(dt, f, n, h, dx.RAT_GON), max_bin=255)
        dich = kho.R[f + h // 15, n]
        nhan = ds.get_label()
        fc, nc = kho.o_cham(*FOLD[fo][1:], h)
        y, f0 = kho.R[fc + h // 15, nc], kho.moc(FOLD[fo][1])
        song = np.load(os.path.join(RA, f'du_song_{fo}_{h}.npy'))[fc - f0, nc].astype(np.float32)
        goc = mae(y, song)
        for c in cach:
            t1 = time.time()
            if c == 'trong':
                ds.set_label((dich > .9999).astype(np.float32))
                ds.set_weight(np.ones(len(f), np.float32))
                m = dx.xgb.train(dx.tham_so(objective='binary:logistic', min_child_weight=100), ds, cay)
                p = np.empty(len(fc), np.float32)
                for i in range(0, len(fc), 500_000):
                    s = slice(i, i + 500_000)
                    p[s] = m.inplace_predict(dt.X(fc[s], nc[s], h, dx.RAT_GON)[0], validate_features=False)
                q = np.where(p > .5, 1, song)
                them = {'P>0,5': round(float((p > .5).mean()), 4), 'nhan 1': round(float((y > .9999).mean()), 4),
                        'keo ve 1 neu song > 0,98 (de so)': round(mae(y, np.where(song > .98, 1, song)), 4)}
            else:
                w = .5 ** ((dt.cat - 1 - f) / O / float(c[3:]))
                ds.set_label(nhan)
                ds.set_weight((w / w.mean()).astype(np.float32))
                m = dx.xgb.train(dx.tham_so(), ds, cay)
                q, them = dx.du(m, dt, fc, nc, h, dx.RAT_GON), {}
            x = mae(y, q)
            print(f'{fo} {h} {c}: MAE {x:.4f}, song {goc:.4f} ({100 * (x / goc - 1):+.3f}%) {them} {time.time() - t1:.0f}s', flush=True)
            with open(os.path.join(RA, 'do.jsonl'), 'a', encoding='utf-8') as g:
                g.write(json.dumps({'luc': time.strftime('%Y-%m-%d %H:%M'), 'may': 'xgb', 'fold': fo, 'tam': h, 'cach': c, 'mae': round(x, 4), 'goc': round(goc, 4)} | them, ensure_ascii=False) + '\n')
            luoi = np.full((kho.moc(FOLD[fo][2]) - f0 + 1, kho.N), np.nan, np.float16)
            luoi[fc - f0, nc] = q
            np.save(os.path.join(RA, f'du_{c}_{fo}_{h}.npy'), luoi)
            del m
        del ds
        gc.collect()


if __name__ == '__main__':
    main()

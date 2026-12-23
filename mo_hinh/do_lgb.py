"""
QĐ-073: dò tham số / nhóm đặc trưng LightGBM trên MỘT lần dựng đặc trưng (thu_lgb.py dựng lại mỗi lần chạy). Chấm trên mẫu cố
định 1 triệu ô mỗi fold — chỉ để so các cách với nhau; cấu hình được chọn phải chấm lại đủ ô bằng thu_lgb.py --du.
Chạy (môi trường ML):  python do_lgb.py --fold=B --tam=60 --bo_cach=tham_so|dac_trung
"""
import json
import os
import sys
import time

import lightgbm as lgb
import numpy as np

from dac_trung_kho import DacTrung
from kho import O, Kho, mae
from thu_ho_so import FOLD
from thu_lgb import RA, bang_lgb, mau_hoc, tham_so

GON = ('var', 'chung*', 'poi_*', 'trung_gian', 'so_lan', 'de_ngap*', 'mua*', 'kn_*', 'su_co', 'tre_*', 'ty_le*')
CACH = {
    'v4': {                                                        # (số dòng, học từ ngày thứ mấy): bỏ những ngày đầu hồ sơ còn mỏng
        'v4 gon, tu ngay 5': ({}, 300, 3e6, GON),
        'v4 gon, tu ngay 14': ({}, 300, (3e6, 14), GON),
        'v4 gon, tu ngay 21': ({}, 300, (3e6, 21), GON),
        'v4 rat gon, tu ngay 14': ({}, 300, (3e6, 14), GON + ('kmh', 'r_thuong', 'r_ha')),
    },
    'v3': {
        'v3 day du': ({}, 300, 3e6, ()),
        'v3 bo dac trung moi': ({}, 300, 3e6, ('l5_t*', 'l5_yen')),
        'v3 gon': ({}, 300, 3e6, GON),
        'v3 gon, 7 trieu dong': ({}, 300, 7e6, GON),
        'v3 gon, 7 trieu, 511 la': ({'num_leaves': 511, 'min_data_in_leaf': 1000}, 300, 7e6, GON),
        'v3 gon, 7 trieu, 127 la 600 cay': ({'num_leaves': 127}, 600, 7e6, GON),
        'v3 gon, 7 trieu, 255 la lr .03 500 cay': ({'learning_rate': .03, 'min_data_in_leaf': 1000}, 500, 7e6, GON),
    },
    'tham_so': {
        'goc 255 la': ({}, 300, 3e6, ()),
        '63 la': ({'num_leaves': 63}, 600, 3e6, ()),
        '127 la lr .03': ({'num_leaves': 127, 'learning_rate': .03}, 600, 3e6, ()),
        '255 la, la >= 3000': ({'min_data_in_leaf': 3000}, 300, 3e6, ()),
        '255 la, cot .3': ({'feature_fraction': .3}, 300, 3e6, ()),
        '7 trieu dong': ({}, 300, 7e6, ()),
        '7 trieu dong, 511 la, cot .3': ({'num_leaves': 511, 'feature_fraction': .3, 'min_data_in_leaf': 1000}, 300, 7e6, ()),
    },
    'dac_trung': {
        'day du': ({}, 300, 3e6, ()),
        'bo luot 5 phut': ({}, 300, 3e6, ('l5_*',)),
        'bo khong gian': ({}, 300, 3e6, ('e_noi', 'e_g*', 'e_loai', 'e2_*')),
        'bo var': ({}, 300, 3e6, ('var',)),
        'bo phan vi': ({}, 300, 3e6, ('q10*', 'q25*', 'q75*', 'q90*', 'q50_gan*')),
        'bo ho so trung binh': ({}, 300, 3e6, ('p1*', 'p2*', 'p3*')),
        'bo mua su co': ({}, 300, 3e6, ('mua*', 'kn_*', 'su_co', 'tre_*', 'ty_le*')),
        'bo tinh / poi': ({}, 300, 3e6, ('poi_*', 'trung_gian', 'so_lan', 'dai', 'de_ngap*')),
        'bo hom qua tuan truoc': ({}, 300, 3e6, ('e_hom*', 'e_tuan*', 'e_3ngay*')),
        'bo chung': ({}, 300, 3e6, ('chung*',)),
    }}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = dict(x[2:].split('=', 1) if '=' in x else (x[2:], '1') for x in sys.argv[1:])
    tam = [int(x) for x in a.get('tam', '60').split(',')]
    kho = Kho('2026-12-08 23:45')
    cach = CACH[a.get('bo_cach', 'tham_so')]
    chi = a.get('chi', '').split(',') if 'chi' in a else None
    dong_cua = lambda x: x if isinstance(x, tuple) else (x, 5)
    so_max = max(7e6 if isinstance(c[2], tuple) else c[2] for c in cach.values())
    for fo in a.get('fold', 'B').split(','):
        dt, viec = DacTrung(kho, kho.moc(FOLD[fo][0]) + 1, tam), []
        for h in tam:                                              # dựng hết bảng rồi bỏ kho đặc trưng cho nhẹ RAM
            f, n = kho.o_cham(*FOLD[fo][1:], h)
            ch = np.sort(np.random.default_rng(1).choice(len(f), 1_000_000, replace=False))
            f, n = f[ch], n[ch]
            y, g = kho.R[f + h // 15, n], dt.goc(f, n, h)
            Xc, ten = dt.X(f, n, h)
            fh, nh = mau_hoc(kho, dt.cat, h, so_max)
            if so_max > 3e6:                                       # xáo để "3 triệu dòng" = lát đầu của bảng lớn
                th = np.random.default_rng(7).permutation(len(fh))
                fh, nh = fh[th], nh[th]
            ds = {}
            for so, tu in sorted({dong_cua(c[2]) for c in cach.values()}):
                ch = np.flatnonzero(fh >= tu * O)[:int(so)]
                ds[so, tu] = bang_lgb(dt, fh[ch], nh[ch], h)[0]
                print(f'  tu ngay {tu}: {len(ch):,} dong', flush=True)
            viec.append((h, y, g, Xc, ten, ds))
            print(f'{fo} {h}: dung bang xong, {len(ten)} cot', flush=True)
        del dt
        for h, y, g, Xc, ten, ds in viec:
            for ten_c, (ts, vong, dong, bo) in cach.items():
                if chi and not any(x in ten_c for x in chi):
                    continue
                t0 = time.time()
                # Tắt đặc trưng bằng feature_contri = 0 (gain nhân 0 nên không bao giờ được chọn): khỏi dựng lại bảng.
                giu = [0. if t in bo or any(t.startswith(b[:-1]) for b in bo if b.endswith('*')) else 1. for t in ten]
                m = lgb.train(tham_so() | {'feature_pre_filter': False} | ts | ({} if all(giu) else {'feature_contri': giu}), ds[dong_cua(dong)], vong)
                kq = {v: round(mae(y, np.clip(g + m.predict(Xc, num_iteration=v), 0, 1)), 4) for v in (vong // 2, vong)}
                del m
                print(f'{fo} {h} {ten_c:32s} {int(sum(giu))} cot {kq} {time.time() - t0:.0f}s', flush=True)
                open(os.path.join(RA, 'do.jsonl'), 'a', encoding='utf-8').write(json.dumps(
                    {'luc': time.strftime('%Y-%m-%d %H:%M'), 'fold': fo, 'tam': h, 'cach': ten_c, 'mae': kq, 'vong': vong, 'dong': dong},
                    ensure_ascii=False) + '\n')


if __name__ == '__main__':
    main()

"""
QĐ-073: học cấu hình chốt tới một mốc rồi đóng gói cho dự báo trực tiếp (he_thong/du_bao_song.py).

Chạy (môi trường ML):  python dong_goi.py --het_hoc="2026-12-02 19:45" --ten=song_B [--dong=7e6] [--la=511] [--cay=400,250,150] [--ghi_du] [--phan=2]
Ra:  mo_hinh/ket_qua/<ten>/{15,30,60}.json   mô hình XGBoost
                          /doan_f.npz        thống kê + hệ số hồi quy từng đoạn (đóng băng tại mốc học), mã mô hình, danh sách đoạn
                          /mo_ta.json        cấu hình, mốc học, thời gian
  --phan=2: học mô hình thứ hai trên các dòng mà mô hình thứ nhất KHÔNG thấy (cùng --dong), hạt khác -> {15,30,60}_2.json; dự báo là
            trung bình hai mô hình.
  --trong: học thêm mô hình phân loại "đường trống hẳn" (r đích = 1) trên cùng bảng -> {15,30,60}_trong.json; --chi_trong: chỉ học phần đó, dùng lại
            {15,30,60}.json đã có (--tam=60: chỉ tầm đó, để học nốt sau khi bị ngắt).
  --ghi_du: nếu mốc học là của fold A / B thì chấm luôn ĐỦ Ô của fold và ghi du_<ten>_<fold>_<tầm>.npy cho ghep.py.
Không đọc, không in gì sau --cuoi (mặc định 2026-12-08 23:45, phần sau đó là fold C giữ kín).
"""
import gc
import json
import os
import sys
import time

import numpy as np

import do_xgb as dx
from dac_trung_kho import DacTrung
from kho import GOC, Kho, mae, moc_ls
from thu_ho_so import FOLD
from thu_lgb import RA, mau_hoc

TAM = (15, 30, 60)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = dict(x[2:].split('=', 1) if '=' in x else (x[2:], '1') for x in sys.argv[1:])
    het_hoc, ten = a['het_hoc'], a['ten']
    kho = Kho(a.get('cuoi', '2026-12-08 23:45'))
    cat = kho.moc(het_hoc) + 1
    fo = next((f for f, v in FOLD.items() if v[0] == het_hoc), None) if 'ghi_du' in a else None
    phan = int(a.get('phan', 1))
    ts = dx.tham_so(max_leaves=int(a.get('la', 511)), min_child_weight=float(a.get('lamin', 500)), colsample_bytree=float(a.get('cot', .6)),
                    seed=41 + phan)
    duoi = '' if phan == 1 else f'_{phan}'
    chi_trong, trong = 'chi_trong' in a, 'trong' in a or 'chi_trong' in a
    ra = os.path.join(GOC, 'mo_hinh', 'ket_qua', ten)
    os.makedirs(ra, exist_ok=True)
    t0 = time.time()
    tam = tuple(map(int, a['tam'].split(','))) if 'tam' in a else TAM
    assert tam == TAM or chi_trong, '--tam chi dung de hoc not phan --chi_trong (doan_f.npz can du ba tam)'
    dt = DacTrung(kho, cat, tam, co_var=False)
    gc.collect()
    print(f'dac trung {time.time() - t0:.0f}s', flush=True)
    ma = f'{ten}_{kho.khung[cat - 1]:%Y%m%d_%H%M}'
    if phan == 1 and not chi_trong:
        np.savez(os.path.join(ra, 'doan_f.npz'), doan=kho.doan, ma=ma, **dt.thong_ke())
    mo_ta = {'ma': ma, 'het_hoc': str(kho.khung[cat - 1]), 'tham_so': ts, 'cay': dict(zip(TAM, map(int, a.get('cay', '400,250,150').split(',')))), 'dong': float(a.get('dong', 7e6)),
             'tu_ngay': 14, 'bo_cot': dx.RAT_GON, 'mae': {}, 'luc': time.strftime('%Y-%m-%d %H:%M')}
    for h in tam:
        t1 = time.time()
        f, n = mau_hoc(kho, cat, h, mo_ta['dong'], mo_ta['tu_ngay'], con_lai=phan > 1)
        ds = dx.xgb.QuantileDMatrix(dx.Lo(dt, f, n, h, dx.RAT_GON), max_bin=255)
        if chi_trong:
            m = dx.xgb.Booster(model_file=os.path.join(ra, f'{h}{duoi}.json'))
            m.set_param({'device': 'cuda'})
        else:
            m = dx.xgb.train(ts, ds, mo_ta['cay'][h])
            m.save_model(os.path.join(ra, f'{h}{duoi}.json'))
        mt = None
        if trong:
            ds.set_label((kho.R[f + h // 15, n] > .9999).astype(np.float32))
            mt = dx.xgb.train(ts | {'objective': 'binary:logistic', 'min_child_weight': 100}, ds, mo_ta['cay'][h])
            mt.save_model(os.path.join(ra, f'{h}_trong.json'))
        del ds
        gc.collect()
        print(f'{h} phut: {len(f):,} dong, hoc {time.time() - t1:.0f}s', flush=True)
        if fo:
            f, n = kho.o_cham(*FOLD[fo][1:], h)
            y = kho.R[f + h // 15, n]
            q = dx.du(m, dt, f, n, h, dx.RAT_GON, mt=mt)
            l = moc_ls(kho, cat)[0](f + h // 15, n)
            l = mae(y, np.where(np.isnan(l), kho.R[f, n], l))
            mo_ta['mae'][h] = round(mae(y, q), 4)
            print(f'  fold {fo} {h} phut, {len(f):,} o: MAE {mo_ta["mae"][h]}, LS {l:.4f}, duoi LS {100 * (1 - mo_ta["mae"][h] / l):.2f}%', flush=True)
            f0 = kho.moc(FOLD[fo][1])
            luoi = np.full((kho.moc(FOLD[fo][2]) - f0 + 1, kho.N), np.nan, np.float16)
            luoi[f - f0, n] = q
            np.save(os.path.join(RA, f'du_{ten}{"_trong" if trong else ""}{duoi}_{fo}_{h}.npy'), luoi)
        del m, mt
    mo_ta['trong'] = trong
    json.dump(mo_ta, open(os.path.join(ra, f'mo_ta{"_trong" if chi_trong else ""}{duoi}.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(f'xong {time.time() - t0:.0f}s -> {ra}')


if __name__ == '__main__':
    main()

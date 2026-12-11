"""
QĐ-057 (ghi 11/12/2026 01:18, TRƯỚC khi chạy): BangGon (đọc từng tệp ngày, lấy mẫu trước khi dựng X) phải ra đúng
những gì đường cũ (BangHoc + lấy mẫu sau, thu_lay_mau.hoc_mot) ra, trên dữ liệu thật — và tốn ít bộ nhớ hơn bao nhiêu.
  Như QĐ-056: học 29/10 → 02/12 19:45, cắt 08/12 23:45, mẫu 50% hạt 42, cấu hình chốt của 3 tầm.
  Luật 2: mã băm X và đích học của đường mới = đường cũ, ở cả 3 tầm.
  Luật 3: học lại mô hình 50% theo đường mới → cùng số vòng, từng cây giống hệt, dự báo 1 triệu dòng đầu bằng đúng
          mô hình 50% đã lưu ở QĐ-056 (ket_qua/thu_lay_mau/{tầm}_50.joblib).
  (Luật 1 là kiem_thu/test_bang_gon.py.)

Chạy:  BO_LOI_NGUON=1 python kiem_bang_gon.py      (~45 phút; mỗi bước trong tiến trình riêng, xong bước nào lưu bước đó,
       chạy lại thì bỏ qua bước đã có)
Ra:    mo_hinh/ket_qua/kiem_bang_gon/ket_qua.json (không lên git)
"""
import hashlib
import json
import os
import subprocess
import sys
import time

import joblib
import numpy as np

from chon_cau_hinh_cuoi import goc_bt
from dac_trung import NHAN, THEM_THU, BangGon, BangHoc, tra_bo_nho_dem
from do_cay_to import XAC
from du_bao_moi import CAU_HINH
from moc_so_sanh import RA
from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm
from thu_lay_mau import CAU, HAT, tep

RA_K = os.path.join(RA, 'kiem_bang_gon')
TY_LE = 0.5
SO_DONG_SO_DU_BAO = 1_000_000
TAM = ['15', '30', '60']


def bo_nho(nhan):
    """In và trả bộ nhớ cam kết của tiến trình (hiện tại / đỉnh, GiB) và RAM còn trống của máy."""
    import psutil
    mi, vm = psutil.Process().memory_info(), psutil.virtual_memory()
    so = {'giu': round(mi.private / 2**30, 2), 'dinh': round(getattr(mi, 'peak_pagefile', 0) / 2**30, 2),
          'may_con': round(vm.available / 2**30, 2)}
    print(f'  [bo nho] {nhan}: giu {so["giu"]} GiB, dinh {so["dinh"]} GiB; may con {so["may_con"]} GiB RAM', flush=True)
    return so


def bam(X, dich):
    """Mã băm của tên cột, từng cột X (float32) và đích học (float64)."""
    g = hashlib.sha256('|'.join(X.columns).encode())
    for c in X.columns:
        g.update(np.ascontiguousarray(X[c].to_numpy(dtype=np.float32)).tobytes())
    g.update(np.ascontiguousarray(dich, dtype=np.float64).tobytes())
    return g.hexdigest()


def tep_buoc(duong, h):
    return os.path.join(RA_K, f'{duong}_{h}.json')


def duong_cu(h):
    """Y như thu_lay_mau.hoc_mot tới trước fit."""
    cf, y = CAU[h], NHAN[h]
    t = time.time()
    bang = BangHoc(het_hoc=XAC['het_hoc'], cuoi=XAC['cuoi'], ho_so_thu=True)
    a = bang.nhan(bang.hoc, y)
    bang.d = bang.hoc = bang.kiem = None
    tra_bo_nho_dem()
    X = bang.X(a, int(h))
    dich = a[y].to_numpy() - goc_bt(cf['goc'], h, a, X)
    if cf['bo_thu']:
        X = X.drop(columns=THEM_THU)
    n_du = len(a)
    del a, bang
    chon = np.sort(np.random.default_rng(HAT).permutation(n_du)[:int(round(TY_LE * n_du))])
    X, dich = X.iloc[chon], dich[chon]
    tra_bo_nho_dem()
    kq = {'bam': bam(X, dich), 'dong': len(X), 'dong_du': n_du, 'cot': len(X.columns), 'kieu_dich': str(dich.dtype),
          'bo_nho_truoc_fit': bo_nho(f'cu {h} phut: X xong'), 'giay': round(time.time() - t)}
    return kq


def cung_mo_hinh(m1, m2, X):
    cay = all(p1.nodes.tobytes() == p2.nodes.tobytes()
              for v1, v2 in zip(m1._predictors, m2._predictors) for p1, p2 in zip(v1, v2))
    return {'cung_so_vong': int(m1.n_iter_) == int(m2.n_iter_), 'vong': [int(m1.n_iter_), int(m2.n_iter_)],
            'cung_cay': bool(cay and len(m1._predictors) == len(m2._predictors)),
            'cung_goc': bool(np.array_equal(m1._baseline_prediction, m2._baseline_prediction)),
            'cung_du_bao': bool(np.array_equal(m1.predict(X), m2.predict(X)))}


def duong_moi(h):
    cf, y = CAU[h], NHAN[h]
    t = time.time()
    bang = BangGon(het_hoc=XAC['het_hoc'], cuoi=XAC['cuoi'], ho_so_thu=True)
    kq = {'bo_nho_dung_bang': bo_nho(f'moi {h} phut: dung bang xong')}
    a, n_du = bang.hoc_mau(y, TY_LE, HAT)
    kq['bo_nho_lay_mau'] = bo_nho(f'moi {h} phut: lay mau xong ({len(a):,} / {n_du:,} dong)')
    X = bang.X(a, int(h))
    dich = a[y].to_numpy() - goc_bt(cf['goc'], h, a, X)
    if cf['bo_thu']:
        X = X.drop(columns=THEM_THU)
    del a, bang
    tra_bo_nho_dem()
    kq.update({'bam': bam(X, dich), 'dong': len(X), 'dong_du': n_du, 'cot': len(X.columns),
               'kieu_dich': str(dich.dtype), 'bo_nho_truoc_fit': bo_nho(f'moi {h} phut: X xong'),
               'giay_dung': round(time.time() - t)})
    X_thu = X.iloc[:SO_DONG_SO_DU_BAO].copy()
    kho = [X]
    cot_loai = list(X.columns).index('loai')
    del X
    t = time.time()
    m = tao_gbm(CAU_HINH[h][0], cot_loai).set_params(**cf['tham_so'])
    fit_tiet_kiem(m, kho, dich)
    kq['bo_nho_fit'] = bo_nho(f'moi {h} phut: fit xong ({m.n_iter_} vong)')
    kq['giay_fit'] = round(time.time() - t)
    kq['so_voi_mo_hinh_50'] = cung_mo_hinh(m, joblib.load(tep(h, TY_LE)), X_thu)
    return kq


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) == 3 and sys.argv[1] in ('--cu', '--moi'):
        duong, h = sys.argv[1][2:], sys.argv[2]
        kq = (duong_cu if duong == 'cu' else duong_moi)(h)
        with open(tep_buoc(duong, h), 'w', encoding='utf-8') as g:
            json.dump(kq, g, ensure_ascii=False, indent=1)
        return
    os.makedirs(RA_K, exist_ok=True)
    try:                            # nhường máy cho người dùng; tiến trình con thừa hưởng mức này (không đổi kết quả)
        import psutil
        psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except Exception:
        pass
    t0 = time.time()
    for duong in ('cu', 'moi'):
        for h in TAM:
            if os.path.exists(tep_buoc(duong, h)):
                print(f'{duong} {h} phut: da co, bo qua', flush=True)
                continue
            t = time.time()
            r = subprocess.run([sys.executable, os.path.abspath(__file__), f'--{duong}', h])
            if r.returncode != 0:
                sys.exit(f'LOI: buoc {duong} {h} phut thoat ma {r.returncode}')
            print(f'{duong} {h} phut xong ({time.time() - t:.0f}s)', flush=True)
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'ty_le': TY_LE, 'tam': {}}
    dat = True
    for h in TAM:
        with open(tep_buoc('cu', h), encoding='utf-8') as g:
            cu = json.load(g)
        with open(tep_buoc('moi', h), encoding='utf-8') as g:
            moi = json.load(g)
        so = moi['so_voi_mo_hinh_50']
        luat2 = cu['bam'] == moi['bam'] and cu['dong_du'] == moi['dong_du']
        luat3 = so['cung_so_vong'] and so['cung_cay'] and so['cung_goc'] and so['cung_du_bao']
        dat = dat and luat2 and luat3
        kq['tam'][h] = {'luat2_cung_X_dich': luat2, 'luat3_cung_mo_hinh': luat3, 'cu': cu, 'moi': moi}
        print(f'{h} phut | {moi["dong"]:,} / {moi["dong_du"]:,} dong | X+dich {"KHOP" if luat2 else "LECH"} | '
              f'mo hinh {"GIONG HET" if luat3 else "KHAC"} {so} | dinh cu {cu["bo_nho_truoc_fit"]["dinh"]} GiB -> '
              f'moi: dung bang {moi["bo_nho_dung_bang"]["dinh"]}, truoc fit {moi["bo_nho_truoc_fit"]["dinh"]}, '
              f'sau fit {moi["bo_nho_fit"]["dinh"]} GiB', flush=True)
    kq['dat'] = dat
    with open(os.path.join(RA_K, 'ket_qua.json'), 'w', encoding='utf-8') as g:
        json.dump(kq, g, ensure_ascii=False, indent=1)
    print(f'{"DAT" if dat else "KHONG DAT"} ca 3 tam ({time.time() - t0:.0f}s) -> {RA_K}', flush=True)
    if not dat:
        sys.exit(1)


if __name__ == '__main__':
    main()

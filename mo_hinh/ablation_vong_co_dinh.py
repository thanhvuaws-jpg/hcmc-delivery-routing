"""
QĐ-060 (ghi 11/12/2026 14:50, TRƯỚC khi chạy): đo lại đóng góp sự cố / thời tiết như QĐ-059 (ablation_cuoi.py) nhưng TẮT
dừng sớm, học đúng N vòng cho cả 3 bản (đủ, bỏ sự cố, bỏ thời tiết) — gỡ nhiễu điểm dừng sớm.
  N = số vòng lớn nhất mà 3 bản đã dừng ở QĐ-059: 15 phút 173, 30 phút 512, 60 phút 1.000.
  Cùng mẫu 50% hạt 42, BangGon, chấm 03/12 → 08/12 bằng cham_gon, cùng tập con, bootstrap và luật đọc như QĐ-059.
  Tự kiểm LS 6,489 / 6,494 / 6,507.

Chạy:  BO_LOI_NGUON=1 python ablation_vong_co_dinh.py      (~2,5–3 giờ; mỗi mô hình một tiến trình con, lưu ngay, chạy
       lại thì dùng lại)
Ra:    mo_hinh/ket_qua/ablation_vong_co_dinh/ket_qua.json, *.joblib (không lên git)
"""
import json
import os
import subprocess
import sys
import time

import joblib

from ablation_cuoi import BIEN_THE, phan_tich
from cham_gon import cham
from chon_cau_hinh_cuoi import goc_bt
from dac_trung import NHAN, NHOM, THEM_THU, BangGon, tra_bo_nho_dem
from do_cay_to import XAC
from du_bao_moi import CAU_HINH
from kiem_bang_gon import bo_nho
from kiem_tuan_moi import thap_hon
from moc_so_sanh import RA, LichSu
from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm
from thu_lay_mau import CAU, HAT, mae
from train_giua_ky import mua_tuan

RA_V = os.path.join(RA, 'ablation_vong_co_dinh')
RA_59 = os.path.join(RA, 'ablation_cuoi', 'ket_qua.json')
TY_LE = 0.5
VONG = {'15': 173, '30': 512, '60': 1000}
BAN = {'du': None, **BIEN_THE}
LS_DA_BAO = {'15': 6.489, '30': 6.494, '60': 6.507}


def tep(h, ten):
    return os.path.join(RA_V, f'{h}_{ten}.joblib')


def hoc_mot(h, ten):
    """Tiến trình con: như ablation_cuoi.hoc_mot, thêm bản đủ, tắt dừng sớm, đúng VONG[h] vòng."""
    cf, y = CAU[h], NHAN[h]
    t = time.time()
    bang = BangGon(het_hoc=XAC['het_hoc'], cuoi=XAC['cuoi'], ho_so_thu=True)
    a, n_du = bang.hoc_mau(y, TY_LE, HAT)
    X = bang.X(a, int(h))
    dich = a[y].to_numpy() - goc_bt(cf['goc'], h, a, X)
    bo = [] if BAN[ten] is None else [c for c in NHOM[BAN[ten]] if c in X.columns]
    if BAN[ten] is not None and not bo:
        sys.exit(f'LOI: nhom {BAN[ten]} khong co cot nao trong X')
    X = X.drop(columns=(THEM_THU if cf['bo_thu'] else []) + bo)
    del a, bang
    tra_bo_nho_dem()
    kho = [X]
    cot_loai = list(X.columns).index('loai')
    so_cot, so_dong = len(X.columns), len(X)
    del X
    m = tao_gbm(CAU_HINH[h][0], cot_loai).set_params(**{**cf['tham_so'], 'max_iter': VONG[h], 'early_stopping': False})
    fit_tiet_kiem(m, kho, dich)
    if int(m.n_iter_) != VONG[h]:
        sys.exit(f'LOI: hoc {m.n_iter_} vong, phai dung {VONG[h]}')
    bo_nho(f'{h} phut {ten}: fit xong ({m.n_iter_} vong)')
    joblib.dump(m, tep(h, ten))
    with open(tep(h, ten) + '.json', 'w', encoding='utf-8') as g:
        json.dump({'cot_bo': bo, 'so_cot': so_cot, 'dong': so_dong, 'dong_du': n_du, 'vong': int(m.n_iter_),
                   'giay': round(time.time() - t)}, g, ensure_ascii=False)
    print(f'  (con) {h} phut {ten}: bo {bo}, {so_cot} cot, {so_dong:,} dong, {m.n_iter_} vong, {time.time() - t:.0f}s',
          flush=True)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if '--hoc' in sys.argv:
        i = sys.argv.index('--hoc')
        hoc_mot(sys.argv[i + 1], sys.argv[i + 2])
        return
    os.makedirs(RA_V, exist_ok=True)
    try:                            # nhường máy cho người dùng; tiến trình con thừa hưởng mức này (không đổi kết quả)
        import psutil
        psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except Exception:
        pass
    t0 = time.time()
    for h in CAU:
        for ten in BAN:
            if not os.path.exists(tep(h, ten)):
                t = time.time()
                subprocess.run([sys.executable, os.path.abspath(__file__), '--hoc', h, ten], check=True)
                print(f'hoc {h} phut {ten} xong ({time.time() - t:.0f}s)', flush=True)
    with open(RA_59, encoding='utf-8') as g:
        kq59 = json.load(g)
    bang = BangGon(het_hoc=XAC['het_hoc'], cuoi=XAC['cuoi'], ho_so_thu=True)
    lich_su = LichSu(bang.hep_hoc())
    tra_bo_nho_dem()
    bo_nho('me: dung bang + LS xong')
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'hoc_toi': XAC['het_hoc'], 'kiem_tu': str(XAC['dau']),
          'kiem_toi': str(XAC['cuoi']), 'ty_le_mau': TY_LE, 'hat': HAT, 'vong': VONG,
          'mua_tuan_kiem': mua_tuan(XAC['dau'], XAC['cuoi']), 'tam': {}}
    lech, nguoc_chieu = [], []
    for h, cf in CAU.items():
        mh = {ten: joblib.load(tep(h, ten)) for ten in BAN}
        c = cham(bang, h, mh, cf['goc'], XAC['dau'], XAC['cuoi'], lich_su=lich_su)
        mls = mae(c['yt'], c['ls'])
        if abs(mls - LS_DA_BAO[h]) > 0.0005:
            lech.append(f'{h} phut LS {mls} (da bao {LS_DA_BAO[h]})')
        p = phan_tich(h, c)
        p['mae'] = {'lich_su': mls, **{k: mae(c['yt'], v) for k, v in c['du'].items()}}
        p['thap_hon_lich_su_pt'] = {k: thap_hon(p['mae'][k], mls) for k in c['du']}
        p['hoc'] = {ten: json.load(open(tep(h, ten) + '.json', encoding='utf-8')) for ten in BAN}
        p['so_voi_qd059'] = {}
        for ten_tap, ra in p['tap'].items():
            for bt, v in ra['bo_nhom'].items():
                cu = kq59['tam'][h]['tap'][ten_tap]['bo_nhom'][bt]
                if 'chenh' in v and 'chenh' in cu:
                    cung = (v['chenh'] > 0) == (cu['chenh'] > 0)
                    p['so_voi_qd059'][f'{ten_tap}/{bt}'] = {'qd059': cu['chenh_pt'], 'qd060': v['chenh_pt'],
                                                            'cung_chieu': cung}
                    if not cung and ten_tap in ('toan_bo', 'co_su_co'):
                        nguoc_chieu.append(f'{h} phut {ten_tap} {bt}: {cu["chenh_pt"]:+.2f}% -> {v["chenh_pt"]:+.2f}%')
        kq['tam'][h] = p
        print(f'\n{h} phut ({p["o"]:,} o, {p["so_khoi"]} khoi): MAE {p["mae"]}', flush=True)
        for ten_tap, ra in p['tap'].items():
            print(f'  {ten_tap:<17} {ra["o"]:>9,} o ({ra["ty_le_o"]:.1%}, {ra["khoi_co_o"]} khoi) | ' + ' | '.join(
                f'{bt} {v.get("chenh", float("nan")):+.4f} ({v.get("chenh_pt", float("nan")):+.2f}%) '
                f'KC95 {v.get("kc95")} -> {v["ket_luan"]}' for bt, v in ra['bo_nhom'].items()), flush=True)
        del c, mh
        tra_bo_nho_dem()
    kq['nguoc_chieu_qd059'] = nguoc_chieu
    kq['tu_kiem'] = 'khop' if not lech else lech
    with open(os.path.join(RA_V, 'ket_qua.json'), 'w', encoding='utf-8') as g:
        json.dump(kq, g, ensure_ascii=False, indent=1)
    print(f'\nnguoc chieu so voi QĐ-059 (toan bo / co su co): {nguoc_chieu or "khong"}', flush=True)
    if lech:
        sys.exit('KHONG KHOP so da bao -> khong dung ket qua: ' + '; '.join(lech))
    print(f'tu kiem khop -> {RA_V} ({time.time() - t0:.0f}s)', flush=True)


if __name__ == '__main__':
    main()

"""
QĐ-059 (ghi TRƯỚC khi chạy): sự cố và thời tiết giúp cấu hình chốt bao nhiêu? (câu hỏi 3 của đề tài)
  Cấu hình chốt của 3 tầm (như QĐ-056), học trên cùng mẫu 50% dòng (hạt 42) của phần học 29/10 → 02/12 19:45, bảng gọn
  BangGon (QĐ-057). Bản "đủ" là mô hình 50% đã có (ket_qua/thu_lay_mau/{tầm}_50.joblib). Mỗi biến thể bỏ một nhóm
  (dac_trung.NHOM): bo_su_co = su_co, tre_su_co_s, ty_le_dong; bo_thoi_tiet = mua_db_0, mua_db_1, kn_mua_db_1.
  Chấm bộ ô chặt 03/12 → 08/12 bằng cham_gon (QĐ-058). Tự kiểm: bản đủ 5,271 / 5,799 / 5,906, LS 6,489 / 6,494 / 6,507.
  Tập con như ablation.py: toàn bộ, ban ngày, có dữ liệu sự cố, đoạn đang có sự cố, dự báo mưa giờ kế ≥ 1 mm, đổi mạnh
  (|thật − hiện tại| ≥ 15 điểm).
  Chênh = MAE(bỏ nhóm) − MAE(đủ), KC95 bootstrap theo khối (ngày, giờ), 2.000 lần, hạt 42, ghép cặp (cùng khối cho mọi
  biến thể).
  Luật đọc: KC95 nằm hẳn trên 0 → nhóm GIÚP; hẳn dưới 0 → nhóm LÀM HẠI; chứa 0 → chưa phân biệt được với nhiễu.
  Tập con < 30 khối có ô hoặc < 1.000 ô → "không đủ dữ liệu để kết luận".

Chạy:  BO_LOI_NGUON=1 python ablation_cuoi.py      (~1,5 giờ; mỗi mô hình học trong tiến trình con, lưu ngay, chạy lại
       thì dùng lại)
Ra:    mo_hinh/ket_qua/ablation_cuoi/ket_qua.json, *.joblib (không lên git)
"""
import json
import os
import subprocess
import sys
import time

import joblib
import numpy as np
import pandas as pd

import thu_lay_mau
from cham_gon import cham
from chon_cau_hinh_cuoi import goc_bt
from dac_trung import NHAN, NHOM, THEM_THU, BangGon, tra_bo_nho_dem
from do_cay_to import XAC
from du_bao_moi import CAU_HINH
from kiem_bang_gon import bo_nho
from kiem_tuan_moi import thap_hon
from moc_so_sanh import RA, LichSu, mae_theo_ngay
from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm
from thu_lay_mau import CAU, HAT, mae
from train_giua_ky import mua_tuan

RA_A = os.path.join(RA, 'ablation_cuoi')
TY_LE = 0.5
BIEN_THE = {'bo_su_co': 'su_co', 'bo_thoi_tiet': 'thoi_tiet'}
DA_BAO = {'15': (5.271, 6.489), '30': (5.799, 6.494), '60': (5.906, 6.507)}
SO_LAN_BOOT = 2000
IT_KHOI, IT_O = 30, 1000


def tep(h, ten):
    return os.path.join(RA_A, f'{h}_{ten}.joblib')


def hoc_mot(h, ten):
    """Tiến trình con: như kiem_bang_gon.duong_moi (đã kiểm giống hệt đường cũ, QĐ-057) nhưng bỏ thêm một nhóm."""
    cf, y = CAU[h], NHAN[h]
    t = time.time()
    bang = BangGon(het_hoc=XAC['het_hoc'], cuoi=XAC['cuoi'], ho_so_thu=True)
    a, n_du = bang.hoc_mau(y, TY_LE, HAT)
    X = bang.X(a, int(h))
    dich = a[y].to_numpy() - goc_bt(cf['goc'], h, a, X)
    bo = [c for c in NHOM[BIEN_THE[ten]] if c in X.columns]
    if not bo:
        sys.exit(f'LOI: nhom {BIEN_THE[ten]} khong co cot nao trong X')
    khong_co = [c for c in NHOM[BIEN_THE[ten]] if c not in X.columns]
    X = X.drop(columns=(THEM_THU if cf['bo_thu'] else []) + bo)
    del a, bang
    tra_bo_nho_dem()
    kho = [X]
    cot_loai = list(X.columns).index('loai')
    so_cot, so_dong = len(X.columns), len(X)
    del X
    m = tao_gbm(CAU_HINH[h][0], cot_loai).set_params(**cf['tham_so'])
    fit_tiet_kiem(m, kho, dich)
    bo_nho(f'{h} phut {ten}: fit xong ({m.n_iter_} vong)')
    joblib.dump(m, tep(h, ten))
    with open(tep(h, ten) + '.json', 'w', encoding='utf-8') as g:
        json.dump({'cot_bo': bo, 'cot_nhom_khong_co_trong_X': khong_co, 'so_cot': so_cot, 'dong': so_dong,
                   'dong_du': n_du, 'vong': int(m.n_iter_), 'giay': round(time.time() - t)}, g, ensure_ascii=False)
    print(f'  (con) {h} phut {ten}: bo {bo}, {so_cot} cot, {so_dong:,} dong, {m.n_iter_} vong, '
          f'{time.time() - t:.0f}s', flush=True)


def trong_so_boot(nk, rng):
    """(SO_LAN_BOOT, nk): số lần mỗi khối được rút trong từng mẫu bootstrap."""
    chon = rng.integers(0, nk, size=(SO_LAN_BOOT, nk))
    w = np.zeros((SO_LAN_BOOT, nk))
    np.add.at(w, (np.repeat(np.arange(SO_LAN_BOOT), nk), chon.ravel()), 1)
    return w


def doc_ket_luan(kc, du_du_lieu):
    if not du_du_lieu:
        return 'khong du du lieu de ket luan'
    if kc[0] > 0:
        return 'GIUP'
    if kc[1] < 0:
        return 'LAM HAI'
    return 'chua phan biet duoc voi nhieu'


def phan_tich(h, c):
    yt, r = c['yt'], c['r']
    gio = c['gio']
    tap = {'toan_bo': np.ones(len(yt), bool), 'ban_ngay': (gio >= 6) & (gio < 22),
           'co_du_lieu_su_co': ~np.isnan(c['su_co']), 'co_su_co': np.nan_to_num(c['su_co']) > 0,
           'co_mua': np.nan_to_num(c['mua_db_1']) >= 1, 'doi_manh': np.abs(yt - r) >= 0.15}
    khoi = pd.factorize(pd.Series(c['ngay']) + ' ' + pd.Series(gio).astype(str))[0]
    nk = int(khoi.max()) + 1
    w = trong_so_boot(nk, np.random.default_rng(HAT))
    e = {k: np.abs(yt - v) * 100 for k, v in c['du'].items()}
    kq = {'o': int(len(yt)), 'so_khoi': nk, 'tap': {}}
    for ten_tap, s in tap.items():
        n_khoi = np.bincount(khoi[s], minlength=nk)
        du_du_lieu = int((n_khoi > 0).sum()) >= IT_KHOI and int(s.sum()) >= IT_O
        tong = {k: np.bincount(khoi[s], v[s], minlength=nk) for k, v in e.items()}
        mae_tap = {k: (round(float(v[s].mean()), 3) if s.any() else None) for k, v in e.items()}
        mau_n = w @ n_khoi
        with np.errstate(invalid='ignore', divide='ignore'):
            mau = {k: (w @ v) / mau_n for k, v in tong.items()}
        ra = {'o': int(s.sum()), 'ty_le_o': round(float(s.mean()), 4), 'khoi_co_o': int((n_khoi > 0).sum()),
              'mae': mae_tap, 'bo_nhom': {}}
        for bt in BIEN_THE:
            if not s.any():
                ra['bo_nhom'][bt] = {'ket_luan': doc_ket_luan(None, False)}
                continue
            chenh = mau[bt] - mau['du']
            diem = float(e[bt][s].mean() - e['du'][s].mean())
            kc = [float(np.nanpercentile(chenh, 2.5)), float(np.nanpercentile(chenh, 97.5))]
            ra['bo_nhom'][bt] = {'chenh': round(diem, 4), 'chenh_pt': round(100 * diem / float(e['du'][s].mean()), 2),
                                 'kc95': [round(kc[0], 4), round(kc[1], 4)],
                                 'ket_luan': doc_ket_luan(kc, du_du_lieu)}
        kq['tap'][ten_tap] = ra
    kq['theo_ngay'] = {k: mae_theo_ngay(yt, v, c['ngay']) for k, v in {'lich_su': c['ls'], **c['du']}.items()}
    return kq


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if '--hoc' in sys.argv:
        i = sys.argv.index('--hoc')
        hoc_mot(sys.argv[i + 1], sys.argv[i + 2])
        return
    os.makedirs(RA_A, exist_ok=True)
    try:                            # nhường máy cho người dùng; tiến trình con thừa hưởng mức này (không đổi kết quả)
        import psutil
        psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except Exception:
        pass
    t0 = time.time()
    for h in CAU:
        for ten in BIEN_THE:
            if not os.path.exists(tep(h, ten)):
                t = time.time()
                subprocess.run([sys.executable, os.path.abspath(__file__), '--hoc', h, ten], check=True)
                print(f'hoc {h} phut {ten} xong ({time.time() - t:.0f}s)', flush=True)
    bang = BangGon(het_hoc=XAC['het_hoc'], cuoi=XAC['cuoi'], ho_so_thu=True)
    lich_su = LichSu(bang.hep_hoc())
    tra_bo_nho_dem()
    bo_nho('me: dung bang + LS xong')
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'hoc_toi': XAC['het_hoc'], 'kiem_tu': str(XAC['dau']),
          'kiem_toi': str(XAC['cuoi']), 'ty_le_mau': TY_LE, 'hat': HAT, 'so_lan_boot': SO_LAN_BOOT,
          'nhom': {bt: NHOM[n] for bt, n in BIEN_THE.items()}, 'mua_tuan_kiem': mua_tuan(XAC['dau'], XAC['cuoi']), 'tam': {}}
    print(f'mua tuan kiem tra: {kq["mua_tuan_kiem"]}', flush=True)
    lech = []
    for h, cf in CAU.items():
        mh = {'du': joblib.load(thu_lay_mau.tep(h, TY_LE)), **{bt: joblib.load(tep(h, bt)) for bt in BIEN_THE}}
        hoc_info = {}
        for bt in BIEN_THE:
            with open(tep(h, bt) + '.json', encoding='utf-8') as g:
                hoc_info[bt] = json.load(g)
        hoc_info['du'] = {'vong': int(mh['du'].n_iter_), 'so_cot': int(mh['du'].n_features_in_)}
        c = cham(bang, h, mh, cf['goc'], XAC['dau'], XAC['cuoi'], lich_su=lich_su)
        me_du, mls = mae(c['yt'], c['du']['du']), mae(c['yt'], c['ls'])
        if abs(me_du - DA_BAO[h][0]) > 0.0005 or abs(mls - DA_BAO[h][1]) > 0.0005:
            lech.append(f'{h} phut: du {me_du} / LS {mls} (da bao {DA_BAO[h]})')
        p = phan_tich(h, c)
        p['hoc'] = hoc_info
        p['thap_hon_lich_su_pt'] = {k: thap_hon(mae(c['yt'], v), mls) for k, v in c['du'].items()}
        kq['tam'][h] = p
        print(f'\n{h} phut ({p["o"]:,} o, {p["so_khoi"]} khoi): du {me_du:.3f}, LS {mls:.3f}', flush=True)
        for ten_tap, ra in p['tap'].items():
            print(f'  {ten_tap:<17} {ra["o"]:>9,} o ({ra["ty_le_o"]:.1%}, {ra["khoi_co_o"]} khoi) | ' + ' | '.join(
                f'{bt} {v.get("chenh", float("nan")):+.4f} ({v.get("chenh_pt", float("nan")):+.2f}%) '
                f'KC95 {v.get("kc95")} -> {v["ket_luan"]}' for bt, v in ra['bo_nhom'].items()), flush=True)
        del c, mh
        tra_bo_nho_dem()
    kq['tu_kiem'] = 'khop' if not lech else lech
    with open(os.path.join(RA_A, 'ket_qua.json'), 'w', encoding='utf-8') as g:
        json.dump(kq, g, ensure_ascii=False, indent=1)
    if lech:
        sys.exit('KHONG KHOP so da bao -> khong dung ket qua: ' + '; '.join(lech))
    print(f'\ntu kiem khop -> {RA_A} ({time.time() - t0:.0f}s)', flush=True)


if __name__ == '__main__':
    main()

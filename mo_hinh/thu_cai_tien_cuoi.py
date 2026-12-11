"""
QĐ-051 (ghi 09/12/2026 TRƯỚC khi chạy): chọn cải tiến GBM cho lần train cuối trên tuần ĐÃ chấm 27/11 → 02/12.
Dữ liệu cắt ở 02/12 23:45 nên tuần 03/12 → (chưa ai nhìn) không được nạp vào bộ nhớ.

  V0  mô hình giữa kỳ đã lưu (gbm_ls_qd032_hoc_toi_20261126_1945.joblib), không học lại.
  V1  V0 + trần 1.000 vòng: chỉ học lại 60 phút (bản 60 phút giữa kỳ dừng đúng ở trần 400; 15 / 30 phút tự dừng ở
      163 / 290 vòng nên học lại cũng y hệt V0).
  V2  V1 + hồ sơ theo TỪNG THỨ (dac_trung.THEM_THU): học lại cả 3 tầm.

Chấm trên bộ ô CHẶT: khung 27/11 00:00 → 02/12 23:45, giờ đích ≤ 02/12 23:45 (bài học "Lệch bộ ô chấm", QĐ-040).
Tự kiểm: V0 và LS phải ra đúng số đã báo (5,260 / 5,955 / 5,947 và 6,583 / 6,584 / 6,592), lệch thì dừng.
Luật chọn: từng tầm, nhận thay đổi khi MAE giảm ≥ 0,2% so với biến thể trước (V1 so V0, V2 so V1); không thì hòa.
Số ở đây là số CHỌN (lạc quan), không phải số báo cáo.

Chạy:  python thu_cai_tien_cuoi.py      (~2 giờ; bộ nhớ đỉnh như train_giua_ky — đừng chạy song song việc nặng khác)
       Mô hình học xong được lưu ngay; chạy lại thì dùng lại tệp đã có (thêm --hoc-lai để học lại).
Ra:    mo_hinh/ket_qua/thu_cai_tien_cuoi/ket_qua.json, *.joblib (không lên git)
"""
import json
import os
import sys
import time

import joblib
import numpy as np
import pandas as pd

from dac_trung import NHAN, THEM_THU, BangHoc, tra_bo_nho_dem
from du_bao_moi import CAU_HINH, LO_DU_BAO, goc
from kiem_tuan_moi import moc, thap_hon
from moc_so_sanh import RA, LichSu, mae_theo_ngay
from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm
from train_giua_ky import bootstrap_ngay

HET_HOC = '2026-11-26 19:45'
CUOI = pd.Timestamp('2026-12-02 23:45')
DAU_KIEM = pd.Timestamp('2026-11-27 00:00')
TEP_V0 = os.path.join(RA, 'gbm_ls_qd032_hoc_toi_20261126_1945.joblib')
RA_THU = os.path.join(RA, 'thu_cai_tien_cuoi')
TRAN_MOI = 1000
NGUONG = 0.2                                      # % MAE — luật chọn QĐ-051
DA_BAO = {'V0': {'15': 5.260, '30': 5.955, '60': 5.947}, 'lich_su': {'15': 6.583, '30': 6.584, '60': 6.592}}
HOC = [('V2', '15'), ('V2', '30'), ('V1', '60'), ('V2', '60')]   # ngắn trước


def bang_moi():
    return BangHoc(het_hoc=HET_HOC, cuoi=CUOI, ho_so_thu=True)


def hoc(bien_the, h, dac_trung_v0):
    """Học một mô hình như train_giua_ky: dựng bảng ở đây và bỏ hẳn trước khi fit (không ai khác giữ tham chiếu)."""
    bang = bang_moi()
    if bang.dac_trung != dac_trung_v0:
        sys.exit('LOI: dac trung tang vang khac luc hoc V0 -> khong so duoc')
    y = NHAN[h]
    a = bang.nhan(bang.hoc, y)
    X = bang.X(a, int(h))
    if bien_the == 'V1':
        X = X.drop(columns=THEM_THU)
    kho = [X]
    dich, n = a[y].to_numpy() - goc(bang, a, h, X, CAU_HINH), len(a)
    cot_loai = list(X.columns).index('loai')
    del a, X, bang
    tra_bo_nho_dem()
    m = tao_gbm(CAU_HINH[h][0], cot_loai)
    m.set_params(max_iter=TRAN_MOI)
    fit_tiet_kiem(m, kho, dich)
    return m, n


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    t0 = time.time()
    os.makedirs(RA_THU, exist_ok=True)
    v0 = joblib.load(TEP_V0)
    mh = {'V0': {h: v0[h] for h in NHAN}, 'V1': {}, 'V2': {}}
    for bt, h in HOC:
        tep = os.path.join(RA_THU, f'{bt}_{h}.joblib')
        if os.path.exists(tep) and '--hoc-lai' not in sys.argv:
            mh[bt][h] = joblib.load(tep)
            print(f'dung lai {os.path.basename(tep)} ({mh[bt][h].n_iter_} vong)', flush=True)
            continue
        t = time.time()
        m, n = hoc(bt, h, v0['dac_trung'])
        joblib.dump(m, tep)
        mh[bt][h] = m
        print(f'hoc {bt} {h} phut: {n:,} dong, {m.n_iter_} vong, {time.time() - t:.0f}s', flush=True)
        tra_bo_nho_dem()
    for h in ('15', '30'):                         # tự dừng trước 400 vòng -> trần 1.000 không đổi gì
        mh['V1'][h] = mh['V0'][h]

    bang = bang_moi()
    lich_su = LichSu(bang.hoc)
    kiem = bang.kiem[bang.kiem['khung'] >= DAU_KIEM]
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'hoc_toi': str(bang.het_hoc), 'kiem_tu': str(DAU_KIEM),
          'kiem_toi': str(CUOI), 'tran_moi': TRAN_MOI, 'nguong_chon_pt': NGUONG,
          'so_vong': {bt: {h: int(m.n_iter_) for h, m in d.items()} for bt, d in mh.items()}, 'tam': {}}
    lech = []
    for h, y in NHAN.items():
        b = bang.nhan(kiem, y)
        b = b[b['khung'] + pd.Timedelta(minutes=int(h)) <= CUOI]
        du = {bt: np.empty(len(b)) for bt in mh}
        for i in range(0, len(b), LO_DU_BAO):
            bi = b.iloc[i:i + LO_DU_BAO]
            Xb = bang.X(bi, int(h))
            g = goc(bang, bi, h, Xb, CAU_HINH)
            X0 = Xb.drop(columns=THEM_THU)
            for bt in mh:
                du[bt][i:i + len(bi)] = np.clip(g + mh[bt][h].predict(Xb if bt == 'V2' else X0), 0, 1)
            del Xb, X0
        m, _ = moc(bang, lich_su, b, h)
        yt = b[y].to_numpy()
        ngay = b['khung'].dt.strftime('%Y-%m-%d').to_numpy()
        tat_ca = {'lich_su': m['lich_su'], 'ho_so': m['ho_so'], **du}
        mae = {k: round(float(np.abs(yt - v).mean() * 100), 3) for k, v in tat_ca.items()}
        theo_ngay = {k: mae_theo_ngay(yt, v, ngay) for k, v in tat_ca.items()}
        for k in ('V0', 'lich_su'):
            if abs(mae[k] - DA_BAO[k][h]) > 0.002:
                lech.append(f'{k} {h} phut {mae[k]} (da bao {DA_BAO[k][h]})')
        giam_tran = thap_hon(mae['V1'], mae['V0'])
        giam_thu = thap_hon(mae['V2'], mae['V1'])
        nhan_tran, nhan_thu = giam_tran >= NGUONG, giam_thu >= NGUONG
        chon = 'V2' if nhan_thu else ('V1' if nhan_tran else 'V0')
        kq['tam'][h] = {
            'o': int(len(b)), 'mae': mae, 'theo_ngay': theo_ngay,
            'thap_hon_lich_su_pt': {bt: thap_hon(mae[bt], mae['lich_su']) for bt in mh},
            'bootstrap_so_lich_su': {bt: bootstrap_ngay(theo_ngay[bt], theo_ngay['lich_su']) for bt in mh},
            'giam_do_tran_pt': giam_tran, 'giam_do_ho_so_thu_pt': giam_thu,
            'nhan_tran_moi': bool(nhan_tran), 'nhan_ho_so_thu': bool(nhan_thu), 'chon': chon}
        print(f'{h:>2} phut | {len(b):,} o | LS {mae["lich_su"]:.3f} | HS {mae["ho_so"]:.3f} | V0 {mae["V0"]:.3f} | '
              f'V1 {mae["V1"]:.3f} ({giam_tran:+.2f}%) | V2 {mae["V2"]:.3f} ({giam_thu:+.2f}%) -> chon {chon}, '
              f'thap hon LS {kq["tam"][h]["thap_hon_lich_su_pt"][chon]:.2f}%', flush=True)
    kq['tu_kiem'] = 'khop' if not lech else lech
    with open(os.path.join(RA_THU, 'ket_qua.json'), 'w', encoding='utf-8') as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)
    if lech:
        sys.exit('KHONG KHOP so da bao -> dung, khong dung ket qua chon: ' + '; '.join(lech))
    print(f'tu kiem V0 / LS khop so da bao. -> {RA_THU} ({time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()

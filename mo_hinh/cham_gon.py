"""
Chấm trên bảng gọn BangGon (QĐ-058): như thu_lay_mau.cham nhưng không dựng cả bảng d / phần học / phần kiểm tra.
  LS (LichSu) chỉ cần 3 cột của phần học (bang.hep_hoc()); dòng kiểm tra đọc riêng từ các tệp ngày có khung ≥ mốc đầu.
  Mỗi mô hình dự báo trên đúng các cột nó đã học (feature_names_in_), nên dùng chung được cho mô hình bỏ bớt nhóm đặc
  trưng (ablation, QĐ-059). Lần chấm cuối (~12 tuần) cũng đi đường này.
"""
import numpy as np
import pandas as pd

from chon_cau_hinh_cuoi import goc_bt
from dac_trung import NHAN, tra_bo_nho_dem
from du_bao_moi import LO_DU_BAO
from kiem_tuan_moi import moc
from moc_so_sanh import LichSu


def cham(bang, h, mh, goc, dau, cuoi, lich_su=None):
    """bang: BangGon; mh: {nhãn: mô hình}; goc: 'V0' / 'V2' / 'V3' (chon_cau_hinh_cuoi.goc_bt).
    Bộ ô chặt: khung ≥ max(đầu kiểm tra của bảng, dau), có r và nhãn, khung + h ≤ cuoi.
    Trả {yt, r, gio, ngay, ls, du: {nhãn: dự báo}, su_co, mua_db_1, khung} — 6 khóa đầu như thu_lay_mau.cham."""
    if lich_su is None:
        lich_su = LichSu(bang.hep_hoc())
        tra_bo_nho_dem()
    y = NHAN[h]
    tu = max(pd.Timestamp(bang.dau_kiem), pd.Timestamp(dau))
    b = bang.nhan(bang.dong_tu(tu), y)
    b = b[b['khung'] + pd.Timedelta(minutes=int(h)) <= pd.Timestamp(cuoi)]
    du = {k: np.empty(len(b)) for k in mh}
    for i in range(0, len(b), LO_DU_BAO):
        bi = b.iloc[i:i + LO_DU_BAO]
        Xb = bang.X(bi, int(h))
        g = goc_bt(goc, h, bi, Xb)
        for k, m in mh.items():
            du[k][i:i + len(bi)] = np.clip(g + m.predict(Xb[list(m.feature_names_in_)]), 0, 1)
        del Xb
    mo, _ = moc(bang, lich_su, b, h)
    kq = {'yt': b[y].to_numpy(), 'r': b['r'].to_numpy(), 'gio': b['khung'].dt.hour.to_numpy(),
          'ngay': b['khung'].dt.strftime('%Y-%m-%d').to_numpy(), 'ls': np.asarray(mo['lich_su'], np.float64), 'du': du,
          'su_co': b['su_co'].to_numpy(), 'mua_db_1': b['mua_db_1'].to_numpy(), 'khung': b['khung'].to_numpy()}
    del b, mo
    tra_bo_nho_dem()
    return kq

"""mo_hinh/truc_tiep.py (dự báo trực tiếp, tính tăng dần từng lượt chụp) phải ra ĐÚNG đặc trưng của bản dựng trọn dac_trung_kho.DacTrung
ở mọi khung 15 phút của một ngày. Dùng 1/12 số đoạn cho nhẹ. Bỏ qua khi máy không có du_lieu/kho."""
import os
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'mo_hinh'))
kho_mod = pytest.importorskip('kho')
if not os.path.exists(os.path.join(kho_mod.KHO, 'r5.npy')):
    pytest.skip('khong co du_lieu/kho', allow_module_level=True)

NGAY = '2026-12-03'


class KhoCon(kho_mod.Kho):
    """Kho chỉ gồm một phần số đoạn."""

    def __init__(self, cuoi, buoc=12):
        self._chon = slice(None)
        super().__init__(cuoi)
        chon = np.arange(0, self.N, buoc)
        self.tinh = self.tinh.iloc[chon].reset_index(drop=True)
        self.doan, self.N, self.R, self._chon = self.doan[chon], len(chon), self.R[:, chon], chon

    def doc(self, cot, lan=1):
        return np.asarray(super().doc(cot, lan)[:, self._chon])


@pytest.fixture(scope='module')
def hai_ban(tmp_path_factory):
    import thu_ho_so
    from dac_trung_kho import DacTrung
    from truc_tiep import Dem, TrucTiep, lich_ngay
    cu, thu_ho_so.KHO = thu_ho_so.KHO, str(tmp_path_factory.mktemp('kho'))      # bộ nhớ đệm phân vị của kho con không ghi vào kho thật
    try:
        kho = KhoCon(f'{NGAY} 23:45')
        dt = DacTrung(kho, kho.moc('2026-12-02 19:45') + 1, co_var=False)
    finally:
        thu_ho_so.KHO = cu
    truoc = KhoCon('2026-12-02 23:45')                              # bản trực tiếp không được thấy gì của ngày D
    tep = str(tmp_path_factory.mktemp('dem') / 'dem.npz')
    Dem.dung(truoc, NGAY, dt.thong_ke(), tep)
    return kho, dt, TrucTiep(Dem.doc(tep), lich_ngay(NGAY)), kho.doc('r5', 3)[-3 * 96:]


def test_dac_trung_trung_ban_dung_tron(hai_ban):
    kho, dt, tt, r5 = hai_ban
    f0, n = kho.T - 96, np.arange(kho.N)
    bo = ('var', 'chung_1h', 'chung_ngay', 'mua_db_0', 'mua_db_1', 'kn_mua_db_1', 'su_co', 'tre_su_co_s', 'ty_le_dong', 'kmh',
          'r_thuong', 'r_ha')
    so_o = 0
    for i in range(3 * 96):
        tt.them(pd.Timestamp(NGAY) + pd.Timedelta(minutes=5 * i), r5[i])
        if i % 3 != 2 or (i // 3) % 5:                              # so mỗi 5 khung một lần cho nhanh
            continue
        o = i // 3
        c = tt.chung()
        for h in (15, 30, 60):
            X, ten = dt.X(np.full(kho.N, f0 + o), n, h, bo)
            Y, goc = tt.X(h, ten, c)
            if o + h // 15 >= 96:                                   # giờ đích sang ngày sau: hồ sơ cố ý khác, chỉ so phần còn lại
                giu = [j for j, t in enumerate(ten) if not (t.endswith('_dich') and not t.startswith('e_')) and t not in
                       ('q50_tru_r', 'q50_doi', 'p1_doi', 'hq_tb', 'hq_tv')]
                X, Y = X[:, giu], Y[:, giu]
                ten = [ten[j] for j in giu]
            else:
                assert np.nanmax(np.abs(goc - dt.goc(np.full(kho.N, f0 + o), n, h))) < 1e-3
            for j, t in enumerate(ten):
                a, b = X[:, j], Y[:, j]
                assert (np.isnan(a) == np.isnan(b)).all(), (t, o, h, int((np.isnan(a) != np.isnan(b)).sum()))
                sai = 0. if np.isnan(a).all() else float(np.nanmax(np.abs(a - b)))
                assert sai < 2.5e-3, (t, o, h, sai, int(np.nanargmax(np.abs(a - b))), int((np.abs(a - b) > 2.5e-3).sum()))
                so_o += len(a)
    assert so_o > 1_000_000


def test_luot_chup_lui_hoac_trung_thi_bao_loi(hai_ban):
    tt = hai_ban[2]
    with pytest.raises(ValueError):
        tt.them(pd.Timestamp(NGAY) + pd.Timedelta(minutes=5), np.zeros(tt.N))


def test_duong_trong_han_thang_du_bao_so(hai_ban, tmp_path):
    """<tầm>_trong.json nói P > 0,5 thì dự báo đúng 1, còn lại giữ dự báo số; không có tệp thì như cũ."""
    xgb = pytest.importorskip('xgboost')
    from truc_tiep import Tui
    tt = hai_ban[2]
    if tt.luot < 2:
        tt.them(pd.Timestamp(NGAY) + pd.Timedelta(minutes=10), np.full(tt.N, .5))
    ten = ['dai', 'q50_dich']                                      # chia theo độ dài đoạn: lúc nào trong ngày cũng có đủ hai phía
    X = tt.X(15, ten)[0]
    hoc = lambda y, **k: xgb.train({'max_depth': 3, 'nthread': 2, **k}, xgb.DMatrix(X, y, feature_names=ten), 20)
    hoc(np.zeros(tt.N)).save_model(tmp_path / '15.json')
    phan = hoc((X[:, 0] > np.median(X[:, 0])).astype(float), objective='binary:logistic')
    trong = phan.inplace_predict(X, validate_features=False) > .5
    cu, tt.mh = tt.mh, {15: Tui(str(tmp_path), 15)}
    try:
        so = tt.du_bao()[15]
        phan.save_model(tmp_path / '15_trong.json')
        tt.mh = {15: Tui(str(tmp_path), 15)}
        co = tt.du_bao()[15]
    finally:
        tt.mh = cu
    song = ~np.isnan(so)
    assert (np.isnan(co) == np.isnan(so)).all()
    assert (song & trong).sum() > 50 and (song & ~trong).sum() > 50
    assert (co[song & trong] == 1).all() and (so[song & trong] < 1).any()
    assert (co[song & ~trong] == so[song & ~trong]).all()

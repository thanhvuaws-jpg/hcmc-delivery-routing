"""
A* biên dịch (dinh_tuyen/a_sao.py, QĐ-074) phải ra ĐÚNG như vòng lặp Python: cùng cạnh, cùng chi phí, cùng giây, cùng số trạng
thái đã xét — trên đồ thị thật, cho 3 phương án, có / không có số đo hiện tại, có dự báo theo khe, mưa ngập, đường đóng, xe đang
chạy (di_tu) và tuyến thay thế. Máy không có numba thì bỏ qua.
Đặt A_SAO_SO_CAP để thử nhiều cặp hơn (mặc định 12).
"""
import datetime as dt
import os
import sys

import numpy as np
import pytest

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(GOC, 'dinh_tuyen'))
pytest.importorskip('numba')
HO_SO = os.path.join(GOC, 'du_lieu', 'bac', 'ho_so_api.npz')
if not os.path.exists(HO_SO):
    pytest.skip('khong co ho_so_api.npz', allow_module_level=True)
SO_CAP = int(os.environ.get('A_SAO_SO_CAP', 12))


@pytest.fixture(scope='module')
def d():
    from ba_phuong_an import DinhTuyen
    return DinhTuyen.nap(tep_ho_so=HO_SO)


def cap_diem(d, so, hat):
    rng = np.random.default_rng(hat)
    t = d.bd._toa_do
    return [(tuple(t[i]), tuple(t[j])) for i, j in rng.integers(0, len(t), (so, 2))]


def hai_ban(d, goi):
    """Chạy cùng một việc bằng bản biên dịch rồi bản Python."""
    nhanh = d.nhanh
    assert nhanh is not None
    a = goi()
    try:
        d.nhanh, d._cache = None, {}
        b = goi()
    finally:
        d.nhanh, d._cache = nhanh, {}
    return a, b


def giong(a, b):
    assert (a is None) == (b is None)
    if a is None:
        return
    for k in ('canh', 'nut', 'chi_phi', 'tg_du_kien_s', 'phut', 'dai_m', 'so_nut_da_xet', 'so_re_trai_lon', 'so_canh_ket',
              'so_canh_ngap', 'lech_diem_di_m', 'lech_diem_den_m'):
        assert a[k] == b[k], k


@pytest.mark.parametrize('gio,mua', [(3, 0.0), (8, 0.0), (17, 8.0)])
def test_ba_phuong_an(d, gio, mua):
    luc = dt.datetime(2026, 12, 8, gio, 40)
    for di, den in cap_diem(d, SO_CAP, gio):
        a, b = hai_ban(d, lambda: d.tim(di, den, luc, mua_mm=mua))
        for ten in ('ngan_nhat', 'nhanh_nhat', 'toi_uu'):
            giong(a[ten], b[ten])
        assert (a['toi_uu'] or {}).get('doi_sang_nhanh_nhat') == (b['toi_uu'] or {}).get('doi_sang_nhanh_nhat')


def test_du_bao_dong_duong_va_dang_chay(d):
    luc, n = dt.datetime(2026, 12, 8, 17, 30), len(d.dai)
    rng = np.random.default_rng(5)
    giu = d.mh.r_gio, d.mh.cam, d.mh.phan_dong, d.mh.r_hien_tai
    try:
        d.dat_tinh_trang(cam=rng.random(n) < 0.002, phan_dong=(rng.random(n) < 0.01) * 0.5)
        d.dat_du_bao(rng.uniform(0.15, 1.0, (4, n)), [900, 1800, 3600])
        for di, den in cap_diem(d, SO_CAP // 2, 77):
            a, b = hai_ban(d, lambda: d.tim(di, den, luc))
            giong(a['toi_uu'], b['toi_uu'])
            giong(a['nhanh_nhat'], b['nhanh_nhat'])
            if a['toi_uu'] and len(a['toi_uu']['nut']) > 20:
                dt_ = tuple(a['toi_uu']['nut'][9:11])           # xe vừa đi hết cạnh thứ 10, tính lại từ đó
                x, y = hai_ban(d, lambda: d.tim(None, den, luc, di_tu=dt_, phuong_an=('toi_uu',)))
                giong(x['toi_uu'], y['toi_uu'])
    finally:
        d.mh.r_gio, d.mh.cam, d.mh.phan_dong, d.mh.r_hien_tai = giu
        d._cam_list, d.r_khe, d.moc_khe, d._cache, d._alt_bang = d.mh.cam.tolist(), None, None, {}, {}


def test_tuyen_thay_the(d):
    luc = dt.datetime(2026, 12, 8, 7, 45)
    for di, den in cap_diem(d, SO_CAP // 3, 9):
        a, b = hai_ban(d, lambda: d.tuyen_thay_the(di, den, luc))
        assert len(a) == len(b)
        for x, y in zip(a, b):
            giong(x, y)
            assert x['gian'] == y['gian'] and x['trung'] == y['trung']

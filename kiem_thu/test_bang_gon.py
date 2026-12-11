"""BangGon (mo_hinh/dac_trung.py, QĐ-057) phải ra GIỐNG HỆT BangHoc: cùng khung, R, hồ sơ, tình trạng chung, đặc trưng,
và cùng các dòng học / X khi lấy mẫu như thu_lay_mau.hoc_mot (QĐ-056). Chạy trên 4 tệp ngày thật đầu tiên (chép ra thư
mục tạm); không có dữ liệu thì bỏ qua."""
import glob
import os
import shutil
import sys

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'mo_hinh'))

import dac_trung  # noqa: E402

TEP = sorted(glob.glob(os.path.join(dac_trung.VANG, '*.parquet')))[:4]
HET_HOC, CUOI = '2026-10-31 19:45', '2026-11-01 12:00'


@pytest.fixture(scope='module')
def hai_bang(tmp_path_factory):
    if len(TEP) < 4:
        pytest.skip('chua co du lieu tang vang')
    thu_muc = tmp_path_factory.mktemp('vang')
    for t in TEP:
        shutil.copy(t, thu_muc)
    cu_vang = dac_trung.VANG
    dac_trung.VANG = str(thu_muc)
    try:
        cu = dac_trung.BangHoc(het_hoc=HET_HOC, cuoi=CUOI, ho_so_thu=True)
        moi = dac_trung.BangGon(het_hoc=HET_HOC, cuoi=CUOI, ho_so_thu=True)
    finally:
        dac_trung.VANG = cu_vang
    return cu, moi


def test_cung_khung_ho_so_dac_trung(hai_bang):
    cu, moi = hai_bang
    assert np.array_equal(cu.khung, moi.khung)
    assert (cu.cat, cu.het_hoc, cu.dau_kiem, cu.dau_hoc) == (moi.cat, moi.het_hoc, moi.dau_kiem, moi.dau_hoc)
    assert cu.dac_trung == moi.dac_trung and cu.bo_vi_trong == moi.bo_vi_trong
    assert cu.bo_vi_trong, 'can it nhat 1 cot bi bo (r_tuan_truoc nhung ngay dau) de thu nhanh do'
    for ten in ('R', 'H', 'H7', 'chung'):
        assert np.array_equal(getattr(cu, ten), getattr(moi, ten), equal_nan=True), ten
    assert cu.so_o_chung_co == moi.so_o_chung_co


@pytest.mark.parametrize('ty_le', [1.0, 0.5, 0.3])
@pytest.mark.parametrize('h', ['15', '30', '60'])
def test_cung_dong_hoc_va_X(hai_bang, h, ty_le):
    cu, moi = hai_bang
    y = dac_trung.NHAN[h]
    a = cu.nhan(cu.hoc, y)
    chon = np.sort(np.random.default_rng(42).permutation(len(a))[:int(round(ty_le * len(a)))])
    b, n = moi.hoc_mau(y, ty_le, 42)
    assert n == len(a) and len(b) == len(chon)
    a = a.iloc[chon]
    pd.testing.assert_frame_equal(a.reset_index(drop=True), b, check_exact=True)
    pd.testing.assert_frame_equal(cu.X(a, int(h)).reset_index(drop=True), moi.X(b, int(h)), check_exact=True)


def test_dong_ngoai_phan_hoc_khong_lot_vao(hai_bang):
    _, moi = hai_bang
    b, _ = moi.hoc_mau('y_60', 1.0)
    assert b['khung'].max() <= pd.Timestamp(HET_HOC)
    assert b['r'].notna().all() and b['y_60'].notna().all()


# QĐ-058: phần chấm trên bảng gọn — LS, dòng kiểm tra, mốc so sánh phải trùng BangHoc.
DAU_KIEM = '2026-11-01 00:00'


def test_lich_su_tu_ba_cot_giong_het(hai_bang):
    from moc_so_sanh import LichSu
    cu, moi = hai_bang
    l1, l2 = LichSu(cu.hoc), LichSu(moi.hep_hoc())
    for ten in ('m1', 'm2', 'm3'):
        pd.testing.assert_series_equal(getattr(l1, ten), getattr(l2, ten), check_exact=True)


def test_dong_kiem_tra_va_moc_giong_het(hai_bang):
    from moc_so_sanh import LichSu
    from kiem_tuan_moi import moc
    cu, moi = hai_bang
    tu = max(pd.Timestamp(cu.dau_kiem), pd.Timestamp(DAU_KIEM))
    b_cu = cu.kiem[cu.kiem['khung'] >= tu]
    b_moi = moi.dong_tu(tu)
    pd.testing.assert_frame_equal(b_cu.reset_index(drop=True), b_moi, check_exact=True)
    for h, y in dac_trung.NHAN.items():
        m_cu, d_cu = moc(cu, LichSu(cu.hoc), cu.nhan(b_cu, y), h)
        m_moi, d_moi = moc(moi, LichSu(moi.hep_hoc()), moi.nhan(b_moi, y), h)
        assert d_cu == d_moi
        for k in m_cu:
            assert np.array_equal(np.asarray(m_cu[k]), np.asarray(m_moi[k]), equal_nan=True), (h, k)

"""Phát hiện lượt chụp nguồn trả "đường trống" cả thành phố (xu_ly/loi_nguon.py)."""
import numpy as np
import pandas as pd

import loi_nguon as ln


def bang(khung, muc, phu=100):
    return pd.DataFrame({'khung': pd.to_datetime(khung), 'muc': np.array(muc, dtype=np.uint8), 'phu': phu})


def test_luot_nghi_loi_chi_ban_ngay_va_vuot_nguong():
    # 07:00: 9/10 ô đường trống (90% ≥ 85%) -> nghi; 08:00: 8/10 -> không; 06:55: 10/10 nhưng ngoài giờ ban ngày
    k = ['2026-11-21 07:00'] * 10 + ['2026-11-21 08:00'] * 10 + ['2026-11-21 06:55'] * 10
    muc = [100] * 9 + [50] + [98] * 8 + [40, 60] + [100] * 10
    ra = ln.luot_nghi_loi(bang(k, muc))
    assert list(ra.index) == [pd.Timestamp('2026-11-21 07:00')]
    assert abs(ra.iloc[0] - 0.9) < 1e-9


def test_o_dong_het_khong_tinh():
    # ô đóng hết (phu = 0) mang mức 0, không được kéo tỉ lệ xuống
    s = pd.concat([bang(['2026-11-21 09:00'] * 9, [100] * 9), bang(['2026-11-21 09:00'] * 5, [0] * 5, phu=0)])
    assert len(ln.luot_nghi_loi(s)) == 1


def test_cong_tac_mac_dinh_tat(monkeypatch):
    monkeypatch.delenv('BO_LOI_NGUON', raising=False)
    assert ln.bat_bo_loi() is False
    for gt, mong in (('1', True), ('true', True), ('co', True), ('0', False), ('', False), ('khong', False)):
        monkeypatch.setenv('BO_LOI_NGUON', gt)
        assert ln.bat_bo_loi() is mong, gt


def test_khung_15_nam_tron():
    # 06:00 (06:00/05/10) chưa vào khoảng; 06:15 trọn; 22:30 (22:30/35/40) trọn; 22:45 (22:45/50/55) có 22:55 ngoài khoảng
    k = ['2026-10-31 06:00', '2026-10-31 06:15', '2026-10-31 22:30', '2026-10-31 22:45', '2026-11-01 06:15']
    assert ln.khung_15_nam_tron(k).tolist() == [False, True, True, False, False]


def test_trong_khoang_da_biet_hai_dau():
    k = ['2026-10-31 06:10', '2026-10-31 06:15', '2026-10-31 22:50', '2026-10-31 22:55', '2026-11-07 12:00']
    assert ln.trong_khoang_da_biet(k).tolist() == [False, True, True, False, False]

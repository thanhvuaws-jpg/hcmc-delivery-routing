"""Tầng nóng (he_thong/cap_nhat_nhanh.py): API thấy lần chụp tầng bạc chưa có, nhưng tầng bạc luôn được ưu tiên."""
import os

import numpy as np
import pandas as pd


def _bang(khung, muc):
    return pd.DataFrame({'khung': pd.to_datetime([khung] * 2), 'chi_so': np.array([1, 2], dtype=np.int32),
                         'muc': np.array([muc, muc], dtype=np.uint8), 'phu': np.array([100, 100], dtype=np.uint8),
                         'phu_dong': np.array([0, 0], dtype=np.uint8)})


def _dung(tmp_path):
    bac, nong = tmp_path / 'bac', tmp_path / 'nong'
    bac.mkdir()
    (nong / '2026-11-27').mkdir(parents=True)
    pd.concat([_bang('2026-11-27 16:05', 50), _bang('2026-11-27 16:10', 60)]).to_parquet(bac / '2026-11-27.parquet')
    _bang('2026-11-27 16:10', 99).to_parquet(nong / '2026-11-27' / '1610.parquet')     # trùng tầng bạc: phải bỏ
    _bang('2026-11-27 22:40', 70).to_parquet(nong / '2026-11-27' / '2240.parquet')
    (nong / '2026-11-28').mkdir()
    _bang('2026-11-28 00:05', 80).to_parquet(nong / '2026-11-28' / '0005.parquet')     # ngày mới chỉ có ở tầng nóng
    return str(bac), str(nong)


def test_ngay_va_khung_gop_hai_tang(tmp_path):
    from dich_vu import cac_khung_ngay, cac_ngay_co_du_lieu
    bac, nong = _dung(tmp_path)
    assert cac_ngay_co_du_lieu(bac, nong) == ['2026-11-27', '2026-11-28']
    k = cac_khung_ngay('2026-11-27', bac, nong)
    assert [str(pd.Timestamp(x))[11:16] for x in k] == ['16:05', '16:10', '22:40']
    assert [str(pd.Timestamp(x))[11:16] for x in cac_khung_ngay('2026-11-28', bac, nong)] == ['00:05']


def test_doc_lan_chup_uu_tien_tang_bac(tmp_path):
    from dich_vu import doc_lan_chup
    bac, nong = _dung(tmp_path)
    assert list(doc_lan_chup('2026-11-27', '2026-11-27 16:10', bac, nong)[1]) == [60, 60]     # bạc, không phải 99
    assert list(doc_lan_chup('2026-11-27', '2026-11-27 22:40', bac, nong)[1]) == [70, 70]     # chỉ có ở tầng nóng
    assert list(doc_lan_chup('2026-11-28', '2026-11-28 00:05', bac, nong)[1]) == [80, 80]

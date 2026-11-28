"""Cảnh báo dọc tuyến (QĐ-048): sự cố sửa / đóng đường và đoạn đóng một phần, đáp án tính tay."""
import numpy as np
import pandas as pd

N = 20                                          # số cạnh của "bản đồ" giả


def _so_do(phan_dong=None, do=None, r=None):
    pdg = np.zeros(N, dtype=np.float32)
    for c, v in (phan_dong or {}).items():
        pdg[c] = v
    do_mo = np.zeros(N, dtype=bool)
    r_do = np.full(N, np.nan, dtype=np.float32)
    for c, v in (r or {}).items():
        do_mo[c], r_do[c] = True, v
    for c in (do or []):
        do_mo[c] = True
    return pdg, do_mo, r_do


def _su(*hang):
    return pd.DataFrame(hang, columns=['ten_loai', 'mo_ta', 'tu', 'den', 'lan_dau', 'lan_cuoi', 'canh'])


def _sc(loai, canh, dau='2026-11-25 14:00', cuoi='2026-11-25 20:00', mo_ta='Roadworks'):
    return (loai, mo_ta, 'Ngô Bệ', None, pd.Timestamp(dau), pd.Timestamp(cuoi), np.array(canh, dtype=np.int64))


TUYEN = [3, 4, 5, 6, 7, 8]
DAI = [100.0, 50.0, 80.0, 20.0, 30.0, 200.0]
TEN = ['A', 'A', 'Ngô Bệ', 'Ngô Bệ', '', 'B']


def test_su_co_tren_tuyen_vi_tri_va_so_do():
    from dich_vu import canh_bao_tuyen
    # sự cố sửa đường ở cạnh 5, 6 (và 15 ngoài tuyến); cạnh 5 có số đo r = 0,40, cạnh 6 chưa đo
    ra = canh_bao_tuyen(TUYEN, DAI, TEN, _su(_sc('cong_trinh', [15, 5, 6])), *_so_do(r={5: 0.40}))
    assert len(ra) == 1
    x = ra[0]
    assert (x['loai'], x['i_dau'], x['i_cuoi'], x['canh_dau'], x['canh_cuoi']) == ('sua_duong', 2, 3, 5, 6)
    assert (x['cach_m'], x['dai_m'], x['ten']) == (150, 100, 'Ngô Bệ')
    assert x['so_do'] == {'co_so_do': True, 'r': 40, 'phan_dong': 0}
    assert x['mo_ta'] == 'Roadworks' and x['tu'] == 'Ngô Bệ' and x['den'] is None and x['tu_luc'] == '2026-11-25 14:00:00'


def test_mot_su_co_cat_tuyen_hai_cho_thanh_hai_canh_bao():
    from dich_vu import canh_bao_tuyen
    ra = canh_bao_tuyen(TUYEN, DAI, TEN, _su(_sc('dong_duong', [3, 7, 8], mo_ta='Closed')), *_so_do())
    assert [(x['loai'], x['i_dau'], x['i_cuoi'], x['cach_m'], x['dai_m']) for x in ra] == \
        [('dong_duong', 0, 0, 0, 100), ('dong_duong', 4, 5, 250, 230)]
    assert ra[0]['so_do'] == {'co_so_do': False, 'r': None, 'phan_dong': 0}
    assert ra[1]['ten'] is None                                     # cạnh không tên -> None, không phải ''


def test_dong_mot_phan_va_dong_han_khong_lap_su_co():
    from dich_vu import canh_bao_tuyen
    # cạnh 4: đóng 30% còn mở; cạnh 6: đóng một phần nhưng đã nằm trong sự cố; cạnh 8: đóng hết (không có phần mở)
    so_do = _so_do(phan_dong={4: 0.30, 6: 0.50, 8: 1.0}, r={4: 0.80, 6: 0.20})
    ra = canh_bao_tuyen(TUYEN, DAI, TEN, _su(_sc('cong_trinh', [6])), *so_do)
    assert [(x['loai'], x['i_dau'], x['i_cuoi']) for x in ra] == \
        [('dong_mot_phan', 1, 1), ('sua_duong', 3, 3), ('dong_han', 5, 5)]
    assert ra[0]['so_do'] == {'co_so_do': True, 'r': 80, 'phan_dong': 30}
    assert ra[1]['so_do']['phan_dong'] == 50
    assert ra[2]['so_do'] == {'co_so_do': False, 'r': None, 'phan_dong': 100}


def test_khong_co_gi_thi_rong():
    from dich_vu import canh_bao_tuyen
    assert canh_bao_tuyen(TUYEN, DAI, TEN, _su(), *_so_do(r={3: 0.9})) == []


def test_su_co_con_theo_lan_chup_va_tang_nong():
    from dich_vu import su_co_con
    su = _su(_sc('cong_trinh', [1], '2026-11-25 14:00', '2026-11-25 16:00'),
             _sc('dong_duong', [2], '2026-11-25 15:00', '2026-11-25 18:00'))
    assert su_co_con(su, '2026-11-25 13:55').empty                          # chưa bắt đầu
    assert su_co_con(su, '2026-11-25 15:30')['ten_loai'].tolist() == ['cong_trinh', 'dong_duong']
    assert su_co_con(su, '2026-11-25 17:00')['ten_loai'].tolist() == ['dong_duong']   # sửa đường đã hết lúc 16:00
    # lần chụp tầng nóng mới hơn cả bảng (bảng tới 18:00): sự cố còn thấy ở lần cuối của bảng coi như vẫn còn
    assert su_co_con(su, '2026-11-25 18:20')['ten_loai'].tolist() == ['dong_duong']
    assert su_co_con(_su(), '2026-11-25 15:00').empty

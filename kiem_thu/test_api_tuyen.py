"""
API tìm đường sau khi tăng tốc (QĐ-076): nút gần nhất bằng cây k-d = quét hết; thực tế đọc từ bộ nhớ = đọc parquet; đường đóng bít mọi
lối thì vẫn trả tuyến kèm cờ `qua_duong_dong`; dự báo trực tiếp (QĐ-073) được dùng trước dự báo ngoài mẫu cũ.
"""
import math
import os
import sys

import numpy as np
import pandas as pd
import pytest

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(GOC, 'he_thong', 'api'))
if not os.path.exists(os.path.join(GOC, 'du_lieu', 'bac', 'ho_so_api.npz')):
    pytest.skip('khong co ho_so_api.npz', allow_module_level=True)
PHUONG_AN = ('ngan_nhat', 'nhanh_nhat', 'toi_uu')
A, B = (10.7769, 106.7009), (10.8000, 106.6600)


@pytest.fixture(scope='module')
def dv():
    from dich_vu import DichVu
    return DichVu()


def test_nut_gan_nhat_bang_quet_het(dv):
    bd = dv.d.bd
    rng = np.random.default_rng(1)
    for vi, kinh in zip(rng.uniform(10.72, 10.84, 200), rng.uniform(106.60, 106.75, 200)):
        dy = (bd._toa_do[:, 0] - vi) * 111_320
        dx = (bd._toa_do[:, 1] - kinh) * 111_320 * math.cos(math.radians(vi))
        i = int(np.argmin(dx * dx + dy * dy))
        assert bd.nut_gan_nhat(vi, kinh) == (int(bd._nut[i]), float(math.hypot(dx[i], dy[i])))


def test_thuc_te_tu_bo_nho_bang_doc_parquet(dv):
    luc = pd.Timestamp('2026-12-05 08:00')
    canh = np.unique(np.concatenate([x['canh'] for k, x in dv.d.tim(A, B, luc).items() if k in PHUONG_AN and x])).astype(np.int64)
    k, R, D, P, v = dv._bang_thuc_te(luc, canh)
    k2, R2, D2, P2, v2 = dv._bang_it_luot([pd.Timestamp(x) for x in k], canh)
    assert len(k) > 20 and v == v2 and np.array_equal(k, k2)
    assert np.array_equal(R, R2, equal_nan=True) and np.array_equal(D, D2) and np.array_equal(P, P2)


def test_duong_dong_bit_het_loi_van_co_tuyen(dv):
    kh = dv.lan_chup_gan('2026-12-05 08:00')
    dv._biet_luc(kh)
    nut = dv.d.bd.nut_gan_nhat(*A)[0]
    cam = dv.d.mh.cam.copy()
    cam[[i for i, (u, _) in enumerate(dv.d._dau_cuoi) if u == nut]] = True         # đóng hết lối ra của điểm đi
    dv.d.dat_tinh_trang(None, cam, None)
    k = dv.tuyen(A, B, kh)
    assert k['qua_duong_dong'] and all(k['phuong_an'].values())
    assert 'qua_duong_dong' not in dv.tuyen(A, B, kh)                                # lần sau về lại tình trạng thật


def test_du_bao_truc_tiep_duoc_dung_truoc(dv, tmp_path, monkeypatch):
    import dich_vu
    kh = dv.lan_chup_gan('2026-12-05 08:05')
    doan = np.array(sorted(dv.hinh_doan())[:4] + [10 ** 9])
    du = {h: np.array([h / 100, .5, np.nan, .256, .9], np.float16) for h in (15, 30, 60)}
    thu_muc = tmp_path / f'{kh:%Y-%m-%d}'
    thu_muc.mkdir()
    np.savez(thu_muc / f'{kh:%H%M}.npz', doan=doan, ma='thu', r=np.full(5, 50, np.float16), **{f'du_{h}': v * 100 for h, v in du.items()})
    monkeypatch.setattr(dich_vu, 'DU_BAO_SONG', str(tmp_path))
    k = dv.du_bao(kh, 30)
    assert k['mo_hinh'] == 'truc tiep thu' and k['doan'] == doan[[0, 1, 3]].tolist() and k['r'] == [30, 50, 26]
    assert k['khung_dich'] == str(kh + pd.Timedelta(minutes=20))                     # khung lăn bắt đầu ở kh − 10
    assert dv.du_bao(kh, 45)['r'][0] == 45


def test_giu_nhieu_trang_thai_khong_doi_ket_qua(dv):
    """Đổi qua lại giữa các lần chụp bằng trạng thái đã giữ = dựng lại từ đầu, kể cả khi đã đổi giờ xuất phát của bảng ALT."""
    luc = ['2026-12-05 08:00', '2026-12-04 17:30', '2026-12-03 23:30']
    dau = [dv.tuyen(A, B, x) for x in luc]
    assert set(dv._da_dung) == {pd.Timestamp(x) for x in luc}
    assert [dv.tuyen(A, B, x) for x in luc] == dau
    dv._da_dung.clear()
    dv.lan_chup_dang_biet = None
    assert [dv.tuyen(A, B, x) for x in luc] == dau


def test_km_ket_bang_dan_duong(dv):
    """km_ket của /tuyen = cộng các cạnh r_biet < 40 trong /dan-duong của chính tuyến đó."""
    kh = dv.lan_chup_gan('2026-12-04 17:30')
    for x in dv.tuyen(A, B, kh)['phuong_an'].values():
        d = dv.dan_duong(x['canh'], kh)
        assert x['km_ket'] == pytest.approx(sum(a for a, r in zip(d['dai'], d['r_biet']) if r < 40) / 1000, abs=.002)


def test_tuyen_dung_du_bao_truc_tiep(dv, tmp_path, monkeypatch):
    """Có tệp dự báo + bảng nét riêng thì giờ đến theo dự báo; dự báo tới SAU lần chụp thì trạng thái dựng lại; không có tệp thì như cũ."""
    import dich_vu
    kh = dv.lan_chup_gan('2026-12-05 08:00')
    monkeypatch.setattr(dich_vu, 'DU_BAO_SONG', str(tmp_path))
    monkeypatch.setattr(dich_vu, 'DU_BAO_CHO_TUYEN', True)
    truoc = dv.tuyen(A, B, kh)
    assert not truoc['tinh_du_bao']
    cd = dv._doan_cua
    canh = np.arange(dv.n)[cd >= 0]
    doan = np.unique(cd[canh])
    np.savez(tmp_path / 'net_canh_2026-12-03.npz', doan=doan, canh=canh, S=np.zeros((24, len(canh)), np.float16))
    (tmp_path / '2026-12-05').mkdir()
    np.savez(tmp_path / '2026-12-05' / '0800.npz', doan=doan, ma='thu', r=np.full(len(doan), np.nan, np.float16),
             **{f'du_{h}': np.full(len(doan), 12, np.float16) for h in (15, 30, 60)})
    sau = dv.tuyen(A, B, kh)
    assert sau['tinh_du_bao']
    p, q = truoc['phuong_an']['nhanh_nhat']['phut_goc'], sau['phuong_an']['nhanh_nhat']['phut_goc']
    assert q > 1.5 * p                                                              # dự báo 12% ở mọi đoạn: chậm hẳn
    d = dv.dan_duong(sau['phuong_an']['nhanh_nhat']['canh'], kh)
    assert sum(d['du_kien']) / 60 == pytest.approx(sau['phuong_an']['nhanh_nhat']['phut'], abs=.15)
    monkeypatch.setattr(dich_vu, 'DU_BAO_CHO_TUYEN', False)                          # tắt cờ: có tệp cũng không dùng
    assert dv.tuyen(A, B, kh) == truoc
    monkeypatch.setattr(dich_vu, 'DU_BAO_CHO_TUYEN', True)
    (tmp_path / '2026-12-05' / '0800.npz').unlink()
    assert dv.tuyen(A, B, kh) == truoc


def test_moi_ket_qua_xuat_duoc_json(dv):
    """Số numpy lọt vào kết quả thì API trả 500 (lỗi 23/12: /api/tinh-lai hỏng 24/24 lần mà không kiểm thử nào thấy)."""
    import json
    kh = '2026-12-05 08:00:00'
    k = dv.tuyen(A, B, kh)
    goi = [k, dv.tuyen_thay_the(A, B, kh), dv.tinh_trang(kh), dv.thoi_tiet(kh), dv.ngap()]
    da_doi = set()
    for p in PHUONG_AN:
        c = k['phuong_an'][p]['canh']
        goi.append(dv.dan_duong(c, kh))
        for i in (0, len(c) // 3, len(c) // 2):
            for luc in ('2026-12-05 08:05:00', '2026-12-05 17:30:00'):
                t = dv.tinh_lai(c[i], c[i + 1:], B, luc)
                da_doi.add(t['doi'])
                goi.append(t)
    assert da_doi == {True, False}                       # cả hai nhánh: giữ tuyến cũ và đổi sang tuyến mới
    for g in goi:
        json.dumps(g, allow_nan=False)

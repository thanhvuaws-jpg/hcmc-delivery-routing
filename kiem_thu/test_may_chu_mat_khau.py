"""Mật khẩu API (he_thong/api/may_chu.py, QĐ-036): dùng dịch vụ giả, không nạp bản đồ."""
import importlib
import sys

import pytest
from fastapi.testclient import TestClient

MK = 'mat-khau-thu-nghiem-123'
NGUON = 'https://web.vi-du.test'


class DichVuGia:
    def thong_tin(self):
        return {'ok': 1}


def nap(monkeypatch, mat_khau=MK, nguon=NGUON):
    if mat_khau is None:
        monkeypatch.delenv('API_MAT_KHAU', raising=False)
    else:
        monkeypatch.setenv('API_MAT_KHAU', mat_khau)
    monkeypatch.setenv('API_NGUON_WEB', nguon)
    sys.modules.pop('may_chu', None)
    mc = importlib.import_module('may_chu')
    mc.dv = DichVuGia()
    mc._sai.clear()
    return mc, TestClient(mc.app)                     # không dùng "with": không chạy vong_doi (không nạp DichVu thật)


@pytest.fixture(autouse=True)
def don_dep():
    yield
    sys.modules.pop('may_chu', None)


def test_thieu_hoac_sai_mat_khau_401(monkeypatch):
    _, c = nap(monkeypatch)
    assert c.get('/api/thong-tin').status_code == 401
    r = c.get('/api/thong-tin', headers={'Authorization': 'Bearer sai'})
    assert r.status_code == 401 and r.json()['can_mat_khau'] is True


def test_dung_mat_khau_hai_kieu_tieu_de(monkeypatch):
    _, c = nap(monkeypatch)
    assert c.get('/api/thong-tin', headers={'Authorization': f'Bearer {MK}'}).json() == {'ok': 1}
    assert c.get('/api/thong-tin', headers={'X-Mat-Khau': MK}).json() == {'ok': 1}


def test_trang_giao_dien_khong_can_mat_khau(monkeypatch):
    _, c = nap(monkeypatch)
    assert c.get('/').status_code == 200


def test_sai_qua_nhieu_lan_thi_429_ca_khi_dung(monkeypatch):
    mc, c = nap(monkeypatch)
    for _ in range(mc.SAI_TOI_DA):
        assert c.get('/api/thong-tin', headers={'X-Mat-Khau': 'sai'}).status_code == 401
    assert c.get('/api/thong-tin', headers={'X-Mat-Khau': 'sai'}).status_code == 429
    assert c.get('/api/thong-tin', headers={'X-Mat-Khau': MK}).status_code == 429
    # máy khác (sau Cloudflare) không bị chặn theo
    assert c.get('/api/thong-tin', headers={'X-Mat-Khau': MK, 'CF-Connecting-IP': '203.0.113.9'}).status_code == 200


def test_het_cua_so_thi_mo_lai(monkeypatch):
    mc, c = nap(monkeypatch)
    for _ in range(mc.SAI_TOI_DA):
        c.get('/api/thong-tin', headers={'X-Mat-Khau': 'sai'})
    may = next(iter(mc._sai))
    mc._sai[may] = type(mc._sai[may])(t - mc.CUA_SO_SAI_S - 1 for t in mc._sai[may])   # lùi các lần sai ra khỏi cửa sổ
    assert c.get('/api/thong-tin', headers={'X-Mat-Khau': MK}).status_code == 200


def test_tat_trang_tai_lieu_khi_co_mat_khau(monkeypatch):
    _, c = nap(monkeypatch)
    for duong in ('/docs', '/redoc', '/openapi.json'):
        assert c.get(duong).status_code == 404


def test_cors_chi_nguon_da_khai(monkeypatch):
    _, c = nap(monkeypatch)
    hoi = {'Access-Control-Request-Method': 'POST', 'Access-Control-Request-Headers': 'authorization,content-type'}
    r = c.options('/api/tuyen', headers={'Origin': NGUON, **hoi})
    assert r.status_code == 200 and r.headers['access-control-allow-origin'] == NGUON
    r = c.options('/api/tuyen', headers={'Origin': 'https://la.vi-du.test', **hoi})
    assert 'access-control-allow-origin' not in r.headers
    # 401 vẫn mang tiêu đề CORS để trang web đọc được lỗi và hỏi mật khẩu
    r = c.get('/api/thong-tin', headers={'Origin': NGUON})
    assert r.status_code == 401 and r.headers['access-control-allow-origin'] == NGUON


def test_khong_dat_mat_khau_thi_nhu_cu(monkeypatch):
    _, c = nap(monkeypatch, mat_khau=None)
    assert c.get('/api/thong-tin').json() == {'ok': 1}


def test_khong_cho_nghe_ngoai_may_khi_chua_co_mat_khau(monkeypatch):
    mc, _ = nap(monkeypatch)
    assert mc.kiem_cau_hinh('127.0.0.1', '') is None
    assert 'API_MAT_KHAU' in mc.kiem_cau_hinh('0.0.0.0', '')
    assert 'ngan' in mc.kiem_cau_hinh('0.0.0.0', 'ngan')
    assert mc.kiem_cau_hinh('0.0.0.0', MK) is None

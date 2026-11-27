"""/api/hinh-doan gửi ETag; client đã có bản cùng ETag thì nhận 304 không thân (QĐ-047). Dịch vụ giả, không nạp bản đồ."""
import importlib
import sys

import pytest
from fastapi.testclient import TestClient


class DichVuGia:
    def __init__(self, hinh):
        self.hinh, self.so_lan = hinh, 0

    def hinh_doan(self):
        self.so_lan += 1
        return self.hinh

    def thong_tin(self):
        return {'moi_nhat': '2026-11-27 23:55'}


def nap(monkeypatch, hinh):
    monkeypatch.delenv('API_MAT_KHAU', raising=False)
    sys.modules.pop('may_chu', None)
    mc = importlib.import_module('may_chu')
    mc.dv = DichVuGia(hinh)
    return mc, TestClient(mc.app)


@pytest.fixture(autouse=True)
def don_dep():
    yield
    sys.modules.pop('may_chu', None)


HINH = {7: [[10.77, 106.69], [10.771, 106.7]], 9: [[10.8, 106.65], [10.801, 106.651]]}


def test_lan_dau_tra_than_va_etag(monkeypatch):
    _, c = nap(monkeypatch, HINH)
    r = c.get('/api/hinh-doan')
    assert r.status_code == 200 and r.json() == {'7': HINH[7], '9': HINH[9]}
    assert r.headers['etag'].startswith('"') and r.headers['cache-control'] == 'max-age=3600'


def test_trung_etag_tra_304_khong_than(monkeypatch):
    mc, c = nap(monkeypatch, HINH)
    the = c.get('/api/hinh-doan').headers['etag']
    for hoi in (the, 'W/' + the, f'"khac", {the}'):          # proxy nén có thể đổi thành ETag yếu; danh sách nhiều ETag
        r = c.get('/api/hinh-doan', headers={'If-None-Match': hoi})
        assert r.status_code == 304 and r.content == b'' and r.headers['etag'] == the
    assert mc.dv.so_lan == 1                                  # tuần tự hóa một lần, không dựng lại mỗi lượt hỏi


def test_khac_noi_dung_thi_khac_etag(monkeypatch):
    _, c = nap(monkeypatch, HINH)
    cu = c.get('/api/hinh-doan').headers['etag']
    _, c2 = nap(monkeypatch, {**HINH, 11: [[10.7, 106.6], [10.71, 106.61]]})     # dựng lại đồ thị = API khởi động lại
    r = c2.get('/api/hinh-doan', headers={'If-None-Match': cu})
    assert r.status_code == 200 and r.headers['etag'] != cu and len(r.json()) == 3


def test_api_khac_gan_no_store(monkeypatch):
    _, c = nap(monkeypatch, HINH)
    r = c.get('/api/thong-tin')                               # số theo lần chụp: app / trình duyệt không được ghi xuống máy
    assert r.status_code == 200 and r.headers['cache-control'] == 'no-store'
    assert c.get('/api/hinh-doan').headers['cache-control'] == 'max-age=3600'      # không bị middleware đè
    assert 'cache-control' not in c.get('/').headers          # trang giao diện giữ như cũ


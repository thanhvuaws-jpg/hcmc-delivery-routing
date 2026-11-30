"""Trợ lý luật (QĐ-049): ngoặc kép trong văn bản sửa đổi, tìm theo mã biển, ghép đoạn sửa đổi / trừ điểm vào ngữ cảnh,
đường /api/hoi-luat. Phần cần dữ liệu thật (du_lieu/luat/doan.parquet, không lên git) tự bỏ qua khi chưa có."""
import importlib
import os
import sys

import pytest

GOC = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(GOC, 'he_thong', 'tro_ly_luat'))
CO_DU_LIEU = os.path.exists(os.path.join(GOC, 'du_lieu', 'luat', 'doan.parquet'))
can_du_lieu = pytest.mark.skipif(not CO_DU_LIEU, reason='chưa có du_lieu/luat/doan.parquet')

SUA = """<html><body>
<p class="prov-article">Điều 1. Sửa đổi, bổ sung một số điều của Bộ luật Hình sự</p>
<p class="prov-clause">77. Sửa đổi, bổ sung Điều 265 như sau:</p>
<p class="prov-content">"Điều 265. Tội tổ chức đua xe trái phép</p>
<p class="prov-content">1. Người nào tổ chức trái phép việc đua xe, thì bị phạt tiền</p>
<p class="prov-content">2. Phạm tội thuộc một trong các trường hợp sau đây:</p>
<p class="prov-content">a) Tổ chức cá cược.".</p>
<p class="prov-clause">78. Sửa đổi, bổ sung Điều 266 như sau:</p>
<p class="prov-content">“Điều 266. Tội đua xe trái phép</p>
<p class="prov-content">1. Người nào đua trái phép xe ô tô”;</p>
<p class="prov-item">79. Bổ sung khoản 3 vào sau khoản 2 Điều 267 như sau:</p>
<p class="prov-content">“3. Nội dung khoản mới.”.</p>
</body></html>"""


def test_ngoac_kep_la_noi_dung_khong_mo_khoan_moi():
    from chia_luat import cac_dong, cay
    d = cay(cac_dong(SUA))[0]
    # khoản 1, 2 trong ngoặc là của Điều 265 mới, không phải khoản của Điều 1; '79.' gắn nhầm lớp prov-item vẫn là khoản
    assert [k['so'] for k in d['khoan']] == ['77', '78', '79']
    k77 = d['khoan'][0]
    assert [c for _, c in k77['dong']][1].startswith('1. Người nào')
    assert k77['diem'] == []                                       # 'a)' trong ngoặc không thành điểm của khoản 77


@can_du_lieu
def test_tim_theo_ma_bien():
    from tim_kiem import BoTim
    top = BoTim.nap().tim('Biển DP.135 có ý nghĩa gì?', k=3)
    assert 'DP.135' in top[0][1]['noi_dung']


@pytest.fixture(scope='module')
def tro_ly():
    from tra_loi import TroLy
    return TroLy()


@can_du_lieu
def test_tim_trung_doan_sua_thi_keo_doan_goc(tro_ly):
    doan = tro_ly.ngu_canh('Dán decal làm camera khó đọc biển số xe máy thì bị phạt thế nào?')
    sua = next(d for d in doan if d['trich_dan'].startswith('Điều 4 Nghị định số 238/2026'))
    goc = next(d for d in doan if d['so'] == sua['sua_cho'])
    assert goc['trich_dan'] == 'Khoản 3 Điều 14 Nghị định số 168/2024/NĐ-CP' and goc['bi_sua']
    assert 'Phạt tiền từ' in goc['noi_dung']                      # mức phạt nằm ở câu dẫn của đoạn gốc


@can_du_lieu
def test_khoan_phat_keo_khoan_tru_diem(tro_ly):
    doan = tro_ly.ngu_canh('Chạy xe máy vượt đèn đỏ bị phạt bao nhiêu, có bị trừ điểm không?')
    ten = [d['trich_dan'] for d in doan]
    assert 'Khoản 7 Điều 7 Nghị định số 168/2024/NĐ-CP' in ten
    assert 'Khoản 13 Điều 7 Nghị định số 168/2024/NĐ-CP' in ten     # khoản 13: trừ 04 điểm cho hành vi ở khoản 7


@can_du_lieu
def test_dinh_dang_ngu_canh_co_thuoc_tinh_sua(tro_ly):
    doan = tro_ly.ngu_canh('Dán decal làm camera khó đọc biển số xe máy thì bị phạt thế nào?')
    chu = tro_ly.dinh_dang(doan)
    assert 'sua_cho="' in chu and 'bi_sua="' in chu and chu.count('<doan ') == len(doan)


@can_du_lieu
def test_api_hoi_luat(monkeypatch):
    from fastapi.testclient import TestClient
    monkeypatch.delenv('API_MAT_KHAU', raising=False)
    sys.modules.pop('may_chu', None)
    mc = importlib.import_module('may_chu')
    try:
        c = TestClient(mc.app)                                     # không vào lifespan: không nạp bản đồ
        r = c.post('/api/hoi-luat', json={'cau': 'vượt đèn đỏ phạt bao nhiêu'})
        assert r.status_code == 200
        j = r.json()
        assert j['che_do'] == 'trich' and j['dan'] and 'Phạt tiền' in j['tra_loi']
        assert r.headers['cache-control'] == 'no-store'
        assert c.post('/api/hoi-luat', json={'cau': 'x' * 301}).status_code == 422
    finally:
        sys.modules.pop('may_chu', None)

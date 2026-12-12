"""Tài khoản Basic / Pro (he_thong/api/tai_khoan.py, QĐ-068) và chế độ "ai" của /api/hoi-luat.
CSDL trong bộ nhớ, đồng hồ giả, trợ lý giả — không gọi mô hình, không nạp bản đồ. Số điện thoại trong test là số bịa."""
import importlib
import sys
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from tai_khoan import GIO_VN, KhoTaiKhoan, LoiTaiKhoan, che_sdt, chuan_hoa_sdt

SO = '0900 000 001'
SO_2 = '0900000002'
MK = 'mat-khau-thu-1'


class DongHo:
    def __init__(self):
        self.t = datetime(2026, 12, 12, 10, 0, tzinfo=GIO_VN).timestamp()

    def __call__(self):
        return self.t

    def tua(self, giay):
        self.t += giay


@pytest.fixture
def kho():
    return KhoTaiKhoan(':memory:', demo=True, dong_ho=DongHo())


def tao_tk(kho, so=SO, mk=MK):
    ma = kho.gui_ma(so)['ma_demo']
    return kho.dang_ky(so, ma, mk)['token']


def test_chuan_hoa_sdt():
    for s in ('0912345678', '0912 345 678', '+84912345678', '84912345678', '+84 912-345-678'):
        assert chuan_hoa_sdt(s) == '+84912345678'
    for s in ('', '012345', '0212345678', '091234567', '09123456789', 'abc'):
        with pytest.raises(LoiTaiKhoan):
            chuan_hoa_sdt(s)
    assert che_sdt('+84912345678') == '09•• ••• 678'


def test_mot_so_mot_tai_khoan(kho):
    tao_tk(kho)
    with pytest.raises(LoiTaiKhoan) as e:
        kho.gui_ma('+84900000001')                       # cùng số, viết khác
    assert e.value.ma_http == 409


def test_otp_sai_het_han_gui_lai(kho):
    r = kho.gui_ma(SO)
    assert r['sdt_che'] == '09•• ••• 001' and len(r['ma_demo']) == 6
    with pytest.raises(LoiTaiKhoan) as e:
        kho.gui_ma(SO)                                   # gửi lại trong 60 giây
    assert e.value.ma_http == 429
    sai = '000000' if r['ma_demo'] != '000000' else '111111'
    for _ in range(4):
        with pytest.raises(LoiTaiKhoan, match='chưa đúng'):
            kho.dang_ky(SO, sai, MK)
    with pytest.raises(LoiTaiKhoan, match='hủy'):
        kho.dang_ky(SO, sai, MK)                         # lần sai thứ 5: hủy mã
    with pytest.raises(LoiTaiKhoan, match='Chưa gửi mã'):
        kho.dang_ky(SO, r['ma_demo'], MK)                # mã đúng cũng hết dùng được
    kho.dong_ho.tua(61)
    r2 = kho.gui_ma(SO)
    kho.dong_ho.tua(301)
    with pytest.raises(LoiTaiKhoan, match='hết hạn'):
        kho.dang_ky(SO, r2['ma_demo'], MK)


def test_mat_khau_ngan_va_dang_nhap(kho):
    ma = kho.gui_ma(SO)['ma_demo']
    with pytest.raises(LoiTaiKhoan, match='8'):
        kho.dang_ky(SO, ma, 'ngan')
    kho.dang_ky(SO, ma, MK)                              # mật khẩu ngắn bị chặn TRƯỚC khi dùng mã: mã vẫn còn
    assert kho.dang_nhap(SO, MK)['tai_khoan']['goi'] == 'basic'
    with pytest.raises(LoiTaiKhoan) as e:
        kho.dang_nhap(SO, 'sai-mat-khau')
    assert e.value.ma_http == 401
    with pytest.raises(LoiTaiKhoan) as e:
        kho.dang_nhap(SO_2, MK)                          # số chưa có tài khoản: cùng một câu báo
    assert str(e.value) == 'Số điện thoại hoặc mật khẩu chưa đúng'


def test_chan_doan_mat_khau(kho):
    tao_tk(kho)
    for _ in range(8):
        with pytest.raises(LoiTaiKhoan):
            kho.dang_nhap(SO, 'sai-mat-khau', may='1.2.3.4')
    with pytest.raises(LoiTaiKhoan) as e:
        kho.dang_nhap(SO, MK, may='5.6.7.8')             # đúng mật khẩu vẫn bị chặn theo số
    assert e.value.ma_http == 429
    kho.dong_ho.tua(901)
    assert kho.dang_nhap(SO, MK)['token']


def test_token_chi_luu_bam_va_dang_xuat(kho):
    token = tao_tk(kho)
    hang = kho._db.execute('SELECT token_bam FROM phien').fetchall()
    assert all(token.encode() not in bytes(h[0]) for h in hang)
    assert kho.thong_tin(token)['sdt_che'] == '09•• ••• 001'
    kho.dang_xuat(token)
    with pytest.raises(LoiTaiKhoan) as e:
        kho.thong_tin(token)
    assert e.value.ma_http == 401


def test_dat_lai_mat_khau_thoat_phien_cu(kho):
    cu = tao_tk(kho)
    kho.dong_ho.tua(61)
    ma = kho.gui_ma(SO, 'dat_lai')['ma_demo']
    moi = kho.dat_lai_mk(SO, ma, 'mat-khau-moi-2')['token']
    with pytest.raises(LoiTaiKhoan):
        kho.thong_tin(cu)
    assert kho.thong_tin(moi)
    assert kho.dang_nhap(SO, 'mat-khau-moi-2')['token']


def test_luot_basic_5_moi_ngay(kho):
    tk_id = kho.tai_khoan_cua(tao_tk(kho))
    giu = [kho.giu_luot(tk_id) for _ in range(5)]
    assert all(g and g[0] == 'ngay' for g in giu)
    assert kho.giu_luot(tk_id) is None                   # hết 5 lượt ngày, Basic không có kho tháng
    kho.tra_luot(tk_id, giu[-1])                         # gọi hỏng -> trả lượt
    assert kho._thong_tin(tk_id)['luot']['ngay_con'] == 1
    kho.dong_ho.tua(14 * 3600)                           # qua 00:00 giờ Việt Nam
    assert kho._thong_tin(tk_id)['luot']['ngay_con'] == 5


def test_ma_kich_hoat_va_kho_pro(kho):
    token = tao_tk(kho)
    tk_id = kho.tai_khoan_cua(token)
    ma = kho.sinh_ma(1, 30)[0]
    assert ma.startswith('NEKET-')
    tt = kho.kich_hoat(token, ma.lower().replace('-', ' '))          # gõ thường, cách trống vẫn nhận
    assert tt['goi'] == 'pro' and tt['pro_den'] == '2027-01-10'
    assert tt['luot']['thang_con'] == 100
    with pytest.raises(LoiTaiKhoan, match='đã được dùng'):
        kho.kich_hoat(token, ma)                         # mã dùng một lần
    for _ in range(5):
        assert kho.giu_luot(tk_id)[0] == 'ngay'
    assert kho.giu_luot(tk_id)[0] == 'thang'             # hết lượt ngày thì dùng kho Pro
    assert kho._thong_tin(tk_id)['luot']['thang_con'] == 99
    tt = kho.kich_hoat(token, kho.sinh_ma(1, 30)[0])     # mã thứ hai: nối tiếp hạn cũ
    assert tt['pro_den'] == '2027-02-09'


def test_pro_het_han_ve_basic(kho):
    token = tao_tk(kho)
    kho.kich_hoat(token, kho.sinh_ma(1, 1)[0])
    assert kho.thong_tin(token)['goi'] == 'pro'
    kho.dong_ho.tua(2 * 86400)
    tt = kho.thong_tin(token)
    assert tt['goi'] == 'basic' and tt['luot']['thang_con'] == 0


# ───────────── /api/hoi-luat chế độ "ai" ─────────────

class TroLyGia:
    def __init__(self, loi=None, du_can_cu=True):
        self.loi, self.du_can_cu, self.goi_claude = loi, du_can_cu, 0

    def tra_loi(self, cau, che_do='trich'):
        doan = [{'so': 1, 'noi_dung': '7. Phạt tiền…\nc) Không chấp hành hiệu lệnh của đèn tín hiệu giao thông;',
                 'che_tai': [[2, '⟦kèm theo (điểm b khoản 13 Điều này): bị trừ điểm giấy phép lái xe 04 điểm⟧']]}]
        dan = [{'so': 1, 'trich_dan': 'Khoản 7 Điều 7 Nghị định số 168/2024/NĐ-CP', 'url': 'u', 'hieu_luc_tu': '2025-01-01',
                'bi_sua': False, 'sua_cho': None, 'ma_doan': 'x'}]
        if che_do == 'claude':
            self.goi_claude += 1
            if self.loi:
                raise self.loi
            return {'che_do': 'claude', 'tra_loi': 'Phạt 4.000.000–6.000.000 đồng [1].', 'luu_y': 'l',
                    'dan': dan, 'ngu_canh': doan, 'du_can_cu': self.du_can_cu}
        return {'che_do': 'trich', 'tra_loi': '[1] …', 'luu_y': 'l', 'dan': dan, 'ngu_canh': doan, 'du_can_cu': None}


def nap_api(monkeypatch, tro_ly):
    monkeypatch.delenv('API_MAT_KHAU', raising=False)
    sys.modules.pop('may_chu', None)
    mc = importlib.import_module('may_chu')
    mc.kho_tk = KhoTaiKhoan(':memory:', demo=True, dong_ho=DongHo())
    mc._tro_ly = tro_ly
    return mc, TestClient(mc.app)


def dang_ky_api(c, so=SO):
    ma = c.post('/api/tai-khoan/gui-ma', json={'sdt': so}).json()['ma_demo']
    return c.post('/api/tai-khoan/dang-ky', json={'sdt': so, 'ma': ma, 'mat_khau': MK}).json()['token']


def test_api_trich_khong_can_dang_nhap(monkeypatch):
    _, c = nap_api(monkeypatch, TroLyGia())
    r = c.post('/api/hoi-luat', json={'cau': 'vượt đèn đỏ phạt bao nhiêu'})
    assert r.status_code == 200
    j = r.json()
    assert j['che_do'] == 'trich' and j['dan'][0]['noi_dung'].startswith('7.')
    assert j['dan'][0]['kem_theo'] == [[2, 'kèm theo (điểm b khoản 13 Điều này): bị trừ điểm giấy phép lái xe 04 điểm']]


def test_api_ai_can_dang_nhap_va_tru_luot(monkeypatch):
    tl = TroLyGia()
    _, c = nap_api(monkeypatch, tl)
    assert c.post('/api/hoi-luat', json={'cau': 'vượt đèn đỏ', 'che_do': 'ai'}).status_code == 401
    token = dang_ky_api(c)
    for con in (4, 3, 2, 1, 0):
        j = c.post('/api/hoi-luat', json={'cau': 'vượt đèn đỏ', 'che_do': 'ai'}, headers={'X-Phien': token}).json()
        assert j['che_do'] == 'claude' and j['tai_khoan']['luot']['ngay_con'] == con
    j = c.post('/api/hoi-luat', json={'cau': 'vượt đèn đỏ', 'che_do': 'ai'}, headers={'X-Phien': token}).json()
    assert j['che_do'] == 'trich' and j['ly_do_tra_cuu'] == 'het_luot'
    assert tl.goi_claude == 5                            # hết lượt thì không gọi mô hình


def test_api_ai_loi_thi_tra_luot(monkeypatch):
    _, c = nap_api(monkeypatch, TroLyGia(loi=RuntimeError('khoa AWS da tat')))
    token = dang_ky_api(c)
    j = c.post('/api/hoi-luat', json={'cau': 'vượt đèn đỏ', 'che_do': 'ai'}, headers={'X-Phien': token}).json()
    assert j['che_do'] == 'trich' and j['ly_do_tra_cuu'] == 'loi_ai'
    assert j['tai_khoan']['luot']['ngay_con'] == 5


def test_api_khong_du_can_cu_khong_tru_luot(monkeypatch):
    _, c = nap_api(monkeypatch, TroLyGia(du_can_cu=False))
    token = dang_ky_api(c)
    j = c.post('/api/hoi-luat', json={'cau': 'giá vàng hôm nay', 'che_do': 'ai'}, headers={'X-Phien': token}).json()
    assert j['che_do'] == 'claude' and j['tai_khoan']['luot']['ngay_con'] == 5


def test_api_trung_so_va_kich_hoat(monkeypatch):
    mc, c = nap_api(monkeypatch, TroLyGia())
    token = dang_ky_api(c)
    r = c.post('/api/tai-khoan/gui-ma', json={'sdt': SO})
    assert r.status_code == 409 and 'một tài khoản' in r.json()['loi']
    ma = mc.kho_tk.sinh_ma(1, 30)[0]
    r = c.post('/api/tai-khoan/kich-hoat', json={'ma': ma}, headers={'X-Phien': token})
    assert r.status_code == 200 and r.json()['goi'] == 'pro'
    assert c.get('/api/tai-khoan/toi', headers={'X-Phien': token}).json()['luot']['thang_toi_da'] == 100
    assert c.get('/api/tai-khoan/toi').status_code == 401

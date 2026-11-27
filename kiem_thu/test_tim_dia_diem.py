"""Tìm địa điểm offline (QĐ-042): bỏ dấu, chữ tắt, xếp hạng, gộp trùng, gọi tên điểm giữ lâu. Dữ liệu dựng tay."""
from tim_dia_diem import BoTim, bo_dau, mo_tat, tu_khoa


def muc(ten, nhan, nhom, vi, kinh, w, phu=''):
    return {'ten': ten, 'nhan': nhan, 'nhom': nhom, 'phu': phu or nhan, 'vi': vi, 'kinh': kinh, 'trong_so': w}


def bo(*ds, diem_duong=None):
    return BoTim(list(ds), [[tu_khoa(m['ten'])] for m in ds], diem_duong)


TRUONG = muc('Trường Đại học Bách khoa', 'Đại học', 'hoc', 10.7726, 106.6580, 3.0)
TRAM = muc('Đại học Bách Khoa', 'Trạm xe buýt', 'xe', 10.7731, 106.6590, -0.5)
CHO = muc('Chợ Bến Thành', 'Chợ', 'mua_sam', 10.7721, 106.6983, 3.0)
TRAM_CHO = muc('Chợ Bến Thành', 'Trạm xe buýt', 'xe', 10.7725, 106.6978, -0.5)
DUONG = muc('Lý Thường Kiệt', 'Đường', 'duong', 10.7700, 106.6570, 3.0)
HEM = muc('Hẻm 324 Dương Bá Trạc', 'Hẻm', 'duong', 10.7450, 106.6880, 0.3)


def test_bo_dau_va_chu_eth_cua_osm():
    assert bo_dau('Chợ Bến Thành') == ['cho', 'ben', 'thanh']
    assert bo_dau('Hẻm 1 Phó Ðức Chính') == ['hem', '1', 'pho', 'duc', 'chinh']      # "Ð" U+00D0 như "Đ"
    assert bo_dau('766/68 Cách Mạng') == ['766', '68', 'cach', 'mang']


def test_mo_chu_tat():
    assert mo_tat(['dh', 'bach', 'khoa']) == ['dai', 'hoc', 'bach', 'khoa']
    assert mo_tat(['bv', 'tu', 'du']) == ['benh', 'vien', 'tu', 'du']
    assert mo_tat(['q1']) == ['quan', '1'] and mo_tat(['p12']) == ['phuong', '12']


def test_khong_dau_chu_tat_va_go_do_deu_ra():
    b = bo(TRUONG, CHO, DUONG)
    for q in ('bach khoa', 'ĐH Bách Khoa', 'dai hoc bach k'):
        assert b.tim(q)[0]['ten'] == TRUONG['ten'], q
    assert b.tim('cho ben th')[0]['ten'] == 'Chợ Bến Thành'
    assert b.tim('xyz') == [] and b.tim('   ') == []


def test_moi_tu_phai_khop_tu_giua_khong_khop_do():
    b = bo(TRUONG, CHO)
    assert b.tim('hoa bach') == []                  # "hoa" không phải từ cuối nên phải trùng trọn
    assert b.tim('ben thanh cho')[0]['ten'] == 'Chợ Bến Thành'


def test_tram_xe_buyt_trung_cho_voi_dia_diem_thi_bo():
    b = bo(TRUONG, TRAM, CHO, TRAM_CHO)
    assert [x['nhan'] for x in b.tim('bach khoa')] == ['Đại học']
    assert [x['nhan'] for x in b.tim('chợ bến thành')] == ['Chợ']


def test_so_nha_dau_hem_tim_duoc():
    b = bo(DUONG, HEM)
    assert b.tim('324 duong ba trac')[0]['ten'] == 'Hẻm 324 Dương Bá Trạc'


def test_diem_tham_chieu_tra_khoang_cach_va_uu_tien_cho_gan():
    xa = muc('Chợ Bến Thành', 'Chợ', 'mua_sam', 10.8200, 106.7400, 3.0)            # trùng tên, cách ~7 km
    b = bo(xa, CHO)
    r = b.tim('cho ben thanh', 10.7721, 106.6983)
    assert r[0]['kinh'] == CHO['kinh'] and r[0]['cach_m'] == 0 and r[1]['cach_m'] > 5000


def test_ten_diem_uu_tien_dia_diem_roi_toi_duong():
    b = bo(CHO, TRAM, DUONG, diem_duong=[(10.7700, 106.6570, 2), (10.7710, 106.6575, 2)])
    assert b.ten_diem(10.77215, 106.69832)['ten'] == 'Chợ Bến Thành'
    t = b.ten_diem(10.7711, 106.6576)                                              # cạnh trạm xe buýt: không tính trạm
    assert t['ten'] == 'Lý Thường Kiệt' and t['nhan'] == 'Đường'
    assert b.ten_diem(10.80, 106.72)['ten'] == 'Điểm đã chọn'


def test_vung_dam_to_dung_tu_khop():
    from tim_dia_diem import vung_dam
    t = 'Trường Đại học Bách khoa'
    assert [t[a:b] for a, b in vung_dam(t, 'dh bach k')] == ['Đại học Bách khoa']
    t = 'Co.opmart - Nguyễn Đình Chiểu'
    assert [t[a:b] for a, b in vung_dam(t, 'nguyen dinh ch')] == ['Nguyễn Đình Chiểu']


def test_doc_hai_tep_gop_trung_bo_khu_chi_co_so(tmp_path):
    """Tệp địa điểm thêm (27/11): phần tử trùng mã OSM lấy một lần, "Khu phố 7" bị bỏ, sân bay có nhãn và nhóm riêng."""
    import json
    from tim_dia_diem import _dia_diem_osm
    cho = {'type': 'way', 'id': 1, 'center': {'lat': 10.7721, 'lon': 106.6983},
           'tags': {'amenity': 'marketplace', 'name': 'Chợ Bến Thành'}}
    san_bay = {'type': 'way', 'id': 2, 'center': {'lat': 10.818, 'lon': 106.659},
               'tags': {'aeroway': 'aerodrome', 'name': 'Sân bay quốc tế Tân Sơn Nhất'}}
    kp = {'type': 'node', 'id': 3, 'lat': 10.78, 'lon': 106.69, 'tags': {'place': 'neighbourhood', 'name': 'Khu phố 7'}}
    da_kao = {'type': 'node', 'id': 4, 'lat': 10.79, 'lon': 106.70, 'tags': {'place': 'neighbourhood', 'name': 'Đa Kao'}}
    a, b = tmp_path / 'poi.json', tmp_path / 'them.json'
    a.write_text(json.dumps({'elements': [cho]}), encoding='utf-8')
    b.write_text(json.dumps({'elements': [cho, san_bay, kp, da_kao]}), encoding='utf-8')
    muc, _ = _dia_diem_osm((str(a), str(b), str(tmp_path / 'khong_co.json')))
    assert [m['ten'] for m in muc] == ['Chợ Bến Thành', 'Sân bay quốc tế Tân Sơn Nhất', 'Đa Kao']
    assert (muc[1]['nhan'], muc[1]['nhom']) == ('Sân bay', 'may_bay')


def test_mua_luc_lay_so_lon_nhat_va_bao_thieu():
    """/api/thoi-tiet: mưa giờ chứa thời điểm, lấy điểm mưa lớn nhất; giờ chưa có số thì mua_mm None (không đoán 0)."""
    import pandas as pd
    from dich_vu import mua_luc
    b = pd.DataFrame({'thoi_gian': pd.to_datetime(['2026-11-04 19:00'] * 2), 'diem': ['ben_thanh', 'cong_hoa'],
                      'precipitation': [1.2, 5.2], 'nguon': ['luu_tru', 'luu_tru']})
    r = mua_luc(b, '2026-11-04 19:45')
    assert r['gio'] == '2026-11-04 19:00:00' and r['mua_mm'] == 5.2 and len(r['diem']) == 2
    assert mua_luc(b, '2026-11-04 21:10')['mua_mm'] is None

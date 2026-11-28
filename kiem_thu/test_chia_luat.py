"""Chia văn bản pháp luật thành đoạn (xu_ly/chia_luat.py, QĐ-049): cấu trúc, điểm dừng, khoản dài, văn bản sửa đổi."""

HTML = """<html><body>
<p>Căn cứ Luật Tổ chức Chính phủ;</p>
<p class="prov-chapter">Chương I</p><p class="prov-chapter">QUY ĐỊNH CHUNG</p>
<p class="prov-article">Điều 1. Phạm vi điều chỉnh</p>
<p class="prov-content">Nghị định này quy định xử phạt.</p>
<p class="prov-chapter">Chương II</p><p class="prov-chapter">HÀNH VI VI PHẠM</p>
<p class="prov-article">Điều 7. Xử phạt người điều khiển xe mô tô [12]</p>
<p class="prov-clause">1. Phạt tiền từ 200.000 đồng đến 400.000 đồng đối với người điều khiển xe thực hiện một trong các hành vi sau đây:</p>
<p class="prov-item">a) Không chấp hành hiệu lệnh của biển báo;</p>
<p class="prov-item">b) Không có tín hiệu trước khi vượt.</p>
<p class="prov-clause">2. Phạt tiền từ 400.000 đồng đến 600.000 đồng đối với hành vi dừng xe sai quy định.</p>
<table><tr><td>Nơi nhận:</td><td>- Thủ tướng</td></tr></table>
<p>PHỤ LỤC I</p><p>Mẫu số 01</p><p>Điều 1. Giao cho ông A ... (mẫu quyết định, không phải điều luật)</p>
</body></html>"""


def test_cay_cau_truc_va_diem_dung():
    from chia_luat import cac_dong, cay
    ds = cay(cac_dong(HTML))
    assert [d['so'] for d in ds] == ['1', '7']                     # "Điều 1" của mẫu quyết định sau "Nơi nhận" bị bỏ
    d7 = ds[1]
    assert d7['ten'] == 'Xử phạt người điều khiển xe mô tô'        # bỏ dấu chú thích [12]
    assert d7['chuong'] == 'Chương II HÀNH VI VI PHẠM'
    assert [k['so'] for k in d7['khoan']] == ['1', '2']
    assert [n for n, _ in d7['khoan'][0]['diem']] == ['a', 'b']
    assert ds[0]['mo_dau'] == ['Nghị định này quy định xử phạt.']  # phần "Căn cứ" trước Điều 1 không vào điều nào


META = {'loai': 'Nghị định', 'ten_ngan': 'Quy định xử phạt', 'so_hieu': '168/2024/NĐ-CP', 'vai_tro': 'goc'}


def test_khoan_dai_tach_va_lap_lai_cau_dan(monkeypatch):
    import chia_luat
    monkeypatch.setattr(chia_luat, 'DIEU_NGAN', 50)
    monkeypatch.setattr(chia_luat, 'TOI_DA', 220)
    dan = '1. Phạt tiền từ 800.000 đồng đến 1.000.000 đồng đối với người điều khiển xe vi phạm sau đây:'
    d = {'so': '7', 'ten': 'Xử phạt', 'phan': None, 'chuong': None, 'muc': None, 'mo_dau': [],
         'khoan': [{'so': '1', 'dan': dan, 'diem': [(c, f'{c}) Hành vi số {c} ' + 'x' * 40) for c in 'abcdeg'], 'them': []}]}
    ra = chia_luat.doan_cua_van_ban('ND168_2024', META, [d])
    assert len(ra) >= 2
    assert all(dan in x['noi_dung'] for x in ra)                   # phần nào cũng còn mức phạt
    assert [n for x in ra for n in x['diem']] == list('abcdeg')    # không mất, không lặp điểm nào
    assert [x['phan_so'] for x in ra] == list(range(1, len(ra) + 1))
    assert ra[0]['trich_dan'] == 'Khoản 1 Điều 7 Nghị định số 168/2024/NĐ-CP'


def test_ten_trich_luat_kem_ten():
    from chia_luat import ten_trich
    assert ten_trich({'loai': 'Luật', 'ten_ngan': 'Đường bộ', 'so_hieu': '35/2024/QH15'}) == 'Luật Đường bộ số 35/2024/QH15'
    assert ten_trich(META) == 'Nghị định số 168/2024/NĐ-CP'


SUA = """<html><body>
<p class="prov-article">Điều 2. Sửa đổi, bổ sung một số điểm, khoản của Điều 6</p>
<p class="prov-clause">1. Bổ sung khoản 1a vào trước khoản 1 như sau:</p>
<p class="prov-content">"1a. Phạt cảnh cáo đối với người điều khiển xe ô tô chở trẻ em …".</p>
<p class="prov-clause">2. Sửa đổi, bổ sung điểm m khoản 3 như sau:</p>
<p class="prov-content">"m) Chở trẻ em dưới 10 tuổi …;".</p>
<p class="prov-article">Điều 3. Sửa đổi, bổ sung điểm b khoản 8 Điều 13</p>
<p class="prov-content">"b) Điều khiển xe không gắn đủ biển số …".</p>
<p class="prov-article">Điều 20. Hiệu lực thi hành</p>
<p class="prov-content">Nghị định này có hiệu lực từ ngày 15 tháng 8 năm 2026.</p>
</body></html>"""


def test_van_ban_sua_doi_nham_dung_dieu_khoan_diem():
    from chia_luat import cac_dong, cay, dich_cua_sua_doi
    meta = {'loai': 'Nghị định', 'ten_ngan': 'Sửa đổi Nghị định 168', 'so_hieu': '238/2026/NĐ-CP', 'vai_tro': 'sua_doi',
            'sua_cho': ['ND168_2024']}
    ra = dich_cua_sua_doi(cay(cac_dong(SUA)), meta, {'ND168_2024': ['168/2024/NĐ-CP']})
    assert [(x[0], x[1], x[2], x[3], x[4]) for x in ra] == [
        ('ND168_2024', '6', '1a', None, 'bổ sung'),                 # thêm khoản 1a: không đụng khoản 1 cũ
        ('ND168_2024', '6', '3', 'm', 'sửa đổi'),                   # điều lấy từ tiêu đề Điều 2, khoản + điểm từ câu dẫn
        ('ND168_2024', '13', '8', 'b', 'sửa đổi'),                  # Điều 3 không có khoản: cả tham chiếu nằm ở tiêu đề
    ]                                                                 # Điều 20 "Hiệu lực thi hành" không phải thao tác sửa
    assert ra[1][5] == 'Khoản 2 Điều 2 Nghị định số 238/2026/NĐ-CP'


PDF_TXT = """     Điều 21. Tác dụng của biển báo cấm
     Biển báo cấm để biểu thị các điều cấm.
     Điều 22. Ý nghĩa sử dụng các biển báo cấm
     22.1. Biển báo cấm có mã P:
     - Biển số P.102: Cấm đi ngược chiều;
CÔNG BÁO/Số 1359 + 1360/Ngày 19-12-2024    90

                                Phụ lục G

     a. Vạch 1.1: Vạch phân chia hai chiều xe chạy (vạch tim đường), dạng vạch đơn, đứt nét

     Ý nghĩa sử dụng: xe được phép cắt qua để sử dụng làn ngược chiều.
Minh họa:
                    L1                   L2
                                             §Đ¬nơvnÞ: vcmị: cm
                    Hình G.1 - Vạch 1.1

     Vạch 7.1: Vạch dừng xe

     Ý nghĩa sử dụng: xác định vị trí dừng xe chờ tín hiệu.
"""


def test_qcvn_pdf_tieu_de_dinh_lien_va_vach(tmp_path):
    from chia_luat import doan_qcvn41
    tep = tmp_path / 'qcvn.txt'
    tep.write_text('     Điều 1. Phạm vi điều chỉnh\n     Quy chuẩn này quy định về báo hiệu.\n\n' + PDF_TXT, encoding='utf-8')
    ds, _ = doan_qcvn41([str(tep)], {})
    theo = {x['trich_dan']: x['noi_dung'] for x in ds}
    assert list(theo) == ['Điều 1 QCVN 41:2024/BGTVT', 'Điều 21 QCVN 41:2024/BGTVT', 'Điều 22 QCVN 41:2024/BGTVT',
                          'Vạch 1.1 Phụ lục G QCVN 41:2024/BGTVT', 'Vạch 7.1 Phụ lục G QCVN 41:2024/BGTVT']
    assert 'P.102: Cấm đi ngược chiều' in theo['Điều 22 QCVN 41:2024/BGTVT']      # "Điều 22" dính sau Điều 21 vẫn tách
    assert 'CÔNG BÁO' not in ''.join(theo.values())                                 # bỏ đầu trang
    v = theo['Vạch 1.1 Phụ lục G QCVN 41:2024/BGTVT']
    assert 'cắt qua' in v and '§' not in v and 'Minh họa' not in v and 'Hình G.1' not in v

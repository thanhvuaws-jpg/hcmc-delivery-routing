"""Lấy dữ liệu THẬT từ dịch vụ của API (không chạy máy chủ) để vẽ màn hình mẫu trên Figma:
3 phương án, dẫn đường, tình trạng, dự báo 30 phút, một lần đổi tuyến giữa đường (nếu tìm được). Chỉ đọc.
    python lay_du_lieu.py <ra.json>
"""
import json
import os
import sys

API = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'he_thong', 'api')
sys.path.insert(0, API)
RA = os.path.abspath(sys.argv[1])          # trước khi đổi thư mục làm việc
os.chdir(API)
import pandas as pd  # noqa: E402

from dich_vu import DichVu  # noqa: E402

DI = (10.77210, 106.69830)       # Chợ Bến Thành (Q.1)
DEN = (10.77260, 106.65800)      # ĐH Bách khoa, 268 Lý Thường Kiệt (Q.10)
LUC = '2026-11-25 17:45'         # thứ Tư, cao điểm chiều, ngày thường

dv = DichVu()
ra = {'thong_tin': dv.thong_tin(), 'di': DI, 'den': DEN, 'luc': LUC}
t = dv.tuyen(DI, DEN, LUC)
ra['tuyen'] = t
for p, r in t['phuong_an'].items():
    if r:
        print(p, r['phut'], 'phut', r['dai_m'], 'm, ket', r['so_canh_ket'], 'ngap', r['so_canh_ngap'], 'dong', r['so_canh_dong'],
              're trai', r['so_re_trai_lon'], '|', ' > '.join(r['ten_duong'][:6]))
tu = t['phuong_an']['toi_uu']
ra['dan_duong'] = dv.dan_duong(tu['canh'], LUC)
print('buoc:', json.dumps(ra['dan_duong']['buoc'][:4], ensure_ascii=False)[:600])
ra['tinh_trang'] = dv.tinh_trang(LUC)
ra['du_bao_30'] = dv.du_bao(LUC, 30)
ra['hinh_doan'] = {str(k): v for k, v in dv.hinh_doan().items()}

# Tìm một lần đổi tuyến THẬT: đi theo tuyến tối ưu, ở các điểm 15/30/45% tuyến, các lần chụp sau đó.
canh = tu['canh']
doi = None
for phan in (0.15, 0.3, 0.45, 0.6):
    i = max(1, int(len(canh) * phan))
    for phut in range(5, 40, 5):
        luc = str(pd.Timestamp(LUC) + pd.Timedelta(minutes=phut))
        kq = dv.tinh_lai(canh[i - 1], canh[i:], DEN, luc)
        if kq.get('doi'):
            doi = {'phan': phan, 'luc': luc, 'canh_vua_qua': canh[i - 1], **kq}
            break
    if doi:
        break
ra['doi_tuyen'] = doi
print('doi tuyen:', None if not doi else (doi['luc'], doi['phan'], doi['ly_do'], doi['phut_cu'], '->', doi['phut_moi']))
json.dump(ra, open(RA, 'w', encoding='utf-8'), ensure_ascii=False)
print('->', RA)

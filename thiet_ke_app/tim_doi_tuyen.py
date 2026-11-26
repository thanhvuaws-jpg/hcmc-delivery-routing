"""Tìm các lần đổi tuyến THẬT dọc tuyến tối ưu (Bến Thành -> ĐH Bách khoa, 25/11 17:45), giữ lần đỡ nhiều phút nhất.
    python tim_doi_tuyen.py <du_lieu.json> <ra.json>
"""
import json
import os
import sys

API = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'he_thong', 'api')
sys.path.insert(0, API)
sys.stdout.reconfigure(encoding='utf-8')
vao, ra_tep = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
os.chdir(API)
import pandas as pd  # noqa: E402

from dich_vu import DichVu  # noqa: E402

d = json.load(open(vao, encoding='utf-8'))
canh = d['tuyen']['phuong_an']['toi_uu']['canh']
dai = d['dan_duong']['dai']
dv = DichVu()
tot = []
for phan in [x / 20 for x in range(2, 17)]:
    i = max(1, int(len(canh) * phan))
    da_di = sum(dai[:i])
    # thời gian đã đi tới điểm này theo dự kiến -> lần chụp gần nhất lúc tới đó (không quay ngược thời gian)
    t_toi = pd.Timestamp(d['luc']) + pd.Timedelta(seconds=sum(d['dan_duong']['du_kien'][:i]))
    luc = t_toi.ceil('5min')
    kq = dv.tinh_lai(canh[i - 1], canh[i:], d['den'], str(luc))
    print(f'{phan:.2f} {da_di:6.0f} m luc {luc:%H:%M} doi={kq.get("doi")} {kq.get("ly_do")} {kq.get("phut_cu")} -> {kq.get("phut_moi")}')
    if kq.get('doi'):
        tot.append({'phan': phan, 'i': i, 'da_di_m': da_di, 'luc': str(luc), 'canh_vua_qua': canh[i - 1], **kq})
tot.sort(key=lambda x: x['phut_cu'] - x['phut_moi'], reverse=True)
json.dump(tot[:3], open(ra_tep, 'w', encoding='utf-8'), ensure_ascii=False)
print('giu', [(x['luc'], round(x['phut_cu'] - x['phut_moi'], 1)) for x in tot[:3]], '->', ra_tep)

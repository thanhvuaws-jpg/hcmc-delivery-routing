"""Số THẬT ghi lên màn hình mẫu: km đang kẹt / đông trên từng phương án, số hẻm, tình trạng phía trước lúc dẫn đường,
tỉ lệ chiều dài đường chính theo mức trong khung bản đồ (bây giờ / +30 phút).
    python tinh_so.py <du_lieu.json> <doi_tuyen.json> <nen/vi_tri.json> <ra.json>
"""
import json
import math
import os
import sys

API = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'he_thong', 'api')
sys.path.insert(0, API)
sys.stdout.reconfigure(encoding='utf-8')
vao = [os.path.abspath(x) for x in sys.argv[1:5]]
os.chdir(API)
import pandas as pd  # noqa: E402

from dich_vu import DichVu  # noqa: E402

d = json.load(open(vao[0], encoding='utf-8'))
doi = json.load(open(vao[1], encoding='utf-8'))
vt = json.load(open(vao[2], encoding='utf-8'))
dv = DichVu()
ra = {'phuong_an': {}}
for p, r in d['tuyen']['phuong_an'].items():
    x = dv.dan_duong(r['canh'], d['luc'])
    ket = sum(a for a, m in zip(x['dai'], x['r']) if m is not None and m < 40)
    dong = sum(a for a, m in zip(x['dai'], x['r']) if m is not None and 40 <= m < 75)
    hem = sorted({t for t in r['ten_duong'] if t.startswith('Hẻm')})
    ra['phuong_an'][p] = {'phut': r['phut'], 'km': round(r['dai_m'] / 1000, 1), 'km_ket': round(ket / 1000, 1),
                          'km_dong': round(dong / 1000, 1), 'so_hem': len(hem), 're_trai_lon': r['so_re_trai_lon'],
                          'den_luc': str(pd.Timestamp(d['luc']) + pd.Timedelta(minutes=r['phut']))[11:16],
                          'thuc_te_phut': r['thuc_te']['phut']}
    print(p, ra['phuong_an'][p])

# dẫn đường: từ vị trí mẫu (cạnh i) — còn bao nhiêu, kẹt phía trước ở đâu
dd = d['dan_duong']
i = vt['canh_i']
da_di = sum(dd['dai'][:i])
con_m = sum(dd['dai'][i:])
con_s = sum(dd['du_kien'][i:])
truoc = []
s = 0
for a, m in zip(dd['dai'][i:], dd['r'][i:]):
    if m is not None and m < 40:
        truoc.append((round(s), round(a)))
    s += a
# gom các cạnh kẹt liền nhau thành đoạn
doan = []
for bd, a in truoc:
    if doan and bd - (doan[-1][0] + doan[-1][1]) < 30:
        doan[-1][1] = bd + a - doan[-1][0]
    else:
        doan.append([bd, a])
buoc = [b for b in dd['buoc'] if b['tai_m'] > da_di][:2]
ra['dan_duong'] = {'da_di_m': round(da_di), 'con_lai_m': round(con_m), 'con_lai_phut': round(con_s / 60, 1),
                   'den_luc': str(pd.Timestamp(d['luc']) + pd.Timedelta(seconds=sum(dd['du_kien'])))[11:16],
                   'buoc_toi': [{**b, 'con_m': round(b['tai_m'] - da_di)} for b in buoc],
                   'ket_phia_truoc': [x for x in doan if x[1] >= 60][:3]}
print('dan duong', ra['dan_duong'])

# đổi tuyến
x = doi[0]
ra['doi_tuyen'] = {'luc': x['luc'][11:16], 'da_di_m': round(x['da_di_m']), 'phut_cu': x['phut_cu'], 'phut_moi': x['phut_moi'],
                   'giay_do': round((x['phut_cu'] - x['phut_moi']) * 60), 'ly_do': x['ly_do'],
                   'buoc_moi': [b['chu'] for b in x['dan_duong']['buoc'][:3]],
                   'km_moi': round(sum(x['dan_duong']['dai']) / 1000, 1)}
print('doi tuyen', ra['doi_tuyen'])


# tỉ lệ chiều dài đường chính theo mức, trong khung bản đồ trang chủ (tâm 10.7745,106.6890, rộng 3,6 km)
def khung(tam_lat, tam_lon, rong_m, W=360, H=800):
    kx = 111320 * math.cos(math.radians(tam_lat))
    return (tam_lon - rong_m / kx / 2, tam_lon + rong_m / kx / 2,
            tam_lat - rong_m * H / W / 110574 / 2, tam_lat + rong_m * H / W / 110574 / 2)


x0, x1, y0, y1 = khung(10.7745, 106.6890, 3600)
hinh = d['hinh_doan']


def ty_le(doan, r):
    tong = {'ket': 0.0, 'dong': 0.0, 'thong': 0.0, 'dong_duong': 0.0}
    for k, m in zip(doan, r):
        h = hinh.get(str(k))
        if not h:
            continue
        L = 0.0
        for (a1, b1), (a2, b2) in zip(h[:-1], h[1:]):
            if x0 <= (b1 + b2) / 2 <= x1 and y0 <= (a1 + a2) / 2 <= y1:
                L += math.hypot((a2 - a1) * 110574, (b2 - b1) * 111320 * math.cos(math.radians(a1)))
        tong['dong_duong' if m < 0 else 'ket' if m < 40 else 'dong' if m < 75 else 'thong'] += L
    t = sum(tong.values())
    return {k: round(100 * v / t, 1) for k, v in tong.items()} | {'km': round(t / 1000, 1)}


ra['khung_trang_chu'] = {'bay_gio': ty_le(d['tinh_trang']['doan'], d['tinh_trang']['r']),
                         'sau_30': ty_le(d['du_bao_30']['doan'], d['du_bao_30']['r']),
                         'du_bao_khung_goc': d['du_bao_30']['khung_goc'], 'du_bao_khung_dich': d['du_bao_30']['khung_dich']}
print('khung', ra['khung_trang_chu'])
json.dump(ra, open(vao[3], 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

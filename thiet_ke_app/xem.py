import json
import sys

sys.stdout.reconfigure(encoding='utf-8')
d = json.load(open(sys.argv[1], encoding='utf-8'))
t = d['tuyen']
print({k: v for k, v in t.items() if k != 'phuong_an'})
for p, r in t['phuong_an'].items():
    print(p, r['phut'], r['phut_goc'], r['dai_m'], 'ket', r['so_canh_ket'], 'canh', len(r['canh']), r['doi_sang_nhanh_nhat'],
          're trai', r['so_re_trai_lon'])
    print('   ', ' > '.join(r['ten_duong']))
    print('    thuc_te', json.dumps(r['thuc_te'], ensure_ascii=False)[:300])
dd = d['dan_duong']
print('dan duong keys', list(dd))
print(len(dd['buoc']), 'buoc')
for b in dd['buoc']:
    print('  ', b['kieu'], round(b['tai_m']), b['goc'], b['chu'])
print('tong du kien phut', round(sum(dd['du_kien']) / 60, 1), 'r', dd['r'][:5], 'ten_doan', str(dd['ten_doan'])[:200])
dt = d['doi_tuyen']
print({k: v for k, v in dt.items() if k not in ('dan_duong', 'du_kien', 'r_biet')})
print('doi: buoc moi', [b['chu'] for b in dt['dan_duong']['buoc'][:6]])
print('tinh trang', d['tinh_trang']['lan_chup'], len(d['tinh_trang']['doan']), 'du bao', d['du_bao_30']['khung_goc'],
      d['du_bao_30']['khung_dich'])
print('thong tin', d['thong_tin'])

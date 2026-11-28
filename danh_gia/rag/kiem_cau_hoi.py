"""
Kiểm bộ câu hỏi thử (danh_gia/rag/cau_hoi_thu.json) với dữ liệu đã chia (du_lieu/luat/doan.parquet), để đáp án không dựa
vào trí nhớ của người viết:
  - mỗi chỗ dẫn [văn bản, điều, khoản] phải ứng với ít nhất một đoạn có thật;
  - mỗi cụm chữ trong `phai_co` phải có trong các đoạn được dẫn (so không phân biệt hoa thường, gọn khoảng trắng).
Ra du_lieu/luat/cau_hoi_da_kiem.json (thêm ma_doan đúng cho từng câu, dùng khi chấm truy xuất). Có câu sai thì mã thoát 1.

    python danh_gia/rag/kiem_cau_hoi.py
"""
import json
import os
import re
import sys
import unicodedata
from collections import Counter

import pandas as pd

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEP_CAU_HOI = os.path.join(GOC, 'danh_gia', 'rag', 'cau_hoi_thu.json')
TEP_DOAN = os.path.join(GOC, 'du_lieu', 'luat', 'doan.parquet')
RA = os.path.join(GOC, 'du_lieu', 'luat', 'cau_hoi_da_kiem.json')


def gon(t):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', t)).strip().lower()


def doan_cua(df, ma_vb, dieu, khoan):
    x = df[df['ma_vb'] == ma_vb]
    if dieu is not None:
        x = x[x['dieu'] == str(dieu)]
        if khoan is not None:
            # đoạn cả điều (khoản rỗng) cũng chứa khoản đó khi điều ngắn được giữ nguyên một đoạn
            x = x[(x['khoan'] == str(khoan)) | x['khoan'].isna()]
    return x


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    bo = json.load(open(TEP_CAU_HOI, encoding='utf-8'))
    df = pd.read_parquet(TEP_DOAN)
    ma = bo['ma_vb']
    sai, ra = [], []
    for q in bo['cau_hoi']:
        loi, ma_doan, chu = [], [], ''
        for vb, dieu, khoan in q['dan']:
            if vb not in ma:
                loi.append(f'mã văn bản lạ {vb}')
                continue
            x = doan_cua(df, ma[vb], dieu, khoan)
            if x.empty:
                loi.append(f'không có đoạn {vb} Điều {dieu} khoản {khoan}')
                continue
            ma_doan += x['ma_doan'].tolist()
            # kèm câu trích dẫn + số hiệu: số Điều, số hiệu văn bản trong đáp án là trích dẫn, không phải nội dung
            chu += ' ' + ' '.join(x['noi_dung']) + ' ' + ' '.join(x['trich_dan']) + ' ' + ' '.join(x['so_hieu'])
        g = gon(chu)
        for c in q['phai_co']:
            if gon(c) not in g:
                loi.append(f'thiếu cụm "{c}"')
        # mọi con số trong ĐÁP ÁN người viết (tiền, ngày, tháng, năm, điểm, km/h, tuổi, mét) cũng phải có trong đoạn được dẫn —
        # đáp án viết từ trí nhớ dễ sai số (vd "tù 03 – 10 năm")
        so_g = {s.rstrip('.,') for s in re.findall(r'\d[\d.,]*', g)}       # "260." cuối câu -> "260"
        for s in re.findall(r'\d[\d.,]*\d|\d', q.get('dap_an', '')):
            s = s.rstrip('.,')
            if q['dan'] and s not in so_g and s.lstrip('0') not in {x.lstrip('0') for x in so_g}:
                loi.append(f'số "{s}" trong đáp án không có trong đoạn được dẫn')
        if q['loai'] != 'ngoai_pham_vi' and not q['dan']:
            loi.append('câu trong phạm vi mà không dẫn đoạn nào')
        if loi:
            sai.append((q['id'], q['hoi'][:60], loi))
        ra.append({**q, 'ma_doan': sorted(set(ma_doan))})
    json.dump({'nguon': os.path.relpath(TEP_CAU_HOI, GOC), 'so_cau': len(ra), 'cau_hoi': ra},
              open(RA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    tk = Counter(q['loai'] for q in bo['cau_hoi'])
    cd = Counter(q['chu_de'] for q in bo['cau_hoi'])
    print(f'{len(bo["cau_hoi"])} câu | theo loại {dict(tk)}')
    print(f'theo chủ đề {dict(cd)}')
    trung = [k for k, v in Counter(gon(q['hoi']) for q in bo['cau_hoi']).items() if v > 1]
    if trung:
        print('CÂU TRÙNG:', trung)
    print(f'ĐẠT {len(bo["cau_hoi"]) - len(sai)}/{len(bo["cau_hoi"])}')
    for i, h, loi in sai:
        print(f'  [{i}] {h} -> {"; ".join(loi)}')
    return 1 if sai or trung else 0


if __name__ == '__main__':
    sys.exit(main())

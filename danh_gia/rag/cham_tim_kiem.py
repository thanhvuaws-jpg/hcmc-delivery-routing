"""
Chấm phần TÌM KIẾM của trợ lý luật bằng bộ câu hỏi đã kiểm (du_lieu/luat/cau_hoi_da_kiem.json).

Chia đôi cố định: câu số LẺ (Q001, Q003…) = phần CHỈNH (được nhìn để sửa bảng từ đồng nghĩa, tham số); câu số CHẴN = phần
KIỂM, chỉ đọc kết quả, không chỉnh theo. Báo số của phần kiểm là số chính.
Chỉ số (câu trong phạm vi): Trúng@k = có ít nhất 1 đoạn đúng trong k đoạn đầu; MRR@10. Câu ngoài phạm vi báo điểm cao nhất
để chọn ngưỡng từ chối sau.

    python danh_gia/rag/cham_tim_kiem.py [--chi-tiet]
"""
import json
import os
import sys
from collections import defaultdict

import numpy as np

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(GOC, 'he_thong', 'tro_ly_luat'))
from tim_kiem import BoTim  # noqa: E402

TEP = os.path.join(GOC, 'du_lieu', 'luat', 'cau_hoi_da_kiem.json')
KS = (1, 3, 5, 10)


def phan(q):
    return 'chinh' if int(q['id'][1:]) % 2 == 1 else 'kiem'


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    bo = BoTim.nap()
    cau = json.load(open(TEP, encoding='utf-8'))['cau_hoi']
    ket = defaultdict(list)
    ngoai = []
    for q in cau:
        top = bo.tim(q['hoi'], k=10)
        if q['loai'] == 'ngoai_pham_vi':
            ngoai.append((q['id'], top[0][0] if top else 0.0))
            continue
        dung = set(q['ma_doan'])
        hang = next((i for i, (_, d) in enumerate(top) if d['ma_doan'] in dung), None)
        ket[phan(q)].append((q, hang, top))
    for p in ('chinh', 'kiem'):
        ds = ket[p]
        tr = {k: np.mean([h is not None and h < k for _, h, _ in ds]) for k in KS}
        mrr = np.mean([1 / (h + 1) if h is not None else 0 for _, h, _ in ds])
        print(f'{p:5s} ({len(ds)} câu): ' + ' | '.join(f'Trúng@{k} {tr[k]:.1%}' for k in KS) + f' | MRR@10 {mrr:.3f}')
    # theo chủ đề, phần kiểm
    cd = defaultdict(list)
    for q, h, _ in ket['kiem']:
        cd[q['chu_de']].append(h is not None and h < 5)
    print('kiểm theo chủ đề (Trúng@5):', {k: f'{np.mean(v):.0%} ({len(v)})' for k, v in sorted(cd.items())})
    tc = [s for _, s in ngoai]
    trong = [t[0][0] for p in ket for _, _, t in ket[p] if t]
    print(f'điểm cao nhất — ngoài phạm vi: {np.round(sorted(tc), 1).tolist()} | trong phạm vi: phân vị 5% '
          f'{np.percentile(trong, 5):.1f}, trung vị {np.median(trong):.1f}')
    if '--chi-tiet' in sys.argv:
        for q, h, top in ket['chinh']:                    # CHỈ in phần chỉnh: phần kiểm không được nhìn để sửa
            if h is None or h >= 5:
                print(f'\n[{q["id"]}] {q["hoi"]} (đúng ở hạng {h})')
                for s, d in top[:3]:
                    print(f'   {s:6.1f} {d["trich_dan"][:80]} | {d["noi_dung"][:90]!r}')


if __name__ == '__main__':
    main()

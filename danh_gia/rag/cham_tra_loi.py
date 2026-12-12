"""
Chấm phần TRẢ LỜI của trợ lý luật (he_thong/tro_ly_luat/tra_loi.py) trên bộ câu hỏi đã kiểm
(du_lieu/luat/cau_hoi_da_kiem.json). Chia đôi như cham_tim_kiem.py: id LẺ = phần chỉnh, id CHẴN = phần kiểm (số chính).

Hai mức:
  (mặc định, MIỄN PHÍ) chấm NGỮ CẢNH đưa cho mô hình — trần trên của độ đúng:
      có đoạn đúng      : ngữ cảnh chứa ít nhất 1 đoạn trong ma_doan của câu
      đủ cụm            : mọi cụm `phai_co` có trong ngữ cảnh
      đủ số             : mọi con số trong `dap_an` có trong ngữ cảnh
  --claude (CÓ PHÍ, chỉ chạy khi người dùng đã duyệt và tự đặt khóa AWS): gọi Claude qua Bedrock cho từng câu của phần được
      chọn, lưu kết quả vào du_lieu/luat/tra_loi_claude_<mô hình>_<bản hướng dẫn>.jsonl — mỗi (mô hình, bản hướng dẫn) một
      tệp để so với nhau (QĐ-065, QĐ-066); chạy lại thì bỏ qua câu đã có. Các lần gọi cách nhau ít nhất GIAN_CACH giây (Haiku 4.5: hạn mức 10 lượt/phút). Rồi chấm:
      đúng số           : mọi con số trong `dap_an` có trong câu trả lời
      dẫn đúng          : có ít nhất 1 đoạn được dẫn thuộc ma_doan
      số bịa            : câu trả lời có con số không xuất hiện trong ngữ cảnh lẫn câu hỏi (dấu hiệu bịa)
      từ chối đúng/sai  : câu ngoài phạm vi phải du_can_cu = false; câu trong phạm vi mà du_can_cu = false là từ chối nhầm

    python danh_gia/rag/cham_tra_loi.py
    python danh_gia/rag/cham_tra_loi.py --claude --phan chinh --toi-da 10
    python danh_gia/rag/cham_tra_loi.py --claude --mo-hinh haiku-5.5 --phan chinh --toi-da 10
    python danh_gia/rag/cham_tra_loi.py --claude --huong-dan hd2 --phan chinh --toi-da 200
"""
import json
import os
import re
import sys
import time
import unicodedata

import numpy as np

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(GOC, 'he_thong', 'tro_ly_luat'))
from tra_loi import BAN_HUONG_DAN, HUONG_DAN_MAC_DINH, MO_HINH, MO_HINH_BEDROCK, TroLy  # noqa: E402

TEP = os.path.join(GOC, 'du_lieu', 'luat', 'cau_hoi_da_kiem.json')
GIAN_CACH = 7.0             # giây giữa hai lần gọi: <= ~8,5 lượt/phút, dưới hạn mức 10 lượt/phút của Haiku 4.5 (12/12)
HOM_NAY = '2026-11-29'      # cố định ngày để các lần chạy so được với nhau


def gon(t):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', t or '')).strip().lower()


def cac_so(t):
    """Con số đã chuẩn hóa: bỏ dấu chấm / phẩy cuối, bỏ số 0 đầu ('04' -> '4', '15/08' -> '15', '8')."""
    return {s.rstrip('.,').lstrip('0') or '0' for s in re.findall(r'\d[\d.,]*\d|\d', t or '')}


def phan(q):
    return 'chinh' if int(q['id'][1:]) % 2 == 1 else 'kiem'


def chu_ngu_canh(doan, gan_che_tai=False):
    """Chữ của ngữ cảnh để kiểm 'đủ số' / 'số bịa'; gan_che_tai=True (bản hd3) tính cả ghi chú ⟦kèm theo⟧ đã đưa mô hình."""
    return ' '.join(f'{d["trich_dan"]} {d["hieu_luc_tu"]} {" ".join(d["bi_sua"])} {d["noi_dung"]}'
                    + (' ' + ' '.join(g for _, g in d.get('che_tai', [])) if gan_che_tai else '') for d in doan)


def cham_ngu_canh(tl, cau):
    ket = {'chinh': [], 'kiem': []}
    dai = []
    for q in cau:
        if q['loai'] == 'ngoai_pham_vi':
            continue
        doan = tl.ngu_canh(q['hoi'])
        chu = chu_ngu_canh(doan)
        dai.append(sum(len(d['noi_dung']) for d in doan))
        g = gon(chu)
        co_doan = bool(set(q['ma_doan']) & {d['ma_doan'] for d in doan})
        du_cum = all(gon(c) in g for c in q['phai_co'])
        du_so = cac_so(q['dap_an']) <= cac_so(chu)
        ket[phan(q)].append((q, co_doan, du_cum, du_so))
    for p in ('chinh', 'kiem'):
        ds = ket[p]
        print(f'{p:5s} ({len(ds)} câu): có đoạn đúng {np.mean([x[1] for x in ds]):.1%} | đủ cụm {np.mean([x[2] for x in ds]):.1%}'
              f' | đủ số {np.mean([x[3] for x in ds]):.1%} | đủ cả cụm lẫn số {np.mean([x[2] and x[3] for x in ds]):.1%}')
    print(f'độ dài ngữ cảnh: trung vị {np.median(dai):.0f} ký tự, lớn nhất {max(dai)} (≈ {np.median(dai) / 2.5:.0f} token '
          f'tiếng Việt, ước lượng thô 2,5 ký tự/token)')
    if '--chi-tiet' in sys.argv:
        for q, co, cum, so in ket['chinh']:                # chỉ in phần chỉnh
            if not (cum and so):
                print(f'  [{q["id"]}] {q["hoi"][:70]} | đoạn đúng {co} cụm {cum} số {so}')


def cham_claude(tl, cau):
    chon = sys.argv[sys.argv.index('--phan') + 1] if '--phan' in sys.argv else 'chinh'
    toi_da = int(sys.argv[sys.argv.index('--toi-da') + 1]) if '--toi-da' in sys.argv else 10
    mo_hinh = sys.argv[sys.argv.index('--mo-hinh') + 1] if '--mo-hinh' in sys.argv else MO_HINH
    if mo_hinh not in MO_HINH_BEDROCK:
        sys.exit(f'--mo-hinh phải là một trong {sorted(MO_HINH_BEDROCK)}')
    hd = sys.argv[sys.argv.index('--huong-dan') + 1] if '--huong-dan' in sys.argv else HUONG_DAN_MAC_DINH
    if hd not in BAN_HUONG_DAN:
        sys.exit(f'--huong-dan phải là một trong {sorted(BAN_HUONG_DAN)}')
    ra_claude = os.path.join(GOC, 'du_lieu', 'luat', f'tra_loi_claude_{mo_hinh}_{hd}.jsonl')
    da_co = {}
    if os.path.exists(ra_claude):
        for dong in open(ra_claude, encoding='utf-8'):
            x = json.loads(dong)
            da_co[x['id']] = x
    can = [q for q in cau if phan(q) == chon and q['id'] not in da_co][:toi_da]
    print(f'gọi {mo_hinh} / {hd} cho {len(can)} câu phần {chon} '
          f'(đã có sẵn {sum(phan(q) == chon for q in cau if q["id"] in da_co)}) -> {os.path.relpath(ra_claude, GOC)}')
    lan_truoc = 0.0
    with open(ra_claude, 'a', encoding='utf-8') as f:
        for q in can:
            time.sleep(max(0.0, lan_truoc + GIAN_CACH - time.monotonic()))
            lan_truoc = time.monotonic()
            kq = tl.tra_loi(q['hoi'], che_do='claude', hom_nay=HOM_NAY, mo_hinh=mo_hinh, huong_dan=hd)
            x = {'id': q['id'], **{k: kq.get(k) for k in ('che_do', 'mo_hinh', 'ma_mo_hinh', 'huong_dan', 'du_can_cu',
                                                           'doi_chieu', 'tra_loi', 'dan', 'dan_la', 'token_vao',
                                                           'token_ra', 'phi_usd_uoc', 'stop_reason', 'loi')},
                 'chu_ngu_canh': chu_ngu_canh(kq['ngu_canh'], BAN_HUONG_DAN[hd][2])}
            f.write(json.dumps(x, ensure_ascii=False) + '\n')
            f.flush()
            da_co[q['id']] = x
            print(f'  {q["id"]} {x["token_vao"]}+{x["token_ra"]} token ~{x["phi_usd_uoc"]:.4f} USD')
    ds = [(q, da_co[q['id']]) for q in cau if phan(q) == chon and q['id'] in da_co]
    trong = [(q, x) for q, x in ds if q['loai'] != 'ngoai_pham_vi']
    ngoai = [(q, x) for q, x in ds if q['loai'] == 'ngoai_pham_vi']
    # bỏ số thứ tự đoạn [n] trước khi so: trước 12/12/2026 21:2x quên bỏ, nên '[2]' được tính như số '2' (QĐ-066, sửa lỗi chấm)
    dung_so = [cac_so(q['dap_an']) <= cac_so(re.sub(r'\[\d+\]', ' ', x['tra_loi'] or '')) for q, x in trong]
    dan_dung = [bool(set(q['ma_doan']) & {d['ma_doan'] for d in x['dan']}) for q, x in trong]
    # con số trong câu trả lời không có trong ngữ cảnh lẫn câu hỏi; bỏ số thứ tự đoạn [n]
    bia = [sorted(cac_so(re.sub(r'\[\d+\]', ' ', x['tra_loi'] or '')) - cac_so(x['chu_ngu_canh'] + ' ' + q['hoi'] + ' '
                                                                                 + HOM_NAY)) for q, x in ds]
    print(f'\n{mo_hinh} / {hd}, phần {chon}: {len(trong)} câu trong phạm vi, {len(ngoai)} ngoài phạm vi')
    if trong:
        print(f'  đúng số {np.mean(dung_so):.1%} | dẫn đúng {np.mean(dan_dung):.1%} | '
              f'từ chối nhầm {np.mean([x["du_can_cu"] is False for _, x in trong]):.1%}')
    if ngoai:
        print(f'  từ chối đúng câu ngoài phạm vi {np.mean([x["du_can_cu"] is False for _, x in ngoai]):.1%}')
    print(f'  câu có số bịa: {sum(bool(b) for b in bia)}/{len(ds)} {[(q["id"], b) for (q, _), b in zip(ds, bia) if b][:8]}')
    print(f'  token vào {sum(x["token_vao"] or 0 for _, x in ds)}, ra {sum(x["token_ra"] or 0 for _, x in ds)}, '
          f'~{sum(x["phi_usd_uoc"] or 0 for _, x in ds):.3f} USD')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    tl = TroLy()
    cau = json.load(open(TEP, encoding='utf-8'))['cau_hoi']
    if '--claude' in sys.argv:
        cham_claude(tl, cau)
    else:
        cham_ngu_canh(tl, cau)


if __name__ == '__main__':
    main()

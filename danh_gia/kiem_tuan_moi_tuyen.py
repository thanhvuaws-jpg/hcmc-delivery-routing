"""
QĐ-034 (đăng ký trước 20/11/2026 15:25), phần định tuyến: chấm tuyến trên 6 ngày dữ liệu MỚI 14–19/11 mà lúc chốt luật
QĐ-031 chưa ai thấy. Mã định tuyến như commit 11f0d3b, hồ sơ giờ BỎ chính ngày đang chấm:

  python cham_tuyen_that.py <ngay> --diem=zenodo --ho-so-bo-ngay   -> ket_qua/cham_tuyen_<ngay>_zenodo_hosobongay.csv
  python kiem_tuan_moi_tuyen.py
  python kiem_tuan_moi_tuyen.py 2026-11-27 2026-11-28 ... 2026-12-02   (lần train 03/12, QĐ-040: cùng luật, ngày khác;
                                                                       ra kiem_tuan_moi_tuyen_<ngày đầu>_<ngày cuối>.json)

ĐẠT (tiêu chí kế hoạch, gộp 6 ngày): D không chậm hơn A ở ≥ 80% chuyến và nhanh hơn TB ≥ 5%. Báo kèm từng ngày, từng
khung giờ (thu_gioi_han_toi_uu.danh_gia), khoảng tin cậy bootstrap theo cặp điểm + Wilcoxon (tong_hop_cham.kiem_dinh),
C và E. Ra: danh_gia/ket_qua/kiem_tuan_moi_tuyen.json
"""
import json
import os
import sys

import pandas as pd

from thu_gioi_han_toi_uu import RA, danh_gia, theo_phuong_an
from tong_hop_cham import kiem_dinh

NGAY = ['2026-11-14', '2026-11-15', '2026-11-16', '2026-11-17', '2026-11-18', '2026-11-19']


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ngay = [a for a in sys.argv[1:] if not a.startswith('--')] or NGAY
    phan, thieu = [], []
    for n in ngay:
        t = os.path.join(RA, f'cham_tuyen_{n}_zenodo_hosobongay.csv')
        if os.path.exists(t):
            phan.append(pd.read_csv(t, encoding='utf-8-sig').assign(ngay=n))
        else:
            thieu.append(n)
    if thieu:
        print('thieu ngay:', thieu)
    if not phan:
        return
    d = pd.concat(phan, ignore_index=True)
    d['cuoi_tuan'] = pd.to_datetime(d['ngay']).dt.dayofweek >= 5
    co = sorted(d['ngay'].unique())
    kq = {'ngay': co, 'thieu': thieu, 'so_chuyen': len(d)}
    for p in ('C', 'D', 'E'):
        if f'phut_{p}' not in d:
            continue
        g = danh_gia(theo_phuong_an(d, p), co)
        kd = kiem_dinh(d, 'A', p)
        kq[p] = {'danh_gia': g, 'kiem_dinh': kd}
        t = g['tong']
        print(f'{p} so voi A | {t["n"]:,} chuyen | khong cham hon {t["khong_cham"]:.1%} | nhanh hon {t["nhanh_hon_pct"]:.2f}% '
              f'(CI95 {kd["ci95"]}, Wilcoxon p={kd["wilcoxon_p"]:.1e}) | khat khe khong cham {t["kk_khong_cham"]:.1%} | '
              f're trai {t["re_trai"]:.2f} | do that {t["do_that"]:.1%} | ngay dat {g["ngay_dat"]}/{len(g["theo_ngay"])} | '
              f'khung dat {g["khung_dat"]}/{g["so_khung"]}')
        for n, v in g['theo_ngay'].items():
            print(f'     {n} ({"CN/T7" if pd.Timestamp(n).dayofweek >= 5 else "thuong"}): khong cham {v["khong_cham"]:.1%}, '
                  f'nhanh hon {v["nhanh_hon_pct"]:.2f}%')
        if g['khung_truot']:
            print('     khung truot:', g['khung_truot'])
    t = kq['D']['danh_gia']['tong']
    kq['dat'] = bool(t['khong_cham'] >= 0.8 and t['nhanh_hon_pct'] >= 5)
    print('TIEU CHI QĐ-034 (gop 6 ngay: D khong cham hon A >= 80%, nhanh hon >= 5%):', 'DAT' if kq['dat'] else 'KHONG DAT')
    ten = 'kiem_tuan_moi_tuyen.json' if ngay == NGAY else f'kiem_tuan_moi_tuyen_{ngay[0]}_{ngay[-1]}.json'
    with open(os.path.join(RA, ten), 'w', encoding='utf-8') as f:
        json.dump(kq, f, ensure_ascii=False, indent=1, default=float)


if __name__ == '__main__':
    main()

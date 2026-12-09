"""Phép thử (26/11/2026): vì sao GBM + hồ sơ (du_bao_moi.py) dự báo 30 / 60 phút ngày 24/11/2026 — nghỉ lễ Ngày Văn hóa
Việt Nam, thứ Ba — sai nặng (MAE 5,58 / 10,07 / 8,66; các ngày khác ~5,3 / 5,9 / 6,0).

Giả thuyết: phần học (tới 08/11) có 31/10, ngày TomTom trả "đường trống" cả thành phố (QĐ-035). Hôm đó "tình trạng chung"
(chung = TB r − hồ sơ trên mọi đoạn) rất cao và tương lai ~1,0, nên cây học "chung cao -> sắp đường trống". Ngày nghỉ giữa
tuần cũng làm chung cao (đường vắng thật) -> mô hình đoán gần đường trống.
Cách thử: giữ nguyên mô hình đã lưu, chỉ đổi đặc trưng của các ô 24/11: (a) nghi = 0; (b) kẹp chung ở mức cao nhất của
phần học KHÔNG kể 31/10; (c) cả hai.

Kết quả 26/11/2026 (dữ liệu tới 26/11 20:00):
  chung ban ngày 6–20h: phần học trừ 31/10 cao nhất +0,033; 31/10 +0,28…+0,37; 24/11 +0,05…+0,16
  15 phút 5,58 -> (b) 5,58 | 30 phút 10,07 -> (b) 6,63 (giữ nguyên r 7,51) | 60 phút 8,66 -> (b) 7,39 (giữ nguyên 8,68)
  (a) nghi = 0 không đổi gì.
Chỉ đọc; không ghi tệp nào.  Chạy:  python mo_hinh/soi_ngay_le_chung.py   (~3 phút)
"""
import os
import sys

MO_HINH = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, MO_HINH)
os.chdir(MO_HINH)

import joblib  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from dac_trung import NHAN, BangHoc  # noqa: E402
from du_bao_moi import CAU_HINH, goc  # noqa: E402
from moc_so_sanh import RA  # noqa: E402

NGAY = '2026-11-24'
HET_HOC = '2026-11-08 16:15'   # mô hình 08/11 (QĐ-026); du_bao_moi.HET_HOC đổi sang 26/11 từ 09/12/2026


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    bang = BangHoc(het_hoc=HET_HOC)
    mh = joblib.load(os.path.join(RA, 'gbm_ls_qd032_hoc_toi_20261108_1615.joblib'))
    k = pd.DatetimeIndex(bang.khung)
    ch = bang.chung
    hoc = np.zeros(len(k), bool)
    hoc[bang.dau:bang.cat] = True
    loi = (k >= '2026-10-31 06:15') & (k <= '2026-10-31 22:45')
    ngay = (k >= pd.Timestamp(NGAY) + pd.Timedelta(hours=6)) & (k < pd.Timestamp(NGAY) + pd.Timedelta(hours=20))
    ban_ngay = (k.hour >= 6) & (k.hour < 20)

    def q(x):
        return ' '.join(f'p{p}={np.nanpercentile(x, p):+.3f}' for p in (50, 90, 99, 100))
    print('chung (TB r - ho so toan mang), khung ban ngay 6-20h:')
    print('  phan hoc tru 31/10 :', q(ch[hoc & ~loi & ban_ngay]))
    print('  31/10 (nguon loi)  :', q(ch[hoc & loi & ban_ngay]))
    print(f'  {NGAY}         :', q(ch[ngay]))
    tran = float(np.nanmax(ch[hoc & ~loi & ban_ngay]))

    d = bang.kiem
    b = d[(d['khung'] >= NGAY) & (d['khung'] < pd.Timestamp(NGAY) + pd.Timedelta(days=1)) & d['r'].notna()]
    for h, y in NHAN.items():
        x = b[b[y].notna()]
        X = bang.X(x, int(h))
        yt = x[y].to_numpy()

        def mae(XX):
            du = np.clip(goc(bang, x, h, XX, CAU_HINH) + mh[h].predict(XX), 0, 1)
            return 100 * np.mean(np.abs(yt - du))
        X1 = X.copy()
        X1['nghi'] = 0
        X2 = X.copy()
        X2['chung'] = np.minimum(X2['chung'], tran)
        X2['chung_1h'] = np.clip(X2['chung_1h'], -tran, tran)
        X3 = X2.copy()
        X3['nghi'] = 0
        print(f'{h} phut | {len(x):,} o | that: {mae(X):.2f} | nghi=0: {mae(X1):.2f} | chung kep o tran ngoai 31/10 '
              f'({tran:+.3f}): {mae(X2):.2f} | ca hai: {mae(X3):.2f} | '
              f'giu nguyen r: {100 * np.mean(np.abs(yt - x["r"].to_numpy())):.2f}')


if __name__ == '__main__':
    main()

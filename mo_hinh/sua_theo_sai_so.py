"""
QĐ-073, mục 22: tự sửa theo sai số gần đây. Dự báo mới = dự báo + c, c là sai số (thật − dự báo) TB co lại của chính đoạn đó, CHỈ gồm các dự báo mà
nhãn đã biết ở lúc t (đích ≤ t). Hai cách: 'mu' = trung bình mũ dọc thời gian (bán rã B khung); 'gio' = cùng ô giờ ±1 giờ của các ngày trước trong kỳ.
c = tổng có trọng số / (số trọng số + kappa). Sai số trước khi vào tổng bị chặn ở ±CHAN để vài ô kẹt bất thường không lái cả đoạn.
Bản 'dau': thay sai số bằng DẤU của nó (sai dưới 0,5 điểm tính là 0) rồi nhân bước `buoc`: đích đúng của MAE là trung vị, trong khi TB sai số của một dự báo
trung vị khác 0 sẵn vì r bị chặn trên ở 1 (bản TB sai số thử 23/12 tệ đi ở mọi tầm).
Chỉ sửa ô có dự báo < 0,98: 34% nhãn bằng đúng 1 (đường trống), 26% ô mô hình trúng tuyệt đối; nhích các ô đó dù một chút cũng tệ đi ~0,065%.
Tham số chọn trên fold kia, chấm đủ ô. Đầu kỳ chấm chưa có sai số nào nên c = 0 (thiệt cho cách này một chút: lúc chạy thật thì có).
Chạy:  python sua_theo_sai_so.py [ten=song]
"""
import sys

import numpy as np

from ghep import nap
from kho import O, Kho, mae
from thu_ho_so import FOLD

CHAN = .15
LUOI = [(c, b, k, d) for c, b in (('mu', 8), ('mu', 96), ('mu', 288), ('gio', 0)) for k, d in ((5, 0), (80, 0), (5, .005), (5, .02), (20, .02), (20, .05), (80, .05))]


def sua(e, k, cach, b, kappa, buoc=0.):
    """e (T, N): sai số theo khung LẬP dự báo, NaN nếu không chấm được. Trả c (T, N) dùng cho dự báo lập ở khung t: chỉ sai số lập ở ≤ t − k."""
    T, N = e.shape
    co = ~np.isnan(e)
    x = np.clip(e, -CHAN, CHAN) if not buoc else buoc * np.sign(e) * (np.abs(e) > .005)
    x, w = np.where(co, x, 0).astype(np.float32), co.astype(np.float32)
    c = np.zeros((T, N), np.float32)
    if cach == 'mu':
        g, s, m = .5 ** (1 / b), np.zeros(N, np.float32), np.zeros(N, np.float32)
        for t in range(k, T):
            s, m = s * g + x[t - k], m * g + w[t - k]
            c[t] = s / (m + kappa)
        return c
    S, W = np.cumsum(np.vstack([np.zeros((1, N)), x]), 0), np.cumsum(np.vstack([np.zeros((1, N)), w]), 0)
    for t in range(O, T):
        s = m = 0
        for d in range(1, t // O + 1):                             # cùng giờ của các ngày trước, ±4 khung, nhãn đã biết
            a, z = max(t - d * O - 4, 0), min(t - d * O + 4, t - k) + 1
            s, m = s + S[z] - S[a], m + W[z] - W[a]
        c[t] = s / (m + kappa)
    return c


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    ten = sys.argv[1] if len(sys.argv) > 1 else 'song'
    kho = Kho('2026-12-08 23:45')
    for h in (15, 30, 60):
        k, kq = h // 15, {}
        for fo in 'AB':
            _, dau, cuoi = FOLD[fo]
            q = nap(ten, fo, h).astype(np.float32)
            f0 = kho.moc(dau)
            y = kho.R[f0 + k:f0 + k + len(q)]
            y = np.vstack([y, np.full((len(q) - len(y), kho.N), np.nan, np.float32)])
            f, n = kho.o_cham(dau, cuoi, h)
            f = f - f0
            goc, that = mae(y[f, n], q[f, n]), y[f, n]
            e = y - q
            kq[fo] = goc, {ts: mae(that, np.where(q < .98, np.clip(q + sua(e, k, *ts), 0, 1), q)[f, n]) for ts in LUOI}
        for fo, kia in ('AB', 'BA'):
            chon = min(kq[kia][1], key=kq[kia][1].get)
            tot = min(kq[fo][1], key=kq[fo][1].get)
            g, m = kq[fo][0], kq[fo][1]
            print(f'{h} phut fold {fo}: goc {g:.4f} -> {m[chon]:.4f} ({100 * (m[chon] / g - 1):+.3f}%) voi {chon} chon o fold {kia}; '
                  f'tot nhat tai cho {m[tot]:.4f} ({100 * (m[tot] / g - 1):+.3f}%) {tot}', flush=True)


if __name__ == '__main__':
    main()

"""
QĐ-073 hướng 2: hồ sơ lịch sử NHÂN QUẢ (ngày D chỉ dùng các ngày trước D), có trọng số loại ngày, độ mới và làm mượt theo giờ.
In MAE của từng hồ sơ khi dùng nó làm dự báo thẳng (chưa có mô hình) trên bộ ô chặt của hai fold.
Chạy:  python thu_ho_so.py
"""
import os
import sys
import time

import numpy as np

from kho import GOC, KHO, O, Kho, mae, moc_ls

FOLD = {'A': ('2026-11-26 19:45', '2026-11-27 00:00', '2026-12-02 23:45'),
        'B': ('2026-12-02 19:45', '2026-12-03 00:00', '2026-12-08 23:45')}


def loai_ngay(kho):
    """0..4 ngày thường theo thứ, 5 thứ Bảy, 6 Chủ nhật; ngày nghỉ lễ coi như Chủ nhật."""
    thu = kho.thu[::O].copy()
    nghi = np.nan_to_num(kho.lich['nghi'].to_numpy()[::O]) > 0
    thu[nghi & (thu < 5)] = 6
    return thu


def loai_ngay_lich(ngay):
    """Như loai_ngay nhưng cho dãy ngày bất kỳ (cả ngày chưa có số đo), lấy ngày nghỉ từ bảng lịch của tầng bạc."""
    import pandas as pd
    l = pd.read_parquet(os.path.join(GOC, 'du_lieu', 'bac', 'lich.parquet'), columns=['ngay', 'nghi']).set_index('ngay')['nghi']
    thu = np.asarray(ngay.dayofweek).copy()
    thu[l.reindex(ngay).fillna(False).to_numpy(bool) & (thu < 5)] = 6
    return thu


def ma_tran_ngay(kho):
    D = kho.T // O
    return kho.R[:D * O].reshape(D, O, kho.N)


def ho_so_nhan_qua(R3, loai, tau, cung_nhom, cheo, muot, tu_ngay=0):
    """Trả P (D, O, N): hồ sơ của ngày D từ các ngày < D. Trọng số: 1 nếu cùng thứ, cung_nhom nếu cùng NT / CT, cheo nếu khác;
    nhân exp(−tuổi/tau). muot: nhân tử làm mượt theo ô 15 phút (danh sách trọng số từ tâm ra)."""
    D = len(R3)
    co = ~np.isnan(R3)
    gt = np.where(co, R3, 0).astype(np.float32)
    if len(muot) > 1:
        g2, c2 = np.zeros_like(gt), np.zeros(gt.shape, np.float32)
        for i, w in enumerate(muot):
            for s in ({0} if i == 0 else {-i, i}):
                a, b = max(0, s), O + min(0, s)
                g2[:, a:b] += w * gt[:, a - s:b - s]
                c2[:, a:b] += w * co[:, a - s:b - s]
        gt, co = g2, c2
    P = np.full(R3.shape, np.nan, np.float32)
    for d in range(1, D):
        t = np.arange(tu_ngay, d)
        cuoi = loai >= 5
        w = np.where(loai[t] == loai[d], 1.0, np.where(cuoi[t] == cuoi[d], cung_nhom, cheo)) * np.exp(-(d - t) / tau)
        tong = np.tensordot(w.astype(np.float32), gt[t], axes=(0, 0))
        dem = np.tensordot(w.astype(np.float32), co[t].astype(np.float32), axes=(0, 0))
        with np.errstate(invalid='ignore', divide='ignore'):
            P[d] = np.where(dem > 0, tong / dem, np.nan)
    return P


PV = (.1, .25, .5, .75, .9)


def _phan_vi_ngay(X, loai, d, nua, cung_nhom, cheo, muot, pv):
    """Phân vị có trọng số của ngày d từ X[:d] (tensor D × O × N, NaN = thiếu) -> (len(pv), O, N) float16."""
    import torch
    TB, N = X.device, X.shape[2]
    ra = np.full((len(pv), O, N), np.nan, np.float16)
    t = np.arange(d)
    w = np.where(loai[t] == loai[d], 1., np.where((loai[t] >= 5) == (loai[d] >= 5), cung_nhom, cheo)) * .5 ** ((d - 1 - t) / nua)
    g = torch.tensor(w, device=TB, dtype=torch.float32)
    for a in range(0, O, 8):
        V, W = [], []
        for s in range(1 - len(muot), len(muot)):
            i = torch.arange(a, a + 8, device=TB) + s
            trong = (i >= 0) & (i < O)
            V.append(X[:d][:, i.clamp(0, O - 1)])
            W.append((g[:, None] * muot[abs(s)] * trong)[:, :, None].expand(-1, -1, N))
        V, W = torch.cat(V), torch.cat(W)
        W = torch.where(torch.isnan(V), 0., W)
        V, thu_tu = torch.nan_to_num(V, nan=9.).sort(0)
        W = W.gather(0, thu_tu).cumsum(0)
        for j, q in enumerate(pv):
            vt = (W >= q * W[-1:]).to(torch.uint8).argmax(0, keepdim=True)
            ra[j, a:a + 8] = torch.where(W[-1] > 0, V.gather(0, vt)[0].float(), torch.nan).cpu().numpy()
    return ra


def phan_vi_mot_ngay(R3, loai, d, nua=30, cung_nhom=.2, cheo=.02, muot=(1, .8, .5), pv=PV):
    """Như phan_vi_nhan_qua nhưng chỉ cho ngày thứ d (bản dự báo trực tiếp, mo_hinh/truc_tiep.py)."""
    import torch
    TB = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    X = torch.tensor(R3[:d], device=TB).half()
    ra = _phan_vi_ngay(X, loai, d, nua, cung_nhom, cheo, muot, pv)
    del X
    if TB.type == 'cuda':
        torch.cuda.empty_cache()
    return ra


def phan_vi_nhan_qua(kho, nua=30, cung_nhom=.2, cheo=.02, muot=(1, .8, .5), pv=PV, kieu=np.float32):
    """Hồ sơ PHÂN VỊ có trọng số, nhân quả: ngày D lấy từ mọi ngày < D. Thước đo là MAE nên dự báo tốt nhất là trung vị, không phải
    trung bình (23/12: riêng hồ sơ, 6,03 / 5,99 so với 6,37 / 6,32). Trọng số: 1 cùng thứ, cung_nhom cùng NT / CT, cheo khác nhóm;
    giảm nửa sau `nua` ngày; thêm các ô kề theo `muot`. Trả {pv: (T + 96, N)}, gồm cả ngày sau ngày cuối; tệp đệm là float16.
    Lưu đệm ở du_lieu/kho/pv_*.npy (khóa: tham số, độ dài, tổng kiểm của R)."""
    import hashlib
    import torch
    D, N = kho.T // O, kho.N
    R3 = kho.R[:D * O].reshape(D, O, N)
    khoa = hashlib.md5(repr((nua, cung_nhom, cheo, tuple(muot), tuple(pv), R3.shape, float(np.nansum(R3[::3, ::5], dtype=np.float64)),
                             int(np.isnan(R3).sum()))).encode()).hexdigest()[:12]
    tep = os.path.join(KHO, f'pv_{khoa}.npy')
    if not os.path.exists(tep):
        TB = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
        loai = np.append(loai_ngay(kho), (kho.khung[D * O - 1].dayofweek + 1) % 7)
        X = torch.tensor(R3, device=TB).half()
        ra = np.full((len(pv), D + 1, O, N), np.nan, np.float16)
        for d in range(1, D + 1):
            ra[:, d] = _phan_vi_ngay(X, loai, d, nua, cung_nhom, cheo, muot, pv)
        del X
        torch.cuda.empty_cache()
        np.save(tep + '.tam.npy', ra)
        os.replace(tep + '.tam.npy', tep)
    M = np.load(tep, mmap_mode='r')
    return {q: np.array(M[j], kieu).reshape(-1, N) for j, q in enumerate(pv)}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    kho = Kho('2026-12-08 23:45')
    R3, loai = ma_tran_ngay(kho), loai_ngay(kho)
    o_f = {}
    for k, (hoc, a, b) in FOLD.items():
        f, n = kho.o_cham(a, b, 60)
        ch = np.random.default_rng(0).choice(len(f), 1_500_000, replace=False)   # dò nhanh; số chính thức chấm đủ ô
        f, n = f[ch], n[ch]
        y, r = kho.R[f + 4, n], kho.R[f, n]
        ls, (nh, hs) = moc_ls(kho, kho.moc(hoc) + 1)
        d2 = hs[nh[f + 4], n]
        o_f[k] = (f + 4, n, y, r)
        d1 = ls(f + 4, n)
        print(k, 'LS', round(mae(y, np.where(np.isnan(d1), r, d1)), 3), 'HS', round(mae(y, np.where(np.isnan(d2), r, d2)), 3), flush=True)
    M = [1, .8, .5, .2]
    for ten, (tau, cn, ch, mu) in {
            'TB thu, khong muot': (1e6, 0, 0, [1]), 'NT/CT, khong muot': (1e6, 1, 0, [1]),
            'NT/CT + muot': (1e6, 1, 0, M), 'NT/CT .5 + muot': (1e6, .5, 0, M), 'cheo .1': (1e6, .5, .1, M),
            'tau 30': (30, .5, .05, M), 'tau 14': (14, .5, .05, M), 'tau 7': (7, .5, .05, M),
            'tau 14, muot ngan': (14, .5, .05, [1, .5]), 'tau 14, cn .3': (14, .3, .05, M), 'tau 14, cn .8': (14, .8, .05, M)}.items():
        t0 = time.time()
        P = ho_so_nhan_qua(R3, loai, tau, cn, ch, mu).reshape(-1, kho.N)
        kq = []
        for k, (fd, n, y, r) in o_f.items():
            p = P[np.minimum(fd, len(P) - 1), n]
            kq.append(round(mae(y, np.where(np.isnan(p), r, p)), 3))
        print(f'{ten:22s} A {kq[0]:.3f}  B {kq[1]:.3f}   {time.time() - t0:.0f}s', flush=True)

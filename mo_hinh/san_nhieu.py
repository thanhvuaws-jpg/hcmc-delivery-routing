"""
QĐ-073: ước lượng SÀN NHIỄU — phần của số đo TomTom không ai đoán trước được (rung giữa các lượt chụp). Chỉ dùng phần HỌC của
fold B (tới 02/12 19:45), không đụng kỳ chấm.

Cách: độ lệch e = r − P1 của một đoạn = phần mượt theo thời gian + nhiễu trắng theo lượt chụp. Hiệp phương sai tự thân ở độ trễ
τ > 0 chỉ còn phần mượt; ngoại suy về τ = 0 được phương sai phần mượt, chênh với phương sai thật là "nugget" = nhiễu. Nhiễu của
TB khung 15 phút đo thẳng trên TB khung. Đổi sang MAE bằng tỉ số MAE / độ lệch chuẩn của chính phần dư (không giả định chuẩn).
Ngoài ra báo sai số khi biết TRƯỚC cả hai khung kề (t − 15 và t + 15 phút): nội suy, dễ hơn hẳn dự báo — mốc thực nghiệm.
"""
import sys

import numpy as np

from kho import O, Kho
from thu_ho_so import ho_so_nhan_qua, loai_ngay

sys.stdout.reconfigure(encoding='utf-8')
kho = Kho('2026-12-02 19:45')
D, N = kho.T // O, kho.N
R = kho.R[:D * O]
P = ho_so_nhan_qua(R.reshape(D, O, N), loai_ngay(kho)[:D], 20, .35, .04, [1, .5]).reshape(-1, N)[:D * O]
a = kho.moc('2026-11-16 00:00')
E = (R - P)[a:]
gio = (np.arange(len(E)) % O) / 4
for ten, m in (('ca ngay', gio >= 0), ('06-20h', (gio >= 6) & (gio < 20)), ('ban dem', (gio >= 22) | (gio < 5))):
    C = []
    for tre in range(0, 9):
        x, y = E[:len(E) - tre], E[tre:]
        ok = ~np.isnan(x) & ~np.isnan(y) & m[:len(x), None]
        C.append(float((x[ok].astype(np.float64) * y[ok]).mean()) * 1e4)
    C = np.array(C)
    ngoai = {'tuyen tinh 1-2': 2 * C[1] - C[2], 'bac hai 1-2-3': 3 * C[1] - 3 * C[2] + C[3]}
    v = E[m][:, ::7]
    v = v[~np.isnan(v)]
    ti = np.abs(v).mean() / v.std()
    print(f'{ten}: phuong sai theo tre (diem^2) {C.round(1)}; MAE/do lech chuan {ti:.3f}')
    for t, c0 in ngoai.items():
        nug = max(C[0] - c0, 0)
        print(f'   nugget ({t}): {nug:.1f} = {100 * nug / C[0]:.0f}% phuong sai -> san MAE ~ {ti * np.sqrt(nug):.2f} diem')
x, y, z = E[:-2], E[1:-1], E[2:]
ok = ~np.isnan(x) & ~np.isnan(y) & ~np.isnan(z)
A = np.stack([x[ok], z[ok]], 1).astype(np.float64)[::5]
b = y[ok].astype(np.float64)[::5]
w = np.linalg.lstsq(A, b, rcond=None)[0]
print(f'noi suy tu hai khung ke (biet ca tuong lai): MAE {100 * np.abs(b - A @ w).mean():.3f}, he so {w.round(2)}')

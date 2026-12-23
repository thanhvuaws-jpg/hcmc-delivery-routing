"""
Kho ma trận (khung 15 phút × đoạn) để thử mô hình nhanh và nhẹ bộ nhớ (QĐ-073).

BangHoc / BangGon dựng bảng dòng × cột: mỗi lần thử mất nhiều phút và nhiều GiB. Ở đây mỗi cột ĐỘNG của tầng vàng là một
ma trận T × N lưu ở đĩa (np.load mmap), cột TĨNH là một bảng N dòng, lịch là một bảng T dòng. Đặc trưng của ô (f, n) tra
thẳng theo chỉ số, nên thêm một đặc trưng mới chỉ là thêm một ma trận.

Tự kiểm (python kho.py --kiem): bộ ô chặt 03/12 → 08/12 phải ra đúng số ô và MAE của mốc LS / hồ sơ đã báo ở QĐ-052
(4.093.134 / 4.083.685 / 4.067.971 ô; LS 6,489 / 6,494 / 6,507; hồ sơ 6,352 / 6,357 / 6,371).

Chạy:  python kho.py [--den 2026-12-22]     dựng lại từ du_lieu/vang (bỏ mọi ngày sau --den)
       python kho.py --chi-r5      chỉ ghép lại r5 (lượt chụp 5 phút), giữ nguyên các ma trận khác
       python kho.py --kiem
Ra:    du_lieu/kho/*.npy, tinh.parquet, lich.parquet (không lên git)
"""
import glob
import os
import sys
import time
import warnings

import numpy as np
import pandas as pd

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
VANG = os.path.join(GOC, 'du_lieu', 'vang')
KHO = os.path.join(GOC, 'du_lieu', 'kho')
DONG = ['r', 'kmh', 'r_thuong', 'r_ha', 'ty_le_dong', 'su_co', 'tre_su_co_s', 'mua_db_0', 'mua_db_1', 'kn_mua_db_1', 'n_chup']
LICH = ['gio_sin', 'gio_cos', 'thu_sin', 'thu_cos', 'cuoi_tuan', 'nghi', 'di_hoc', 'quanh_tet']
TINH = ['loai', 'dai', 'so_lan', 'trung_gian', 'poi_truong_300', 'poi_dai_hoc_300', 'poi_cho_300', 'poi_sieu_thi_300',
        'poi_benh_vien_300', 'poi_tram_bus_300', 'poi_tho_cung_300', 'poi_bai_xe_300', 'de_ngap_mua', 'de_ngap_trieu']
O = 96                          # số khung một ngày
DA_BAO = {15: (4093134, 6.489, 6.352), 30: (4083685, 6.494, 6.357), 60: (4067971, 6.507, 6.371)}


def dung(den=None):
    """Đọc từng tệp ngày, ghi các ma trận. Khung liền mạch 15 phút từ ngày đầu tới hết ngày cuối (thiếu -> NaN)."""
    os.makedirs(KHO, exist_ok=True)
    tep = [t for t in sorted(glob.glob(os.path.join(VANG, '*.parquet')))
           if den is None or os.path.basename(t)[:10] <= den]
    doan = np.unique(np.concatenate([pd.read_parquet(t, columns=['doan'])['doan'].unique() for t in tep]))
    ngay0 = pd.Timestamp(os.path.basename(tep[0])[:10])
    T = ((pd.Timestamp(os.path.basename(tep[-1])[:10]) - ngay0).days + 1) * O
    khung = pd.date_range(ngay0, periods=T, freq='15min')
    M = {c: np.lib.format.open_memmap(os.path.join(KHO, f'{c}.npy'), 'w+', np.float32, (T, len(doan))) for c in DONG}
    for m in M.values():
        m[:] = np.nan
    lich = pd.DataFrame(np.nan, index=khung, columns=LICH)
    tinh = pd.DataFrame(index=doan, columns=TINH, dtype=object)
    for t in tep:
        d = pd.read_parquet(t, columns=['khung', 'doan', *DONG, *LICH, *TINH])
        f = ((d['khung'] - ngay0) // pd.Timedelta(minutes=15)).to_numpy()
        n = np.searchsorted(doan, d['doan'].to_numpy())
        a, b = f.min() // O * O, (f.max() // O + 1) * O
        for c in DONG:
            ngay = np.full((b - a, len(doan)), np.nan, np.float32)
            ngay[f - a, n] = d[c].to_numpy(dtype=np.float32, na_value=np.nan)
            M[c][a:b] = ngay
        l1 = d.drop_duplicates('khung').set_index('khung')[LICH].astype(float)
        lich.loc[l1.index] = l1
        s1 = d.drop_duplicates('doan').set_index('doan')[TINH]
        tinh.loc[s1.index] = s1.astype(object)
        del d
    for m in M.values():
        m.flush()
    tinh['loai'] = tinh['loai'].astype(str).astype('category')
    for c in TINH[1:]:
        tinh[c] = tinh[c].astype(float).astype(np.float32)
    lich.index.name, tinh.index.name = 'khung', 'doan'
    lich.reset_index().to_parquet(os.path.join(KHO, 'lich.parquet'), index=False)
    tinh.reset_index().to_parquet(os.path.join(KHO, 'tinh.parquet'), index=False)
    print(f'kho: {T} khung x {len(doan)} doan, {khung[0]} -> {khung[-1]}, {len(tep)} ngay')


def dung_r5():
    """r từng lượt chụp 5 phút, (3T, N) float16, từ các tệp gom ngày của vang.py. Chạy SAU dung() (cùng danh sách đoạn, cùng khung).
    Đối chiếu: TB ba lượt của mỗi khung phải bằng r của kho."""
    lich, doan = pd.read_parquet(os.path.join(KHO, 'lich.parquet')), pd.read_parquet(os.path.join(KHO, 'tinh.parquet'))['doan']
    khung, doan = pd.DatetimeIndex(lich['khung']), doan.to_numpy()
    R = np.load(os.path.join(KHO, 'r.npy'), mmap_mode='r')
    M = np.lib.format.open_memmap(os.path.join(KHO, 'r5.npy'), 'w+', np.float16, (3 * len(khung), len(doan)))
    M[:] = np.nan
    lech = 0.0
    for a in range(0, len(khung), O):
        tep = os.path.join(GOC, 'du_lieu', 'bac', 'gom_ngay', f'{khung[a]:%Y-%m-%d}.npz')
        with np.load(tep) as z:
            cot = np.searchsorted(doan, z['doan'])
            co = (cot < len(doan)) & (doan[np.minimum(cot, len(doan) - 1)] == z['doan'])
            M[3 * a:3 * (a + O), cot[co]] = z['r5'][:, co]
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            tb = np.nanmean(M[3 * a:3 * (a + O)].astype(np.float32).reshape(O, 3, -1), 1)
        m = ~np.isnan(R[a:a + O])
        if (np.isnan(tb) & m).any():
            raise ValueError(f'r5 thieu so do ma kho co: {khung[a]}')
        lech = max(lech, float(np.abs(tb - R[a:a + O])[m].max()))
    M.flush()
    print(f'r5: {M.shape}, lech lon nhat voi r {lech:.5f}')
    if lech > 0.001:
        raise ValueError('r5 khong khop r')


class Kho:
    def __init__(self, cuoi=None):
        """cuoi: bỏ hẳn mọi khung SAU mốc này, kể cả khi làm nhãn (không đụng phần giữ kín)."""
        lich = pd.read_parquet(os.path.join(KHO, 'lich.parquet'))
        self.khung = pd.DatetimeIndex(lich['khung'])
        T = len(lich) if cuoi is None else int(self.khung.searchsorted(pd.Timestamp(cuoi), side='right'))
        self.khung, self.T = self.khung[:T], T
        self.lich = lich.iloc[:T]
        self.tinh = pd.read_parquet(os.path.join(KHO, 'tinh.parquet'))
        self.doan, self.N = self.tinh['doan'].to_numpy(), len(self.tinh)
        self.R = np.array(self.doc('r'))
        self.o = np.asarray(self.khung.hour * 4 + self.khung.minute // 15)
        self.thu = np.asarray(self.khung.dayofweek)
        self.ngay = np.arange(T) // O

    def doc(self, cot, lan=1):
        """lan: số dòng mỗi khung của ma trận (r5: 3 lượt chụp một khung)."""
        return np.load(os.path.join(KHO, f'{cot}.npy'), mmap_mode='r')[:self.T * lan]

    def moc(self, t):
        """Chỉ số khung của mốc thời gian t (khung cuối ≤ t)."""
        return int(self.khung.searchsorted(pd.Timestamp(t), side='right')) - 1

    def o_cham(self, dau, cuoi, h):
        """Bộ ô chặt: khung trong [dau, cuoi], giờ đích ≤ cuoi, có r và có nhãn. Trả (f, n) xếp theo khung, đoạn."""
        k, a, b = h // 15, self.moc(dau), self.moc(cuoi)
        co = ~np.isnan(self.R)
        f, n = np.nonzero(co[a:b - k + 1] & co[a + k:b + 1])
        return f + a, n


def mae(y, du):
    return float(np.abs(np.asarray(y, np.float64) - np.asarray(du, np.float64)).mean() * 100)


def tb_nhom(R, cat, nhom, so_nhom):
    """Tổng và số mẫu của R[:cat] theo nhóm (nhom: chỉ số nhóm của từng khung) -> (so_nhom, N)."""
    co = ~np.isnan(R[:cat])
    gt = np.where(co, R[:cat], 0).astype(np.float64)
    tong, dem = np.zeros((so_nhom, R.shape[1])), np.zeros((so_nhom, R.shape[1]))
    for g in range(so_nhom):
        m = nhom[:cat] == g
        tong[g], dem[g] = gt[m].sum(0), co[m].sum(0)
    return tong, dem


def moc_ls(kho, cat):
    """Mốc LS của tiêu chí (LichSu): TB theo (đoạn, thứ, ô), thiếu -> (NT/CT, ô) -> ô. Trả hàm (f đích, n) -> dự báo."""
    b = []
    for nh, s in ((kho.thu * O + kho.o, 7 * O), ((kho.thu >= 5) * O + kho.o, 2 * O), (kho.o, O)):
        t, d = tb_nhom(kho.R, cat, nh, s)
        with np.errstate(invalid='ignore', divide='ignore'):
            b.append((nh, np.where(d > 0, t / d, np.nan)))
    def tra(f, n):
        du = np.full(len(f), np.nan)
        for nh, B in b:
            thieu = np.isnan(du)
            du[thieu] = B[nh[f[thieu]], n[thieu]]
        return du
    return tra, b[1]


def kiem():
    kho = Kho('2026-12-08 23:45')
    cat = kho.moc('2026-12-02 19:45') + 1
    ls, (nh, hs) = moc_ls(kho, cat)
    dat = True
    for h, (so, m_ls, m_hs) in DA_BAO.items():
        f, n = kho.o_cham('2026-12-03 00:00', '2026-12-08 23:45', h)
        k = h // 15
        y, r = kho.R[f + k, n], kho.R[f, n]
        d1, d2 = ls(f + k, n), hs[nh[f + k], n]
        d1, d2 = np.where(np.isnan(d1), r, d1), np.where(np.isnan(d2), r, d2)
        a, b = round(mae(y, d1), 3), round(mae(y, d2), 3)
        ok = len(f) == so and abs(a - m_ls) < 0.0015 and abs(b - m_hs) < 0.0015
        dat &= ok
        print(f'{h} phut: {len(f):,} o (da bao {so:,}), LS {a} ({m_ls}), ho so {b} ({m_hs}) -> {"KHOP" if ok else "LECH"}')
    print('TU KIEM', 'DAT' if dat else 'KHONG DAT')
    return dat


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    t0 = time.time()
    if '--kiem' in sys.argv:
        sys.exit(0 if kiem() else 1)
    if '--chi-r5' not in sys.argv:
        dung(sys.argv[sys.argv.index('--den') + 1] if '--den' in sys.argv else None)
    dung_r5()
    print(f'{time.time() - t0:.0f} s')

"""
Đưa dự báo r theo ĐOẠN xuống từng CẠNH cho bộ tìm đường (QĐ-075):

    r cạnh(khe j) = dự báo đoạn + S + λ_j × (TB 3 lượt chụp cuối của cạnh − r đoạn lúc này − S)

  S   : nét riêng thường lệ của cạnh so với đoạn chứa nó, theo giờ (TB SO_NGAY ngày trước ngày đang xét; chỉ nhìn quá khứ).
  λ_j : phần độ lệch lúc này còn giữ được tới khe j (0–15, 15–30, 30–45, 45–60 phút sau lúc đi).
Cạnh không thuộc đoạn có dự báo giữ giá trị nền (lượt chụp lúc đi, không đo thì hồ sơ giờ).
"""
import glob
import os

import numpy as np
import pandas as pd

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
BAC = os.path.join(GOC, 'du_lieu', 'bac')
LAM = (.6, .3, .2, .2)                       # chọn trên 28/11, 01/12, 04/12, 06/12 (note/CAI_TIEN_MO_HINH.md mục 19)
SO_NGAY = 14
R_SAN = 0.1


def gom_doan(canh, muc, dai, phu, cot, N):
    """r từng đoạn của một lượt chụp: TB theo dài × phần mở (như xu_ly/vang.gom_ngay)."""
    w, n = dai[canh] * phu / 100, cot[canh]
    t, s = np.bincount(n, muc / 100 * w, N + 1)[:N], np.bincount(n, w, N + 1)[:N]
    return np.where(s > 0, t / np.where(s > 0, s, 1), np.nan)


class DuBaoCanh:
    def __init__(self, ngay, nho=None):
        """nho: thư mục giữ bảng S của ngày (dựng lại mất ~15 giây)."""
        self.ngay = pd.Timestamp(ngay).normalize()
        cd = pd.read_parquet(os.path.join(BAC, 'canh_doan.parquet'), columns=['chi_so', 'doan']).sort_values('chi_so')['doan'].to_numpy()
        self.dai = pd.read_parquet(os.path.join(BAC, 'canh_tinh.parquet'), columns=['dai'])['dai'].to_numpy(np.float64)
        self.n, self.cd = len(cd), cd
        tep = os.path.join(nho, f'net_canh_{self.ngay:%Y-%m-%d}.npz') if nho else None
        if tep and os.path.exists(tep):
            with np.load(tep) as z:
                self.doan, self.canh, self.S = z['doan'], z['canh'], z['S'].astype(np.float32)
        else:
            self._dung()
            if tep:
                np.savez(tep + '.tam.npz', doan=self.doan, canh=self.canh, S=self.S.astype(np.float16))
                os.replace(tep + '.tam.npz', tep)
        self.vt = np.searchsorted(self.doan, cd[self.canh])        # cạnh thứ i của self.canh thuộc đoạn thứ vt[i]

    @classmethod
    def gan_nhat(cls, ngay, nho, toi_da=10):
        """Bảng S đã lưu của ngày gần nhất ≤ `ngay` (S đổi rất chậm); None nếu không có trong toi_da ngày. API dùng: không tự dựng."""
        ngay = pd.Timestamp(ngay).normalize()
        for i in range(toi_da + 1):
            d = ngay - pd.Timedelta(days=i)
            if os.path.exists(os.path.join(nho, f'net_canh_{d:%Y-%m-%d}.npz')):
                return cls(d, nho)
        return None

    def _dung(self):
        tep = [t for t in sorted(glob.glob(os.path.join(BAC, 'tomtom_canh', '*.parquet')))
               if os.path.basename(t)[:10] < f'{self.ngay:%Y-%m-%d}'][-SO_NGAY:]
        tong, dem, co_doan = np.zeros((24, self.n), np.float32), np.zeros((24, self.n), np.float32), np.zeros(int(self.cd.max()) + 1, bool)
        for t in tep:
            s = pd.read_parquet(t, columns=['khung', 'chi_so', 'muc', 'phu'])
            s = s[s['phu'] > 0]
            i, gio, d = s['chi_so'].to_numpy(), s['khung'].dt.hour.to_numpy(), self.cd[s['chi_so'].to_numpy()]
            r, w = s['muc'].to_numpy(np.float64) / 100, self.dai[i] * s['phu'].to_numpy() / 100
            luot = ((s['khung'] - s['khung'].min()) // pd.Timedelta(minutes=5)).to_numpy()
            co_doan[d[d >= 0]] = True
            m = len(co_doan)
            k = luot * m + np.where(d >= 0, d, 0)
            tu, ts = np.bincount(k, r * w), np.bincount(k, w)
            lech = np.where(d >= 0, r - tu[k] / np.maximum(ts[k], 1e-9), 0)
            tong += np.bincount(gio * self.n + i, lech, 24 * self.n).reshape(24, self.n).astype(np.float32)
            dem += np.bincount(gio * self.n + i, minlength=24 * self.n).reshape(24, self.n).astype(np.float32)
        self.doan = np.flatnonzero(co_doan)
        self.canh = np.flatnonzero((dem.sum(0) > 0) & (self.cd >= 0))
        self.S = np.where(dem > 0, tong / np.maximum(dem, 1), 0)[:, self.canh]

    def khe(self, luc, nen, ba_luot, doan, r_doan, du):
        """
        (4, n) r từng cạnh theo khe sau lúc `luc`. nen: (n,) nền; ba_luot: (3, n) r cạnh ba lượt chụp cuối (NaN = không đo);
        doan: mã đoạn của r_doan và du; r_doan: r đoạn TB ba lượt; du: {15, 30, 60: r dự báo đoạn}.
        """
        import warnings
        cot = np.searchsorted(doan, self.doan[self.vt])
        co = (cot < len(doan)) & (doan[np.minimum(cot, len(doan) - 1)] == self.doan[self.vt])
        cot = np.minimum(cot, len(doan) - 1)
        with warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            m = np.nanmean(ba_luot[:, self.canh], 0)
        ra = np.repeat(np.asarray(nen, np.float32)[None], 4, 0)
        for j, d in enumerate((du[15], du[30], (du[30] + du[60]) / 2, du[60])):
            S = self.S[(pd.Timestamp(luc) + pd.Timedelta(minutes=15 * j + 7)).hour]
            lech = m - r_doan[cot] - S
            v = d[cot] + S + LAM[j] * np.where(np.isnan(lech), 0, lech)
            tot = co & ~np.isnan(v)
            ra[j, self.canh[tot]] = v[tot]
        return np.clip(ra, R_SAN, 1)

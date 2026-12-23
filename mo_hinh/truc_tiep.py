"""
Dự báo TRỰC TIẾP mỗi lượt chụp 5 phút (QĐ-073): cùng đặc trưng với dac_trung_kho.DacTrung nhưng tính tăng dần.

  Ban đêm (Dem)    : từ kho các ngày trước ngày D tính sẵn hồ sơ trung bình / phân vị của ngày D (và 5 ô đầu ngày D+1), phần lệch
                     của D−1, D−2, D−3, D−7, trạng thái trung bình mũ, hàng xóm. Ghi một tệp npz.
  Mỗi lượt chụp    : `them(luc, r)` với r (N,) của lượt chụp; cập nhật rồi `du_bao(h)` trả r dự báo của mọi đoạn.
  Khung lăn        : khung = 3 lượt chụp gần nhất [τ−10, τ−5, τ]. Có ba pha (τ kết thúc ở phút 10 / 15 / 20 của khung 15 phút), mỗi pha
                     giữ trạng thái riêng nên nhịp 15 phút giữa hai khung liên tiếp của một pha đúng như lúc học. Pha 0 trùng hệt
                     khung của kho (kiem_thu/test_truc_tiep.py so từng ô); pha 1, 2 lấy hồ sơ nội suy giữa hai ô 15 phút.

Chỗ khác bản dựng trọn, cố ý: từ 23:00 giờ đích rơi sang ngày D+1, hồ sơ của mấy ô đó tính từ các ngày < D (chưa có ngày D).
"""
import glob
import os

import numpy as np
import pandas as pd
import scipy.sparse as sp

from kho import GOC, LICH, O, TINH

from bien_doan import BIEN, bien_doan

NUA = {'e_mu_2': 2, 'e_mu_6': 6, 'e_mu_24': 24, 'e_mu_192': 192}
DU = 5                              # số ô của ngày D+1 giữ thêm (tầm 60 phút = 4 ô, cộng 1 để nội suy)
CU = {'hom_qua': 1, 'hom_kia': 2, 'ba_ngay': 3, 'tuan_truoc': 7}


def noi_suy(M, s):
    """Dòng s (có thể lẻ) của M: nội suy thẳng giữa hai ô kề; ô kề trống thì dùng ô kia."""
    i = int(np.floor(s + 1e-9))
    w = np.float32(s - i)
    if w < 1e-6:
        return M[i].astype(np.float32)
    a, b = M[i].astype(np.float32), M[i + 1].astype(np.float32)
    return np.where(np.isnan(a), b, np.where(np.isnan(b), a, a * (1 - w) + b * w))


class Dem:
    """Trạng thái đầu ngày D. dung() cần kho; doc() nạp tệp đã ghi."""

    @staticmethod
    def dung(kho, ngay, doan_f, tep=None):
        """kho: mọi khung < ngày D (khung sau bị bỏ). doan_f: thống kê từng đoạn đã đóng băng cùng mô hình."""
        from dac_trung_kho import ma_tran_ke
        from thu_ho_so import ho_so_nhan_qua, loai_ngay_lich, phan_vi_mot_ngay
        ngay = pd.Timestamp(ngay).normalize()
        D = (ngay - kho.khung[0]).days
        N, co = kho.N, min(D * O, kho.T)
        R3 = np.full((D + 2, O, N), np.nan, np.float32)            # ngày D, D+1 để trống: hồ sơ chỉ lấy từ các ngày < D
        R3.reshape(-1, N)[:co] = kho.R[:co]
        loai = loai_ngay_lich(pd.date_range(kho.khung[0], periods=D + 2))
        ho_so = lambda A, *a: ho_so_nhan_qua(A, loai, *a)
        P = {'p1': ho_so(R3, 20, .35, .04, [1, .5]), 'p2': ho_so(R3, 1e6, 1, 0, [1]), 'p3': ho_so(R3, 1e6, 0, 0, [1])}
        P['dao_dong'] = np.sqrt(np.maximum(ho_so((R3 - P['p1']) ** 2, 1e6, .5, .1, [1, .5]), 0))
        E = (R3 - P['p1']).reshape(-1, N)
        lay = lambda M: M.reshape(-1, N)[D * O:(D + 1) * O + DU].astype(np.float16)
        z = {f'P_{t}': lay(M) for t, M in P.items()}
        z['P1_cu'] = P['p1'].reshape(-1, N)[D * O - 1].astype(np.float16)      # ô cuối của hồ sơ ngày D−1
        del P
        for ten, ts in (('', (30, .2, .02, (1, .8, .5), (.1, .25, .5, .75, .9))), ('_gan', (7, .35, .05, (1, .8, .5), (.5,)))):
            hai = [phan_vi_mot_ngay(R3, loai, d, *ts) for d in (D, D + 1)]
            for j, q in enumerate(ts[4]):
                z[f'P_q{round(100 * q)}{ten}'] = np.concatenate([hai[0][j], hai[1][j][:DU]])
        for t, k in CU.items():
            z[f'E_{t}'] = E[(D - k) * O:(D - k + 1) * O + DU].astype(np.float16)
        # Trạng thái trung bình mũ tới hết ngày D−1.
        co_e = ~np.isnan(E[:D * O])
        for t, nua in NUA.items():
            g, a, b = 0.5 ** (1 / nua), np.zeros(N, np.float32), np.zeros(N, np.float32)
            for i in range(max(0, D * O - 40 * nua), D * O):
                a, b = a * g + np.where(co_e[i], E[i], 0), b * g + co_e[i]
            z[f'mu_{t}'] = np.stack([a, b])
        r5 = np.full((3 * O, N), np.nan, np.float32)               # lượt chụp 5 phút của ngày D−1
        if co == D * O:
            r5[:] = np.asarray(kho.doc('r5', 3)[3 * (D - 1) * O:3 * D * O]).reshape(3 * O, N)
        z['r5_cuoi'] = r5[-40:].astype(np.float16)
        z['R_cuoi'] = R3.reshape(-1, N)[D * O - 9:D * O].astype(np.float32)
        for t, W in ma_tran_ke(kho).items():
            i, j = np.nonzero(W.cpu().numpy())
            w = sp.csr_matrix((np.ones(len(i), np.float32), (i, j)), (N, N))
            z[f'W_{t}_i'], z[f'W_{t}_p'] = w.indices.astype(np.int16 if N < 32000 else np.int32), w.indptr.astype(np.int32)
        z.update({f'F_{t}': v for t, v in doan_f.items()})
        for t in TINH:
            v = kho.tinh[t]
            z[f'T_{t}'] = (v.cat.codes if t == 'loai' else v).to_numpy(np.float32)
        z['ngay'], z['doan'] = str(ngay.date()), kho.doan
        if tep:
            np.savez(tep + '.tam.npz', **z)
            os.replace(tep + '.tam.npz', tep)
        return z

    @staticmethod
    def doc(tep):
        with np.load(tep) as z:
            return {k: z[k] for k in z.files}


def lich_khung(t, lich_ngay):
    """Đặc trưng lịch của khung bắt đầu lúc t. lich_ngay: dòng của bảng lịch cho ngày đó."""
    gio, thu = t.hour + t.minute / 60, t.dayofweek
    return {'gio_sin': np.sin(2 * np.pi * gio / 24), 'gio_cos': np.cos(2 * np.pi * gio / 24), 'thu_sin': np.sin(2 * np.pi * thu / 7),
            'thu_cos': np.cos(2 * np.pi * thu / 7), **{c: float(lich_ngay[c]) for c in ('cuoi_tuan', 'nghi', 'di_hoc', 'quanh_tet')}}


class Tui:
    """Các mô hình của một tầm trong <thư mục>: <tầm>.json (thêm <tầm>_2.json… thì lấy trung bình, dong_goi.py --phan=) cho phần chênh so với gốc;
    <tầm>_trong.json (nếu có) cho xác suất đường trống hẳn P(r đích = 1): P > 0,5 thì dự báo 1 (CAI_TIEN mục 24)."""

    def __init__(self, thu_muc, h):
        tep = [os.path.join(thu_muc, f'{h}.json')] + sorted(glob.glob(os.path.join(thu_muc, f'{h}_[0-9].json')))
        self.ds = [MoHinh(t) for t in tep]
        self.ten = self.ds[0].ten
        tep = os.path.join(thu_muc, f'{h}_trong.json')
        self.trong = MoHinh(tep) if os.path.exists(tep) else None
        assert all(m.ten == self.ten for m in self.ds + [self.trong] * (self.trong is not None))

    def __call__(self, X):
        return sum(m(X) for m in self.ds) / len(self.ds)


class MoHinh:
    """Mô hình cây đã đóng gói (dong_goi.py): .json của XGBoost hoặc .txt của LightGBM."""

    def __init__(self, tep):
        self.xgb = tep.endswith('.json')
        if self.xgb:
            import xgboost
            self.m = xgboost.Booster(model_file=tep)
            self.m.set_param({'device': 'cpu'})
            self.ten = self.m.feature_names
        else:
            import lightgbm
            self.m = lightgbm.Booster(model_file=tep)
            self.ten = self.m.feature_name()

    def __call__(self, X):
        return self.m.inplace_predict(X, validate_features=False) if self.xgb else self.m.predict(X)


class Pha:
    """Trạng thái của một pha (dãy khung cách nhau 15 phút)."""

    def __init__(self, z):
        self.R = [*z['R_cuoi'].copy()]
        self.mu = {t: z[f'mu_{t}'].copy() for t in NUA}


class TrucTiep:
    def __init__(self, z, lich_ngay, mo_hinh=None):
        """z: Dem; lich_ngay: dòng lịch của ngày D; mo_hinh: {15 / 30 / 60: MoHinh}."""
        self.z, self.lich, self.mh = z, lich_ngay, mo_hinh or {}
        self.ngay, self.N = pd.Timestamp(str(z['ngay'])), len(z['doan'])
        self.W = {}
        for t in ('noi', 'g400', 'g1000', 'g3000', 'loai'):
            i, p = z[f'W_{t}_i'], z[f'W_{t}_p']
            self.W[t] = sp.csr_matrix((np.ones(len(i), np.float32), i.astype(np.int32), p), (self.N, self.N))
        self.r5 = [*z['r5_cuoi'].astype(np.float32)]               # 40 lượt chụp gần nhất
        self.pha = [Pha(z) for _ in range(3)]
        self.E_nay = np.full((O + DU, self.N), np.nan, np.float32)      # phần lệch hôm nay theo ô 15 phút (pha 0)
        self.luot = -1                                             # số thứ tự lượt chụp trong ngày (0 = 00:00)
        self.t5 = np.stack([np.zeros(self.N, np.float32)] * 2)     # trung bình mũ ngắn theo lượt
        g = 0.5 ** 0.5
        for r in self.r5:
            co = ~np.isnan(r)
            self.t5 = self.t5 * np.float32(g) + np.stack([np.where(co, r, 0), co])
        self.yen = np.zeros(self.N, np.float32)
        for a, b in zip(self.r5[:-1], self.r5[1:]):
            self._dem_yen(a, b)

    def _dem_yen(self, a, b):
        with np.errstate(invalid='ignore'):
            self.yen = np.where(np.abs(b - a) < 1e-3, np.minimum(self.yen + 1, 12), 0)

    def them(self, luc, r):
        """Nhận lượt chụp lúc `luc` (đầu khung 5 phút), r (N,) với NaN = không đo được. Lượt chụp bị sót được chèn trống."""
        i = int((pd.Timestamp(luc) - self.ngay) // pd.Timedelta(minutes=5))
        if not self.luot < i < 3 * O:
            raise ValueError(f'lượt chụp {luc} không nối tiếp trạng thái ngày {self.ngay:%d/%m/%Y} (đang ở lượt {self.luot})')
        for j in range(self.luot + 1, i + 1):
            self._mot_luot(j, np.asarray(r).astype(np.float16).astype(np.float32) if j == i else np.full(self.N, np.nan, np.float32))

    def _mot_luot(self, j, r):
        self._dem_yen(self.r5[-1], r)
        self.r5 = self.r5[1:] + [r]
        co = ~np.isnan(r)
        self.t5 = self.t5 * np.float32(0.5 ** 0.5) + np.stack([np.where(co, r, 0), co])
        self.luot = j
        if j < 2:                                                  # khung lăn còn vắt sang hôm trước: chờ đủ ba lượt của hôm nay
            return
        ba = np.stack(self.r5[-3:])
        dem = (~np.isnan(ba)).sum(0)
        R = np.where(dem > 0, np.nansum(ba, 0) / np.maximum(dem, 1), np.nan).astype(np.float32)
        s = (j - 2) / 3                                            # ô (có thể lẻ) của khung bắt đầu ở lượt j − 2
        p = self.pha[(j - 2) % 3]
        E = R - noi_suy(self.z['P_p1'], s)
        p.R = p.R[1:] + [R]
        co = ~np.isnan(E)
        for t, nua in NUA.items():
            p.mu[t] = p.mu[t] * np.float32(0.5 ** (1 / nua)) + np.stack([np.where(co, E, 0), co])
        if (j - 2) % 3 == 0:
            self.E_nay[(j - 2) // 3] = E
        self.s, self.p, self.E = s, p, E

    @staticmethod
    def _ty(tm):
        return np.where(tm[1] > 0.05, tm[0] / np.maximum(tm[1], 1e-6), np.nan).astype(np.float32)

    def _hang_xom(self, e, t):
        co = ~np.isnan(e)
        tong, m = self.W[t] @ np.where(co, e, 0).astype(np.float32), self.W[t] @ co.astype(np.float32)
        return np.where(m > 0, tong / np.maximum(m, 1), np.nan).astype(np.float32)

    def chung(self):
        """Các đặc trưng không phụ thuộc tầm dự báo."""
        z, p, s, E = self.z, self.p, self.s, self.E
        P1 = noi_suy(z['P_p1'], s)
        R = p.R[-1]
        c = {'r': R, **{f'r_{k}': p.R[-1 - k] for k in (1, 2, 4, 8)}}
        import warnings
        with np.errstate(all='ignore'), warnings.catch_warnings():
            warnings.simplefilter('ignore', RuntimeWarning)
            c['r_tb_1h'] = np.nanmean(p.R[-4:], 0)
            c['r_sd_1h'] = np.nanstd(p.R[-4:], 0)
            d = np.abs(np.diff(np.stack(self.r5[-7:]), axis=0))
            c['l5_rung'] = np.nanmean(d, 0)
        c['e'] = E
        c.update({t: self._ty(p.mu[t]) for t in NUA})
        for j in range(3):
            c[f'l5_{j}'] = self.r5[j - 3] - P1
        # Hai lượt cuối của khung trước so với hồ sơ ở ô của khung trước.
        P0 = noi_suy(np.concatenate([z['P1_cu'][None], z['P_p1'][:2]]) if s < 1 else z['P_p1'], s if s < 1 else s - 1)
        c['l5_t1'], c['l5_t2'] = self.r5[-4] - P0, self.r5[-5] - P0
        c['l5_yen'] = self.yen
        c['l5_cuoi_tru_tb'] = self.r5[-1] - R
        c['l5_mu'] = self._ty(self.t5) - P1
        for t in self.W:
            c[f'e_{t}'] = self._hang_xom(E, t)
        for t in ('noi', 'g1000'):
            c[f'e2_{t}'] = self._hang_xom(c['e_mu_6'], t)
        c['chung'] = np.float32(np.nanmean(E)) if (~np.isnan(E)).any() else np.float32(np.nan)
        c.update({t[2:]: v for t, v in z.items() if t.startswith('F_') and not t.startswith(('F_rho_', 'F_hs_'))})
        c.update({t[2:]: v for t, v in z.items() if t.startswith('T_')})
        c.update(lich_khung(self.ngay + pd.Timedelta(minutes=15 * s), self.lich))
        self._q0, self._p0 = noi_suy(z['P_q50'], s), P1
        return c

    def _e_cu(self, t, s):
        M = self.z[f'E_{t}']
        if t == 'hom_qua' and s >= O - 1:                          # giờ đích đã sang ngày D+1: "hôm qua" của nó là hôm nay
            M = np.concatenate([M[:O], self.E_nay[:DU]])
        return noi_suy(M, s)

    def X(self, h, ten, c=None):
        """Bảng đặc trưng (N, len(ten)) theo đúng thứ tự cột của mô hình; kèm gốc của dự báo."""
        c = dict(c or self.chung())
        s, z = self.s + h / 15, self.z
        q50 = noi_suy(z['P_q50'], s)
        for t in z:
            if t.startswith('P_'):
                c[f'{t[2:]}_dich'] = noi_suy(z[t], s) - (0 if t in ('P_q50', 'P_dao_dong') else q50)
        c['q50_tru_r'], c['q50_doi'] = q50 - c['r'], q50 - self._q0
        c['p1_doi'] = noi_suy(z['P_p1'], s) - self._p0
        cu = {t: self._e_cu(t, s) for t in CU}
        for t in ('hom_qua', 'hom_kia', 'tuan_truoc'):
            c[f'e_{t}_dich'] = cu[t]
        ba = np.stack([cu['hom_qua'], cu['hom_kia'], cu['ba_ngay']])
        dem = (~np.isnan(ba)).sum(0)
        c['e_3ngay_dich'] = np.where(dem > 0, np.nansum(ba, 0) / np.maximum(dem, 1), np.nan)
        c[f'rho_{h}'] = z[f'F_rho_{h}']
        c['e_rho'] = c['e'] * c[f'rho_{h}']
        c['o_dich'] = s
        if f'F_hs_{h}' in z:                                       # hồi quy riêng từng đoạn
            b = bien_doan({t: np.nan_to_num(c[t]) for t in BIEN}, self.s / 4)
            c['hq_tb'], c['hq_tv'] = (sum(x * w for x, w in zip(b, hs.T)) for hs in z[f'F_hs_{h}'])
        X = np.empty((self.N, len(ten)), np.float32)
        for j, t in enumerate(ten):
            X[:, j] = c[t]
        return X, np.where(np.isnan(q50), c['r'], q50)

    def du_bao(self):
        """{tầm: r dự báo (N,)} cho khung lăn hiện tại; đoạn hiện không đo được để NaN."""
        c, ra = self.chung(), {}
        for h, m in self.mh.items():
            X, g = self.X(h, m.ten, c)
            q = np.clip(g + m(X), 0, 1)
            if getattr(m, 'trong', None) is not None:
                q = np.where(m.trong(X) > .5, 1, q)
            ra[h] = np.where(np.isnan(c['r']), np.nan, q).astype(np.float32)
        return ra


def lich_ngay(ngay):
    """Dòng lịch của một ngày, từ bảng lịch của tầng bạc."""
    l = pd.read_parquet(os.path.join(GOC, 'du_lieu', 'bac', 'lich.parquet')).set_index('ngay')
    return l.loc[pd.Timestamp(ngay).normalize()]


assert set(('cuoi_tuan', 'nghi', 'di_hoc', 'quanh_tet')) <= set(LICH)

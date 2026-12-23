"""
Đặc trưng dựng từ kho ma trận (kho.py, QĐ-073). Mọi giá trị ở khung t chỉ dùng số đo có tới t.

  Nền        : r hiện tại và trễ, TB / độ lệch 1 giờ, hôm qua, tuần trước (cả ở giờ đích), lân cận, sự cố, mưa, lịch, tĩnh.
  Hồ sơ      : bốn hồ sơ NHÂN QUẢ (ngày D chỉ dùng các ngày < D): P1 trộn cùng thứ / cùng loại ngày + ngày gần nặng hơn +
               mượt ô kề; P2 NT / CT; P3 theo thứ; độ dao động lịch sử ở giờ đích.
  Phân vị    : hồ sơ 10 / 25 / 50 / 75 / 90% có trọng số (thu_ho_so.phan_vi_nhan_qua); trung vị là GỐC của dự báo.
  Độ lệch    : e = r − P1 ở t và trễ; TB lệch 1 h, 3 h, cả ngày; lệch hôm qua / 3 ngày gần nhất ở giờ đích.
  Không gian : TB độ lệch của đoạn nối trực tiếp, trong 400 m, 1 km, 3 km, cả thành phố, cùng loại đường.
  Lượt 5 phút : ba lượt chụp của khung t, lượt cuối so với TB khung, độ rung, TB mũ ngắn (TomTom rung mạnh giữa hai lượt).
  VAR hạt nhân: hồi quy ridge toàn mạng e(t+h) theo e(t), e(t−1), e(t−4) của MỌI đoạn, giải ở dạng đối ngẫu (khung × khung).
               Dòng học lấy dự báo NGOÀI PHẦN (chia theo khối ngày) để không tự chấm mình.
"""
import numpy as np
import pandas as pd
import torch

from bien_doan import BIEN, bien_doan
from kho import GOC, LICH, O, TINH
from thu_ho_so import ho_so_nhan_qua, loai_ngay, phan_vi_nhan_qua

TB = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
BAC = GOC + '/du_lieu/bac/'


def lui(M, k):
    ra = np.full_like(M, np.nan)
    ra[k:] = M[:-k] if k else M
    return ra


def tb_sd_1h(R, lo=384):
    """TB và độ lệch chuẩn của r ở t, t − 1, t − 2, t − 3 (bỏ NaN), tính theo khúc khung cho đỡ RAM -> hai ma trận float16."""
    T, N = R.shape
    tb, sd = np.empty((T, N), np.float16), np.empty((T, N), np.float16)
    for a in range(0, T, lo):
        b = min(a + lo, T)
        x = np.full((4, b - a, N), np.nan, R.dtype)
        for s in range(4):
            x[s, max(s - a, 0):] = R[max(a - s, 0):b - s]
        tb[a:b], sd[a:b] = np.nanmean(x, 0).astype(np.float32), np.nanstd(x, 0).astype(np.float32)
    return tb, sd


def do_rung(phang, lo=384):
    """TB |chênh hai lượt chụp liền nhau| của sáu lượt trong khung t và t − 1 (30 phút), theo khúc khung -> (T, N) float16.
    phang: (3T, N). Bản tính cả khối một lần cần thêm ~2,5 GB RAM ở 56 ngày (23/12: máy hết RAM giữa chừng)."""
    T, N = len(phang) // 3, phang.shape[1]
    ra = np.empty((T, N), np.float16)
    for a in range(0, T, lo):
        b = min(a + lo, T)
        s = max(3 * (a - 1) - 1, 0)                                # hàng đầu của khúc; d[i] = |lượt s + 1 + i − lượt s + i|
        d = np.abs(np.diff(phang[s:3 * b].astype(np.float64), axis=0)).astype(np.float32)
        x = np.full((6, b - a, N), np.nan, np.float32)
        for q in range(6):                                         # q 0..2: ba lượt của khung t; 3..5: ba lượt của khung t − 1
            hang = 3 * (np.arange(a, b) - q // 3) + q % 3 - s - 1
            co = hang >= 0
            x[q, co] = d[hang[co]]
        ra[a:b] = np.nanmean(x, 0)
    return ra


def toa_do(kho):
    """Tâm (x, y) mét và hai đầu nút của từng đoạn trong kho."""
    cd = pd.read_parquet(BAC + 'canh_doan.parquet', columns=['doan'])['doan'].to_numpy()
    t = pd.read_parquet(BAC + 'canh_tinh.parquet', columns=['x_m', 'y_m'])
    xy = t.groupby(cd).mean().reindex(kho.doan)
    d = pd.read_parquet(BAC + 'doan.parquet', columns=['doan', 'u_dau', 'v_cuoi']).set_index('doan').loc[kho.doan]
    return xy.to_numpy(np.float32), d['u_dau'].to_numpy(), d['v_cuoi'].to_numpy()


def ma_tran_ke(kho):
    """{tên: ma trận N × N 0/1 trên GPU}: noi (chung nút), g400 / g1000 / g3000 (bán kính mét), loai (cùng loại đường, 3 km)."""
    xy, u, v = toa_do(kho)
    X = torch.tensor(xy, device=TB)
    D = torch.cdist(X, X)
    uu, vv = (torch.tensor(np.unique(np.concatenate([u, v]), return_inverse=True)[1].reshape(2, -1), device=TB))
    noi = (uu[:, None] == vv[None]) | (vv[:, None] == uu[None]) | (uu[:, None] == uu[None]) | (vv[:, None] == vv[None])
    loai = torch.tensor(kho.tinh['loai'].cat.codes.to_numpy(), device=TB)
    W = {'noi': noi, 'g400': D < 400, 'g1000': D < 1000, 'g3000': D < 3000, 'loai': (loai[:, None] == loai[None]) & (D < 3000)}
    for k in W:
        W[k] = W[k].float()
        W[k].fill_diagonal_(0)
    return W


def tb_khong_gian(E, W, lo=512):
    """TB của E theo hàng xóm (bỏ NaN), từng lô khung trên GPU -> (T, N) float32."""
    ra = np.empty_like(E)
    for i in range(0, len(E), lo):
        e = torch.tensor(E[i:i + lo], device=TB)
        co = (~torch.isnan(e)).float()
        t, m = torch.nan_to_num(e) @ W, co @ W
        ra[i:i + lo] = torch.where(m > 0, t / m.clamp(min=1), torch.nan).cpu().numpy()
    return ra


def var_hat_nhan(E, cat, k, lam, khoi=3, tre=(0, 1, 4)):
    """Ridge đối ngẫu e(t+k) ~ [e(t − tre)] của mọi đoạn. Trả Ê (T, N): khung ≥ cat − k dùng mô hình học trên cả phần học;
    khung học dùng mô hình bỏ khối `khoi` ngày chứa nó và 1 ngày hai bên. Khung thiếu cả mạng thì để NaN."""
    T, N = E.shape
    F = torch.tensor(np.nan_to_num(E), device=TB)
    co = torch.tensor(~np.isnan(E), device=TB)
    dd = [torch.roll(F, s, 0) for s in tre]
    for s, d in zip(tre, dd):
        d[:s] = 0
    K = sum(d @ d.T for d in dd) / N
    song = co.float().mean(1) > 0.3
    song = song & torch.cat([song[k:], torch.zeros(k, dtype=torch.bool, device=TB)])
    chi = torch.arange(T, device=TB)
    hoc = song & (chi < cat - k) & (chi >= max(tre) + O)
    ngay = chi // O
    ra = torch.full((T, N), torch.nan, device='cpu')
    def giai(tr, te):
        Y = F[tr + k]
        A = K[tr][:, tr] + lam * torch.eye(len(tr), device=TB)
        a = torch.linalg.solve(A, Y)
        for i in range(0, len(te), 1024):
            ra[te[i:i + 1024].cpu()] = (K[te[i:i + 1024]][:, tr] @ a).cpu()
    giai(chi[hoc], chi[chi >= cat - k])
    for d0 in range(0, int((cat - 1) // O) + 1, khoi):
        bo = (ngay >= d0 - 1) & (ngay <= d0 + khoi)
        te = chi[(ngay >= d0) & (ngay < d0 + khoi) & (chi < cat - k)]
        if len(te):
            giai(chi[hoc & ~bo], te)
    return ra.numpy()


def hoi_quy_doan(lay, y, co, gio, cat, k, lam=5., khoi=3, tu=8, lap=5, lo=96):
    """Hồi quy RIÊNG TỪNG ĐOẠN phần lệch y = r − hồ sơ trung vị ở giờ đích theo bien_doan, hệ số kéo về hệ số chung của cả mạng. Hai bản:
    bình phương nhỏ nhất (đoán trung bình) và trị tuyệt đối nhỏ nhất (đoán trung vị, lặp trọng số 1/|sai|).
    lay(t): đặc trưng của các khung t trên GPU; y, co: (T, N) GPU ở khung t (đích là t + k).
    Trả ([2 ma trận (T, N) float16], hệ số (2, N, S)): khung ≥ cat − k dùng hệ số học trên cả phần học; khung học dùng hệ số bỏ khối
    `khoi` ngày chứa nó và 1 ngày hai bên, để LightGBM không học trên phần tự chấm."""
    T, N = y.shape
    X = lambda t: torch.stack(bien_doan(lay(t), gio[t][:, None]), -1)
    K = (cat - 1) // O // khoi + 1
    ngay_khoi = lambda t: t // O // khoi
    ra, he_so, b = [], [], None
    for lan in range(lap + 1):
        G = c = None
        for q in range(K):                                         # cộng dồn theo khối ngày để bỏ khối ra được
            t0, t1 = max(tu * O, q * khoi * O), min((q + 1) * khoi * O, cat - k)
            for a in range(t0, t1, lo):
                t = torch.arange(a, min(a + lo, t1), device=TB)
                x, d = X(t), y[t + k].float()
                w = (co[t] & co[t + k]).float()
                if b is not None:
                    w = w * (.1 / ((d - (x * b).sum(-1)).abs() + .02))
                if G is None:
                    G, c = torch.zeros((K, N, x.shape[2], x.shape[2]), device=TB), torch.zeros((K, N, x.shape[2]), device=TB)
                xw = x * w[..., None]
                G[q] += torch.einsum('tni,tnj->nij', xw, x)
                c[q] += torch.einsum('tni,tn->ni', xw, d)
        I = torch.eye(G.shape[2], device=TB)

        def giai(bo):
            g, v = G.sum(0), c.sum(0)
            if bo is not None:                                     # bỏ khối bo; ngày sát hai bên nằm ở khối kề nên bỏ luôn khối kề
                m = slice(max(bo - 1, 0), bo + 2)
                g, v = g - G[m].sum(0), v - c[m].sum(0)
            chung = torch.linalg.solve(g.sum(0) + I, v.sum(0))
            return torch.linalg.solve(g + lam * I, (v + lam * chung)[..., None])[..., 0]
        b = giai(None)
        if lan in (0, lap):
            M = np.empty((T, N), np.float16)
            for q in range(K + 1):
                t0, t1 = (q * khoi * O, min((q + 1) * khoi * O, cat - k)) if q < K else (cat - k, T)
                bq = giai(q) if q < K else b
                for a in range(t0, t1, lo):
                    t = torch.arange(a, min(a + lo, t1), device=TB)
                    M[a:a + len(t)] = (X(t) * bq).sum(-1).cpu().numpy()
            ra.append(M)
            he_so.append(b.cpu().numpy())
    return ra, np.stack(he_so)


class DacTrung:
    def __init__(self, kho, cat, tam=(15, 30, 60), co_var=True):
        self.kho, self.cat = kho, cat
        T, N, R = kho.T, kho.N, kho.R
        D = T // O
        f16 = lambda m: m.astype(np.float16, copy=False)          # cất gọn ngay khi dựng xong: 56 ngày mỗi ma trận float32 là 162 MB
        R3 = np.concatenate([R[:D * O].reshape(D, O, N), np.full((1, O, N), np.nan, np.float32)])      # thêm ngày sau cuối
        loai = np.append(loai_ngay(kho), kho.khung[-1].dayofweek + 1 if kho.khung[-1].dayofweek < 6 else 0)
        self.P = {'p1': ho_so_nhan_qua(R3, loai, 20, .35, .04, [1, .5]), 'p2': ho_so_nhan_qua(R3, loai, 1e6, 1, 0, [1]),
                  'p3': ho_so_nhan_qua(R3, loai, 1e6, 0, 0, [1])}
        lech2 = ho_so_nhan_qua((R3 - self.P['p1']) ** 2, loai, 1e6, .5, .1, [1, .5])
        self.P['dao_dong'] = np.sqrt(np.maximum(lech2, 0))
        del lech2, R3
        self.P = {c: m.reshape(-1, N) for c, m in self.P.items()}
        pv = phan_vi_nhan_qua(kho, kieu=np.float16)
        self.Q = {f'q{round(100 * q)}': m for q, m in pv.items()}
        self.Q['q50_gan'] = phan_vi_nhan_qua(kho, 7, .35, .05, (1, .8, .5), (.5,), np.float16)[.5]      # nghiêng về 1-2 tuần gần nhất
        E = self.E = R - self.P['p1'][:T]
        self.M = M = {}                                            # đặc trưng ở khung t
        M['r'] = R
        for s in (1, 2, 4, 8):
            M[f'r_{s}'] = f16(lui(R, s))
        with np.errstate(all='ignore'):
            import warnings
            warnings.simplefilter('ignore', RuntimeWarning)
            M['r_tb_1h'], M['r_sd_1h'] = tb_sd_1h(R)
        M['e'] = E
        for ten, nua in (('e_mu_2', 2), ('e_mu_6', 6), ('e_mu_24', 24), ('e_mu_192', 192)):
            m = self._trung_binh_mu(E, 0.5 ** (1 / nua))
            M[ten] = m if ten == 'e_mu_6' else f16(m)              # e_mu_6 còn dùng để lấy TB lân cận bên dưới
        # Lượt chụp 5 phút: ba lượt của khung t so với hồ sơ, độ rung trong 30 phút, trung bình mũ ngắn theo lượt (bán rã 2 lượt).
        r5 = np.array(kho.doc('r5', 3)).reshape(T, 3, N)
        for j in range(3):
            M[f'l5_{j}'] = (r5[:, j] - self.P['p1'][:T]).astype(np.float16)
        M['l5_t1'], M['l5_t2'] = lui(M['l5_2'], 1), lui(M['l5_1'], 1)       # hai lượt cuối của khung trước
        phang = r5.reshape(3 * T, N)
        yen, dem = np.zeros((T, N), np.float16), np.zeros(N, np.float32)       # số lượt liền giá trị đứng yên (tối đa 12)
        for i in range(1, 3 * T):
            dem = np.where(np.abs(phang[i] - phang[i - 1]) < 1e-3, np.minimum(dem + 1, 12), 0)
            if i % 3 == 2:
                yen[i // 3] = dem
        M['l5_yen'] = yen
        with np.errstate(all='ignore'):
            M['l5_cuoi_tru_tb'] = (r5[:, 2] - R).astype(np.float16)
            warnings.simplefilter('ignore', RuntimeWarning)
            M['l5_rung'] = do_rung(phang)
        M['l5_mu'] = (self._trung_binh_mu(phang, 0.5 ** 0.5, 3) - self.P['p1'][:T]).astype(np.float16)
        del phang
        W = ma_tran_ke(kho)
        for ten, w in W.items():
            M[f'e_{ten}'] = f16(tb_khong_gian(E, w))
        for ten in ('noi', 'g1000'):
            M[f'e2_{ten}'] = f16(tb_khong_gian(M['e_mu_6'], W[ten]))
        M['e_mu_6'] = f16(M['e_mu_6'])
        self.W = None
        del W
        torch.cuda.empty_cache()
        with np.errstate(all='ignore'):
            ch = np.nanmean(E, 1).astype(np.float32)
        self.khung_f = {'chung': ch, 'chung_1h': ch - lui(ch, 4), 'chung_ngay': self._trung_binh_mu(ch[:, None], 0.5 ** (1 / 24))[:, 0]}
        self.dong = {c: kho.doc(c) for c in ('kmh', 'r_thuong', 'r_ha', 'ty_le_dong', 'su_co', 'tre_su_co_s', 'mua_db_0',
                                              'mua_db_1', 'kn_mua_db_1')}
        co = E[:cat]
        self.doan_f = {'sd_e': np.nanstd(co, 0).astype(np.float32), 'tb_abs_e': np.nanmean(np.abs(co), 0).astype(np.float32),
                       'tb_r': np.nanmean(R[:cat], 0).astype(np.float32)}
        for h in tam:
            k = h // 15
            a, b = np.nan_to_num(co[:-k]), np.nan_to_num(co[k:])
            self.doan_f[f'rho_{h}'] = ((a * b).sum(0) / np.maximum((a * a).sum(0), 1e-6)).astype(np.float32)
        # Hồi quy riêng từng đoạn (23/12): đưa ma trận float16 lên GPU, dựng biến theo lô khung.
        g = lambda m: torch.tensor(np.nan_to_num(m).astype(np.float16), device=TB)
        q50 = self.Q['q50'].astype(np.float32)
        co, y, gio = torch.tensor(~np.isnan(R - q50[:T]), device=TB), g(R - q50[:T]), torch.tensor(np.asarray(kho.o / 4, np.float32), device=TB)
        hien = {t: g(M[t]) for t in BIEN if t in M}
        dich = {f'{t}_dich': g(m - q50) for t, m in (self.P | self.Q).items() if f'{t}_dich' in BIEN and t != 'q50'}
        Q0, Eg, chung = g(q50), g(E), torch.tensor(np.nan_to_num(ch), device=TB)[:, None]
        self.A, self.he_so = {}, {}
        for h in tam:
            k = h // 15

            def lay(t):
                c = {a: m[t].float() for a, m in hien.items()}
                c.update({a: m[t + k].float() for a, m in dich.items()})
                c['q50_dich'] = Q0[t + k].float()
                nay = Q0[t].float()                                # ô thiếu hồ sơ đã thành 0: chênh của nó để 0, như bản trực tiếp
                c['q50_doi'], c['chung'] = (c['q50_dich'] - nay) * ((nay != 0) & (c['q50_dich'] != 0)), chung[t]
                for a, s in (('e_hom_qua_dich', O), ('e_hom_kia_dich', 2 * O), ('e_tuan_truoc_dich', 7 * O)):
                    c[a] = Eg[(t + k - s).clamp(min=0)].float() * (t + k >= s)[:, None]
                return c
            self.A[h], self.he_so[h] = hoi_quy_doan(lay, y, co, gio, self.cat, k)
        del hien, dich, Q0, Eg, y, co, r5, q50
        torch.cuda.empty_cache()
        self.V = {h: var_hat_nhan(E, cat, h // 15, LAM[h]) for h in tam} if co_var else {}
        # Giữ ở float16 (bước 0,0005 ở khoảng 0,5–1, nhỏ hơn 1 điểm nhiều): bộ nhớ còn một nửa, đủ chỗ học 7 triệu dòng.
        for kho_f in (self.M, self.P, self.Q, self.V):
            for t in list(kho_f):
                kho_f[t] = f16(np.asarray(kho_f[t]))
        self.E = self.M['e']
        torch.cuda.empty_cache()                                   # trả GPU cho phép học mạng chạy song song

    @staticmethod
    def _trung_binh_mu(E, g, buoc=1):
        """TB mũ nhân quả bỏ NaN dọc thời gian (gồm cả khung t). buoc: chỉ giữ hàng cuối của mỗi `buoc` hàng."""
        ra, t, m = np.empty((len(E) // buoc, E.shape[1]), np.float32), np.zeros(E.shape[1], np.float32), np.zeros(E.shape[1], np.float32)
        for i in range(len(E)):
            e = E[i].astype(np.float32, copy=False)
            co = ~np.isnan(e)
            t = t * g + np.where(co, e, 0)
            m = m * g + co
            if i % buoc == buoc - 1:
                ra[i // buoc] = np.where(m > 0.05, t / np.maximum(m, 1e-6), np.nan)
        return ra

    def thong_ke(self):
        """Mọi thứ đóng băng cùng mô hình theo đoạn (học tới `cat`), để bản dự báo trực tiếp dùng lại: thống kê đoạn và hệ số hồi quy."""
        return self.doan_f | {f'hs_{h}': b for h, b in self.he_so.items()}

    def goc(self, f, n, h):
        """Gốc của dự báo: hồ sơ TRUNG VỊ ở giờ đích, thiếu thì r hiện tại."""
        p = self.Q['q50'][f + h // 15, n].astype(np.float32)
        return np.where(np.isnan(p), self.kho.R[f, n], p)

    def X(self, f, n, h, bo=()):
        """Ma trận đặc trưng float32 của các ô (f, n) cho tầm h; trả (X, tên cột)."""
        k, kho, R = h // 15, self.kho, self.kho.R
        c = {t: m[f, n].astype(np.float32) for t, m in self.M.items()}
        bi_bo = lambda t: t in bo or any(t.startswith(b[:-1]) for b in bo if b.endswith('*'))
        c.update({t: m[f, n] for t, m in self.dong.items() if not bi_bo(t)})     # cột bị bỏ thì khỏi chạm tệp: 9 tệp = 1,4 GB RAM
        r = c['r']
        q50 = self.Q['q50'][f + k, n].astype(np.float32)                           # hồ sơ khác ghi dưới dạng CHÊNH với gốc trung vị
        for t, m in (self.P | self.Q).items():
            c[f'{t}_dich'] = m[f + k, n].astype(np.float32) - (0 if t in ('q50', 'dao_dong') else q50)
        c['q50_tru_r'] = q50 - r
        c['q50_doi'] = q50 - self.Q['q50'][f, n]
        c['p1_doi'] = self.P['p1'][f + k, n].astype(np.float32) - self.P['p1'][f, n]
        for t, s in (('hom_qua', O), ('hom_kia', 2 * O), ('tuan_truoc', 7 * O)):
            g = f + k - s
            c[f'e_{t}_dich'] = np.where(g >= 0, self.E[np.maximum(g, 0), n], np.nan).astype(np.float32)
        c['e_3ngay_dich'] = np.nanmean([c['e_hom_qua_dich'], c['e_hom_kia_dich'],
                                        np.where(f + k >= 3 * O, self.E[np.maximum(f + k - 3 * O, 0), n], np.nan)], 0)
        c.update({t: m[f] for t, m in self.khung_f.items()})
        c.update({t: m[n] for t, m in self.doan_f.items() if not t.startswith('rho_') or t == f'rho_{h}'})
        c['hq_tb'], c['hq_tv'] = (m[f, n].astype(np.float32) for m in self.A[h])
        c['e_rho'] = c['e'] * c[f'rho_{h}']
        for t in LICH:
            c[t] = kho.lich[t].to_numpy(np.float32)[f]
        c['o_dich'] = kho.o[f].astype(np.float32) + k
        for t in TINH:
            v = kho.tinh[t]
            c[t] = (v.cat.codes if t == 'loai' else v).to_numpy(np.float32)[n]
        if h in self.V:
            c['var'] = self.V[h][f, n]
        ten = [t for t in c if not bi_bo(t)]
        X = np.empty((len(f), len(ten)), np.float32)
        for j, t in enumerate(ten):
            X[:, j] = c[t]
        return X, ten


LAM = {15: 0.3, 30: 0.3, 60: 0.3}      # dò 23/12 trên hai fold: 0,01 → 0,3 càng lớn càng tốt (thu lớn hơn ở bước sau)

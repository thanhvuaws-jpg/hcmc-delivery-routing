"""
A* theo thời điểm, trạng thái = CẠNH vừa đi, biên dịch bằng numba (QĐ-074). Cùng thuật toán, cùng thứ tự xét, cùng phép
tính số thực với vòng lặp Python ở tim_duong.BanDo.tim, nên ra cùng tuyến; chỉ khác tốc độ.

Khác về cách chứa dữ liệu: danh sách kề là mảng CSR; luật cấm rẽ, cấm quay đầu và rẽ trái ở trục lớn tính sẵn cho từng CẶP
(cạnh vào, cạnh ra); cận ALT tính tại chỗ cho nút được xét thay vì cho mọi nút của bản đồ.

Không có numba thì CO_NUMBA = False và ba_phuong_an.py tự dùng vòng lặp Python như cũ.
"""
import heapq
import math

import numpy as np

try:
    from numba import njit
    CO_NUMBA = True
except ImportError:                                      # pragma: no cover
    CO_NUMBA = False

    def njit(*a, **k):
        return a[0] if a and callable(a[0]) else (lambda f: f)


@njit(cache=True)
def _tim(nguon, dich, canh_vao, dau, ke, cuoi, dai, ma_nut, cap, co_cam, co_trai, xd, yd, x, y, he_so_h,
         alt_di, alt_ve, kieu, t0, dung_ht, moc, hang_gio, TG, HS, phat, cam, nhan, phat_trai):
    """kieu 0: chi phí = mét; 1: giây; 2: giây × hệ số + phạt. Trả (mã, cạnh cuối, chi phí, giây, số trạng thái, trước).
    mã 0: tới đích; 1: không có đường; 2: cần bảng của một giờ chưa có (giờ trả ở ô 'cạnh cuối')."""
    M = len(cuoi)
    vo = np.inf
    tot, giay, truoc = np.full(M + 1, vo), np.zeros(M + 1), np.full(M + 1, -2, np.int32)
    nho_h = np.full(len(x), -1.0)
    L = alt_di.shape[0]
    s0 = canh_vao if canh_vao >= 0 else M                # M: trạng thái lúc chưa đi cạnh nào
    tot[s0], truoc[s0] = 0.0, -1

    def_h = math.hypot(x[nguon] - xd, y[nguon] - yd) * he_so_h
    for l in range(L):
        a, b = alt_di[l, dich] - alt_di[l, nguon], alt_ve[l, nguon] - alt_ve[l, dich]
        if np.isfinite(a) and a > def_h:
            def_h = a
        if np.isfinite(b) and b > def_h:
            def_h = b
    hang = [(def_h, 0.0, ma_nut[nguon], np.int64(-1), np.int64(s0), np.int64(nguon))]
    xet = 0
    while hang:
        _, g, _, _, s, u = heapq.heappop(hang)
        if g > tot[s]:
            continue
        xet += 1
        if u == dich:
            return 0, s, g, giay[s], xet, truoc
        t = giay[s]
        if len(moc):                                      # dự báo theo khe kể từ lúc xuất phát
            hg = np.searchsorted(moc, t, side='right')
        else:
            gio = int((t0 + t) // 3600) % 24
            hg = hang_gio[gio, 1 if (dung_ht and t < 1800) else 0]
            if hg < 0:
                return 2, gio, 0.0, 0.0, xet, truoc
        c0 = cap[s] if s < M else -1
        for j in range(dau[u], dau[u + 1]):
            i = ke[j]
            if c0 >= 0 and co_cam[c0 + j - dau[u]]:
                continue
            if cam[i]:
                continue
            gs = TG[hg, i]
            if kieu == 0:
                c = dai[i]
            elif kieu == 1:
                c = gs
            else:
                c = gs * HS[hg, i] + phat[i]
            if nhan[i] != 1.0:
                c = c * nhan[i]
            if phat_trai and c0 >= 0 and co_trai[c0 + j - dau[u]]:
                c += phat_trai
            g2 = g + c
            if g2 < tot[i]:
                v = cuoi[i]
                tot[i], giay[i], truoc[i] = g2, t + gs, s
                h = nho_h[v]
                if h < 0:
                    h = math.hypot(x[v] - xd, y[v] - yd) * he_so_h
                    for l in range(L):
                        a, b = alt_di[l, dich] - alt_di[l, v], alt_ve[l, v] - alt_ve[l, dich]
                        if np.isfinite(a) and a > h:
                            h = a
                        if np.isfinite(b) and b > h:
                            h = b
                    nho_h[v] = h
                heapq.heappush(hang, (g2 + h, g2, ma_nut[v], ma_nut[u], np.int64(i), np.int64(v)))
    return 1, -1, vo, 0.0, xet, truoc


class AStar:
    """Mảng tĩnh dựng một lần từ BanDo; tim() nhận bảng thời gian / hệ số của phương án."""

    def __init__(self, bd):
        G, stt = bd.G, bd._thu_tu_nut
        E = list(G.edges())
        self.bd, self.M, n = bd, len(E), len(stt)
        self.goc = np.array([stt[a] for a, _ in E], np.int32)
        self.cuoi = np.array([stt[b] for _, b in E], np.int32)
        self.ma_nut = np.array(list(stt), np.int64)
        self.dai = np.array([d['dai'] for _, _, d in G.edges(data=True)], np.float64)
        way = [d['way'] for _, _, d in G.edges(data=True)]
        # Kề ra xếp ĐÚNG thứ tự G.adjacency() (= thứ tự G.edges()) để cùng thứ tự xét với bản Python.
        dem = np.bincount(self.goc, minlength=n)
        self.dau = np.concatenate([[0], np.cumsum(dem)]).astype(np.int32)
        self.ke = np.argsort(self.goc, kind='stable').astype(np.int32)
        self.x = np.array([bd._xy[k][0] for k in stt], np.float64)
        self.y = np.array([bd._xy[k][1] for k in stt], np.float64)
        so = dem[self.cuoi]
        self.cap = np.concatenate([[0], np.cumsum(so)]).astype(np.int64)[:-1]
        self.co_cam, self.co_trai = np.zeros(int(so.sum()), np.bool_), np.zeros(int(so.sum()), np.bool_)
        nut = self.ma_nut
        for e in range(self.M):
            p, u, w = int(nut[self.goc[e]]), int(nut[self.cuoi[e]]), way[e]
            luat, trai = (w, u) in bd._co_luat, u in bd._nut_re_trai
            a = self.dau[self.cuoi[e]]
            for k in range(so[e]):
                i = self.ke[a + k]
                v = int(nut[self.cuoi[i]])
                c = self.cap[e] + k
                self.co_cam[c] = (luat and not bd._duoc_re(w, u, way[i])) or (v == p and way[i] == w)
                self.co_trai[c] = trai and bd.la_re_trai_lon(p, u, v)
        self._mot = np.ones(self.M)
        self._khong = np.zeros((0, n))

    def tim(self, nguon, dich, kieu, TG, HS, phat, cam, moc=(), hang_gio=None, t0=0, dung_ht=False, v_max_kmh=3.6,
            alt=None, nhan=None, phat_trai=0.0, canh_vao=-1):
        """nguon, dich: chỉ số nút. alt: (d từ mốc, d tới mốc). Trả (mã, [cạnh], chi phí, giây, số trạng thái)."""
        a, b = alt if alt is not None else (self._khong, self._khong)
        if hang_gio is None:
            hang_gio = np.zeros((24, 2), np.int64)
        ma, s, g, giay, xet, truoc = _tim(
            nguon, dich, canh_vao, self.dau, self.ke, self.cuoi, self.dai, self.ma_nut, self.cap, self.co_cam, self.co_trai,
            self.x[dich], self.y[dich], self.x, self.y, 0.995 / (v_max_kmh / 3.6), a, b, kieu, float(t0), bool(dung_ht),
            np.asarray(moc, np.float64), hang_gio, TG, HS, phat, cam, self._mot if nhan is None else nhan, float(phat_trai))
        if ma:
            return ma, s, g, giay, xet
        canh = []
        while s != self.M and s != canh_vao:
            canh.append(int(s))
            s = truoc[s]
        return 0, canh[::-1], g, giay, xet

"""Vẽ nền bản đồ cho màn hình mẫu (360×800 dp, xuất 2x = 720×1600 px) từ đồ thị đường OSM của đề tài
+ mức kẹt TomTom THẬT (tinh_trang / du_bao từ lay_du_lieu.py). Không tải ô bản đồ nào từ mạng.
    python ve_ban_do.py <du_lieu.json> <doi_tuyen.json> <thư mục ra>
"""
import json
import math
import os
import pickle
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from matplotlib.collections import LineCollection  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, TL = 360, 800, 2           # dp, tỉ lệ xuất
MAU = {
    'dat': '#ECE8DF', 'duong': '#FFFFFF', 'vien': '#D3CBBB', 'nho': '#FCFBF8', 'vien_nho': '#D8D1C3',
    'thong': '#2E9E5B', 'dong': '#E8A23A', 'ket': '#D23B2E', 'dong_duong': '#3C3A36',
    'tuyen': '#1846C8', 'tuyen_vien': '#0E2C86', 'phu': '#8E97A8', 'phu_vien': '#6B7486', 'chu': '#7A7468',
}
LOP = {  # loại đường -> (rộng lõi dp, rộng viền dp, nhóm)
    'trunk': (5.0, 6.6, 'lon'), 'primary': (4.4, 6.0, 'lon'), 'secondary': (3.6, 5.0, 'lon'), 'tertiary': (2.8, 4.0, 'lon'),
    'trunk_link': (3.0, 4.2, 'lon'), 'primary_link': (2.8, 4.0, 'lon'), 'secondary_link': (2.4, 3.4, 'lon'),
    'tertiary_link': (2.2, 3.2, 'lon'), 'residential': (1.6, 2.4, 'nho'), 'unclassified': (1.6, 2.4, 'nho'),
    'living_street': (1.4, 2.2, 'nho'), 'service': (1.0, 1.6, 'nho'), 'road': (1.4, 2.2, 'nho'),
}


def mau_r(r):
    if r < 0:
        return MAU['dong_duong']
    return MAU['ket'] if r < 40 else MAU['dong'] if r < 75 else MAU['thong']


class BanDo:
    def __init__(self):
        g = pickle.load(open(os.path.join(GOC, 'du_lieu', 'do_thi', 'do_thi_xe_may.pkl'), 'rb'))['G']
        self.xy = {n: (a['x'], a['y']) for n, a in g.nodes(data=True)}
        c = pd.read_parquet(os.path.join(GOC, 'du_lieu', 'do_thi', 'canh.parquet'), columns=['chi_so', 'u', 'v', 'loai', 'ten'])
        # bỏ cạnh hai chiều trùng nhau (u-v / v-u) để nét không dày gấp đôi
        k = np.minimum(c['u'], c['v']).astype(str) + '_' + np.maximum(c['u'], c['v']).astype(str)
        self.c = c.loc[~k.duplicated()].reset_index(drop=True)
        self.ux = np.array([self.xy[u][0] for u in self.c['u']])
        self.uy = np.array([self.xy[u][1] for u in self.c['u']])
        self.vx = np.array([self.xy[v][0] for v in self.c['v']])
        self.vy = np.array([self.xy[v][1] for v in self.c['v']])

    def khung(self, tam_lat, tam_lon, rong_m):
        """Khung nhìn: tâm + bề rộng (m) theo chiều ngang màn hình; cao suy từ tỉ lệ 360×800."""
        kx = 111320 * math.cos(math.radians(tam_lat))
        rong_do = rong_m / kx
        cao_do = rong_m * H / W / 110574
        return (tam_lon - rong_do / 2, tam_lon + rong_do / 2, tam_lat - cao_do / 2, tam_lat + cao_do / 2)

    def nhan_tu_dong(self, c, seg, khung, toi_da=9):
        """Tên đường lớn trong khung: mỗi tên lấy cạnh dài nhất (theo điểm ảnh), xoay theo cạnh, tránh chồng nhau."""
        x0, x1, y0, y1 = khung
        sx, sy = W / (x1 - x0), H / (y1 - y0)
        lon = c['loai'].isin(['trunk', 'primary', 'secondary', 'tertiary']).to_numpy() & c['ten'].notna().to_numpy()
        dx = (seg[:, 1, 0] - seg[:, 0, 0]) * sx
        dy = (seg[:, 1, 1] - seg[:, 0, 1]) * sy
        dai = np.hypot(dx, dy)
        mx, my = seg[:, :, 0].mean(1), seg[:, :, 1].mean(1)
        trong = lon & (mx > x0 + (x1 - x0) * 0.08) & (mx < x1 - (x1 - x0) * 0.08) & (my > y0 + (y1 - y0) * 0.12) & (my < y1 - (y1 - y0) * 0.1)
        df = pd.DataFrame({'ten': c['ten'].to_numpy()[trong], 'dai': dai[trong], 'mx': mx[trong], 'my': my[trong],
                           'goc': np.degrees(np.arctan2(dy[trong], dx[trong]))})
        df = df[df['dai'] > (34 if (x1 - x0) * 111320 < 1500 else 16)].sort_values('dai', ascending=False)
        ra, da = [], []
        for ten, g in df.groupby('ten', sort=False):
            r = g.iloc[0]
            px, py = (r['mx'] - x0) * sx, (r['my'] - y0) * sy
            if any(abs(px - a) < 70 and abs(py - b) < 26 for a, b in da):
                continue
            goc = r['goc']
            goc = goc - 180 if goc > 90 else goc + 180 if goc < -90 else goc
            ra.append((ten, (r['my'], r['mx']), goc))
            da.append((px, py))
            if len(ra) >= toi_da:
                break
        return ra

    def ve(self, tep, khung, lop_ket=None, cac_tuyen=(), ghim=(), nhan_duong=(), do_mo_ket=1.0):
        x0, x1, y0, y1 = khung
        fig = plt.figure(figsize=(W / 100, H / 100), dpi=100 * TL)
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_aspect('auto')
        ax.axis('off')
        fig.patch.set_facecolor(MAU['dat'])
        pad = (x1 - x0) * 0.1
        trong = ((np.maximum(self.ux, self.vx) > x0 - pad) & (np.minimum(self.ux, self.vx) < x1 + pad) &
                 (np.maximum(self.uy, self.vy) > y0 - pad) & (np.minimum(self.uy, self.vy) < y1 + pad))
        c = self.c[trong]
        seg = np.stack([np.c_[self.ux[trong], self.uy[trong]], np.c_[self.vx[trong], self.vy[trong]]], axis=1)
        to = 72 / 100 * 1.0       # dp -> pt ở dpi 100 (fig 3.6 in = 360 dp)
        for nhom, mau_vien, mau_loi in (('nho', MAU['vien_nho'], MAU['nho']), ('lon', MAU['vien'], MAU['duong'])):
            for pha in ('vien', 'loi'):
                for loai, (r_loi, r_vien, n) in LOP.items():
                    if n != nhom:
                        continue
                    m = (c['loai'] == loai).to_numpy()
                    if m.any():
                        ax.add_collection(LineCollection(seg[m], colors=mau_vien if pha == 'vien' else mau_loi,
                                                         linewidths=(r_vien if pha == 'vien' else r_loi) * to,
                                                         capstyle='round', joinstyle='round', zorder=1 if nhom == 'nho' else 2))
        if lop_ket is not None:
            hinh, r_doan = lop_ket
            ds, mau = [], []
            for doan, r in r_doan.items():
                h = hinh.get(str(doan))
                if not h:
                    continue
                p = np.array([[b, a] for a, b in h])
                if p[:, 0].max() < x0 or p[:, 0].min() > x1 or p[:, 1].max() < y0 or p[:, 1].min() > y1:
                    continue
                ds.append(p)
                mau.append(mau_r(r))
            ax.add_collection(LineCollection(ds, colors=mau, linewidths=2.6 * to, alpha=do_mo_ket, capstyle='round',
                                             joinstyle='round', zorder=3))
        for t in cac_tuyen:   # dict: toa_do [[lat, lon]], mau, vien, rong, (tuy chon) mau_doan theo canh
            p = np.array([[b, a] for a, b in t['toa_do']])
            ax.plot(p[:, 0], p[:, 1], color=t['vien'], lw=(t['rong'] + 2.4) * to, solid_capstyle='round',
                    solid_joinstyle='round', zorder=t.get('z', 5), linestyle=t.get('kieu', '-'))
            if t.get('mau_doan'):
                ds = [p[i:i + 2] for i in range(len(p) - 1)]
                ax.add_collection(LineCollection(ds, colors=t['mau_doan'], linewidths=t['rong'] * to, capstyle='round',
                                                 joinstyle='round', zorder=t.get('z', 5) + 0.5))
            else:
                ax.plot(p[:, 0], p[:, 1], color=t['mau'], lw=t['rong'] * to, solid_capstyle='round', solid_joinstyle='round',
                        zorder=t.get('z', 5) + 0.5, linestyle=t.get('kieu', '-'))
        if nhan_duong == 'tu_dong':
            nhan_duong = self.nhan_tu_dong(c, seg, khung)
        for ten, (la, lo), xoay in nhan_duong:
            import matplotlib.patheffects as pe
            ax.text(lo, la, ten, fontsize=9.5 * to, color='#5E584D', family='Segoe UI', rotation=xoay,
                    rotation_mode='anchor', ha='center', va='center', zorder=4.5,
                    path_effects=[pe.withStroke(linewidth=2.4 * to, foreground='#FFFFFF')])
        for (la, lo), mau, r in ghim:
            ax.scatter([lo], [la], s=(r * 2 * to) ** 2, c=mau, edgecolors='white', linewidths=2.2 * to, zorder=8)
        fig.savefig(tep, dpi=100 * TL, facecolor=MAU['dat'])
        plt.close(fig)
        print('->', tep)


def vi_tri(toa_do, dai, m):
    """Điểm cách đầu tuyến m mét (dọc toa_do; dai = độ dài từng cạnh)."""
    s = 0
    for i, d in enumerate(dai):
        if s + d >= m:
            t = (m - s) / max(d, 1e-6)
            a, b = toa_do[i], toa_do[i + 1]
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), i
        s += d
    return tuple(toa_do[-1]), len(dai) - 1


def main():
    d = json.load(open(sys.argv[1], encoding='utf-8'))
    doi = json.load(open(sys.argv[2], encoding='utf-8'))
    ra = sys.argv[3]
    os.makedirs(ra, exist_ok=True)
    bd = BanDo()
    hinh = d['hinh_doan']
    tt = dict(zip(d['tinh_trang']['doan'], d['tinh_trang']['r']))
    db = dict(zip(d['du_bao_30']['doan'], d['du_bao_30']['r']))
    pa = d['tuyen']['phuong_an']
    di, den = d['di'], d['den']
    dd = d['dan_duong']

    # 1. Trang chủ: kẹt xe BÂY GIỜ quanh Q.1 / Q.3 / Q.10, ghim vị trí tại Bến Thành
    k1 = bd.khung(10.7745, 106.6890, 3600)
    bd.ve(os.path.join(ra, 'nen_1_bay_gio.png'), k1, lop_ket=(hinh, tt), ghim=[(di, MAU['tuyen'], 7)], nhan_duong='tu_dong')
    # 5. Dự báo +30 phút, cùng khung
    bd.ve(os.path.join(ra, 'nen_5_du_bao_30.png'), k1, lop_ket=(hinh, db), ghim=[(di, MAU['tuyen'], 7)], nhan_duong='tu_dong')

    # 2. Chọn tuyến: 3 tuyến nằm ở nửa trên màn hình (nửa dưới là bảng chọn)
    lat_c, lon_c = (di[0] + den[0]) / 2, (di[1] + den[1]) / 2
    k2 = bd.khung(lat_c - 0.024, lon_c, 5000)
    tuyen = [{'toa_do': pa['ngan_nhat']['toa_do'], 'mau': MAU['phu'], 'vien': MAU['phu_vien'], 'rong': 3.2, 'z': 5},
             {'toa_do': pa['nhanh_nhat']['toa_do'], 'mau': MAU['phu'], 'vien': MAU['phu_vien'], 'rong': 3.2, 'z': 6},
             {'toa_do': pa['toi_uu']['toa_do'], 'mau': MAU['tuyen'], 'vien': MAU['tuyen_vien'], 'rong': 4.4, 'z': 7}]
    bd.ve(os.path.join(ra, 'nen_2_chon_tuyen.png'), k2, lop_ket=(hinh, tt), cac_tuyen=tuyen, do_mo_ket=0.55,
          ghim=[(di, '#15233B', 6), (den, MAU['ket'], 7)], nhan_duong='tu_dong')

    # 3. Dẫn đường: phóng gần điểm 2.200 m (sắp rẽ vào hẻm 595 Nguyễn Đình Chiểu); tuyến tô theo mức kẹt đã biết
    (la, lo), i = vi_tri(dd['toa_do'], dd['dai'], 2150)
    k3 = bd.khung(la + 0.0022, lo - 0.0012, 1100)
    mau_doan = [mau_r(r if r is not None else 100) for r in dd['r']]
    con_lai = {'toa_do': dd['toa_do'][i:], 'mau': MAU['tuyen'], 'vien': '#FFFFFF', 'rong': 7.0, 'z': 6,
               'mau_doan': mau_doan[i:]}
    da_qua = {'toa_do': dd['toa_do'][:i + 1] + [[la, lo]], 'mau': '#B9C0CC', 'vien': '#FFFFFF', 'rong': 7.0, 'z': 5}
    bd.ve(os.path.join(ra, 'nen_3_dan_duong.png'), k3, cac_tuyen=[da_qua, con_lai], ghim=[((la, lo), MAU['tuyen'], 9)], nhan_duong='tu_dong')
    json.dump({'diem_dan_duong': [la, lo], 'canh_i': i}, open(os.path.join(ra, 'vi_tri.json'), 'w'))

    # 4. Đổi tuyến: tuyến cũ (xám, nét đứt) và tuyến mới (xanh) từ chỗ xe đang đứng
    if doi:
        x = doi[0]
        moi = x['dan_duong']['toa_do']
        cu = dd['toa_do'][x['i']:]
        (la4, lo4) = moi[0]
        allp = np.array(moi + cu)
        k4 = bd.khung(allp[:, 0].mean() - 0.004, allp[:, 1].mean(), 4200)
        bd.ve(os.path.join(ra, 'nen_4_doi_tuyen.png'), k4, lop_ket=(hinh, dict(zip(*[x['dan_duong'].get('doan', []),
                                                                                    x['dan_duong'].get('r', [])]))) if False else (hinh, tt),
              do_mo_ket=0.5,
              cac_tuyen=[{'toa_do': cu, 'mau': '#9AA2B1', 'vien': '#6B7486', 'rong': 3.4, 'z': 5, 'kieu': (0, (2, 1.6))},
                         {'toa_do': moi, 'mau': MAU['tuyen'], 'vien': MAU['tuyen_vien'], 'rong': 4.6, 'z': 7}],
              ghim=[((la4, lo4), MAU['tuyen'], 8), (den, MAU['ket'], 7)], nhan_duong='tu_dong')


if __name__ == '__main__':
    main()

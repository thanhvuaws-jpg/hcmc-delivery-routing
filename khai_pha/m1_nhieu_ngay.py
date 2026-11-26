"""
M1 nhiều ngày — Kẹt lúc nào, ở đâu? (KE_HOACH_DU_LIEU mục 6). Bản m1_mo_ta.py cũ chỉ chạy trên MỘT ngày (30/10).

Từ tầng vàng (đoạn đường, khung 15 phút), mọi ngày ĐỦ TRỌN trong khoảng NGAY_DAU..NGAY_CUOI:
  - bỏ nguyên ngày 31/10: TomTom trả "đường trống" cả thành phố 06:15 → 22:50 (QĐ-035, xu_ly/loi_nguon.py);
  - r = tốc độ hiện tại / tốc độ đường trống của PHẦN ĐANG MỞ (đường đóng không tính là kẹt, tầng vàng đã tách);
  - mọi tỉ lệ theo CHIỀU DÀI đoạn (đoạn dài nặng hơn đoạn ngắn), thang 3 mức như mọi chỗ khác: kẹt r < 0,4; đông
    0,4–0,75; thông ≥ 0,75.
Ra (khai_pha/ket_qua/, không lên git vì vẽ từ dữ liệu TomTom):
  m1n_thu_gio.png / .csv     bản đồ nhiệt thứ × khung 15 phút: % chiều dài đường đang kẹt; kèm r TB
  m1n_ho_so.png              r TB theo giờ: ngày thường / thứ Bảy / Chủ nhật, mỗi ngày một đường mảnh
  m1n_top_doan.csv / .png    đoạn đường chính kẹt nhiều nhất (ngày thường 06–21h), kèm số ngày kẹt lặp lại
  m1n_ban_do.png             bản đồ % thời gian kẹt của đường chính (ngày thường 06–21h)
  m1n_tom_tat.json           các con số để viết báo cáo
Chạy:  python khai_pha/m1_nhieu_ngay.py
"""
import glob
import json
import os
import pickle
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                       # noqa: E402
import numpy as np                                    # noqa: E402
import pandas as pd                                   # noqa: E402
from matplotlib.collections import LineCollection    # noqa: E402

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(GOC, 'dinh_tuyen'))
VANG = os.path.join(GOC, 'du_lieu', 'vang')
BAC = os.path.join(GOC, 'du_lieu', 'bac')
RA = os.path.join(GOC, 'khai_pha', 'ket_qua')
NGAY_DAU, NGAY_CUOI = '2026-10-30', '2026-11-19'
BO_NGAY = {'2026-10-31'}                              # lỗi nguồn (QĐ-035)
KET, DONG = 0.4, 0.75
CHINH = {'trunk', 'primary', 'secondary', 'tertiary'}
THU = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']
BAN_NGAY = (6, 21)                                    # [6h, 21h) cho xếp hạng đoạn
DAI_TOI_THIEU = 300                                   # m, bỏ đoạn quá ngắn (nhánh rẽ, đầu cầu)
CHU = '#1c1c1a'
MAU_LOAI_NGAY = {'Ngày thường (T2–T6)': '#2a78d6', 'Thứ Bảy': '#eb6834', 'Chủ nhật': '#008300'}
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': '#8a8984',
                     'axes.labelcolor': CHU, 'xtick.color': '#52514e', 'ytick.color': '#52514e'})


def nap():
    tep = [t for t in sorted(glob.glob(os.path.join(VANG, '*.parquet')))
           if NGAY_DAU <= os.path.basename(t)[:10] <= NGAY_CUOI and os.path.basename(t)[:10] not in BO_NGAY]
    d = pd.concat([pd.read_parquet(t, columns=['khung', 'doan', 'r', 'dai', 'loai']) for t in tep], ignore_index=True)
    d = d[d['r'].notna()].copy()
    d['ngay'] = d['khung'].dt.normalize()
    d['thu'] = d['khung'].dt.dayofweek
    d['o'] = d['khung'].dt.hour * 4 + d['khung'].dt.minute // 15
    d['ket'] = d['r'] < KET
    d['dong'] = d['r'] < DONG
    return d, [os.path.basename(t)[:10] for t in tep]


def ty_le(g):
    """% chiều dài đang kẹt / đông và r TB, theo chiều dài."""
    w = g['dai']
    return pd.Series({'pt_ket': 100 * w[g['ket']].sum() / w.sum(), 'pt_dong_ket': 100 * w[g['dong']].sum() / w.sum(),
                      'r_tb': 100 * np.average(g['r'], weights=w)})


def gio_chu(o):
    return f'{o // 4:02d}:{o % 4 * 15:02d}'


def ve_thu_gio(d, tom):
    t = d.groupby(['thu', 'o']).apply(ty_le, include_groups=False).reset_index()
    t.assign(gio=t['o'].map(gio_chu)).round(3).to_csv(os.path.join(RA, 'm1n_thu_gio.csv'), index=False,
                                                     encoding='utf-8-sig')
    M = t.pivot(index='thu', columns='o', values='pt_ket').reindex(index=range(7), columns=range(96)).to_numpy()
    fig, ax = plt.subplots(figsize=(12, 3.6))
    im = ax.imshow(M, aspect='auto', cmap='OrRd', vmin=0, vmax=np.nanpercentile(M, 99.5), interpolation='nearest')
    ax.set_yticks(range(7), [f'{THU[i]} ({tom["so_ngay_theo_thu"][THU[i]]} ngày)' for i in range(7)])
    ax.set_xticks(range(0, 97, 8), [f'{h:02d}h' for h in range(0, 25, 2)])
    ax.set_xlim(-0.5, 95.5)
    for s in ax.spines.values():
        s.set_visible(False)
    cb = fig.colorbar(im, ax=ax, pad=0.01)
    cb.set_label('% chiều dài đường đang kẹt (r < 0,4)')
    ax.set_title('Kẹt xe theo thứ và giờ — khu trung tâm TP.HCM, ' + tom['khoang'], loc='left', color=CHU)
    fig.text(0.01, 0.01, 'Dữ liệu giao thông: TomTom (thu mỗi 5 phút, gộp khung 15 phút). Bỏ 31/10 (lỗi nguồn).',
             fontsize=8, color='#6c6b66')
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    fig.savefig(os.path.join(RA, 'm1n_thu_gio.png'), dpi=150)
    plt.close(fig)
    return t


def ve_ho_so(d):
    d = d.assign(loai_ngay=np.select([d['thu'] <= 4, d['thu'] == 5], list(MAU_LOAI_NGAY)[:2], list(MAU_LOAI_NGAY)[2]))
    theo_ngay = d.groupby(['loai_ngay', 'ngay', 'o']).apply(
        lambda g: 100 * np.average(g['r'], weights=g['dai']), include_groups=False).rename('r').reset_index()
    tb = theo_ngay.groupby(['loai_ngay', 'o'])['r'].mean().reset_index()
    fig, ax = plt.subplots(figsize=(11, 4.4))
    x = np.arange(96) / 4
    for ten, mau in MAU_LOAI_NGAY.items():
        for _, g in theo_ngay[theo_ngay['loai_ngay'] == ten].groupby('ngay'):
            g = g.set_index('o').reindex(range(96))
            ax.plot(x, g['r'], color=mau, lw=0.6, alpha=0.3)
        g = tb[tb['loai_ngay'] == ten].set_index('o').reindex(range(96))
        o_min = int(g['r'].iloc[24:88].idxmin())          # điểm thấp nhất trong 06:00–22:00 -> ghi ở chú thích
        ax.plot(x, g['r'], color=mau, lw=2.2, label=f'{ten}: thấp nhất {g["r"].loc[o_min]:.0f}% lúc {gio_chu(o_min)}')
        ax.plot(o_min / 4, g['r'].loc[o_min], 'o', color=mau, ms=5, mec='white', mew=1)
    ax.set_xlim(0, 24)
    ax.set_xticks(range(0, 25, 2), [f'{h:02d}h' for h in range(0, 25, 2)])
    ax.set_ylabel('Tỉ lệ tốc độ / đường trống (%)')
    ax.grid(axis='y', color='#e8e7e3', lw=0.8)
    ax.spines[['top', 'right']].set_visible(False)
    ax.legend(frameon=False, loc='lower left')
    ax.set_title('Tốc độ TB so với lúc đường trống, theo giờ (đường mảnh: từng ngày)', loc='left', color=CHU)
    fig.tight_layout()
    fig.savefig(os.path.join(RA, 'm1n_ho_so.png'), dpi=150)
    plt.close(fig)
    return tb


def top_doan(d):
    doan = pd.read_parquet(os.path.join(BAC, 'doan.parquet'), columns=['doan', 'ten', 'loai', 'dai'])
    x = d[(d['thu'] <= 4) & (d['khung'].dt.hour >= BAN_NGAY[0]) & (d['khung'].dt.hour < BAN_NGAY[1])]
    so_o = x['ngay'].nunique() * (BAN_NGAY[1] - BAN_NGAY[0]) * 4
    g = x.groupby('doan').agg(o_co=('r', 'size'), pt_ket=('ket', 'mean'), r_tb=('r', 'mean'))
    g['pt_ket'] *= 100
    g['r_tb'] *= 100
    # giờ kẹt nhất (khung 15 phút có r TB thấp nhất) và số ngày thường có ≥ 30 phút kẹt
    o_xau = x.groupby(['doan', 'o'])['r'].mean().reset_index().sort_values('r').drop_duplicates('doan').set_index('doan')
    ngay_ket = (x.groupby(['doan', 'ngay'])['ket'].sum() >= 2).groupby('doan').sum()
    g = g.join(o_xau['o'].rename('o_xau')).join(ngay_ket.rename('ngay_ket_30p'))
    g = g.join(doan.set_index('doan'))
    g = g[g['loai'].isin(CHINH) & (g['dai'] >= DAI_TOI_THIEU) & (g['o_co'] >= 0.8 * so_o)]
    g['gio_xau'] = g['o_xau'].astype(int).map(gio_chu)
    g = g.sort_values('pt_ket', ascending=False)
    g.round(2).to_csv(os.path.join(RA, 'm1n_top_doan.csv'), encoding='utf-8-sig')
    so_ngay = x['ngay'].nunique()
    top = g.head(15).iloc[::-1]
    fig, ax = plt.subplots(figsize=(10, 6.2))
    nhan = [f'{(t or "(không tên)")} · {dai:.0f} m' for t, dai in zip(top['ten'], top['dai'])]
    ax.barh(range(len(top)), top['pt_ket'], color='#c8432f', height=0.62)
    for i, (p, gx, n) in enumerate(zip(top['pt_ket'], top['gio_xau'], top['ngay_ket_30p'])):
        ax.text(p + 0.6, i, f'{p:.0f}%  · tệ nhất {gx} · {int(n)}/{so_ngay} ngày', va='center', fontsize=8.5, color=CHU)
    ax.set_yticks(range(len(top)), nhan)
    ax.set_xlim(0, top['pt_ket'].max() * 1.45)
    ax.set_xlabel(f'% thời gian kẹt (r < 0,4), ngày thường {BAN_NGAY[0]}–{BAN_NGAY[1]}h')
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='x', color='#e8e7e3', lw=0.8)
    ax.set_axisbelow(True)
    ax.set_title(f'15 đoạn đường chính kẹt nhiều nhất ({so_ngay} ngày thường; "ngày" = số ngày có ≥ 30 phút kẹt)',
                 loc='left', color=CHU, fontsize=10.5)
    fig.tight_layout()
    fig.savefig(os.path.join(RA, 'm1n_top_doan.png'), dpi=150)
    plt.close(fig)
    return g, so_ngay


def ve_ban_do(g):
    from do_thi import TEP_RA                         # đồ thị tự dựng của dự án (không phải pickle tải về)
    with open(TEP_RA, 'rb') as f:
        G = pickle.load(f)['G']
    canh = pd.read_parquet(os.path.join(GOC, 'du_lieu', 'do_thi', 'canh.parquet'), columns=['chi_so', 'u', 'v', 'loai'])
    cd = pd.read_parquet(os.path.join(BAC, 'canh_doan.parquet'), columns=['chi_so', 'doan'])
    xy = lambda u, v: ((G.nodes[u]['x'], G.nodes[u]['y']), (G.nodes[v]['x'], G.nodes[v]['y']))  # noqa: E731
    nen = [xy(u, v) for u, v, l in zip(canh['u'], canh['v'], canh['loai']) if l in CHINH or str(l).endswith('_link')]
    c = cd.merge(g[['pt_ket']], left_on='doan', right_index=True).merge(canh, on='chi_so').sort_values('pt_ket')
    fig, ax = plt.subplots(figsize=(10, 9.5))
    ax.add_collection(LineCollection(nen, colors='#dddcd7', linewidths=0.4))
    lc = LineCollection([xy(u, v) for u, v in zip(c['u'], c['v'])], array=c['pt_ket'].to_numpy(), cmap='OrRd',
                        norm=plt.Normalize(0, np.percentile(c['pt_ket'], 99)), linewidths=1.8)
    ax.add_collection(lc)
    ax.autoscale()
    ax.set_aspect(1 / np.cos(np.radians(10.78)))
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
    fig.colorbar(lc, ax=ax, shrink=0.55, pad=0.01).set_label('% thời gian kẹt, ngày thường 6–21h')
    so = f'{c["doan"].nunique():,}'.replace(',', '.')
    ax.set_title(f'Đường chính (đoạn ≥ {DAI_TOI_THIEU} m): % thời gian kẹt (r < 0,4) — {so} đoạn', loc='left', color=CHU)
    ax.text(0.01, 0.01, '© OpenStreetMap contributors; dữ liệu giao thông: TomTom', transform=ax.transAxes,
            fontsize=7.5, color='#6c6b66')
    fig.tight_layout()
    fig.savefig(os.path.join(RA, 'm1n_ban_do.png'), dpi=150, bbox_inches='tight')
    plt.close(fig)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    os.makedirs(RA, exist_ok=True)
    d, cac_ngay = nap()
    so_theo_thu = pd.Series(pd.to_datetime(cac_ngay).dayofweek).value_counts()
    tom = {'khoang': f'{cac_ngay[0][8:10]}/{cac_ngay[0][5:7]} – {cac_ngay[-1][8:10]}/{cac_ngay[-1][5:7]}/2026 '
                     f'({len(cac_ngay)} ngày)', 'ngay': cac_ngay, 'bo_ngay': sorted(BO_NGAY),
           'so_ngay_theo_thu': {THU[i]: int(so_theo_thu.get(i, 0)) for i in range(7)},
           'so_doan': int(d['doan'].nunique()), 'so_dong': len(d)}
    t = ve_thu_gio(d, tom)
    tb = ve_ho_so(d)
    g, so_ngay_thuong = top_doan(d)
    ve_ban_do(g)

    # Số cho báo cáo
    nt = t[t['thu'] <= 4].groupby('o')[['pt_ket', 'r_tb']].mean()
    tom['ngay_thuong_khung_ket_nhat'] = {gio_chu(int(o)): round(float(v), 2) for o, v in nt['pt_ket'].nlargest(5).items()}
    for ten, (a, b) in {'sang_7_9h': (28, 36), 'chieu_16h30_19h': (66, 76), 'trua_11_13h': (44, 52)}.items():
        tom[f'ngay_thuong_{ten}'] = {'pt_ket': round(float(nt['pt_ket'].iloc[a:b].mean()), 2),
                                     'r_tb': round(float(nt['r_tb'].iloc[a:b].mean()), 2)}
    tom['theo_thu_ban_ngay_6_21h'] = {THU[i]: {k: round(float(v), 2) for k, v in
                                               t[(t['thu'] == i) & t['o'].between(24, 83)][['pt_ket', 'r_tb']].mean().items()}
                                      for i in range(7)}
    for ten in MAU_LOAI_NGAY:
        g_ = tb[tb['loai_ngay'] == ten].set_index('o')['r']
        o = int(g_.iloc[24:88].idxmin())
        tom[f'thap_nhat_{ten}'] = {'gio': gio_chu(o), 'r_tb': round(float(g_.loc[o]), 2)}
    top = g.head(15)
    tom['top_doan'] = [{'ten': r['ten'], 'loai': r['loai'], 'dai_m': round(float(r['dai'])), 'pt_ket': round(float(r['pt_ket']), 1),
                        'gio_xau': r['gio_xau'], 'ngay_ket_30p': f'{int(r["ngay_ket_30p"])}/{so_ngay_thuong}'}
                       for _, r in top.iterrows()]
    tom['so_doan_chinh_xep_hang'] = len(g)
    tom['doan_chinh_ket_tren_20pt'] = int((g['pt_ket'] >= 20).sum())
    with open(os.path.join(RA, 'm1n_tom_tat.json'), 'w', encoding='utf-8') as f:
        json.dump(tom, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in tom.items() if k not in ('ngay', 'top_doan')}, ensure_ascii=False, indent=1))
    for r in tom['top_doan']:
        print(f'  {r["ten"] or "?":<30} {r["loai"]:<9} {r["dai_m"]:>5} m  ket {r["pt_ket"]:>5}%  te nhat {r["gio_xau"]}  '
              f'{r["ngay_ket_30p"]} ngay')


if __name__ == '__main__':
    main()

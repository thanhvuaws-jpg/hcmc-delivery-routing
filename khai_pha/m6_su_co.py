"""
M6 — Sự cố làm kẹt thêm bao nhiêu, bao lâu? (KE_HOACH_DU_LIEU mục 6; phần mưa để sau vì chưa có trận ≥ 5 mm/h)

Sự cố TomTom ở vùng thu (30 ô trung tâm) CHỈ có 3 loại: Kẹt xe (mã 6, 32.542 vụ), Đóng đường (8, 154), Công trình (9, 27).
KHÔNG có tai nạn / xe hỏng / ngập trong nguồn này. Vì vậy:
  A. Vụ "kẹt xe" TomTom báo: kéo dài bao lâu, TomTom ước trễ bao nhiêu giây (tre_s), bắt đầu lúc nào.
     Vụ chạm khoảng không có lượt chụp sự cố (đầu / cuối dữ liệu, khoảng mất 09–11/11) bị bỏ: không biết thật sự dài bao lâu.
  B. Nghiên cứu sự kiện trên tầng vàng: quanh lúc TomTom BẮT ĐẦU báo kẹt ở một đoạn (trước đó ≥ 60 phút không báo),
     r lệch bao nhiêu so với "thường lệ" = r TB của chính đoạn đó, cùng loại ngày (thường / cuối tuần), cùng khung 15 phút,
     ở những lúc KHÔNG có sự cố nào. Đây là MÔ TẢ, không phải nhân quả: TomTom báo kẹt vì tốc độ đã xuống.
     Đổi ra giây thêm mỗi km: 3600 / (v_trống × r) − 3600 / (v_trống × r_thường), v_trống = trung vị km/h ÷ r của đoạn.
     So với số TomTom tự ước (tre_s / dai_m).
  C. Kẹt lặp lại hay bất thường (M4 rút gọn): một (đoạn, giờ) ngày thường là "lặp lại" nếu có báo kẹt ở ≥ 50% số ngày
     thường có dữ liệu sự cố giờ đó.
  D. Công trình: r của đoạn đang có công trình so với thường lệ. Đóng đường chỉ thống kê số vụ, thời gian.
Dữ liệu: 30/10 → 19/11, bỏ ngày 31/10 (TomTom trả "đường trống", QĐ-035).
Ra (khai_pha/ket_qua/, không lên git): m6_ket_xe.png, m6_su_kien.png, m6_lap_lai.csv, m6_tom_tat.json
Chạy:  python khai_pha/m6_su_co.py
"""
import glob
import json
import os
import sys

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                       # noqa: E402
import numpy as np                                    # noqa: E402
import pandas as pd                                   # noqa: E402

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
VANG = os.path.join(GOC, 'du_lieu', 'vang')
BAC = os.path.join(GOC, 'du_lieu', 'bac')
RA = os.path.join(GOC, 'khai_pha', 'ket_qua')
NGAY_DAU, NGAY_CUOI = '2026-10-30', '2026-11-19'
BO_NGAY = {'2026-10-31'}
T0 = pd.Timestamp(NGAY_DAU)
BUOC = pd.Timedelta('15min')
KHOA = 1_000_000                                      # khóa (khung, đoạn) = f × KHOA + đoạn (mã đoạn < 1 triệu)
KET, LOAI_TEN = 6, {6: 'Kẹt xe', 8: 'Đóng đường', 9: 'Công trình'}
TRUOC, SAU = 4, 8                                     # nghiên cứu sự kiện: −60 → +120 phút
YEN_LANG = 4                                          # ≥ 60 phút không báo kẹt trước lúc bắt đầu
LAP_LAI = 0.5
CHU = '#1c1c1a'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.edgecolor': '#8a8984',
                     'axes.labelcolor': CHU, 'xtick.color': '#52514e', 'ytick.color': '#52514e'})


def thoi(f):
    """Chỉ số khung 15 phút -> DatetimeIndex."""
    return pd.DatetimeIndex(T0 + pd.to_timedelta(np.asarray(f, dtype=np.int64) * 15, unit='min'))


def trong_khoang(t):
    ngay = t.dt.strftime('%Y-%m-%d')
    return (ngay >= NGAY_DAU) & (ngay <= NGAY_CUOI) & ~ngay.isin(BO_NGAY)


def nap():
    tep = [t for t in sorted(glob.glob(os.path.join(VANG, '*.parquet')))
           if NGAY_DAU <= os.path.basename(t)[:10] <= NGAY_CUOI and os.path.basename(t)[:10] not in BO_NGAY]
    d = pd.concat([pd.read_parquet(t, columns=['khung', 'doan', 'r', 'kmh', 'cuoi_tuan']) for t in tep], ignore_index=True)
    d = d[d['r'].notna()].copy()
    d['f'] = ((d['khung'] - T0) // BUOC).astype(np.int64)
    d['khoa'] = d['f'] * KHOA + d['doan']
    d['o'] = d['khung'].dt.hour * 4 + d['khung'].dt.minute // 15
    k = pd.concat([pd.read_parquet(t, columns=['khung', 'id', 'hinh_ma', 'loai', 'tre_s', 'dai_m'])
                   for t in glob.glob(os.path.join(BAC, 'su_co_khung', '*.parquet'))], ignore_index=True)
    k = k[trong_khoang(k['khung'])]
    lc = pd.read_parquet(os.path.join(BAC, 'su_co_lan_chup.parquet'), columns=['khung'])['khung']
    lc = np.sort(lc[trong_khoang(lc)].unique())
    return d, k, pd.DatetimeIndex(lc)


def ve_doan(k):
    """(khung, id, loai, đoạn) — đoạn theo hình học CỦA TỪNG LẦN GHI như tầng vàng (QĐ-029 mục 5)."""
    sc = pd.read_parquet(os.path.join(BAC, 'su_co_hinh.parquet'), columns=['hinh_ma', 'canh']).explode('canh').dropna()
    cd = pd.read_parquet(os.path.join(BAC, 'canh_doan.parquet'), columns=['chi_so', 'doan']).set_index('chi_so')['doan']
    sc['doan'] = cd.reindex(sc['canh'].astype(int)).to_numpy()
    sc = sc.dropna(subset=['doan']).drop_duplicates(['hinh_ma', 'doan'])
    x = k.merge(sc[['hinh_ma', 'doan']], on='hinh_ma')
    x['doan'] = x['doan'].astype(np.int64)
    x['f'] = ((x['khung'] - T0) // BUOC).astype(np.int64)
    x['khoa'] = x['f'] * KHOA + x['doan']
    return x


def phan_a(k, lc):
    """Thời gian và độ trễ TomTom ước của từng ĐỢT kẹt; bỏ đợt chạm biên vùng có dữ liệu.

    TomTom DÙNG LẠI mã sự cố cho chỗ hay kẹt (12.734 / 32.542 mã kẹt xuất hiện ở nhiều ngày, có mã 8 ngày), nên "đầu → cuối
    của một mã" kéo qua nhiều ngày. Một đợt = các lượt liên tiếp của cùng mã, hụt tối đa 1 lượt (cách ≤ 10 phút)."""
    khoang = np.diff(lc.asi8) > pd.Timedelta('11min').value
    sau_ho = set(lc[1:][khoang]) | {lc[0]}
    truoc_ho = set(lc[:-1][khoang]) | {lc[-1]}
    kk = k[k['loai'] == KET].drop_duplicates(['id', 'khung']).sort_values(['id', 'khung'])
    cach = kk.groupby('id')['khung'].diff()
    kk = kk.assign(dot=(cach.isna() | (cach > pd.Timedelta('10min'))).groupby(kk['id']).cumsum())
    v = kk.groupby(['id', 'dot']).agg(dau=('khung', 'min'), cuoi=('khung', 'max'), tre_s=('tre_s', 'max'),
                                      dai_m=('dai_m', 'max'))
    v['bi_cat'] = v['dau'].isin(sau_ho) | v['cuoi'].isin(truoc_ho)
    v = v[~v['bi_cat']].copy()
    v['phut'] = (v['cuoi'] - v['dau']).dt.total_seconds() / 60 + 5
    v['s_moi_km'] = v['tre_s'] / (v['dai_m'] / 1000)
    v['cuoi_tuan'] = v['dau'].dt.dayofweek >= 5
    v['gio'] = v['dau'].dt.hour
    return v


def phan_b(d, x, lc):
    co_lc = np.zeros(int(d['f'].max()) + SAU + 2, bool)
    f_lc = ((lc - T0) // BUOC).astype(np.int64)
    co_lc[f_lc[(f_lc >= 0) & (f_lc < len(co_lc))]] = True
    co_su_co = np.isin(d['khoa'].to_numpy(), x['khoa'].unique())
    sach = d[~co_su_co & co_lc[d['f'].to_numpy()]]
    thuong = sach.groupby(['doan', 'cuoi_tuan', 'o'])['r'].mean().rename('r_thuong')
    v_trong = d[(d['r'] > 0.2) & (d['kmh'] > 0)].assign(v=lambda t: t['kmh'] / t['r']).groupby('doan')['v'].median()
    r_theo_khoa = d.set_index('khoa')['r']

    ket = x[x['loai'] == KET][['doan', 'f']].drop_duplicates().sort_values(['doan', 'f'])
    truoc = ket.groupby('doan')['f'].shift()
    bat_dau = ket[(truoc.isna() | (ket['f'] - truoc > YEN_LANG))].copy()
    # mọi khung trong 60 phút trước phải có lượt chụp sự cố (không thì "không báo" có thể chỉ là thiếu dữ liệu)
    du = np.ones(len(bat_dau), bool)
    for j in range(1, YEN_LANG + 1):
        du &= co_lc[np.maximum(bat_dau['f'].to_numpy() - j, 0)]
    bat_dau = bat_dau[du & (bat_dau['f'].to_numpy() >= YEN_LANG)]
    t_bd = thoi(bat_dau['f'])
    bat_dau = bat_dau[(t_bd.hour >= 6) & (t_bd.hour < 21)]   # ban ngày, khi có xe đi giao hàng

    hang = []
    for kk in range(-TRUOC, SAU + 1):
        f = bat_dau['f'].to_numpy() + kk
        t = thoi(f)
        q = pd.DataFrame({'doan': bat_dau['doan'].to_numpy(), 'cuoi_tuan': t.dayofweek >= 5,
                          'o': t.hour * 4 + t.minute // 15, 'k': kk})
        q['r'] = r_theo_khoa.reindex(f * KHOA + q['doan'].to_numpy()).to_numpy()
        hang.append(q.join(thuong, on=['doan', 'cuoi_tuan', 'o']))
    s = pd.concat(hang, ignore_index=True)
    s['lech'] = 100 * (s['r'] - s['r_thuong'])
    s = s.dropna(subset=['lech'])
    duong = s.groupby('k')['lech'].agg(['mean', 'std', 'size'])
    duong['ci'] = 1.96 * duong['std'] / np.sqrt(duong['size'])

    # giây thêm mỗi km ở MỌI khung đang có báo kẹt (không chỉ lúc bắt đầu), ban ngày
    j = ket.copy()
    t = thoi(j['f'])
    j = j[(t.hour >= 6) & (t.hour < 21)]
    t = thoi(j['f'])
    j = j.assign(cuoi_tuan=t.dayofweek >= 5, o=t.hour * 4 + t.minute // 15)
    j['r'] = r_theo_khoa.reindex(j['f'].to_numpy() * KHOA + j['doan'].to_numpy()).to_numpy()
    j = j.join(thuong, on=['doan', 'cuoi_tuan', 'o']).join(v_trong.rename('v'), on='doan').dropna()
    j = j[(j['r'] >= 0.05) & (j['r_thuong'] >= 0.05)]
    j['them_s_km'] = 3600 / (j['v'] * j['r']) - 3600 / (j['v'] * j['r_thuong'])
    j['them_s_km_so_trong'] = 3600 / (j['v'] * j['r']) - 3600 / j['v']      # cùng mốc với tre_s của TomTom
    return duong, len(bat_dau), j, thuong, r_theo_khoa


def phan_c(x, lc):
    ket = x[x['loai'] == KET].copy()
    ket['ngay'] = ket['khung'].dt.normalize()
    ket['gio'] = ket['khung'].dt.hour
    ket = ket[(ket['khung'].dt.dayofweek <= 4) & ket['gio'].between(6, 20)]
    # số ngày thường có lượt chụp sự cố ở từng giờ
    lcs = pd.Series(lc)
    lcs = lcs[(lcs.dt.dayofweek <= 4)]
    co = lcs.groupby(lcs.dt.hour).apply(lambda s: s.dt.normalize().nunique())
    p = ket.groupby(['doan', 'gio'])['ngay'].nunique().rename('so_ngay').reset_index()
    p['so_ngay_co_dl'] = p['gio'].map(co)
    p['ty_le'] = p['so_ngay'] / p['so_ngay_co_dl']
    # mỗi (đoạn, khung 15 phút) đang kẹt được tính một lần
    o = ket[['doan', 'f', 'gio']].drop_duplicates().merge(p[['doan', 'gio', 'ty_le']], on=['doan', 'gio'])
    return p, float((o['ty_le'] >= LAP_LAI).mean()), len(o)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    os.makedirs(RA, exist_ok=True)
    d, k, lc = nap()
    x = ve_doan(k)
    tom = {'khoang': f'{NGAY_DAU} → {NGAY_CUOI}, bỏ {sorted(BO_NGAY)}', 'so_vu_theo_loai':
           {LOAI_TEN[int(l)]: int(n) for l, n in k.drop_duplicates('id')['loai'].value_counts().items()},
           'so_luot_chup_su_co': len(lc)}

    # A
    v = phan_a(k, lc)
    q = lambda s, p: round(float(np.percentile(s, p)), 1)        # noqa: E731
    tom['A_vu_ket'] = {'don_vi': 'đợt = các lượt liên tiếp của cùng mã, hụt ≤ 1 lượt',
                       'so_dot_du_dau_cuoi': len(v), 'phut_trung_vi': q(v['phut'], 50), 'phut_p75': q(v['phut'], 75),
                       'phut_p90': q(v['phut'], 90), 'tre_s_trung_vi': q(v['tre_s'].dropna(), 50),
                       'tre_s_p90': q(v['tre_s'].dropna(), 90), 'dai_m_trung_vi': q(v['dai_m'].dropna(), 50),
                       's_moi_km_trung_vi': q(v['s_moi_km'].dropna(), 50)}
    # chia cho số ngày CÓ lượt chụp sự cố ở đúng giờ đó (09/11, 11/11 chỉ có một phần ngày)
    lcs = pd.Series(lc)
    co_gio = lcs.groupby([lcs.dt.dayofweek >= 5, lcs.dt.hour]).apply(lambda s: s.dt.normalize().nunique())
    co_gio.index.names = ['cuoi_tuan', 'gio']
    so_ngay = {c: int(lcs[(lcs.dt.dayofweek >= 5) == c].dt.normalize().nunique()) for c in (False, True)}
    theo_gio = (v.groupby(['cuoi_tuan', 'gio']).size() / co_gio).unstack(0).reindex(range(24)).fillna(0)
    fig, ax = plt.subplots(1, 2, figsize=(12, 4.2))
    p = np.clip(v['phut'], 0, 180)
    ax[0].hist(p, bins=np.arange(2.5, 186, 5), color='#c8432f', edgecolor='white', linewidth=0.6)
    ax[0].axvline(v['phut'].median(), color=CHU, lw=1.2, ls='--')
    ax[0].text(v['phut'].median() + 4, ax[0].get_ylim()[1] * 0.85,
               f'trung vị {v["phut"].median():.0f} phút\n75% đợt ≤ {np.percentile(v["phut"], 75):.0f} phút\n'
               f'90% đợt ≤ {np.percentile(v["phut"], 90):.0f} phút', fontsize=9, color=CHU)
    ax[0].set(xlabel='Một đợt TomTom báo kẹt liên tục (phút; cột cuối gộp ≥ 180)', ylabel='Số đợt')
    ax[0].set_title(f'Một đợt kẹt kéo dài bao lâu ({len(v):,} đợt)'.replace(',', '.'), loc='left', color=CHU)
    for c, ten, mau in ((False, 'Ngày thường', '#2a78d6'), (True, 'Cuối tuần', '#eb6834')):
        if c in theo_gio:
            ax[1].plot(theo_gio.index, theo_gio[c], marker='o', ms=3.5, color=mau, lw=2,
                       label=f'{ten} ({so_ngay.get(c, 0)} ngày có dữ liệu)')
    ax[1].set(xlabel='Giờ bắt đầu', ylabel='Số đợt kẹt mới / ngày', xticks=range(0, 24, 3))
    ax[1].set_title('Đợt kẹt mới bắt đầu theo giờ', loc='left', color=CHU)
    ax[1].legend(frameon=False)
    for a in ax:
        a.spines[['top', 'right']].set_visible(False)
        a.grid(axis='y', color='#e8e7e3', lw=0.8)
        a.set_axisbelow(True)
    fig.tight_layout()
    fig.savefig(os.path.join(RA, 'm6_ket_xe.png'), dpi=150)
    plt.close(fig)

    # B
    duong, so_bd, j, thuong, r_theo_khoa = phan_b(d, x, lc)
    truoc = float(duong.loc[-TRUOC, 'mean'])
    sau = duong.loc[duong.index >= 0, 'mean']
    hoi = next((int(kk) for kk, m in sau.items() if kk > 0 and m >= truoc - 1), None)
    tom['B_su_kien'] = {'so_lan_bat_dau_ban_ngay': so_bd,
                        'lech_diem_theo_phut': {int(kk) * 15: round(float(m), 2) for kk, m in duong['mean'].items()},
                        'lech_luc_bat_dau': round(float(duong.loc[0, 'mean']), 2),
                        'lech_sau_nhat': round(float(sau.min()), 2), 'phut_sau_nhat': int(sau.idxmin()) * 15,
                        'phut_tro_lai_gan_truoc_1_diem': None if hoi is None else hoi * 15,
                        'giay_them_moi_km_trung_vi': round(float(j['them_s_km'].median()), 1),
                        'giay_them_moi_km_tb': round(float(j['them_s_km'].mean()), 1),
                        'giay_them_moi_km_so_duong_trong_trung_vi': round(float(j['them_s_km_so_trong'].median()), 1),
                        'so_khung_dang_ket_ban_ngay': len(j)}
    fig, ax = plt.subplots(figsize=(9, 4.4))
    m = duong['mean'].to_numpy(); ci = duong['ci'].to_numpy(); ph = duong.index.to_numpy() * 15
    ax.fill_between(ph, m - ci, m + ci, color='#c8432f', alpha=0.18, lw=0)
    ax.plot(ph, m, color='#c8432f', lw=2.2, marker='o', ms=4)
    ax.axhline(0, color='#8a8984', lw=0.8)
    ax.axvline(0, color=CHU, lw=1, ls='--')
    ax.text(2, ax.get_ylim()[0] * 0.08 if ax.get_ylim()[0] < 0 else 0.5, 'TomTom bắt đầu báo kẹt', fontsize=9, color=CHU)
    ax.set(xlabel='Phút so với lúc TomTom bắt đầu báo kẹt ở đoạn đó',
           ylabel='r lệch so với thường lệ (điểm %)', xticks=range(-60, 121, 15))
    so_bd_chu = f'{so_bd:,}'.replace(',', '.')
    ax.set_title(f'Đoạn đường quanh lúc bắt đầu kẹt (TB {so_bd_chu} lần, ban ngày 6–21h; dải = KTC 95%)',
                 loc='left', color=CHU)
    ax.spines[['top', 'right']].set_visible(False)
    ax.grid(axis='y', color='#e8e7e3', lw=0.8)
    fig.tight_layout()
    fig.savefig(os.path.join(RA, 'm6_su_kien.png'), dpi=150)
    plt.close(fig)

    # C
    p, ty_le_lap_lai, so_o = phan_c(x, lc)
    doan = pd.read_parquet(os.path.join(BAC, 'doan.parquet'), columns=['doan', 'ten', 'loai', 'dai']).set_index('doan')
    lap = p[p['ty_le'] >= LAP_LAI].join(doan, on='doan').sort_values(['ty_le', 'so_ngay'], ascending=False)
    lap.round(3).to_csv(os.path.join(RA, 'm6_lap_lai.csv'), index=False, encoding='utf-8-sig')
    tom['C_lap_lai'] = {'ty_le_khung_ket_lap_lai': round(ty_le_lap_lai, 4), 'so_khung_ket_ngay_thuong': so_o,
                        'so_cap_doan_gio_lap_lai': len(lap),
                        'duong_lap_lai_nhieu_nhat': lap[lap['dai'] >= 200].groupby('ten').size().drop('', errors='ignore')
                        .nlargest(12).to_dict()}

    # D
    cong = x[x['loai'] == 9][['doan', 'f', 'id']].drop_duplicates(['doan', 'f'])
    t = thoi(cong['f'])
    cong = cong.assign(cuoi_tuan=t.dayofweek >= 5, o=t.hour * 4 + t.minute // 15)
    cong['r'] = r_theo_khoa.reindex(cong['f'].to_numpy() * KHOA + cong['doan'].to_numpy()).to_numpy()
    cong = cong.join(thuong, on=['doan', 'cuoi_tuan', 'o']).dropna()
    gio_cn = thoi(cong['f']).hour
    cn = cong[(gio_cn >= 6) & (gio_cn < 21)]
    dong = k[k['loai'] == 8].groupby('id')['khung'].agg(['min', 'max'])
    tom['D_cong_trinh_dong_duong'] = {
        'cong_trinh_so_vu_co_doan': int(cong['id'].nunique()), 'cong_trinh_so_doan': int(cong['doan'].nunique()),
        'cong_trinh_lech_diem_ban_ngay': round(float(100 * (cn['r'] - cn['r_thuong']).mean()), 2) if len(cn) else None,
        'cong_trinh_r_ban_ngay': round(float(100 * cn['r'].mean()), 2) if len(cn) else None,
        'cong_trinh_r_thuong_ban_ngay': round(float(100 * cn['r_thuong'].mean()), 2) if len(cn) else None,
        'cong_trinh_so_khung_ban_ngay': len(cn),
        'dong_duong_so_vu': len(dong),
        'dong_duong_ngay_trung_vi': round(float(((dong['max'] - dong['min']).dt.total_seconds() / 86400).median()), 2)}

    with open(os.path.join(RA, 'm6_tom_tat.json'), 'w', encoding='utf-8') as f:
        json.dump(tom, f, ensure_ascii=False, indent=1)
    print(json.dumps(tom, ensure_ascii=False, indent=1))


if __name__ == '__main__':
    main()

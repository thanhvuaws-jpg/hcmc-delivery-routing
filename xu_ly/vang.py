"""
Tầng vàng: bảng huấn luyện mô hình dự báo kẹt xe — mỗi dòng = (đoạn đường, khung 15 phút).

Đơn vị không gian: ĐOẠN (xu_ly/doan_duong.py), chỉ những đoạn từng có dữ liệu TomTom.
Đơn vị thời gian: khung 15 phút (KE_HOACH_DU_LIEU mục 3.2). Thời điểm t = ĐẦU khung.

Đặc trưng (chỉ dùng thông tin có được trước hoặc tại khung t — chống rò rỉ, mục 8):
  r            tỉ lệ tốc độ/đường trống của khung t (TB các lần chụp 5 phút, trọng số dài × phủ,
               chỉ phần đường đang MỞ — đường đóng TomTom ghi 0, không phải kẹt)
  kmh          km/h (TomTom absolute, có từ 30/10/2026 04:11)
  n_chup       số lần chụp có dữ liệu trong khung (0–3)
  r_tru_1/2/4  r ở t−15, −30, −60 phút;  r_tb_1h, r_sd_1h: TB / độ lệch 4 khung gần nhất
  r_hom_qua, r_tuan_truoc   r cùng khung hôm qua / tuần trước
  r_thuong, r_ha            TB r các đoạn ngay trước (đổ vào) / ngay sau (nhận từ) đoạn này
  ty_le_dong   phần chiều dài đoạn đang ĐÓNG (TomTom road_closure; phần đó không tính vào r)
  su_co, tre_su_co_s           số sự cố đang ghi trên đoạn / tổng độ trễ (s)
  gio_sin/cos, thu_sin/cos, cuoi_tuan, nghi, di_hoc, quanh_tet
  mua_db_0, mua_db_1, kn_mua_db_1  mưa DỰ BÁO (mm) cho giờ của t và giờ kế, xác suất mưa giờ kế —
                                   lấy bản phát hành gần nhất TRƯỚC t (không dùng mưa thật)
  tĩnh: loai, dai, so_lan, trung_gian, poi_*, de_ngap_mua, de_ngap_trieu
Nhãn: y_15, y_30, y_60 = r ở t+15, t+30, t+60 phút (NaN nếu khung đó không có dữ liệu).

Khoảng nguồn trả SAI (xu_ly/loi_nguon.py, vd 31/10 06:15 → 22:50): khi bật BO_LOI_NGUON=1, các lượt chụp 5 phút trong
khoảng đó coi là THIẾU (r, kmh = NaN) trước khi gộp khung 15 phút, nên mọi thứ suy ra từ r (độ trễ, nhãn, lân cận) cũng
trống theo. Mặc định tắt (QĐ-039: bật từ lần train giữa kỳ ~03/12).

Đầu ra: du_lieu/vang/YYYY-MM-DD.parquet (+ _mo_ta.json: danh sách cột, ngày, mã đồ thị, có bỏ khoảng lỗi không).
Chạy:  python vang.py [--ra <thư mục>]      (--ra: ghi ra chỗ khác để thử, không đụng du_lieu/vang)
"""
import glob
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import scipy.sparse as sp

from loi_nguon import LOI_NGUON, bat_bo_loi, trong_khoang_da_biet

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
BAC = os.path.join(GOC, 'du_lieu', 'bac')
RA = os.path.join(GOC, 'du_lieu', 'vang')
if '--ra' in sys.argv:
    RA = os.path.abspath(sys.argv[sys.argv.index('--ra') + 1])
K = 96                          # số khung 15 phút một ngày
GOM = os.path.join(BAC, 'gom_ngay')


def tb_trong_so(gt, ts):
    """Trung bình có trọng số theo cột, bỏ NaN (gt, ts cùng hình)."""
    m = ~np.isnan(gt)
    tu = np.where(m, gt * ts, 0).sum(axis=0)
    mau = np.where(m, ts, 0).sum(axis=0)
    with np.errstate(invalid='ignore', divide='ignore'):
        return np.where(mau > 0, tu / mau, np.nan)


def gom_ngay(tep, dai_canh, doan_cua, bo_loi):
    """
    Một ngày tầng bạc -> ma trận 96 khung × đoạn của r, kmh, ty_le_dong (TB các lần chụp 5 phút) và n_chup. Kết quả nhớ ở
    du_lieu/bac/gom_ngay/ theo dấu vân tay của tệp ngày + khoảng lỗi nguồn: mỗi lần dựng lại chỉ tính ngày mới / ngày đổi
    (23/12/2026; trước đó gộp mọi dòng 5 phút của cả kỳ, cần > 5 GB RAM ở 56 ngày và lâu dần theo số ngày).
    Mỗi ô 15 phút chỉ nhận lượt chụp của chính ngày đó, nên gom theo ngày ra đúng số như gom cả kỳ.
    """
    ngay = os.path.basename(tep)[:10]
    st = os.stat(tep)
    dau = f'v2|{st.st_size}|{st.st_mtime_ns}|{bo_loi}|{LOI_NGUON if bo_loi else ""}|{len(dai_canh)}|{int(doan_cua.sum())}'
    nho = os.path.join(GOM, f'{ngay}.npz')
    if os.path.exists(nho):
        with np.load(nho) as z:
            if str(z['dau']) == dau:
                return {k: z[k] for k in z.files}
    s = pd.read_parquet(tep, columns=['khung', 'chi_so', 'muc', 'toc_do', 'phu', 'phu_dong'])
    dai = dai_canh[s['chi_so']]
    # Tầng bạc đã tách phần ĐÓNG (TomTom ghi mức 0, không phải kẹt) khỏi phần mở: muc chỉ
    # từ phần mở, trọng số = dài × phu (mở); phần đóng chỉ vào ty_le_dong.
    w = dai * s['phu'].to_numpy() / 100
    w_dong = dai * s['phu_dong'].to_numpy() / 100
    s = pd.DataFrame({'khung': s['khung'], 'doan': doan_cua[s['chi_so']], 'w': w, 'w_tong': w + w_dong,
                      'w_dong': w_dong,
                      'rw': s['muc'].to_numpy() / 100 * w,
                      'kw': s['toc_do'].astype('float64').fillna(0).to_numpy() * w,
                      'kmask': w * s['toc_do'].notna().to_numpy()})
    g = s.groupby(['khung', 'doan'], sort=False).agg(w=('w', 'sum'), w_tong=('w_tong', 'sum'),
                                                    w_dong=('w_dong', 'sum'), rw=('rw', 'sum'),
                                                    kw=('kw', 'sum'), km=('kmask', 'sum')).reset_index()
    g = g[g['w_tong'] > 0]
    gt = {'ty_le_dong': (g['w_dong'] / g['w_tong']).to_numpy(),
          'r': np.where(g['w'] > 0, g['rw'] / g['w'].where(g['w'] > 0), np.nan),
          'kmh': np.where(g['km'] > 0, g['kw'] / g['km'].where(g['km'] > 0), np.nan)}
    so_loi = 0
    if bo_loi:
        loi = trong_khoang_da_biet(g['khung'].to_numpy())
        gt['r'][loi] = np.nan
        gt['kmh'][loi] = np.nan
        so_loi = int(loi.sum())
    doan, ni = np.unique(g['doan'].to_numpy(), return_inverse=True)
    ti = ((g['khung'] - pd.Timestamp(ngay)) // pd.Timedelta(minutes=15)).to_numpy()
    ra = {'dau': dau, 'ngay': ngay, 'doan': doan, 'so_loi': so_loi}
    for c, v in gt.items():
        tong, dem = np.zeros((K, len(doan))), np.zeros((K, len(doan)))
        np.add.at(tong, (ti, ni), np.nan_to_num(v))
        np.add.at(dem, (ti, ni), ~np.isnan(v))
        with np.errstate(invalid='ignore'):
            ra[c] = np.where(dem > 0, tong / np.maximum(dem, 1), np.nan).astype(np.float32)
        if c == 'r':
            ra['n_chup'] = dem.astype(np.uint8)
    # r từng lượt chụp 5 phút (288 × đoạn): tầng vàng không dùng, kho.py ghép thành r5 cho đặc trưng "lượt chụp cuối".
    r5 = np.full((3 * K, len(doan)), np.nan, np.float16)
    r5[((g['khung'] - pd.Timestamp(ngay)) // pd.Timedelta(minutes=5)).to_numpy(), ni] = gt['r']
    ra['r5'] = r5
    os.makedirs(GOM, exist_ok=True)
    np.savez(nho + '.tam.npz', **ra)
    os.replace(nho + '.tam.npz', nho)
    return ra


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    t0 = time.time()
    doan = pd.read_parquet(os.path.join(BAC, 'doan.parquet'))
    cd = pd.read_parquet(os.path.join(BAC, 'canh_doan.parquet'))
    tinh = pd.read_parquet(os.path.join(BAC, 'canh_tinh.parquet'))
    dai_canh = tinh['dai'].to_numpy()
    doan_cua = cd['doan'].to_numpy()

    # ── Silver TomTom -> (khung 15 phút × đoạn), gom riêng từng ngày (gom_ngay) rồi ghép ──
    bo_loi = bat_bo_loi()
    phan = [gom_ngay(tep, dai_canh, doan_cua, bo_loi)
            for tep in sorted(glob.glob(os.path.join(BAC, 'tomtom_canh', '*.parquet')))]
    if bo_loi:
        print(f'BO_LOI_NGUON: {sum(int(x["so_loi"]) for x in phan):,} dong (luot 5 phut x doan) trong {len(LOI_NGUON)} khoang loi '
              'nguon -> r, kmh = NaN')
    co_du_lieu = np.unique(np.concatenate([x['doan'] for x in phan]))  # đã sắp xếp
    N = len(co_du_lieu)
    vi_tri = pd.Series(np.arange(N), index=co_du_lieu)

    ngay0 = min(pd.Timestamp(str(x['ngay'])) for x in phan)
    ngay1 = max(pd.Timestamp(str(x['ngay'])) for x in phan)
    so_ngay = (ngay1 - ngay0).days + 1
    T = so_ngay * K
    moc = pd.date_range(ngay0, periods=T, freq='15min')
    R, KMH, DONG = (np.full((T, N), np.nan, np.float32) for _ in range(3))
    n_chup = np.zeros((T, N), np.uint8)
    for x in phan:
        a = (pd.Timestamp(str(x['ngay'])) - ngay0).days * K
        cot = np.searchsorted(co_du_lieu, x['doan'])
        for M, c in ((R, 'r'), (KMH, 'kmh'), (DONG, 'ty_le_dong'), (n_chup, 'n_chup')):
            M[a:a + K, cot] = x[c]
    del phan
    DONG = np.nan_to_num(DONG)

    def lui(M, k):
        """M dời k khung về quá khứ (giá trị ở t là M[t-k])."""
        out = np.full_like(M, np.nan)
        out[k:] = M[:-k]
        return out

    def toi(M, k):
        out = np.full_like(M, np.nan)
        out[:-k] = M[k:]
        return out

    with np.errstate(invalid='ignore'):
        cua_so = np.stack([R, lui(R, 1), lui(R, 2), lui(R, 3)])
        r_tb = np.nanmean(cua_so, axis=0)
        r_sd = np.nanstd(cua_so, axis=0)

    # ── Lân cận: đoạn đổ vào (thượng nguồn) và đoạn nhận (hạ nguồn) ──
    d = doan.set_index('doan').loc[co_du_lieu]
    ra_tu = pd.Series(np.arange(N), index=d['u_dau'].to_numpy())     # đoạn bắt đầu ở nút x
    vao_toi = pd.Series(np.arange(N), index=d['v_cuoi'].to_numpy())  # đoạn kết thúc ở nút x
    up = [(i, j) for i, u in enumerate(d['u_dau']) if u in vao_toi.index
          for j in np.atleast_1d(vao_toi.loc[u]) if j != i]
    dn = [(i, j) for i, v in enumerate(d['v_cuoi']) if v in ra_tu.index
          for j in np.atleast_1d(ra_tu.loc[v]) if j != i]

    def tb_lan_can(cap):
        if not cap:
            return np.full((T, N), np.nan, dtype=np.float32)
        a, b = np.array(cap).T
        A = sp.csr_matrix((np.ones(len(a)), (a, b)), shape=(N, N))
        m = ~np.isnan(R)
        tu = (A @ np.nan_to_num(R).T).T
        mau = (A @ m.T.astype(float)).T
        with np.errstate(invalid='ignore'):
            return np.where(mau > 0, tu / np.maximum(mau, 1), np.nan).astype(np.float32)
    R_UP, R_DN = tb_lan_can(up), tb_lan_can(dn)

    # ── Sự cố đang ghi trên đoạn ──
    SU_CO = np.zeros((T, N), dtype=np.float32); TRE = np.zeros((T, N), dtype=np.float32)
    # Đoạn của sự cố theo hình học CỦA TỪNG LẦN GHI (su_co_hinh.parquet), không theo hình dài nhất cả đời sự cố —
    # cách cũ cho mô hình biết trước hàng kẹt sẽ lan tới đâu (rò rỉ, QĐ-029 mục 5).
    sc = pd.read_parquet(os.path.join(BAC, 'su_co_hinh.parquet'), columns=['hinh_ma', 'canh'])
    sc_doan = sc.explode('canh').dropna()
    sc_doan['doan'] = doan_cua[sc_doan['canh'].astype(int)]
    sc_doan = sc_doan[sc_doan['doan'].isin(co_du_lieu)].drop_duplicates(['hinh_ma', 'doan'])
    kh = pd.concat([pd.read_parquet(t, columns=['khung', 'id', 'tre_s', 'hinh_ma'])
                    for t in glob.glob(os.path.join(BAC, 'su_co_khung', '*.parquet'))])
    kh = kh.merge(sc_doan[['hinh_ma', 'doan']], on='hinh_ma')
    kh['t'] = (kh['khung'] - ngay0) // pd.Timedelta('15min')
    kh = kh[(kh['t'] >= 0) & (kh['t'] < T)]
    kh = kh.groupby(['t', 'doan']).agg(so=('id', 'nunique'), tre=('tre_s', 'max')).reset_index()
    SU_CO[kh['t'], vi_tri[kh['doan']]] = kh['so']
    TRE[kh['t'], vi_tri[kh['doan']]] = kh['tre'].fillna(0)
    # Khung 15 phút KHÔNG có lần chụp sự cố nào là THIẾU dữ liệu (NaN), không phải "không có sự cố" (0).
    # Vd 09/11 23:26 → 11/11 16:56 TomTom từ chối vì hết credit (NHAT_KY 11/11).
    tep_lc = os.path.join(BAC, 'su_co_lan_chup.parquet')
    if not os.path.exists(tep_lc):
        raise SystemExit('Thieu du_lieu/bac/su_co_lan_chup.parquet: chay xu_ly/bac_su_co.py truoc')
    t_lc = ((pd.read_parquet(tep_lc, columns=['khung'])['khung'] - ngay0) // pd.Timedelta('15min')).to_numpy()
    co_lc = np.zeros(T, dtype=bool)
    co_lc[t_lc[(t_lc >= 0) & (t_lc < T)]] = True
    SU_CO[~co_lc] = np.nan
    TRE[~co_lc] = np.nan
    print(f'Su co: {int((~co_lc).sum())}/{T} khung 15 phut khong co lan chup nao -> NaN')

    # ── Tĩnh theo đoạn ──
    tinh['doan'] = doan_cua
    t_doan = tinh[tinh['doan'].isin(co_du_lieu)].groupby('doan').agg(
        so_lan=('so_lan', 'max'), trung_gian=('trung_gian', 'max'),
        **{c: (c, 'max') for c in tinh.columns if c.startswith('poi_')},
        diem_thoi_tiet=('diem_thoi_tiet', 'first')).loc[co_du_lieu]
    ngap = pd.read_parquet(os.path.join(BAC, 'ngap_canh.parquet'))
    ngap['doan'] = doan_cua[ngap['chi_so']]
    de_mua = np.isin(co_du_lieu, ngap.loc[ngap['nguyen_nhan'] == 'mua', 'doan'])
    de_trieu = np.isin(co_du_lieu, ngap.loc[ngap['nguyen_nhan'] == 'trieu_cuong', 'doan'])

    # ── Thời tiết DỰ BÁO: bản phát hành gần nhất trước t, theo điểm thời tiết của đoạn ──
    db = pd.read_parquet(os.path.join(BAC, 'thoi_tiet_du_bao.parquet'),
                         columns=['phat_hanh', 'diem', 'thoi_gian', 'precipitation', 'precipitation_probability'])
    diem_ten = list(t_doan['diem_thoi_tiet'].cat.categories)
    MUA = np.full((T, len(diem_ten), 2), np.nan, dtype=np.float32)
    KN = np.full((T, len(diem_ten)), np.nan, dtype=np.float32)
    gio_t = moc.floor('h')
    for k, ten in enumerate(diem_ten):
        x = db[db['diem'] == ten]
        for lech in (0, 1):
            muc_tieu = pd.DataFrame({'t': moc, 'gio': gio_t + pd.Timedelta(hours=lech)})
            y = x.rename(columns={'thoi_gian': 'gio'}).sort_values('phat_hanh')
            # Với mỗi (t, giờ đích): bản có phat_hanh <= t, mới nhất.
            m = pd.merge_asof(muc_tieu.sort_values('t'), y, left_on='t', right_on='phat_hanh', by='gio',
                              direction='backward')
            m = m.sort_values('t')
            MUA[:, k, lech] = m['precipitation'].to_numpy()
            if lech == 1:
                KN[:, k] = m['precipitation_probability'].to_numpy()
    di = t_doan['diem_thoi_tiet'].cat.codes.to_numpy()

    # ── Lịch ──
    lich = pd.read_parquet(os.path.join(BAC, 'lich.parquet')).set_index('ngay')
    l = lich.loc[moc.normalize()]
    gio = (moc.hour + moc.minute / 60).to_numpy()
    thu = moc.dayofweek.to_numpy()

    os.makedirs(RA, exist_ok=True)
    cot = None
    for nd in range(so_ngay):
        a, b = nd * K, (nd + 1) * K
        sl = slice(a, b)
        ngay = moc[a].date()
        cot_doc = {
            'khung': np.repeat(moc[sl].to_numpy(), N), 'doan': np.tile(co_du_lieu, K).astype(np.int32),
            'r': R[sl].ravel(), 'kmh': KMH[sl].ravel(), 'n_chup': n_chup[sl].ravel(),
            'r_tru_1': lui(R, 1)[sl].ravel(), 'r_tru_2': lui(R, 2)[sl].ravel(), 'r_tru_4': lui(R, 4)[sl].ravel(),
            'r_tb_1h': r_tb[sl].ravel(), 'r_sd_1h': r_sd[sl].ravel(),
            'r_hom_qua': lui(R, K)[sl].ravel() if T > K else np.full((b - a) * N, np.nan, np.float32),
            'r_tuan_truoc': lui(R, 7 * K)[sl].ravel() if T > 7 * K else np.full((b - a) * N, np.nan, np.float32),
            'r_thuong': R_UP[sl].ravel(), 'r_ha': R_DN[sl].ravel(),
            'ty_le_dong': DONG[sl].ravel(), 'su_co': SU_CO[sl].ravel(), 'tre_su_co_s': TRE[sl].ravel(),
            'gio_sin': np.repeat(np.sin(2 * np.pi * gio[sl] / 24), N).astype(np.float32),
            'gio_cos': np.repeat(np.cos(2 * np.pi * gio[sl] / 24), N).astype(np.float32),
            'thu_sin': np.repeat(np.sin(2 * np.pi * thu[sl] / 7), N).astype(np.float32),
            'thu_cos': np.repeat(np.cos(2 * np.pi * thu[sl] / 7), N).astype(np.float32),
            'cuoi_tuan': np.repeat(l['cuoi_tuan'].to_numpy()[sl], N),
            'nghi': np.repeat(l['nghi'].to_numpy()[sl], N),
            'di_hoc': np.repeat(l['di_hoc'].to_numpy()[sl], N),
            'quanh_tet': np.repeat(l['quanh_tet'].to_numpy()[sl], N),
            'mua_db_0': MUA[sl][:, di, 0].ravel(), 'mua_db_1': MUA[sl][:, di, 1].ravel(),
            'kn_mua_db_1': KN[sl][:, di].ravel(),
            'loai': np.tile(d['loai'].to_numpy(), K), 'dai': np.tile(d['dai'].to_numpy(), K).astype(np.float32),
            'so_lan': np.tile(t_doan['so_lan'].to_numpy(), K).astype(np.float32),
            'trung_gian': np.tile(t_doan['trung_gian'].to_numpy(), K).astype(np.float32),
            **{c: np.tile(t_doan[c].to_numpy(), K) for c in t_doan.columns if c.startswith('poi_')},
            'de_ngap_mua': np.tile(de_mua, K), 'de_ngap_trieu': np.tile(de_trieu, K),
            'y_15': toi(R, 1)[sl].ravel(), 'y_30': toi(R, 2)[sl].ravel(), 'y_60': toi(R, 4)[sl].ravel(),
        }
        df = pd.DataFrame(cot_doc)
        giu = (df['n_chup'] > 0) | df['y_15'].notna()           # bỏ dòng hoàn toàn trống
        if bo_loi:
            # Khung trong khoảng lỗi nguồn: GIỮ dòng (r, kmh = NaN) để lưới khung 15 phút liền mạch. BangHoc
            # (ho_so_mo_rong) và hoc_sau_hcm.nap_vang đánh chỉ số khung theo các khung có dòng: mất trọn 65 khung
            # 31/10 thì BangHoc dừng, còn nap_vang nối 06:00 với 22:30 như hai khung liền nhau (bắt được 28/11).
            giu |= trong_khoang_da_biet(df['khung'])
        df = df[giu]
        for c in df.columns:
            if df[c].dtype == np.float64:
                df[c] = df[c].astype(np.float32)
        df['loai'] = df['loai'].astype('category')
        df.to_parquet(os.path.join(RA, f'{ngay}.parquet'), index=False, compression='zstd')
        cot = list(df.columns)
        print(f'{ngay}: {len(df):,} dong, {df["doan"].nunique():,} doan, '
              f'co y_15 {df["y_15"].notna().mean():.1%}, co kmh {df["kmh"].notna().mean():.1%}')

    with open(os.path.join(RA, '_mo_ta.json'), 'w', encoding='utf-8') as f:
        json.dump({'cot': cot, 'so_doan': int(N), 'tu': str(ngay0.date()), 'den': str(ngay1.date()),
                   'ma_do_thi': str(pd.read_parquet(os.path.join(BAC, 'su_co.parquet'), columns=['ma_do_thi'])
                                    ['ma_do_thi'].iloc[0]),
                   'bo_loi_nguon': bool(bo_loi), 'khoang_loi_nguon': [list(x[:2]) for x in LOI_NGUON] if bo_loi else [],
                   'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S')}, f, ensure_ascii=False, indent=1)
    print(f'{N:,} doan co du lieu, {so_ngay} ngay, {len(cot)} cot, {time.time() - t0:.0f}s')


if __name__ == '__main__':
    main()

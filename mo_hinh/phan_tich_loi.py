"""
Phân tích chỗ sai của GBM + hồ sơ (QĐ-032) theo loại ngày, giờ đích, loại đường, tình trạng hiện tại, độ đổi — trên tuần
kiểm của lần CHẠY THỬ (học tới 19/11 19:45, kiểm 20/11 → 26/11 18:45; dữ liệu ĐÃ THẤY, cắt cứng ở 26/11 18:45).
Chỉ để chuẩn bị ý cho lần train cuối. KHÔNG đổi cấu hình lần 03/12 (QĐ-040 đã đăng ký trước).

  python phan_tich_loi.py              tầm 60 phút (mặc định)
  python phan_tich_loi.py 30           tầm 30 phút
  thêm --lam-lai                       dựng lại bảng dự báo (mặc định dùng lại tệp đã lưu)

Ra: mo_hinh/ket_qua/phan_tich_loi_thu/du_bao_<tầm>.parquet, bang_<tầm>.json (không lên git: số từ dữ liệu TomTom).
"""
import json
import os
import sys
import time

import joblib
import numpy as np
import pandas as pd

from dac_trung import NHAN, BangHoc
from kiem_tuan_moi import du_gbm, moc
from moc_so_sanh import RA, LichSu
from train_giua_ky import CHE_DO

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
CD = CHE_DO['thu']
TEP_MH = os.path.join(RA, 'gbm_ls_qd032_hoc_toi_20261119_1945_thu.joblib')
RA_PT = os.path.join(RA, 'phan_tich_loi_thu')
CACH = ['gbm', 'ho_so', 'lich_su', 'giu_nguyen']


def loai_ngay(khung):
    """ngay_thuong / thu_bay / chu_nhat / le (nghỉ lễ rơi vào ngày thường, theo du_lieu/bac/lich.parquet)."""
    lich = pd.read_parquet(os.path.join(GOC, 'du_lieu', 'bac', 'lich.parquet'), columns=['ngay', 'nghi', 'cuoi_tuan'])
    le = pd.to_datetime(lich.loc[lich['nghi'] & ~lich['cuoi_tuan'], 'ngay']).dt.normalize()
    thu = khung.dt.dayofweek.to_numpy()
    return np.select([khung.dt.normalize().isin(le).to_numpy(), thu == 5, thu == 6],
                     ['le', 'thu_bay', 'chu_nhat'], 'ngay_thuong')


def bang_nhom(t, nhom):
    """MAE (điểm %) từng cách theo nhóm; GBM thấp hơn lịch sử / hồ sơ bao nhiêu %; sai lệch có dấu của GBM (dương =
    đoán nhanh hơn thật); tỉ trọng ô và tỉ trọng tổng sai của GBM mà nhóm gánh."""
    nhom = pd.Series(np.asarray(nhom), index=t.index)
    e = pd.DataFrame({c: (t[c] - t['y']).abs() * 100 for c in CACH})
    g = e.groupby(nhom, observed=True)
    kq = g.mean().round(3)
    kq['gbm_hon_ls_pt'] = (100 * (1 - kq['gbm'] / kq['lich_su'])).round(1)
    kq['gbm_hon_hs_pt'] = (100 * (1 - kq['gbm'] / kq['ho_so'])).round(1)
    kq['lech_gbm'] = ((t['gbm'] - t['y']) * 100).groupby(nhom, observed=True).mean().round(2)
    kq['o_pt'] = (100 * g.size() / len(t)).round(1)
    kq['sai_gbm_pt'] = (100 * e['gbm'].groupby(nhom, observed=True).sum() / e['gbm'].sum()).round(1)
    return kq


def dung_bang(h):
    y = NHAN[h]
    t0 = time.time()
    bang = BangHoc(het_hoc=CD['het_hoc'], cuoi=CD['cuoi'])
    if pd.Timestamp(bang.khung[-1]) > pd.Timestamp(CD['cuoi']):
        sys.exit('DUNG: du lieu vuot moc cat chay thu (QĐ-040: khong cham tuan 27/11 ->)')
    mh = joblib.load(TEP_MH)
    if mh['dac_trung'] != bang.dac_trung:
        sys.exit('DUNG: dac trung khac luc luu mo hinh chay thu')
    kiem = bang.kiem[bang.kiem['khung'] >= pd.Timestamp(CD['dau_kiem'])]
    b = bang.nhan(kiem, y)
    ls = LichSu(bang.hoc)
    m, _ = moc(bang, ls, b, h)
    # Thử: tra lịch sử kiểu CUỐI TUẦN (đoạn, cuối tuần, ô giờ đích) — ngày lễ giữa tuần có giống cuối tuần không?
    dich = b['khung'] + pd.Timedelta(minutes=int(h))
    q = pd.DataFrame({'doan': b['doan'].to_numpy(), 'cuoi': True,
                      'o': (dich.dt.hour * 4 + dich.dt.minute // 15).to_numpy()}).join(ls.m2, on=['doan', 'cuoi', 'o'])
    t = pd.DataFrame({'khung': b['khung'].to_numpy(), 'doan': b['doan'].to_numpy(),
                      'loai': b['loai'].astype(str).to_numpy(), 'r': b['r'].to_numpy(), 'y': b[y].to_numpy(),
                      'gbm': du_gbm(bang, mh, b, h), **m,
                      'lich_su_kieu_ct': q['m2'].fillna(pd.Series(m['lich_su'])).to_numpy()})
    print(f'dung bang + du bao {h} phut: {len(t):,} o, {time.time() - t0:.0f}s', flush=True)
    return t


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    pd.set_option('display.width', 250)
    pd.set_option('display.max_columns', 20)
    h = next((a for a in sys.argv[1:] if a in NHAN), '60')
    os.makedirs(RA_PT, exist_ok=True)
    tep = os.path.join(RA_PT, f'du_bao_{h}.parquet')
    if os.path.exists(tep) and '--lam-lai' not in sys.argv:
        t = pd.read_parquet(tep)
    else:
        t = dung_bang(h)
        t.to_parquet(tep)
    if t['khung'].max() > pd.Timestamp(CD['cuoi']):
        sys.exit('DUNG: bang co khung sau moc cat chay thu')

    t['loai_ngay'] = loai_ngay(t['khung'])
    dich = t['khung'] + pd.Timedelta(minutes=int(h))
    t['gio_dich'] = dich.dt.hour
    ra = {'tam': h, 'kiem_tu': str(t['khung'].min()), 'kiem_toi': str(t['khung'].max()), 'o': int(len(t))}

    def in_bang(ten, kq):
        print(f'\n== {ten}\n{kq.to_string()}', flush=True)
        ra[ten] = json.loads(kq.to_json(orient='index', force_ascii=False))

    in_bang('theo loai ngay', bang_nhom(t, t['loai_ngay']))

    le = t[t['loai_ngay'] == 'le']
    if len(le):
        e = {c: float(((le[c] - le['y']).abs() * 100).mean()) for c in ['gbm', 'ho_so', 'lich_su', 'lich_su_kieu_ct']}
        print(f'\n== ngay le: MAE neu tra lich su kieu cuoi tuan {e["lich_su_kieu_ct"]:.3f} '
              f'(lich su theo thu {e["lich_su"]:.3f}, ho so {e["ho_so"]:.3f}, GBM {e["gbm"]:.3f})')
        ra['ngay_le_thu_kieu_cuoi_tuan'] = {k: round(v, 3) for k, v in e.items()}
        in_bang('ngay le theo gio dich', bang_nhom(le, le['gio_dich']))

    nt = t[t['loai_ngay'] == 'ngay_thuong']
    in_bang('ngay thuong theo gio dich', bang_nhom(nt, nt['gio_dich']))
    in_bang('ngay thuong theo loai duong', bang_nhom(nt, nt['loai']))
    in_bang('ngay thuong theo tinh trang hien tai',
            bang_nhom(nt, pd.cut(nt['r'], [-np.inf, 0.4, 0.75, np.inf], right=False, labels=['ket', 'cham', 'thong'])))
    in_bang('ngay thuong theo do doi |y - r| (diem %)',
            bang_nhom(nt, pd.cut((nt['y'] - nt['r']).abs() * 100, [-0.1, 5, 15, 30, 101],
                                 labels=['0-5', '5-15', '15-30', '>30'])))

    # Sai có dồn vào ít đoạn không: đoạn xếp theo MAE GBM, 10% đoạn tệ nhất gánh bao nhiêu tổng sai.
    e_doan = ((nt['gbm'] - nt['y']).abs() * 100).groupby(nt['doan']).agg(['mean', 'sum', 'size'])
    e_doan = e_doan.sort_values('mean', ascending=False)
    top = e_doan.head(max(1, len(e_doan) // 10))
    ra['tap_trung'] = {'so_doan': int(len(e_doan)), 'top10pt_doan_ganh_sai_pt': round(100 * top['sum'].sum() / e_doan['sum'].sum(), 1),
                       'top10pt_doan_mae': round(float(top['sum'].sum() / top['size'].sum()), 3),
                       'con_lai_mae': round(float(e_doan['sum'].iloc[len(top):].sum() / e_doan['size'].iloc[len(top):].sum()), 3)}
    print(f'\n== tap trung (ngay thuong): {ra["tap_trung"]}')

    with open(os.path.join(RA_PT, f'bang_{h}.json'), 'w', encoding='utf-8') as f:
        json.dump(ra, f, ensure_ascii=False, indent=1)
    print(f'\n-> {RA_PT}')


if __name__ == '__main__':
    main()

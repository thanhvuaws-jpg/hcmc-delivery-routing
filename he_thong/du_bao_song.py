"""
Dự báo trực tiếp cho API (QĐ-073): mỗi lượt chụp TomTom 5 phút -> r dự báo 15 / 30 / 60 phút của mọi đoạn, ghi một tệp nhỏ.

  chuẩn bị (một lần mỗi ngày) : mo_hinh/truc_tiep.Dem từ du_lieu/kho  -> du_lieu/bac/du_bao_song/dem_<ngày>.npz
                                 + nét riêng từng cạnh (dinh_tuyen/du_bao_canh.py, QĐ-075) -> net_canh_<ngày>.npz
  mỗi lượt chụp               : tầng bạc / tầng nóng -> r từng đoạn -> TrucTiep -> du_lieu/bac/du_bao_song/<ngày>/HHMM.npz

API (he_thong/api/dich_vu.py) chỉ ĐỌC tệp HHMM.npz: không phải nạp mô hình, không chờ tính. Tệp ghi qua tên tạm rồi đổi tên nên API
không bao giờ thấy tệp dở. Kết quả tính từ dữ liệu TomTom: không lên git.

Chạy:  python he_thong/du_bao_song.py --ngay=2026-12-22 [--toi=08:30]     bù mọi lượt chụp của một ngày
       (vòng 5 phút: he_thong/cap_nhat_nhanh.py gọi thẳng lớp DuBaoSong)
"""
import glob
import os
import sys
import time

import numpy as np
import pandas as pd

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path[:0] = [os.path.join(GOC, 'mo_hinh'), os.path.join(GOC, 'dinh_tuyen')]

BAC = os.path.join(GOC, 'du_lieu', 'bac')
RA = os.path.join(BAC, 'du_bao_song')
MO_HINH = os.path.join(GOC, 'mo_hinh', 'ket_qua', 'mo_hinh_song')      # {15,30,60}.json, doan_f.npz (mo_hinh/dong_goi.py)
TAM = (15, 30, 60)
COT = ['khung', 'chi_so', 'muc', 'phu']


class GomDoan:
    """Bảng cạnh của một lượt chụp -> r (N,) theo đoạn, đúng phép tính của xu_ly/vang.gom_ngay (TB theo dài × phần mở)."""

    def __init__(self, doan):
        self.dai = pd.read_parquet(os.path.join(BAC, 'canh_tinh.parquet'), columns=['dai'])['dai'].to_numpy(np.float64)
        cd = pd.read_parquet(os.path.join(BAC, 'canh_doan.parquet'), columns=['doan'])['doan'].to_numpy()
        self.N = len(doan)
        vt = np.searchsorted(doan, cd)
        self.cot = np.where((vt < self.N) & (doan[np.minimum(vt, self.N - 1)] == cd), vt, self.N)       # đoạn lạ -> cột thừa

    def __call__(self, chi_so, muc, phu):
        w, n = self.dai[chi_so] * phu / 100, self.cot[chi_so]
        tong = np.bincount(n, np.asarray(muc, np.float64) / 100 * w, self.N + 1)[:self.N]
        ts = np.bincount(n, w, self.N + 1)[:self.N]
        return np.where(ts > 0, tong / np.where(ts > 0, ts, 1), np.nan)


class DuBaoSong:
    def __init__(self, ngay, mo_hinh=MO_HINH):
        from truc_tiep import Dem, TrucTiep, Tui, lich_ngay
        self.ngay = f'{pd.Timestamp(ngay):%Y-%m-%d}'
        with np.load(os.path.join(mo_hinh, 'doan_f.npz')) as z:
            doan_f = {k: z[k] for k in z.files}
        self.ma = str(doan_f.pop('ma'))
        doan_mh = doan_f.pop('doan')
        tep = os.path.join(RA, f'dem_{self.ngay}.npz')
        z = Dem.doc(tep) if os.path.exists(tep) else None
        if z is None or str(z['ma']) != self.ma:
            from kho import Kho
            kho = Kho(pd.Timestamp(self.ngay) - pd.Timedelta(minutes=15))
            if kho.khung[-1] != pd.Timestamp(self.ngay) - pd.Timedelta(minutes=15):
                raise RuntimeError(f'du_lieu/kho moi toi {kho.khung[-1]}, chua du bao duoc ngay {self.ngay}: chay mo_hinh/kho.py')
            os.makedirs(RA, exist_ok=True)
            # Đoạn mới xuất hiện sau lúc học: thống kê để trống, LightGBM tự xử lý ô trống.
            vt = pd.Index(doan_mh).get_indexer(kho.doan)
            def xep(k, v):                                         # hệ số hồi quy (2, N, S): đoạn mới dùng TB của cả mạng
                truc = 1 if k.startswith('hs_') else 0
                w = np.take(v, np.maximum(vt, 0), truc).astype(np.float32)
                la = vt < 0
                if truc:
                    w[:, la] = v.mean(1, keepdims=True)
                else:
                    w[la] = np.nan
                return w
            doan_f = {k: xep(k, v) for k, v in doan_f.items()}
            z = Dem.dung(kho, self.ngay, doan_f)
            z['ma'] = self.ma
            np.savez(tep + '.tam.npz', **z)
            os.replace(tep + '.tam.npz', tep)
        from du_bao_canh import DuBaoCanh
        DuBaoCanh(self.ngay, RA)                                   # ghi net_canh_<ngày>.npz nếu chưa có, cho bộ tìm đường của API
        self.doan, self._z, self._lich = z['doan'], z, lich_ngay(self.ngay)
        self.mh = {h: Tui(mo_hinh, h) for h in TAM}
        self.gom, self.r = GomDoan(self.doan), {}                  # r: {lượt chụp: r (N,)} đã đọc trong ngày
        self.tt = TrucTiep(z, self._lich, self.mh)

    def _doc_moi(self, toi):
        """Đọc các lượt chụp của ngày chưa có trong self.r (tầng bạc rồi tầng nóng); trả danh sách lượt mới."""
        moi, ngay0 = [], pd.Timestamp(self.ngay)
        het = pd.Timestamp(f'{self.ngay} {toi}') if toi else ngay0 + pd.Timedelta(days=1)
        tep = os.path.join(BAC, 'tomtom_canh', f'{self.ngay}.parquet')
        if not self.r and os.path.exists(tep):
            for k, g in pd.read_parquet(tep, columns=COT).groupby('khung'):
                if k <= het:
                    self.r[k] = self.gom(g['chi_so'].to_numpy(), g['muc'].to_numpy(), g['phu'].to_numpy())
                    moi.append(k)
        for t in glob.glob(os.path.join(BAC, 'tomtom_nong', self.ngay, '*.parquet')):
            k = pd.Timestamp(f'{self.ngay} {os.path.basename(t)[:2]}:{os.path.basename(t)[2:4]}')
            if k <= het and k not in self.r:
                g = pd.read_parquet(t, columns=COT)
                self.r[k] = self.gom(g['chi_so'].to_numpy(), g['muc'].to_numpy(), g['phu'].to_numpy())
                moi.append(k)
        return sorted(moi)

    def cap_nhat(self, toi=None):
        """Đưa mọi lượt chụp mới vào trạng thái rồi ghi dự báo của lượt cuối. Lượt chụp CŨ hơn tới muộn (vòng nhanh bù giờ trước)
        thì dựng lại trạng thái từ đầu ngày: mỗi lượt vài mili giây. Trả lượt cuối, None nếu không có gì mới."""
        from truc_tiep import TrucTiep
        moi = self._doc_moi(toi)
        if not moi:
            return None
        if (moi[0] - self.tt.ngay) // pd.Timedelta(minutes=5) <= self.tt.luot:
            self.tt, moi = TrucTiep(self._z, self._lich, self.mh), sorted(self.r)
        for k in moi:
            self.tt.them(k, self.r[k])
        if self.tt.luot < 2:                                       # hôm nay chưa đủ ba lượt chụp
            return None
        du = self.tt.du_bao()
        thu_muc = os.path.join(RA, self.ngay)
        os.makedirs(thu_muc, exist_ok=True)
        tep = os.path.join(thu_muc, f'{moi[-1]:%H%M}.npz')
        np.savez_compressed(tep + '.tam.npz', doan=self.doan.astype(np.int32), ma=self.ma,
                            r=np.round(self.tt.p.R[-1] * 100, 1).astype(np.float16),        # TB ba lượt chụp cuối
                            **{f'du_{h}': np.round(q * 100, 1).astype(np.float16) for h, q in du.items()})
        os.replace(tep + '.tam.npz', tep)
        return moi[-1]


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = dict(x[2:].split('=', 1) for x in sys.argv[1:] if '=' in x)
    t0 = time.time()
    s = DuBaoSong(a['ngay'])
    t1 = time.time()
    luc = s.cap_nhat(a.get('toi'))
    print(f'{s.ngay}: chuan bi {t1 - t0:.1f}s, {len(s.r)} luot chup {time.time() - t1:.1f}s, du bao luc {luc}')


if __name__ == '__main__':
    main()

"""
Bảng dữ liệu và đặc trưng dùng chung cho các script dự báo (moc_so_sanh, kiem_doan_mo, ablation): cùng một cách
chia theo thời gian và cùng đặc trưng, để số của các script so được với nhau.

Chia: 70% khung đầu để học, chừa KHOANG_HO khung (nhãn 60 phút của khung học cuối không rơi vào kiểm tra), phần
sau để kiểm tra. Mọi đặc trưng ở khung t chỉ dùng thông tin có tới t.

Đặc trưng thêm ngoài tầng vàng:
  r_ls_dich, ls_tru_r, lech_ls  hồ sơ lịch sử của đoạn ở giờ đích, khoảng cách tới nó, độ lệch hiện tại so với
                                bình thường (ho_so_lich_su.py, đã chống rò rỉ, QĐ-020);
  chung, chung_1h               TÌNH TRẠNG CHUNG TOÀN MẠNG: TB (r − hồ sơ) của mọi đoạn ở khung t và thay đổi so với
                                1 giờ trước. M5 (QĐ-021): phần lớn tương quan giữa các đoạn xa nhau là biến động
                                chung (mưa, ngày vắng…), nên báo thẳng cho mô hình.
"""
import glob
import os
import warnings

import numpy as np
import pandas as pd

from ho_so_lich_su import ho_so_mo_rong

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
VANG = os.path.join(GOC, 'du_lieu', 'vang')
TY_LE_HOC = 0.7
KHOANG_HO = 4                   # 4 khung = 60 phút
NHAN = {'15': 'y_15', '30': 'y_30', '60': 'y_60'}

# Nhóm đặc trưng để đo đóng góp (ablation): câu hỏi 3 của đề tài là sự cố và thời tiết.
NHOM = {
    'su_co': ['su_co', 'tre_su_co_s', 'ty_le_dong'],
    'thoi_tiet': ['mua_db_0', 'mua_db_1', 'kn_mua_db_1'],
    'lan_can': ['r_thuong', 'r_ha'],
    'ho_so': ['r_ls_dich', 'ls_tru_r', 'lech_ls'],
    'chung': ['chung', 'chung_1h'],
}
THEM_THU = ['r_thu_dich', 'thu_tru_r', 'lech_thu']   # hồ sơ theo từng thứ, chỉ khi BangHoc(ho_so_thu=True) (QĐ-051)


def tra_bo_nho_dem():
    """Trả vùng nhớ pyarrow giữ lại sau khi đọc parquet (mimalloc không tự trả). 08/12: đọc tầng vàng xong tiến trình
    cam kết 12 GB dù bảng chỉ 3,2 GB → train GBM hết bộ nhớ; trả xong còn 7,9 GB. Không đổi dữ liệu hay kết quả."""
    import gc
    gc.collect()
    try:
        import pyarrow as pa
        pa.default_memory_pool().release_unused()
    except (ImportError, AttributeError):
        pass


def chung_toan_mang(R, H):
    """TB (r − hồ sơ) trên mọi đoạn ở từng khung; khung không có số đo nào -> NaN."""
    with warnings.catch_warnings():
        warnings.simplefilter('ignore', RuntimeWarning)
        return np.nanmean(R - H, axis=1).astype(np.float32)


class BangHoc:
    def __init__(self, het_hoc=None, cuoi=None, ho_so_thu=False):
        """het_hoc: mốc cắt CỐ ĐỊNH (khung học cuối) thay cho 70% khung đầu — để dự báo dữ liệu mới bằng mô hình đã train
        mà phần học, hồ sơ, tình trạng chung không đổi theo lượng dữ liệu (du_bao_moi.py).
        cuoi: bỏ hẳn mọi khung SAU mốc này (như thể dữ liệu chỉ tới đó) — chạy thử lần train 03/12 trên mốc đã thấy mà
        không đụng tuần kiểm tra chưa ai nhìn (train_giua_ky.py --thu, QĐ-040). Mặc định None: dùng hết, như cũ.
        ho_so_thu: thêm 3 đặc trưng hồ sơ theo TỪNG THỨ (THEM_THU, QĐ-051). Mặc định tắt: X giữ đúng cột của các mô hình
        đã lưu."""
        d = pd.concat([pd.read_parquet(t) for t in sorted(glob.glob(os.path.join(VANG, '*.parquet')))],
                      ignore_index=True)
        if cuoi is not None:
            d = d[d['khung'] <= pd.Timestamp(cuoi)].reset_index(drop=True)
        tra_bo_nho_dem()
        self.ho_so_thu = ho_so_thu
        self.d = d
        self.khung = np.sort(d['khung'].unique())
        self.cat = (int(len(self.khung) * TY_LE_HOC) if het_hoc is None else
                    int(np.searchsorted(self.khung, np.datetime64(pd.Timestamp(het_hoc)), side='right')))
        self.het_hoc = self.khung[self.cat - 1]
        self.dau_kiem = self.khung[min(self.cat + KHOANG_HO, len(self.khung) - 1)]
        self.kiem = d[d['khung'] >= self.dau_kiem]
        doan = np.sort(d['doan'].unique())
        self.fi = np.searchsorted(self.khung, d['khung'].to_numpy())
        self.ni = np.searchsorted(doan, d['doan'].to_numpy())
        self.R = np.full((len(self.khung), len(doan)), np.nan, dtype=np.float32)
        self.R[self.fi, self.ni] = d['r'].to_numpy()
        self.dat_bo_dau(0.0)

    def dat_bo_dau(self, bo_dau):
        """Phần học = khung [dau, cat) với dau = bo_dau × cat: bỏ bớt NGÀY CŨ NHẤT (đường cong học,
        duong_cong_hoc.py). Hồ sơ và tình trạng chung cũng chỉ tính từ phần còn lại. Phần kiểm tra giữ nguyên."""
        d = self.d
        self.dau = int(self.cat * bo_dau)
        self.dau_hoc = self.khung[self.dau]
        self.hoc = d[(d['khung'] >= self.dau_hoc) & (d['khung'] <= self.het_hoc)]
        bo = {'khung', 'doan', *NHAN.values()}
        # Cột chưa có ít nhất 2 giá trị trong phần học (vd r_tuan_truoc khi chưa đủ tuần) thì bỏ —
        # scikit-learn không chia khoảng được, và cột đó cũng chưa có gì để học.
        self.bo_vi_trong = [c for c in d.columns if c not in bo and self.hoc[c].nunique(dropna=True) < 2]
        self.dac_trung = [c for c in d.columns if c not in bo and c not in self.bo_vi_trong]
        # H có thêm KHOANG_HO khung sau khung cuối: khung mới nhất cũng có hồ sơ ở giờ đích (QĐ-029 mục 6).
        self.H = ho_so_mo_rong(self.R, pd.DatetimeIndex(self.khung), self.cat, self.dau, KHOANG_HO)
        self.H7 = (ho_so_mo_rong(self.R, pd.DatetimeIndex(self.khung), self.cat, self.dau, KHOANG_HO, theo_thu=True)
                   if self.ho_so_thu else None)
        self.chung = chung_toan_mang(self.R, self.H[:len(self.khung)])
        self.so_o_chung_co = int(np.isfinite(self.chung).sum())

    def nhan(self, phan, y_cot):
        """Các dòng có r hiện tại và có nhãn y_cot."""
        return phan[phan[y_cot].notna() & phan['r'].notna()]

    def vi_tri(self, dong):
        """Chỉ số khung và đoạn của các dòng trong R / H: tra theo chỉ số dòng gốc của d (dòng phải giữ chỉ số đó)."""
        vt = dong.index.to_numpy()
        return self.fi[vt], self.ni[vt]

    def X(self, dong, phut, co_ho_so=True):
        """Ma trận đặc trưng của các dòng cho tầm dự báo `phut` phút, kiểu float32. Mỗi dòng chỉ tra thông tin của
        chính nó, nên X của một phần dòng = phần tương ứng của X cả bảng."""
        X = dong[self.dac_trung].copy()
        X['loai'] = X['loai'].cat.codes
        if co_ho_so:
            f, n = self.vi_tri(dong)
            dich = f + phut // 15
            r = dong['r'].to_numpy()
            h_dich = np.where(dich < len(self.H), self.H[np.minimum(dich, len(self.H) - 1), n], np.nan)
            X['r_ls_dich'] = h_dich
            X['ls_tru_r'] = h_dich - r
            X['lech_ls'] = r - self.H[f, n]
            X['chung'] = self.chung[f]
            X['chung_1h'] = self.chung[f] - np.where(f >= 4, self.chung[np.maximum(f - 4, 0)], np.nan)
            if self.ho_so_thu:
                h7 = np.where(dich < len(self.H7), self.H7[np.minimum(dich, len(self.H7) - 1), n], np.nan)
                X['r_thu_dich'] = h7
                X['thu_tru_r'] = h7 - r
                X['lech_thu'] = r - self.H7[f, n]
        return X.astype(np.float32)


class BangGon(BangHoc):
    """Như BangHoc với mốc học cố định (cùng khung, R, hồ sơ, tình trạng chung, đặc trưng) nhưng KHÔNG giữ cả bảng d
    (QĐ-057). BangHoc gộp mọi tệp ngày rồi chép phần học / kiểm tra / a / X: đỉnh 12,9 GiB ở 5 tuần, 12 tuần không vừa
    máy 16 GB. Ở đây đọc lần lượt từng tệp: lượt đầu chỉ giữ 3 cột hẹp (khung, đoạn, r) để dựng R; dòng học lấy lại
    theo tệp bằng hoc_mau(), chỉ giữ dòng được chọn.
    Không có d / hoc / kiem; X() tra vị trí theo cột khung, đoạn. Chỉ có phần học bắt đầu từ khung đầu tiên (bo_dau = 0)."""

    def __init__(self, het_hoc, cuoi=None, ho_so_thu=False):
        self.ho_so_thu = ho_so_thu
        self.tep = sorted(glob.glob(os.path.join(VANG, '*.parquet')))
        self.cuoi = None if cuoi is None else pd.Timestamp(cuoi)
        self.moc_hoc = pd.Timestamp(het_hoc)
        self.d = self.hoc = self.kiem = None
        bo = {'khung', 'doan', *NHAN.values()}
        hep, cot, gt = [], None, {}
        self.so_hoc = {y: [] for y in NHAN.values()}          # số dòng học có r và nhãn, theo từng tệp
        for t in self.tep:
            d = self._doc(t)
            if cot is None:
                cot = [c for c in d.columns if c not in bo]
                gt = {c: set() for c in cot}
            hep.append(d[['khung', 'doan', 'r']].copy())
            h = d[d['khung'] <= self.moc_hoc]
            for c in cot:                                     # đủ 2 giá trị khác nhau thì thôi xét cột đó
                if len(gt[c]) < 2:
                    gt[c].update(list(h[c].dropna().unique()[:2]))
            co_r = h['r'].notna()
            for y in self.so_hoc:
                self.so_hoc[y].append(int((h[y].notna() & co_r).sum()))
            del d, h, co_r
            tra_bo_nho_dem()
        hep = pd.concat(hep, ignore_index=True)
        self.khung = np.sort(hep['khung'].unique())
        self.doan = np.sort(hep['doan'].unique())
        self.cat = int(np.searchsorted(self.khung, np.datetime64(self.moc_hoc), side='right'))
        if self.cat < 1:
            raise ValueError(f'het_hoc {self.moc_hoc} truoc khung dau tien {self.khung[0]}')
        self.het_hoc = self.khung[self.cat - 1]
        self.dau_kiem = self.khung[min(self.cat + KHOANG_HO, len(self.khung) - 1)]
        self.R = np.full((len(self.khung), len(self.doan)), np.nan, dtype=np.float32)
        self.R[np.searchsorted(self.khung, hep['khung'].to_numpy()),
               np.searchsorted(self.doan, hep['doan'].to_numpy())] = hep['r'].to_numpy()
        del hep
        tra_bo_nho_dem()
        self.dau = 0
        self.dau_hoc = self.khung[0]
        self.bo_vi_trong = [c for c in cot if len(gt[c]) < 2]
        self.dac_trung = [c for c in cot if c not in self.bo_vi_trong]
        self.H = ho_so_mo_rong(self.R, pd.DatetimeIndex(self.khung), self.cat, self.dau, KHOANG_HO)
        self.H7 = (ho_so_mo_rong(self.R, pd.DatetimeIndex(self.khung), self.cat, self.dau, KHOANG_HO, theo_thu=True)
                   if self.ho_so_thu else None)
        self.chung = chung_toan_mang(self.R, self.H[:len(self.khung)])
        self.so_o_chung_co = int(np.isfinite(self.chung).sum())

    def _doc(self, t, cot=None):
        d = pd.read_parquet(t, columns=cot)
        return d if self.cuoi is None else d[d['khung'] <= self.cuoi]

    def hep_hoc(self):
        """khung, đoạn, r của mọi dòng học (khung ≤ mốc học), đúng thứ tự dòng của BangHoc.hoc — đủ cho LichSu
        (QĐ-058). 3 cột ~16 byte/dòng thay vì cả bảng."""
        phan = []
        for t in self.tep:
            d = self._doc(t, ['khung', 'doan', 'r'])
            phan.append(d[d['khung'] <= self.moc_hoc])
        return pd.concat(phan, ignore_index=True)

    def dong_tu(self, tu):
        """Mọi cột của các dòng có khung ≥ tu (trước mốc cuối nếu có), đúng thứ tự dòng; chỉ số 0..k-1 (QĐ-058).
        Tệp nào toàn khung trước tu thì không đọc cả tệp."""
        tu = pd.Timestamp(tu)
        phan = []
        for t in self.tep:
            k = pd.read_parquet(t, columns=['khung'])['khung']
            if not len(k) or k.max() < tu:
                continue
            d = self._doc(t)
            phan.append(d[d['khung'] >= tu])
            del d
        return pd.concat(phan, ignore_index=True)

    def dat_bo_dau(self, bo_dau):
        raise NotImplementedError('BangGon chi co phan hoc tu khung dau tien')

    def vi_tri(self, dong):
        return (np.searchsorted(self.khung, dong['khung'].to_numpy()),
                np.searchsorted(self.doan, dong['doan'].to_numpy()))

    def hoc_mau(self, y, ty_le=1.0, hat=42):
        """Các dòng học có r và nhãn y — như bang.nhan(bang.hoc, y) của BangHoc, đúng thứ tự dòng — lấy round(ty_le × n)
        dòng theo hoán vị hạt `hat` rồi xếp lại theo thứ tự cũ (như thu_lay_mau.hoc_mot, QĐ-056).
        Trả (bảng các dòng được chọn, chỉ số 0..k-1; n = số dòng học đầy đủ)."""
        so = np.asarray(self.so_hoc[y], dtype=np.int64)
        n = int(so.sum())
        chon = np.sort(np.random.default_rng(hat).permutation(n)[:int(round(ty_le * n))])
        bien = np.concatenate([[0], np.cumsum(so)])
        phan = []
        for i, t in enumerate(self.tep):
            lay = chon[np.searchsorted(chon, bien[i]):np.searchsorted(chon, bien[i + 1])] - bien[i]
            if not len(lay):
                continue
            d = self._doc(t)
            d = d[(d['khung'] <= self.moc_hoc) & d[y].notna() & d['r'].notna()]
            if len(d) != so[i]:
                raise RuntimeError(f'{t}: {len(d)} dong hoc, luot dau dem {so[i]} (tep doi giua chung?)')
            phan.append(d.iloc[lay])
            del d
            tra_bo_nho_dem()
        a = pd.concat(phan, ignore_index=True)
        del phan
        tra_bo_nho_dem()
        return a, n

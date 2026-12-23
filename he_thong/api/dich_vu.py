"""
Phần tính toán của API định tuyến (QĐ-018), tách khỏi HTTP để kiểm thử được.

Mọi câu hỏi đều gắn với một THỜI ĐIỂM trong dữ liệu đã thu: bộ định tuyến chỉ biết lần chụp TomTom mới nhất ≤ thời
điểm đó (coi như giữ nguyên suốt chuyến), giống phương án C, D của danh_gia/cham_tuyen_that.py, nên không dùng dữ liệu
tương lai. Vì là dữ liệu quá khứ nên trả thêm được "thực tế đã xảy ra": cho xe chạy lại trên tuyến theo tốc độ đo
thật ở từng lần chụp sau đó — so được dự kiến với thực tế.

DinhTuyen giữ tình trạng bên trong (dat_tinh_trang) nên mọi yêu cầu đi qua một khóa, chạy lần lượt.
"""
import glob
import math
import os
import sys
import threading
from bisect import bisect_right
from collections import OrderedDict
from contextlib import contextmanager
from functools import lru_cache

import numpy as np
import pandas as pd

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
sys.path.insert(0, os.path.join(GOC, 'dinh_tuyen'))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ba_phuong_an import DinhTuyen  # noqa: E402
from du_bao_canh import DuBaoCanh  # noqa: E402
from chi_dan import chi_dan, ten_theo_doan  # noqa: E402
from mo_hinh_toc_do import MoHinhTocDo, R_SAN  # noqa: E402
import tim_dia_diem  # noqa: E402

BAC = os.path.join(GOC, 'du_lieu', 'bac')
SILVER = os.path.join(BAC, 'tomtom_canh')
# Tầng nóng (he_thong/cap_nhat_nhanh.py, mỗi 5 phút): lần chụp mới nhất tầng bạc chưa có, mỗi tệp một lần chụp.
NONG = os.path.join(BAC, 'tomtom_nong')
COT_LAN_CHUP = ['chi_so', 'muc', 'phu', 'phu_dong']
TEP_HO_SO = os.path.join(BAC, 'ho_so_api.npz')
# Cảnh báo dọc tuyến (QĐ-048): sự cố TomTom sửa / đóng đường còn thấy ở lần chụp, và cạnh đóng một phần trên số đo.
# CHỈ ĐỂ BÁO, không đổi tuyến (luật tìm đường giữ nguyên tới lần chấm 03/12, QĐ-040).
TEP_SU_CO = os.path.join(BAC, 'su_co.parquet')
LOAI_CANH_BAO = {'cong_trinh': 'sua_duong', 'dong_duong': 'dong_duong'}
GHEP_TOI_THIEU = 0.5        # sự cố ghép vào đồ thị dưới mức này thì vị trí không chắc (28/11: 0,02–0,41 lệch đường) -> bỏ
# Dự báo GBM + hồ sơ NGOÀI MẪU (phần kiểm tra của mô hình, mo_hinh/so_sanh_du_bao.py; QĐ-027, QĐ-028). Tính từ dữ liệu
# TomTom nên không lên git; chưa có tệp thì API báo lỗi rõ ràng, các phần khác vẫn chạy.
MAU_DU_BAO = os.path.join(GOC, 'mo_hinh', 'ket_qua', 'du_bao_gbm_ls_*.parquet')
TAM_DU_BAO = (15, 30, 45, 60)
# Dự báo trực tiếp mỗi lượt chụp 5 phút (he_thong/du_bao_song.py, QĐ-073): <ngày>/HHMM.npz. Có tệp của đúng lượt chụp thì dùng,
# không thì dùng tệp ngoài mẫu ở trên.
DU_BAO_SONG = os.path.join(BAC, 'du_bao_song')
# QĐ-075: bộ tìm đường dùng dự báo trực tiếp, đưa xuống từng cạnh (dinh_tuyen/du_bao_canh.py), khe 15 phút kể từ lúc đi.
# TẮT (QĐ-078): app đã tính lại tuyến mỗi lượt chụp, thêm dự báo vào thì chậm hơn 0,72% (CI −0,90 … −0,55).
DU_BAO_CHO_TUYEN = False
KHE_DU_BAO_S = [900, 1800, 2700]
# Hiệu chỉnh giờ đến (QĐ-029, danh_gia/hieu_chinh_gio_den.py): bộ định tuyến luôn HỨA SỚM vì chọn đúng những cạnh đang
# được đoán nhanh hơn thật. Giờ đi dự kiến × hệ số theo giờ xuất phát, học trên 30/10–06/11 (phương án C, chuyến không vào
# đường đóng), chấm trên 09–12/11: sai TB 0,77 -> 0,71 phút, lệch −0,48 -> −0,02 phút. Ngoài 06:30–19:30 chưa có số để học
# -> không nhân. Học cho tuyến nhanh nhất, dùng chung cho cả 3 phương án.
HE_SO_GIO_DEN = ((6.5, 1.0402), (7.5, 1.0279), (8.5, 1.0217), (10.0, 1.0166), (12.0, 1.0173), (14.0, 1.0137),
                 (15.5, 1.0184), (17.0, 1.0462), (18.0, 1.0170), (19.5, 1.0036))


def he_so_gio_den(luc):
    """Hệ số nhân giờ đi dự kiến khi xuất phát lúc luc: nội suy theo giờ trong ngày; ngoài khoảng đã học = 1."""
    t = pd.Timestamp(luc)
    gio = t.hour + t.minute / 60
    if not HE_SO_GIO_DEN[0][0] <= gio <= HE_SO_GIO_DEN[-1][0]:
        return 1.0
    return float(np.interp(gio, [g for g, _ in HE_SO_GIO_DEN], [k for _, k in HE_SO_GIO_DEN]))
VUNG = (10.721, 106.607, 10.838, 106.748)       # nam, tây, bắc, đông — vùng 30 ô TomTom (thu_thap/tai_osm.py)
V_SAN_KMH = 3.0
PHAT_DONG_S = 300.0                             # như danh_gia/cham_tuyen_that.py: mỗi LẦN GẶP dãy cạnh đóng (QĐ-029)
CUA_SO_THUC_TE = pd.Timedelta(hours=2)
CACH_GIO_TOI_DA_S = 600                         # lần chụp cách quá 10 phút thì coi như không có dữ liệu
PHUONG_AN = ('ngan_nhat', 'nhanh_nhat', 'toi_uu')
# Thời tiết theo giờ đã thu (Open-Meteo, xu_ly/bac_thoi_tiet.py) ở 5 điểm của thu_thap/tai_thoi_tiet.py. App dùng để đặt
# "mưa lúc đi" mặc định cho bộ định tuyến (phạt cạnh dễ ngập: ≥ 1 mm/h vừa, ≥ 5 mm/h to — ba_phuong_an.PHAT_NGAP_S).
DIEM_THOI_TIET = {'ben_thanh': ('Bến Thành', 10.7725, 106.6980), 'cong_hoa': ('Cộng Hòa', 10.8010, 106.6530),
                  'hang_xanh': ('Hàng Xanh', 10.8010, 106.7110), 'nga_sau_cho_lon': ('Ngã Sáu Chợ Lớn', 10.7560, 106.6590),
                  'nguyen_van_linh_q7': ('Nguyễn Văn Linh Q7', 10.7290, 106.7210)}


def mua_luc(bang, luc):
    """
    Mưa (mm/h) ở giờ chứa thời điểm luc: bang = thoi_tiet_gio (thoi_gian, diem, precipitation, nguon). Lấy số LỚN NHẤT
    trong các điểm (né ngập thì tính trường hợp xấu). Không có số giờ đó -> mua_mm None.
    """
    gio = pd.Timestamp(luc).floor('h')
    x = bang[bang['thoi_gian'] == gio]
    if x.empty:
        return {'gio': str(gio), 'mua_mm': None, 'diem': [], 'nguon': None}
    diem = [{'ma': r.diem, 'ten': DIEM_THOI_TIET.get(r.diem, (r.diem,))[0], 'mua_mm': round(float(r.precipitation), 1)}
            for r in x.itertuples()]
    return {'gio': str(gio), 'mua_mm': max(d['mua_mm'] for d in diem), 'diem': diem,
            'nguon': 'Open-Meteo (' + ('lưu trữ' if (x['nguon'].astype(str) == 'luu_tru').all() else 'dự báo sát giờ') + ')'}
NGUONG_DOI_S = 60.0                             # như danh_gia/cham_tuyen_that.py, QĐ-013
SO_TRANG_THAI = 3                               # ~80 MB mỗi trạng thái đã dựng
DIEM_MAU = (10.7769, 106.7009), (10.8000, 106.6600)
HE_SO_QUA_DONG = 20.0                           # QĐ-076: chỉ dùng khi đường đóng bít hết mọi lối
NGUON_DO, NGUON_HO_SO, NGUON_HET = 0, 1, 2      # tốc độ xe ảo: đo thật / hồ sơ vì cạnh không đo / đã hết số đo


class LoiYeuCau(ValueError):
    """Yêu cầu sai (ngoài vùng, ngoài khoảng dữ liệu): API trả 400 kèm thông báo này."""


def dung_ho_so():
    """Tính hồ sơ từ toàn bộ tầng bạc rồi lưu ra TEP_HO_SO (chạy lại sau mỗi lần kéo dữ liệu mới)."""
    MoHinhTocDo.nap(None).luu(TEP_HO_SO)


def cac_ngay_co_du_lieu(bac=None, nong=None):
    """Các ngày có lần chụp: có tệp tầng bạc, hoặc có tệp ở tầng nóng."""
    bac, nong = bac or SILVER, nong or NONG
    a = {os.path.basename(t)[:10] for t in glob.glob(os.path.join(bac, '*.parquet'))}
    b = {os.path.basename(d) for d in glob.glob(os.path.join(nong, '????-??-??')) if glob.glob(os.path.join(d, '*.parquet'))}
    return sorted(a | b)


@lru_cache(maxsize=64)
def _khung_cua_tep(tep, dau_sua):
    """Các lần chụp trong một tệp ngày của tầng bạc; dau_sua (mtime) nằm trong khóa để tệp ghi lại thì đọc lại."""
    return frozenset(pd.Timestamp(x) for x in pd.read_parquet(tep, columns=['khung'])['khung'].unique())


def cac_khung_ngay(ngay, bac=None, nong=None):
    """Các lần chụp (đầu khung 5 phút) của một ngày: tầng bạc cộng tầng nóng, đã sắp xếp."""
    bac, nong = bac or SILVER, nong or NONG
    k = set()
    tep = os.path.join(bac, f'{ngay}.parquet')
    if os.path.exists(tep):
        k |= _khung_cua_tep(tep, os.stat(tep).st_mtime_ns)
    for t in glob.glob(os.path.join(nong, ngay, '*.parquet')):
        g = os.path.basename(t)
        k.add(pd.Timestamp(f'{ngay} {g[:2]}:{g[2:4]}'))
    return np.array(sorted(k), dtype='datetime64[ns]')


def doc_lan_chup(ngay, luc, bac=None, nong=None):
    """(chỉ số cạnh, r, phần mở, phần đóng) của một lần chụp: tầng bạc trước, không có thì tầng nóng."""
    bac, nong = bac or SILVER, nong or NONG
    luc = pd.Timestamp(luc)
    s = None
    tep = os.path.join(bac, f'{ngay}.parquet')
    if os.path.exists(tep):
        s = pd.read_parquet(tep, columns=COT_LAN_CHUP, filters=[('khung', '==', luc)])
    if s is None or s.empty:
        n = os.path.join(nong, ngay, f'{luc:%H%M}.parquet')
        if os.path.exists(n):
            s = pd.read_parquet(n, columns=COT_LAN_CHUP)
    if s is None:
        raise LoiYeuCau(f'Khong co lan chup {luc}.')
    return (s['chi_so'].to_numpy(), s['muc'].to_numpy(), s['phu'].to_numpy(), s['phu_dong'].to_numpy())


@lru_cache(maxsize=24)
def _doc_lan_chup(ngay, luc):
    return doc_lan_chup(ngay, luc)


@lru_cache(maxsize=8)
def _doc_du_bao_song(tep, dau_sua):
    """dau_sua (mtime) nằm trong khóa để tệp được tính lại thì đọc lại."""
    with np.load(tep) as z:
        return (z['doan'], {h: z[f'du_{h}'].astype(np.float32) for h in (15, 30, 60)}, str(z['ma']),
                z['r'].astype(np.float32) if 'r' in z.files else None)


def _tep_du_bao_song(kh, goc=None):
    """(tệp dự báo của lượt chụp kh, giờ sửa); (None, None) nếu chưa có."""
    tep = os.path.join(goc or DU_BAO_SONG, f'{kh:%Y-%m-%d}', f'{kh:%H%M}.npz')
    return (tep, os.stat(tep).st_mtime_ns) if os.path.exists(tep) else (None, None)


def doc_du_bao_song(kh, goc=None):
    """(đoạn, {tầm: r dự báo ở điểm %}, mã mô hình, r TB ba lượt chụp cuối ở điểm %) của lượt chụp kh, None nếu chưa có."""
    tep, dau = _tep_du_bao_song(kh, goc)
    return _doc_du_bao_song(tep, dau) if tep else None


def su_co_con(su, kh):
    """
    Sự cố còn thấy lúc kh: lần đầu ≤ kh ≤ lần cuối. Bảng sự cố chỉ dựng cùng tầng bạc; kh ở tầng nóng (mới hơn lần cuối
    của bảng) thì giữ các sự cố còn thấy ở lần cuối của bảng.
    """
    kh = pd.Timestamp(kh)
    if su.empty:
        return su
    moc = min(kh, su['lan_cuoi'].max())
    return su[(su['lan_dau'] <= kh) & (su['lan_cuoi'] >= moc)]


def _cac_day(m):
    """Các dãy liền của mặt nạ m: [(đầu, cuối)] (gồm cả cuối)."""
    i = np.flatnonzero(np.diff(np.concatenate([[0], m.astype(np.int8), [0]])))
    return list(zip(i[::2].tolist(), (i[1::2] - 1).tolist()))


def canh_bao_tuyen(canh, dai, ten, su, phan_dong, do_mo, r_do):
    """
    Cảnh báo dọc tuyến theo thứ tự đi (QĐ-048).
      canh, dai, ten: cạnh của tuyến, dài (m), tên đường từng cạnh;
      su: sự cố còn thấy (su_co_con), đã lọc loại sửa / đóng đường và mức ghép;
      phan_dong, do_mo, r_do: theo MỌI cạnh, ở lần chụp đang biết — phần đóng 0..1, có số đo phần mở, r đo được (NaN nếu không).
    Mỗi cảnh báo: loai (sua_duong / dong_duong / dong_mot_phan / dong_han), i_dau, i_cuoi (chỉ số trong tuyến), canh_dau,
    canh_cuoi, cach_m (từ đầu tuyến tới đầu đoạn), dai_m, ten, so_do (số đo lúc đó ở các cạnh ấy: co_so_do, r %, phan_dong %).
    Sự cố thêm mo_ta, tu, den, tu_luc. Đoạn đóng một phần nằm trong sự cố thì chỉ giữ sự cố.
    """
    canh = np.asarray(canh, dtype=np.int64)
    dai = np.asarray(dai, dtype=np.float64)
    dau = np.concatenate([[0.0], np.cumsum(dai)[:-1]])

    def mot(loai, a, b):
        c = canh[a:b + 1]
        co = do_mo[c]
        return {'loai': loai, 'i_dau': a, 'i_cuoi': b, 'canh_dau': int(canh[a]), 'canh_cuoi': int(canh[b]),
                'cach_m': round(float(dau[a])), 'dai_m': round(float(dai[a:b + 1].sum())), 'ten': ten[a] or None,
                'so_do': {'co_so_do': bool(co.any()), 'r': int(round(float(np.nanmedian(r_do[c][co])) * 100)) if co.any() else None,
                          'phan_dong': int(round(float(phan_dong[c].max()) * 100))}}

    ra, trong_su_co = [], np.zeros(len(canh), dtype=bool)
    for s in su.itertuples():
        for a, b in _cac_day(np.isin(canh, np.asarray(s.canh, dtype=np.int64))):
            x = mot(LOAI_CANH_BAO[s.ten_loai], a, b)
            x.update({'mo_ta': s.mo_ta, 'tu': s.tu if isinstance(s.tu, str) else None,
                      'den': s.den if isinstance(s.den, str) else None, 'tu_luc': str(s.lan_dau)})
            ra.append(x)
            trong_su_co[a:b + 1] = True
    co_dong = (phan_dong[canh] > 0) & ~trong_su_co
    for loai, m in (('dong_mot_phan', co_dong & do_mo[canh]), ('dong_han', co_dong & ~do_mo[canh])):
        ra += [mot(loai, a, b) for a, b in _cac_day(m)]
    return sorted(ra, key=lambda x: (x['i_dau'], x['loai']))


class DichVu:
    def __init__(self):
        if not os.path.exists(TEP_HO_SO):
            dung_ho_so()
        self.d = DinhTuyen.nap(None, TEP_HO_SO)
        self.khoa = threading.RLock()
        self.r_ho_so = np.array(self.d.mh.r_gio, dtype=np.float32)      # (24, n): dat_tinh_trang sẽ đè mh.r_gio
        self.v_trong = self.d.mh.v_trong.astype(np.float64)
        self.n = len(self.d.dai)
        self.lan_chup_dang_biet = self._dau_dang_biet = self._canh_db = None
        self._da_dung = OrderedDict()       # lần chụp -> (trạng thái bộ định tuyến, _so_do_biet): SO_TRANG_THAI cái gần nhất
        self._so_do_biet = None             # (phần đóng, có số đo phần mở, r đo được) theo mọi cạnh, ở lần chụp đang biết
        self._su_co, self._gio_tep_su_co = None, None
        self._su_co_luc = (None, None, None, None)      # (lần chụp, sự cố còn thấy, các cạnh nối liền, thứ tự sự cố của từng cạnh)
        self._hinh_doan = None
        self._du_bao = None
        self._doan_cua = pd.read_parquet(os.path.join(BAC, 'canh_doan.parquet'))['doan'].to_numpy()
        # cac_ngay: property, quét lại mỗi lần (tầng nóng có ngày mới khi qua nửa đêm, API không cần khởi động lại)
        # Bộ tìm địa điểm (QĐ-042) dựng ~4 s: dựng ngầm ngay khi khởi động để lần tìm đầu không phải chờ.
        self._bo_tim, self._loi_bo_tim = None, None
        self._xong_bo_tim = threading.Event()
        threading.Thread(target=self._dung_bo_tim, daemon=True).start()

    def _dung_bo_tim(self):
        try:
            self._bo_tim = tim_dia_diem.dung_tu_tep(self.d.bd.G)
        except Exception as e:                                         # thiếu tệp OSM: chỉ phần tìm báo lỗi
            self._loi_bo_tim = e
        finally:
            self._xong_bo_tim.set()

    @property
    def bo_tim(self):
        self._xong_bo_tim.wait(60)
        if self._bo_tim is None:
            raise LoiYeuCau(f'Chua tim duoc dia diem: {self._loi_bo_tim or "dang dung chi muc"}.')
        return self._bo_tim

    # ── Tìm địa điểm (OSM, không gọi dịch vụ ngoài) ──
    def tim_dia_diem(self, q, vi=None, kinh=None, so=8):
        return {'q': q, 'ket_qua': self.bo_tim.tim(q, vi, kinh, so), 'nguon': 'OpenStreetMap'}

    def ten_diem(self, vi, kinh):
        self._kiem_diem('can goi ten', (vi, kinh))
        return self.bo_tim.ten_diem(vi, kinh)

    # ── Dữ liệu có tới đâu, chọn lần chụp ──
    @property
    def cac_ngay(self):
        return cac_ngay_co_du_lieu()

    def _cac_khung(self, ngay):
        return cac_khung_ngay(ngay)

    @property
    def khung_moi_nhat(self):
        return pd.Timestamp(self._cac_khung(self.cac_ngay[-1])[-1])

    def thong_tin(self):
        return {'ngay': self.cac_ngay, 'moi_nhat': str(self.khung_moi_nhat), 'vung': VUNG,
                'so_canh': self.n, 'so_nut': self.d.bd.G.number_of_nodes(), 'khoang_du_bao': self.khoang_du_bao()}

    def lan_chup_gan(self, luc=None):
        """Lần chụp mới nhất ≤ luc (mặc định: mới nhất có dữ liệu)."""
        luc = self.khung_moi_nhat if luc is None else pd.Timestamp(luc)
        ngay = f'{luc:%Y-%m-%d}'
        if ngay not in self.cac_ngay:
            raise LoiYeuCau(f'Chua co du lieu ngay {ngay}. Co: {self.cac_ngay[0]} -> {self.cac_ngay[-1]}.')
        khung = self._cac_khung(ngay)
        k = int(np.searchsorted(khung, np.datetime64(luc), side='right')) - 1
        if k < 0 or (luc - pd.Timestamp(khung[k])).total_seconds() > CACH_GIO_TOI_DA_S:
            raise LoiYeuCau(f'Khong co lan chup gan {luc}.')
        return pd.Timestamp(khung[k])

    def _biet_luc(self, kh):
        """Đặt tình trạng bộ định tuyến theo lần chụp kh; đang đúng lần chụp đó hoặc còn trong _da_dung thì khỏi dựng lại (~1 s)."""
        dau = _tep_du_bao_song(kh)[1] if DU_BAO_CHO_TUYEN else None     # dự báo tới sau lần chụp vài giây: có thì dựng lại
        if self.lan_chup_dang_biet == kh and self._dau_dang_biet == dau:
            return
        if kh in self._da_dung and self._da_dung[kh][2] == dau:
            self._da_dung.move_to_end(kh)
            trang_thai, self._so_do_biet, self._dau_dang_biet = self._da_dung[kh]
            self.d.tra_trang_thai(trang_thai)
            self.lan_chup_dang_biet = kh
            return
        i, muc, phu, phu_dong = _doc_lan_chup(f'{kh:%Y-%m-%d}', kh.to_datetime64())
        r = self.r_ho_so[kh.hour].astype(np.float32).copy()
        mo = phu > 0
        r[i[mo]] = np.maximum(muc[mo] / 100, R_SAN)
        cam, phan_dong = np.zeros(self.n, dtype=bool), np.zeros(self.n, dtype=np.float32)
        cam[i[~mo & (phu_dong > 0)]] = True
        phan_dong[i] = phu_dong / 100
        self.d.dat_tinh_trang(r, cam, phan_dong)
        khe = self._r_khe(kh, r) if dau else None
        if khe is not None:
            self.d.dat_du_bao(khe, KHE_DU_BAO_S)
        do_mo, r_do = np.zeros(self.n, dtype=bool), np.full(self.n, np.nan, dtype=np.float32)
        do_mo[i[mo]] = True
        r_do[i[mo]] = muc[mo] / 100
        self._so_do_biet = (phan_dong, do_mo, r_do)
        self.lan_chup_dang_biet, self._dau_dang_biet = kh, dau
        self._da_dung[kh] = self.d.lay_trang_thai(), self._so_do_biet, dau
        self._da_dung.move_to_end(kh)
        while len(self._da_dung) > SO_TRANG_THAI:
            self._da_dung.popitem(last=False)

    def _r_khe(self, kh, nen):
        """(4, n) r từng cạnh ở bốn khe 15 phút sau kh theo dự báo trực tiếp (QĐ-075); None nếu thiếu tệp (khi đó dùng lượt chụp như cũ)."""
        try:
            doan, du, _, r_doan = doc_du_bao_song(kh)
            if self._canh_db is None or self._canh_db.ngay != kh.normalize():
                self._canh_db = DuBaoCanh.gan_nhat(kh, DU_BAO_SONG)
            if self._canh_db is None or r_doan is None:
                return None
            ba = np.full((3, self.n), np.nan, dtype=np.float32)
            for j in range(3):
                try:
                    i, muc, phu, _ = _doc_lan_chup(f'{(x := kh - pd.Timedelta(minutes=5 * j)):%Y-%m-%d}', x.to_datetime64())
                except LoiYeuCau:                                   # hụt lượt chụp đó
                    continue
                ba[j, i[phu > 0]] = np.maximum(muc[phu > 0] / 100, R_SAN)
            return self._canh_db.khe(kh, nen, ba, doan, r_doan / 100, {h: v / 100 for h, v in du.items()})
        except (OSError, ValueError, KeyError) as e:                # tệp hỏng: vẫn chỉ đường theo lượt chụp
            print(f'du bao cho tuyen: {type(e).__name__}: {e}', flush=True)
            return None

    def giu_nong(self, dung, moi_s=5.0):
        """
        Luồng nền: có lần chụp mới thì tìm thử một tuyến ngay, để bảng thời gian, cận ALT và mã biên dịch đã sẵn khi người dùng hỏi.
        dung: threading.Event để dừng. Lỗi (đang ghi dở tệp…) thì lượt sau thử lại, không làm hỏng API.
        """
        da = None
        while not dung.is_set():
            try:
                kh = self.khung_moi_nhat
                if (moi := (kh, _tep_du_bao_song(kh)[1])) != da:
                    self.tuyen(*DIEM_MAU)
                    da = moi
            except Exception as e:
                print(f'giu_nong: {type(e).__name__}: {e}', flush=True)
            dung.wait(moi_s)

    def _su_co_bao(self, kh):
        """Sự cố sửa / đóng đường (ghép đủ chắc) còn thấy lúc kh. Đọc lại bảng khi tầng bạc dựng lại."""
        if not os.path.exists(TEP_SU_CO):
            return pd.DataFrame(columns=['ten_loai', 'mo_ta', 'tu', 'den', 'lan_dau', 'lan_cuoi', 'canh'])
        gio = os.path.getmtime(TEP_SU_CO)
        if self._su_co is None or gio != self._gio_tep_su_co:
            s = pd.read_parquet(TEP_SU_CO, columns=['ten_loai', 'mo_ta', 'tu', 'den', 'lan_dau', 'lan_cuoi', 'canh', 'ty_le_ghep'])
            self._su_co = s[s['ten_loai'].isin(list(LOAI_CANH_BAO)) & (s['ty_le_ghep'] >= GHEP_TOI_THIEU)].reset_index(drop=True)
            self._gio_tep_su_co = gio
            self._su_co_luc = (None, None, None, None)
        if self._su_co_luc[0] != kh:
            s = su_co_con(self._su_co, kh)
            c = [np.asarray(x, dtype=np.int64) for x in s['canh']]
            self._su_co_luc = (kh, s, np.concatenate(c) if c else np.zeros(0, np.int64), np.repeat(np.arange(len(c)), [len(x) for x in c]))
        return self._su_co_luc[1]

    def _canh_bao(self, canh, kh):
        """Cảnh báo dọc tuyến ở lần chụp kh (phải gọi _biet_luc(kh) trước)."""
        G, dc = self.d.bd.G, self.d._dau_cuoi
        ten = []
        for i in canh:
            t = G[dc[int(i)][0]][dc[int(i)][1]].get('ten')
            ten.append(t if isinstance(t, str) else '')
        canh, su = np.asarray(canh, dtype=np.int64), self._su_co_bao(kh)
        if len(su):                                       # chỉ xét sự cố có cạnh nằm trên tuyến
            tren = np.zeros(self.n, dtype=bool)
            tren[canh] = True
            su = su.iloc[np.unique(self._su_co_luc[3][tren[self._su_co_luc[2]]])]
        return canh_bao_tuyen(canh, self.d.dai[canh], ten, su, *self._so_do_biet)

    @staticmethod
    def _kiem_diem(ten, p):
        if not (VUNG[0] <= p[0] <= VUNG[2] and VUNG[1] <= p[1] <= VUNG[3]):
            raise LoiYeuCau(f'Diem {ten} nam ngoai vung ban do ({VUNG[0]}–{VUNG[2]}, {VUNG[1]}–{VUNG[3]}).')

    # ── Thực tế đã xảy ra ──
    def _bang_thuc_te(self, kh, canh_can):
        """{lần chụp: (r theo cạnh cần, đóng, phần đóng)} trong CUA_SO_THUC_TE kể từ kh (chỉ cạnh cần, để nhẹ)."""
        den = kh + CUA_SO_THUC_TE
        cac = [pd.Timestamp(x) for n in sorted({kh.normalize(), den.normalize()}) for x in self._cac_khung(f'{n:%Y-%m-%d}') if kh <= x <= den]
        if len(cac) <= 3:                       # đang dùng thật (sau kh chưa có mấy lượt chụp): lấy bản đã nằm trong bộ nhớ
            return self._bang_it_luot(cac, canh_can)
        cot = ['khung', 'chi_so', 'muc', 'phu', 'phu_dong']
        loc = [('khung', '>=', kh), ('khung', '<=', den), ('chi_so', 'in', canh_can.tolist())]
        phan = [pd.read_parquet(os.path.join(SILVER, f'{n:%Y-%m-%d}.parquet'), columns=cot, filters=loc)
                for n in sorted({kh.normalize(), den.normalize()}) if os.path.exists(os.path.join(SILVER, f'{n:%Y-%m-%d}.parquet'))]
        s = pd.concat(phan, ignore_index=True)
        cac_khung = np.sort(s['khung'].unique())
        vi_tri = {int(c): j for j, c in enumerate(canh_can)}
        R = np.full((len(cac_khung), len(canh_can)), np.nan, dtype=np.float32)
        DONG = np.zeros(R.shape, dtype=bool)
        PD = np.zeros(R.shape, dtype=np.float32)
        ki = np.searchsorted(cac_khung, s['khung'].to_numpy())
        ni = s['chi_so'].map(vi_tri).to_numpy()
        mo = (s['phu'] > 0).to_numpy()
        R[ki[mo], ni[mo]] = np.maximum(s['muc'].to_numpy()[mo] / 100, R_SAN)
        DONG[ki[~mo], ni[~mo]] = (s['phu_dong'].to_numpy()[~mo] > 0)
        PD[ki, ni] = s['phu_dong'].to_numpy() / 100
        return cac_khung, R, DONG, PD, vi_tri

    def _bang_it_luot(self, cac, canh_can):
        """Như _bang_thuc_te, từ các lượt chụp `cac` đã đọc vào bộ nhớ (kể cả tầng nóng)."""
        R = np.full((len(cac), len(canh_can)), np.nan, dtype=np.float32)
        DONG, PD = np.zeros(R.shape, dtype=bool), np.zeros(R.shape, dtype=np.float32)
        noi = np.full(self.n, -1, dtype=np.int32)
        noi[canh_can] = np.arange(len(canh_can))
        for a, x in enumerate(cac):
            i, muc, phu, phu_dong = _doc_lan_chup(f'{x:%Y-%m-%d}', x.to_datetime64())
            j = noi[i]
            c = j >= 0
            j, muc, phu, phu_dong = j[c], muc[c], phu[c], phu_dong[c]
            mo = phu > 0
            R[a, j[mo]] = np.maximum(muc[mo] / 100, R_SAN)
            DONG[a, j[~mo]] = phu_dong[~mo] > 0
            PD[a, j] = phu_dong / 100
        return np.array(cac, dtype='datetime64[ns]'), R, DONG, PD, {int(c): j for j, c in enumerate(canh_can)}

    def _chay_lai(self, canh, luc, bang):
        """
        Cho xe chạy lại trên tuyến từ lúc luc theo số đo thật ở lần chụp ứng với lúc xe tới từng cạnh (công thức như
        cham_tuyen_that.buoc). Từng cạnh: giây, r (%), nguồn số đo, có đóng không.
        Hết số đo (quá lần chụp cuối) thì chạy tiếp bằng lần chụp cuối, đánh dấu NGUON_HET và het_du_lieu = True.
        """
        cac_khung, R, DONG, PD, vi_tri = bang
        tau, co_do, vao_dong, het, dong = 0.0, 0.0, 0, False, 0
        giay, ra_r, nguon, dong_ra = [], [], [], []
        # Số thực và danh sách Python thay cho Timestamp / mảng numpy từng ô: 10 ms -> 0,3 ms mỗi tuyến.
        luc = pd.Timestamp(luc)
        moc = ((np.asarray(cac_khung, dtype='datetime64[ns]') - luc.to_datetime64()) / np.timedelta64(1, 's')).tolist()
        dau_ngay = (luc - luc.normalize()).total_seconds()
        ci = np.asarray(canh, dtype=np.int64)
        cot = [vi_tri[int(i)] for i in ci]
        Rj, Dj, Pj = R[:, cot].T.tolist(), DONG[:, cot].T.tolist(), PD[:, cot].T.tolist()
        dai_c, v_c, ho_so = self.d.dai[ci].tolist(), self.v_trong[ci].tolist(), self.r_ho_so[:, ci].T.tolist()
        for x, dai in enumerate(dai_c):
            k = bisect_right(moc, tau) - 1
            con_so = k >= 0 and tau - moc[k] < CACH_GIO_TOI_DA_S
            het = het or not con_so
            truoc_dong = dong > 0
            r, dong, phan_dong = (Rj[x][k], int(Dj[x][k]), Pj[x][k]) if k >= 0 else (math.nan, 0, 0.0)
            do_duoc = r == r
            if do_duoc:
                co_do += dai
            else:
                r = ho_so[x][int((dau_ngay + tau) // 3600) % 24]
            vao_dong += dong
            s = dai / (max(v_c[x] * r, V_SAN_KMH) / 3.6) * (1 + phan_dong) + PHAT_DONG_S * dong * (not truoc_dong)
            tau += s
            giay.append(round(s, 2))
            ra_r.append(int(round(r * 100)))
            nguon.append(NGUON_HET if not con_so else NGUON_DO if do_duoc else NGUON_HO_SO)
            dong_ra.append(dong)
        return {'giay': giay, 'r': ra_r, 'nguon': nguon, 'dong': dong_ra, 'tong_s': tau, 'co_do_m': co_do,
                'vao_dong': vao_dong, 'het_du_lieu': het}

    def _thuc_te(self, canh, kh, bang):
        """Tóm tắt _chay_lai từ lần chụp kh. None nếu hết dữ liệu giữa chừng."""
        c = self._chay_lai(canh, kh, bang)
        if c['het_du_lieu']:
            return None
        return {'phut': round(c['tong_s'] / 60, 1), 'ty_le_do_that': round(c['co_do_m'] / max(self.d.dai[canh].sum(), 1), 3),
                'vao_duong_dong': c['vao_dong']}

    # ── Dẫn đường: xe ảo chạy lại trên số đo thật ──
    def _kiem_tuyen(self, canh):
        """Danh sách cạnh do giao diện gửi lên: phải có thật và nối liền nhau."""
        if not canh:
            raise LoiYeuCau('Tuyen rong.')
        dc = self.d._dau_cuoi
        if any(not 0 <= i < self.n for i in canh):
            raise LoiYeuCau('Canh khong co trong ban do.')
        if any(dc[a][1] != dc[b][0] for a, b in zip(canh, canh[1:])):
            raise LoiYeuCau('Cac canh khong noi lien nhau.')
        return np.asarray(canh, dtype=np.int64)

    def _biet_tung_canh(self, canh, luc):
        """Những gì bộ định tuyến ĐANG BIẾT (phải gọi _biet_luc trước): giây dự kiến từng cạnh cùng thước đo với
        tim(), r (%) từng cạnh. Giao diện chỉ dùng số này cho giờ đến và màu tuyến, không dùng số đo tương lai."""
        t0, dung_ht, _ = self.d._boi_canh(luc, 0.0, False)
        he_so = he_so_gio_den(luc)                  # giây hiển thị đã hiệu chỉnh; thời gian tới cạnh sau vẫn theo tim()
        giay, t = [], 0.0
        for i in canh:
            s = self.d._bang(*self.d._khoa(t0, t, dung_ht))[0][int(i)]
            giay.append(round(s * he_so, 2))
            t += s
        r = np.nan_to_num(self.d.mh.r_gio[luc.hour, canh], nan=1.0)
        return giay, (r * 100).round().astype(int).tolist()

    def _chi_dan_cua(self, canh):
        G, dc, xy = self.d.bd.G, self.d._dau_cuoi, self.d.bd._xy
        nut = [dc[canh[0]][0]] + [dc[i][1] for i in canh]

        def loi_khac(j):
            return [xy[v] for v in G.successors(nut[j]) if v not in (nut[j - 1], nut[j + 1])]

        ten = [G[a][b]['ten'] if isinstance(G[a][b]['ten'], str) else '' for a, b in zip(nut, nut[1:])]
        dai = self.d.dai[canh].tolist()
        return nut, chi_dan([xy[n] for n in nut], ten, dai, loi_khac), ten_theo_doan(ten, dai)

    def _goi_dan_duong(self, canh, luc, kh):
        """Mọi thứ màn hình dẫn đường cần cho một tuyến, tính từ lúc luc. Phải gọi _biet_luc(kh) trước."""
        c = self._chay_lai(canh, luc, self._bang_thuc_te(kh, np.unique(canh)))
        nut, buoc, ten_doan = self._chi_dan_cua(canh)
        du_kien, r_biet = self._biet_tung_canh(canh, luc)
        G = self.d.bd.G
        return {'luc': str(luc), 'lan_chup': str(kh), 'canh': canh.tolist(),
                'toa_do': [[round(G.nodes[n]['y'], 5), round(G.nodes[n]['x'], 5)] for n in nut],
                'dai': self.d.dai[canh].round(1).tolist(), 'buoc': buoc, 'ten_doan': ten_doan, 'du_kien': du_kien, 'r_biet': r_biet,
                'giay': c['giay'], 'r': c['r'], 'nguon': c['nguon'], 'dong': c['dong'],
                'ty_le_do_that': round(c['co_do_m'] / max(self.d.dai[canh].sum(), 1), 3), 'het_du_lieu': c['het_du_lieu'],
                'canh_bao': self._canh_bao(canh, kh)}

    def _km_ket(self, canh, kh):
        """km đang kẹt (r < 40%) dọc tuyến theo đúng những gì BIẾT lúc lập tuyến — app khỏi gọi thêm /api/dan-duong cho từng tuyến."""
        canh = np.asarray(canh, dtype=np.int64)
        return round(float(self.d.dai[canh][np.asarray(self._biet_tung_canh(canh, kh)[1]) < 40].sum()) / 1000, 3)

    def dan_duong(self, canh, luc=None):
        canh = self._kiem_tuyen(canh)
        with self.khoa:
            kh = self.lan_chup_gan(luc)
            self._biet_luc(kh)
            return self._goi_dan_duong(canh, kh if luc is None else pd.Timestamp(luc), kh)

    def tinh_lai(self, canh_vua_qua, canh_con_lai, den, luc, mua_mm=0.0, trieu_cuong=False):
        """
        Xe vừa đi hết canh_vua_qua, có lần chụp mới: tính lại như phương án E của cham_tuyen_that.py. Chỉ đổi khi tuyến
        mới đỡ ≥ NGUONG_DOI_S giây chi phí hoặc tuyến cũ đi qua đường vừa đóng. Sau lần chụp cuối thì không tính được.
        """
        self._kiem_diem('den', den)
        canh = self._kiem_tuyen(canh_con_lai)
        if not 0 <= canh_vua_qua < self.n or self.d._dau_cuoi[canh_vua_qua][1] != self.d._dau_cuoi[canh[0]][0]:
            raise LoiYeuCau('Canh vua qua khong noi voi tuyen con lai.')
        luc = pd.Timestamp(luc)
        with self.khoa:
            try:
                kh = self.lan_chup_gan(luc)
            except LoiYeuCau:
                return {'het_du_lieu': True, 'doi': False, 'ly_do': None}
            self._biet_luc(kh)
            di_tu = self.d._dau_cuoi[canh_vua_qua]
            cu = self.d.chi_phi_tuyen(canh.tolist(), luc, mua_mm=mua_mm, trieu_cuong=trieu_cuong, di_tu=di_tu)
            moi = self.d.tim(None, tuple(den), luc, mua_mm=mua_mm, trieu_cuong=trieu_cuong, phuong_an=('toi_uu',),
                             di_tu=di_tu)['toi_uu']
            doi = moi is not None and bool(moi['canh']) and (cu is None or bool(moi['chi_phi'] < cu[0] - NGUONG_DOI_S))
            du_kien, r_biet = self._biet_tung_canh(canh, luc)
            ra = {'het_du_lieu': False, 'lan_chup': str(kh), 'doi': doi, 'du_kien': du_kien, 'r_biet': r_biet,
                  'ly_do': None if not doi else 'duong_dong' if cu is None else 'nhanh_hon',
                  'ket_dong': cu is None and moi is None, 'phut_cu': round(sum(du_kien) / 60, 1),
                  'canh_bao': self._canh_bao(canh, kh)}       # của tuyến CÒN LẠI (i_dau tính từ cạnh đầu của nó)
            if doi:
                ra['dan_duong'] = self._goi_dan_duong(self._kiem_tuyen(moi['canh']), luc, kh)
                ra['phut_moi'] = round(sum(ra['dan_duong']['du_kien']) / 60, 1)
            return ra

    @staticmethod
    def _gon(r, luc):
        """Bỏ các trường nội bộ, giữ những gì giao diện cần. phut = dự kiến ĐÃ hiệu chỉnh (phut_goc: chưa hiệu chỉnh)."""
        return {'toa_do': [[round(a, 5), round(b, 5)] for a, b in r['toa_do']], 'canh': r['canh'], 'dai_m': r['dai_m'],
                'phut': round(r['phut'] * he_so_gio_den(luc), 1), 'phut_goc': r['phut'],
                'so_canh_ket': r['so_canh_ket'], 'so_canh_ngap': r['so_canh_ngap'], 'm_ngap': r.get('m_ngap', 0),
                'so_canh_dong': r['so_canh_dong'],
                'so_re_trai_lon': r['so_re_trai_lon'], 'ten_duong': r['ten_duong'], 'lech_di_m': r['lech_diem_di_m'],
                'lech_den_m': r['lech_diem_den_m'],
                'doi_sang_nhanh_nhat': bool(r.get('doi_sang_nhanh_nhat', False))}   # QĐ-031: tối ưu = nhanh nhất lúc này

    # ── Tuyến ──
    @contextmanager
    def _cho_qua_duong_dong(self):
        """
        Khi đường đóng bít mọi lối (hẻm chỉ có một đầu ra): cho đi qua nhưng tính chậm HE_SO_QUA_DONG lần, nên chỉ qua khi
        không còn lối khác (QĐ-076). Ra khỏi đây thì bỏ trạng thái này.
        """
        d = self.d
        phan_dong = np.where(d.mh.cam, HE_SO_QUA_DONG - 1, d.mh.phan_dong).astype(np.float32)
        try:
            d.dat_tinh_trang(None, np.zeros(self.n, dtype=bool), phan_dong)
            yield
        finally:
            self.lan_chup_dang_biet = None

    def tuyen(self, di, den, luc=None, mua_mm=0.0, trieu_cuong=False):
        """3 phương án tại lần chụp gần luc, kèm thực tế đã xảy ra của từng tuyến."""
        self._kiem_diem('di', di)
        self._kiem_diem('den', den)
        with self.khoa:
            kh = self.lan_chup_gan(luc)
            self._biet_luc(kh)
            kq = self.d.tim(tuple(di), tuple(den), kh, mua_mm=mua_mm, trieu_cuong=trieu_cuong)
            ra = {'lan_chup': str(kh), 'tinh_du_bao': self.d.r_khe is not None, 'mua_mm': mua_mm, 'trieu_cuong': trieu_cuong, 'phuong_an': {}}
            if not any(kq[p] for p in PHUONG_AN) and self.d.mh.cam.any():
                with self._cho_qua_duong_dong():
                    kq = self.d.tim(tuple(di), tuple(den), kh, mua_mm=mua_mm, trieu_cuong=trieu_cuong)
                ra['qua_duong_dong'] = True
            co_tuyen = [kq[p] for p in PHUONG_AN if kq[p]]
            if not co_tuyen:
                raise LoiYeuCau('Khong tim duoc duong giua hai diem nay (co the do duong dang dong).')
            bang = self._bang_thuc_te(kh, np.unique(np.concatenate([r['canh'] for r in co_tuyen])))
            for p in PHUONG_AN:
                ra['phuong_an'][p] = None if kq[p] is None else {**self._gon(kq[p], kh), 'km_ket': self._km_ket(kq[p]['canh'], kh),
                                                                 'thuc_te': self._thuc_te(kq[p]['canh'], kh, bang),
                                                                 'canh_bao': self._canh_bao(kq[p]['canh'], kh)}
            return ra

    def tuyen_thay_the(self, di, den, luc=None, mua_mm=0.0, trieu_cuong=False):
        self._kiem_diem('di', di)
        self._kiem_diem('den', den)
        with self.khoa:
            kh = self.lan_chup_gan(luc)
            self._biet_luc(kh)
            ds = self.d.tuyen_thay_the(tuple(di), tuple(den), kh, mua_mm=mua_mm, trieu_cuong=trieu_cuong)
            qua_dong = not ds and self.d.mh.cam.any()
            if qua_dong:
                with self._cho_qua_duong_dong():
                    ds = self.d.tuyen_thay_the(tuple(di), tuple(den), kh, mua_mm=mua_mm, trieu_cuong=trieu_cuong)
            if not ds:
                raise LoiYeuCau('Khong tim duoc duong giua hai diem nay.')
            bang = self._bang_thuc_te(kh, np.unique(np.concatenate([r['canh'] for r in ds])))
            return {'lan_chup': str(kh), **({'qua_duong_dong': True} if qua_dong else {}), 'tuyen': [{**self._gon(r, kh), 'gian': r['gian'], 'trung': r['trung'],
                                                    'thuc_te': self._thuc_te(r['canh'], kh, bang),
                                                    'canh_bao': self._canh_bao(r['canh'], kh)} for r in ds]}

    # ── Lớp bản đồ ──
    def hinh_doan(self):
        """Đoạn đường CHÍNH (đi xe được, đủ dài để thấy trên bản đồ): {mã đoạn: [[vĩ, kinh], ...]}. Tính một lần."""
        if self._hinh_doan is None:
            chinh = {'trunk', 'primary', 'secondary', 'tertiary', 'trunk_link', 'primary_link', 'secondary_link', 'tertiary_link'}
            d = pd.read_parquet(os.path.join(BAC, 'doan.parquet'), columns=['doan', 'loai'])
            giu = set(d.loc[d['loai'].astype(str).isin(chinh), 'doan'].tolist())
            cd = pd.read_parquet(os.path.join(BAC, 'canh_doan.parquet'))
            cd = cd[cd['doan'].isin(giu)].sort_values(['doan', 'thu_tu'])
            G, dau_cuoi = self.d.bd.G, self.d._dau_cuoi
            hinh = {}
            for doan, chi_so in zip(*(lambda g: (g.index, g.values))(cd.groupby('doan')['chi_so'].apply(list))):
                nut = [dau_cuoi[chi_so[0]][0]] + [dau_cuoi[i][1] for i in chi_so]
                hinh[int(doan)] = [[round(G.nodes[n]['y'], 5), round(G.nodes[n]['x'], 5)] for n in nut]
            self._hinh_doan = hinh
        return self._hinh_doan

    def tinh_trang(self, luc=None):
        """Mức r (điểm %) từng đoạn chính ở lần chụp gần luc, trọng số dài × phủ; đoạn đóng hết r = −1."""
        with self.khoa:
            kh = self.lan_chup_gan(luc)
        i, muc, phu, phu_dong = _doc_lan_chup(f'{kh:%Y-%m-%d}', kh.to_datetime64())
        doan = self._doan_cua[i]
        w = self.d.dai[i] * phu / 100
        w_dong = self.d.dai[i] * phu_dong / 100
        g = pd.DataFrame({'doan': doan, 'w': w, 'rw': muc * w, 'dong': w_dong}).groupby('doan').sum()
        hinh = self.hinh_doan()
        g = g[g.index.isin(list(hinh))]
        r = np.where(g['w'] > 0, g['rw'] / g['w'].where(g['w'] > 0), -1).round().astype(int)
        return {'lan_chup': str(kh), 'doan': g.index.astype(int).tolist(), 'r': r.tolist()}

    def _nap_du_bao(self):
        if self._du_bao is None:
            tep = sorted(glob.glob(MAU_DU_BAO))
            if not tep:
                raise LoiYeuCau('Chua co du bao (chay mo_hinh/so_sanh_du_bao.py).')
            d = pd.read_parquet(tep[-1], columns=['khung', 'doan', 'du_15', 'du_30', 'du_60'])
            d['du_45'] = (d['du_30'] + d['du_60']) / 2          # GBM không có tầm 45: lấy giữa 30 và 60
            self._du_bao = d.set_index('khung').sort_index()
        return self._du_bao

    @staticmethod
    def khung_vua_xong(kh):
        """Khung 15 phút (đầu khung f, gồm lần chụp f, f+5, f+10) mới nhất đã ĐỦ lúc kh: f + 10 phút ≤ kh."""
        return (pd.Timestamp(kh) - pd.Timedelta(minutes=10)).floor('15min')

    def du_bao(self, luc=None, tam=30):
        """
        r dự báo (điểm %) từng đoạn chính cho khung bắt đầu f + tam, f = khung vừa xong lúc lần chụp gần luc — chỉ dùng
        dữ liệu có tới lúc đó. Chỉ có ở khoảng ngoài mẫu của mô hình (phần kiểm tra); ngoài khoảng đó báo lỗi rõ ràng.
        Kèm r cùng đoạn ở khung vừa xong để giao diện so "bây giờ" với "sắp tới".
        """
        if tam not in TAM_DU_BAO:
            raise LoiYeuCau(f'Tam du bao phai la mot trong {TAM_DU_BAO} phut.')
        with self.khoa:
            kh = self.lan_chup_gan(luc)
        # Dự báo ra sau lượt chụp vài giây: trong lúc chờ, dùng tạm dự báo của một hai lượt trước (khung_dich ghi đúng giờ của nó).
        goc = next((x for x in (kh - pd.Timedelta(minutes=5 * i) for i in range(3)) if _tep_du_bao_song(x)[0]), kh)
        song = doc_du_bao_song(goc)
        if song is not None:                                      # khung lăn: ba lượt chụp goc − 10, goc − 5, goc
            doan, du, ma, _ = song
            v = (du[30] + du[60]) / 2 if tam == 45 else du[tam]
            co = ~np.isnan(v) & np.isin(doan, list(self.hinh_doan()))
            f = goc - pd.Timedelta(minutes=10)
            return {'lan_chup': str(kh), 'khung_goc': str(f), 'khung_dich': str(f + pd.Timedelta(minutes=tam)), 'tam_phut': tam,
                    'mo_hinh': f'truc tiep {ma}', 'doan': doan[co].tolist(), 'r': v[co].round().astype(int).tolist()}
        db = self._nap_du_bao()
        f = self.khung_vua_xong(kh)
        if f not in db.index:
            raise LoiYeuCau(f'Chua co du bao luc {kh:%d/%m %H:%M}. Du bao ngoai mau chi co tu khung '
                            f'{db.index.min():%d/%m %H:%M} toi {db.index.max():%d/%m %H:%M}.')
        x = db.loc[[f]]
        x = x[x['doan'].isin(set(self.hinh_doan()))]
        return {'lan_chup': str(kh), 'khung_goc': str(f), 'khung_dich': str(f + pd.Timedelta(minutes=tam)),
                'tam_phut': tam, 'mo_hinh': 'GBM + ho so', 'doan': x['doan'].astype(int).tolist(),
                'r': (x[f'du_{tam}'] * 100).round().astype(int).tolist()}

    def khoang_du_bao(self):
        """Khoảng thời gian có dự báo ngoài mẫu (None nếu chưa có tệp)."""
        song = sorted(glob.glob(os.path.join(DU_BAO_SONG, '????-??-??', '[0-9][0-9][0-9][0-9].npz')))
        luc = [pd.Timestamp(f'{os.path.basename(os.path.dirname(t))} {os.path.basename(t)[:2]}:{os.path.basename(t)[2:4]}')
               - pd.Timedelta(minutes=10) for t in song[:1] + song[-1:]]
        try:
            db = self._nap_du_bao()
            luc += [db.index.min(), db.index.max()]
        except LoiYeuCau:
            pass
        return [str(min(luc)), str(max(luc))] if luc else None

    def thoi_tiet(self, luc=None):
        """Mưa lúc luc (mặc định: lần chụp mới nhất), để app đặt mưa mặc định đúng như trời lúc đó."""
        with self.khoa:
            kh = self.lan_chup_gan(luc) if luc is None else pd.Timestamp(luc)
        bang = pd.read_parquet(os.path.join(BAC, 'thoi_tiet_gio.parquet'), columns=['thoi_gian', 'diem', 'precipitation', 'nguon'],
                               filters=[('thoi_gian', '==', kh.floor('h'))])
        return mua_luc(bang, kh)

    def ngap(self, trieu_cuong=True):
        """Các đoạn dễ ngập đã ghép được vào đồ thị (D8): đường gấp khúc theo từng điểm ngập."""
        nc = pd.read_parquet(os.path.join(BAC, 'ngap_canh.parquet'))
        di = pd.read_parquet(os.path.join(BAC, 'ngap_diem.parquet'), columns=['stt', 'duong', 'mo_ta'])
        G, dau_cuoi = self.d.bd.G, self.d._dau_cuoi
        ra = []
        for (stt, nguyen_nhan), g in nc.groupby(['stt', 'nguyen_nhan']):
            if nguyen_nhan != 'mua' and not trieu_cuong:
                continue
            x = di[di['stt'] == stt].iloc[0]
            canh = [[[round(G.nodes[n]['y'], 5), round(G.nodes[n]['x'], 5)] for n in dau_cuoi[int(i)]] for i in g['chi_so']]
            ra.append({'stt': int(stt), 'nguyen_nhan': nguyen_nhan, 'duong': x['duong'], 'mo_ta': x['mo_ta'], 'canh': canh})
        return ra

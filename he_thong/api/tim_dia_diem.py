"""
Tìm địa điểm KHÔNG gọi dịch vụ ngoài (QĐ-042): ô tìm của app Né Kẹt (màn 06) và tên của điểm giữ lâu trên bản đồ.

Nguồn: OSM (ODbL), đã tải sẵn cho đề tài. Không dùng gì của TomTom.
  - Địa điểm có tên trong vùng 30 ô TomTom, lấy từ du_lieu/ban_do/osm_poi_vung_tomtom.json (Overpass 30/10/2026):
    đại học, trường, chợ, siêu thị, TTTM, bệnh viện, nơi thờ tự, bến xe, trạm xe buýt…
  - Thêm (27/11/2026) du_lieu/ban_do/osm_dia_diem_vung_tomtom.json (`thu_thap/tai_osm.py dia_diem`): sân bay, nhà ga, công
    viên, bảo tàng, cơ quan, ngân hàng, quán ăn / cà phê, tên khu. Tệp RIÊNG vì tệp trên là đặc trưng của mô hình (D16).
    Bỏ tên khu chỉ có số ("Khu phố 7", "Ấp 3": hơn 1.500 cái, lặp khắp nơi).
  - Tên đường / hẻm: các cạnh có tên của đồ thị xe máy (dinh_tuyen/do_thi.py).
    - Cùng tên mà không nối nhau (vd "Đường Số 6" ở nhiều quận) thì tách thành nhiều đường.
    - Hẻm ở TP.HCM được OSM đặt tên theo số nhà đầu hẻm ("Hẻm 324 Dương Bá Trạc"), nên gõ "324 Dương Bá Trạc" cũng ra.
Không có số nhà từng căn (OSM vùng này rất ít addr:housenumber), không có địa điểm ngoài vùng bản đồ.

So khớp:
  - bỏ dấu, "đ" -> "d";
  - mở chữ tắt (ĐH, BV, THPT, TTTM, Q1…) ở cả câu gõ lẫn tên;
  - mọi từ gõ phải trùng một từ trong tên; riêng từ cuối được khớp dở vì người dùng đang gõ.
Điểm = khớp trọn từ + đúng thứ tự + đúng dấu + loại địa điểm (đại học, bệnh viện, chợ… xếp trước trạm xe buýt)
       − tên dài − xa điểm tham chiếu (nếu gửi).
Cùng tên trong bán kính GOP_M chỉ giữ kết quả điểm cao nhất (chợ Bến Thành và trạm xe buýt "Chợ Bến Thành" là một chỗ).
"""
import bisect
import json
import math
import os
import re
import unicodedata
from collections import defaultdict

import numpy as np

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEP_DIA_DIEM = os.path.join(GOC, 'du_lieu', 'ban_do', 'osm_poi_vung_tomtom.json')
TEP_DIA_DIEM_THEM = os.path.join(GOC, 'du_lieu', 'ban_do', 'osm_dia_diem_vung_tomtom.json')   # không có thì bỏ qua
TEN_KHU_CHI_SO = re.compile(r'^(khu phố|kp|ấp|tổ)\s*\d+\w?$', re.IGNORECASE)
TEP_CANH = os.path.join(GOC, 'du_lieu', 'do_thi', 'canh.parquet')

GOP_M = 400.0                 # cùng tên hiển thị, cách nhau dưới chừng này: coi là một chỗ
GAN_DIA_DIEM_M = 70.0         # tên điểm giữ lâu: có địa điểm trong bán kính này thì gọi theo địa điểm
GAN_DUONG_M = 150.0           # … không thì theo đường gần nhất trong bán kính này
HEM_TOI_DA = 3                # câu gõ không có số: tối đa chừng này hẻm, để hẻm không lấn đường chính

# Chữ tắt hay gặp trong cả tên OSM lẫn câu gõ. Đã bỏ dấu.
TAT = {
    'dh': 'dai hoc', 'dhqg': 'dai hoc quoc gia', 'cd': 'cao dang', 'thpt': 'trung hoc pho thong',
    'thcs': 'trung hoc co so', 'bv': 'benh vien', 'tttm': 'trung tam thuong mai', 'tt': 'trung tam',
    'tp': 'thanh pho', 'tphcm': 'thanh pho ho chi minh', 'hcm': 'ho chi minh', 'sg': 'sai gon',
    'cv': 'cong vien', 'bx': 'ben xe', 'ubnd': 'uy ban nhan dan', 'kdc': 'khu dan cu', 'cmt8': 'cach mang thang 8',
}

# loại OSM -> (nhãn hiển thị, nhóm icon, trọng số xếp hạng)
LOAI = {
    'university': ('Đại học', 'hoc', 3.0), 'college': ('Cao đẳng', 'hoc', 2.5), 'school': ('Trường học', 'hoc', 1.5),
    'kindergarten': ('Mầm non', 'hoc', 1.0),
    'hospital': ('Bệnh viện', 'y_te', 3.0), 'clinic': ('Phòng khám', 'y_te', 1.2),
    'marketplace': ('Chợ', 'mua_sam', 3.0), 'mall': ('Trung tâm thương mại', 'mua_sam', 3.0),
    'department_store': ('Trung tâm thương mại', 'mua_sam', 3.0), 'supermarket': ('Siêu thị', 'mua_sam', 2.0),
    'place_of_worship': ('Nơi thờ tự', 'tho_tu', 1.5), 'church': ('Nhà thờ', 'tho_tu', 1.5),
    'temple': ('Chùa', 'tho_tu', 1.5), 'mosque': ('Thánh đường', 'tho_tu', 1.5),
    'bus_station': ('Bến xe', 'xe', 2.5), 'station': ('Nhà ga', 'xe', 2.5),
    'bus_stop': ('Trạm xe buýt', 'xe', -0.5), 'platform': ('Trạm xe buýt', 'xe', -0.5),
    'attraction': ('Điểm tham quan', 'khac', 2.5), 'hotel': ('Khách sạn', 'khac', 1.5),
    'parking': ('Bãi giữ xe', 'xe', 0.0),
    # thêm 27/11 (osm_dia_diem_vung_tomtom.json)
    'aerodrome': ('Sân bay', 'may_bay', 4.0), 'terminal': ('Nhà ga sân bay', 'may_bay', 3.0),
    'park': ('Công viên', 'cong_vien', 2.5), 'water_park': ('Công viên nước', 'cong_vien', 2.5),
    'theme_park': ('Khu vui chơi', 'cong_vien', 3.0), 'zoo': ('Thảo cầm viên', 'cong_vien', 3.0),
    'stadium': ('Sân vận động', 'khac', 2.0), 'sports_centre': ('Trung tâm thể thao', 'khac', 1.5),
    'museum': ('Bảo tàng', 'co_quan', 3.0), 'gallery': ('Phòng tranh', 'co_quan', 1.5),
    'monument': ('Tượng đài', 'khac', 2.0), 'memorial': ('Đài tưởng niệm', 'khac', 1.5),
    'theatre': ('Nhà hát', 'khac', 2.0), 'cinema': ('Rạp phim', 'khac', 2.0),
    'townhall': ('Ủy ban', 'co_quan', 2.0), 'government': ('Cơ quan nhà nước', 'co_quan', 1.5),
    'police': ('Công an', 'co_quan', 1.5), 'courthouse': ('Tòa án', 'co_quan', 1.5),
    'post_office': ('Bưu điện', 'co_quan', 1.5), 'library': ('Thư viện', 'co_quan', 1.5),
    'community_centre': ('Nhà văn hóa', 'co_quan', 1.0), 'bank': ('Ngân hàng', 'co_quan', 0.8),
    'fuel': ('Cây xăng', 'xe', 0.8),
    'restaurant': ('Quán ăn', 'an_uong', 0.8), 'fast_food': ('Quán ăn nhanh', 'an_uong', 0.8),
    'cafe': ('Cà phê', 'an_uong', 0.8),
    'suburb': ('Khu vực', 'khu', 2.5), 'quarter': ('Khu vực', 'khu', 2.0), 'neighbourhood': ('Khu vực', 'khu', 1.0),
}
KHOA_LOAI = ('aeroway', 'amenity', 'shop', 'tourism', 'leisure', 'historic', 'office', 'railway', 'highway',
             'public_transport', 'place', 'building')
TEN_PHU = ('name:en', 'alt_name', 'old_name', 'official_name', 'short_name')
DUONG, HEM = ('Đường', 'duong', 2.5), ('Hẻm', 'duong', 0.3)


def sach(t):
    """OSM có chỗ gõ "Ð" (Eth, U+00D0) thay cho "Đ" (U+0110)."""
    return unicodedata.normalize('NFC', str(t)).replace('Ð', 'Đ').replace('ð', 'đ').strip()


def bo_dau(t):
    """Dãy từ không dấu, chữ thường: "Chợ Bến Thành" -> ['cho', 'ben', 'thanh']; "324/12" -> ['324', '12']."""
    t = unicodedata.normalize('NFD', sach(t).casefold().replace('đ', 'd'))
    return re.findall(r'[0-9a-z]+', ''.join(c for c in t if unicodedata.category(c) != 'Mn'))


def mo_tat(tu):
    """Mở chữ tắt: ['dh', 'bach', 'khoa'] -> ['dai', 'hoc', 'bach', 'khoa']; 'q1' -> 'quan 1', 'p12' -> 'phuong 12'."""
    ra = []
    for t in tu:
        m = re.fullmatch(r'([qp])(\d{1,2})', t)
        if m:
            ra += ['quan' if m[1] == 'q' else 'phuong', m[2]]
        else:
            ra += TAT.get(t, t).split()
    return ra


def tu_khoa(t):
    return mo_tat(bo_dau(t))


def vung_dam(ten, cau):
    """Các khúc [đầu, cuối) của tên khớp câu gõ, để tô đậm: từ trùng một từ gõ, hoặc bắt đầu bằng từ cuối đang gõ dở."""
    Q = tu_khoa(cau)
    if not Q:
        return []
    du, cuoi = set(Q), (Q[-1] if not cau.endswith(' ') else None)
    ra = []
    for m in re.finditer(r'\w+', ten):
        tu = mo_tat(bo_dau(m.group()))
        if any(t in du or (cuoi and t.startswith(cuoi)) for t in tu):
            if ra and ra[-1][1] >= m.start() - 1:
                ra[-1][1] = m.end()
            else:
                ra.append([m.start(), m.end()])
    return ra


def khoang_cach_m(vi1, kinh1, vi2, kinh2):
    """Xấp xỉ phẳng, đủ cho vài chục km ở TP.HCM."""
    dy = (np.asarray(vi2) - vi1) * 110_574
    dx = (np.asarray(kinh2) - kinh1) * 111_320 * math.cos(math.radians(vi1))
    return np.hypot(dx, dy)


def _so_vn(x, n=1):
    return f'{x:.{n}f}'.replace('.', ',')


def _dai_chu(m):
    return f'{round(m / 10) * 10:.0f} m' if m < 1000 else f'{_so_vn(m / 1000)} km'


class BoTim:
    """
    Chỉ mục tìm. Mỗi mục: dict ten, nhan, nhom, phu, vi, kinh, trong_so; và các dãy từ khóa để so (tên chính trước).
    Dựng từ danh sách mục để kiểm thử được; dung_tu_tep() đọc dữ liệu thật.
    """

    def __init__(self, muc, tu_cua_muc, diem_duong=None):
        self.muc = muc
        # giữa từng cạnh có tên (vĩ, kinh, chỉ số mục đường) — để gọi tên điểm giữ lâu theo đường gần nhất
        self.diem_duong = np.zeros((0, 3)) if diem_duong is None else np.asarray(diem_duong, dtype=np.float64)
        self.tu = tu_cua_muc                                  # i -> [dãy từ tên chính, dãy từ tên phụ…]
        self.co_dau = [m['ten'].casefold() for m in muc]
        self.vi = np.array([m['vi'] for m in muc])
        self.kinh = np.array([m['kinh'] for m in muc])
        chi_muc = defaultdict(set)
        for i, ds in enumerate(self.tu):
            for day in ds:
                for t in day:
                    chi_muc[t].add(i)
        self.chi_muc = dict(chi_muc)
        self.cac_tu = sorted(self.chi_muc)

    # ── tìm theo chữ ──
    def _ung_vien(self, q, cuoi):
        """Các mục có từ q (từ cuối: có từ bắt đầu bằng q)."""
        if not cuoi:
            return self.chi_muc.get(q, set())
        ra = set()
        k = bisect.bisect_left(self.cac_tu, q)
        while k < len(self.cac_tu) and self.cac_tu[k].startswith(q):
            ra |= self.chi_muc[self.cac_tu[k]]
            k += 1
        return ra

    @staticmethod
    def _cham_day(Q, T, dang_go):
        """Điểm khớp dãy câu gõ Q vào dãy tên T, None nếu có từ không khớp."""
        diem, vt = 0.0, []
        for k, q in enumerate(Q):
            cuoi = dang_go and k == len(Q) - 1
            j_trung = next((j for j, t in enumerate(T) if t == q and j not in vt), None)
            if j_trung is not None:
                diem += 2
                vt.append(j_trung)
                continue
            j_do = next((j for j, t in enumerate(T) if cuoi and t.startswith(q) and j not in vt), None)
            if j_do is None:
                return None
            diem += 1
            vt.append(j_do)
        if len(vt) > 1 and all(b > a for a, b in zip(vt, vt[1:])):
            diem += 1.5
            if all(b == a + 1 for a, b in zip(vt, vt[1:])):
                diem += 1.5
        return diem - 0.04 * max(0, len(T) - len(Q))

    def tim(self, cau, vi=None, kinh=None, so=8):
        Q = tu_khoa(cau)
        if not Q:
            return []
        dang_go = not cau.endswith(' ')                           # chưa gõ dấu cách: từ cuối còn dở
        uv = None
        for k, q in enumerate(Q):
            s = self._ung_vien(q, dang_go and k == len(Q) - 1)
            uv = s if uv is None else uv & s
            if not uv:
                return []
        co_so = any(q.isdigit() for q in Q)
        cau_co_dau = sach(cau).casefold()
        co_dau = any(ord(c) > 127 for c in cau_co_dau)
        cham = []
        for i in uv:
            ds = [self._cham_day(Q, T, dang_go) for T in self.tu[i]]
            ds = [d if k == 0 else d - 1 for k, d in enumerate(ds) if d is not None]
            if not ds:
                continue
            m = self.muc[i]
            d = max(ds) + m['trong_so']
            if co_dau and re.sub(r'\s+', ' ', cau_co_dau).strip() in self.co_dau[i]:
                d += 2
            cham.append((d, i))
        cham.sort(reverse=True)
        cach = None
        if vi is not None and kinh is not None and cham:
            idx = np.array([i for _, i in cham])
            cach = dict(zip(idx.tolist(), khoang_cach_m(vi, kinh, self.vi[idx], self.kinh[idx]).tolist()))
            cham = sorted(((d - 0.6 * math.log1p(cach[i] / 1000), i) for d, i in cham), reverse=True)
        ra, giu, so_hem = [], [], 0
        for d, i in cham:
            m = self.muc[i]
            if m['nhan'] == 'Hẻm' and not co_so and so_hem >= HEM_TOI_DA:
                continue
            if any(self._trung(i, j) for j in giu):
                continue
            so_hem += m['nhan'] == 'Hẻm'
            giu.append(i)
            x = {k: m[k] for k in ('ten', 'nhan', 'nhom', 'phu', 'vi', 'kinh')}
            x['dam'] = vung_dam(m['ten'], cau)
            if cach is not None:
                x['cach_m'] = round(cach[i])
            ra.append(x)
            if len(ra) >= so:
                break
        return ra

    def _khoa_gop(self, i):
        """Khóa so trùng: "Đường X" và "X" là một đường (như chi_dan.chuan_ten)."""
        T = self.tu[i][0]
        return tuple(T[1:] if self.muc[i]['nhom'] == 'duong' and T[:1] == ['duong'] else T)

    def _trung(self, i, j):
        """Mục i có phải chỗ đã ra (mục j, điểm cao hơn) không."""
        mi, mj = self.muc[i], self.muc[j]
        ki, kj = self._khoa_gop(i), self._khoa_gop(j)
        d = float(khoang_cach_m(mi['vi'], mi['kinh'], mj['vi'], mj['kinh']))
        if ki == kj:
            if d < GOP_M:
                return True
            if mi['nhom'] == mj['nhom'] == 'duong':          # khúc rời của cùng một đường (đứt vì đoạn không tên)
                p = self.diem_duong[self.diem_duong[:, 2] == j]
                if len(p) and khoang_cach_m(mi['vi'], mi['kinh'], p[:, 0], p[:, 1]).min() < 2 * GOP_M:
                    return True
        # trạm xe buýt mang tên địa điểm vừa ra ("Đại học Bách Khoa" cạnh trường Đại học Bách khoa)
        return mi['trong_so'] <= 0 and mj['nhom'] != 'duong' and set(ki) <= set(kj) and d < 2 * GOP_M

    # ── tên của một điểm (giữ lâu trên bản đồ) ──
    def ten_diem(self, vi, kinh):
        """Địa điểm (không tính trạm xe buýt, bãi xe) trong GAN_DIA_DIEM_M m; không có thì đường gần nhất."""
        la_dd = np.array([m['nhom'] != 'duong' and m['trong_so'] > 0.5 for m in self.muc])
        cach = np.where(la_dd, khoang_cach_m(vi, kinh, self.vi, self.kinh), np.inf)
        i, c = (int(np.argmin(cach)), float(cach.min())) if len(cach) else (None, np.inf)
        if c > GAN_DIA_DIEM_M and len(self.diem_duong):
            cd = khoang_cach_m(vi, kinh, self.diem_duong[:, 0], self.diem_duong[:, 1])
            k = int(np.argmin(cd))
            i, c = (int(self.diem_duong[k, 2]), float(cd[k])) if cd[k] <= GAN_DUONG_M else (None, np.inf)
        if i is None or not np.isfinite(c):
            return {'ten': 'Điểm đã chọn', 'nhan': '', 'nhom': 'khac', 'cach_m': None, 'vi': vi, 'kinh': kinh}
        m = self.muc[i]
        return {'ten': m['ten'], 'nhan': m['nhan'], 'nhom': m['nhom'], 'cach_m': round(c), 'vi': vi, 'kinh': kinh}


def _dia_diem_osm(cac_tep=(TEP_DIA_DIEM, TEP_DIA_DIEM_THEM)):
    """Mục địa điểm từ các tệp Overpass (tệp không có thì bỏ qua; phần tử trùng mã OSM chỉ lấy một lần)."""
    el, da_co = [], set()
    for tep in cac_tep:
        if not os.path.exists(tep):
            continue
        for e in json.load(open(tep, encoding='utf-8'))['elements']:
            if (e['type'], e['id']) not in da_co:
                da_co.add((e['type'], e['id']))
                el.append(e)
    muc, tu = [], []
    for e in el:
        t = e.get('tags', {})
        ten = sach(t.get('name:vi') or t.get('name') or '')
        if not ten or (t.get('place') and TEN_KHU_CHI_SO.match(ten)):
            continue
        p = (e['lat'], e['lon']) if e['type'] == 'node' else (e.get('center', {}).get('lat'), e.get('center', {}).get('lon'))
        if p[0] is None:
            continue
        loai = next((t[k] for k in KHOA_LOAI if t.get(k) in LOAI), None)
        nhan, nhom, w = LOAI.get(loai, ('Địa điểm', 'khac', 1.0))
        so_nha, duong = sach(t.get('addr:housenumber', '')), sach(t.get('addr:street', ''))
        quan = sach(t.get('addr:district', ''))
        quan = f'Quận {quan}' if quan.isdigit() else quan
        dia_chi = f'{so_nha} {duong}'.strip() if duong else quan
        muc.append({'ten': ten, 'nhan': nhan, 'nhom': nhom, 'phu': ' · '.join(x for x in (nhan, dia_chi) if x),
                    'vi': round(p[0], 6), 'kinh': round(p[1], 6), 'trong_so': w})
        tu.append([tu_khoa(ten)] + [tu_khoa(t[k]) for k in TEN_PHU if t.get(k)])
    return muc, tu


def _duong_do_thi(G, tep_canh=TEP_CANH):
    """
    Mục đường / hẻm từ cạnh có tên của đồ thị. Gom cạnh cùng tên nối nhau (chung nút) thành một đường; điểm đại diện là
    giữa cạnh gần trọng tâm của đường đó.
    """
    import pandas as pd
    c = pd.read_parquet(tep_canh, columns=['u', 'v', 'ten', 'dai'])
    c = c[c['ten'] != '']
    cha = {}

    def goc(x):
        while cha.setdefault(x, x) != x:
            cha[x] = cha[cha[x]]
            x = cha[x]
        return x

    ten_s, u_s, v_s, dai_s = c['ten'].map(sach).to_numpy(), c['u'].to_numpy(), c['v'].to_numpy(), c['dai'].to_numpy()
    for ten, u, v in zip(ten_s, u_s, v_s):
        a, b = goc((ten, u)), goc((ten, v))
        if a != b:
            cha[a] = b
    nhom = defaultdict(list)
    da_tinh = set()
    for ten, u, v, d in zip(ten_s, u_s, v_s, dai_s):
        cap = (ten, min(u, v), max(u, v))                    # đường hai chiều có hai cạnh ngược nhau: tính một
        if cap in da_tinh:
            continue
        da_tinh.add(cap)
        nu, nv = G.nodes[u], G.nodes[v]
        nhom[goc((ten, u))].append(((nu['y'] + nv['y']) / 2, (nu['x'] + nv['x']) / 2, d))
    muc, tu, diem = [], [], []
    for (ten, _), ds in nhom.items():
        a = np.array(ds)
        dai = float(a[:, 2].sum())
        tam_vi, tam_kinh = np.average(a[:, 0], weights=a[:, 2] + 1e-6), np.average(a[:, 1], weights=a[:, 2] + 1e-6)
        k = int(np.argmin(khoang_cach_m(tam_vi, tam_kinh, a[:, 0], a[:, 1])))
        nhan, nhom_ic, w = HEM if ten.casefold().startswith('hẻm') else DUONG
        muc.append({'ten': ten, 'nhan': nhan, 'nhom': nhom_ic, 'phu': f'{nhan} · dài {_dai_chu(dai)}',
                    'vi': round(float(a[k, 0]), 6), 'kinh': round(float(a[k, 1]), 6), 'trong_so': w + min(dai, 3000) / 3000})
        tu.append([tu_khoa(ten)])
        diem += [(y, x, len(muc) - 1) for y, x, _ in ds]
    return muc, tu, diem


def dung_tu_tep(G):
    """Bộ tìm từ dữ liệu thật (~vài giây): địa điểm OSM + đường của đồ thị G (nút có 'y' vĩ độ, 'x' kinh độ)."""
    m1, t1 = _dia_diem_osm()
    m2, t2, diem = _duong_do_thi(G)
    return BoTim(m1 + m2, t1 + t2, [(y, x, i + len(m1)) for y, x, i in diem])

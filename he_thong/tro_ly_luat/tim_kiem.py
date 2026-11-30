"""
Tìm đoạn luật cho câu hỏi của shipper (trợ lý luật giao thông, QĐ-030, QĐ-049). Không gọi dịch vụ ngoài, không tốn phí.

BM25 trên các đoạn đã chia (du_lieu/luat/doan.parquet, xu_ly/chia_luat.py):
  - từ = âm tiết; lập chỉ mục CẢ chữ có dấu lẫn chữ bỏ dấu (shipper hay gõ không dấu: "vuot den do"), thêm cặp âm tiết
    liền nhau (bigram) để giữ cụm như "nồng độ", "đèn tín hiệu";
  - mở rộng câu hỏi bằng bảng từ ĐỜI THƯỜNG -> từ của văn bản luật (TU_DONG_NGHIA): "vượt đèn đỏ" -> "không chấp hành hiệu
    lệnh của đèn tín hiệu giao thông", "bằng lái" -> "giấy phép lái xe"…
    Bảng này chỉ được chỉnh theo nửa câu hỏi LẺ của bộ thử (danh_gia/rag/cham_tim_kiem.py); nửa CHẴN để chấm.
  - đoạn văn bản gốc đã bị sửa (bi_sua_boi) được trả kèm đoạn sửa đổi tương ứng ở bước trả lời (tra_loi.py).

    from tim_kiem import BoTim
    bo = BoTim.nap()
    bo.tim("vượt đèn đỏ phạt bao nhiêu", k=5)  -> [(điểm, dict đoạn)]
"""
import os
import re
import unicodedata

import numpy as np
import pandas as pd
from scipy import sparse

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
TEP_DOAN = os.path.join(GOC, 'du_lieu', 'luat', 'doan.parquet')
K1, B = 1.5, 0.75

# Cách nói đời thường (viết KHÔNG DẤU, khớp trên câu hỏi đã bỏ dấu) -> từ ngữ của văn bản luật thêm vào câu hỏi.
# Chỉ thêm từ, không bỏ từ gốc của người hỏi.
TU_DONG_NGHIA = [
    ('vuot den do', 'không chấp hành hiệu lệnh của đèn tín hiệu giao thông'),
    ('den do', 'đèn tín hiệu giao thông'),
    ('den vang', 'tín hiệu đèn màu vàng vạch dừng'),
    ('bang lai', 'giấy phép lái xe'),
    ('giay phep lai', 'giấy phép lái xe'),
    ('xi nhan', 'tín hiệu báo hướng đèn tín hiệu'),
    ('say xin', 'nồng độ cồn'),
    ('ruou bia', 'nồng độ cồn rượu, bia'),
    ('uong bia', 'nồng độ cồn'),
    ('uong ruou', 'nồng độ cồn'),
    ('thoi con', 'kiểm tra về nồng độ cồn'),
    ('boc dau', 'chạy bằng một bánh'),
    ('nep po', 'rú ga nẹt pô'),
    ('ru ga', 'rú ga nẹt pô'),
    ('do po', 'bộ phận giảm thanh, giảm khói'),
    ('cavet', 'chứng nhận đăng ký xe'),
    ('ca vet', 'chứng nhận đăng ký xe'),
    ('giay dang ky xe', 'chứng nhận đăng ký xe'),
    ('dang ky xe', 'chứng nhận đăng ký xe'),
    ('sang ten', 'chuyển quyền sở hữu đăng ký xe'),
    ('phan khoi', 'dung tích xi-lanh cm 3'),
    ('xe tay ga', 'xe mô tô'),
    ('xe may dien', 'xe mô tô xe gắn máy công suất động cơ điện'),
    ('xe ga', 'xe mô tô'),
    ('do xe', 'đỗ xe'),
    ('dau xe', 'dừng xe, đỗ xe'),
    ('dung xe', 'dừng xe, đỗ xe'),
    ('via he', 'hè phố lề đường phần đường dành cho người đi bộ'),
    ('le duong', 'lề đường'),
    ('dien thoai', 'điện thoại di động'),
    ('che du', 'sử dụng ô (dù)'),
    ('cam o', 'sử dụng ô (dù)'),
    ('cam du', 'sử dụng ô (dù)'),
    ('non bao hiem', 'mũ bảo hiểm'),
    ('mu bao hiem', 'mũ bảo hiểm cho người đi mô tô, xe máy'),
    ('cho 2 nguoi', 'chở theo 02 người'),
    ('cho hai nguoi', 'chở theo 02 người'),
    ('cho 3 nguoi', 'chở theo từ 03 người trở lên'),
    ('ba nguoi', 'chở theo từ 03 người trở lên'),
    ('qua toc do', 'chạy quá tốc độ quy định'),
    ('chay nhanh', 'chạy quá tốc độ quy định'),
    ('lan lach', 'lạng lách, đánh võng'),
    ('lang lach', 'lạng lách, đánh võng'),
    ('di nguoc chieu', 'đi ngược chiều'),
    ('quay dau', 'quay đầu xe'),
    ('cao toc', 'đường cao tốc'),
    ('csgt', 'cảnh sát giao thông người điều khiển giao thông người thi hành công vụ'),
    ('canh sat giao thong', 'cảnh sát giao thông người điều khiển giao thông'),
    ('xe cuu thuong', 'xe được quyền ưu tiên'),
    ('xe cuu hoa', 'xe được quyền ưu tiên'),
    ('xe uu tien', 'xe được quyền ưu tiên'),
    ('phat nguoi', 'phương tiện, thiết bị kỹ thuật nghiệp vụ'),
    ('camera', 'phương tiện, thiết bị kỹ thuật nghiệp vụ'),
    ('giu xe', 'tạm giữ phương tiện'),
    ('tam giu', 'tạm giữ phương tiện'),
    ('nop phat', 'thời hạn thi hành quyết định xử phạt'),
    ('dong phat', 'thời hạn thi hành quyết định xử phạt'),
    ('tru diem', 'trừ điểm giấy phép lái xe'),
    ('het diem', 'trừ hết điểm giấy phép lái xe'),
    ('phuc hoi diem', 'phục hồi điểm giấy phép lái xe'),
    ('cong diem', 'phục hồi điểm giấy phép lái xe'),
    ('tai nan', 'tai nạn giao thông'),
    ('bo chay', 'không dừng ngay phương tiện bỏ chạy'),
    ('shipper', 'xe mô tô, xe gắn máy kinh doanh vận chuyển hàng hóa'),
    ('giao hang', 'vận chuyển hàng hóa'),
    ('xe om', 'xe mô tô kinh doanh vận chuyển hành khách'),
    ('grab', 'phần mềm ứng dụng hỗ trợ kết nối vận tải'),
    ('app', 'phần mềm ứng dụng hỗ trợ kết nối vận tải'),
    ('hang cong kenh', 'hàng hóa xếp trên xe'),
    ('decal', 'thay đổi khả năng nhận diện biển số'),
    ('bien so', 'biển số xe'),
    ('vach lien', 'vạch liền nét'),
    ('vach dut', 'vạch đứt nét'),
    ('vach vang', 'vạch màu vàng'),
    ('nguoi di bo', 'người đi bộ'),
    ('nga tu', 'nơi đường giao nhau'),
    ('vong xoay', 'vòng xuyến'),
    # kiến thức chung về hình dạng biển (QCVN 41): tròn viền đỏ = cấm, tam giác = nguy hiểm, tròn xanh = hiệu lệnh…
    ('bien tron vien do', 'biển báo cấm'),
    ('bien tron do', 'biển báo cấm'),
    ('bien tam giac', 'biển báo nguy hiểm và cảnh báo'),
    ('bien tron xanh', 'biển hiệu lệnh'),
    ('bien vuong xanh', 'biển chỉ dẫn'),
    ('toc do toi da', 'tốc độ khai thác tối đa tốc độ tối đa cho phép'),
    ('bao lau', 'thời hạn thời hiệu'),
    ('khong dong y', 'khiếu nại khởi kiện'),
    ('khieu nai', 'khiếu nại'),
    ('may tuoi', 'tuổi của người điều khiển phương tiện đủ tuổi trở lên'),
    ('bao nhieu tuoi', 'tuổi của người điều khiển phương tiện đủ tuổi trở lên'),
    ('bang a1', 'giấy phép lái xe hạng A1'),
    ('bang a', 'giấy phép lái xe hạng A'),
    ('hang a1', 'giấy phép lái xe hạng A1'),
    ('chay toi da', 'tốc độ tối đa cho phép tốc độ khai thác tối đa'),
    ('km h', 'tốc độ'),                                   # "km/h" tách thành 2 âm tiết
    ('bat den', 'đèn chiếu sáng'),
    ('khong bat den', 'không bật đèn chiếu sáng'),
    ('tong cong bao nhieu diem', 'điểm của giấy phép lái xe'),
]
# Mã biển báo trong câu hỏi ("biển P.127", "DP.135"): tra đúng mục biển. Mã hiếm nên điểm BM25 của nó từng bị các từ
# phổ biến như "ý nghĩa" lấn át (29/11).
R_MA_BIEN = re.compile(r'\b(dp|p|w|r|i|s)\.?\s?(\d{3})([a-z]?)\b', re.I)
HS_MA_BIEN = 3.0

R_TU = re.compile(r'[0-9a-zA-ZÀ-ỹđĐ]+(?:[.,][0-9]+)*')


def bo_dau(t):
    t = unicodedata.normalize('NFD', t)
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return t.replace('đ', 'd').replace('Đ', 'D')


def am_tiet(t):
    return R_TU.findall(unicodedata.normalize('NFC', t).lower())


def tu_cua(t):
    """Âm tiết có dấu + âm tiết bỏ dấu (tiền tố "~") + cặp liền nhau của cả hai."""
    a = am_tiet(t)
    k = [bo_dau(x) for x in a]
    ra = a + ['~' + x for x in k]
    ra += [f'{x}_{y}' for x, y in zip(a, a[1:])] + [f'~{x}_{y}' for x, y in zip(k, k[1:])]
    return ra


# Ưu tiên theo người dùng đích (shipper đi XE MÁY) và theo ý câu hỏi. Đo 29/11 trên nửa chỉnh: hỏi "phạt bao nhiêu" mà BM25
# trả điều luật quy tắc (Luật 36) thay vì điều khoản xử phạt; chữ "xe máy" khớp nhầm "xe máy chuyên dùng" (NĐ 168 Điều 8)
# và các điều phạt ô tô (Điều 6).
R_HOI_PHAT = re.compile(r'\b(phat|xu phat|xu ly|bao nhieu tien|muc phat|tru diem|tru may diem|tuoc bang|tuoc giay|tich thu)\b')
XE_KHAC = {
    'o_to': re.compile(r'\b(o to|oto|xe hoi|xe tai|xe khach|xe con)\b'),
    'chuyen_dung': re.compile(r'\bchuyen dung\b'),
    'xe_dap': re.compile(r'\bxe dap\b'),
    'di_bo': re.compile(r'\bdi bo\b'),
    'tho_so': re.compile(r'\bxe tho so|xe ba gac|xe xich lo\b'),
}
VB_XU_PHAT = {'ND168_2024', 'ND238_2026'}
HS_XU_PHAT, HS_XE_KHAC, HS_XE_MAY = 1.5, 0.55, 1.25


def loai_xe_cua_dieu(ten):
    """Loại xe mà một điều luật nhắm tới, đọc từ tiêu đề điều (None nếu không riêng loại nào)."""
    t = bo_dau(ten or '').lower()
    if 'chuyen dung' in t:
        return 'chuyen_dung'
    if 'mo to' in t or 'gan may' in t:
        return 'xe_may'
    if 'o to' in t:
        return 'o_to'
    if 'xe dap' in t:
        return 'xe_dap'
    if 'nguoi di bo' in t:
        return 'di_bo'
    if 'tho so' in t:
        return 'tho_so'
    return None


def mo_rong(cau):
    """Thêm từ ngữ luật cho các cách nói đời thường có trong câu hỏi (khớp trên chữ bỏ dấu)."""
    k = ' ' + ' '.join(bo_dau(x) for x in am_tiet(cau)) + ' '
    them = [v for tu, v in TU_DONG_NGHIA if v and f' {tu} ' in k]
    return cau + (' ' + ' '.join(them) if them else '')


class BoTim:
    def __init__(self, doan):
        self.doan = doan.reset_index(drop=True)
        van = (self.doan['trich_dan'] + ' ' + self.doan['ten_dieu'].fillna('') + ' ' + self.doan['noi_dung']).tolist()
        tu_vb = [tu_cua(v) for v in van]
        self.tu_dien = {}
        hang, cot, gt = [], [], []
        for i, ds in enumerate(tu_vb):
            dem = {}
            for t in ds:
                j = self.tu_dien.setdefault(t, len(self.tu_dien))
                dem[j] = dem.get(j, 0) + 1
            hang += [i] * len(dem)
            cot += list(dem)
            gt += list(dem.values())
        tf = sparse.csr_matrix((np.array(gt, dtype=np.float32), (hang, cot)), shape=(len(van), len(self.tu_dien)))
        dai = np.asarray(tf.sum(axis=1)).ravel()
        n_doc = np.asarray((tf > 0).sum(axis=0)).ravel()
        self.idf = np.log(1 + (len(van) - n_doc + 0.5) / (n_doc + 0.5)).astype(np.float32)
        # BM25: tf * (k1 + 1) / (tf + k1 * (1 - b + b * dai / dai_tb)), tính sẵn cho mọi ô khác 0
        tf = tf.tocoo()
        chuan = K1 * (1 - B + B * dai[tf.row] / dai.mean())
        w = tf.data * (K1 + 1) / (tf.data + chuan)
        self.ma_tran = sparse.csc_matrix((w.astype(np.float32), (tf.row, tf.col)), shape=tf.shape)
        self.la_xu_phat = self.doan['ma_vb'].isin(VB_XU_PHAT).to_numpy()
        self.loai_xe = self.doan['ten_dieu'].map(loai_xe_cua_dieu).to_numpy()

    @classmethod
    def nap(cls, tep=TEP_DOAN):
        return cls(pd.read_parquet(tep))

    def diem(self, cau):
        q = {}
        for t in tu_cua(mo_rong(cau)):
            j = self.tu_dien.get(t)
            if j is not None:
                q[j] = q.get(j, 0) + 1
        if not q:
            return np.zeros(len(self.doan), dtype=np.float32)
        cot = np.fromiter(q, dtype=np.int64)
        trong = self.idf[cot] * np.fromiter(q.values(), dtype=np.float32) ** 0.5
        s = np.asarray(self.ma_tran[:, cot] @ trong).ravel()
        return s * self.he_so_uu_tien(cau)

    def he_so_uu_tien(self, cau):
        """Nhân điểm: hỏi phạt -> ưu tiên văn bản xử phạt; điều dành cho loại xe khác mà câu hỏi không nhắc -> hạ."""
        k = ' '.join(bo_dau(x) for x in am_tiet(cau))
        hs = np.ones(len(self.doan), dtype=np.float32)
        if R_HOI_PHAT.search(k):
            hs[self.la_xu_phat] *= HS_XU_PHAT
        nhac = {ten for ten, r in XE_KHAC.items() if r.search(k)}
        for ten in XE_KHAC:
            if ten not in nhac:
                hs[self.loai_xe == ten] *= HS_XE_KHAC
        if not nhac:
            hs[self.loai_xe == 'xe_may'] *= HS_XE_MAY
        for a, so, duoi in R_MA_BIEN.findall(bo_dau(cau)):
            ma = re.compile(rf'\b{a.upper()}\.{so}{duoi.lower()}', re.I)
            hs[self.doan['ten_dieu'].fillna('').str.contains(ma).to_numpy()] *= HS_MA_BIEN
        return hs

    def tim(self, cau, k=8):
        s = self.diem(cau)
        top = np.argsort(-s)[:k]
        return [(float(s[i]), self.doan.iloc[i].to_dict()) for i in top if s[i] > 0]

"""
Chia văn bản pháp luật đã tải (thu_thap/tai_luat.py) thành ĐOẠN cho trợ lý luật (RAG, QĐ-030, QĐ-049).

Đơn vị: KHOẢN, kèm tiêu đề Điều và vị trí Phần / Chương / Mục.
  - Điều ngắn (<= DIEU_NGAN ký tự) giữ nguyên một đoạn.
  - Khoản dài (nhiều điểm) tách thành nhiều phần <= TOI_DA ký tự. Mỗi phần LẶP LẠI câu dẫn của khoản
    (vd "4. Phạt tiền từ 800.000 đồng đến 1.000.000 đồng đối với … sau đây:"), để không phần nào mất mức phạt.
Văn bản SỬA ĐỔI không ghép chữ vào văn bản gốc (dễ sai). Thay vào đó:
  - đọc mỗi khoản của văn bản sửa đổi xem nó sửa / bổ sung / bãi bỏ Điều - khoản - điểm nào của văn bản gốc nào;
  - gắn nhãn `bi_sua_boi` vào các đoạn gốc bị đụng tới. Lúc trả lời, gặp đoạn gốc có nhãn thì lấy kèm đoạn sửa đổi và ưu
    tiên đoạn sửa đổi (văn bản mới hơn).
Lọc: Bộ luật Hình sự (và luật sửa đổi nó) chỉ giữ các tội xâm phạm an toàn giao thông (Điều 260 → 284).

    python xu_ly/chia_luat.py        -> du_lieu/luat/doan.parquet, doan_mau.jsonl, _thong_ke.json
"""
import hashlib
import json
import os
import re
import subprocess
import sys
import unicodedata

import pandas as pd
from bs4 import BeautifulSoup

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
LUAT = os.path.join(GOC, 'du_lieu', 'luat')
DANH_MUC = os.path.join(GOC, 'thu_thap', 'danh_muc_luat.json')
DIEU_NGAN = 1200
TOI_DA = 2000
BLHS = {'BLHS100_2015', 'L12_2017', 'L86_2025'}
DIEU_GIAO_THONG_BLHS = range(260, 285)

R_PHAN = re.compile(r'^PHẦN\s+THỨ\s+\S+', re.I)
R_CHUONG = re.compile(r'^Chương\s+([IVXLC]+|\d+)\b', re.I)
R_MUC = re.compile(r'^Mục\s+(\d+)\b', re.I)
R_DIEU = re.compile(r'^Điều\s+(\d+[a-zđ]?)\s*\.?\s*(.*)$')
R_KHOAN = re.compile(r'^(\d+[a-zđ]?)\.\s+(.*)$')
R_DIEM = re.compile(r'^([a-zđ](?:\d)?)\)\s*(.*)$')
R_MO_NGOAC = re.compile(r'^\s*["“]')
R_DONG_NGOAC = re.compile(r'["”]\s*[.;,]?\s*$')
R_KHOAN_SUA = re.compile(r'^(\d+)[a-zđ]?\.\s+(Sửa đổi|Bổ sung|Bãi bỏ|Thay thế|Thay cụm từ|Thay từ|Bỏ cụm từ|Bỏ từ|Đính chính)', re.I)


def chuan(t):
    """Chuẩn hóa: NFC, khoảng trắng gọn; bỏ dấu chú thích "[99]" của văn bản hợp nhất."""
    t = unicodedata.normalize('NFC', t.replace('\xa0', ' '))
    t = re.sub(r'\s*\[\d{1,3}\]', '', t)
    return re.sub(r'\s+', ' ', t).strip()


# Phần quy phạm hết ở khối ký tên / nơi nhận; sau đó là phụ lục, mẫu biểu (có cả "Điều 1, Điều 2" của mẫu quyết định —
# từng bị đọc nhầm thành điều luật, 28/11), chú thích của văn bản hợp nhất.
R_HET = re.compile(r'Nơi nhận\s*:|XÁC THỰC VĂN BẢN HỢP NHẤT|^PHỤ LỤC\b|^Phụ lục\s+[IVXLC\d]+\b|^Mẫu số\s+\d+')


def cac_dong(html):
    """[(lớp prov-*, chữ)] theo thứ tự trong văn bản; bảng thành một dòng 'BẢNG: ô | ô; …'."""
    soup = BeautifulSoup(html, 'lxml')
    ra = []
    for el in soup.find_all(['p', 'table']):
        if el.name == 'p' and el.find_parent('table') is not None:
            continue
        lop = next((c for c in (el.get('class') or []) if c.startswith('prov-')), None)
        if el.name == 'table':
            hang = [' | '.join(chuan(o.get_text(' ')) for o in tr.find_all(['td', 'th'])) for tr in el.find_all('tr')]
            chu = 'BẢNG: ' + '; '.join(h for h in hang if h.strip(' |'))
            lop = 'prov-table'
        else:
            chu = chuan(el.get_text(' '))
        if chu:
            ra.append((lop, chu))
    return ra


def cay(dong):
    """
    Dựng cây Điều -> Khoản -> Điểm. Lớp prov-* là gợi ý; nhận dạng chính theo chữ đầu dòng (một số văn bản không có lớp).
    Trả danh sách điều: {phan, chuong, muc, so, ten, mo_dau: [chữ], khoan: [{so, dan, diem: [(nhãn, chữ)], them: [chữ]}]}.
    """
    dieu_ds, phan, chuong, muc = [], None, None, None
    cho_ten_chuong = False
    d = k = None
    ngoac = False
    for lop, chu in dong:
        if dieu_ds and R_HET.search(chu):
            break
        # Văn bản sửa đổi trích nguyên văn điều mới trong ngoặc kép ('77. Sửa đổi Điều 265 như sau:' rồi '"Điều 265. …',
        # '1. Người nào…'). Các dòng đó (lớp prov-content) là NỘI DUNG của khoản sửa, không mở khoản mới — trước 29/11 chúng
        # bị hiểu là khoản 1, 2… nên Luật 12/2017 dồn 71 đoạn vào "khoản 1", kéo theo cả tội không thuộc giao thông.
        mo = lop == 'prov-content' and d is not None and R_MO_NGOAC.match(chu) and not R_DONG_NGOAC.search(chu.strip()[1:])
        if ngoac and k is not None and not mo:
            # ngoặc đóng giữa dòng ('…ký.”; khoản 6…') thì không bắt được: khoản thật kế tiếp ('10. Bổ sung khoản 3…') vẫn
            # phải mở khoản mới — nhận theo động từ sửa đổi ở đầu + số liền sau khoản đang mở
            m = R_KHOAN_SUA.match(chu)
            so = re.match(r'\d+', k['so'])
            if m and so and int(m.group(1)) == int(so.group()) + 1:
                ngoac = False
        if (ngoac and lop == 'prov-content' and d is not None) or mo:
            if k is not None:
                k['them'].append(chu)
                k['dong'].append((None, chu))
            else:
                d['mo_dau'].append(chu)
            ngoac = True if mo else not R_DONG_NGOAC.search(chu)
            continue
        ngoac = False
        if R_PHAN.match(chu) or lop == 'prov-part':
            phan, chuong, muc = chu, None, None
            continue
        if R_CHUONG.match(chu):
            chuong, muc, cho_ten_chuong = chu, None, True
            continue
        if cho_ten_chuong and lop == 'prov-chapter' and not R_DIEU.match(chu):
            chuong = f'{chuong} {chu}'
            cho_ten_chuong = False
            continue
        cho_ten_chuong = False
        if R_MUC.match(chu) and lop in (None, 'prov-section'):
            muc = chu
            continue
        m = R_DIEU.match(chu)
        if m and lop in (None, 'prov-article', 'prov-content'):
            d = {'phan': phan, 'chuong': chuong, 'muc': muc, 'so': m.group(1), 'ten': m.group(2).strip(' .'),
                 'mo_dau': [], 'khoan': []}
            dieu_ds.append(d)
            k = None
            continue
        if d is None:
            continue                                   # phần đầu văn bản (căn cứ…): bỏ
        m = R_KHOAN.match(chu)
        # vbpl có chỗ gắn nhầm lớp prov-item cho khoản ('10. Bổ sung khoản 3…' của Luật 88/2025): nhận nếu số liền sau khoản trước
        lien_sau = (k is not None and re.match(r'\d+', k['so']) and m and re.match(r'\d+', m.group(1))
                    and int(re.match(r'\d+', m.group(1)).group()) == int(re.match(r'\d+', k['so']).group()) + 1)
        if m and (lop in (None, 'prov-clause', 'prov-content') or (lop == 'prov-item' and lien_sau)):
            k = {'so': m.group(1), 'dan': chu, 'diem': [], 'them': [], 'dong': []}   # dong: mọi dòng sau câu dẫn, ĐÚNG thứ tự
            d['khoan'].append(k)
            continue
        m = R_DIEM.match(chu)
        if m and lop in (None, 'prov-item', 'prov-content') and k is not None:
            k['diem'].append((m.group(1), chu))
            k['dong'].append((m.group(1), chu))
            continue
        if k is not None:
            k['them'].append(chu)
            k['dong'].append((None, chu))
        else:
            d['mo_dau'].append(chu)
    return dieu_ds


def ten_trich(meta):
    """Tên văn bản trong câu trích dẫn: luật gọi kèm tên ("Luật Đường bộ số 35/2024/QH15"), còn lại theo số hiệu
    ("Nghị định số 238/2026/NĐ-CP") — tên đầy đủ của nghị định sửa đổi dài cả trăm chữ."""
    if meta['loai'] in ('Luật', 'Bộ luật'):
        return f'{meta["loai"]} {meta["ten_ngan"]} số {meta["so_hieu"]}'.strip()
    return f'{meta["loai"]} số {meta["so_hieu"]}'.strip()


def trich(diem, khoan, dieu, vb):
    s = f'Điều {dieu} {vb}'
    if khoan:
        s = f'khoản {khoan} ' + s
    if diem:
        s = f'điểm {diem} ' + s
    return s[0].upper() + s[1:]


def doan_cua_van_ban(ma, meta, dieu_ds):
    """Các đoạn (dict) của một văn bản."""
    ten_vb = ten_trich(meta)
    ra = []

    def them(d, khoan, phan_so, noi_dung, diem_nhan):
        tieu = f'Điều {d["so"]}. {d["ten"]}'.strip()
        ra.append({'ma_vb': ma, 'dieu': d['so'], 'ten_dieu': d['ten'], 'khoan': khoan, 'phan_so': phan_so,
                   'diem': diem_nhan, 'phan': d['phan'], 'chuong': d['chuong'], 'muc': d['muc'],
                   'trich_dan': trich(None, khoan, d['so'], ten_vb),
                   'noi_dung': f'{tieu}\n{noi_dung}'.strip()})

    def chia_nhom(d, khoan, dan, muc):
        """muc: [(nhãn điểm | None, chữ)]. Gom <= TOI_DA, mỗi nhóm lặp lại câu dẫn dan (có mức phạt).
        Một dòng quá dài thì cắt theo câu."""
        if len(dan) > TOI_DA // 2:                   # câu dẫn quá dài (khoản không có điểm): cắt như nội dung thường
            muc, dan = [(None, dan)] + list(muc), ''
        tach = []
        for n, c in muc:
            if len(c) <= TOI_DA:
                tach.append((n, c))
                continue
            cau, cur = re.split(r'(?<=[.;])\s+', c), ''
            for s in cau:
                if cur and len(cur) + len(s) + 1 > TOI_DA - len(dan):
                    tach.append((n, cur)); n, cur = None, ''
                cur = f'{cur} {s}'.strip()
            if cur:
                tach.append((n, cur))
        if len(dan) + sum(len(c) + 1 for _, c in tach) <= TOI_DA:
            them(d, khoan, None, '\n'.join(([dan] if dan else []) + [c for _, c in tach]), [n for n, _ in tach if n])
            return
        nhom, dai, so = [], len(dan), 0
        for n, c in tach:
            if nhom and dai + len(c) + 1 > TOI_DA:
                so += 1
                them(d, khoan, so, '\n'.join(([dan] if dan else []) + [x for _, x in nhom]), [x for x, _ in nhom if x])
                nhom, dai = [], len(dan)
            nhom.append((n, c))
            dai += len(c) + 1
        if nhom:
            so += 1
            them(d, khoan, so, '\n'.join(([dan] if dan else []) + [x for _, x in nhom]), [x for x, _ in nhom if x])

    for d in dieu_ds:
        if ma in BLHS and not (d['so'].isdigit() and int(d['so']) in DIEU_GIAO_THONG_BLHS) and meta['vai_tro'] == 'goc':
            continue
        toan = '\n'.join(d['mo_dau'] + [x for k in d['khoan'] for x in [k['dan']] + [c for _, c in k.get('dong', [])]])
        if len(toan) <= DIEU_NGAN:
            them(d, None, None, toan, [n for k in d['khoan'] for n, _ in k['diem']])
            continue
        if d['mo_dau']:
            chia_nhom(d, None, '', [(None, c) for c in d['mo_dau']])
        for k in d['khoan']:
            # giữ thứ tự gốc: gạch đầu dòng con nằm dưới đúng điểm của nó (Điều 6 Luật XLVPHC từng bị dồn xuống cuối khoản)
            chia_nhom(d, k['so'], k['dan'], k.get('dong') or [(n, c) for n, c in k['diem']] + [(None, c) for c in k['them']])
    return ra


# ── Văn bản sửa đổi: nó đụng tới Điều / khoản / điểm nào của văn bản gốc nào ──
R_THAO_TAC = re.compile(r'(sửa đổi|bổ sung|bãi bỏ|thay thế|thay cụm từ|thay từ|bỏ cụm từ|bỏ từ|đính chính)', re.I)
R_DIEU_REF = re.compile(r'Điều\s+(\d+[a-zđ]?)\b')
R_KHOAN_REF = re.compile(r'khoản\s+(\d+[a-zđ]?)\b', re.I)
R_DIEM_REF = re.compile(r'điểm\s+([a-zđ](?:\d)?)\b', re.I)


def tham_chieu(chu):
    """(điều, khoản, điểm) đầu tiên nhắc trong câu dẫn của một thao tác sửa đổi (phần trước 'như sau' / dấu ':')."""
    dau = re.split(r'như sau|:\s*$|:\s*["“]', chu, maxsplit=1)[0]
    d = R_DIEU_REF.findall(dau)
    k = R_KHOAN_REF.findall(dau)
    p = R_DIEM_REF.findall(dau)
    return (d[-1] if d else None, k[0] if k else None, p[0] if p else None)


def dich_cua_sua_doi(dieu_ds, meta, ten_goc):
    """
    [(ma_goc, điều, khoản, điểm, thao tác, trích dẫn của chỗ sửa)] cho một văn bản sửa đổi.
    ten_goc: {mã văn bản gốc: [các cách gọi: số hiệu, tên]} — văn bản sửa nhiều văn bản (vd Luật 118/2025 sửa 10 luật)
    thì tên văn bản gốc nằm ở tiêu đề Điều.
    """
    ten_vb = ten_trich(meta)
    ra = []
    mac_dinh = meta.get('sua_cho') or []
    for d in dieu_ds:
        tieu = f'{d["ten"]} {" ".join(d["mo_dau"][:1])}'
        goc = [ma for ma, ten in ten_goc.items() if ma in mac_dinh and any(t.lower() in tieu.lower() for t in ten)]
        if not goc:
            if len(mac_dinh) != 1:
                continue                                  # không rõ sửa văn bản nào: không đoán
            goc = mac_dinh
        dieu0, khoan0, diem0 = tham_chieu(d['ten']) if R_THAO_TAC.search(d['ten']) else (None, None, None)
        nguon = d['khoan'] or [{'so': None, 'dan': ' '.join(d['mo_dau'][:1]), 'diem': [], 'them': []}]
        for k in nguon:
            dan = k['dan']
            if not R_THAO_TAC.search(dan) and not R_THAO_TAC.search(d['ten']):
                continue
            di, kh, dm = tham_chieu(re.sub(r'^\d+[a-zđ]?\.\s*', '', dan))
            dieu = di or dieu0
            if dieu is None:
                continue
            khoan = kh if di else (kh or khoan0)
            diem = dm if (di or kh) else (dm or diem0)
            tt = (R_THAO_TAC.search(dan) or R_THAO_TAC.search(d['ten'])).group(1).lower()
            for ma in goc:
                ra.append((ma, dieu, khoan, diem, tt, trich(None, k['so'], d['so'], ten_vb)))
    return ra


# ── QCVN 41:2024 (PDF Công báo, kèm Thông tư 51/2024): phần chính theo Điều, phụ lục mỗi biển / vạch một đoạn ──
R_DAU_TRANG = re.compile(r'^\s*(\d+\s+)?CÔNG BÁO( TP\.HCM)?/Số [\d +]+/Ngày [\d-]+(\s+\d+)?\s*$')
# Lớp chữ PDF Công báo TP.HCM mất dấu ở vài chữ cố định (font): chỉ sửa đúng các chữ đã thấy, không đoán chữ khác.
SUA_CHU_PDF = [(r'\bĐiêu\b', 'Điều'), (r'\bđiêu\b', 'điều'), (r'\bgăn\b', 'gắn'), (r'\bvê\b', 'về'), (r'\bmăc\b', 'mắc'),
               (r'\bsăp\b', 'sắp')]
R_MO_DONG = re.compile(r'^(Chương\s+[IVXLC]+\b|Điều\s+\d+[a-zđ]?\.|\d+[a-zđ]?\.\s|[a-zđ]\)\s|-\s|Phụ lục\s+[IVXLC\d]+\b)')


def dong_pdf_quy_dinh(tep_txt, sau):
    """
    Dòng logic của phần QUY ĐỊNH kèm theo một quyết định (PDF Công báo, pdftotext -layout), bắt đầu sau dòng chứa `sau`.
    Dòng mới khi gặp dấu cấu trúc (Chương, Điều, khoản "1.", điểm "a)", gạch đầu dòng); còn lại nối vào dòng trước —
    dòng trống trong PDF này có cả GIỮA đoạn, không dùng để tách.
    """
    ra, bat_dau = [], False
    for dong in open(tep_txt, encoding='utf-8'):
        dong = dong.rstrip('\n\f')
        if not bat_dau:
            bat_dau = sau in dong
            continue
        if R_DAU_TRANG.match(dong) or re.fullmatch(r'\s*\d{1,3}\s*', dong) or not dong.strip():
            continue
        chu = dong.strip()
        for a, b in SUA_CHU_PDF:
            chu = re.sub(a, b, chu)
        if ra and not R_MO_DONG.match(chu):
            ra[-1] = f'{ra[-1]} {chu}'
        else:
            ra.append(chu)
    return [(None, chuan(c)) for c in ra if not c.startswith('(') or ra.index(c) > 0]
R_HINH = re.compile(r'^\s*Hình\s+[A-Z]?\.?\d')
R_PHU_LUC = re.compile(r'^\s{10,}Phụ lục ([A-Z])\s*$')
# "B.2 Biển số P.102 …" ở các phụ lục biển báo; phụ lục G viết "G1. Vạch dọc đường", "G1.1. Nhóm …", "G.2. Vạch ngang đường"
R_MUC_PL = re.compile(r'^\s*([A-Z])\.?(\d+[a-z]?(?:\.\d+)*)\.?\s+(\S.*)$')     # có cả "E.23a", "E.23b"
R_VACH = re.compile(r'^\s*(?:[a-zđ]\.\s+)?Vạch\s+(\d+\.\d+[a-z]?)\s*:\s*(.*)$')     # "a. Vạch 1.1: …", "Vạch 7.1: …"
R_DIEU_PDF = re.compile(r'^\s*Điều\s+(\d+)\.\s+(.+)$')


def la_tieu_de(dong):
    return bool(R_DIEU_PDF.match(dong) or R_VACH.match(dong) or R_PHU_LUC.match(dong)
                or re.match(r'^\s*[A-Z]\.?\d+[a-z]?(?:\.\d+)*\.?\s+(Biển|Vạch|Nhóm|Đèn|Cột|Cọc|Mốc|Gương|Dải|Chữ|Kích|Tiêu)', dong))


def doan_van_pdf(tep_txt):
    """Đoạn văn (nối các dòng của pdftotext -layout; dòng trống tách đoạn), bỏ đầu trang, số trang, chú thích hình.
    Dòng tiêu đề (Điều, mục phụ lục, vạch) luôn mở đoạn mới — "Điều 22" từng dính liền sau "Điều 21" không có dòng trống."""
    doan, cur = [], []
    for dong in open(tep_txt, encoding='utf-8'):
        dong = dong.rstrip('\n\f')
        if R_DAU_TRANG.match(dong) or re.fullmatch(r'\s*\d{1,3}\s*', dong) or R_HINH.match(dong):
            continue
        # nhãn trong hình minh họa: font hỏng ("§Đ¬nơvnÞ: vcmị: cm"), kích thước rời ("L1 L2", "15"), chữ "Minh họa:"
        if re.search(r'[§¬Þ]', dong) or dong.strip() == 'Minh họa:' or re.fullmatch(r'(\s*(L\d+|[\d,.]+|[a-z]))+\s*', dong):
            continue
        if not dong.strip():
            if cur:
                doan.append(cur)
            cur = []
            continue
        if cur and la_tieu_de(dong):
            doan.append(cur)
            cur = []
        cur.append(dong)
    if cur:
        doan.append(cur)
    return doan


def doan_qcvn41(cac_txt, meta):
    """Các đoạn của QCVN 41 từ các tệp .txt (theo thứ tự các số Công báo)."""
    khoi = [k for t in cac_txt for k in doan_van_pdf(t)]
    # bỏ phần bìa + mục lục: bắt đầu ở "Điều 1. Phạm vi điều chỉnh" cuối cùng trước phần quy định chung (lần đầu là của thông tư)
    vt = [i for i, k in enumerate(khoi) if R_DIEU_PDF.match(k[0]) and 'Phạm vi điều chỉnh' in k[0]]
    khoi = khoi[vt[-1]:] if vt else khoi
    ten = 'Quy chuẩn kỹ thuật quốc gia QCVN 41:2024/BGTVT về báo hiệu đường bộ'
    ra, cur, phu_luc = [], None, None

    def xong():
        if cur and cur['dong']:
            ra.append(cur)

    for k in khoi:
        dau = k[0]
        m = R_PHU_LUC.match(dau)
        if m:
            xong(); phu_luc, cur = m.group(1), None
            continue
        if phu_luc is None:
            m = R_DIEU_PDF.match(dau)
            if m:
                xong()
                cur = {'dieu': m.group(1), 'ten_dieu': chuan(m.group(2)), 'khoan': None,
                       'dong': [chuan(' '.join(k[1:]))] if len(k) > 1 else [],      # nội dung dính cùng khối tiêu đề
                       'trich_dan': f'Điều {m.group(1)} QCVN 41:2024/BGTVT'}
                continue
        else:
            # tiêu đề có khi dính cùng khối với nội dung (B.5, C.6…): dòng đầu là tiêu đề, phần còn lại là nội dung —
            # từng lấy cả khối làm tiêu đề, nội dung rỗng nên mục bị bỏ (thiếu ~40 biển, 29/11)
            sau = [chuan(' '.join(k[1:]))] if len(k) > 1 else []
            m = R_VACH.match(dau) if phu_luc == 'G' else None
            if m:
                xong()
                cur = {'dieu': f'G.vach.{m.group(1)}', 'ten_dieu': chuan(dau), 'khoan': None, 'dong': sau,
                       'trich_dan': f'Vạch {m.group(1)} Phụ lục G QCVN 41:2024/BGTVT'}
                continue
            m = R_MUC_PL.match(dau)
            if m and m.group(1) == phu_luc and la_tieu_de(dau):
                xong()
                cur = {'dieu': f'{phu_luc}.{m.group(2)}', 'ten_dieu': chuan(dau), 'khoan': None, 'dong': sau,
                       'trich_dan': f'Mục {phu_luc}.{m.group(2)} Phụ lục {phu_luc} QCVN 41:2024/BGTVT'}
                continue
        if cur is not None:
            cur['dong'].append(chuan(' '.join(k)))
    xong()
    doan = []
    for x in ra:
        tieu = (f'Điều {x["dieu"]}. {x["ten_dieu"]}' if '.' not in x['dieu'] else x['ten_dieu'])
        nhom, dai, so = [], 0, 0
        for c in x['dong'] + [None]:
            if c is None or (nhom and dai + len(c) > TOI_DA):
                if nhom:
                    so += 1
                    doan.append({'ma_vb': 'QCVN41_2024', 'dieu': x['dieu'], 'ten_dieu': x['ten_dieu'], 'khoan': None,
                                 'phan_so': so, 'diem': [], 'phan': None,
                                 'chuong': f'Phụ lục {x["dieu"][0]}' if '.' in x['dieu'] else None, 'muc': None,
                                 'trich_dan': x['trich_dan'], 'noi_dung': tieu + '\n' + '\n'.join(nhom)})
                nhom, dai = [], 0
                if c is None:
                    break
            nhom.append(c)
            dai += len(c) + 1
    for x in doan:
        if sum(1 for y in doan if y['trich_dan'] == x['trich_dan']) == 1:
            x['phan_so'] = None
    return doan, ten


R_VI_TRI_SUA = re.compile(r'^(?:Điểm (\S+) )?(?:[Kk]hoản (\S+) )?Điều (\S+) ')


def meta_cua(v, doc):
    loai = (doc.get('docType') or {}).get('name') or ''
    tieu_de = doc.get('title') or v['ten']
    chu = [c for c in tieu_de if c.isalpha()]
    if chu and sum(c.isupper() for c in chu) / len(chu) > 0.6:
        # vbpl để tiêu đề IN HOA kèm "Luật số:" (Luật 118/2025) -> trích dẫn xấu; lấy tên trong danh mục (29/11)
        tieu_de = f'{v["ten"]} số {doc.get("docNum") or v["so_hieu"]}'
    tieu_de = re.sub(r'\s+', ' ', tieu_de).strip()
    ten = re.sub(r'\s*(số\s+)?' + re.escape(doc.get('docNum') or '') + r'\s*', ' ', tieu_de).strip()
    ten = re.sub(r'^' + re.escape(loai) + r'\s*', '', ten).strip()
    return {'ma_vb': v['ma'], 'so_hieu': doc.get('docNum') or v['so_hieu'], 'loai': loai, 'ten_ngan': ten,
            'ten_day_du': tieu_de, 'tang': v['tang'], 'vai_tro': v['vai_tro'],
            'sua_cho': v.get('sua_cho') or ([v['hop_nhat_cho']] if v.get('hop_nhat_cho') else []),
            'co_quan': doc.get('agencyName'), 'ngay_ban_hanh': (doc.get('issueDate') or '')[:10] or None,
            'hieu_luc_tu': (doc.get('effFrom') or '')[:10] or None, 'het_hieu_luc': (doc.get('effTo') or '')[:10] or None,
            'tinh_trang': (doc.get('effStatus') or {}).get('name'), 'la_hop_nhat': bool(doc.get('isConsolidatedDocument'))}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    dm = json.load(open(DANH_MUC, encoding='utf-8'))
    dia_chi = json.load(open(os.path.join(LUAT, 'dia_chi.json'), encoding='utf-8'))
    van_ban = [v for v in dm['van_ban'] if 'bo' not in v]
    metas, cay_vb, doan = {}, {}, []
    for v in van_ban:
        doc = json.load(open(os.path.join(LUAT, 'tho', f'{v["ma"]}.json'), encoding='utf-8'))
        meta = meta_cua(v, doc)
        meta['url'] = dia_chi.get(v['ma'])
        metas[v['ma']] = meta
        cay_vb[v['ma']] = cay(cac_dong(doc['documentContent']['content']))
        for x in doan_cua_van_ban(v['ma'], meta, cay_vb[v['ma']]):
            doan.append({**{k: meta[k] for k in ('so_hieu', 'tang', 'vai_tro', 'loai', 'ten_day_du', 'co_quan',
                                                  'ngay_ban_hanh', 'hieu_luc_tu', 'tinh_trang', 'url')}, **x})
        if v.get('cong_bao') and v['ma'] == 'TT51_2024_BGTVT':
            thu = os.path.join(LUAT, 'cong_bao', v['ma'])
            tai = json.load(open(os.path.join(thu, '_tai.json'), encoding='utf-8'))
            cac_txt = []
            for t in tai['tep']:
                pdf = os.path.join(thu, t['tep'])
                txt = pdf[:-4] + '.txt'
                if not os.path.exists(txt):
                    subprocess.run(['pdftotext', '-enc', 'UTF-8', '-layout', pdf, txt], check=True)
                cac_txt.append(txt)
            qd, ten_qc = doan_qcvn41(cac_txt, meta)
            for x in qd:
                doan.append({**{k: meta[k] for k in ('tang', 'co_quan', 'ngay_ban_hanh', 'hieu_luc_tu', 'tinh_trang')},
                             'so_hieu': 'QCVN 41:2024/BGTVT', 'vai_tro': 'goc', 'loai': 'Quy chuẩn kỹ thuật quốc gia',
                             'ten_day_du': ten_qc, 'url': v['cong_bao'], **x})
            cay_vb['QCVN41_2024'] = [{'so': d} for d in {x['dieu'] for x in qd}]
        if v.get('pdf') and v['ma'] == 'QD55_2026_HCM':
            # Quy định kèm theo QĐ 55/2026 (PDF Công báo TP.HCM): trang vbpl chỉ có 3 điều của phần quyết định
            thu = os.path.join(LUAT, 'cong_bao', v['ma'])
            tai = json.load(open(os.path.join(thu, '_tai.json'), encoding='utf-8'))
            pdf = os.path.join(thu, tai['tep'][0]['tep'])
            txt = pdf[:-4] + '.txt'
            if not os.path.exists(txt):
                subprocess.run(['pdftotext', '-enc', 'UTF-8', '-layout', pdf, txt], check=True)
            ma_qd = 'QD55_2026_HCM_QD'
            meta_qd = {**meta, 'loai': 'Quy định ban hành kèm theo Quyết định', 'ten_ngan': '', 'vai_tro': 'goc'}
            cay_vb[ma_qd] = cay(dong_pdf_quy_dinh(txt, 'Ban hành kèm theo Quyết định'))
            for x in doan_cua_van_ban(ma_qd, meta_qd, cay_vb[ma_qd]):
                doan.append({**{k: meta[k] for k in ('so_hieu', 'tang', 'co_quan', 'ngay_ban_hanh', 'hieu_luc_tu', 'tinh_trang')},
                             'vai_tro': 'goc', 'loai': meta_qd['loai'],
                             'ten_day_du': 'Quy định về sử dụng xe mô tô, xe gắn máy, xe thô sơ để kinh doanh vận chuyển hành '
                                           'khách, hàng hóa trên địa bàn Thành phố Hồ Chí Minh (kèm Quyết định 55/2026/QĐ-UBND)',
                             'url': v['pdf'][0], **x})

    # nhãn "bị sửa bởi": văn bản sửa đổi -> đoạn gốc (theo điều, khoản; không có khoản = cả điều)
    ten_goc = {ma: [m['so_hieu'], m['ten_ngan']] + ([m['ten_ngan'].split(' ', 1)[1]] if ' ' in m['ten_ngan'] else [])
               for ma, m in metas.items()}
    sua = []
    for ma, meta in metas.items():
        if meta['vai_tro'] == 'sua_doi':
            for x in dich_cua_sua_doi(cay_vb[ma], meta, ten_goc):
                if x[0] in BLHS and not (x[1].isdigit() and int(x[1]) in DIEU_GIAO_THONG_BLHS):
                    continue
                sua.append({'ma_sua': ma, 'ma_goc': x[0], 'dieu': x[1], 'khoan': x[2], 'diem': x[3], 'thao_tac': x[4],
                            'trich_sua': x[5], 'hieu_luc_sua': meta['hieu_luc_tu']})
    for x in doan:
        x['bi_sua_boi'] = sorted({f'{s["trich_sua"]} (hiệu lực {s["hieu_luc_sua"]})' for s in sua
                                  if s['ma_goc'] == x['ma_vb'] and s['dieu'] == x['dieu']
                                  and (s['khoan'] is None or x['khoan'] is None or s['khoan'] == x['khoan'])})
    # bỏ khoản sửa đổi BLHS không nhắm tội giao thông
    giu_blhs_sua = {s['trich_sua'] for s in sua if s['ma_sua'] in BLHS}
    doan = [x for x in doan if not (x['ma_vb'] in BLHS and x['vai_tro'] == 'sua_doi' and x['trich_dan'] not in giu_blhs_sua)]
    for i, x in enumerate(doan):
        x['so_ky_tu'] = len(x['noi_dung'])
        x['ma_doan'] = hashlib.sha1(f'{x["ma_vb"]}|{x["dieu"]}|{x["khoan"]}|{x["phan_so"]}|{i}'.encode()).hexdigest()[:12]

    # nối mỗi thao tác sửa với đoạn văn bản sửa đổi chứa nó, và mỗi đoạn gốc với các đoạn sửa nó (doan_sua): khi trả lời,
    # trợ lý đưa kèm đoạn sửa để dùng bản đã sửa thay vì nguyên văn gốc. Điều ngắn giữ nguyên một đoạn (khoản rỗng).
    theo_vt = {}
    for x in doan:
        theo_vt.setdefault((x['ma_vb'], x['dieu']), []).append(x)
    for s in sua:
        m = R_VI_TRI_SUA.match(s['trich_sua'])
        ds = theo_vt.get((s['ma_sua'], m.group(3)), []) if m else []
        hop = [x['ma_doan'] for x in ds if x['trich_dan'] == s['trich_sua']]
        if not hop and m:
            hop = [x['ma_doan'] for x in ds if x['khoan'] is None or x['khoan'] == m.group(2)]
        s['ma_doan_sua'] = hop
    for x in doan:
        x['doan_sua'] = sorted({d for s in sua if s['ma_goc'] == x['ma_vb'] and s['dieu'] == x['dieu']
                                and (s['khoan'] is None or x['khoan'] is None or s['khoan'] == x['khoan'])
                                for d in s['ma_doan_sua']} - {x['ma_doan']})

    df = pd.DataFrame(doan)
    df['diem'] = df['diem'].map(lambda v: list(v))
    df.to_parquet(os.path.join(LUAT, 'doan.parquet'), index=False)
    pd.DataFrame(sua).to_parquet(os.path.join(LUAT, 'sua_doi.parquet'), index=False)
    with open(os.path.join(LUAT, 'doan_mau.jsonl'), 'w', encoding='utf-8') as f:
        for x in df.sample(min(40, len(df)), random_state=1).to_dict('records'):
            f.write(json.dumps(x, ensure_ascii=False, default=str) + '\n')
    tk = {'so_doan': len(df), 'so_van_ban': int(df['ma_vb'].nunique()),
          'theo_tang': df.groupby('tang').size().to_dict(), 'ky_tu_trung_vi': int(df['so_ky_tu'].median()),
          'ky_tu_lon_nhat': int(df['so_ky_tu'].max()), 'doan_bi_sua': int((df['bi_sua_boi'].map(len) > 0).sum()),
          'so_thao_tac_sua': len(sua),
          'thao_tac_sua_khong_noi_duoc': sum(not s['ma_doan_sua'] for s in sua),
          'doan_co_doan_sua': int((df['doan_sua'].map(len) > 0).sum()),
          'dieu_theo_van_ban': {ma: len({d['so'] for d in cay_vb[ma]}) for ma in cay_vb}}
    json.dump(tk, open(os.path.join(LUAT, '_thong_ke.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=int)
    print(json.dumps({k: v for k, v in tk.items() if k != 'dieu_theo_van_ban'}, ensure_ascii=False, default=int))
    print('dieu:', tk['dieu_theo_van_ban'])


if __name__ == '__main__':
    main()

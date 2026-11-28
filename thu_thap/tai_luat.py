"""
Tải văn bản pháp luật CHÍNH THỨC cho trợ lý luật giao thông (RAG, QĐ-030, QĐ-049) từ CSDL quốc gia về pháp luật vbpl.vn.

Vì sao vbpl.vn: nguồn nhà nước, toàn văn đã đánh dấu cấu trúc (lớp prov-chapter / prov-article / prov-content) và kèm
siêu dữ liệu (số hiệu, ngày ban hành, ngày hiệu lực, tình trạng hiệu lực, văn bản hợp nhất, phụ lục). Không lấy bài
bình luận của trang tư vấn luật (có bản quyền, hay cũ).

Lịch sự với máy chủ: robots.txt của vbpl.vn cấm /api/ và /Pages/ — chỉ tải sitemap và TRANG văn bản (/van-ban/chi-tiet/...),
đúng như trình duyệt; tuần tự, nghỉ NGHI_S giây giữa hai lần gọi; tệp đã có thì không tải lại (trừ --lam-moi).

    python tai_luat.py sitemap                 tải sitemap (~20 tệp, ~4 MB / tệp) vào du_lieu/luat/sitemap/
    python tai_luat.py tim 168-2024-nd-cp ...   tìm địa chỉ văn bản trong sitemap đã tải (khớp mọi từ, không phân biệt hoa thường)
    python tai_luat.py tai                     tải mọi văn bản trong danh_muc_luat.json -> du_lieu/luat/tho/<ma>.json
    python tai_luat.py cong_bao                văn bản chỉ có PDF (vd QCVN 41) từ Công báo -> du_lieu/luat/cong_bao/<ma>/

Ra (không lên git, dữ liệu tải về coi là chưa tin cậy): du_lieu/luat/tho/<ma>.html (trang gốc), <ma>.json (initialDoc:
siêu dữ liệu + toàn văn HTML), _tai.json (giờ tải, sha256, địa chỉ).
"""
import datetime as dt
import hashlib
import json
import os
import re
import sys
import time
import xml.etree.ElementTree as ET

import requests

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
RA = os.path.join(GOC, 'du_lieu', 'luat')
SITEMAP = os.path.join(RA, 'sitemap')
THO = os.path.join(RA, 'tho')
DANH_MUC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'danh_muc_luat.json')
GOC_WEB = 'https://vbpl.vn'
NGHI_S = 1.5
HEADERS = {'User-Agent': 'Mozilla/5.0 (do an sinh vien; tai van ban phap luat cong khai, tuan tu, cham)'}
NS = {'s': 'http://www.sitemaps.org/schemas/sitemap/0.9'}


def lay(url, phien):
    for lan in range(3):
        try:
            r = phien.get(url, headers=HEADERS, timeout=90)
            if r.status_code == 200:
                return r
            print(f'  {r.status_code} {url}', flush=True)
        except requests.RequestException as e:
            print(f'  loi {e.__class__.__name__} {url}', flush=True)
        time.sleep(5 * (lan + 1))
    raise RuntimeError(f'khong tai duoc {url}')


def tai_sitemap(lam_moi=False):
    os.makedirs(SITEMAP, exist_ok=True)
    phien = requests.Session()
    chi_muc = lay(f'{GOC_WEB}/sitemap.xml', phien).content
    open(os.path.join(SITEMAP, 'sitemap.xml'), 'wb').write(chi_muc)
    ds = [e.text for e in ET.fromstring(chi_muc).findall('s:sitemap/s:loc', NS)]
    print(f'{len(ds)} sitemap con', flush=True)
    for u in ds:
        tep = os.path.join(SITEMAP, os.path.basename(u))
        if os.path.exists(tep) and not lam_moi:
            continue
        time.sleep(NGHI_S)
        b = lay(u, phien).content
        open(tep, 'wb').write(b)
        print(f'  {os.path.basename(u)}: {len(b) / 1e6:.1f} MB', flush=True)


def cac_dia_chi():
    for tep in sorted(os.listdir(SITEMAP), key=lambda t: (len(t), t)):
        if tep == 'sitemap.xml' or not tep.endswith('.xml'):
            continue
        for e in ET.parse(os.path.join(SITEMAP, tep)).getroot().findall('s:url/s:loc', NS):
            yield tep, e.text


def tim(tu):
    tu = [t.lower() for t in tu]
    for tep, u in cac_dia_chi():
        s = u.lower()
        if all(t in s for t in tu):
            print(f'{tep}\t{u}')


def initial_doc(trang):
    """Ghép các mảnh RSC (self.__next_f.push) rồi lấy object initialDoc; nội dung "$xx" trỏ tới mảnh HTML riêng."""
    manh = re.findall(r'self\.__next_f\.push\(\[1,"(.*?)"\]\)</script>', trang, flags=re.S)
    s = ''.join(json.loads('"' + m + '"') for m in manh)
    i = s.find('"initialDoc":')
    if i < 0:
        raise ValueError('khong thay initialDoc')
    doc, _ = json.JSONDecoder().raw_decode(s, i + len('"initialDoc":'))
    nd = (doc.get('documentContent') or {}).get('content')
    if isinstance(nd, str) and nd.startswith('$'):
        # dòng RSC dạng "<id>:T<độ dài hex>,<nội dung>". Dòng T không có dấu xuống dòng ở cuối (độ dài quyết định chỗ hết),
        # nên dòng kế có thể dính ngay sau (ND238_2026: '...Việt Nam"}2c:Tf61d,') -> chỉ đòi ký tự trước không phải chữ / số.
        m = re.search(r'(?<![0-9A-Za-z])' + re.escape(nd[1:]) + r':T([0-9a-f]+),', s)
        if not m:
            raise ValueError(f'khong thay manh noi dung {nd}')
        bd = m.end()
        # độ dài tính theo byte UTF-8
        b = s[bd:].encode('utf-8')[:int(m.group(1), 16)]
        doc['documentContent']['content'] = b.decode('utf-8', errors='strict')
    return doc


def giai_dia_chi(dm):
    """Mỗi văn bản: địa chỉ trang trong sitemap chứa MỌI chuỗi 'tim'. Không đúng một địa chỉ thì dừng (tránh tải nhầm)."""
    dung = [v for v in dm['van_ban'] if 'bo' not in v]          # 'bo': đã bỏ, có ghi lý do trong danh mục
    khop = {v['ma']: [] for v in dung}
    tim_ = {v['ma']: [t.lower() for t in v['tim']] for v in dung}
    for _, u in cac_dia_chi():
        s = u.lower()
        for ma, tu in tim_.items():
            if all(t in s for t in tu):
                khop[ma].append(u)
    sai = {ma: ds for ma, ds in khop.items() if len(set(ds)) != 1}
    if sai:
        for ma, ds in sai.items():
            print(f'{ma}: {len(set(ds))} dia chi khop', *sorted(set(ds))[:5], sep='\n   ')
        raise SystemExit('sua chuoi "tim" trong danh_muc_luat.json cho khop dung 1 dia chi')
    return {ma: ds[0] for ma, ds in khop.items()}


def tai_van_ban(lam_moi=False):
    dm = json.load(open(DANH_MUC, encoding='utf-8'))
    dia_chi = giai_dia_chi(dm)
    os.makedirs(THO, exist_ok=True)
    json.dump(dia_chi, open(os.path.join(RA, 'dia_chi.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    tep_nk = os.path.join(THO, '_tai.json')
    nk = json.load(open(tep_nk, encoding='utf-8')) if os.path.exists(tep_nk) else {}
    phien = requests.Session()
    for v in dm['van_ban']:
        if 'bo' in v:
            continue
        ma, url = v['ma'], dia_chi[v['ma']]
        tep_json = os.path.join(THO, f'{ma}.json')
        if os.path.exists(tep_json) and not lam_moi:
            continue
        time.sleep(NGHI_S)
        r = lay(url, phien)
        open(os.path.join(THO, f'{ma}.html'), 'wb').write(r.content)
        doc = initial_doc(r.text)
        json.dump(doc, open(tep_json, 'w', encoding='utf-8'), ensure_ascii=False)
        nd = (doc.get('documentContent') or {}).get('content') or ''
        nk[ma] = {'url': url, 'luc': dt.datetime.now().isoformat(timespec='seconds'),
                  'sha256_trang': hashlib.sha256(r.content).hexdigest(),
                  'sha256_noi_dung': hashlib.sha256(nd.encode('utf-8')).hexdigest(), 'ky_tu_noi_dung': len(nd)}
        json.dump(nk, open(tep_nk, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(f'{ma}: {doc.get("docNum")} | {(doc.get("effStatus") or {}).get("name")} | hieu luc {doc.get("effFrom")} '
              f'| hop nhat {doc.get("isConsolidatedDocument")} | {len(nd):,} ky tu', flush=True)


def tai_cong_bao(lam_moi=False):
    """
    Văn bản mà vbpl.vn chỉ có PDF đính kèm (tải qua API bị robots cấm), ví dụ QCVN 41:2024 kèm Thông tư 51/2024: lấy bản
    PDF của CÔNG BÁO (congbao.chinhphu.vn, robots cho phép). Mục danh mục có "cong_bao": địa chỉ trang văn bản trên Công báo;
    các tệp PDF lấy theo thuộc tính data-href trên trang đó. Ra du_lieu/luat/cong_bao/<ma>/.
    """
    dm = json.load(open(DANH_MUC, encoding='utf-8'))
    phien = requests.Session()
    for v in dm['van_ban']:
        if 'bo' in v or not (v.get('cong_bao') or v.get('pdf')):
            continue
        thu_muc = os.path.join(RA, 'cong_bao', v['ma'])
        os.makedirs(thu_muc, exist_ok=True)
        if v.get('pdf'):
            # địa chỉ tải thẳng (vd Công báo TP.HCM: trang văn bản chỉ có nút "tải về", không có chữ)
            ds = v['pdf']
        else:
            trang = lay(v['cong_bao'], phien).text
            ds = sorted(set(re.findall(r'data-href="(https://congbaocdn\.chinhphu\.vn/[^"]+\.pdf)"', trang)))
        nk = []
        for k, u in enumerate(ds):
            ten = os.path.basename(u.split('?')[0])
            tep = os.path.join(thu_muc, ten if ten.lower().endswith('.pdf') else f'{v["ma"]}_{k + 1}.pdf')
            if not os.path.exists(tep) or lam_moi:
                time.sleep(NGHI_S)
                open(tep, 'wb').write(lay(u, phien).content)
            b = open(tep, 'rb').read()
            nk.append({'url': u, 'tep': os.path.basename(tep), 'byte': len(b), 'sha256': hashlib.sha256(b).hexdigest()})
            print(f'{v["ma"]}: {os.path.basename(tep)} {len(b) / 1e6:.1f} MB', flush=True)
        json.dump({'trang': v.get('cong_bao') or v['pdf'][0], 'luc': dt.datetime.now().isoformat(timespec='seconds'), 'tep': nk},
                  open(os.path.join(thu_muc, '_tai.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    lenh = sys.argv[1] if len(sys.argv) > 1 else ''
    if lenh == 'sitemap':
        tai_sitemap('--lam-moi' in sys.argv)
    elif lenh == 'tim':
        tim([a for a in sys.argv[2:] if not a.startswith('--')])
    elif lenh == 'tai':
        tai_van_ban('--lam-moi' in sys.argv)
    elif lenh == 'cong_bao':
        tai_cong_bao('--lam-moi' in sys.argv)
    else:
        print(__doc__)

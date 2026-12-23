"""
Vẽ các hình trong README: banner, ảnh app, biểu đồ sai số và sơ đồ hệ thống (nền sáng + nền tối).

    python tai_lieu/ve_hinh_readme.py            # vẽ hết
    python tai_lieu/ve_hinh_readme.py bieu_do    # chỉ một loại: banner | app | bieu_do | so_do

KHÔNG dùng số liệu TomTom (gói Evaluation không cho phát tán lại): banner chỉ có mạng đường OpenStreetMap và tuyến tính theo
chiều dài / tốc độ mặc định; ảnh app là các màn không có bản đồ kẹt xe; biểu đồ là sai số tổng hợp tự đo (QĐ-080).
Chụp HTML bằng Edge hoặc Chrome chạy ngầm, hồ sơ tạm riêng, không đụng trình duyệt đang mở.
"""
import base64
import os
import subprocess
import sys
import tempfile

from PIL import Image

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
RA = os.path.join(GOC, 'tai_lieu', 'hinh')
FONT = os.path.join(GOC, 'he_thong', 'app', 'app', 'src', 'main', 'res', 'font')
TRINH_DUYET = [r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
               r'C:\Program Files\Google\Chrome\Application\chrome.exe']

# MAE (điểm % tốc độ so với lúc đường trống), tuần giữ kín 14 → 20/12/2026, QĐ-080
SAI_SO = [('15 phút', 6.307, 4.737, 24.9), ('30 phút', 6.309, 5.498, 12.8), ('60 phút', 6.319, 5.600, 11.4)]

DI_DEN = (10.7672, 106.6905), (10.7862, 106.7085)          # điểm đi / đến của tuyến vẽ trên banner

LOGO = '''<svg viewBox="0 0 40 40" class="logo"><rect width="40" height="40" rx="11" fill="{nen}"/>
<path d="M11,31c0,-7 6,-7 9,-11s1,-9 9,-9" stroke="#fff" stroke-width="4.2" stroke-linecap="round" fill="none"/>
<circle cx="29" cy="11" r="3.6" fill="#34C072" stroke="{nen}" stroke-width="1.6"/></svg>'''


def b64(tep):
    with open(tep, 'rb') as f:
        return base64.b64encode(f.read()).decode()


def khung(css, than):
    mat = ''.join(f"@font-face{{font-family:Lexend;font-weight:{w};src:url(data:font/ttf;base64,{b64(os.path.join(FONT, t))})}}"
                  for w, t in ((400, 'lexend_thuong.ttf'), (500, 'lexend_vua.ttf'), (700, 'lexend_dam.ttf')))
    return (f'<!doctype html><meta charset="utf-8"><style>{mat}*{{box-sizing:border-box;margin:0}}'
            f'body{{font-family:Lexend,sans-serif;-webkit-font-smoothing:antialiased}}{css}</style>{than}')


def chup(html, tep, rong, cao, phong=2.0):
    """Chụp HTML thành PNG nền trong suốt, cỡ (rong, cao) × phong."""
    may = next(p for p in TRINH_DUYET if os.path.exists(p))
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tam:
        trang = os.path.join(tam, 'trang.html')
        with open(trang, 'w', encoding='utf-8') as f:
            f.write(html)
        subprocess.run([may, '--headless=new', '--disable-gpu', '--hide-scrollbars', '--no-first-run', f'--user-data-dir={tam}\\ho_so',
                        '--default-background-color=00000000', f'--force-device-scale-factor={phong}',
                        f'--window-size={rong},{cao}', f'--screenshot={tep}', 'file:///' + trang.replace('\\', '/')],
                       check=True, capture_output=True, timeout=90)
    print(os.path.basename(tep), Image.open(tep).size, os.path.getsize(tep) // 1024, 'KB')


# ───────────────────────── Banner ─────────────────────────

def banner():
    sys.path.insert(0, os.path.join(GOC, 'dinh_tuyen'))
    from tim_duong import BanDo
    bd = BanDo.nap()
    w, h = 1600, 600
    kinh0, vi0, met_px = 106.6500, 10.7765, 4.6                 # mép trái, giữa khung; mét mỗi điểm ảnh
    kx = 111_320 * 0.98236 / met_px
    ky = 110_574 / met_px

    def xy(n):
        d = bd.G.nodes[n]
        return (d['x'] - kinh0) * kx, h / 2 - (d['y'] - vi0) * ky

    cap = {'trunk': 0, 'primary': 0, 'secondary': 1, 'tertiary': 2}
    duong, da = {0: [], 1: [], 2: [], 3: []}, set()
    for u, v, d in bd.G.edges(data=True):
        if (v, u) in da:
            continue
        da.add((u, v))
        (x1, y1), (x2, y2) = xy(u), xy(v)
        if max(x1, x2) < 0 or min(x1, x2) > w or max(y1, y2) < 0 or min(y1, y2) > h:
            continue
        loai = d['loai'] if isinstance(d['loai'], str) else d['loai'][0]
        duong[cap.get(loai.replace('_link', ''), 3)].append(f'M{x1:.1f} {y1:.1f}L{x2:.1f} {y2:.1f}')
    di, den = DI_DEN
    chinh, phu = bd.tim(di, den, 'tg'), bd.tim(di, den, 'dai')

    def tuyen(kq):
        return 'M' + 'L'.join('%.1f %.1f' % xy(n) for n in kq['nut'])
    (ax, ay), (bx, by) = xy(chinh['nut'][0]), xy(chinh['nut'][-1])
    net = ''.join(f'<path d="{"".join(duong[k])}" stroke="{m}" stroke-width="{r}" fill="none" stroke-linecap="round"/>'
                  for k, m, r in ((3, '#1C2A44', 0.9), (2, '#263857', 1.6), (1, '#304669', 2.4), (0, '#3B5480', 3.2)))
    svg = f'''<svg width="{w}" height="{h}" class="map">{net}</svg>'''
    lop_tuyen = f'''<svg width="{w}" height="{h}" class="map">
<path d="{tuyen(phu)}" class="t" stroke="#6B7FA6" stroke-width="5" stroke-dasharray="1 11"/>
<path d="{tuyen(chinh)}" class="t" stroke="#3E74FF" stroke-width="22" opacity=".22"/>
<path d="{tuyen(chinh)}" class="t" stroke="#5B8CFF" stroke-width="8"/>
<circle cx="{ax}" cy="{ay}" r="24" fill="#5B8CFF" opacity=".25"/><circle cx="{ax}" cy="{ay}" r="12" fill="#1846C8" stroke="#fff" stroke-width="4.5"/>
<circle cx="{bx}" cy="{by}" r="24" fill="#34C072" opacity=".28"/><circle cx="{bx}" cy="{by}" r="12" fill="#34C072" stroke="#fff" stroke-width="4.5"/></svg>'''
    css = f'''.b{{width:{w}px;height:{h}px;position:relative;overflow:hidden;background:#0B1220;border-radius:28px;color:#fff}}
.map{{position:absolute;inset:0}}.t{{fill:none;stroke-linecap:round;stroke-linejoin:round}}
.m{{position:absolute;inset:0;background:linear-gradient(90deg,#0B1220 0%,rgba(11,18,32,.96) 34%,rgba(11,18,32,.55) 50%,rgba(11,18,32,0) 66%)}}
.c{{position:absolute;left:84px;top:0;height:100%;display:flex;flex-direction:column;justify-content:center;width:760px}}
.logo{{width:92px;height:92px}}h1{{font-weight:700;font-size:112px;line-height:1.05;letter-spacing:-.02em;margin-top:22px}}
p{{font-size:29px;line-height:1.45;color:#C3CDE0;margin-top:14px;max-width:640px}}
.k{{display:flex;gap:12px;margin-top:34px}}.k span{{font-size:20px;font-weight:500;padding:11px 20px;border-radius:99px;background:#16233D;border:1px solid #2C3F63;color:#DCE5F5;white-space:nowrap}}
small{{position:absolute;right:26px;bottom:18px;font-size:15px;color:#8FA0BF;background:rgba(11,18,32,.75);padding:4px 10px;border-radius:8px}}'''
    than = f'''<div class="b">{svg}<div class="m"></div>{lop_tuyen}<div class="c">{LOGO.format(nen="#1D2D50")}<h1>Né Kẹt</h1>
<p>Dự báo kẹt xe và dẫn đường cho người giao hàng bằng xe máy ở TP. Hồ Chí Minh</p>
<div class="k"><span>Dự báo 15 · 30 · 60 phút</span><span>3 cách đi</span><span>Hỏi luật có căn cứ</span></div></div>
<small>Mạng đường © OpenStreetMap contributors</small></div>'''
    tep = os.path.join(RA, 'banner.png')
    chup(khung(css, than), tep, w, h, 1.5)
    im = Image.open(tep).convert('RGBA')
    im.quantize(200, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.NONE).save(tep, optimize=True)
    print('  sau khi nén', os.path.getsize(tep) // 1024, 'KB')


# ───────────────────────── Ảnh app ─────────────────────────

def app():
    man = [('man_tim.png', 'Tìm chỗ giao', 'Gõ không dấu vẫn ra, xếp theo khoảng cách'),
           ('man_tro_ly.png', 'Hỏi luật giao thông', 'Trả nguyên văn khoản luật và mức phạt'),
           ('man_can_cu.png', 'Xem căn cứ', 'Đủ điều, khoản, điểm và ngày hiệu lực')]
    w, h = 1600, 1070
    css = f'''.b{{width:{w}px;height:{h}px;border-radius:28px;background:#1B3C94;display:flex;justify-content:center;gap:76px;padding:64px 60px 0;color:#fff}}
.o{{width:404px;display:flex;flex-direction:column;align-items:center;text-align:center}}
.may{{width:404px;height:784px;border-radius:54px;padding:12px;background:#05080F;box-shadow:0 0 0 2px #4A66AE}}
.may img{{width:380px;height:760px;border-radius:43px;display:block}}
h2{{font-size:29px;font-weight:700;margin-top:36px}}p{{font-size:20px;line-height:1.45;color:#D3DDF3;margin-top:8px;max-width:350px;text-wrap:balance}}'''
    than = '<div class="b">' + ''.join(
        f'<div class="o"><div class="may"><img src="data:image/png;base64,{b64(os.path.join(RA, "goc", t))}"></div><h2>{a}</h2><p>{b}</p></div>'
        for t, a, b in man) + '</div>'
    tep = os.path.join(RA, 'app.png')
    chup(khung(css, than), tep, w, h, 1.25)
    Image.open(tep).convert('RGBA').quantize(256, method=Image.Quantize.FASTOCTREE).save(tep, optimize=True)
    print('  sau khi nén', os.path.getsize(tep) // 1024, 'KB')


# ───────────────────────── Biểu đồ sai số ─────────────────────────

def bieu_do():
    def so(x, k):
        return f'{x:.{k}f}'.replace('.', ',')
    w, h = 1000, 440
    for ten, chu, phu, luoi, moc, mh in (('sang', '#14213D', '#5B6478', '#E3E7EE', '#A9B2C1', '#1846C8'),
                                         ('toi', '#E6EDF3', '#9AA7BD', '#262F3D', '#5E6B80', '#5B8CFF')):
        x0, px = 128, 100                                        # gốc 0 của trục, điểm ảnh mỗi 1 điểm %
        s = [f'<svg width="{w}" height="{h}" font-family="Lexend">',
             f'<text x="0" y="26" font-size="22" font-weight="700" fill="{chu}">Sai số dự báo trung bình (điểm %), càng ngắn càng tốt</text>',
             f'<rect x="0" y="46" width="16" height="16" rx="4" fill="{moc}"/><text x="25" y="60" font-size="16" fill="{phu}">Trung bình lịch sử theo thứ và giờ</text>',
             f'<rect x="330" y="46" width="16" height="16" rx="4" fill="{mh}"/><text x="355" y="60" font-size="16" fill="{phu}">Mô hình của đề tài</text>',
             f'<line x1="{x0}" y1="84" x2="{x0}" y2="{h - 14}" stroke="{luoi}" stroke-width="2"/>']
        for i, (tam, a, b, giam) in enumerate(SAI_SO):
            y = 96 + i * 114
            s.append(f'<text x="{x0 - 20}" y="{y + 48}" text-anchor="end" font-size="20" font-weight="500" fill="{chu}">{tam}</text>')
            for v, m, dy, dam in ((a, moc, 0, 400), (b, mh, 42, 700)):
                r = v * px
                s.append(f'<path d="M{x0} {y + dy}h{r - 6}a6 6 0 0 1 6 6v24a6 6 0 0 1 -6 6h{-(r - 6)}z" fill="{m}"/>'
                         f'<text x="{x0 + r + 12}" y="{y + dy + 25}" font-size="19" font-weight="{dam}" fill="{chu}">{so(v, 2)}</text>')
            s.append(f'<text x="{x0 + b * px + 78}" y="{y + 67}" font-size="19" font-weight="500" fill="{phu}">thấp hơn {so(giam, 1)}%</text>')
        chup(khung('', ''.join(s) + '</svg>'), os.path.join(RA, f'sai_so_{ten}.png'), w, h, 2)


# ───────────────────────── Sơ đồ hệ thống ─────────────────────────

def so_do():
    w, h, cao = 1200, 470, 106
    cot, hang = (0, 262, 524), (44, 194, 344)
    o = [[('Kẹt xe, thời tiết', 'TomTom, Open-Meteo'), ('AWS Lambda, S3', 'thu 5 phút một lần, 24/7'), ('Dự báo kẹt xe', '15 · 30 · 60 phút tới')],
         [('Mạng đường', 'OpenStreetMap'), ('Đồ thị xe máy', '350.839 cạnh, có luật'), ('Tìm đường', 'ba cách đi, tính lại')],
         [('36 văn bản luật', 'vbpl.vn, Công báo'), ('Kho điều khoản', 'tách theo điều, khoản'), ('Trợ lý luật', 'trả lời kèm căn cứ')]]
    for ten, chu, phu, nen, vien, mui, xanh in (('sang', '#14213D', '#5B6478', '#F4F6FA', '#D5DBE6', '#8A95A8', '#1846C8'),
                                                ('toi', '#E6EDF3', '#9AA7BD', '#161D2A', '#2E3A50', '#6B7A94', '#2F5FE0')):
        s = [f'<svg width="{w}" height="{h}" font-family="Lexend"><defs><marker id="m" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
             f'<path d="M1 1L9 5L1 9" fill="none" stroke="{mui}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></marker></defs>']

        def hop(x, y, rong, c, tua, dong, dam=False):
            a, b = ('#FFFFFF', '#D6E1FF') if dam else (chu, phu)
            s.append(f'<rect x="{x + 1}" y="{y + 1}" width="{rong - 2}" height="{c - 2}" rx="16" fill="{xanh if dam else nen}" stroke="{xanh if dam else vien}" stroke-width="2"/>'
                     f'<text x="{x + rong / 2}" y="{y + c / 2 - 5}" text-anchor="middle" font-size="21" font-weight="700" fill="{a}">{tua}</text>'
                     f'<text x="{x + rong / 2}" y="{y + c / 2 + 23}" text-anchor="middle" font-size="16.5" fill="{b}">{dong}</text>')

        def noi(x1, y1, x2, y2):
            s.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{mui}" stroke-width="2.4" marker-end="url(#m)"/>')
        for x, t in ((112, 'Nguồn'), (374, 'Thu và sắp xếp'), (636, 'Xử lý'), (850, 'Phục vụ'), (1076, 'Người dùng')):
            s.append(f'<text x="{x}" y="20" text-anchor="middle" font-size="17" font-weight="500" fill="{phu}">{t}</text>')
        for y, dong in zip(hang, o):
            for x, (tua, mo_ta) in zip(cot, dong):
                hop(x, y, 224, cao, tua, mo_ta)
            noi(228, y + cao / 2, 257, y + cao / 2)
            noi(490, y + cao / 2, 519, y + cao / 2)
            noi(752, y + cao / 2, 781, y + cao / 2)
        noi(486, hang[0] + cao - 4, 534, hang[1] + 2)             # số đo kẹt xe đi thẳng vào bộ tìm đường (chưa dùng dự báo, QĐ-078)
        hop(786, hang[0], 128, hang[2] + cao - hang[0], 'API', 'FastAPI')
        hop(952, hang[0], 248, 256, 'App Né Kẹt', 'Android', dam=True)
        hop(952, hang[2], 248, cao, 'Web', 'để chạy thử')
        noi(918, hang[0] + 128, 947, hang[0] + 128)
        noi(918, hang[2] + cao / 2, 947, hang[2] + cao / 2)
        chup(khung('', ''.join(s) + '</svg>'), os.path.join(RA, f'he_thong_{ten}.png'), w, h, 2)


if __name__ == '__main__':
    os.makedirs(RA, exist_ok=True)
    for viec in sys.argv[1:] or ('banner', 'app', 'bieu_do', 'so_do'):
        {'banner': banner, 'app': app, 'bieu_do': bieu_do, 'so_do': so_do}[viec]()

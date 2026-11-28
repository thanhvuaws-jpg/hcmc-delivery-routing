"""Dựng ra/man_canh_bao.html: màn 12 cảnh báo sửa / đóng đường phía trước khi đang dẫn (QĐ-048), theo chung.py.

Số THẬT từ API (he_thong/api/dich_vu.py, canh_bao trong /api/dan-duong), chuyến giao hàng thật (bộ cặp Zenodo của
danh_gia/cham_tuyen_that.py, hạt 42), tuyến Tối ưu:
  12a  sửa đường, có số đo: cặp z80 lúc 17:45 25/11 — Cộng Hòa đoạn Ngô Bệ → Lê Văn Huân (TomTom báo từ 15:55).
  12b  TomTom báo đóng nhưng CHƯA có số đo: cặp z273 lúc 07:45 25/11 — Ngô Thị Thu Minh. Bộ tìm đường không biết
       đoạn này đóng (không có số đo) nên tuyến vẫn đi qua; chỉ báo được.
  12c  bảng thành phần: 4 kiểu thẻ (sửa đường / có thể đóng / báo đóng mà xe vẫn chạy / đóng một phần), dòng cảnh báo
       trên thẻ phương án ở màn chọn tuyến, luật hiện / ẩn.
Nền bản đồ vẽ bằng ve_ban_do.BanDo (ra/nen/nen_12a.png, nen_12b.png).
    python man_canh_bao.py ra
"""
import base64
import json
import os
import sys

import pandas as pd

from chung import CSS, I, ic, sach, so_vn, tt_bar
from ve_ban_do import MAU, BanDo, mau_r, vi_tri

TM = sys.argv[1]
GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path[:0] = [os.path.join(GOC, 'he_thong', 'api'), os.path.join(GOC, 'danh_gia'), os.path.join(GOC, 'dinh_tuyen')]
HIEN_TU_M = 800          # thẻ hiện khi đầu đoạn còn ≤ chừng này
RONG_KHUNG_M = 950

# icon mới của màn 12 (24×24, nét như chung.I) — đổi sang vector Android khi áp vào app
I['sua_duong'] = '<path d="M10 4h4l4.5 15h-13z"/><path d="M8.3 10.5h7.4M7 15h10"/><path d="M3.5 19.5h17"/>'

CHUYEN = {'12a': ('2026-11-25 17:45', 80, 350), '12b': ('2026-11-25 07:45', 273, 300)}   # (giờ đi, cặp, còn bao xa)
ICON_RE = {'re_phai': 're_phai', 're_trai': 're_trai', 'che_phai': 'che_phai', 'che_trai': 'che_trai',
           'vao_vong_xoay': 'vong_xoay', 'ra_vong_xoay': 'vong_xoay', 'den_noi': 'den_noi'}


def anh(tep):
    return 'data:image/png;base64,' + base64.b64encode(open(os.path.join(TM, 'nen', tep), 'rb').read()).decode()


def gio(t):
    return f'{pd.Timestamp(t):%H:%M}'


def ngay_gio(t, luc):
    t, luc = pd.Timestamp(t), pd.Timestamp(luc)
    return gio(t) if t.normalize() == luc.normalize() else f'{t:%d/%m %H:%M}'


def noi_dung(cb, luc, lan_chup):
    """(icon, tiêu đề, dòng đường, dòng giải thích) của một cảnh báo — luật chữ dùng chung cho app."""
    sd = cb['so_do']
    duong = sach(cb['ten'] or 'Đường không tên')
    if cb.get('tu') and cb.get('den'):
        duong += f' · đoạn {sach(cb["tu"]).replace("Đường ", "")} → {sach(cb["den"]).replace("Đường ", "")}'
    if cb['loai'] == 'sua_duong':
        them = (f'xe vẫn qua được, chậm ({sd["r"]}% tốc độ thường)' if sd['co_so_do'] else 'đoạn này chưa có số đo tốc độ')
        return 'sua_duong', 'Sửa đường', duong, f'TomTom báo từ {ngay_gio(cb["tu_luc"], luc)} · lần chụp {gio(lan_chup)} {them}.'
    if cb['loai'] == 'dong_duong' and not sd['co_so_do']:
        return ('dong_duong', 'Có thể đang đóng đường', duong,
                f'TomTom báo đóng từ {ngay_gio(cb["tu_luc"], luc)}. Đoạn này chưa có số đo nên tuyến chưa né được: '
                f'gặp rào thì rẽ đường khác, app tự tìm lại.')
    if cb['loai'] == 'dong_duong':
        return ('dong_duong', 'Báo đóng đường', duong,
                f'TomTom báo đóng từ {ngay_gio(cb["tu_luc"], luc)}, nhưng lần chụp {gio(lan_chup)} vẫn thấy xe chạy '
                f'({sd["r"]}%): có thể chỉ đóng một phần.')
    if cb['loai'] == 'dong_mot_phan':
        return ('dong_duong', 'Đóng một phần', duong,
                f'Lần chụp {gio(lan_chup)} có phần đường đóng; phần còn mở xe chạy {sd["r"]}% tốc độ thường. Đi chậm, để ý biển báo.')
    return 'dong_duong', 'Đường đóng', duong, f'Lần chụp {gio(lan_chup)} thấy đóng hẳn, không còn đường khác.'


def the_canh_bao(cb, luc, lan_chup, con_m, top=None, dang_qua=False):
    icon, tieu, duong, giai = noi_dung(cb, luc, lan_chup)
    xa = f'còn {dai_vn(con_m)}' if not dang_qua else f'đang qua · còn {dai_vn(con_m)}'
    vi = f'position:absolute;left:10px;top:{top}px;' if top is not None else ''
    return (f'<div class="the" style="{vi}width:340px;padding:12px 14px;display:flex;gap:12px;align-items:flex-start">'
            f'<div style="width:44px;height:44px;border-radius:14px;background:var(--dong-duong);display:flex;align-items:center;'
            f'justify-content:center;flex:none">{ic(icon, "#FFFFFF", 24, 2.2)}</div>'
            f'<div style="min-width:0"><div class="dong" style="gap:8px;align-items:baseline"><span style="font-size:16px;font-weight:600">'
            f'{tieu}</span><span style="font-size:14px;font-weight:600;color:var(--muc2);white-space:nowrap">{xa}</span></div>'
            f'<div style="font-size:13.5px;margin-top:2px;line-height:1.35">{duong}</div>'
            f'<div class="chu-nho" style="margin-top:6px;color:var(--muc2)">{giai}</div></div></div>')


def dai_vn(m):
    return f'{round(m / 10) * 10:.0f} m' if m < 1000 else f'{so_vn(m / 1000)} km'


def chuan_bi(dv, ten, luc, k, con_m):
    from cham_tuyen_that import cap_zenodo
    (_, a), (_, b) = cap_zenodo(300)[k]
    t = dv.tuyen(a, b, luc)['phuong_an']['toi_uu']
    dd = dv.dan_duong(t['canh'], luc)
    cb = dd['canh_bao'][0]
    da_di = cb['cach_m'] - con_m
    p, i = vi_tri(dd['toa_do'], dd['dai'], da_di)
    tong_m = sum(dd['dai'])
    con_s = sum(dd['du_kien'][i:])
    buoc = [x for x in dd['buoc'] if x['tai_m'] > da_di][:2]
    def goi(p):
        t = dv.ten_diem(*p)['ten']
        return 'điểm giao không tên' if t == 'Điểm đã chọn' else t

    return {'ten': ten, 'luc': luc, 'lan_chup': dd['lan_chup'], 'di_ten': goi(a), 'den_ten': goi(b),
            'dd': dd, 'cb': cb, 'da_di': da_di, 'p': p, 'i': i, 'buoc': buoc, 'con_lai_m': tong_m - da_di,
            'con_lai_phut': con_s / 60, 'den_luc': gio(pd.Timestamp(luc) + pd.Timedelta(seconds=sum(dd['du_kien']))),
            'phuong_an': {'phut': t['phut'], 'dai_m': t['dai_m'], 'canh_bao': t['canh_bao']}}


def ve_nen(bd, c, tep):
    dd, cb, p, i = c['dd'], c['cb'], c['p'], c['i']
    a, b = cb['i_dau'], cb['i_cuoi']
    giua = dd['toa_do'][(a + b + 1) // 2]
    tam = ((p[0] + giua[0]) / 2 + 0.0012, (p[1] + giua[1]) / 2)      # lệch lên: phần dưới bị khay che
    k = bd.khung(tam[0], tam[1], RONG_KHUNG_M)
    mau_doan = [mau_r(r) for r in dd['r_biet'][i:]]
    bd.ve(os.path.join(TM, 'nen', tep), k,
          cac_tuyen=[{'toa_do': dd['toa_do'][:i + 1] + [list(p)], 'mau': '#B9C0CC', 'vien': '#FFFFFF', 'rong': 7.0, 'z': 5},
                     {'toa_do': [list(p)] + dd['toa_do'][i + 1:], 'mau': MAU['tuyen'], 'vien': MAU['tuyen_vien'], 'rong': 7.0,
                      'z': 5, 'mau_doan': mau_doan},
                     {'toa_do': dd['toa_do'][a:b + 2], 'mau': '#3C3A36', 'vien': '#3C3A36', 'rong': 7.0, 'z': 7},
                     {'toa_do': dd['toa_do'][a:b + 2], 'mau': '#FFFFFF', 'vien': '#3C3A36', 'rong': 2.6, 'z': 7.2,
                      'kieu': (0, (1.1, 1.4))}],
          ghim=[(p, MAU['tuyen'], 9)], nhan_duong='tu_dong')
    return k


def diem_anh(k, la, lo):
    x0, x1, y0, y1 = k
    return (lo - x0) / (x1 - x0) * 360, (y1 - la) / (y1 - y0) * 800


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    from dich_vu import DichVu
    dv = DichVu()
    bd = BanDo()
    ds = {}
    for ten, (luc, k, con_m) in CHUYEN.items():
        c = chuan_bi(dv, ten, luc, k, con_m)
        c['khung'] = ve_nen(bd, c, f'nen_{ten}.png')
        ds[ten] = c
        print(ten, c['di_ten'], '->', c['den_ten'], {x: c['cb'][x] for x in ('loai', 'ten', 'cach_m', 'dai_m', 'so_do')})
    json.dump({t: {x: v for x, v in c.items() if x not in ('dd', 'khung')} for t, c in ds.items()},
              open(os.path.join(TM, 'canh_bao.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)

    def man(c, mo_ta_khay):
        b1 = c['buoc'][0]
        b2 = c['buoc'][1] if len(c['buoc']) > 1 else None
        luc = c['luc']
        tt = tt_bar(True).replace('17:45', gio(luc))
        dau = f'<div style="position:absolute;left:0;top:0;width:360px;height:30px;background:var(--muc)"></div>{tt}'
        lenh = (f'<div class="chi-duong" style="position:relative;left:0;top:0"><div class="tren">'
                f'<div class="o-mui-ten">{ic(ICON_RE.get(b1["kieu"], "thang"), "#FFFFFF", 40, 2.6)}</div>'
                f'<div><div style="font-size:34px;font-weight:600;letter-spacing:-.02em;line-height:1">{dai_vn(b1["tai_m"] - c["da_di"])}</div>'
                f'<div style="font-size:17px;font-weight:500;margin-top:6px;line-height:1.3">{sach(b1["chu"])}</div></div></div>'
                + (f'<div class="duoi">{ic(ICON_RE.get(b2["kieu"], "thang"), "#C9D1E3", 18)}<span>Rồi {sach(b2["chu"])[0].lower() + sach(b2["chu"])[1:]}</span>'
                   f'<span style="margin-left:auto;color:#8FA0C4;white-space:nowrap;flex:none">{dai_vn(b2["tai_m"] - b1["tai_m"])}</span></div>'
                   if b2 else '') + '</div>')
        # thẻ cảnh báo xếp ngay dưới thẻ lệnh (cao thấp theo tên đường), không đặt vị trí cứng
        tren = (f'<div style="position:absolute;left:10px;top:34px;width:340px;display:flex;flex-direction:column;gap:8px">'
                f'{lenh}{the_canh_bao(c["cb"], luc, c["lan_chup"], c["cb"]["cach_m"] - c["da_di"])}</div>')
        a = c['cb']['i_dau']
        x, y = diem_anh(c['khung'], *c['dd']['toa_do'][a])
        ghim = (f'<div style="position:absolute;left:{x - 15:.0f}px;top:{y - 15:.0f}px;width:30px;height:30px;border-radius:10px;'
                f'background:var(--dong-duong);border:2px solid #fff;display:flex;align-items:center;justify-content:center;'
                f'box-shadow:0 3px 10px rgba(20,33,61,.3)">{ic(noi_dung(c["cb"], luc, c["lan_chup"])[0], "#FFFFFF", 16, 2.4)}</div>')
        khay = (f'<div class="tam" style="padding:10px 16px 28px"><div class="tay"></div>'
                f'<div class="dong gian"><div><div style="font-size:30px;font-weight:600;letter-spacing:-.02em">{c["den_luc"]}</div>'
                f'<div class="phu">đến nơi · còn {so_vn(c["con_lai_phut"])} phút · {so_vn(c["con_lai_m"] / 1000)} km</div></div>'
                f'<div class="nut phu2" style="width:108px;height:48px;font-size:15px">Kết thúc</div></div>'
                f'<div class="dong" style="gap:8px;margin-top:14px;padding:10px 12px;border-radius:12px;background:var(--nen)">'
                f'{ic("canh_bao", "#14213D", 18)}<span class="phu">{mo_ta_khay}</span></div><div class="thanh-cu-chi"></div></div>')
        return f'<div class="man"><img class="ban-do" src="{anh("nen_" + c["ten"] + ".png")}">{dau}{tren}{ghim}{khay}</div>'

    a, b = ds['12a'], ds['12b']
    man12a = man(a, 'Báo theo sự cố TomTom và số đo lúc đi. Tuyến đã tính chậm hơn ở đoạn này, không tự đổi vì báo.')
    man12b = man(b, 'Gặp rào thì cứ rẽ: lệch tuyến quá 40 m app tự tìm đường mới từ chỗ bạn đứng.')

    # ── 12c: bảng thành phần ──
    kh = a['lan_chup']
    mau_cb = [
        a['cb'],
        b['cb'],
        {'loai': 'dong_duong', 'ten': 'Cách Mạng Tháng Tám', 'tu': 'Đường Nguyễn Thị Minh Khai', 'den': 'Đường Cách Mạng Tháng Tám',
         'tu_luc': '2026-11-23 20:20:00', 'so_do': {'co_so_do': True, 'r': 40, 'phan_dong': 0}},
        {'loai': 'dong_mot_phan', 'ten': 'Nguyễn Thị Minh Khai', 'so_do': {'co_so_do': True, 'r': 47, 'phan_dong': 100}},
    ]
    luc_mau = [a['luc'], b['luc'], '2026-11-25 07:45', '2026-11-25 07:45']
    ten_mau = ['Sửa đường (12a)', 'Báo đóng, chưa có số đo (12b)', 'Báo đóng, số đo vẫn thấy xe chạy',
               'Đóng một phần (chỉ từ số đo)']
    o_the = ''.join(f'<div><div class="nhom-tieu" style="margin-top:0">{t}</div>{the_canh_bao(cb, l, l, 240)}</div>'
                    for t, cb, l in zip(ten_mau, mau_cb, luc_mau))
    pa = a['phuong_an']
    sc = pa['canh_bao'][0]
    dong_pa = (f'<div class="the-pa chon" style="width:340px"><div class="dong gian"><div><span class="nhan-dx">Tối ưu</span></div>'
               f'<div class="so-lon">{so_vn(pa["phut"])} <span style="font-size:15px;font-weight:500">phút</span></div></div>'
               f'<div class="phu" style="margin-top:4px">{so_vn(pa["dai_m"] / 1000)} km</div>'
               f'<div class="dong" style="gap:8px;margin-top:10px;padding:8px 10px;border-radius:10px;background:var(--nen)">'
               f'{ic("sua_duong", "#3C3A36", 18)}<span style="font-size:13px;color:var(--muc)">Qua 1 chỗ sửa đường · '
               f'{sach(sc["ten"])}, sau {dai_vn(sc["cach_m"])}</span></div></div>')
    luat = ''.join(f'<li style="margin:4px 0">{x}</li>' for x in [
        f'Hiện thẻ khi đầu đoạn còn ≤ {HIEN_TU_M} m; đang ở trong đoạn thì ghi “đang qua · còn X m”; qua hết thì ẩn.',
        'Nhiều cảnh báo: chỉ hiện cái gần nhất; cái sau hiện khi cái trước qua hết.',
        'Bản đồ: đoạn bị báo tô sọc đen trắng, ghim ô vuông đen ở đầu đoạn (cả ở màn tổng quan).',
        'Mỗi lần chụp mới (/api/tinh-lai) thay danh sách cảnh báo của phần tuyến còn lại.',
        'Màu đen-than (#3C3A36) như “đường đóng” của lớp kẹt, không dùng vàng / đỏ để khỏi lẫn với đông / kẹt.',
        'Không tự đổi tuyến vì cảnh báo (luật tìm đường giữ nguyên tới lần chấm 03/12, QĐ-040).'])
    bang = (f'<div class="bang" style="width:820px"><h2>12c · Thẻ cảnh báo và luật hiện</h2>'
            f'<div class="gt">Chữ đổi theo việc TomTom báo gì và số đo lúc đó thấy gì, để không báo “đóng” khi xe vẫn chạy. '
            f'Số trong thẻ là số thật của API (lần chụp 25/11).</div>'
            f'<div class="luoi" style="grid-template-columns:1fr 1fr">{o_the}</div>'
            f'<div class="nhom-tieu">Màn chọn tuyến (02): dòng trên thẻ phương án</div>{dong_pa}'
            f'<div class="nhom-tieu">Luật</div><ul class="phu" style="margin:0;padding-left:18px">{luat}</ul></div>')

    MAN = [
        ('12a · Sửa đường phía trước', f'{sach(a["di_ten"])} → {sach(a["den_ten"])}, {gio(a["luc"])} 25/11 (chuyến giao hàng thật). '
                                       f'TomTom báo sửa đường; số đo vẫn thấy xe chạy {a["cb"]["so_do"]["r"]}%.', man12a),
        ('12b · Có thể đang đóng', f'{sach(b["di_ten"])} → {sach(b["den_ten"])}, {gio(b["luc"])} 25/11. TomTom báo đóng nhưng đoạn '
                                   f'không có số đo, nên tuyến không né được: chỉ báo, gặp rào thì tự tìm lại.', man12b),
    ]
    font = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700&display=swap">'
    html = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Né Kẹt · Cảnh báo sửa / đóng đường</title>{font}'
            f'<style>{CSS}</style></head><body><div class="hang">'
            + ''.join(f'<div class="o"><div class="ten">{t}</div><div class="mo">{m}</div>{x}</div>' for t, m, x in MAN)
            + bang + '</div></body></html>')
    open(os.path.join(TM, 'man_canh_bao.html'), 'w', encoding='utf-8').write(html)
    print('man_canh_bao.html', round(len(html) / 1e6, 1), 'MB')


if __name__ == '__main__':
    main()

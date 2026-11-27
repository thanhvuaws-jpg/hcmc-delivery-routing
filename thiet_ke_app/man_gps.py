"""Dựng ra/man_gps.html: màn 09 dẫn đường theo GPS THẬT (mục 2 sau QĐ-043), theo bộ màu / icon của chung.py.

Cùng chuyến mẫu với màn 03 (Chợ Bến Thành → ĐH Bách khoa 17:45 25/11, đã đi 2.136 m). Ba trạng thái:
  09a  đang dẫn theo GPS: thay xe ảo bằng vị trí thật bắt vào tuyến; không còn nút tua.
  09b  lệch tuyến: quên rẽ phải vào Hẻm 21 Nguyễn Thiện Thuật, đi thẳng thêm. Điểm lệch lấy trên ĐỒ THỊ THẬT (đi tiếp
       cùng tên đường qua chỗ rẽ), khoảng cách tới tuyến tính thật, không gõ tay.
  09c  mất tín hiệu GPS.
Nền 09a / 09c dùng lại ra/nen/nen_3_dan_duong.png; 09b vẽ nền riêng (ra/nen/nen_9_lech.png) bằng ve_ban_do.BanDo.
    python man_gps.py ra
"""
import base64
import json
import math
import os
import pickle
import sys

import pandas as pd

from chung import CSS, ic, sach, so_vn, tt_bar
from ve_ban_do import MAU, BanDo

TM = sys.argv[1]
GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
LECH_M = 40          # ngưỡng lệch tuyến đề xuất cho app
DI_QUA_M = 70        # quên rẽ, đi thẳng thêm chừng này


def anh(tep):
    return 'data:image/png;base64,' + base64.b64encode(open(os.path.join(TM, 'nen', tep), 'rb').read()).decode()


def m_giua(a, b):
    """Khoảng cách phẳng (m) giữa hai điểm (vĩ, kinh)."""
    return math.hypot((b[0] - a[0]) * 110574, (b[1] - a[1]) * 111320 * math.cos(math.radians(a[0])))


def m_toi_doan(p, a, b):
    ky, kx = 110574, 111320 * math.cos(math.radians(p[0]))
    ax, ay, bx, by, px, py = a[1] * kx, a[0] * ky, b[1] * kx, b[0] * ky, p[1] * kx, p[0] * ky
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / max(dx * dx + dy * dy, 1e-9)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    d = json.load(open(os.path.join(TM, 'du_lieu.json'), encoding='utf-8'))
    so = json.load(open(os.path.join(TM, 'so.json'), encoding='utf-8'))
    dd, sd = d['dan_duong'], so['dan_duong']
    b1, b2 = sd['buoc_toi']
    G = pickle.load(open(os.path.join(GOC, 'du_lieu', 'do_thi', 'do_thi_xe_may.pkl'), 'rb'))['G']
    canh = pd.read_parquet(os.path.join(GOC, 'du_lieu', 'do_thi', 'canh.parquet'), columns=['chi_so', 'u', 'v', 'ten']).set_index('chi_so')

    # ── điểm lệch thật: tới nút rẽ của b1, đi tiếp cùng tên đường DI_QUA_M m (không rẽ) ──
    tl = [0.0]
    for a in dd['dai']:
        tl.append(tl[-1] + a)
    j = min(range(len(tl)), key=lambda k: abs(tl[k] - b1['tai_m']))       # nút thứ j trên tuyến = chỗ rẽ
    vao = canh.loc[dd['canh'][j - 1]]
    nut, ten_duong, da_qua = vao['v'], vao['ten'], {vao['u']}
    di = 0.0
    while di < DI_QUA_M:
        tiep = [v for v in G.successors(nut) if v not in da_qua and G[nut][v].get('ten') == ten_duong]
        if not tiep:
            break
        v = tiep[0]
        di += G[nut][v]['dai']
        da_qua.add(nut)
        nut = v
    lech = (G.nodes[nut]['y'], G.nodes[nut]['x'])
    con = dd['toa_do'][j:]
    cach_tuyen = min(m_toi_doan(lech, a, b) for a, b in zip(con, con[1:]))
    print(f'lech: di tiep {sach(ten_duong)} {di:.0f} m qua cho re, cach phan con lai cua tuyen {cach_tuyen:.0f} m')

    # nền 09b: phần tuyến còn lại xám nét đứt (đã không còn đi theo), chấm GPS ở chỗ lệch
    bd = BanDo()
    k9 = bd.khung(lech[0] + 0.0016, lech[1] - 0.0008, 1100)
    bd.ve(os.path.join(TM, 'nen', 'nen_9_lech.png'), k9,
          cac_tuyen=[{'toa_do': dd['toa_do'][:j + 1], 'mau': '#B9C0CC', 'vien': '#FFFFFF', 'rong': 7.0, 'z': 5},
                     {'toa_do': [dd['toa_do'][j], list(lech)], 'mau': '#B9C0CC', 'vien': '#FFFFFF', 'rong': 7.0, 'z': 5},
                     {'toa_do': con, 'mau': '#9AA2B1', 'vien': '#6B7486', 'rong': 4.0, 'z': 6, 'kieu': (0, (2, 1.6))}],
          ghim=[(lech, MAU['tuyen'], 9)], nhan_duong='tu_dong')

    def dau_den():
        return (f'<div style="position:absolute;left:0;top:0;width:360px;height:30px;background:var(--muc)"></div>{tt_bar(True)}')

    def the_lenh(mo=False):
        nen, o = ('#4A5368', '#6B7488') if mo else ('var(--muc)', 'var(--nhan)')   # mất GPS: thẻ đặc, dịu màu (không trong suốt)
        return (f'<div class="chi-duong" style="top:34px;background:{nen}"><div class="tren">'
                f'<div class="o-mui-ten" style="background:{o}">{ic("re_phai", "#FFFFFF", 40, 2.6)}</div>'
                f'<div><div style="font-size:34px;font-weight:600;letter-spacing:-.02em;line-height:1">{b1["con_m"]} m</div>'
                f'<div style="font-size:17px;font-weight:500;margin-top:6px;line-height:1.3">Rẽ phải vào {sach(b1["ten"])}</div></div></div>'
                f'<div class="duoi">{ic("re_trai", "#C9D1E3", 18)}<span>Rồi rẽ trái vào {sach(b2["ten"])}</span>'
                f'<span style="margin-left:auto;color:#8FA0C4;white-space:nowrap;flex:none">{b2["con_m"] - b1["con_m"]} m</span></div></div>')

    def khay(ghi, icon='dinh_vi', mau='#1846C8'):
        return (f'<div class="tam" style="padding:10px 16px 28px"><div class="tay"></div>'
                f'<div class="dong gian"><div><div style="font-size:30px;font-weight:600;letter-spacing:-.02em">{sd["den_luc"]}</div>'
                f'<div class="phu">đến nơi · còn {so_vn(sd["con_lai_phut"])} phút · {so_vn(sd["con_lai_m"] / 1000)} km</div></div>'
                f'<div class="nut phu2" style="width:108px;height:48px;font-size:15px">Kết thúc</div></div>'
                f'<div class="dong" style="gap:8px;margin-top:14px;padding:10px 12px;border-radius:12px;background:var(--nen)">'
                f'{ic(icon, mau, 18)}<span class="phu">{ghi}</span></div><div class="thanh-cu-chi"></div></div>')

    chip_gps = ('<div style="position:absolute;left:10px;top:228px;display:flex;align-items:center;gap:8px;height:32px;padding:0 12px;'
                'border-radius:16px;background:rgba(255,255,255,.96);font-size:12.5px;color:var(--muc2);border:1px solid rgba(20,33,61,.08)">'
                '<i class="cham" style="background:var(--thong)"></i>GPS thật · kẹt xe mới nhất</div>')
    nut_phai = (f'<div style="position:absolute;right:12px;top:276px;display:flex;flex-direction:column;gap:10px">'
                f'<div class="nut-tron">{ic("tong_quan", "#14213D", 22)}</div></div>')

    man9a = (f'<div class="man"><img class="ban-do" src="{anh("nen_3_dan_duong.png")}">{dau_den()}{the_lenh()}{chip_gps}{nut_phai}'
             + khay(f'Đi lệch tuyến quá {LECH_M} m thì tự tìm đường mới từ chỗ bạn đứng. Có đường nhanh hơn thì vẫn hỏi trước.')
             + '</div>')

    the_lech = (f'<div class="chi-duong" style="top:34px"><div class="tren">'
                f'<div class="o-mui-ten" style="background:#2A3A5E">{ic("doi_tuyen", "#FFFFFF", 36, 2.4)}</div>'
                f'<div><div style="font-size:24px;font-weight:600;line-height:1.15">Bạn đã ra khỏi tuyến</div>'
                f'<div style="font-size:15px;font-weight:500;margin-top:6px;color:#C9D1E3;line-height:1.35">Cách tuyến {cach_tuyen:.0f} m · '
                f'đang tìm đường mới từ chỗ bạn đứng…</div></div></div>'
                f'<div class="duoi"><span>Đi tiếp {sach(ten_duong)}, đừng quay đầu gấp</span></div></div>')
    man9b = (f'<div class="man"><img class="ban-do" src="{anh("nen_9_lech.png")}">{dau_den()}{the_lech}{nut_phai}'
             + khay('Tìm lại tự động vì tuyến cũ không còn đi theo được. Thường mất 1–3 giây.', 'doi_tuyen') + '</div>')

    the_mat = ('<div style="position:absolute;left:10px;top:228px;display:flex;align-items:center;gap:8px;height:34px;padding:0 12px;'
               'border-radius:17px;background:var(--muc);color:#fff;font-size:13px;font-weight:500">'
               f'{ic("dinh_vi", "#FFFFFF", 16)}Mất tín hiệu GPS · đang chờ lại</div>')
    man9c = (f'<div class="man"><img class="ban-do" src="{anh("nen_3_dan_duong.png")}">{dau_den()}{the_lenh(mo=True)}{the_mat}{nut_phai}'
             + khay('Không có GPS quá 10 giây: lệnh rẽ mờ đi, giữ vị trí cuối, không tự đổi tuyến cho tới khi có lại tín hiệu.',
                    'canh_bao', '#14213D') + '</div>')

    MAN = [
        ('09a · Dẫn theo GPS', 'Điểm đi là chỗ bạn đứng và giờ đi “mới nhất” thì dẫn theo GPS thật; còn lại vẫn chạy xe ảo như màn 03. '
                               'Không còn nút tua. Số giờ đến, lệnh rẽ như màn 03.', man9a),
        ('09b · Lệch tuyến', f'Quên rẽ phải vào {sach(b1["ten"])}, đi thẳng {sach(ten_duong)} thêm {di:.0f} m (đo trên đồ thị). '
                             f'Lệch quá {LECH_M} m: tự tìm lại, không hỏi (khác với đổi sang đường nhanh hơn).', man9b),
        ('09c · Mất GPS', 'Vào hầm, dưới cầu vượt, máy tắt định vị. Giữ chỗ cuối, báo rõ, chờ tín hiệu.', man9c),
    ]
    font = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700&display=swap">'
    html = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Né Kẹt · Dẫn theo GPS</title>{font}'
            f'<style>{CSS}</style></head><body><div class="hang">'
            + ''.join(f'<div class="o"><div class="ten">{t}</div><div class="mo">{m}</div>{x}</div>' for t, m, x in MAN)
            + '</div></body></html>')
    open(os.path.join(TM, 'man_gps.html'), 'w', encoding='utf-8').write(html)
    print('man_gps.html', round(len(html) / 1e6, 1), 'MB')


if __name__ == '__main__':
    main()

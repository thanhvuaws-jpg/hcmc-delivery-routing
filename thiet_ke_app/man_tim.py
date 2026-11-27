"""Dựng ra/man_tim.html: màn 06 (tìm điểm giao) và 07 (vị trí), theo bộ màu / icon của dung_html.py (chung.py).

Kết quả tìm, khoảng cách, tên chỗ đều chạy THẬT qua he_thong/api/tim_dia_diem.py (OSM của đề tài), không gõ tay.
Nền bản đồ màn 07 dùng lại ra/nen/nen_1_bay_gio.png (có mức kẹt TomTom nên ra/ không lên git).
    python man_tim.py ra
"""
import base64
import math
import os
import pickle
import sys

from chung import CSS, I, LOGO, ic, so_vn, tt_bar

TM = sys.argv[1]
GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(GOC, 'he_thong', 'api'))
import tim_dia_diem as td  # noqa: E402

DI = (10.77210, 106.69830)                  # điểm đi mẫu / vị trí giả định: Chợ Bến Thành (như 5 màn trước)

# Icon mới của màn 06–07 (24×24, nét 2, chỉ path để đổi sang vector Android).
I.update({
    'quay_lai': '<path d="M15 5l-7 7 7 7"/>',
    'xoa': '<path d="M7.5 7.5l9 9M16.5 7.5l-9 9"/>',
    'hoc': '<path d="M2.5 9.5L12 5l9.5 4.5L12 14z"/><path d="M6.5 11.7V16c0 1.6 2.5 3 5.5 3s5.5-1.4 5.5-3v-4.3"/><path d="M21.5 9.5V15"/>',
    'y_te': '<path d="M7 4h10a3 3 0 0 1 3 3v10a3 3 0 0 1-3 3H7a3 3 0 0 1-3-3V7a3 3 0 0 1 3-3z"/><path d="M12 8.5v7M8.5 12h7"/>',
    'mua_sam': '<path d="M5.5 8.5h13l-1 11.5h-11z"/><path d="M9 10.5V7.5a3 3 0 0 1 6 0v3"/>',
    'tho_tu': '<path d="M3.5 20.5h17"/><path d="M5.5 20.5v-8h13v8"/><path d="M3.5 12.5L12 5l8.5 7.5"/><path d="M10 20.5v-4h4v4"/>',
    'xe_buyt': '<path d="M6.5 4h11a2.5 2.5 0 0 1 2.5 2.5V17H4V6.5A2.5 2.5 0 0 1 6.5 4z"/><path d="M4 11.5h16"/><path d="M7 17v2.5M17 17v2.5"/><path d="M7.5 14.3h.01M16.5 14.3h.01"/>',
    'may_bay': '<path d="M12 3c.9 0 1.5.8 1.5 1.8V9l7 4v2l-7-2v4.2l2 1.6V20l-3.5-1-3.5 1v-1.2l2-1.6V13l-7 2v-2l7-4V4.8C10.5 3.8 11.1 3 12 3z"/>',
    'cay': '<path d="M12 21v-6"/><path d="M12 15c-3.6 0-6-2.2-6-5.2C6 6.6 8.7 3.5 12 3.5s6 3.1 6 6.3c0 3-2.4 5.2-6 5.2z"/><path d="M8.5 21h7"/>',
    'an_uong': '<path d="M5 9.5h11v4a5 5 0 0 1-5 5h-1a5 5 0 0 1-5-5z"/><path d="M16 11h1.5a2.5 2.5 0 0 1 0 5H16"/><path d="M9 3.5v3M12.5 3.5v3"/><path d="M4 21h13"/>',
    'co_quan': '<path d="M3.5 9L12 4l8.5 5z"/><path d="M5.5 9v8.5M9.8 9v8.5M14.2 9v8.5M18.5 9v8.5"/><path d="M3.5 20.5h17"/>',
    'duong': '<path d="M8.5 3.5L5 20.5"/><path d="M15.5 3.5l3.5 17"/><path d="M12 5v2.5M12 11v2.5M12 17v2.5"/>',
})
IC_NHOM = {'hoc': 'hoc', 'y_te': 'y_te', 'mua_sam': 'mua_sam', 'tho_tu': 'tho_tu', 'xe': 'xe_buyt', 'duong': 'duong',
           'may_bay': 'may_bay', 'cong_vien': 'cay', 'an_uong': 'an_uong', 'co_quan': 'co_quan', 'khu': 'tong_quan',
           'khac': 'den_noi'}

CSS_MOI = """
.dau-tim{position:absolute;left:12px;top:38px;width:336px;padding:10px 10px 10px 10px;display:flex;gap:10px;align-items:center}
.o-vuong{width:40px;height:40px;border-radius:12px;background:var(--nen);display:flex;align-items:center;justify-content:center;flex:none}
.hai-dong{flex:1;display:flex;flex-direction:column;min-width:0}
.dong-tim{display:flex;align-items:center;gap:10px;height:42px}
.dong-tim .chu{font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.o-go{flex:1;height:42px;border-radius:12px;background:var(--nen);display:flex;align-items:center;padding:0 6px 0 12px;gap:6px;
 border:1.5px solid var(--nhan)}
.con-tro{width:2px;height:20px;background:var(--nhan);border-radius:1px}
.ke{height:1px;background:var(--vien);margin:2px 0 2px 20px}
.nhan-muc{font-size:11.5px;font-weight:600;letter-spacing:.07em;text-transform:uppercase;color:var(--muc3);margin:0 0 8px 4px}
.danh-sach{background:var(--mat);border-radius:18px;border:1px solid rgba(20,33,61,.06);box-shadow:0 2px 10px rgba(20,33,61,.06);
 overflow:hidden}
.kq{display:flex;gap:12px;align-items:center;padding:11px 14px}
.kq + .kq{border-top:1px solid var(--vien)}
.kq .ten-kq{font-size:15px;line-height:1.3;color:var(--muc2);display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.kq .ten-kq b{color:var(--muc);font-weight:600}
.kq .phu-kq{font-size:12.5px;color:var(--muc3);margin-top:2px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.kq .cach{font-size:12.5px;color:var(--muc2);white-space:nowrap;flex:none}
.goi-y{display:flex;gap:12px;padding:11px 14px;align-items:flex-start}
.goi-y + .goi-y{border-top:1px solid var(--vien)}
.mau-go{display:inline-block;margin-top:4px;padding:3px 8px;border-radius:7px;background:var(--nen);font-size:12.5px;color:var(--muc)}
.ban-phim{position:absolute;left:0;bottom:0;width:360px;height:262px;background:#E2DED6;padding:10px 4px 26px}
.hang-phim{display:flex;justify-content:center;gap:5px;margin-bottom:9px}
.phim{height:42px;width:30px;border-radius:7px;background:#FFFFFF;display:flex;align-items:center;justify-content:center;
 font-size:17px;color:#2B2B2B;box-shadow:0 1px 0 rgba(0,0,0,.18)}
.phim.toi{background:#C9C4BA}
.man-mo{position:absolute;left:0;top:0;width:360px;height:800px;background:rgba(20,33,61,.38)}
.dong-ly-do{display:flex;gap:12px;align-items:flex-start;padding:9px 0}
.dong-ly-do + .dong-ly-do{border-top:1px solid var(--vien)}
"""


def ten_dam(ten, cau):
    """Tên với khúc khớp in đậm (giống app: vùng 'dam' API trả về)."""
    ra, k = '', 0
    for a, b in td.vung_dam(ten, cau):
        ra += ten[k:a] + f'<b>{ten[a:b]}</b>'
        k = b
    return ra + ten[k:]


def cach_chu(m):
    return f'{round(m / 10) * 10:.0f} m' if m < 1000 else f'{so_vn(m / 1000)} km'


def dong_kq(x, cau=''):
    ten = ten_dam(x['ten'], cau) if cau else f'<b>{x["ten"]}</b>'
    return (f'<div class="kq"><div class="o-vuong">{ic(IC_NHOM[x["nhom"]], "#14213D", 20)}</div>'
            f'<div style="flex:1;min-width:0"><div class="ten-kq">{ten}</div><div class="phu-kq">{x["phu"]}</div></div>'
            f'<div class="cach">{cach_chu(x["cach_m"])}</div></div>')


def dau_tim(cau, ten_di):
    """Thẻ trên cùng: điểm đi (vị trí của bạn) và ô gõ điểm giao."""
    o = (f'<span style="font-size:15.5px;color:var(--muc)">{cau}</span><span class="con-tro"></span><span style="flex:1"></span>'
         f'<div class="o-vuong" style="width:30px;height:30px;border-radius:9px;background:var(--vien)">{ic("xoa", "#4B5568", 16)}</div>'
         if cau else '<span class="con-tro"></span><span style="font-size:15.5px;color:var(--muc3)">Giao tới đâu?</span>')
    return (f'<div class="the dau-tim"><div class="o-vuong" style="align-self:flex-start;margin-top:1px">{ic("quay_lai", "#14213D", 20)}</div>'
            f'<div class="hai-dong">'
            f'<div class="dong-tim"><i style="width:12px;height:12px;border-radius:6px;background:var(--nhan);border:2.5px solid #fff;'
            f'box-shadow:0 0 0 3px rgba(24,70,200,.22);flex:none;margin:0 1px"></i>'
            f'<span class="chu" style="font-weight:500;flex:none">Vị trí của bạn</span>'
            f'<span class="chu" style="color:var(--muc3);font-size:13px;min-width:0">· gần {ten_di}</span></div>'
            f'<div class="dong-tim"><i class="cham" style="width:12px;height:12px;border-radius:6px;background:var(--ket);margin:0 1px"></i>'
            f'<div class="o-go">{o}</div></div></div></div>')


def lop_ngap(G, tam_lat, tam_lon, rong_m, W=360, H=800):
    """SVG các đoạn dễ ngập (PC08) chiếu lên đúng khung nhìn của ve_ban_do.khung (Bắc ở trên).
    Trả (svg, {(stt, nguyên nhân): [điểm ảnh của từng cạnh]})."""
    import pandas as pd
    bac = os.path.join(GOC, 'du_lieu', 'bac')
    nc = pd.read_parquet(os.path.join(bac, 'ngap_canh.parquet'))
    c = pd.read_parquet(os.path.join(GOC, 'du_lieu', 'do_thi', 'canh.parquet'), columns=['chi_so', 'u', 'v'])
    m = nc.merge(c, on='chi_so')
    kx = 111320 * math.cos(math.radians(tam_lat))
    x0, x1 = tam_lon - rong_m / kx / 2, tam_lon + rong_m / kx / 2
    y0, y1 = tam_lat - rong_m * H / W / 110574 / 2, tam_lat + rong_m * H / W / 110574 / 2

    def xy(n):
        return (G.nodes[n]['x'] - x0) / (x1 - x0) * W, (y1 - G.nodes[n]['y']) / (y1 - y0) * H

    vien, net, thay_stt = [], [], {}
    for r in m.itertuples():
        (ax, ay), (bx, by) = xy(r.u), xy(r.v)
        if not (-20 < ax < W + 20 and -20 < ay < H + 20):
            continue
        thay_stt.setdefault((r.stt, r.nguyen_nhan), []).append((ax, ay))
        d = f'M{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}'
        vien.append(d)
        net.append((d, r.nguyen_nhan == 'mua'))
    svg = (f'<svg class="ban-do" viewBox="0 0 {W} {H}" style="pointer-events:none">'
           f'<path d="{" ".join(vien)}" stroke="#FFFFFF" stroke-width="7" stroke-linecap="round" fill="none"/>'
           f'<path d="{" ".join(d for d, mua in net if mua)}" stroke="#0A8DAF" stroke-width="4.5" stroke-linecap="round" fill="none"/>'
           f'<path d="{" ".join(d for d, mua in net if not mua)}" stroke="#0A8DAF" stroke-width="4.5" stroke-dasharray="6 5" fill="none"/>'
           '</svg>')
    return svg, thay_stt


def ban_phim():
    hang = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
    h = ''.join(f'<div class="hang-phim">' + ('<div class="phim toi" style="width:44px">⇧</div>' if k == 2 else '')
                + ''.join(f'<div class="phim">{c}</div>' for c in r)
                + ('<div class="phim toi" style="width:44px">⌫</div>' if k == 2 else '') + '</div>'
                for k, r in enumerate(hang))
    h += ('<div class="hang-phim"><div class="phim toi" style="width:58px;font-size:14px">?123</div>'
          '<div class="phim toi">,</div><div class="phim" style="width:150px;font-size:13px;color:#77706A">Tiếng Việt</div>'
          '<div class="phim toi">.</div>'
          f'<div class="phim" style="width:58px;background:var(--nhan)">{ic("tim", "#FFFFFF", 20)}</div></div>')
    return f'<div class="ban-phim">{h}</div>'


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    G = pickle.load(open(os.path.join(GOC, 'du_lieu', 'do_thi', 'do_thi_xe_may.pkl'), 'rb'))['G']
    bo = td.dung_tu_tep(G)
    ten_di = bo.ten_diem(*DI)['ten']
    so_muc = f'{len(bo.muc):,}'.replace(',', '.')

    # ── 06 · chưa gõ: gần đây + gõ được gì ──
    gan_day = [bo.tim(q, *DI, so=1)[0] for q in ('dai hoc bach khoa', 'benh vien cho ray', '324 duong ba trac')]
    goi_y = [('hoc', 'Trường, chợ, bệnh viện, sân bay, công viên, quán…', 'cho ray'), ('duong', 'Tên đường', 'nguyen dinh chieu'),
             ('hem', 'Số nhà đầu hẻm', '324 Dương Bá Trạc')]
    man6 = (f'<div class="man">{tt_bar()}{dau_tim("", ten_di)}'
            f'<div style="position:absolute;left:12px;top:150px;width:336px;display:flex;flex-direction:column;gap:18px">'
            f'<div class="dong" style="gap:8px"><span class="chip">{ic("dinh_vi", "#1846C8", 18)}Vị trí của tôi</span>'
            f'<span class="chip">{ic("tong_quan", "#4B5568", 18)}Chọn trên bản đồ</span></div>'
            f'<div><div class="nhan-muc">Gần đây</div><div class="danh-sach">{"".join(dong_kq(x) for x in gan_day)}</div></div>'
            f'<div><div class="nhan-muc">Gõ được gì</div><div class="danh-sach">'
            + ''.join(f'<div class="goi-y"><div class="o-vuong" style="width:34px;height:34px;border-radius:10px">{ic(i, "#4B5568", 18)}</div>'
                      f'<div><div style="font-size:14px;color:var(--muc)">{a}</div><span class="mau-go">{b}</span></div></div>'
                      for i, a, b in goi_y)
            + '</div><div class="chu-nho" style="margin:8px 4px 0">Không dấu, viết tắt ĐH, BV, THPT đều được.</div></div>'
            f'</div><div class="chu-nho" style="position:absolute;left:16px;right:16px;bottom:22px;text-align:center">'
            f'{so_muc} địa điểm và đường trong vùng bản đồ, từ OpenStreetMap. Câu gõ chỉ gửi tới API Né Kẹt.</div>'
            f'<div class="thanh-cu-chi"></div></div>')

    # ── 06 · đang gõ ──
    cau = 'nguyen dinh ch'
    kq = bo.tim(cau, *DI, so=5)
    man6b = (f'<div class="man">{tt_bar()}{dau_tim(cau, ten_di)}'
             f'<div style="position:absolute;left:12px;top:150px;width:336px">'
             f'<div class="nhan-muc">{len(kq)} kết quả · ưu tiên gần bạn</div>'
             f'<div class="danh-sach">{"".join(dong_kq(x, cau) for x in kq)}</div></div>{ban_phim()}</div>')

    # ── 07 · xin vị trí (trước hộp thoại của Android) ──
    nen = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(TM, 'nen', 'nen_1_bay_gio.png'), 'rb').read()).decode()
    ly_do = [('xe_may', 'Điểm đi là chỗ bạn đứng', 'Khỏi chọn tay mỗi chuyến giao.'),
             ('tong_quan', 'Bản đồ mở ra quanh bạn', 'Thấy ngay kẹt xe gần mình.'),
             ('den_noi', 'Gọi tên chỗ bạn đứng', f'Ví dụ: “gần {ten_di}”.')]
    man7 = (f'<div class="man"><img class="ban-do" src="{nen}"><div class="man-mo"></div>{tt_bar()}'
            f'<div class="tam"><div class="tay"></div>'
            f'<div class="o-vuong" style="width:56px;height:56px;border-radius:17px;background:var(--nhan-nhat)">{ic("dinh_vi", "#1846C8", 28)}</div>'
            f'<div class="tieu" style="margin-top:14px">Cho Né Kẹt biết bạn đang ở đâu?</div>'
            f'<div style="margin-top:8px">'
            + ''.join(f'<div class="dong-ly-do">{ic(i, "#4B5568", 20)}<div><div style="font-size:14.5px;font-weight:500">{a}</div>'
                      f'<div class="phu">{b}</div></div></div>' for i, a, b in ly_do)
            + '</div><div class="chu-nho" style="margin:6px 0 14px">Vị trí chỉ gửi tới API Né Kẹt khi tìm tuyến hoặc gọi tên chỗ. '
            'Bấm cho phép thì Android hỏi thêm một lần bằng hộp thoại của hệ thống.</div>'
            f'<div class="nut chinh">{ic("dinh_vi", "#FFFFFF", 20)}Cho phép dùng vị trí</div>'
            '<div class="nut phu2" style="margin-top:10px">Để sau, dùng điểm mẫu</div>'
            '<div class="thanh-cu-chi"></div></div></div>')

    # ── 07 · ngoài vùng có dữ liệu ──
    # Máy ảo mặc định ở Mountain View: khoảng cách theo mặt cầu (như app), công thức phẳng sai hẳn ở khoảng xa.
    p1, p2, dl = math.radians(37.422), math.radians(DI[0]), math.radians(DI[1] + 122.084)
    km = 2 * 6371 * math.asin(math.sqrt(math.sin((p2 - p1) / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2))
    km_chu = f'{round(km):,}'.replace(',', '.')
    man7b = (f'<div class="man"><img class="ban-do" src="{nen}"><div class="mo-tren"></div>{tt_bar()}'
             f'<div class="the tim">{LOGO.format(c=34)}<span class="chu">Giao tới đâu?</span>'
             f'<div class="o-vuong">{ic("tim", "#14213D", 20)}</div></div>'
             f'<div class="man-mo"></div><div class="tam"><div class="tay"></div>'
             f'<div class="dong" style="gap:12px;align-items:flex-start">'
             f'<div class="o-vuong" style="width:44px;height:44px;border-radius:13px">{ic("canh_bao", "#14213D", 22)}</div>'
             f'<div style="flex:1"><div class="tieu" style="font-size:17px">Bạn đang ở ngoài vùng có dữ liệu</div>'
             f'<div class="phu" style="margin-top:4px">Vị trí của bạn cách Chợ Bến Thành {km_chu} km. Né Kẹt mới có kẹt xe '
             f'TomTom của khoảng 13 × 15 km quanh trung tâm TP.HCM, nên tạm lấy điểm đi là Chợ Bến Thành.</div></div></div>'
             f'<div class="dong" style="gap:10px;margin-top:16px"><div class="nut phu2" style="flex:1">Thử lại</div>'
             f'<div class="nut chinh" style="flex:1.3">Dùng điểm mẫu</div></div>'
             f'<div class="chu-nho" style="margin-top:10px;text-align:center">Cùng khuôn: chưa có quyền (nút trái “Mở cài đặt”), '
             f'không bắt được tín hiệu sau 15 giây.</div><div class="thanh-cu-chi"></div></div></div>')

    # ── 08 · lớp điểm dễ ngập trên trang chủ ──
    # Điểm ngập (PC08) dồn ở phía nam (Q4, Q5, Q6, Q8, bắc Q7) nên khung rộng 9 km lệch nam, không dùng khung màn 01.
    # Bật lớp ngập thì lớp kẹt mờ đi (app: datKet 0.35) cho đoạn ngập nổi lên.
    import json
    import pandas as pd
    from ve_ban_do import BanDo
    TAM8 = (10.748, 106.682, 9000)
    dl = json.load(open(os.path.join(TM, 'du_lieu.json'), encoding='utf-8'))
    bd = BanDo()
    bd.ve(os.path.join(TM, 'nen', 'nen_8_ngap.png'), bd.khung(*TAM8),
          lop_ket=(dl['hinh_doan'], dict(zip(dl['tinh_trang']['doan'], dl['tinh_trang']['r']))), do_mo_ket=0.35,
          nhan_duong='tu_dong')
    nen8 = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(TM, 'nen', 'nen_8_ngap.png'), 'rb').read()).decode()
    svg, thay_stt = lop_ngap(G, *TAM8)
    nd = pd.read_parquet(os.path.join(GOC, 'du_lieu', 'bac', 'ngap_diem.parquet'))
    so_mua = len({s for s, n in thay_stt if n == 'mua'})
    so_trieu = len({s for s, n in thay_stt if n != 'mua'})
    # thẻ mẫu: điểm do mưa gần giữa màn nhất (để thấy đúng đoạn được tô)
    gan = min(((s_, sum(math.hypot(x - 180, y - 470) for x, y in ds) / len(ds)) for (s_, n), ds in thay_stt.items() if n == 'mua'),
              key=lambda t: t[1])[0]
    mau_the = nd[nd['stt'] == gan].iloc[0]
    man8 = (f'<div class="man"><img class="ban-do" src="{nen8}">{svg}<div class="mo-tren"></div>{tt_bar()}'
            f'<div class="the tim">{LOGO.format(c=34)}<span class="chu">Giao tới đâu?</span>'
            f'<div class="o-vuong">{ic("tim", "#14213D", 20)}</div></div>'
            f'<div class="the" style="position:absolute;left:12px;top:120px;width:336px;padding:14px;display:flex;gap:12px">'
            f'<div class="o-vuong" style="background:#DDF1F6">{ic("mua", "#066A84", 20)}</div>'
            f'<div style="flex:1"><div style="font-size:11px;font-weight:600;letter-spacing:.04em;color:#066A84">DỄ NGẬP KHI MƯA</div>'
            f'<div style="font-size:15px;font-weight:500">{mau_the["duong"]}</div>'
            f'<div class="phu">{mau_the["mo_ta"]}</div>'
            f'<div class="chu-nho" style="margin-top:4px">Danh sách điểm nguy cơ ngập PC08, 06/10/2026 · bấm để đóng</div></div></div>'
            f'<div class="tam"><div class="tay"></div><div class="dong gian"><span class="tieu">Kẹt xe quanh bạn</span></div>'
            f'<div class="chu-nho" style="margin-top:10px">Mức = tốc độ lúc này so với lúc đường trống: kẹt dưới 40%, đông 40–75%, thông từ 75%.</div>'
            f'<div class="dong" style="gap:8px;margin-top:12px">'
            f'<span class="chip bat">{ic("mua", "#0E2C86", 18)}Điểm dễ ngập</span>'
            f'<span class="chip bat">{ic("trieu", "#0E2C86", 18)}Triều cường</span></div>'
            f'<div class="chu-nho" style="margin-top:8px;font-size:10px">Bản đồ © OpenStreetMap, OpenFreeMap · Kẹt xe: TomTom · Ngập: PC08</div>'
            f'<div class="thanh-cu-chi"></div></div></div>')

    MAN = [
        ('06 · Tìm điểm giao', f'Bấm ô “Giao tới đâu?”. Gần đây lưu trên máy. Tìm trong {so_muc} địa điểm và đường OSM của vùng bản đồ.', man6),
        ('06 · Đang gõ', f'Gõ “{cau}” không dấu, chưa hết chữ. Khúc khớp in đậm, khoảng cách tính từ vị trí của bạn. Kết quả thật của API.', man6b),
        ('07 · Xin vị trí', 'Thẻ tự vẽ giải thích vì sao cần vị trí, rồi mới gọi hộp thoại quyền của Android.', man7),
        ('07 · Ngoài vùng', 'Vị trí lấy được nhưng nằm ngoài 30 ô TomTom. Số km là vị trí mặc định của máy ảo (Mountain View, Mỹ), tính trên mặt cầu.', man7b),
        ('08 · Lớp điểm dễ ngập', f'Bật hai nút lớp ở trang chủ: {so_mua} điểm do mưa (nét liền), {so_trieu} điểm do triều (nét đứt) trong khung nhìn, '
         'chiếu thật từ danh sách PC08 đã ghép vào đồ thị. Bấm vào đoạn tô để đọc mô tả.', man8),
    ]
    font = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700&display=swap">'
    html = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Né Kẹt · Tìm và vị trí</title>{font}'
            f'<style>{CSS}{CSS_MOI}</style></head><body><div class="hang">'
            + ''.join(f'<div class="o"><div class="ten">{t}</div><div class="mo">{m}</div>{x}</div>' for t, m, x in MAN)
            + '</div></body></html>')
    open(os.path.join(TM, 'man_tim.html'), 'w', encoding='utf-8').write(html)
    print('man_tim.html', round(len(html) / 1e6, 1), 'MB;', 'gần đây:', [x['ten'] for x in gan_day], '; gõ:', [x['ten'] for x in kq])


if __name__ == '__main__':
    main()

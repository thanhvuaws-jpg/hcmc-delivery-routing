"""Dựng 2 tệp HTML để đưa lên Figma (html_to_figma):
  nen_tang.html  — .bang: màu, chữ, thành phần, icon, nguyên tắc
  man_hinh.html  — .o: 5 màn hình 360×800 dp dùng số THẬT (so.json, du_lieu.json) + nền bản đồ vẽ từ đồ thị đề tài
    python dung_html.py <thư mục figma_app>
"""
import base64
import json
import math
import os
import sys

TM = sys.argv[1]
so = json.load(open(os.path.join(TM, 'so.json'), encoding='utf-8'))
d = json.load(open(os.path.join(TM, 'du_lieu.json'), encoding='utf-8'))
vt = json.load(open(os.path.join(TM, 'nen', 'vi_tri.json'), encoding='utf-8'))


def anh(ten):
    return 'data:image/png;base64,' + base64.b64encode(open(os.path.join(TM, 'nen', ten), 'rb').read()).decode()


def so_vn(x, n=1):
    return f'{x:.{n}f}'.replace('.', ',')


def sach(t):          # OSM có chỗ gõ "Ð" (Eth, U+00D0) thay cho "Đ" (U+0110)
    return t.replace('Ð', 'Đ')


def gio_den(phut):
    p = round(17 * 60 + 45 + phut)
    return f'{p // 60:02d}:{p % 60:02d}'


# ───────── icon (24×24, nét 2) ─────────
I = {
    're_phai': '<path d="M7 20v-7a4 4 0 0 1 4-4h8"/><path d="M15 5l4 4-4 4"/>',
    're_trai': '<path d="M17 20v-7a4 4 0 0 0-4-4H5"/><path d="M9 5L5 9l4 4"/>',
    'thang': '<path d="M12 20V5"/><path d="M7 10l5-5 5 5"/>',
    'che_phai': '<path d="M8 20v-5l9-9"/><path d="M10 6h7v7"/>',
    'che_trai': '<path d="M16 20v-5L7 6"/><path d="M14 6H7v7"/>',
    'vong_xoay': '<circle cx="11" cy="10" r="4.2"/><path d="M11 21.5v-7.3"/><path d="M15.2 10h6"/><path d="M18.6 7.2l2.8 2.8-2.8 2.8"/>',
    'den_noi': '<path d="M12 21s-6.5-5.6-6.5-10.5a6.5 6.5 0 0 1 13 0C18.5 15.4 12 21 12 21z"/><circle cx="12" cy="10.5" r="2.3"/>',
    'tim': '<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4.5 4.5"/>',
    'lop': '<path d="M12 3.5l8.5 4.3-8.5 4.3-8.5-4.3z"/><path d="M3.5 12.2l8.5 4.3 8.5-4.3"/><path d="M3.5 16.4l8.5 4.3 8.5-4.3"/>',
    'dinh_vi': '<circle cx="12" cy="12" r="3.2"/><circle cx="12" cy="12" r="7.5"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22"/>',
    'doi_tuyen': '<path d="M4.5 11a7.5 7.5 0 0 1 13.2-4.6"/><path d="M18.5 2.8v4.2h-4.2"/><path d="M19.5 13a7.5 7.5 0 0 1-13.2 4.6"/><path d="M5.5 21.2V17h4.2"/>',
    'dong_ho': '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    'mua': '<path d="M7 15.5a4.5 4.5 0 0 1 .6-9 6 6 0 0 1 11.2 2.2A3.5 3.5 0 0 1 18 15.5z"/><path d="M8.5 18.5l-1 2M12.5 18.5l-1 2M16.5 18.5l-1 2"/>',
    'trieu': '<path d="M3 9c2 0 2-1.5 4.5-1.5S9.5 9 12 9s2.5-1.5 4.5-1.5S19 9 21 9"/><path d="M3 14c2 0 2-1.5 4.5-1.5S9.5 14 12 14s2.5-1.5 4.5-1.5S19 14 21 14"/><path d="M3 19c2 0 2-1.5 4.5-1.5S9.5 19 12 19s2.5-1.5 4.5-1.5S19 19 21 19"/>',
    'dao': '<path d="M8 4v15"/><path d="M4.5 7.5L8 4l3.5 3.5"/><path d="M16 20V5"/><path d="M12.5 16.5L16 20l3.5-3.5"/>',
    'loa': '<path d="M4 9.5h3.5L12 5.5v13l-4.5-4H4z"/><path d="M15.5 9a4 4 0 0 1 0 6"/><path d="M18 6.5a7.5 7.5 0 0 1 0 11"/>',
    'tong_quan': '<path d="M9 4.5L3.5 6.8v12.7L9 17.2l6 2.3 5.5-2.3V4.5L15 6.8z"/><path d="M9 4.5v12.7M15 6.8v12.7"/>',
    'canh_bao': '<path d="M12 4l9 15.5H3z"/><path d="M12 10v4.2"/><path d="M12 17.2v.3"/>',
    'dong_duong': '<circle cx="12" cy="12" r="8.5"/><path d="M7.5 12h9"/>',
    'xe_may': '<circle cx="6" cy="16.5" r="3"/><circle cx="18" cy="16.5" r="3"/><path d="M6 16.5l4-7h4l3 7"/><path d="M13 9.5l1.5-3H17"/>',
    'hem': '<path d="M6 21V9.5L12 4l6 5.5V21"/><path d="M10.5 21v-6h3v6"/>',
    'mui_ten': '<path d="M9 6l6 6-6 6"/>',
}


def ic(ten, mau='currentColor', co=24, net=2):
    return (f'<svg width="{co}" height="{co}" viewBox="0 0 24 24" fill="none" stroke="{mau}" stroke-width="{net}" '
            f'stroke-linecap="round" stroke-linejoin="round">{I[ten]}</svg>')


LOGO = ('<svg width="{c}" height="{c}" viewBox="0 0 40 40"><rect width="40" height="40" rx="11" fill="#14213D"/>'
        '<path d="M11 31c0-7 6-7 9-11s1-9 9-9" fill="none" stroke="#FFFFFF" stroke-width="4.2" stroke-linecap="round"/>'
        '<path d="M11 31c0-7 6-7 9-11s1-9 9-9" fill="none" stroke="#1846C8" stroke-width="1.6" stroke-linecap="round" '
        'stroke-dasharray="0.1 4.4"/><circle cx="29" cy="11" r="3.6" fill="#2E9E5B" stroke="#14213D" stroke-width="1.6"/></svg>')

CSS = """
:root{
 --nen:#F4F1EA; --mat:#FFFFFF; --muc:#14213D; --muc2:#4B5568; --muc3:#858D9E; --vien:#E4DED2; --vien2:#D6CFC1;
 --nhan:#1846C8; --nhan-dam:#0E2C86; --nhan-nhat:#E8EEFC;
 --thong:#2E9E5B; --dong:#E8A23A; --ket:#D23B2E; --dong-duong:#3C3A36;
 --thong-nhat:#E3F2E9; --dong-nhat:#FCF0DB; --ket-nhat:#FBE5E2;
 --font:'Lexend','Segoe UI',system-ui,sans-serif;
}
*{box-sizing:border-box}
body{margin:0;background:#DCD6CA;font-family:var(--font);color:var(--muc);-webkit-font-smoothing:antialiased}
.hang{display:flex;flex-wrap:wrap;gap:56px;padding:56px;align-items:flex-start}
.o{display:flex;flex-direction:column;gap:14px;width:360px}
.o .ten{font-size:13px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;color:#5D564A}
.o .mo{font-size:13px;line-height:1.45;color:#5D564A;min-height:56px}
.man{position:relative;width:360px;height:800px;overflow:hidden;background:var(--nen);border-radius:28px;
 border:1px solid #CFC7B8;box-shadow:0 20px 50px rgba(20,33,61,.18)}
.ban-do{position:absolute;left:0;top:0;width:360px;height:800px}
.tt{position:absolute;left:0;top:0;width:360px;height:30px;display:flex;align-items:center;justify-content:space-between;
 padding:0 20px;font-size:13px;font-weight:500;color:var(--muc);z-index:5}
.tt .p{display:flex;gap:6px;align-items:center}
.mo-tren{position:absolute;left:0;top:0;width:360px;height:120px;background:linear-gradient(180deg,rgba(244,241,234,.96) 0%,rgba(244,241,234,.7) 45%,rgba(244,241,234,0) 100%)}
.thanh-cu-chi{position:absolute;bottom:8px;left:132px;width:96px;height:4px;border-radius:2px;background:var(--muc);opacity:.85}
.the{background:var(--mat);border-radius:18px;box-shadow:0 6px 20px rgba(20,33,61,.13);border:1px solid rgba(20,33,61,.06)}
.tim{position:absolute;left:12px;top:38px;width:336px;height:54px;display:flex;align-items:center;gap:12px;padding:0 8px 0 10px}
.tim .chu{flex:1;font-size:16px;color:var(--muc3)}
.nut-tron{width:46px;height:46px;border-radius:15px;background:var(--mat);display:flex;align-items:center;justify-content:center;
 color:var(--muc);box-shadow:0 4px 14px rgba(20,33,61,.14);border:1px solid rgba(20,33,61,.06)}
.chip-moi{position:absolute;left:12px;top:100px;display:flex;align-items:center;gap:8px;height:30px;padding:0 12px;border-radius:15px;
 background:rgba(255,255,255,.94);font-size:12px;color:var(--muc2);border:1px solid rgba(20,33,61,.08)}
.cham{width:8px;height:8px;border-radius:4px;display:inline-block;flex:none}
.tam{position:absolute;left:0;bottom:0;width:360px;background:var(--mat);border-radius:26px 26px 0 0;
 box-shadow:0 -8px 28px rgba(20,33,61,.14);padding:10px 16px 30px}
.tay{width:40px;height:4px;border-radius:2px;background:var(--vien2);margin:0 auto 12px}
.tieu{font-size:19px;font-weight:600;letter-spacing:-.01em}
.phu{font-size:13px;color:var(--muc2);line-height:1.45}
.chu-nho{font-size:11.5px;color:var(--muc3);line-height:1.45}
.dong{display:flex;align-items:center}
.gian{justify-content:space-between}
.phan-doan{display:flex;background:var(--nen);border-radius:14px;padding:4px;gap:4px;margin-top:12px}
.phan-doan div{flex:1;height:38px;border-radius:11px;display:flex;align-items:center;justify-content:center;font-size:14px;
 font-weight:500;color:var(--muc2)}
.phan-doan .bat{background:var(--muc);color:#fff}
.thanh-muc{display:flex;gap:2px;height:14px;margin-top:14px}
.thanh-muc div{height:14px}
.chu-muc{display:flex;gap:16px;margin-top:10px;font-size:13px;color:var(--muc2)}
.chu-muc b{color:var(--muc);font-weight:600}
.chip{display:inline-flex;align-items:center;gap:6px;height:34px;padding:0 13px;border-radius:17px;border:1px solid var(--vien2);
 font-size:13px;color:var(--muc2);background:var(--mat);white-space:nowrap}
.chip.bat{background:var(--nhan-nhat);border-color:#BCCBF3;color:var(--nhan-dam)}
.nut{height:54px;border-radius:16px;display:flex;align-items:center;justify-content:center;gap:10px;font-size:16px;font-weight:600}
.nut.chinh{background:var(--nhan);color:#fff;box-shadow:0 6px 16px rgba(24,70,200,.32)}
.nut.phu2{background:var(--mat);color:var(--muc);border:1.5px solid var(--vien2)}
.nut.toi{background:var(--muc);color:#fff}
.the-pa{border:1.5px solid var(--vien);border-radius:16px;padding:10px 14px;background:var(--mat)}
.the-pa.chon{border:2px solid var(--nhan);background:#FBFCFF}
.so-lon{font-size:26px;font-weight:600;letter-spacing:-.02em}
.nhan-dx{font-size:11px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:#fff;background:var(--nhan);
 padding:3px 8px;border-radius:6px}
.the-nho{display:inline-flex;align-items:center;gap:5px;height:26px;padding:0 9px;border-radius:8px;font-size:12px;
 background:var(--nen);color:var(--muc2)}
.the-nho.ket{background:var(--ket-nhat);color:#9E2418}
.bong{position:absolute;padding:5px 9px;border-radius:10px;font-size:12.5px;font-weight:600;white-space:nowrap;
 box-shadow:0 3px 10px rgba(20,33,61,.2)}
.chi-duong{position:absolute;left:10px;top:36px;width:340px;border-radius:22px;background:var(--muc);color:#fff;overflow:hidden;
 box-shadow:0 10px 28px rgba(20,33,61,.35)}
.chi-duong .tren{display:flex;gap:14px;padding:16px 16px 14px;align-items:center}
.o-mui-ten{width:64px;height:64px;border-radius:18px;background:var(--nhan);display:flex;align-items:center;justify-content:center;flex:none}
.chi-duong .duoi{display:flex;gap:10px;align-items:center;padding:11px 16px;background:#0B1730;font-size:13.5px;color:#C9D1E3}
.dai-tt{display:flex;height:10px;gap:2px;border-radius:5px;overflow:hidden}
.bang{background:#FBF9F4;border-radius:24px;padding:36px;width:1180px;border:1px solid #D8D0C1}
.bang h2{margin:0 0 6px;font-size:28px;font-weight:600;letter-spacing:-.02em}
.bang .gt{font-size:14px;color:var(--muc2);margin-bottom:26px;max-width:760px;line-height:1.5}
.luoi{display:grid;gap:16px}
.mau{border-radius:16px;overflow:hidden;border:1px solid var(--vien);background:#fff}
.mau .o-mau{height:84px}
.mau .tt-mau{padding:10px 12px}
.mau b{display:block;font-size:14px;font-weight:600}
.mau span{font-size:12px;color:var(--muc2)}
.nhom-tieu{font-size:12px;font-weight:600;letter-spacing:.07em;text-transform:uppercase;color:var(--muc3);margin:22px 0 10px}
"""


def tt_bar(toi=False):
    m = '#FFFFFF' if toi else 'var(--muc)'
    return (f'<div class="tt" style="color:{m}"><span>17:45</span><span class="p">'
            f'<svg width="17" height="12" viewBox="0 0 17 12"><rect x="0" y="8" width="3" height="4" rx="1" fill="{m}"/><rect x="4.5" y="5.5" width="3" height="6.5" rx="1" fill="{m}"/><rect x="9" y="3" width="3" height="9" rx="1" fill="{m}"/><rect x="13.5" y="0" width="3" height="12" rx="1" fill="{m}"/></svg>'
            f'<svg width="16" height="12" viewBox="0 0 16 12"><path d="M8 11.5L.8 4.2a10.2 10.2 0 0 1 14.4 0z" fill="{m}"/></svg>'
            f'<svg width="24" height="12" viewBox="0 0 24 12"><rect x=".6" y=".6" width="20" height="10.8" rx="3" fill="none" stroke="{m}" stroke-width="1.2"/><rect x="2.4" y="2.4" width="13" height="7.2" rx="1.6" fill="{m}"/><rect x="21.6" y="4" width="1.8" height="4" rx=".9" fill="{m}"/></svg>'
            '</span></div>')


def thanh_muc(t, rong=328):
    """Thanh xếp chồng kẹt / đông / thông (2 px khe), kèm chữ."""
    ds = [('ket', t['ket'], 'Kẹt'), ('dong', t['dong'], 'Đông'), ('thong', t['thong'], 'Thông')]
    tong = sum(x[1] for x in ds)
    o = ''.join(f'<div style="width:{(rong - 4) * v / tong:.1f}px;background:var(--{k});'
                f'border-radius:{"7px 0 0 7px" if i == 0 else "0 7px 7px 0" if i == 2 else "0"}"></div>'
                for i, (k, v, _) in enumerate(ds))
    c = ''.join(f'<span class="dong" style="gap:6px"><i class="cham" style="background:var(--{k})"></i>{ten} <b>{round(v)}%</b></span>'
                for k, v, ten in ds)
    return f'<div class="thanh-muc">{o}</div><div class="chu-muc">{c}</div>'


# ───────── Màn 1, 5: bản đồ kẹt xe ─────────
k = so['khung_trang_chu']


def man_ban_do(bay_gio):
    t = k['bay_gio'] if bay_gio else k['sau_30']
    seg = ''.join(f'<div class="{"bat" if (bay_gio and i == 0) or (not bay_gio and i == 2) else ""}">{x}</div>'
                  for i, x in enumerate(['Bây giờ', '15 phút', '30 phút', '60 phút']))
    if bay_gio:
        dau = (f'<div class="dong gian"><span class="tieu">Kẹt xe quanh bạn</span>'
               f'<span class="phu">{so_vn(t["km"], 0)} km đường chính</span></div>')
        giua = thanh_muc(t)
        cuoi = ('<div class="chu-nho" style="margin-top:12px">Mức = tốc độ lúc này so với lúc đường trống: '
                'kẹt dưới 40%, đông 40–75%, thông từ 75%.</div>'
                f'<div class="dong" style="gap:8px;margin-top:14px">'
                f'<span class="chip">{ic("mua", "#4B5568", 18)}Điểm dễ ngập</span>'
                f'<span class="chip">{ic("trieu", "#4B5568", 18)}Triều cường</span></div>')
        chip = ('<div class="chip-moi"><i class="cham" style="background:var(--thong)"></i>'
                'TomTom lúc 17:45 · cập nhật 5 phút/lần</div>')
    else:
        b = k['bay_gio']
        dau = ('<div class="dong gian"><span class="tieu">Dự báo 18:00–18:15</span>'
               '<span class="the-nho" style="background:var(--nhan-nhat);color:var(--nhan-dam)">GBM + hồ sơ</span></div>'
               '<div class="phu" style="margin-top:4px">Tính từ khung 17:30–17:45, dữ liệu có tới lúc đó</div>')
        giua = thanh_muc(t)
        so_sanh = ''.join(
            f'<div style="flex:1;padding:10px 12px;border-radius:12px;background:var(--nen)">'
            f'<div class="chu-nho">{ten}</div><div style="font-size:14px;font-weight:600;margin-top:2px;white-space:nowrap">'
            f'{round(b[kk])}% <span style="color:var(--muc3);font-weight:400">→</span> {round(t[kk])}%</div></div>'
            for kk, ten in (('ket', 'Kẹt'), ('dong', 'Đông'), ('thong', 'Thông')))
        cuoi = (f'<div class="dong" style="gap:8px;margin-top:12px">{so_sanh}</div>'
                '<div class="chu-nho" style="margin-top:10px">Sai số trung bình khi chấm trên tuần dữ liệu mới (13–20/11): '
                '6,0 điểm % ở tầm 30 phút.</div>')
        chip = ('<div class="chip-moi" style="background:var(--nhan);color:#fff;border-color:var(--nhan)">'
                f'{ic("dong_ho", "#FFFFFF", 16)}Đang xem dự báo · 30 phút nữa</div>')
    return (f'<div class="man"><img class="ban-do" src="{anh("nen_1_bay_gio.png" if bay_gio else "nen_5_du_bao_30.png")}">'
            f'<div class="mo-tren"></div>{tt_bar()}'
            f'<div class="the tim">{LOGO.format(c=34)}<span class="chu">Giao tới đâu?</span>'
            f'<div style="width:40px;height:40px;border-radius:12px;background:var(--nen);display:flex;align-items:center;justify-content:center">{ic("tim", "#14213D", 20)}</div></div>'
            f'{chip}'
            f'<div style="position:absolute;right:12px;top:146px;display:flex;flex-direction:column;gap:10px">'
            f'<div class="nut-tron">{ic("lop", "#14213D", 22)}</div></div>'
            f'<div style="position:absolute;right:12px;bottom:{298 if bay_gio else 342}px"><div class="nut-tron">{ic("dinh_vi", "#1846C8", 22)}</div></div>'
            f'<div class="tam"><div class="tay"></div>{dau}<div class="phan-doan">{seg}</div>{giua}{cuoi}'
            f'<div class="thanh-cu-chi"></div></div></div>')


# ───────── Màn 2: chọn tuyến ─────────
pa = so['phuong_an']
lat_c, lon_c = (d['di'][0] + d['den'][0]) / 2, (d['di'][1] + d['den'][1]) / 2


def khung(tam_lat, tam_lon, rong_m, W=360, H=800):
    kx = 111320 * math.cos(math.radians(tam_lat))
    return (tam_lon - rong_m / kx / 2, tam_lon + rong_m / kx / 2,
            tam_lat - rong_m * H / W / 110574 / 2, tam_lat + rong_m * H / W / 110574 / 2)


K2 = khung(lat_c - 0.024, lon_c, 5000)      # phải trùng k2 trong ve_ban_do.py


def chieu(p, K):
    x0, x1, y0, y1 = K
    return (p[1] - x0) / (x1 - x0) * 360, (y1 - p[0]) / (y1 - y0) * 800


def bong_tuyen(ten, phan, chon):
    td = d['tuyen']['phuong_an'][ten]['toa_do']
    x, y = chieu(td[int(len(td) * phan)], K2)
    nen, chu = ('var(--nhan)', '#fff') if chon else ('#fff', 'var(--muc)')
    return (f'<div class="bong" style="left:{x - 34:.0f}px;top:{y - 40:.0f}px;background:{nen};color:{chu}">'
            f'{so_vn(pa[ten]["phut"])} phút</div>')


def the_pa(ten, nhan, chon, ghi=''):
    p = pa[ten]
    if chon:
        return (f'<div class="the-pa chon"><div class="dong gian"><div class="dong" style="gap:8px">'
                f'<span style="font-size:16px;font-weight:600">{nhan}</span><span class="nhan-dx">Đề xuất</span></div>'
                f'<span class="so-lon" style="color:var(--nhan)">{so_vn(p["phut"])}<span style="font-size:14px;font-weight:500"> phút</span></span></div>'
                f'<div class="phu" style="margin-top:2px">{so_vn(p["km"])} km · đến khoảng {gio_den(p["phut"])}</div>'
                f'<div class="dong" style="gap:6px;margin-top:10px;flex-wrap:wrap">'
                f'<span class="the-nho ket"><i class="cham" style="background:var(--ket)"></i>{so_vn(p["km_ket"])} km đang kẹt</span>'
                f'<span class="the-nho">{p["re_trai_lon"]} lần rẽ trái lớn</span>'
                f'<span class="the-nho">{ic("hem", "#4B5568", 14)}{p["so_hem"]} hẻm</span></div>'
                f'<div class="chu-nho" style="margin-top:7px">{ghi}</div></div>')
    return (f'<div class="the-pa"><div class="dong gian"><div><div style="font-size:15px;font-weight:600">{nhan}</div>'
            f'<div class="phu">{so_vn(p["km"])} km · {so_vn(p["km_ket"])} km kẹt · {p["re_trai_lon"]} lần rẽ trái lớn</div></div>'
            f'<span style="font-size:20px;font-weight:600">{so_vn(p["phut"])}<span style="font-size:13px;font-weight:500;color:var(--muc2)"> phút</span></span></div></div>')


hon = round(pa['toi_uu']['phut'] - pa['nhanh_nhat']['phut'], 1)
bot = pa['nhanh_nhat']['re_trai_lon'] - pa['toi_uu']['re_trai_lon']
man2 = (f'<div class="man"><img class="ban-do" src="{anh("nen_2_chon_tuyen.png")}"><div class="mo-tren"></div>{tt_bar()}'
        f'<div class="the" style="position:absolute;left:12px;top:36px;width:336px;padding:12px 12px 12px 14px">'
        f'<div class="dong" style="gap:12px"><div style="display:flex;flex-direction:column;align-items:center;gap:3px;padding-top:2px">'
        f'<i class="cham" style="width:10px;height:10px;border-radius:5px;border:2.5px solid var(--muc);background:#fff"></i>'
        f'<i style="width:2px;height:22px;background:var(--vien2)"></i>'
        f'<i class="cham" style="width:10px;height:10px;border-radius:5px;background:var(--ket)"></i></div>'
        f'<div style="flex:1"><div style="font-size:15px;font-weight:500;height:26px">Chợ Bến Thành</div>'
        f'<div style="height:1px;background:var(--vien);margin:4px 0 6px"></div>'
        f'<div style="font-size:15px;font-weight:500">ĐH Bách khoa, Q.10</div></div>'
        f'<div class="nut-tron" style="width:40px;height:40px;box-shadow:none;background:var(--nen)">{ic("dao", "#14213D", 20)}</div></div>'
        f'<div class="dong" style="gap:6px;margin-top:10px">'
        f'<span class="chip bat" style="height:30px;padding:0 11px">{ic("dong_ho", "#0E2C86", 16)}17:45 · T4</span>'
        f'<span class="chip" style="height:30px;padding:0 10px;gap:5px">{ic("mua", "#4B5568", 16)}Không mưa</span>'
        f'<span class="chip" style="height:30px;padding:0 10px;gap:5px">{ic("trieu", "#4B5568", 16)}Triều tắt</span></div></div>'
        + bong_tuyen('ngan_nhat', 0.42, False) + bong_tuyen('nhanh_nhat', 0.62, False) + bong_tuyen('toi_uu', 0.80, True) +
        f'<div class="tam" style="padding-bottom:28px"><div class="tay"></div>'
        f'<div class="dong gian" style="margin-bottom:10px"><span class="tieu">3 cách đi</span>'
        f'<span class="phu">Theo kẹt xe lúc 17:45</span></div>'
        f'<div style="display:flex;flex-direction:column;gap:8px">'
        + the_pa('toi_uu', 'Tối ưu', True, f'Chậm hơn “Nhanh nhất” {so_vn(hon)} phút nhưng bớt {bot} lần rẽ trái qua đường lớn.')
        + the_pa('nhanh_nhat', 'Nhanh nhất', False) + the_pa('ngan_nhat', 'Ngắn nhất', False) +
        f'</div><div class="nut chinh" style="margin-top:10px;height:52px">{ic("xe_may", "#FFFFFF", 22)}Bắt đầu đi</div>'
        f'<div class="thanh-cu-chi"></div></div></div>')

# ───────── Màn 3: dẫn đường ─────────
dd = d['dan_duong']
sd = so['dan_duong']
b1, b2 = sd['buoc_toi']
i0 = vt['canh_i']


def mau_r(r):
    return 'var(--thong)' if r is None or r >= 75 else 'var(--dong)' if r >= 40 else 'var(--ket)'


# dải tình trạng phía trước: gộp các cạnh liền nhau cùng màu
khoi = []
for a, r in zip(dd['dai'][i0:], dd['r'][i0:]):
    m = mau_r(r)
    if khoi and khoi[-1][0] == m:
        khoi[-1][1] += a
    else:
        khoi.append([m, a])
tong = sum(x[1] for x in khoi)
khoi = [x for x in khoi if x[1] / tong * 320 >= 1.2]
tong = sum(x[1] for x in khoi)
dai_tt = ''.join(f'<div style="flex:{x[1] / tong:.4f};background:{x[0]}"></div>' for x in khoi)
kt = sd['ket_phia_truoc'][0]
man3 = (f'<div class="man"><img class="ban-do" src="{anh("nen_3_dan_duong.png")}">'
        f'<div style="position:absolute;left:0;top:0;width:360px;height:30px;background:var(--muc)"></div>{tt_bar(True)}'
        f'<div class="chi-duong" style="top:34px"><div class="tren"><div class="o-mui-ten">{ic("re_phai", "#FFFFFF", 40, 2.6)}</div>'
        f'<div><div style="font-size:34px;font-weight:600;letter-spacing:-.02em;line-height:1">{b1["con_m"]} m</div>'
        f'<div style="font-size:17px;font-weight:500;margin-top:6px;line-height:1.3">Rẽ phải vào {sach(b1["ten"])}</div></div></div>'
        f'<div class="duoi">{ic("re_trai", "#C9D1E3", 18)}<span>Rồi rẽ trái vào {sach(b2["ten"])}</span>'
        f'<span style="margin-left:auto;color:#8FA0C4;white-space:nowrap;flex:none">{b2["con_m"] - b1["con_m"]} m</span></div></div>'
        f'<div style="position:absolute;left:10px;top:194px;display:flex;align-items:center;gap:8px;height:34px;padding:0 12px;'
        f'border-radius:17px;background:var(--ket-nhat);color:#9E2418;font-size:13px;font-weight:500;border:1px solid #F0C3BD">'
        f'{ic("canh_bao", "#D23B2E", 16)}Kẹt phía trước: sau {so_vn(kt[0] / 1000)} km, dài {round(kt[1], -1):.0f} m</div>'
        f'<div style="position:absolute;right:12px;top:248px;display:flex;flex-direction:column;gap:10px">'
        f'<div class="nut-tron">{ic("loa", "#14213D", 22)}</div><div class="nut-tron">{ic("tong_quan", "#14213D", 22)}</div></div>'
        f'<div class="tam" style="padding:10px 16px 28px"><div class="tay"></div>'
        f'<div class="dong gian"><div><div style="font-size:30px;font-weight:600;letter-spacing:-.02em">{gio_den(sum(dd["du_kien"]) / 60)}</div>'
        f'<div class="phu">đến nơi · còn {so_vn(sd["con_lai_phut"])} phút · {so_vn(sd["con_lai_m"] / 1000)} km</div></div>'
        f'<div class="nut phu2" style="width:108px;height:48px;font-size:15px">Kết thúc</div></div>'
        f'<div class="chu-nho" style="margin:14px 0 6px">Phía trước {so_vn(sd["con_lai_m"] / 1000)} km</div>'
        f'<div class="dai-tt">{dai_tt}</div>'
        f'<div class="dong gian chu-nho" style="margin-top:6px"><span>Bạn đang ở đây</span><span>ĐH Bách khoa</span></div>'
        f'<div class="dong" style="gap:8px;margin-top:12px;padding:10px 12px;border-radius:12px;background:var(--nen)">'
        f'{ic("doi_tuyen", "#1846C8", 18)}<span class="phu">Mỗi lần chụp mới (5 phút) sẽ kiểm tra lại đường phía trước</span></div>'
        f'<div class="thanh-cu-chi"></div></div></div>')

# ───────── Màn 4: đổi tuyến giữa đường ─────────
dt = so['doi_tuyen']
b4 = json.load(open(os.path.join(TM, 'doi_tuyen.json'), encoding='utf-8'))[0]['dan_duong']['buoc'][1]
b4['kieu'] = {'che_phai': 'che_phai', 'che_trai': 'che_trai', 're_phai': 're_phai', 're_trai': 're_trai'}.get(b4['kieu'], 'thang')
man4 = (f'<div class="man"><img class="ban-do" src="{anh("nen_4_doi_tuyen.png")}">'
        f'<div style="position:absolute;left:0;top:0;width:360px;height:30px;background:var(--muc)"></div>{tt_bar(True)}'
        f'<div class="chi-duong" style="top:34px"><div class="tren" style="padding:12px 16px">'
        f'<div class="o-mui-ten" style="width:48px;height:48px;border-radius:14px">{ic(b4["kieu"], "#FFFFFF", 28, 2.6)}</div>'
        f'<div><div style="font-size:22px;font-weight:600">{round(b4["tai_m"], -1):.0f} m</div>'
        f'<div style="font-size:15px;color:#C9D1E3">{sach(b4["chu"])}</div></div></div>'
        f'<div class="duoi" style="padding:9px 16px">Đang đi trên Lê Lai</div></div>'
        f'<div class="dong" style="position:absolute;left:12px;top:132px;gap:8px">'
        f'<span class="chip" style="height:30px"><svg width="22" height="6"><line x1="1" y1="3" x2="21" y2="3" stroke="#1846C8" stroke-width="4" stroke-linecap="round"/></svg>Đường mới</span>'
        f'<span class="chip" style="height:30px"><svg width="22" height="6"><line x1="1" y1="3" x2="21" y2="3" stroke="#9AA2B1" stroke-width="3" stroke-dasharray="4 3"/></svg>Đường đang đi</span></div>'
        f'<div class="tam" style="padding-bottom:28px"><div class="tay"></div>'
        f'<div class="dong" style="gap:12px"><div style="width:44px;height:44px;border-radius:14px;background:var(--nhan-nhat);'
        f'display:flex;align-items:center;justify-content:center">{ic("doi_tuyen", "#1846C8", 24)}</div>'
        f'<div><div class="tieu">Có đường nhanh hơn</div><div class="phu">Theo lần chụp {dt["luc"]} · sau khi đi {dt["da_di_m"]} m</div></div></div>'
        f'<div style="display:flex;flex-direction:column;gap:8px;margin-top:14px">'
        f'<div class="the-pa chon dong gian" style="padding:12px 14px"><div><div style="font-size:15px;font-weight:600">Đường mới</div>'
        f'<div class="phu">{so_vn(dt["km_moi"])} km còn lại</div></div><div style="text-align:right">'
        f'<div style="font-size:22px;font-weight:600;color:var(--nhan)">{so_vn(dt["phut_moi"])} phút</div>'
        f'<div class="chu-nho" style="color:var(--thong);font-weight:600">nhanh hơn {dt["giay_do"]} giây</div></div></div>'
        f'<div class="the-pa dong gian" style="padding:12px 14px"><div><div style="font-size:15px;font-weight:600">Đường đang đi</div>'
        f'<div class="phu">giữ nguyên</div></div><div style="font-size:18px;font-weight:600;color:var(--muc2)">{so_vn(dt["phut_cu"])} phút</div></div></div>'
        f'<div class="dong" style="gap:8px;margin-top:14px"><div class="nut phu2" style="flex:1">Giữ đường cũ</div>'
        f'<div class="nut chinh" style="flex:1.4">Đổi đường</div></div>'
        f'<div class="chu-nho" style="margin-top:10px;text-align:center">Bạn chọn thì mới đổi. Chỉ báo khi đỡ được từ 1 phút chi phí (QĐ-013).</div>'
        f'<div class="thanh-cu-chi"></div></div></div>')

MAN = [
    ('01 · Bản đồ kẹt xe', 'Trang chủ: mức kẹt các đường chính lúc 17:45 thứ Tư 25/11 (TomTom thật). Tỉ lệ kẹt / đông / thông tính theo chiều dài đường trong khung nhìn.', man_ban_do(True)),
    ('02 · Chọn tuyến', 'Chợ Bến Thành → ĐH Bách khoa lúc 17:45. Ba phương án do API /tuyen trả về; số phút, km kẹt, số lần rẽ trái qua đường lớn, số hẻm là số thật.', man2),
    ('03 · Dẫn đường', 'Đang đi tuyến Tối ưu, đã qua 2,1 km. Lệnh rẽ lấy từ /dan-duong; dải màu dưới là tình trạng từng đoạn phía trước.', man3),
    ('04 · Đổi tuyến giữa đường', f'Lần đổi tuyến thật do /tinh-lai trả: tới lần chụp {dt["luc"]}, đường mới {so_vn(dt["phut_moi"])} phút so với {so_vn(dt["phut_cu"])} phút.', man4),
    ('05 · Dự báo 30 phút', 'Cùng khung nhìn với màn 01 nhưng tô theo dự báo GBM + hồ sơ cho khung 18:00–18:15 (/du-bao).', man_ban_do(False)),
]
font = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700&display=swap">'
html = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Né Kẹt · Màn hình</title>{font}<style>{CSS}</style></head>'
        f'<body><div class="hang">' + ''.join(f'<div class="o"><div class="ten">{t}</div><div class="mo">{m}</div>{x}</div>' for t, m, x in MAN)
        + '</div></body></html>')
open(os.path.join(TM, 'man_hinh.html'), 'w', encoding='utf-8').write(html)
print('man_hinh.html', round(len(html) / 1e6, 1), 'MB')

# ───────── Trang nền tảng ─────────


def o_mau(ten, ma, dung, chu_trang=False):
    return (f'<div class="mau"><div class="o-mau" style="background:{ma}"></div><div class="tt-mau"><b>{ten}</b>'
            f'<span>{ma} · {dung}</span></div></div>')


mau = (f'<div class="bang"><div class="dong" style="gap:16px;margin-bottom:18px">{LOGO.format(c=56)}<div>'
       f'<h2>Né Kẹt — nền tảng giao diện</h2><div class="gt" style="margin:0">App dẫn đường xe máy né kẹt cho người giao hàng ở TP.HCM. '
       f'Phong cách sáng, nền ngà, một màu nhấn xanh đậm; ba màu kẹt / đông / thông CHỈ dùng cho tình trạng đường.</div></div></div>'
       '<div class="nhom-tieu">Nền và chữ</div><div class="luoi" style="grid-template-columns:repeat(6,1fr)">'
       + o_mau('Nền', '#F4F1EA', 'nền app, khay') + o_mau('Mặt', '#FFFFFF', 'thẻ, bảng') + o_mau('Viền', '#E4DED2', 'đường kẻ')
       + o_mau('Mực', '#14213D', 'chữ chính, thanh chỉ đường') + o_mau('Mực phụ', '#4B5568', 'chữ phụ') + o_mau('Mực mờ', '#858D9E', 'chú thích')
       + '</div><div class="nhom-tieu">Màu nhấn và tuyến</div><div class="luoi" style="grid-template-columns:repeat(6,1fr)">'
       + o_mau('Nhấn', '#1846C8', 'nút chính, tuyến chọn') + o_mau('Nhấn đậm', '#0E2C86', 'viền tuyến, chữ trên nền nhạt')
       + o_mau('Nhấn nhạt', '#E8EEFC', 'nền chip đang bật') + o_mau('Tuyến khác', '#8E97A8', 'phương án chưa chọn')
       + o_mau('Tuyến cũ', '#9AA2B1', 'nét đứt khi đổi tuyến') + o_mau('Bản đồ', '#ECE8DF', 'đất; đường trắng')
       + '</div><div class="nhom-tieu">Tình trạng đường (theo % tốc độ lúc đường trống)</div>'
       '<div class="luoi" style="grid-template-columns:repeat(4,1fr)">'
       + o_mau('Thông', '#2E9E5B', 'từ 75%') + o_mau('Đông', '#E8A23A', '40% – dưới 75%') + o_mau('Kẹt', '#D23B2E', 'dưới 40%')
       + o_mau('Đường đóng', '#3C3A36', 'TomTom báo đóng; cấm đi')
       + '</div><div class="gt" style="margin:16px 0 0">Ba màu này luôn đi kèm chữ (Kẹt / Đông / Thông) hoặc vị trí trên dải, '
       'không để người mù màu phải đoán. Không dùng xanh lá / đỏ cho nút hay thông báo khác.</div></div>')

chu = ('<div class="bang"><h2>Chữ — Lexend</h2><div class="gt">Lexend có đủ dấu tiếng Việt, nét mở, dễ đọc khi liếc nhanh '
       'lúc đang chạy xe. Khác bộ Be Vietnam Pro / Baloo 2 của đồ án. Số dùng dấu phẩy thập phân kiểu Việt (23,9 phút).</div>'
       '<div style="display:flex;flex-direction:column;gap:18px">'
       + ''.join(f'<div class="dong" style="gap:28px;border-bottom:1px solid var(--vien);padding-bottom:14px">'
                 f'<div style="width:190px" class="phu">{ten}<br><span class="chu-nho">{spec}</span></div>'
                 f'<div style="{css}">{mau_chu}</div></div>'
                 for ten, spec, css, mau_chu in [
                     ('Khoảng cách rẽ', '34 / 600 / −2%', 'font-size:34px;font-weight:600;letter-spacing:-.02em', '50 m'),
                     ('Số lớn', '26 / 600 / −2%', 'font-size:26px;font-weight:600;letter-spacing:-.02em', '23,9 phút · đến 18:09'),
                     ('Tiêu đề', '19 / 600', 'font-size:19px;font-weight:600', 'Có đường nhanh hơn'),
                     ('Lệnh chỉ đường', '17 / 500', 'font-size:17px;font-weight:500', 'Rẽ phải vào Hẻm 21 Nguyễn Thiện Thuật'),
                     ('Thân', '15 / 400–500', 'font-size:15px', 'Chợ Bến Thành → ĐH Bách khoa · 268 Lý Thường Kiệt'),
                     ('Phụ', '13 / 400', 'font-size:13px;color:var(--muc2)', '6,2 km · 1,2 km đang kẹt · 1 lần rẽ trái qua đường lớn'),
                     ('Chú thích', '11,5 / 400', 'font-size:11.5px;color:var(--muc3)', 'Sai số trung bình khi chấm trên tuần dữ liệu mới: 6,0 điểm %'),
                     ('Nhãn', '11 / 600 / IN HOA +4%', 'font-size:11px;font-weight:600;letter-spacing:.04em;text-transform:uppercase', 'Đề xuất')])
       + '</div></div>')

icons = ('<div class="bang"><h2>Icon</h2><div class="gt">Nét 2 px trên lưới 24, đầu tròn. Mũi tên rẽ theo đúng các kiểu '
         'mà /dan-duong trả (re_trai, re_phai, che_trai, che_phai, di_thang, vong_xoay, ra_vong_xoay, den_noi).</div>'
         '<div class="luoi" style="grid-template-columns:repeat(8,1fr)">'
         + ''.join(f'<div style="display:flex;flex-direction:column;align-items:center;gap:8px;padding:16px 6px;border-radius:14px;'
                   f'background:#fff;border:1px solid var(--vien)">{ic(k_, "#14213D", 30)}<span class="chu-nho" style="text-align:center">{t}</span></div>'
                   for k_, t in [('re_trai', 'Rẽ trái'), ('re_phai', 'Rẽ phải'), ('che_trai', 'Chếch trái'), ('che_phai', 'Chếch phải'),
                                 ('thang', 'Đi thẳng'), ('vong_xoay', 'Vòng xoay'), ('den_noi', 'Đến nơi'), ('doi_tuyen', 'Đổi tuyến'),
                                 ('tim', 'Tìm'), ('lop', 'Lớp bản đồ'), ('dinh_vi', 'Vị trí'), ('dong_ho', 'Giờ đi'),
                                 ('mua', 'Mưa / ngập'), ('trieu', 'Triều cường'), ('canh_bao', 'Kẹt phía trước'), ('dong_duong', 'Đường đóng'),
                                 ('dao', 'Đảo điểm'), ('loa', 'Giọng nói'), ('tong_quan', 'Tổng quan'), ('xe_may', 'Bắt đầu đi'),
                                 ('hem', 'Hẻm')])
         + '</div></div>')

nut = ('<div class="bang"><h2>Thành phần</h2><div class="gt">Nút chính cao 54 dp, nút phụ tối thiểu 48 dp, chạm được khi đeo găng. '
       'Không dùng hộp thoại / Toast mặc định của Android: mọi thông báo là thẻ hoặc khay tự vẽ như dưới đây.</div>'
       '<div style="display:grid;grid-template-columns:360px 360px 360px;gap:24px">'
       '<div style="display:flex;flex-direction:column;gap:12px"><div class="nhom-tieu" style="margin:0">Nút</div>'
       f'<div class="nut chinh">{ic("xe_may", "#FFFFFF", 22)}Bắt đầu đi</div><div class="nut phu2">Giữ đường cũ</div>'
       '<div class="nut toi">Xem 3 cách đi</div>'
       '<div class="nhom-tieu" style="margin:8px 0 0">Chọn thời điểm</div>'
       '<div class="phan-doan" style="margin:0;background:#EFEBE2"><div class="bat">Bây giờ</div><div>15 phút</div><div>30 phút</div><div>60 phút</div></div>'
       '<div class="nhom-tieu" style="margin:8px 0 0">Chip</div><div class="dong" style="gap:8px;flex-wrap:wrap">'
       f'<span class="chip bat">{ic("dong_ho", "#0E2C86", 16)}Đi lúc 17:45 · T4</span><span class="chip">{ic("mua", "#4B5568", 16)}Mưa 5 mm/h</span>'
       f'<span class="chip">{ic("trieu", "#4B5568", 16)}Triều cường</span>'
       '<span class="chip-moi" style="position:static"><i class="cham" style="background:var(--thong)"></i>TomTom lúc 17:45 · 5 phút/lần</span>'
       '<span class="chip-moi" style="position:static"><i class="cham" style="background:var(--dong)"></i>Dữ liệu cũ 25 phút — số có thể lệch</span></div>'
       '<div class="nhom-tieu" style="margin:8px 0 0">Dải mức kẹt</div>' + thanh_muc(k['bay_gio'], 360) + '</div>'
       '<div style="display:flex;flex-direction:column;gap:12px"><div class="nhom-tieu" style="margin:0">Thẻ phương án</div>'
       + the_pa('toi_uu', 'Tối ưu', True, f'Chậm hơn “Nhanh nhất” {so_vn(hon)} phút nhưng bớt {bot} lần rẽ trái qua đường lớn.')
       + the_pa('nhanh_nhat', 'Nhanh nhất', False)
       + '<div class="nhom-tieu" style="margin:8px 0 0">Bóng trên tuyến</div><div class="dong" style="gap:10px">'
       '<span class="bong" style="position:static;background:var(--nhan);color:#fff">23,9 phút</span>'
       '<span class="bong" style="position:static;background:#fff;color:var(--muc)">23,1 phút</span></div>'
       '<div class="nhom-tieu" style="margin:8px 0 0">Cảnh báo phía trước</div>'
       f'<div class="dong" style="gap:8px;height:34px;padding:0 12px;border-radius:17px;background:var(--ket-nhat);color:#9E2418;font-size:13px;font-weight:500;border:1px solid #F0C3BD;width:fit-content">'
       f'{ic("canh_bao", "#D23B2E", 16)}Kẹt phía trước: sau 1,4 km, dài 320 m</div>'
       f'<div class="dong" style="gap:8px;height:34px;padding:0 12px;border-radius:17px;background:#ECEAE6;color:#3C3A36;font-size:13px;font-weight:500;border:1px solid #CFCBC3;width:fit-content">'
       f'{ic("dong_duong", "#3C3A36", 16)}Đường phía trước vừa đóng — đã đổi tuyến</div></div>'
       '<div style="display:flex;flex-direction:column;gap:12px"><div class="nhom-tieu" style="margin:0">Thanh chỉ đường</div>'
       f'<div class="chi-duong" style="position:static;width:360px"><div class="tren"><div class="o-mui-ten">{ic("vong_xoay", "#FFFFFF", 40, 2.6)}</div>'
       '<div><div style="font-size:34px;font-weight:600;line-height:1">120 m</div><div style="font-size:17px;font-weight:500;margin-top:6px">'
       'Vào vòng xoay Công trường Cộng Hòa, rẽ phải ra Lý Thái Tổ</div></div></div>'
       f'<div class="duoi">{ic("re_phai", "#C9D1E3", 18)}<span>Rồi rẽ phải vào Hẻm 21 Nguyễn Thiện Thuật</span></div></div>'
       '<div class="nhom-tieu" style="margin:8px 0 0">Ghim</div><div class="dong" style="gap:22px;padding:6px 4px">'
       '<span class="dong" style="gap:8px"><i style="width:20px;height:20px;border-radius:10px;background:var(--nhan);border:3px solid #fff;box-shadow:0 0 0 6px rgba(24,70,200,.18)"></i><span class="phu">Bạn</span></span>'
       '<span class="dong" style="gap:8px"><i style="width:14px;height:14px;border-radius:7px;background:#fff;border:3px solid var(--muc)"></i><span class="phu">Điểm đi</span></span>'
       '<span class="dong" style="gap:8px"><i style="width:16px;height:16px;border-radius:8px;background:var(--ket);border:3px solid #fff;box-shadow:0 1px 4px rgba(0,0,0,.3)"></i><span class="phu">Điểm giao</span></span></div>'
       '<div class="nhom-tieu" style="margin:8px 0 0">Dải tình trạng phía trước</div>'
       f'<div class="dai-tt" style="width:360px">{dai_tt}</div><div class="dong gian chu-nho"><span>Bạn đang ở đây</span><span>Điểm giao</span></div>'
       '</div></div></div>')

nguyen_tac = ('<div class="bang"><h2>Nguyên tắc</h2><div class="luoi" style="grid-template-columns:repeat(3,1fr)">'
              + ''.join(f'<div style="padding:18px;border-radius:16px;background:#fff;border:1px solid var(--vien)">'
                        f'<div style="font-size:16px;font-weight:600;margin-bottom:6px">{a}</div><div class="phu">{b}</div></div>'
                        for a, b in [
                            ('Liếc một giây là hiểu', 'Lệnh rẽ: khoảng cách to nhất, tên đường thứ hai. Không đặt hai số lớn cạnh nhau.'),
                            ('Màu kẹt chỉ cho đường', 'Xanh lá / cam / đỏ chỉ nói tình trạng đường. Nút, thông báo dùng mực và màu nhấn xanh dương.'),
                            ('Số nào cũng có mốc', 'Ghi lúc chụp (17:45), tầm dự báo (30 phút), sai số đã chấm (6,0 điểm %). Dữ liệu cũ thì báo rõ.'),
                            ('Bản đồ là chính', 'Khay dưới không cao quá nửa màn khi đang đi; lúc chọn tuyến tối đa ~60%.'),
                            ('Đổi tuyến không làm giật mình', 'Báo bằng khay dưới, luôn hỏi trước khi đổi, có nút giữ đường cũ. Chỉ báo khi đỡ từ 1 phút.'),
                            ('Tự vẽ hết', 'Không hộp thoại, Toast, nút mặc định của Android; khác hẳn bộ Sơn Son của đồ án.')])
              + '</div></div>')

html2 = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Né Kẹt · Nền tảng</title>{font}<style>{CSS}</style></head>'
         f'<body><div class="hang" style="flex-direction:column">{mau}{chu}{icons}{nut}{nguyen_tac}</div></body></html>')
open(os.path.join(TM, 'nen_tang.html'), 'w', encoding='utf-8').write(html2)
print('nen_tang.html', round(len(html2) / 1e3), 'KB')

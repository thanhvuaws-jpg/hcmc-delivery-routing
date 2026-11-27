"""Phần dùng chung của bộ dựng thiết kế Né Kẹt: màu (CSS), icon, logo, thanh trạng thái. dung_html.py, man_tim.py dùng."""


def so_vn(x, n=1):
    return f'{x:.{n}f}'.replace('.', ',')


def sach(t):          # OSM có chỗ gõ "Ð" (Eth, U+00D0) thay cho "Đ" (U+0110)
    return t.replace('Ð', 'Đ')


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

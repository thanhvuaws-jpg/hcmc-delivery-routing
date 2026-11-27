"""Dựng ra/man_lich_su.html: màn 10 (lịch sử chuyến) và 11 (cài đặt), theo bộ màu / icon của chung.py.

Hai chuyến trong màn 10 là chuyến THẬT đã chạy khi thử app ngày 27/11/2026 (số ghi ở note/QUYET_DINH.md):
  - xe ảo, chạy lại 17:45 25/11, Chợ Bến Thành → ĐH Bách khoa: chạy lại 23,9 phút, dự kiến lúc đi 23,8 phút (QĐ-041);
  - GPS (giả lập 20 m/s trên máy ảo) 27/11 18:11, Chợ Bến Thành → ĐH Bách khoa: 5,8 km, 5,7 phút, dự kiến 23,5, tìm lại 1 lần (QĐ-044).
Màn 11 lấy số từ API đang chạy (/api/thong-tin) nếu bật, không thì để trống chỗ đó.
    python man_lich_su.py ra
"""
import base64
import json
import os
import sys
import urllib.request

from chung import CSS, I, LOGO, ic, so_vn, tt_bar

TM = sys.argv[1]

I.update({
    'quay_lai': '<path d="M15 5l-7 7 7 7"/>',
    'lich_su': '<path d="M3.5 12a8.5 8.5 0 1 0 2.5-6"/><path d="M3.5 4.5v4h4"/><path d="M12 7.5V12l3 2"/>',
    'dieu_chinh': '<path d="M4 7h9M17 7h3M4 17h3M11 17h9"/><path d="M13 7a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/>'
                  '<path d="M7 17a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/>',
    'thung_rac': '<path d="M4.5 7h15"/><path d="M9.5 7V4.5h5V7"/><path d="M6.5 7l1 13h9l1-13"/>',
})

CSS_MOI = """
.dau{position:absolute;left:0;top:30px;width:360px;padding:10px 12px;display:flex;align-items:center;gap:12px}
.o-vuong{width:40px;height:40px;border-radius:12px;background:var(--mat);display:flex;align-items:center;justify-content:center;
 flex:none;border:1px solid rgba(20,33,61,.06);box-shadow:0 2px 8px rgba(20,33,61,.06)}
.than{position:absolute;left:12px;right:12px;top:96px;display:flex;flex-direction:column;gap:16px}
.nhan-muc{font-size:11.5px;font-weight:600;letter-spacing:.07em;text-transform:uppercase;color:var(--muc3);margin:0 0 8px 4px}
.danh-sach{background:var(--mat);border-radius:18px;border:1px solid rgba(20,33,61,.06);box-shadow:0 2px 10px rgba(20,33,61,.06);overflow:hidden}
.dong-ds{display:flex;gap:12px;align-items:center;padding:12px 14px}
.dong-ds + .dong-ds{border-top:1px solid var(--vien)}
.tom{display:flex;gap:8px}
.tom div{flex:1;background:var(--mat);border-radius:14px;padding:10px 12px;border:1px solid rgba(20,33,61,.06)}
.tom b{display:block;font-size:20px;font-weight:600;letter-spacing:-.01em}
.cong-tac{width:44px;height:26px;border-radius:13px;background:var(--nhan);position:relative;flex:none}
.cong-tac::after{content:"";position:absolute;right:3px;top:3px;width:20px;height:20px;border-radius:10px;background:#fff}
.chon-nho{display:flex;background:var(--nen);border-radius:11px;padding:3px;gap:3px}
.chon-nho span{padding:6px 10px;border-radius:9px;font-size:12.5px;color:var(--muc2);white-space:nowrap}
.chon-nho .bat{background:var(--muc);color:#fff}
.nut-nho{height:34px;padding:0 12px;border-radius:11px;border:1.5px solid var(--vien2);display:flex;align-items:center;gap:6px;
 font-size:13px;font-weight:500;color:var(--muc);background:var(--mat);white-space:nowrap;flex:none}
"""


def dau(tieu):
    return (f'<div class="dau"><div class="o-vuong">{ic("quay_lai", "#14213D", 20)}</div>'
            f'<div style="font-size:19px;font-weight:600">{tieu}</div></div>')


def chuyen(gio, che, di, den, km, phut, du_kien, ghi):
    lech = phut - du_kien
    return (f'<div class="dong-ds" style="align-items:flex-start">'
            f'<div class="o-vuong" style="background:var(--nen);border:none;box-shadow:none">'
            f'{ic("dinh_vi" if che == "GPS" else "xe_may", "#1846C8" if che == "GPS" else "#4B5568", 20)}</div>'
            f'<div style="flex:1;min-width:0"><div class="dong gian"><span style="font-size:12.5px;color:var(--muc3)">{gio} · {che}</span>'
            f'<span style="font-size:12.5px;color:var(--muc3)">{so_vn(km)} km</span></div>'
            f'<div style="font-size:15px;font-weight:500;margin-top:3px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis">{di} → {den}</div>'
            f'<div class="dong" style="gap:6px;margin-top:8px;flex-wrap:wrap">'
            f'<span class="the-nho" style="background:var(--nhan-nhat);color:var(--nhan-dam)">Đi {so_vn(phut)} phút</span>'
            f'<span class="the-nho">Dự kiến lúc đi {so_vn(du_kien)} phút</span>'
            f'<span class="the-nho">{"+" if lech > 0 else "−" if lech < 0 else "±"}{so_vn(abs(lech))} phút</span></div>'
            f'<div class="chu-nho" style="margin-top:6px">{ghi}</div></div></div>')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    try:
        tt = json.load(urllib.request.urlopen('http://127.0.0.1:8770/api/thong-tin', timeout=5))
        moi = tt['moi_nhat'][11:16] + ' ' + tt['moi_nhat'][8:10] + '/' + tt['moi_nhat'][5:7]
        db = tt['khoang_du_bao'][1][11:16] if tt.get('khoang_du_bao') else '—'
    except Exception:
        moi, db = '—', '—'

    # ── 10 · lịch sử chuyến ──
    ds = [chuyen('27/11 18:11', 'GPS', 'Chợ Bến Thành', 'Trường ĐH Bách khoa', 5.8, 5.7, 23.5,
                 'Tìm lại tuyến 1 lần · đổi đường 0 lần'),
          chuyen('Chạy lại 25/11 17:45', 'Xe ảo', 'Chợ Bến Thành', 'Lý Thường Kiệt', 6.2, 23.9, 23.8,
                 'Giữ đường cũ khi được hỏi lúc 17:50')]
    man10 = (f'<div class="man">{tt_bar()}{dau("Chuyến đã đi")}<div class="than">'
             f'<div class="tom"><div><span class="chu-nho">Chuyến</span><b>2</b></div>'
             f'<div><span class="chu-nho">Đã đi</span><b>12,0 km</b></div>'
             f'<div><span class="chu-nho">Tìm lại / đổi</span><b>1 / 0</b></div></div>'
             f'<div><div class="nhan-muc">Hôm nay · 27/11</div><div class="danh-sach">{"".join(ds)}</div></div>'
             f'<div class="chu-nho" style="margin:0 4px">“Dự kiến lúc đi” là giờ đến app báo lúc bấm Bắt đầu đi, so với thời gian đi thật: '
             f'xem app đoán đúng tới đâu. Lịch sử chỉ lưu trên máy này, không gửi đi đâu.</div>'
             f'<div class="nut phu2" style="height:46px;font-size:14px;gap:8px">{ic("thung_rac", "#4B5568", 18)}Xóa lịch sử</div>'
             f'</div><div class="thanh-cu-chi"></div></div>')

    man10b = (f'<div class="man">{tt_bar()}{dau("Chuyến đã đi")}<div class="than" style="top:230px;align-items:center;text-align:center">'
              f'<div class="o-vuong" style="width:64px;height:64px;border-radius:20px;background:var(--nhan-nhat);border:none">'
              f'{ic("lich_su", "#1846C8", 30)}</div>'
              f'<div class="tieu">Chưa có chuyến nào</div>'
              f'<div class="phu" style="max-width:280px">Đi xong một chuyến (GPS hoặc xe ảo) là có ở đây: đi bao lâu, '
              f'app dự kiến bao lâu, có phải tìm lại hay đổi đường không.</div>'
              f'<div class="chu-nho">Chỉ lưu trên máy này.</div></div><div class="thanh-cu-chi"></div></div>')

    # ── 11 · cài đặt ──
    def muc(tieu, phu, phai):
        return (f'<div class="dong-ds"><div style="flex:1;min-width:0"><div style="font-size:14.5px;font-weight:500">{tieu}</div>'
                f'<div class="chu-nho" style="margin-top:2px">{phu}</div></div>{phai}</div>')
    man11 = (f'<div class="man">{tt_bar()}{dau("Cài đặt")}<div class="than" style="gap:14px">'
             f'<div><div class="nhan-muc">Dẫn đường</div><div class="danh-sach">'
             + muc('Giữ màn hình sáng', 'Khi đang dẫn đường', '<div class="cong-tac"></div>')
             + muc('Mưa lúc lập tuyến', 'Mặc định ô mưa ở màn chọn tuyến',
                   '<div class="chon-nho"><span class="bat">Theo trời</span><span>Không mưa</span></div>')
             + muc('Tua xe ảo', 'Khi chạy lại dữ liệu đã thu',
                   '<div class="chon-nho"><span>×5</span><span class="bat">×10</span><span>×30</span></div>')
             + '</div></div>'
             f'<div><div class="nhan-muc">Vị trí</div><div class="danh-sach">'
             + muc('Quyền vị trí', 'Đã cho phép khi dùng app', '<div class="nut-nho">Mở cài đặt</div>')
             + '</div></div>'
             f'<div><div class="nhan-muc">Máy chủ</div><div class="danh-sach">'
             + muc('API Né Kẹt', f'Kẹt xe có tới {moi} · dự báo tới {db}', '<div class="nut-nho">Kiểm tra</div>')
             + '</div></div>'
             f'<div><div class="nhan-muc">Dữ liệu trên máy</div><div class="danh-sach">'
             + muc('Tìm gần đây', '6 chỗ', f'<div class="nut-nho">{ic("thung_rac", "#4B5568", 16)}Xóa</div>')
             + muc('Lịch sử chuyến', '2 chuyến', f'<div class="nut-nho">{ic("thung_rac", "#4B5568", 16)}Xóa</div>')
             + '</div></div>'
             f'<div class="chu-nho" style="margin:0 4px">Né Kẹt 0.2 · Bản đồ © OpenStreetMap, OpenFreeMap · Kẹt xe: TomTom · '
             f'Mưa: Open-Meteo · Điểm ngập: PC08</div>'
             f'</div><div class="thanh-cu-chi"></div></div>')

    # ── lối vào: hai nút tròn bên phải trang chủ ──
    nen = 'data:image/png;base64,' + base64.b64encode(open(os.path.join(TM, 'nen', 'nen_1_bay_gio.png'), 'rb').read()).decode()
    man_vao = (f'<div class="man"><img class="ban-do" src="{nen}"><div class="mo-tren"></div>{tt_bar()}'
               f'<div class="the tim">{LOGO.format(c=34)}<span class="chu">Giao tới đâu?</span>'
               f'<div class="o-vuong" style="background:var(--nen);border:none;box-shadow:none">{ic("tim", "#14213D", 20)}</div></div>'
               f'<div style="position:absolute;right:12px;top:146px;display:flex;flex-direction:column;gap:10px">'
               f'<div class="nut-tron">{ic("lich_su", "#14213D", 22)}</div><div class="nut-tron">{ic("dieu_chinh", "#14213D", 22)}</div></div>'
               f'<div class="tam"><div class="tay"></div><div class="tieu">Kẹt xe quanh bạn</div>'
               f'<div class="chu-nho" style="margin-top:8px">Hai nút tròn bên phải: lịch sử chuyến, cài đặt.</div>'
               f'<div class="thanh-cu-chi"></div></div></div>')

    MAN = [
        ('Lối vào', 'Trang chủ: thêm hai nút tròn dưới ô tìm (chỗ Figma màn 01 để nút lớp): lịch sử chuyến, cài đặt.', man_vao),
        ('10 · Lịch sử chuyến', 'Hai chuyến thật khi thử app 27/11 (chuyến GPS là GPS giả lập 20 m/s trên máy ảo nên đi nhanh hơn dự kiến nhiều).', man10),
        ('10 · Chưa có chuyến', 'Lần đầu mở, hoặc sau khi xóa lịch sử.', man10b),
        ('11 · Cài đặt', 'Xóa dữ liệu thì hỏi lại ngay trong dòng đó, không dùng hộp thoại mặc định của Android.', man11),
    ]
    font = '<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700&display=swap">'
    html = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Né Kẹt · Lịch sử và cài đặt</title>{font}'
            f'<style>{CSS}{CSS_MOI}</style></head><body><div class="hang">'
            + ''.join(f'<div class="o"><div class="ten">{t}</div><div class="mo">{m}</div>{x}</div>' for t, m, x in MAN)
            + '</div></body></html>')
    open(os.path.join(TM, 'man_lich_su.html'), 'w', encoding='utf-8').write(html)
    print('man_lich_su.html', round(len(html) / 1e6, 1), 'MB; API:', moi, db)


if __name__ == '__main__':
    main()

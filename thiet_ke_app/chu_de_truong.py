"""BẢN XEM TRƯỚC chủ đề Học viện Hàng không Việt Nam (Vietnam Aerospace University) cho app Lối Thông.
Màu lấy từ trang vau.edu.vn (xanh #002244, vàng đồng #B3995D, chữ Raleway); KHÔNG dùng logo của trường.
Vàng đồng chỉ để trang trí / nhận diện, không bao giờ vẽ lên lớp kẹt xe (giữ nguyên tắc màu kẹt chỉ cho đường).
    python chu_de_truong.py <thư mục figma_app>   -> truong.html (.o: 5 màn)
"""
import os
import sys

TM = sys.argv[1]
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dung_html.py'), encoding='utf-8').read())     # lấy CSS, ic(), anh(), so, d, the_pa…

TT = {'nhiet': 30.3, 'mua': 0.1, 'gio': 7.8, 'am': 68}   # Open-Meteo, phát hành 25/11 17:01, giờ 17:00, điểm gần Bến Thành

CSS_T = """
:root{--truong:#002244;--truong-2:#0B3566;--vang:#B3995D;--vang-sang:#D9C79A;--vang-nhat:#F3ECDD}
.raleway{font-family:'Raleway','Lexend',sans-serif}
.nen-troi{position:absolute;inset:0;background:radial-gradient(120% 70% at 70% 0%,#123E73 0%,#002244 55%,#001730 100%)}
.nut.truong{background:var(--truong);color:#fff;box-shadow:0 6px 16px rgba(0,34,68,.3)}
.nut.vang{background:var(--vang);color:var(--truong);box-shadow:0 6px 16px rgba(179,153,93,.35)}
.bang-bay{background:var(--truong);border-radius:18px;padding:14px 14px 10px;color:#fff}
.bang-bay .h{display:grid;grid-template-columns:1.45fr .62fr .62fr .95fr;gap:6px;font-size:10px;font-weight:600;letter-spacing:.08em;
 color:var(--vang-sang);padding:0 8px 8px;border-bottom:1px solid rgba(217,199,154,.35)}
.bang-bay .r{display:grid;grid-template-columns:1.45fr .62fr .62fr .95fr;gap:6px;align-items:center;padding:11px 8px;
 border-bottom:1px solid rgba(255,255,255,.08);font-size:14px}
.bang-bay .r.chon{background:rgba(179,153,93,.16);border-radius:10px;border-bottom-color:transparent;box-shadow:inset 3px 0 0 var(--vang)}
.o-bay{display:inline-block;background:#0A1B33;border-radius:4px;padding:2px 5px;font-weight:600;letter-spacing:.04em}
.ve{position:relative;width:328px;border-radius:22px;overflow:hidden;background:#fff;box-shadow:0 18px 40px rgba(0,34,68,.22)}
.ve .tren{background:var(--truong);color:#fff;padding:18px 20px 20px;position:relative}
.ve .ov{display:flex;flex-direction:column;gap:2px}
.ve .k{font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;color:var(--muc3);font-weight:600}
.ve .v{font-size:16px;font-weight:600;color:var(--truong)}
.duc{position:relative;height:22px;background:#fff}
.duc:before,.duc:after{content:'';position:absolute;top:0;width:22px;height:22px;border-radius:11px;background:var(--nen)}
.duc:before{left:-11px}.duc:after{right:-11px}
"""

MAY_BAY = ('<svg width="{c}" height="{c}" viewBox="0 0 24 24" style="transform:rotate({r}deg)"><path fill="{m}" d="M12 1.8c.9 0 1.4 1 1.4 2.2v5.1l7.4 4.3v2l-7.4-2.3v4.7l2.3 1.8v1.5L12 20.1l-3.7 1v-1.5l2.3-1.8v-4.7L3.2 15.4v-2l7.4-4.3V4c0-1.2.5-2.2 1.4-2.2z"/></svg>')


def sao(n, rong, cao, hat=11):
    """Chấm sao cố định (giả ngẫu nhiên có hạt để lần nào dựng cũng như nhau)."""
    import random
    r = random.Random(hat)
    return ''.join(f'<circle cx="{r.uniform(0, rong):.0f}" cy="{r.uniform(0, cao):.0f}" r="{r.choice([0.7, 0.9, 1.2, 1.6])}" '
                   f'fill="#FFFFFF" opacity="{r.uniform(.25, .85):.2f}"/>' for _ in range(n))


def duong_bang(rong=360, cao=300, y0=500):
    """Đường băng phối cảnh: hai mép, vạch giữa, vạch ngưỡng (piano keys), đèn mép trắng / xanh nhạt."""
    t = (f'<svg width="{rong}" height="{cao}" viewBox="0 0 {rong} {cao}" style="position:absolute;left:0;top:{y0}px">'
         f'<defs><linearGradient id="db" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0E2A4D" stop-opacity="0"/>'
         f'<stop offset="1" stop-color="#16365F"/></linearGradient></defs>'
         f'<path d="M168 0 L192 0 L330 {cao} L30 {cao} Z" fill="url(#db)"/>')
    for i in range(9):                     # vạch giữa
        y = 12 + i * i * 3.4
        h = 4 + i * 1.6
        w = 1.2 + i * 0.5
        t += f'<rect x="{180 - w / 2:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="#FFFFFF" opacity=".85"/>'
    for i in range(14):                    # đèn mép
        f = (i / 13) ** 1.7
        y = f * cao
        xl, xr = 168 - f * 138, 192 + f * 138
        rr = 0.8 + f * 1.8
        t += (f'<circle cx="{xl:.1f}" cy="{y:.1f}" r="{rr:.1f}" fill="#CFE3FF"/><circle cx="{xr:.1f}" cy="{y:.1f}" r="{rr:.1f}" fill="#CFE3FF"/>')
    for i in range(8):                     # vạch ngưỡng cuối đường băng
        x = 58 + i * 34 + (i >= 4) * 12
        t += f'<rect x="{x}" y="{cao - 26}" width="18" height="22" fill="#FFFFFF" opacity=".9"/>'
    return t + '</svg>'


# ───────── T1: khởi động ─────────
t1 = (f'<div class="man" style="background:#002244"><div class="nen-troi"></div>'
      f'<svg width="360" height="520" style="position:absolute;left:0;top:0">{sao(70, 360, 480)}'
      f'<ellipse cx="250" cy="210" rx="210" ry="70" fill="none" stroke="#B3995D" stroke-opacity=".35" stroke-width="1" transform="rotate(-18 250 210)"/>'
      f'<ellipse cx="250" cy="210" rx="150" ry="46" fill="none" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="1" transform="rotate(-18 250 210)"/>'
      f'<path d="M180 600 C 200 470, 250 380, 312 300" fill="none" stroke="#B3995D" stroke-width="2" stroke-dasharray="2 7" stroke-linecap="round"/></svg>'
      + duong_bang(360, 300, 500) +
      f'<div style="position:absolute;left:292px;top:262px">{MAY_BAY.format(c=44, r=40, m="#FFFFFF")}</div>'
      f'{tt_bar(True)}'
      f'<div style="position:absolute;left:28px;top:108px;right:28px;color:#fff">'
      f'<div class="raleway" style="font-size:12px;font-weight:700;letter-spacing:.14em;color:var(--vang)">HỌC VIỆN HÀNG KHÔNG VIỆT NAM</div>'
      f'<div class="raleway" style="font-size:12px;font-style:italic;color:var(--vang-sang);opacity:.85;margin-top:3px">Vietnam Aerospace University</div>'
      f'<div style="margin-top:36px">{LOGO.format(c=56)}</div>'
      f'<div style="font-size:42px;font-weight:600;letter-spacing:-.02em;margin-top:16px">Lối Thông</div>'
      f'<div style="font-size:17px;color:#D6DEEC;margin-top:6px;line-height:1.4">Từ đường băng tới từng con hẻm.<br>Dẫn đường xe máy né kẹt ở TP.HCM.</div></div>'
      f'<div style="position:absolute;left:28px;right:28px;bottom:58px;color:#fff">'
      f'<div class="dong gian" style="font-size:12.5px;color:#C9D3E5"><span>Đang tải kẹt xe lúc 17:45…</span><span>72%</span></div>'
      f'<div style="height:4px;border-radius:2px;background:rgba(255,255,255,.18);margin-top:8px">'
      f'<div style="width:72%;height:4px;border-radius:2px;background:var(--vang)"></div></div>'
      f'<div style="font-size:11.5px;color:#9FB0CC;margin-top:12px">Đề tài thực tập tốt nghiệp · Dữ liệu TomTom, OpenStreetMap, Open-Meteo</div></div>'
      f'<div class="thanh-cu-chi" style="background:#fff;opacity:.6"></div></div>')

# ───────── T2: trang chủ có băng-rôn trường ─────────
kb = so['khung_trang_chu']['bay_gio']
bang_ron = (f'<div style="position:relative;border-radius:18px;overflow:hidden;background:linear-gradient(120deg,#002244 0%,#0B3566 70%,#123E73 100%);'
            f'color:#fff;padding:14px 16px;margin-bottom:12px">'
            f'<svg width="328" height="96" style="position:absolute;left:0;top:0">{sao(18, 328, 96, 5)}'
            f'<path d="M190 96 C 230 60, 270 40, 330 30" fill="none" stroke="#B3995D" stroke-width="1.5" stroke-dasharray="2 6" stroke-linecap="round"/></svg>'
            f'<div style="position:absolute;right:16px;top:12px">{MAY_BAY.format(c=26, r=60, m="#D9C79A")}</div>'
            f'<div class="raleway" style="position:relative;font-size:10.5px;font-weight:700;letter-spacing:.14em;color:var(--vang)">HỌC VIỆN HÀNG KHÔNG VIỆT NAM</div>'
            f'<div style="position:relative;font-size:17px;font-weight:600;margin-top:6px">Giờ cao điểm chiều</div>'
            f'<div style="position:relative;font-size:13px;color:#D6DEEC;margin-top:2px">{round(kb["ket"])}% đường chính quanh bạn đang kẹt</div>'
            f'<div style="position:relative;display:inline-flex;gap:6px;align-items:center;margin-top:10px;font-size:11.5px;color:var(--vang-sang);'
            f'border:1px solid rgba(217,199,154,.4);border-radius:8px;padding:4px 8px;letter-spacing:.02em">'
            f'17:00 · {so_vn(TT["nhiet"])}°C · mưa {so_vn(TT["mua"])} mm/h · gió {so_vn(TT["gio"], 0)} km/h</div></div>')
t2 = (f'<div class="man"><img class="ban-do" src="{anh("nen_1_bay_gio.png")}"><div class="mo-tren"></div>{tt_bar()}'
      f'<div class="the tim">{LOGO.format(c=34)}<span class="chu">Giao tới đâu?</span>'
      f'<div style="width:40px;height:40px;border-radius:12px;background:var(--nen);display:flex;align-items:center;justify-content:center">{ic("tim", "#002244", 20)}</div></div>'
      f'<div class="chip-moi"><i class="cham" style="background:var(--thong)"></i>TomTom lúc 17:45 · cập nhật 5 phút/lần</div>'
      f'<div style="position:absolute;right:12px;top:146px"><div class="nut-tron">{ic("lop", "#002244", 22)}</div></div>'
      f'<div class="tam"><div class="tay"></div>{bang_ron}'
      f'<div class="phan-doan" style="margin-top:0"><div class="bat" style="background:var(--truong)">Bây giờ</div><div>15 phút</div><div>30 phút</div><div>60 phút</div></div>'
      f'{thanh_muc(kb)}<div class="thanh-cu-chi"></div></div></div>')

# ───────── T3: chọn tuyến kiểu bảng giờ bay ─────────
toi = pa['toi_uu']['phut']
hang = [('toi_uu', 'TỐI ƯU', 'ĐỀ XUẤT'), ('nhanh_nhat', 'NHANH NHẤT', f'{pa["nhanh_nhat"]["re_trai_lon"]} RẼ TRÁI'),
        ('ngan_nhat', 'NGẮN NHẤT', f'+{so_vn(pa["ngan_nhat"]["phut"] - toi)} PHÚT')]
dong_bang = ''.join(
    f'<div class="r{" chon" if k_ == "toi_uu" else ""}"><div><div style="font-weight:600;letter-spacing:.02em;font-size:13px;white-space:nowrap">{ten}</div>'
    f'<div style="font-size:11px;color:#9FB0CC;margin-top:2px;white-space:nowrap">{so_vn(pa[k_]["km"])} km · kẹt {so_vn(pa[k_]["km_ket"])}</div></div>'
    f'<div><span class="o-bay">17:45</span></div><div><span class="o-bay">{gio_den(pa[k_]["phut"])}</span></div>'
    f'<div style="font-size:10px;font-weight:600;letter-spacing:.05em;white-space:nowrap;color:{"var(--vang)" if k_ == "toi_uu" else "#C9D3E5"}">{tt_}</div></div>'
    for k_, ten, tt_ in hang)
t3 = (f'<div class="man"><img class="ban-do" src="{anh("nen_2_chon_tuyen.png")}"><div class="mo-tren"></div>{tt_bar()}'
      f'<div class="the" style="position:absolute;left:12px;top:36px;width:336px;padding:12px 14px">'
      f'<div class="dong gian"><div><div class="chu-nho" style="letter-spacing:.08em;font-weight:600">TỪ</div>'
      f'<div style="font-size:18px;font-weight:600;color:var(--truong)">Bến Thành</div></div>'
      f'<div style="flex:1;display:flex;align-items:center;gap:6px;padding:0 10px"><i style="flex:1;border-top:1.5px dashed var(--vang)"></i>'
      f'{MAY_BAY.format(c=22, r=90, m="#B3995D")}<i style="flex:1;border-top:1.5px dashed var(--vang)"></i></div>'
      f'<div style="text-align:right"><div class="chu-nho" style="letter-spacing:.08em;font-weight:600">TỚI</div>'
      f'<div style="font-size:18px;font-weight:600;color:var(--truong)">Bách khoa</div></div></div></div>'
      + bong_tuyen('ngan_nhat', 0.42, False) + bong_tuyen('nhanh_nhat', 0.62, False) + bong_tuyen('toi_uu', 0.80, True) +
      f'<div class="tam" style="padding-bottom:28px"><div class="tay"></div>'
      f'<div class="dong gian" style="margin-bottom:10px"><span class="tieu" style="color:var(--truong)">Bảng chuyến đi</span>'
      f'<span class="phu">Kẹt xe lúc 17:45 · T4</span></div>'
      f'<div class="bang-bay"><div class="h"><span>CÁCH ĐI</span><span>ĐI</span><span>ĐẾN</span><span>GHI CHÚ</span></div>{dong_bang}'
      f'<div class="chu-nho" style="color:#9FB0CC;padding:10px 8px 2px">“Tối ưu” chậm hơn “Nhanh nhất” {so_vn(hon)} phút nhưng bớt {bot} lần rẽ trái qua đường lớn.</div></div>'
      f'<div class="nut vang" style="margin-top:12px;height:52px">{MAY_BAY.format(c=20, r=45, m="#002244")}Lên đường · Tối ưu</div>'
      f'<div class="thanh-cu-chi"></div></div></div>')

# ───────── T4: thẻ chuyến đi (kiểu thẻ lên máy bay) ─────────
p = pa['toi_uu']
ma_vach = ''
x = 0
for i, (a, r) in enumerate(zip(d['dan_duong']['dai'], d['dan_duong']['r'])):      # mã vạch trang trí: độ rộng theo độ dài cạnh
    w = max(1, min(4, round(a / 25)))
    if x + w > 250:
        break
    if i % 2 == 0:
        ma_vach += f'<rect x="{x}" y="0" width="{w}" height="46" fill="#002244"/>'
    x += w + 1
o_ve = ''.join(f'<div class="ov"><span class="k">{k_}</span><span class="v">{v}</span></div>' for k_, v in [
    ('Giờ đi', '17:45'), ('Đến khoảng', gio_den(p['phut'])), ('Cách đi', 'Tối ưu'),
    ('Quãng đường', f'{so_vn(p["km"])} km'), ('Đang kẹt', f'{so_vn(p["km_ket"])} km'), ('Ra đường', 'Lê Lai')])
t4 = (f'<div class="man" style="background:var(--nen)">{tt_bar()}'
      f'<div style="position:absolute;left:16px;top:44px;right:16px" class="dong gian">'
      f'<div class="nut-tron" style="width:40px;height:40px;box-shadow:none;border:1px solid var(--vien)">{ic("re_trai", "#002244", 20)}</div>'
      f'<span class="tieu" style="color:var(--truong)">Thẻ chuyến đi</span><span style="width:40px"></span></div>'
      f'<div class="ve" style="position:absolute;left:16px;top:104px"><div class="tren">'
      f'<svg width="328" height="150" style="position:absolute;left:0;top:0">{sao(22, 328, 150, 9)}</svg>'
      f'<div class="dong gian" style="position:relative"><span class="raleway" style="font-size:11px;font-weight:700;letter-spacing:.14em;color:var(--vang)">LỐI THÔNG · THẺ CHUYẾN ĐI</span>'
      f'<span style="font-size:11px;color:#9FB0CC">25/11/2026</span></div>'
      f'<div class="dong gian" style="position:relative;margin-top:16px;align-items:flex-end">'
      f'<div><div style="font-size:23px;font-weight:600;letter-spacing:-.01em;white-space:nowrap">BẾN THÀNH</div><div style="font-size:12px;color:#9FB0CC">Chợ Bến Thành</div></div>'
      f'<div style="padding-bottom:16px">{MAY_BAY.format(c=24, r=90, m="#B3995D")}</div>'
      f'<div style="text-align:right"><div style="font-size:23px;font-weight:600;letter-spacing:-.01em;white-space:nowrap">BÁCH KHOA</div><div style="font-size:12px;color:#9FB0CC">ĐH Bách khoa</div></div></div></div>'
      f'<div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px 10px;padding:18px 20px">{o_ve}</div>'
      f'<div class="duc"><i style="position:absolute;left:18px;right:18px;top:10px;border-top:2px dashed var(--vien)"></i></div>'
      f'<div style="padding:6px 20px 18px;display:flex;align-items:center;justify-content:space-between">'
      f'<div><div class="k" style="font-size:10.5px;letter-spacing:.08em;color:var(--muc3);font-weight:600">THỜI TIẾT 17:00</div>'
      f'<div style="font-size:14px;font-weight:600;color:var(--truong);margin-top:2px">{so_vn(TT["nhiet"])}°C · mưa {so_vn(TT["mua"])} mm/h</div></div>'
      f'<svg width="96" height="46" viewBox="0 0 250 46" preserveAspectRatio="none">{ma_vach}</svg></div></div>'
      f'<div style="position:absolute;left:16px;right:16px;bottom:34px;display:flex;flex-direction:column;gap:10px">'
      f'<div class="chu-nho" style="text-align:center">Thẻ lưu vào lịch sử chuyến trên máy; chia sẻ được dạng ảnh.</div>'
      f'<div class="dong" style="gap:8px"><div class="nut phu2" style="flex:1">Lưu thẻ</div>'
      f'<div class="nut truong" style="flex:1.4">{ic("xe_may", "#FFFFFF", 22)}Bắt đầu đi</div></div></div>'
      f'<div class="thanh-cu-chi"></div></div>')

# ───────── T5: giới thiệu ─────────
tt_api = d['thong_tin']
dong_gt = ''.join(f'<div style="display:flex;gap:12px;padding:12px 0;border-bottom:1px solid var(--vien)">'
                  f'<div style="width:96px;flex:none" class="chu-nho"><b style="font-weight:600;color:var(--muc2)">{a}</b></div>'
                  f'<div class="phu" style="color:var(--muc)">{b}</div></div>' for a, b in [
    ('Đề tài', 'Thực tập tốt nghiệp — dẫn đường xe máy theo kẹt xe thời gian thực và dự báo'),
    ('Sinh viên', '<span style="color:var(--muc3)">(điền tên)</span>'),
    ('GV hướng dẫn', '<span style="color:var(--muc3)">(điền tên)</span>'),
    ('Dữ liệu', f'TomTom 5 phút/lần từ 29/10/2026 · OpenStreetMap {tt_api["so_nut"]:,} nút, {tt_api["so_canh"]:,} cạnh · Open-Meteo 5 điểm'.replace(',', '.')),
    ('Mô hình', 'GBM + hồ sơ lịch sử · sai số tầm 30 phút 6,0 điểm % trên tuần mới (13–20/11)')])
t5 = (f'<div class="man" style="background:var(--nen)">'
      f'<div style="position:absolute;left:0;top:0;width:360px;height:300px;overflow:hidden">'
      f'<div class="nen-troi"></div><svg width="360" height="300" style="position:absolute;left:0;top:0">{sao(40, 360, 300, 21)}'
      f'<ellipse cx="270" cy="120" rx="170" ry="52" fill="none" stroke="#B3995D" stroke-opacity=".4" transform="rotate(-16 270 120)"/>'
      f'<path d="M-10 290 C 80 250, 180 190, 300 110" fill="none" stroke="#B3995D" stroke-width="1.6" stroke-dasharray="2 7" stroke-linecap="round"/></svg>'
      f'<div style="position:absolute;left:286px;top:84px">{MAY_BAY.format(c=34, r=58, m="#FFFFFF")}</div>'
      f'<div style="position:absolute;left:24px;top:64px;color:#fff">'
      f'<div class="raleway" style="font-size:12px;font-weight:700;letter-spacing:.14em;color:var(--vang)">HỌC VIỆN HÀNG KHÔNG VIỆT NAM</div>'
      f'<div class="raleway" style="font-size:12px;font-style:italic;color:var(--vang-sang);opacity:.85;margin-top:3px">Vietnam Aerospace University</div>'
      f'<div class="dong" style="gap:12px;margin-top:40px">{LOGO.format(c=48)}<div><div style="font-size:26px;font-weight:600">Lối Thông</div>'
      f'<div style="font-size:13px;color:#C9D3E5">Bản thử 0.1 · tháng 11/2026</div></div></div></div></div>'
      f'{tt_bar(True)}'
      f'<div class="tam" style="top:268px;bottom:0;padding:18px 20px 30px;border-radius:24px 24px 0 0">'
      f'<div class="tieu" style="color:var(--truong)">Giới thiệu</div>{dong_gt}'
      f'<div class="chu-nho" style="margin-top:12px">Số liệu trong app là số đo thật, kèm giờ chụp. Kẹt xe là thang tương đối so với lúc đường trống, '
      f'không phải định nghĩa “ùn tắc” chính thức của thành phố.</div>'
      f'<div class="thanh-cu-chi"></div></div></div>')

MAN_T = [
    ('T1 · Khởi động', 'Màn chờ lúc mở app: trời đêm, đường băng, đường bay vàng đồng nối xuống thành phố. Màu và chữ theo trang vau.edu.vn.', t1),
    ('T2 · Trang chủ có băng-rôn', 'Băng-rôn trên khay dưới: tỉ lệ kẹt thật lúc 17:45 và bản tin thời tiết 17:00 (Open-Meteo) viết gọn như bản tin sân bay.', t2),
    ('T3 · Bảng chuyến đi', 'Ba cách đi bày như bảng giờ bay: giờ đi, giờ đến, ghi chú. Số lấy từ /tuyen như màn 02.', t3),
    ('T4 · Thẻ chuyến đi', 'Sau khi chọn tuyến: thẻ kiểu thẻ lên máy bay, lưu vào lịch sử chuyến. Mã vạch chỉ để trang trí.', t4),
    ('T5 · Giới thiệu', 'Trang giới thiệu đề tài với băng-rôn trường. Tên sinh viên, giảng viên để trống cho bạn điền.', t5),
]
font_t = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lexend:wght@300;400;500;600;700'
          '&family=Raleway:ital,wght@0,600;0,700;1,500&display=swap">')
html_t = (f'<!doctype html><html lang="vi"><head><meta charset="utf-8"><title>Lối Thông · Chủ đề Học viện</title>{font_t}'
          f'<style>{CSS}{CSS_T}</style></head><body><div class="hang">'
          + ''.join(f'<div class="o"><div class="ten">{t}</div><div class="mo">{m}</div>{x_}</div>' for t, m, x_ in MAN_T)
          + '</div></body></html>')
open(os.path.join(TM, 'truong.html'), 'w', encoding='utf-8').write(html_t)
print('truong.html', round(len(html_t) / 1e6, 1), 'MB')

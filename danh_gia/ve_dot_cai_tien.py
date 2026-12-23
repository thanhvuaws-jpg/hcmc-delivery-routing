"""
Hình cho báo cáo, đợt cải tiến 23/12/2026 (QĐ-073, QĐ-078, QĐ-080). Chỉ đọc tệp kết quả đã có, không tính lại gì.
Chạy:  python ve_dot_cai_tien.py
Ra:    danh_gia/ket_qua/hinh_dot_2312/{1_sai_so_tuan_kin,2_theo_ngay,3_tuyen}.png (không lên git: tính từ dữ liệu TomTom)
"""
import json
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt                       # noqa: E402
from matplotlib.ticker import FuncFormatter           # noqa: E402

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
RA = os.path.join(GOC, 'danh_gia', 'ket_qua', 'hinh_dot_2312')
CHU, PHU, LUOI = '#191919', '#666666', '#e6e6e6'
XANH, CAM, NGOC, XAM = '#257de0', '#f47230', '#00b894', '#b9bec6'
TAM = ('15', '30', '60')
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'text.color': CHU, 'axes.labelcolor': PHU, 'xtick.color': PHU, 'ytick.color': CHU,
                     'axes.edgecolor': LUOI, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.facecolor': 'white', 'savefig.dpi': 170})
vn = lambda x, n=1: f'{x + 1e-9:.{n}f}'.replace('.', ',')
TRUC = FuncFormatter(lambda x, _: f'{x:g}'.replace('.', ','))


def ghi(fig, ten, nguon):
    fig.text(0.01, 0.008, nguon, fontsize=7.5, color=PHU)
    os.makedirs(RA, exist_ok=True)
    fig.savefig(os.path.join(RA, ten + '.png'))
    plt.close(fig)
    print(os.path.join(RA, ten + '.png'))


def sai_so(d):
    ds = [('Trung bình các tuần trước\n(mốc của tiêu chí)', 'LS_12-13'), ('Ngày thường / cuối tuần,\ncập nhật tới hôm trước', 'ntct_cap_nhat'),
          ('Trung vị cùng giờ,\ncập nhật tới hôm trước', 'trung_vi_cap_nhat'), ('Cấu hình 11/12\n(học tới 02/12)', 'cau_hinh_11_12'),
          ('Cấu hình cuối\n(học tới 13/12)', 'song_C')]
    fig, ax = plt.subplots(1, 3, figsize=(11, 4.1), sharey=True, sharex=True)
    for a, h in zip(ax, TAM):
        v = [d['mae'][h][k] for _, k in ds]
        a.barh(range(len(ds)), v, height=.56, color=[XAM] * 4 + [XANH])
        for i, x in enumerate(v):
            a.text(x + .08, i, vn(x, 2), va='center', color=CHU, fontweight='bold' if i == 4 else 'normal')
        a.set_yticks(range(len(ds)), [t for t, _ in ds])
        a.invert_yaxis() if h == '15' else None
        a.set_xlim(0, 7.4)
        a.xaxis.set_major_formatter(TRUC)
        a.set_title(f'{h} phút tới', loc='left', fontsize=11)
        a.grid(axis='x', color=LUOI, lw=.8)
        a.set_axisbelow(True)
        a.tick_params(length=0)
        a.spines['left'].set_visible(False)
    p = [vn(d['so_sanh'][h]['song_C duoi LS_12-13'][0]) for h in TAM]
    fig.suptitle(f'Tuần giữ kín 14–20/12: sai số thấp hơn mốc của tiêu chí {p[0]}% / {p[1]}% / {p[2]}%', x=.01, ha='left', fontsize=13, fontweight='bold')
    fig.supxlabel('Sai số tuyệt đối trung bình (điểm % tốc độ, càng thấp càng tốt)', fontsize=9.5, color=PHU, y=.055)
    fig.subplots_adjust(left=.19, right=.985, top=.83, bottom=.17, wspace=.08)
    ghi(fig, '1_sai_so_tuan_kin', 'Mỗi tầm khoảng 4,7 triệu ô (đoạn đường × khung 15 phút). Chấm một lần (QĐ-080). Dữ liệu giao thông: TomTom.')


def theo_ngay(d):
    ngay = ['T2\n14/12', 'T3\n15/12', 'T4\n16/12', 'T5\n17/12', 'T6\n18/12', 'T7\n19/12', 'CN\n20/12']
    fig, a = plt.subplots(figsize=(8.4, 4.3))
    for h, m in zip(TAM, (XANH, CAM, NGOC)):
        x = [100 * (1 - p / q) for p, q in zip(d['theo_ngay'][h]['song_C'], d['theo_ngay'][h]['LS_12-13'])]
        a.plot(range(7), x, color=m, lw=2, marker='o', ms=7, mec='white', mew=1.5, label=f'{h} phút tới')
        a.text(6.16, x[-1] + {'15': 0, '30': .5, '60': -.5}[h], f'{h} phút', va='center', color=CHU)
        print(h, [round(v, 1) for v in x])
    a.axhline(10, color=PHU, lw=1.2, ls=(0, (4, 3)))
    a.text(-.3, 9.1, 'Tiêu chí: thấp hơn ít nhất 10%', color=PHU, fontsize=9, va='top')
    a.set_xticks(range(7), ngay)
    a.set_xlim(-.35, 6.9)
    a.set_ylim(0, 30)
    a.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}%'))
    a.grid(axis='y', color=LUOI, lw=.8)
    a.set_axisbelow(True)
    a.tick_params(length=0)
    a.legend(loc='upper left', bbox_to_anchor=(0, 1.1), ncol=3, frameon=False, handlelength=1.6)
    fig.suptitle('Từng ngày: sai số thấp hơn trung bình các tuần trước bao nhiêu', x=.01, ha='left', fontsize=13, fontweight='bold')
    fig.subplots_adjust(left=.075, right=.985, top=.83, bottom=.16)
    ghi(fig, '2_theo_ngay', 'Tính theo ngày của giờ được dự báo. Dữ liệu giao thông: TomTom.')


def tuyen(r):
    ds = [('Biết trước tương lai\n(trần, không làm được thật)', r['D_so_H'], XAM), ('Tính lại mỗi 5 phút,\nkhông dự báo (app đang dùng)', r['D_so_E'], XANH),
          ('Tính lại mỗi 5 phút,\ncó dự báo', r['D_so_I'], XAM), ('Có dự báo,\nkhông tính lại', r['D_so_G'], XAM)]
    fig, a = plt.subplots(figsize=(8.4, 3.7))
    for i, (t, (x, (lo, hi)), m) in enumerate(ds):
        a.plot([lo, hi], [i, i], color=m, lw=2.5, solid_capstyle='round')
        a.plot(x, i, 'o', color=m, ms=10, mec='white', mew=1.5)
        a.text(hi + .06, i, f'{vn(x, 2)}%', va='center', fontweight='bold' if m == XANH else 'normal')
    a.set_yticks(range(4), [t for t, _, _ in ds])
    a.set_ylim(3.6, -.6)
    a.set_xlim(0, 2.9)
    a.xaxis.set_major_formatter(FuncFormatter(lambda v, _: f'{v:g}%'.replace('.', ',')))
    a.grid(axis='x', color=LUOI, lw=.8)
    a.set_axisbelow(True)
    a.tick_params(length=0)
    a.spines['left'].set_visible(False)
    a.set_xlabel('Nhanh hơn cách chọn đường một lần lúc đi (vạch ngang: khoảng tin cậy 95%)', fontsize=9.5)
    fig.suptitle('Tìm đường: tính lại mỗi 5 phút có ích hơn thêm dự báo', x=.01, ha='left', fontsize=13, fontweight='bold')
    fig.subplots_adjust(left=.29, right=.985, top=.87, bottom=.2)
    ghi(fig, '3_tuyen', '6.300 chuyến, 7 ngày, chấm bằng tốc độ thật (QĐ-078). Dữ liệu giao thông: TomTom.')


if __name__ == '__main__':
    d = json.load(open(os.path.join(GOC, 'mo_hinh', 'ket_qua', 'cai_tien', 'fold_c.json'), encoding='utf-8'))
    sai_so(d)
    theo_ngay(d)
    nap = lambda t: json.load(open(os.path.join(GOC, 'danh_gia', 'ket_qua', t), encoding='utf-8'))
    r, h = nap('tong_hop_qd078.json'), nap('tong_hop_du_bao_song.json')['H_so_D']
    tuyen({'D_so_H': [h['phan_tram'], h['ci95']], 'D_so_E': r['E_so_D'], 'D_so_I': r['I_so_D'], 'D_so_G': r['G_so_D']})

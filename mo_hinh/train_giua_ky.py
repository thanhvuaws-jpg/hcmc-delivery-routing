"""
Lần train giữa kỳ theo QĐ-040 (ĐĂNG KÝ TRƯỚC 26/11/2026 21:46) — một lệnh, KHÔNG chỉnh tham số sau khi thấy số.

  python train_giua_ky.py --thu   chạy THỬ trên dữ liệu ĐÃ THẤY để kiểm đường ống, KHÔNG phải số báo cáo:
                                  học tới 19/11 19:45, kiểm 20/11 00:00 → 26/11 18:45 (cắt dữ liệu ở 26/11 18:45 nên nhãn
                                  60 phút ≤ 19:45; tuần 27/11 → không nạp vào bộ nhớ). So "cũ" = mô hình 08/11.
  python train_giua_ky.py         chạy THẬT (~03/12, sau `BO_LOI_NGUON=1 bash he_thong/cap_nhat_du_lieu.sh` ĐẠT hết):
                                  học tới 26/11 19:45, kiểm 27/11 00:00 → hết dữ liệu có nhãn.

Các bước (đúng QĐ-040):
  0. Điều kiện chạy thật: BO_LOI_NGUON=1 và tầng vàng dựng với công tắc bật (vang/_mo_ta.json); dữ liệu có nhãn tới
     ≥ 02/12 23:45 (đủ thứ Sáu 27/11 → thứ Tư 02/12). Thiếu thì dừng, không train.
  1. Học GBM + hồ sơ cấu hình QĐ-032 (du_bao_moi.CAU_HINH) với HET_HOC mới; hồ sơ, mốc chỉ từ phần học.
     Lưu gbm_ls_qd032_hoc_toi_<mốc>.joblib (chạy thật: cùng tên du_bao_moi.py sẽ nạp sau khi đổi HET_HOC).
  2. Chấm trên tuần kiểm tra, cùng các ô (có r hiện tại, có nhãn): giữ nguyên, lịch sử theo thứ, hồ sơ NT/CT,
     GBM + hồ sơ MỚI, và GBM + hồ sơ CŨ (mô hình 08/11 với đặc trưng dựng bằng BangHoc của chính nó — so trước / sau).
     MAE 15 / 30 / 60 phút, theo ngày, ngày thường / cuối tuần, F1 mức kẹt.
  3. Tiêu chí: GBM mới thấp hơn lịch sử theo thứ ≥ 10% ở cả 3 tầm. Kèm ΔMAE theo ngày + khoảng tin cậy bootstrap 95%
     theo NGÀY (10.000 lần lấy lại, hạt giống cố định).
  4. Mưa trong tuần kiểm tra (bac/thoi_tiet_gio, điểm mưa nhiều nhất mỗi giờ): chưa giờ nào ≥ 5 mm/h thì ghi
     "chưa kiểm được khi mưa".
  Ra: mo_hinh/ket_qua/train_giua_ky_<thu|that>/ket_qua.json, tom_tat.md (không lên git: số từ dữ liệu TomTom).
  Học sâu, ablation, chấm tuyến: lâu nên chạy riêng — tom_tat.md in sẵn lệnh đúng tham số QĐ-040.
"""
import gc
import json
import os
import sys
import time

import joblib
import numpy as np
import pandas as pd

from dac_trung import NHAN, BangHoc, tra_bo_nho_dem
from du_bao_moi import CAU_HINH, goc
from kiem_tuan_moi import TEP_MH_08_11 as TEP_MH_CU, du_gbm, moc, thap_hon
from moc_so_sanh import RA, LichSu, danh_gia, mae_theo_ngay
from thu_dich_mat_mat import fit_tiet_kiem, tao_gbm

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
HET_HOC_CU = '2026-11-08 16:15'
CHE_DO = {
    # 08/12: chạy trễ 5 ngày, dữ liệu đã tới 08/12 → cắt ở 02/12 23:45 cho tuần kiểm tra đúng như đăng ký (QĐ-040 bổ sung 08/12)
    'that': {'het_hoc': '2026-11-26 19:45', 'dau_kiem': '2026-11-27 00:00', 'cuoi': '2026-12-02 23:45',
             'can_toi': '2026-12-02 23:45'},
    'thu': {'het_hoc': '2026-11-19 19:45', 'dau_kiem': '2026-11-20 00:00', 'cuoi': '2026-11-26 18:45', 'can_toi': None},
}
TIEU_CHI = 10.0
MUA_TO = 5.0
SO_LAN_BOOTSTRAP = 10_000


def bootstrap_ngay(theo_ngay_moi, theo_ngay_ls, seed=42):
    """% thấp hơn lịch sử theo từng ngày + khoảng tin cậy 95% của TRUNG BÌNH các ngày (lấy lại ngày có hoàn lại)."""
    ngay = sorted(set(theo_ngay_moi) & set(theo_ngay_ls))
    d = np.array([100 * (1 - theo_ngay_moi[n] / theo_ngay_ls[n]) for n in ngay])
    rng = np.random.default_rng(seed)
    tb = d[rng.integers(0, len(d), (SO_LAN_BOOTSTRAP, len(d)))].mean(axis=1)
    return {'ngay': dict(zip(ngay, np.round(d, 2).tolist())), 'tb': round(float(d.mean()), 2),
            'kc95': [round(float(np.percentile(tb, 2.5)), 2), round(float(np.percentile(tb, 97.5)), 2)]}


def kiem_dieu_kien(cd):
    loi = []
    if os.environ.get('BO_LOI_NGUON', '').lower() not in ('1', 'true', 'co', 'yes'):
        loi.append('chua dat BO_LOI_NGUON=1')
    tep = os.path.join(GOC, 'du_lieu', 'vang', '_mo_ta.json')
    if not (os.path.exists(tep) and json.load(open(tep, encoding='utf-8')).get('bo_loi_nguon')):
        loi.append('tang vang chua dung voi BO_LOI_NGUON=1 (chay lai cap_nhat_du_lieu.sh)')
    return loi


def du_bao_cu(cd):
    """Dự báo của mô hình CŨ (08/11) cho tuần kiểm tra, dựng bằng BangHoc của chính nó rồi giải phóng (không giữ hai bảng
    cùng lúc: mỗi bảng gần một tháng dữ liệu, dự báo từng tràn RAM 16 GB 26/11). Trả {tầm: Series theo (khung, đoạn)}."""
    mh_cu = joblib.load(TEP_MH_CU)
    bang_cu = BangHoc(het_hoc=HET_HOC_CU, cuoi=cd['cuoi'])
    if mh_cu['dac_trung'] != bang_cu.dac_trung:
        print('CANH BAO: dac trung khac luc luu mo hinh cu -> bo so sanh truoc / sau', flush=True)
        return None
    phan = bang_cu.kiem[bang_cu.kiem['khung'] >= pd.Timestamp(cd['dau_kiem'])]
    ra = {}
    for h, y in NHAN.items():
        b = bang_cu.nhan(phan, y)
        ra[h] = pd.Series(du_gbm(bang_cu, mh_cu, b, h), index=pd.MultiIndex.from_arrays([b['khung'], b['doan']]))
        print(f'du bao mo hinh cu {h} phut: {len(b):,} o', flush=True)
    del bang_cu, mh_cu
    gc.collect()
    return ra


def cham(bang, mh, lich_su, phan, cu=None):
    """Chấm các cách trên cùng ô; cu = dự báo mô hình cũ theo (khung, đoạn) để so trước / sau trên đúng các ô đó."""
    kq = {}
    for h, y in NHAN.items():
        b = bang.nhan(phan, y)
        m, dung_thu = moc(bang, lich_su, b, h)
        m['gbm_ls_moi'] = du_gbm(bang, mh, b, h)
        if cu is not None:
            m['gbm_ls_cu'] = cu[h].reindex(pd.MultiIndex.from_arrays([b['khung'], b['doan']])).to_numpy()
        yt, r, gio = b[y].to_numpy(), b['r'].to_numpy(), b['khung'].dt.hour.to_numpy()
        ngay = b['khung'].dt.strftime('%Y-%m-%d').to_numpy()
        cuoi_tuan = b['khung'].dt.dayofweek.to_numpy() >= 5
        co = {k: np.isfinite(v) for k, v in m.items()}
        g = {k: danh_gia(yt[co[k]], v[co[k]], r[co[k]], gio[co[k]]) for k, v in m.items()}
        g['o'] = int(len(b))
        g['theo_ngay'] = {k: mae_theo_ngay(yt[co[k]], v[co[k]], ngay[co[k]]) for k, v in m.items()}
        g['ngay_thuong'] = {k: round(float(np.abs(yt - v)[~cuoi_tuan & co[k]].mean() * 100), 3) for k, v in m.items()}
        g['cuoi_tuan'] = {k: round(float(np.abs(yt - v)[cuoi_tuan & co[k]].mean() * 100), 3) for k, v in m.items()}
        g['lich_su_dung_thu'] = round(dung_thu, 4)
        g['thap_hon_lich_su_pt'] = thap_hon(g['gbm_ls_moi']['mae'], g['lich_su']['mae'])
        g['thap_hon_ho_so_pt'] = thap_hon(g['gbm_ls_moi']['mae'], g['ho_so']['mae'])
        g['bootstrap_so_lich_su'] = bootstrap_ngay(g['theo_ngay']['gbm_ls_moi'], g['theo_ngay']['lich_su'])
        if 'gbm_ls_cu' in g:
            g['moi_thap_hon_cu_pt'] = thap_hon(g['gbm_ls_moi']['mae'], g['gbm_ls_cu']['mae'])
        kq[h] = g
        print(f'{h:>2} phut | {len(b):,} o | giu {g["giu_nguyen"]["mae"]:.3f} | LS {g["lich_su"]["mae"]:.3f} | '
              f'HS {g["ho_so"]["mae"]:.3f} | GBM moi {g["gbm_ls_moi"]["mae"]:.3f}'
              + (f' | GBM cu {g["gbm_ls_cu"]["mae"]:.3f}' if 'gbm_ls_cu' in g else '')
              + f' -> thap hon LS {g["thap_hon_lich_su_pt"]:.1f}% (KC95 theo ngay {g["bootstrap_so_lich_su"]["kc95"]})', flush=True)
    return kq


def mua_tuan(dau, cuoi):
    t = pd.read_parquet(os.path.join(GOC, 'du_lieu', 'bac', 'thoi_tiet_gio.parquet'), columns=['thoi_gian', 'precipitation'])
    t = t[(t['thoi_gian'] >= dau) & (t['thoi_gian'] <= cuoi)].groupby('thoi_gian')['precipitation'].max()
    return {'gio_co_so': int(len(t)), 'mua_lon_nhat_mm_h': round(float(t.max()), 1) if len(t) else None,
            'gio_mua_to': int((t >= MUA_TO).sum()), 'gio_mua_vua': int(((t >= 1) & (t < MUA_TO)).sum())}


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    t0 = time.time()
    ten = 'thu' if '--thu' in sys.argv else 'that'
    cd = CHE_DO[ten]
    ra = os.path.join(RA, f'train_giua_ky_{ten}')
    os.makedirs(ra, exist_ok=True)
    if ten == 'that':
        loi = kiem_dieu_kien(cd)
        if loi:
            sys.exit('DUNG (QĐ-040): ' + '; '.join(loi))
    print(f'[{ten}] hoc toi {cd["het_hoc"]}, kiem tu {cd["dau_kiem"]}, cat du lieu o {cd["cuoi"] or "het"}', flush=True)

    # 0b. dự báo mô hình cũ trước (rồi giải phóng bảng của nó)
    cu = du_bao_cu(cd)

    # 1. học GBM + hồ sơ QĐ-032 với mốc mới
    bang = BangHoc(het_hoc=cd['het_hoc'], cuoi=cd['cuoi'])
    cuoi_dl = pd.Timestamp(bang.khung[-1])
    if cd['can_toi'] and cuoi_dl < pd.Timestamp(cd['can_toi']):
        sys.exit(f'DUNG (QĐ-040): du lieu moi toi {cuoi_dl}, can toi it nhat {cd["can_toi"]} (du 27/11 -> 02/12)')
    tep_mh = os.path.join(RA, f'gbm_ls_qd032_hoc_toi_{pd.Timestamp(bang.het_hoc):%Y%m%d_%H%M}'
                              f'{"_thu" if ten == "thu" else ""}.joblib')
    mh = {'dac_trung': bang.dac_trung, 'het_hoc': str(bang.het_hoc), 'cau_hinh': CAU_HINH}
    # 08/12: học 18,8 triệu dòng; fit HGB tạo nhiều bản sao float64 (~6 GB mỗi bản) → hết bộ nhớ ở máy 16 GB (các phần
    # mềm khác đã giữ ~14 GB cam kết). Bớt bộ nhớ đỉnh, KHÔNG đổi đầu vào hay mô hình:
    #   - tính đích rồi bỏ `a`; bỏ luôn `bang` trong lúc fit, dựng lại sau (cùng tệp vàng, cùng mốc → bảng y hệt, ~30 s);
    #   - fit_tiet_kiem: tách kiểm định trước đúng chỉ số HGB tự tách (kiem_thu/test_fit_tiet_kiem.py: dự báo giống hệt).
    cot_loai = bang.dac_trung.index('loai')
    for h, y in NHAN.items():
        t = time.time()
        if bang is None:
            bang = BangHoc(het_hoc=cd['het_hoc'], cuoi=cd['cuoi'])
        a = bang.nhan(bang.hoc, y)
        kho = [bang.X(a, int(h))]
        dich, n = a[y].to_numpy() - goc(bang, a, h, kho[0], CAU_HINH), len(a)
        del a
        bang = None
        tra_bo_nho_dem()
        m = tao_gbm(CAU_HINH[h][0], cot_loai)
        fit_tiet_kiem(m, kho, dich)
        mh[h] = m
        print(f'hoc GBM + ho so {h} phut: {n:,} dong, {m.n_iter_} vong, {time.time() - t:.0f}s', flush=True)
        del dich
        tra_bo_nho_dem()
    joblib.dump(mh, tep_mh)
    bang = BangHoc(het_hoc=cd['het_hoc'], cuoi=cd['cuoi'])

    # 2. chấm (kèm mô hình cũ, dựng bảng của chính nó)
    kiem = bang.kiem[bang.kiem['khung'] >= pd.Timestamp(cd['dau_kiem'])]
    print(f'tuan kiem tra: {kiem["khung"].min()} -> {kiem["khung"].max()}, {len(kiem):,} dong', flush=True)
    kq = {'che_do': ten, 'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'hoc_tu': str(bang.dau_hoc), 'hoc_toi': str(bang.het_hoc),
          'kiem_tu': str(kiem['khung'].min()), 'kiem_toi': str(kiem['khung'].max()), 'du_lieu_toi': str(cuoi_dl),
          'so_dac_trung': len(bang.dac_trung), 'mo_hinh': os.path.basename(tep_mh),
          'tam': cham(bang, mh, LichSu(bang.hoc), kiem, cu)}

    # 3–4. tiêu chí, mưa
    kq['dat'] = all(kq['tam'][h]['thap_hon_lich_su_pt'] >= TIEU_CHI for h in NHAN)
    kq['mua'] = mua_tuan(pd.Timestamp(kq['kiem_tu']), pd.Timestamp(kq['kiem_toi']))
    kq['chua_kiem_duoc_khi_mua'] = kq['mua']['gio_mua_to'] == 0
    with open(os.path.join(ra, 'ket_qua.json'), 'w', encoding='utf-8') as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)

    het = pd.Timestamp(bang.het_hoc).strftime('%Y-%m-%dT%H:%M')
    dong = [f'# Lần train giữa kỳ — {"CHẠY THỬ trên dữ liệu đã thấy (không phải số báo cáo)" if ten == "thu" else "QĐ-040"}', '',
            f'Học {kq["hoc_tu"][:16]} → {kq["hoc_toi"][:16]}; kiểm tra {kq["kiem_tu"][:16]} → {kq["kiem_toi"][:16]}; '
            f'{kq["so_dac_trung"]} đặc trưng; tạo {kq["tao_luc"]}.', '',
            '| Tầm | Giữ nguyên | Lịch sử | Hồ sơ | GBM + hồ sơ mới | GBM cũ (08/11) | Thấp hơn lịch sử | KC 95% theo ngày |',
            '|---|---|---|---|---|---|---|---|']
    for h in NHAN:
        g = kq['tam'][h]
        dong.append(f'| {h} phút | {g["giu_nguyen"]["mae"]:.3f} | {g["lich_su"]["mae"]:.3f} | {g["ho_so"]["mae"]:.3f} | '
                    f'**{g["gbm_ls_moi"]["mae"]:.3f}** | {g.get("gbm_ls_cu", {}).get("mae", float("nan")):.3f} | '
                    f'{g["thap_hon_lich_su_pt"]:.1f}% | {g["bootstrap_so_lich_su"]["kc95"]} |')
    dong += ['', f'**Tiêu chí (thấp hơn lịch sử ≥ 10% ở cả 3 tầm): {"ĐẠT" if kq["dat"] else "KHÔNG ĐẠT"}**', '',
             f'Mưa tuần kiểm tra: lớn nhất {kq["mua"]["mua_lon_nhat_mm_h"]} mm/h, {kq["mua"]["gio_mua_to"]} giờ ≥ 5 mm/h'
             + (' → **chưa kiểm được khi mưa**.' if kq['chua_kiem_duoc_khi_mua'] else '.'), '',
             '## Chạy riêng (lâu), đúng tham số QĐ-040', '',
             f'- Học sâu (~3–6 giờ; đứt giữa chừng thì thêm `--tiep`): `python mo_hinh/hoc_sau_hcm.py gwn --ho-so --them-kenh --che-su-co --het-hoc={het}'
             f' --dau-kiem={cd["dau_kiem"].replace(" ", "T")}' + (f' --cuoi={cd["cuoi"].replace(" ", "T")}`' if cd['cuoi'] else '`'),
             f'- Ablation (~20 phút): `python mo_hinh/ablation.py --het-hoc={het} --dau-kiem={cd["dau_kiem"].replace(" ", "T")}'
             + (f' --cuoi={cd["cuoi"].replace(" ", "T")}`' if cd['cuoi'] else '`'),
             '- Chấm tuyến (chạy thật, từng ngày 27/11 → 02/12; luật QĐ-031 dùng lần chụp + hồ sơ, KHÔNG dùng mô hình dự báo):',
             '  `BO_LOI_NGUON=1 python danh_gia/cham_tuyen_that.py <ngày> --diem=zenodo --ho-so-bo-ngay`',
             '- `bash he_thong/train_giua_ky.sh` (chạy thật) đã gồm ablation + chấm tuyến; học sâu thêm `--hoc-sau`.',
             f'- Sau khi xong: đổi HET_HOC / KY_VONG của du_bao_moi.py, kiem_tuan_moi.py sang mốc {kq["hoc_toi"][:16]} (QĐ-040).']
    with open(os.path.join(ra, 'tom_tat.md'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(dong) + '\n')
    print('\n'.join(dong[4:10]))
    print(f'-> {ra} ({time.time() - t0:.0f}s)')


if __name__ == '__main__':
    main()

"""
Đường cập nhật NHANH cho API (mỗi 5 phút): chỉ kéo các lần chụp TomTom mới của hôm nay từ S3, ghép vào cạnh đồ thị,
ghi vào TẦNG NÓNG du_lieu/bac/tomtom_nong/YYYY-MM-DD/HHMM.parquet — một tệp / lần chụp, KHÔNG đụng tầng bạc.

Vì sao không chạy cap_nhat_du_lieu.sh mỗi 5 phút: quy trình đầy đủ dựng lại cả ngày + tầng vàng + dự báo + hồ sơ, mất
~46 phút (27/11/2026). Nó vẫn là nguồn CHÍNH THỨC, chạy định kỳ (vd mỗi đêm); API ưu tiên tầng bạc, chỉ dùng tầng nóng
cho lần chụp tầng bạc chưa có. Lần chụp đã vào tầng bạc thì tệp nóng tương ứng bị xóa ở lượt sau.

Thời tiết (mưa lúc đi cho định tuyến, QĐ-043): kéo dự báo theo giờ của hôm nay (dong/thoi_tiet_du_bao); có tệp giờ mới
thì chạy lại xu_ly/bac_thoi_tiet.py (~25 s, mỗi giờ một lần) — cùng bước đó của quy trình đầy đủ, tái lập từ tầng đồng.

Dự báo trực tiếp (QĐ-073, he_thong/du_bao_song.py): ghép xong lần chụp mới là tính ngay dự báo 15 / 30 / 60 phút cho API. Trạng thái
cần các lần chụp từ đầu ngày, nên mỗi lượt bù thêm tối đa BU_MOI_LUOT lần chụp cũ của hôm nay. Tắt bằng --khong-du-bao.

Khác tầng bạc: chưa có cờ L4 (Hampel cần ±30 phút xung quanh) — API không dùng cờ. "Thực tế đã xảy ra" cho lần chụp chỉ có ở
tầng nóng thì chưa có, chờ quy trình đầy đủ.

Chạy (Git Bash, từ gốc đề tài):
    python he_thong/cap_nhat_nhanh.py          một lượt
    python he_thong/cap_nhat_nhanh.py --lap    lặp mỗi 5 phút (Ctrl+C để dừng)
Chỉ ĐỌC S3 (profile thuctap-doc); tên bucket đọc từ .env (dòng S3_BUCKET=), không ghi ở đây vì repo công khai.
"""
import datetime as dt
import glob
import os
import subprocess
import sys
import time

import numpy as np
import pandas as pd

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(GOC, 'xu_ly'))
import bac_tomtom as bt  # noqa: E402

NONG = os.path.join(GOC, 'du_lieu', 'bac', 'tomtom_nong')
GIU_TOI_DA = 12          # chỉ ghép tối đa chừng này lần chụp mới nhất mỗi lượt (1 giờ): "bây giờ" mới cần
BU_MOI_LUOT = 24         # lần chụp cũ hơn của hôm nay ghép bù mỗi lượt, cho trạng thái của dự báo trực tiếp
CHU_KY_S = 300
COT = ['khung', 'chi_so', 'muc', 'toc_do', 'phu', 'phu_dong', 'dong_duong', 'co', 'nguon']


def bucket():
    with open(os.path.join(GOC, '.env'), encoding='utf-8') as f:
        for dong in f:
            if dong.startswith('S3_BUCKET='):
                return dong.split('=', 1)[1].strip()
    raise SystemExit('LOI: chua co S3_BUCKET trong .env')


def bay_gio_vn():
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None) + dt.timedelta(hours=7)


THO_THOI_TIET = os.path.join(GOC, 'du_lieu', 's3', 'dong', 'thoi_tiet_du_bao')


def keo(ngay, b, loai='tomtom_o', dich=None):
    """aws s3 sync đúng thư mục của một ngày (chỉ tải tệp mới, không xóa, không ghi lên S3)."""
    r = subprocess.run(['aws', 's3', 'sync', f's3://{b}/dong/{loai}/{ngay}', os.path.join(dich or bt.THO_AWS, ngay),
                        '--profile', 'thuctap-doc', '--region', 'ap-southeast-1', '--only-show-errors'],
                       capture_output=True, text=True)
    if r.returncode != 0:
        print('  loi keo S3:', (r.stderr or r.stdout).strip()[:200])


def khung_bac(ngay):
    tep = os.path.join(bt.RA, f'{ngay}.parquet')
    if not os.path.exists(tep):
        return set()
    return {pd.Timestamp(k) for k in pd.read_parquet(tep, columns=['khung'])['khung'].unique()}


def tep_nong(ngay, k):
    return os.path.join(NONG, ngay, f'{k:%H%M}.parquet')


def xu_ly_lan_chup(tep, dai_canh):
    """Một zip AWS -> bảng cạnh cùng cột với tầng bạc (cờ chỉ có L7)."""
    bang, _ = bt.ghep_mot(('aws', tep))
    df = bang.copy()
    df.insert(0, 'khung', pd.Timestamp(bt.khung_cua(tep)))
    dai = dai_canh[df['chi_so']]
    df['phu'] = np.minimum(100, np.round(100 * df.pop('phu_m') / dai)).astype(np.uint8)
    df['phu_dong'] = np.minimum(100, np.round(100 * df.pop('dong_m') / dai)).astype(np.uint8)
    df['co'] = np.uint16(0)
    df.loc[df['phu'].astype(int) + df['phu_dong'] < bt.PHU_TOI_THIEU, 'co'] |= bt.CO_L7
    df['co'] = df['co'].astype(np.uint16)
    df['nguon'] = pd.Categorical(['aws'] * len(df), categories=['aws', 'may'])
    return df[COT].sort_values('chi_so', ignore_index=True)


_song = None


def du_bao_song(ngay):
    """Cập nhật dự báo trực tiếp; lỗi ở đây không được làm hỏng việc cập nhật tình trạng đường."""
    global _song
    try:
        from du_bao_song import MO_HINH, DuBaoSong
        if not os.path.exists(os.path.join(MO_HINH, 'doan_f.npz')):
            return 'chua co mo hinh truc tiep'
        if _song is None or _song.ngay != ngay:
            _song = DuBaoSong(ngay)
        t0 = time.time()
        luc = _song.cap_nhat()
        return f'du bao luc {luc:%H:%M} ({time.time() - t0:.1f}s)' if luc is not None else 'khong co lan chup moi'
    except Exception as e:
        _song = None
        return f'LOI du bao: {type(e).__name__}: {e}'[:200]


def mot_luot(b, dai_canh):
    t0 = time.time()
    bay_gio = bay_gio_vn()
    ngay_xet = [f'{bay_gio:%Y-%m-%d}']
    if bay_gio.hour == 0 and bay_gio.minute < 30:                 # vừa qua nửa đêm: vét nốt lần chụp cuối hôm qua
        ngay_xet.insert(0, f'{bay_gio - dt.timedelta(days=1):%Y-%m-%d}')
    moi = 0
    for ngay in ngay_xet:
        keo(ngay, b)
        cac_zip = sorted(glob.glob(os.path.join(bt.THO_AWS, ngay, '*.zip')))
        bac = khung_bac(ngay)
        # dọn: lần chụp đã vào tầng bạc thì bỏ tệp nóng
        for t in glob.glob(os.path.join(NONG, ngay, '*.parquet')):
            k = pd.Timestamp(f'{ngay} {os.path.basename(t)[:2]}:{os.path.basename(t)[2:4]}')
            if k in bac:
                os.remove(t)
        chua = [t for t in cac_zip if pd.Timestamp(bt.khung_cua(t)) not in bac and not os.path.exists(tep_nong(ngay, bt.khung_cua(t)))]
        can = [t for t in chua if t in set(cac_zip[-GIU_TOI_DA:])]
        cu = [] if '--khong-du-bao' in sys.argv or ngay != ngay_xet[-1] else [t for t in chua if t not in can][-BU_MOI_LUOT:]
        for t in can:
            df = xu_ly_lan_chup(t, dai_canh)
            ra = tep_nong(ngay, bt.khung_cua(t))
            os.makedirs(os.path.dirname(ra), exist_ok=True)
            df.to_parquet(ra + '.tam', index=False, compression='zstd')
            os.replace(ra + '.tam', ra)                                   # API không bao giờ đọc tệp viết dở
            moi += 1
        if can and '--khong-du-bao' not in sys.argv and ngay == ngay_xet[-1]:
            print('  ' + du_bao_song(ngay), flush=True)                   # có số "bây giờ" trước, rồi mới bù giờ cũ
        for t in cu:
            ra = tep_nong(ngay, bt.khung_cua(t))
            xu_ly_lan_chup(t, dai_canh).to_parquet(ra + '.tam', index=False, compression='zstd')
            os.replace(ra + '.tam', ra)
        if cu:
            print(f'  bu {len(cu)} lan chup cu; ' + du_bao_song(ngay), flush=True)
    # Thời tiết: có giờ mới thì dựng lại tầng bạc thời tiết (mưa theo trời lúc đi)
    ngay = ngay_xet[-1]
    truoc = len(glob.glob(os.path.join(THO_THOI_TIET, ngay, '*')))
    keo(ngay, b, 'thoi_tiet_du_bao', THO_THOI_TIET)
    them_gio = len(glob.glob(os.path.join(THO_THOI_TIET, ngay, '*'))) - truoc
    if them_gio > 0:
        r = subprocess.run([sys.executable, os.path.join(GOC, 'xu_ly', 'bac_thoi_tiet.py')], capture_output=True, text=True,
                           encoding='utf-8', errors='replace', env={**os.environ, 'PYTHONIOENCODING': 'utf-8'})
        print(f'  thoi tiet: +{them_gio} gio moi, dung lai bac_thoi_tiet ({"xong" if r.returncode == 0 else "LOI " + r.stderr[-200:]})')
    tat_ca = sorted(glob.glob(os.path.join(NONG, '*', '*.parquet')))
    cuoi = tat_ca[-1].replace(NONG, '').strip(os.sep) if tat_ca else '—'
    print(f'{bay_gio:%H:%M:%S} +{moi} lan chup nong, tang nong {len(tat_ca)} tep, moi nhat {cuoi}, {time.time() - t0:.0f}s', flush=True)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    from ghep_tomtom import TEP_CANH
    b = bucket()
    dai_canh = pd.read_parquet(TEP_CANH, columns=['dai'])['dai'].to_numpy()
    while True:
        mot_luot(b, dai_canh)
        if '--lap' not in sys.argv:
            break
        time.sleep(CHU_KY_S)


if __name__ == '__main__':
    main()

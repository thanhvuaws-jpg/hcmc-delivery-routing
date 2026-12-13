"""
Khoảng NGUỒN dữ liệu trả SAI — khác khoảng THIẾU lượt chụp (khoang_trong.parquet đã đếm việc đó). Phát hiện 20/11/2026.

31/10/2026 06:15 → 22:50: TomTom trả "đường trống" cho gần như cả thành phố: 92–100% ô có mức ≥ 97 ở MỌI lượt ban ngày,
km/h trung bình ~31 (≈ trung vị tốc độ đường trống 30), dù đủ 288/288 lượt và log Lambda không lỗi. Ban ngày của mọi
ngày khác (29/10 → 20/11) cao nhất chỉ 64% ô (sáng Chủ nhật 01/11 07:05), nên ngưỡng 85% nằm giữa hai nhóm.

01/12/2026 08:15 → 09:45 (bắt được 08/12 khi chạy lần train giữa kỳ, QĐ-040 bổ sung 08/12): cùng kiểu, ngay giờ cao điểm
sáng thứ Ba. 92–96% ô mức ≥ 97 ở 08:30 → 09:25, km/h TB ~30,7 (thứ Ba 17/11, thứ Tư 25/11 cùng giờ: 15–17%, ~21 km/h),
vẫn đủ ~33 nghìn ô / lượt. Hai đầu khoảng: các lượt có tỉ lệ ô trống cao hơn trung vị cùng giờ của 6 ngày thường
(17, 18, 19, 20, 25, 26/11) quá 4,4 điểm — 4,4 là độ lệch lớn nhất của chính 6 ngày đó. 08:15 (+5,8) → 09:45 (+6,1) liền
mạch; 08:10 và 09:50 không vượt.

Công tắc BO_LOI_NGUON (biến môi trường, mặc định TẮT): bật = các lượt chụp 5 phút trong LOI_NGUON coi là THIẾU ở tầng
vàng (xu_ly/vang.py: r, kmh = NaN -> độ trễ "hôm qua / tuần trước", nhãn y_*, hồ sơ, "tình trạng chung" tự trống theo)
và ở hồ sơ tốc độ của tìm đường / API (dinh_tuyen/mo_hinh_toc_do.py). Tầng bạc, tầng đồng KHÔNG đổi.
Tắt để mọi số đã báo (QĐ-026, QĐ-032, QĐ-034, chấm tuyến 14 ngày) và mô hình đã lưu còn tái lập được; BẬT từ lần train
giữa kỳ ~03/12 (QĐ-039, đổi từ QĐ-035 A):  BO_LOI_NGUON=1 bash he_thong/cap_nhat_du_lieu.sh
kiem_du_lieu.py dùng tệp này để bắt khoảng MỚI: lượt ban ngày nào vượt ngưỡng mà không nằm trong LOI_NGUON thì KHÔNG ĐẠT;
khi công tắc bật thì còn kiểm tầng vàng không còn r ở khung 15 phút nằm trọn trong khoảng lỗi.
"""
import os

import numpy as np
import pandas as pd

NGUONG_DUONG_TRONG = 0.85           # tỉ lệ ô (có phần mở) mức ≥ MUC_TRONG trong MỘT lượt chụp ban ngày
MUC_TRONG = 97
GIO_BAN_NGAY = (7, 21)              # [7h, 21h)
LOI_NGUON = [
    ('2026-10-31 06:15', '2026-10-31 22:50', 'TomTom trả đường trống toàn thành phố (cả mức tương đối lẫn km/h)'),
    ('2026-12-01 08:15', '2026-12-01 09:45', 'TomTom trả đường trống toàn thành phố giờ cao điểm sáng (mức + km/h)'),
    ('2026-12-10 04:50', '2026-12-10 09:05', 'TomTom trả đường trống đóng băng (100% ô, 31,2 km/h, số ô đứng yên) — QĐ-072'),
]


def luot_nghi_loi(s):
    """Tỉ lệ ô đường trống của các lượt chụp ban ngày vượt ngưỡng. s: bảng tomtom_canh (khung, muc, phu)."""
    s = s[s['phu'] > 0]
    gio = s['khung'].dt.hour
    s = s[(gio >= GIO_BAN_NGAY[0]) & (gio < GIO_BAN_NGAY[1])]
    ty_le = (s['muc'] >= MUC_TRONG).groupby(s['khung']).mean()
    return ty_le[ty_le >= NGUONG_DUONG_TRONG]


def trong_khoang_da_biet(khung):
    """Mảng bool: khung nào nằm trong một khoảng LOI_NGUON (tính cả hai đầu)."""
    k = pd.DatetimeIndex(khung)
    m = np.zeros(len(k), bool)
    for tu, den, _ in LOI_NGUON:
        m |= (k >= pd.Timestamp(tu)) & (k <= pd.Timestamp(den))
    return m


def bat_bo_loi():
    """Công tắc BO_LOI_NGUON: '1' / 'true' / 'co' = bỏ các khoảng LOI_NGUON (xem đầu tệp). Mặc định tắt."""
    return os.environ.get('BO_LOI_NGUON', '').strip().lower() in ('1', 'true', 'co', 'yes')


def khung_15_nam_tron(khung):
    """Mảng bool: khung 15 phút (đầu khung t, gồm các lượt t, t+5, t+10) có MỌI lượt nằm trong một khoảng LOI_NGUON."""
    k = pd.DatetimeIndex(khung)
    return trong_khoang_da_biet(k) & trong_khoang_da_biet(k + pd.Timedelta(minutes=10))

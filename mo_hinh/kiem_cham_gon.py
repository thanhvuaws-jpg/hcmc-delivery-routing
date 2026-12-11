"""
QĐ-058 (ghi TRƯỚC khi chạy): chấm trên bảng gọn (cham_gon.cham + BangGon) phải ra đúng từng số như cách cũ
(thu_lay_mau.cham + BangHoc), trên dữ liệu thật — và tốn bao nhiêu bộ nhớ.
  Như QĐ-056: học tới 02/12 19:45, chấm bộ ô chặt 03/12 → 08/12, 3 tầm, 3 mô hình mỗi tầm (100 / 50 / 30%).
  Luật: mã băm của yt, r, giờ, ngày, LS và dự báo của cả 3 mô hình trùng nhau ở cả 3 tầm; MAE ra đúng số đã báo ở
        QĐ-056 (LS 6,489 / 6,494 / 6,507; 100% 5,273 / 5,795 / 5,897; 50% 5,271 / 5,799 / 5,906; 30% 5,273 / 5,796 / 5,910).

Chạy:  BO_LOI_NGUON=1 python kiem_cham_gon.py      (~30 phút; mỗi bước một tiến trình con, chạy lại thì bỏ qua bước đã có)
Ra:    mo_hinh/ket_qua/kiem_cham_gon/ket_qua.json (không lên git)
"""
import hashlib
import json
import os
import subprocess
import sys
import time

import joblib
import numpy as np

import thu_lay_mau
from cham_gon import cham as cham_gon
from dac_trung import BangGon
from do_cay_to import XAC
from kiem_bang_gon import bo_nho
from moc_so_sanh import RA
from thu_lay_mau import CAU, mae, tep

RA_K = os.path.join(RA, 'kiem_cham_gon')
TAM = ['15', '30', '60']
DA_BAO = {'15': {'lich_su': 6.489, '100': 5.273, '50': 5.271, '30': 5.273},
          '30': {'lich_su': 6.494, '100': 5.795, '50': 5.799, '30': 5.796},
          '60': {'lich_su': 6.507, '100': 5.897, '50': 5.906, '30': 5.910}}


def bam(x):
    x = np.asarray(x)
    if x.dtype == object:
        return hashlib.sha256('\n'.join(map(str, x)).encode()).hexdigest()
    return hashlib.sha256(str(x.dtype).encode() + np.ascontiguousarray(x).tobytes()).hexdigest()


def mo_hinh(h):
    return {'100': joblib.load(CAU[h]['tep_100']), '50': joblib.load(tep(h, 0.5)), '30': joblib.load(tep(h, 0.3))}


def tom_tat(c, nhan):
    yt = c['yt']
    return {'o': int(len(yt)),
            'bam': {**{k: bam(c[k]) for k in ('yt', 'r', 'gio', 'ngay', 'ls')}, **{f'du_{k}': bam(v) for k, v in c['du'].items()}},
            'mae': {'lich_su': mae(yt, c['ls']), **{k: mae(yt, v) for k, v in c['du'].items()}},
            'bo_nho': bo_nho(nhan)}


def buoc(duong, h):
    t = time.time()
    mh = mo_hinh(h)
    if duong == 'cu':
        c = thu_lay_mau.cham(h, mh)
    else:
        bang = BangGon(het_hoc=XAC['het_hoc'], cuoi=XAC['cuoi'], ho_so_thu=True)
        bo_nho(f'moi {h} phut: dung bang xong')
        c = cham_gon(bang, h, mh, CAU[h]['goc'], XAC['dau'], XAC['cuoi'])
    kq = tom_tat(c, f'{duong} {h} phut: cham xong')
    kq['giay'] = round(time.time() - t)
    return kq


def tep_buoc(duong, h):
    return os.path.join(RA_K, f'{duong}_{h}.json')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    if len(sys.argv) == 3 and sys.argv[1] in ('--cu', '--moi'):
        duong, h = sys.argv[1][2:], sys.argv[2]
        kq = buoc(duong, h)
        with open(tep_buoc(duong, h), 'w', encoding='utf-8') as g:
            json.dump(kq, g, ensure_ascii=False, indent=1)
        return
    os.makedirs(RA_K, exist_ok=True)
    try:                            # nhường máy cho người dùng; tiến trình con thừa hưởng mức này (không đổi kết quả)
        import psutil
        psutil.Process().nice(psutil.BELOW_NORMAL_PRIORITY_CLASS)
    except Exception:
        pass
    t0 = time.time()
    for duong in ('moi', 'cu'):
        for h in TAM:
            if os.path.exists(tep_buoc(duong, h)):
                print(f'{duong} {h} phut: da co, bo qua', flush=True)
                continue
            t = time.time()
            r = subprocess.run([sys.executable, os.path.abspath(__file__), f'--{duong}', h])
            if r.returncode != 0:
                sys.exit(f'LOI: buoc {duong} {h} phut thoat ma {r.returncode}')
            print(f'{duong} {h} phut xong ({time.time() - t:.0f}s)', flush=True)
    kq = {'tao_luc': time.strftime('%Y-%m-%d %H:%M:%S'), 'tam': {}}
    dat = True
    for h in TAM:
        with open(tep_buoc('cu', h), encoding='utf-8') as g:
            cu = json.load(g)
        with open(tep_buoc('moi', h), encoding='utf-8') as g:
            moi = json.load(g)
        lech_bam = [k for k in cu['bam'] if cu['bam'][k] != moi['bam'].get(k)]
        lech_so = [f'{k}: {moi["mae"][k]} (da bao {v})' for k, v in DA_BAO[h].items() if abs(moi['mae'][k] - v) > 0.0005]
        ok = not lech_bam and not lech_so and cu['o'] == moi['o']
        dat = dat and ok
        kq['tam'][h] = {'dat': ok, 'lech_bam': lech_bam, 'lech_so': lech_so, 'cu': cu, 'moi': moi}
        print(f'{h} phut | {moi["o"]:,} o | bam {"KHOP" if not lech_bam else "LECH " + str(lech_bam)} | '
              f'MAE {moi["mae"]} {"dung so da bao" if not lech_so else "LECH " + str(lech_so)} | dinh cu '
              f'{cu["bo_nho"]["dinh"]} GiB -> moi {moi["bo_nho"]["dinh"]} GiB', flush=True)
    kq['dat'] = dat
    with open(os.path.join(RA_K, 'ket_qua.json'), 'w', encoding='utf-8') as g:
        json.dump(kq, g, ensure_ascii=False, indent=1)
    print(f'{"DAT" if dat else "KHONG DAT"} ca 3 tam ({time.time() - t0:.0f}s) -> {RA_K}', flush=True)
    if not dat:
        sys.exit(1)


if __name__ == '__main__':
    main()

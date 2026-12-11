"""
Chốt chặn bí mật cho repo thực tập (pre-commit).

Chặn commit khi:
  - có tệp *.env, *.pem, he_thong/vps/vps.json, thư mục .aws/ hoặc du_lieu/ trong danh sách commit;
  - có dòng thêm mới chứa GIÁ TRỊ của bất kỳ biến nào trong .env, he_thong/vps/api.env,
    he_thong/vps/.env (key TomTom, khóa AWS, mật khẩu API, token tunnel…),
    hoặc IP / tên miền VPS trong he_thong/vps/vps.json.

Không in giá trị bí mật ra màn hình — chỉ báo tên biến và tên tệp.
"""
import json
import os
import subprocess
import sys

GOC = subprocess.run(['git', 'rev-parse', '--show-toplevel'], capture_output=True, text=True).stdout.strip()


TEP_ENV = ['.env', 'he_thong/vps/api.env', 'he_thong/vps/.env']
TEP_VPS = 'he_thong/vps/vps.json'          # IP + tên miền VPS (QĐ-062)
KHOA_VPS = ['dia_chi', 'ten_mien']


def gia_tri_bi_mat():
    ra = {}
    for tuong_doi in TEP_ENV:
        tep = os.path.join(GOC, tuong_doi)
        if not os.path.exists(tep):
            continue
        for dong in open(tep, encoding='utf-8'):
            dong = dong.strip()
            if '=' in dong and not dong.startswith('#'):
                k, v = dong.split('=', 1)
                v = v.strip().strip('"').strip("'")
                if len(v) >= 8:
                    ra[f'{k.strip()} ({tuong_doi})'] = v
    tep = os.path.join(GOC, TEP_VPS)
    if os.path.exists(tep):
        try:
            cau_hinh = json.load(open(tep, encoding='utf-8'))
        except ValueError:
            cau_hinh = {}
        for k in KHOA_VPS:
            v = cau_hinh.get(k)
            if isinstance(v, str) and len(v) >= 6:
                ra[f'{k} ({TEP_VPS})'] = v
    return ra


def main():
    tep_commit = subprocess.run(['git', 'diff', '--cached', '--name-only'],
                                capture_output=True, text=True, encoding='utf-8').stdout.split('\n')
    loi = []
    for t in filter(None, tep_commit):
        ten = t.replace('\\', '/')
        if ten.endswith('.env') or ten.endswith('.pem') \
                or ten in (TEP_VPS, 'he_thong/vps/dan_token_vao_day.txt') \
                or ten.startswith('du_lieu/') or '/.aws/' in '/' + ten:
            loi.append(f'khong duoc commit tep: {ten}')

    bi_mat = gia_tri_bi_mat()
    if bi_mat:
        khac = subprocess.run(['git', 'diff', '--cached', '-U0'], capture_output=True,
                              text=True, encoding='utf-8', errors='replace').stdout
        tep_hien = '?'
        for dong in khac.split('\n'):
            if dong.startswith('+++ '):
                tep_hien = dong[6:] if dong.startswith('+++ b/') else dong[4:]
            elif dong.startswith('+') and not dong.startswith('+++'):
                for ten, gt in bi_mat.items():
                    if gt in dong:
                        loi.append(f'{tep_hien}: co gia tri bi mat {ten}')

    if loi:
        print('CHAN COMMIT — co bi mat:', file=sys.stderr)
        for l in sorted(set(loi)):
            print('  ' + l, file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

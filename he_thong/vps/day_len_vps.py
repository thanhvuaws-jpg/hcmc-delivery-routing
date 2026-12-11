"""Đưa API thực tập (định tuyến + dự báo + web demo) lên VPS bằng Docker, vào thư mục RIÊNG /opt/thuctap (QĐ-062).
Không đụng đồ án trên cùng máy (/opt/royal, container resto_*, Caddy, tường lửa). Không gắn cổng nào ra máy chủ.
Dùng từ máy này: --ham (đường hầm SSH, không ra Internet). Ra Internet chỉ khi chạy --mo-link (link tạm, QĐ-063).

    python he_thong/vps/day_len_vps.py                gửi mã + dữ liệu mới / khác, build, chạy, tự kiểm
    python he_thong/vps/day_len_vps.py --chi-du-lieu  chỉ gửi dữ liệu mới / khác rồi khởi động lại API (không build)
    python he_thong/vps/day_len_vps.py --kiem         chỉ chạy bộ tự kiểm trên VPS
    python he_thong/vps/day_len_vps.py --ham [cổng]   dùng API trên VPS từ máy này qua đường hầm SSH, KHÔNG ra Internet:
                                                      mở http://localhost:8771 (mặc định), Ctrl+C để đóng
    python he_thong/vps/day_len_vps.py --mo-link      BẬT link tạm ra Internet (Cloudflare Quick Tunnel, không cần tên
                                                      miền): in ra địa chỉ https://....trycloudflare.com và tự kiểm
    python he_thong/vps/day_len_vps.py --tat-link     TẮT link tạm (API vẫn chạy trong VPS)
    python he_thong/vps/day_len_vps.py --trang-thai   (kèm link tạm nếu đang bật)
    python he_thong/vps/day_len_vps.py --nhat-ky api|tunnel|link
    python he_thong/vps/day_len_vps.py --dung         tắt (giữ mã + dữ liệu)
    python he_thong/vps/day_len_vps.py --go-sach --that   GỠ HẲN: container, ảnh, mạng, thư mục /opt/thuctap

Cần (nằm cạnh tệp này, KHÔNG lên git — xem .gitignore):
  vps.json                {"dia_chi": ..., "nguoi_dung": "root", "khoa_ssh": "~/.ssh/...", "ten_mien": ...}
  dan_token_vao_day.txt   (tùy chọn) lệnh "cloudflared ... --token ..." hoặc chỉ token của tunnel Cloudflare
Lần đầu chạy, script tự sinh api.env với API_MAT_KHAU ngẫu nhiên 24 ký tự (không in ra màn hình; muốn đổi thì sửa
api.env rồi chạy lại). Dữ liệu là ảnh chụp từ máy này: chạy he_thong/cap_nhat_du_lieu.sh trước rồi --chi-du-lieu.
"""
import io
import json
import os
import re
import secrets
import string
import subprocess
import sys
import tarfile
import time
from pathlib import Path

DAY = Path(__file__).resolve().parent
GOC = DAY.parent.parent
VPS = '/opt/thuctap'
# Mã đưa vào image (dò 12/12/2026: chạy đủ mọi đường API ở máy, ghi lại tệp nào được mở).
MA = ['he_thong/api', 'he_thong/tro_ly_luat', 'he_thong/web', 'dinh_tuyen', 'xu_ly/loi_nguon.py']
# Dữ liệu gắn vào container, chỉ đọc. Thư mục thì gửi cả thư mục; dự báo chỉ gửi tệp mới nhất (API đọc tệp cuối theo tên).
DU_LIEU = ['du_lieu/bac', 'du_lieu/do_thi', 'du_lieu/ban_do/osm_poi_vung_tomtom.json',
           'du_lieu/ban_do/osm_dia_diem_vung_tomtom.json', 'du_lieu/luat/doan.parquet']
LUC_KIEM = '2026-12-05T08:00'       # nằm trong khoảng dự báo của mô hình chốt (QĐ-061)


def cau_hinh():
    tep = DAY / 'vps.json'
    if not tep.exists():
        sys.exit(f'Thieu {tep} (dia_chi, nguoi_dung, khoa_ssh, ten_mien)')
    return json.loads(tep.read_text(encoding='utf-8'))


CH = cau_hinh()
DICH = f"{CH.get('nguoi_dung', 'root')}@{CH['dia_chi']}"
SSH = ['-i', os.path.expanduser(CH['khoa_ssh']), '-o', 'BatchMode=yes', '-o', 'ConnectTimeout=20',
       '-o', 'StrictHostKeyChecking=accept-new', '-o', 'ServerAliveInterval=30']


def che(chu):
    return chu.replace(CH['dia_chi'], '<ip VPS>')


def ssh(lenh, in_ra=True, dau_vao=None):
    r = subprocess.run(['ssh', *SSH, DICH, lenh], input=dau_vao, capture_output=True)
    out = che((r.stdout + r.stderr).decode('utf-8', 'replace'))
    if in_ra and out.strip():
        print(out.rstrip(), flush=True)
    return r.returncode, out


def gui_tep(noi_dung: bytes, duong_dan_vps: str, quyen='600'):
    ma, _ = ssh(f"umask 077 && cat > '{duong_dan_vps}' && chmod {quyen} '{duong_dan_vps}'", in_ra=False,
                dau_vao=noi_dung)
    if ma:
        sys.exit(f'Khong gui duoc {duong_dan_vps}')


def doc_env(tep: Path) -> dict:
    if not tep.exists():
        return {}
    ra = {}
    for dong in tep.read_text(encoding='utf-8').splitlines():
        if '=' in dong and not dong.lstrip().startswith('#'):
            k, v = dong.split('=', 1)
            ra[k.strip()] = v.strip()
    return ra


def ghi_env(tep: Path, d: dict, dau=''):
    tep.write_text(dau + ''.join(f'{k}={v}\n' for k, v in d.items()), encoding='utf-8', newline='\n')


def ngau_nhien(n):
    bang = string.ascii_letters + string.digits
    return ''.join(secrets.choice(bang) for _ in range(n))


def chuan_bi_env():
    """api.env (mật khẩu API) sinh lần đầu, giữ nguyên các lần sau. .env (compose) chỉ chứa TUNNEL_TOKEN nếu đã dán."""
    api = doc_env(DAY / 'api.env')
    api.setdefault('API_MAT_KHAU', ngau_nhien(24))
    if len(api['API_MAT_KHAU']) < 12:
        sys.exit('API_MAT_KHAU trong api.env qua ngan (can it nhat 12 ky tu)')
    ghi_env(DAY / 'api.env', api, '# Bien cua API thuc tap tren VPS (QĐ-062). KHONG dua len git.\n')
    env = doc_env(DAY / '.env')
    dan_tep = DAY / 'dan_token_vao_day.txt'
    dan = dan_tep.read_text(encoding='utf-8').strip() if dan_tep.exists() else ''
    if dan:
        m = re.search(r'--token\s+(\S+)', dan)
        token = m.group(1) if m else dan.split()[-1]
        if not re.fullmatch(r'[A-Za-z0-9_\-=.]{40,}', token):
            sys.exit('Noi dung dan_token_vao_day.txt khong giong token tunnel (kiem tra lai lenh da dan)')
        env['TUNNEL_TOKEN'] = token
    ghi_env(DAY / '.env', env, '# Bien cho docker compose tren VPS (QĐ-062). KHONG dua len git.\n')
    return api, env


def _chuan_hoa(ti: tarfile.TarInfo):
    """Tệp từ Windows: quyền 644 / 755, chủ root — không để tệp ghi được cho mọi người trên VPS."""
    if '__pycache__' in ti.name or ti.name.endswith('.pyc'):
        return None
    ti.uid = ti.gid = 0
    ti.uname = ti.gname = 'root'
    ti.mode = 0o755 if ti.isdir() else 0o644
    return ti


def dong_goi_ma() -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode='w:gz') as tar:
        for ten in ('Dockerfile', 'requirements.txt'):
            tar.add(DAY / ten, arcname=ten, filter=_chuan_hoa)
        for ten in MA:
            p = GOC / ten
            if p.is_dir():
                for f in sorted(p.iterdir()):
                    if f.is_file() and f.suffix in ('.py', '.html'):
                        tar.add(f, arcname=f'{ten}/{f.name}', filter=_chuan_hoa)
            else:
                tar.add(p, arcname=ten, filter=_chuan_hoa)
    return buf.getvalue()


def danh_sach_du_lieu() -> dict:
    """{đường dẫn trên VPS (tính từ /opt/thuctap): tệp ở máy}."""
    ds = {}
    for ten in DU_LIEU:
        p = GOC / ten
        if p.is_dir():
            for f in sorted(p.rglob('*')):
                if f.is_file():
                    ds[f.relative_to(GOC).as_posix()] = f
        elif p.exists():
            ds[ten] = p
        else:
            print(f'  (bo qua, khong co o may: {ten})')
    du_bao = sorted((GOC / 'mo_hinh' / 'ket_qua').glob('du_bao_gbm_ls_*.parquet'))
    if not du_bao:
        sys.exit('Chua co tep du bao mo_hinh/ket_qua/du_bao_gbm_ls_*.parquet (chay mo_hinh/du_bao_moi.py)')
    for f in (du_bao[-1], du_bao[-1].with_suffix('.json')):
        if f.exists():
            ds[f'ket_qua/{f.name}'] = f
    return ds


def dong_bo_du_lieu() -> bool:
    """Gửi tệp mới / khác (so cỡ + giờ sửa), xóa tệp trên VPS không còn trong danh sách. Trả về True nếu có đổi."""
    ds = danh_sach_du_lieu()
    ma, out = ssh(f"mkdir -p {VPS}/du_lieu {VPS}/ket_qua && cd {VPS} && "
                  "find du_lieu ket_qua -type f -printf '%p\\t%s\\t%T@\\n'", in_ra=False)
    if ma:
        sys.exit('Khong doc duoc danh sach tep tren VPS:\n' + out)
    tren = {}
    for dong in out.splitlines():
        phan = dong.split('\t')
        if len(phan) == 3:
            tren[phan[0]] = (int(phan[1]), int(float(phan[2])))
    gui = [k for k, f in ds.items() if tren.get(k) != (f.stat().st_size, int(f.stat().st_mtime))]
    thua = [k for k in tren if k not in ds and re.fullmatch(r'(du_lieu|ket_qua)/[\w./\-]+', k) and '..' not in k]
    tong = sum(ds[k].stat().st_size for k in gui)
    print(f'Du lieu: {len(ds)} tep ({sum(f.stat().st_size for f in ds.values()) / 1e6:.0f} MB); '
          f'can gui {len(gui)} tep ({tong / 1e6:.0f} MB), xoa {len(thua)} tep thua', flush=True)
    if thua:
        ssh(f"cd {VPS} && xargs -d '\\n' rm -f --", dau_vao='\n'.join(thua).encode())
    if not gui:
        return bool(thua)
    t0, da, moc = time.time(), 0, 0
    p = subprocess.Popen(['ssh', *SSH, DICH, f'cd {VPS} && tar xf - --no-same-owner'], stdin=subprocess.PIPE,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    with tarfile.open(fileobj=p.stdin, mode='w|') as tar:
        for k in gui:
            tar.add(ds[k], arcname=k, filter=_chuan_hoa)
            da += ds[k].stat().st_size
            if da - moc >= 100e6 or k == gui[-1]:
                moc = da
                tg = time.time() - t0
                print(f'  {da / 1e6:6.0f} / {tong / 1e6:.0f} MB  ({da / 1e6 / max(tg, 1e-9):.1f} MB/s)', flush=True)
    p.stdin.close()
    out, loi = p.communicate()
    if p.returncode:
        sys.exit('Gui du lieu loi: ' + che((out + loi).decode('utf-8', 'replace')))
    print(f'Gui xong {tong / 1e6:.0f} MB trong {time.time() - t0:.0f}s', flush=True)
    return True


def compose(lenh, co_tunnel, ho_so=None):
    hs = ('--profile tunnel ' if co_tunnel else '') + (f'--profile {ho_so} ' if ho_so else '')
    return ssh(f"bash -c 'set -o pipefail; cd {VPS} && docker compose {hs}{lenh} 2>&1 | tail -30'")


def cho_san_sang(gioi_han_s=240):
    t0 = time.time()
    while time.time() - t0 < gioi_han_s:
        _, out = ssh("docker inspect -f '{{.State.Health.Status}}' thuctap_api", in_ra=False)
        if out.strip() == 'healthy':
            print(f'API san sang sau {time.time() - t0:.0f}s', flush=True)
            return True
        time.sleep(5)
    print('API chua san sang. Xem: python he_thong/vps/day_len_vps.py --nhat-ky api')
    return False


KIEM = r'''
import json, os, urllib.request as u
MK = os.environ['API_MAT_KHAU']
def goi(duong, mk=True):
    r = u.Request('http://127.0.0.1:8770' + duong, headers={'Authorization': 'Bearer ' + MK} if mk else {})
    try:
        with u.urlopen(r, timeout=120) as f:
            return f.status, json.loads(f.read())
    except u.HTTPError as e:
        return e.code, None
s, tt = goi('/api/thong-tin')
print('thong-tin', s, '| ngay', tt['ngay'][0], '->', tt['ngay'][-1], '| moi nhat', tt['moi_nhat'],
      '| khoang du bao', tt['khoang_du_bao'])
for tam in (15, 30, 45, 60):
    s, d = goi('/api/du-bao?luc=LUC&tam=%d' % tam)
    print('du-bao %2d phut' % tam, s, '| so doan', len(d['doan']), '| r', min(d['r']), '-', max(d['r']),
          '| khung dich', d['khung_dich'])
print('khong mat khau ->', goi('/api/thong-tin', mk=False)[0])
'''.replace('LUC', LUC_KIEM)


def kiem():
    print('== Tu kiem trong container')
    ma, _ = ssh('docker exec -i thuctap_api python -', dau_vao=KIEM.encode())
    print('== Do an (chi doc, khong dung toi)')
    ssh("docker ps --filter name=resto_ --format '{{.Names}}  {{.Status}}'; "
        "ls -l --time-style=+%F_%T /opt/royal/trang_thai_bao_tri/ 2>/dev/null | tail -n +2")
    return ma == 0


MAU_LINK = re.compile(r'https://[a-z0-9-]+\.trycloudflare\.com')


def link_dang_bat():
    """Địa chỉ link tạm nếu container thuctap_link đang chạy, không thì None."""
    _, chay = ssh("docker inspect -f '{{.State.Running}}' thuctap_link 2>/dev/null", in_ra=False)
    if chay.strip() != 'true':
        return None
    _, log = ssh('docker logs thuctap_link 2>&1 | tail -200', in_ra=False)
    tim = [t for t in MAU_LINK.findall(log) if not t.startswith('https://api.')]   # api.trycloudflare.com: chỗ xin link
    return tim[-1] if tim else None


def kiem_link(link, gioi_han_s=90):
    """Từ máy này gọi vào link: trang "/" phải 200 (giao diện, không dữ liệu), /api/... không mật khẩu phải 401."""
    import urllib.error
    import urllib.request
    t0, kq = time.time(), {}
    while time.time() - t0 < gioi_han_s:
        try:
            for duong, mong in (('/', 200), ('/api/thong-tin', 401)):
                try:
                    with urllib.request.urlopen(urllib.request.Request(link + duong, headers={'User-Agent': 'kiem'}),
                                                timeout=20) as f:
                        kq[duong] = f.status
                except urllib.error.HTTPError as e:
                    kq[duong] = e.code
            if kq == {'/': 200, '/api/thong-tin': 401}:
                print(f'Kiem tu ngoai vao: trang "/" -> 200, /api/thong-tin khong mat khau -> 401  (dat, {time.time() - t0:.0f}s)')
                return True
        except (urllib.error.URLError, OSError):
            pass                        # tên miền tạm cần vài giây mới phân giải được
        time.sleep(5)
    print(f'Kiem tu ngoai vao CHUA DAT sau {gioi_han_s}s: {kq or "chua ket noi duoc"}. Xem: --nhat-ky link')
    return False


def mo_link():
    """Bật link tạm (Quick Tunnel). API phải đang chạy và có mật khẩu (dữ liệu TomTom không được mở công khai)."""
    _, khoe = ssh("docker inspect -f '{{.State.Health.Status}}' thuctap_api 2>/dev/null", in_ra=False)
    if khoe.strip() != 'healthy':
        sys.exit('API tren VPS chua chay / chua khoe: chay day_len_vps.py truoc')
    co = link_dang_bat()
    if co:
        print(f'Link tam DANG BAT san: {co}')
        return
    gui_tep((DAY / 'docker-compose.yml').read_bytes(), f'{VPS}/docker-compose.yml', '644')
    ma, _ = compose('up -d link', False, ho_so='link')
    if ma:
        sys.exit('Khong bat duoc link tam, xem o tren')
    t0 = time.time()
    while time.time() - t0 < 60:
        link = link_dang_bat()
        if link:
            print(f'\nLINK TAM: {link}\n  - moi lan bat la dia chi MOI; tat: day_len_vps.py --tat-link'
                  f'\n  - trang web hoi mat khau: API_MAT_KHAU trong he_thong/vps/api.env')
            kiem_link(link)
            return
        time.sleep(3)
    print('Chua lay duoc dia chi link sau 60s. Xem: python he_thong/vps/day_len_vps.py --nhat-ky link')


def tat_link():
    ssh("docker rm -f thuctap_link >/dev/null 2>&1; "
        "docker ps -a --filter name=thuctap_link --format '{{.Names}} {{.Status}}' | grep . || echo 'Link tam: da tat'")


def ham(cong=8771):
    """Dùng API trên VPS từ máy này mà KHÔNG mở ra Internet: đường hầm SSH tới container, chỉ nghe 127.0.0.1."""
    ma, ip = ssh("docker inspect -f '{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}' thuctap_api",
                 in_ra=False)
    ip = ip.strip()
    if ma or not re.fullmatch(r'\d+\.\d+\.\d+\.\d+', ip):
        sys.exit('Khong lay duoc dia chi container thuctap_api (API chua chay? xem --trang-thai)')
    print(f'Duong ham SSH: http://localhost:{cong}  ->  thuctap_api trong VPS. Chi may nay vao duoc, khong ra Internet.')
    print('Mat khau: dong API_MAT_KHAU trong he_thong/vps/api.env. Bam Ctrl+C de dong duong ham.', flush=True)
    try:
        r = subprocess.run(['ssh', *SSH, '-N', '-o', 'ExitOnForwardFailure=yes',
                            '-L', f'127.0.0.1:{cong}:{ip}:8770', DICH])
        if r.returncode:
            print(f'Duong ham dung (ma {r.returncode}). Neu bao cong dang ban: --ham {cong + 1}')
    except KeyboardInterrupt:
        pass
    print('Da dong duong ham.')


def trang_thai():
    ssh(f"cd {VPS} 2>/dev/null && docker compose --profile tunnel --profile link ps "
        "--format '{{.Name}}  {{.Status}}'; "
        "docker stats --no-stream --format '{{.Name}}  CPU {{.CPUPerc}}  RAM {{.MemUsage}}' "
        "$(docker ps -q --filter name=thuctap_) 2>/dev/null; "
        "docker inspect thuctap_tunnel >/dev/null 2>&1 && "
        "docker logs thuctap_tunnel 2>&1 | grep -iE 'Registered tunnel connection|error|ERR' | tail -4; "
        f"du -sh {VPS} 2>/dev/null; free -h | head -2; df -h / | tail -1")
    link = link_dang_bat()
    print(f'Link tam: {link} (DANG MO ra Internet)' if link else 'Link tam: tat')


def trien_khai(chi_du_lieu=False):
    t0 = time.time()
    api, env = chuan_bi_env()
    co_tunnel = bool(env.get('TUNNEL_TOKEN'))
    ma, _ = ssh(f'mkdir -p {VPS} && chmod 750 {VPS} && docker compose version --short')
    if ma:
        sys.exit('Khong SSH duoc vao VPS hoac VPS thieu docker compose')
    gui_tep((DAY / 'docker-compose.yml').read_bytes(), f'{VPS}/docker-compose.yml', '644')
    gui_tep((DAY / 'api.env').read_bytes(), f'{VPS}/api.env')
    gui_tep((DAY / '.env').read_bytes(), f'{VPS}/.env')
    if not chi_du_lieu:
        goi = dong_goi_ma()
        print(f'Dong goi ma: {len(goi) / 1e3:.0f} KB', flush=True)
        gui_tep(goi, f'{VPS}/ma.tar.gz')
        ma, _ = ssh(f'cd {VPS} && rm -rf ma.moi && mkdir ma.moi && tar xzf ma.tar.gz -C ma.moi --no-same-owner '
                    f'&& rm -rf ma && mv ma.moi ma && rm ma.tar.gz')
        if ma:
            sys.exit('Giai nen ma loi')
    doi = dong_bo_du_lieu()
    if chi_du_lieu:
        if doi:
            ssh('docker restart thuctap_api')
    else:
        print('Build va chay (lan dau ~2-5 phut: tai python + thu vien)...', flush=True)
        ma, _ = compose('up -d --build --remove-orphans', co_tunnel)
        if ma:
            sys.exit('docker compose loi, xem o tren')
        if doi:
            ssh('docker restart thuctap_api')
    if cho_san_sang():
        kiem()
    trang_thai()
    if not co_tunnel:
        print('API chi chay trong VPS, chua ra Internet. Dung tu may nay: --ham. '
              'Can cho nguoi khac xem: --mo-link (link tam), xong thi --tat-link.')
    print(f'Xong ({time.time() - t0:.0f}s).')


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv[1:]
    if '--trang-thai' in a:
        trang_thai()
    elif '--kiem' in a:
        kiem()
    elif '--nhat-ky' in a:
        ten = a[a.index('--nhat-ky') + 1] if len(a) > a.index('--nhat-ky') + 1 else 'api'
        ssh(f'docker logs --tail 80 thuctap_{ten}')
    elif '--ham' in a:
        i = a.index('--ham')
        ham(int(a[i + 1]) if len(a) > i + 1 and a[i + 1].isdigit() else 8771)
    elif '--mo-link' in a:
        mo_link()
    elif '--tat-link' in a:
        tat_link()
    elif '--dung' in a:
        compose('stop', True, ho_so='link')
    elif '--go-sach' in a:
        if '--that' not in a:
            sys.exit('Go han can them --that (xoa container, anh thuctap_api, mang, thu muc /opt/thuctap)')
        ssh(f"cd {VPS} 2>/dev/null && docker compose --profile tunnel --profile link down --remove-orphans; "
            f"docker rmi thuctap_api:latest 2>/dev/null; rm -rf {VPS}; ls /opt")
    else:
        trien_khai(chi_du_lieu='--chi-du-lieu' in a)


if __name__ == '__main__':
    main()

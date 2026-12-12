"""
Tài khoản Basic / Pro cho trợ lý luật (QĐ-068). SQLite, không thêm thư viện.

- 1 số điện thoại = 1 tài khoản: số chuẩn hóa về +84… rồi ràng buộc UNIQUE.
- OTP 6 số, hạn 5 phút, sai 5 lần thì hủy mã, gửi lại cách ≥ 60 giây. Chế độ DEMO (mặc định, biến OTP_DEMO=1): máy chủ
  trả mã trong phản hồi thay vì gửi SMS. Gửi SMS thật nằm trong gui_sms() — chưa làm (tốn phí, phải hỏi trước).
- Mật khẩu ≥ 8 ký tự, băm scrypt + muối riêng. Đăng nhập sai nhiều lần (theo số và theo máy) thì chặn một lúc.
- Phiên: token ngẫu nhiên 32 byte, CSDL chỉ giữ SHA-256 của token, hạn 30 ngày.
- Lượt AI đếm ở máy chủ: 5 câu / ngày (giờ Việt Nam) cho mọi tài khoản; Pro thêm kho 100 câu / tháng, dùng khi hết lượt
  ngày. Giữ chỗ lượt TRƯỚC khi gọi mô hình (khỏi hai yêu cầu cùng lúc tiêu một lượt), gọi hỏng thì trả lại.
- Pro: cột goi + pro_den, bật bằng mã kích hoạt một lần (CSDL chỉ giữ băm mã). Thanh toán thật sau này chỉ cần một đường
  khác đặt cùng pro_den sau khi máy chủ tự xác minh giao dịch.

CSDL mặc định: du_lieu/tai_khoan/tai_khoan.sqlite3 (du_lieu/ không lên git — số điện thoại là dữ liệu cá nhân).
Đổi bằng biến TAI_KHOAN_DB.

Sinh mã kích hoạt (in ra màn hình, KHÔNG ghi vào tệp nào):
    python he_thong/api/tai_khoan.py --sinh-ma 3 --so-ngay 30
"""
import hashlib
import hmac
import math
import os
import re
import secrets
import sqlite3
import sys
import threading
import time
from collections import defaultdict, deque
from datetime import date, datetime, timedelta, timezone

GOC = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DB_MAC_DINH = os.path.join(GOC, 'du_lieu', 'tai_khoan', 'tai_khoan.sqlite3')

GIO_VN = timezone(timedelta(hours=7))
LUOT_NGAY = 5
LUOT_THANG_PRO = 100
HAN_OTP_S, SAI_OTP_TOI_DA, GUI_LAI_S = 300, 5, 60
HAN_PHIEN_S = 30 * 24 * 3600
MK_TOI_THIEU, MK_TOI_DA = 8, 128
SAI_DN_TOI_DA, CUA_SO_DN_S = 8, 900          # đăng nhập sai: 8 lần / 15 phút, theo số và theo máy
GUI_MA_TOI_DA = 10                            # xin mã: 10 lần / 15 phút mỗi máy
SCRYPT = dict(n=2 ** 14, r=8, p=1, dklen=32)
MUC_DICH_OTP = ('dang_ky', 'dat_lai')

CAU_TAO = """
CREATE TABLE IF NOT EXISTS tai_khoan (
    id INTEGER PRIMARY KEY,
    sdt TEXT NOT NULL UNIQUE,
    mk_bam BLOB NOT NULL,
    muoi BLOB NOT NULL,
    goi TEXT NOT NULL DEFAULT 'basic',
    pro_den TEXT,
    tao_luc TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS otp (
    sdt TEXT NOT NULL,
    muc_dich TEXT NOT NULL,
    ma_bam BLOB NOT NULL,
    het_han REAL NOT NULL,
    sai INTEGER NOT NULL DEFAULT 0,
    gui_luc REAL NOT NULL,
    PRIMARY KEY (sdt, muc_dich)
);
CREATE TABLE IF NOT EXISTS phien (
    token_bam BLOB PRIMARY KEY,
    tai_khoan_id INTEGER NOT NULL REFERENCES tai_khoan(id) ON DELETE CASCADE,
    het_han REAL NOT NULL
);
CREATE TABLE IF NOT EXISTS luot (
    tai_khoan_id INTEGER NOT NULL REFERENCES tai_khoan(id) ON DELETE CASCADE,
    loai TEXT NOT NULL,
    ky TEXT NOT NULL,
    da_dung INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (tai_khoan_id, loai, ky)
);
CREATE TABLE IF NOT EXISTS ma_kich_hoat (
    ma_bam BLOB PRIMARY KEY,
    so_ngay INTEGER NOT NULL,
    tao_luc TEXT NOT NULL,
    dung_boi INTEGER REFERENCES tai_khoan(id),
    dung_luc TEXT
);
"""


class LoiTaiKhoan(Exception):
    """Lỗi người dùng thấy được. ma_http: 400 sai dữ liệu, 401 chưa đăng nhập / sai mật khẩu, 409 trùng, 429 quá nhiều lần."""

    def __init__(self, chu, ma_http=400, them=None):
        super().__init__(chu)
        self.ma_http = ma_http
        self.them = them or {}


def chuan_hoa_sdt(s):
    """Số di động Việt Nam -> '+84xxxxxxxxx' (9 số sau 84). '0912 345 678', '84912345678', '+84 912-345-678' đều được."""
    so = re.sub(r'[\s.\-()]', '', s or '')
    if so.startswith('+84'):
        so = so[3:]
    elif so.startswith('84') and len(so) == 11:
        so = so[2:]
    elif so.startswith('0'):
        so = so[1:]
    if not re.fullmatch(r'[35789]\d{8}', so):
        raise LoiTaiKhoan('Số điện thoại chưa đúng (số di động Việt Nam, 10 số)')
    return '+84' + so


def che_sdt(sdt):
    """'+84912345678' -> '09•• ••• 678' (hiện trên app, không lộ cả số)."""
    return '0' + sdt[3] + '•• ••• ' + sdt[-3:]


def _bam_mk(mk, muoi):
    return hashlib.scrypt(mk.encode('utf-8'), salt=muoi, maxmem=64 * 1024 * 1024, **SCRYPT)


def _bam(chuoi):
    return hashlib.sha256(chuoi.encode('utf-8')).digest()


def gui_sms(sdt, ma):
    """Gửi SMS thật — CHƯA làm (QĐ-068: tốn phí, cần đăng ký brandname, phải báo giá và hỏi trước)."""
    raise LoiTaiKhoan('Chưa có dịch vụ gửi SMS (bản demo: bật OTP_DEMO=1)', 503)


def ngay_vn(bay_gio=None):
    return (bay_gio or datetime.now(GIO_VN)).astimezone(GIO_VN).date()


class KhoTaiKhoan:
    def __init__(self, duong_dan=None, demo=None, dong_ho=time.time):
        self.duong_dan = duong_dan or os.environ.get('TAI_KHOAN_DB', DB_MAC_DINH)
        self.demo = (os.environ.get('OTP_DEMO', '1') == '1') if demo is None else demo
        self.dong_ho = dong_ho                      # để test tua thời gian
        if self.duong_dan != ':memory:':
            os.makedirs(os.path.dirname(self.duong_dan), exist_ok=True)
        self._db = sqlite3.connect(self.duong_dan, check_same_thread=False, isolation_level=None)
        self._db.row_factory = sqlite3.Row
        self._db.execute('PRAGMA foreign_keys = ON')
        self._db.executescript(CAU_TAO)
        self._khoa = threading.Lock()
        self._sai = defaultdict(deque)

    # ───────────── tiện ích ─────────────
    def _ngay(self):
        return ngay_vn(datetime.fromtimestamp(self.dong_ho(), GIO_VN))

    def _q(self, sql, *ts):
        return self._db.execute(sql, ts)

    def _dem_sai(self, khoa):
        q, t = self._sai[khoa], self.dong_ho()
        while q and q[0] <= t - CUA_SO_DN_S:
            q.popleft()
        return len(q)

    # ───────────── OTP ─────────────
    def gui_ma(self, sdt_go, muc_dich='dang_ky', may='?'):
        if muc_dich not in MUC_DICH_OTP:
            raise LoiTaiKhoan('Mục đích mã không hợp lệ')
        sdt = chuan_hoa_sdt(sdt_go)
        t = self.dong_ho()
        with self._khoa:
            # Một máy xin mã cho nhiều số liên tục (dò số / tốn SMS khi có SMS thật): 10 lần / 15 phút.
            if self._dem_sai('otp:' + may) >= GUI_MA_TOI_DA:
                raise LoiTaiKhoan('Xin mã quá nhiều lần, thử lại sau ít phút', 429)
            co = self._q('SELECT 1 FROM tai_khoan WHERE sdt = ?', sdt).fetchone()
            if muc_dich == 'dang_ky' and co:
                raise LoiTaiKhoan('Số này đã có tài khoản. Mỗi số điện thoại chỉ tạo được một tài khoản.', 409)
            if muc_dich == 'dat_lai' and not co:
                raise LoiTaiKhoan('Số này chưa có tài khoản', 404)
            cu = self._q('SELECT gui_luc FROM otp WHERE sdt = ? AND muc_dich = ?', sdt, muc_dich).fetchone()
            if cu and t - cu['gui_luc'] < GUI_LAI_S:
                cho = max(1, math.ceil(GUI_LAI_S - (t - cu['gui_luc'])))
                raise LoiTaiKhoan(f'Đợi {cho} giây rồi gửi lại mã', 429, {'cho_giay': cho})
            ma = f'{secrets.randbelow(10 ** 6):06d}'
            if not self.demo:
                gui_sms(sdt, ma)
            self._q('INSERT OR REPLACE INTO otp (sdt, muc_dich, ma_bam, het_han, sai, gui_luc) VALUES (?, ?, ?, ?, 0, ?)',
                    sdt, muc_dich, _bam(f'{sdt}:{muc_dich}:{ma}'), t + HAN_OTP_S, t)
            self._sai['otp:' + may].append(t)
        ra = {'sdt_che': che_sdt(sdt), 'han_giay': HAN_OTP_S, 'gui_lai_sau': GUI_LAI_S}
        if self.demo:
            ra['ma_demo'] = ma
        return ra

    def _dung_ma(self, sdt, muc_dich, ma):
        """Kiểm mã rồi xóa (dùng một lần). Sai thì tăng đếm; sai đủ 5 lần hoặc hết hạn thì hủy mã."""
        r = self._q('SELECT * FROM otp WHERE sdt = ? AND muc_dich = ?', sdt, muc_dich).fetchone()
        if not r:
            raise LoiTaiKhoan('Chưa gửi mã cho số này, hoặc mã đã hủy. Bấm gửi lại mã.')
        if self.dong_ho() > r['het_han']:
            self._q('DELETE FROM otp WHERE sdt = ? AND muc_dich = ?', sdt, muc_dich)
            raise LoiTaiKhoan('Mã đã hết hạn. Bấm gửi lại mã.')
        if not hmac.compare_digest(r['ma_bam'], _bam(f'{sdt}:{muc_dich}:{(ma or "").strip()}')):
            sai = r['sai'] + 1
            if sai >= SAI_OTP_TOI_DA:
                self._q('DELETE FROM otp WHERE sdt = ? AND muc_dich = ?', sdt, muc_dich)
                raise LoiTaiKhoan('Sai mã 5 lần, mã đã hủy. Bấm gửi lại mã.', 429)
            self._q('UPDATE otp SET sai = ? WHERE sdt = ? AND muc_dich = ?', sai, sdt, muc_dich)
            raise LoiTaiKhoan(f'Mã chưa đúng (còn {SAI_OTP_TOI_DA - sai} lần thử)')
        self._q('DELETE FROM otp WHERE sdt = ? AND muc_dich = ?', sdt, muc_dich)

    @staticmethod
    def _kiem_mk(mk):
        if not isinstance(mk, str) or not (MK_TOI_THIEU <= len(mk) <= MK_TOI_DA):
            raise LoiTaiKhoan(f'Mật khẩu cần từ {MK_TOI_THIEU} đến {MK_TOI_DA} ký tự')

    # ───────────── đăng ký / đăng nhập ─────────────
    def dang_ky(self, sdt_go, ma, mk):
        sdt = chuan_hoa_sdt(sdt_go)
        self._kiem_mk(mk)
        with self._khoa:
            self._dung_ma(sdt, 'dang_ky', ma)
            muoi = secrets.token_bytes(16)
            try:
                cur = self._q('INSERT INTO tai_khoan (sdt, mk_bam, muoi, tao_luc) VALUES (?, ?, ?, ?)',
                              sdt, _bam_mk(mk, muoi), muoi, datetime.now(GIO_VN).isoformat(timespec='seconds'))
            except sqlite3.IntegrityError:
                raise LoiTaiKhoan('Số này đã có tài khoản. Mỗi số điện thoại chỉ tạo được một tài khoản.', 409)
            return self._mo_phien(cur.lastrowid)

    def dang_nhap(self, sdt_go, mk, may='?'):
        sdt = chuan_hoa_sdt(sdt_go)
        with self._khoa:
            if self._dem_sai('sdt:' + sdt) >= SAI_DN_TOI_DA or self._dem_sai('may:' + may) >= SAI_DN_TOI_DA:
                raise LoiTaiKhoan('Sai quá nhiều lần, thử lại sau ít phút', 429)
            r = self._q('SELECT id, mk_bam, muoi FROM tai_khoan WHERE sdt = ?', sdt).fetchone()
            # Số không có tài khoản vẫn băm một lần cho thời gian trả lời giống nhau, và báo chung một câu.
            dung = hmac.compare_digest(_bam_mk(mk or '', r['muoi'] if r else b'\0' * 16), r['mk_bam'] if r else b'\1' * 32)
            if not (r and dung):
                t = self.dong_ho()
                self._sai['sdt:' + sdt].append(t)
                self._sai['may:' + may].append(t)
                raise LoiTaiKhoan('Số điện thoại hoặc mật khẩu chưa đúng', 401)
            self._sai.pop('sdt:' + sdt, None)
            return self._mo_phien(r['id'])

    def dat_lai_mk(self, sdt_go, ma, mk):
        """Quên mật khẩu: xác nhận bằng mã OTP 'dat_lai', đặt mật khẩu mới, thoát mọi phiên cũ, mở phiên mới."""
        sdt = chuan_hoa_sdt(sdt_go)
        self._kiem_mk(mk)
        with self._khoa:
            self._dung_ma(sdt, 'dat_lai', ma)
            r = self._q('SELECT id FROM tai_khoan WHERE sdt = ?', sdt).fetchone()
            if not r:
                raise LoiTaiKhoan('Số này chưa có tài khoản', 404)
            muoi = secrets.token_bytes(16)
            self._q('UPDATE tai_khoan SET mk_bam = ?, muoi = ? WHERE id = ?', _bam_mk(mk, muoi), muoi, r['id'])
            self._q('DELETE FROM phien WHERE tai_khoan_id = ?', r['id'])
            return self._mo_phien(r['id'])

    def _mo_phien(self, tk_id):
        token = secrets.token_urlsafe(32)
        t = self.dong_ho()
        self._q('DELETE FROM phien WHERE het_han < ?', t)
        self._q('INSERT INTO phien (token_bam, tai_khoan_id, het_han) VALUES (?, ?, ?)', _bam(token), tk_id, t + HAN_PHIEN_S)
        return {'token': token, 'tai_khoan': self._thong_tin(tk_id)}

    def tai_khoan_cua(self, token):
        """Token -> id tài khoản; sai / hết hạn -> LoiTaiKhoan 401."""
        if not token:
            raise LoiTaiKhoan('Cần đăng nhập', 401)
        r = self._q('SELECT tai_khoan_id, het_han FROM phien WHERE token_bam = ?', _bam(token)).fetchone()
        if not r or r['het_han'] < self.dong_ho():
            raise LoiTaiKhoan('Phiên đăng nhập đã hết hạn, đăng nhập lại', 401, {'het_phien': True})
        return r['tai_khoan_id']

    def dang_xuat(self, token):
        self._q('DELETE FROM phien WHERE token_bam = ?', _bam(token or ''))

    # ───────────── gói & lượt ─────────────
    def _la_pro(self, r):
        return r['goi'] == 'pro' and r['pro_den'] is not None and r['pro_den'] >= self._ngay().isoformat()

    def _da_dung(self, tk_id, loai, ky):
        r = self._q('SELECT da_dung FROM luot WHERE tai_khoan_id = ? AND loai = ? AND ky = ?', tk_id, loai, ky).fetchone()
        return r['da_dung'] if r else 0

    def _thong_tin(self, tk_id):
        r = self._q('SELECT * FROM tai_khoan WHERE id = ?', tk_id).fetchone()
        hom_nay = self._ngay()
        pro = self._la_pro(r)
        con_ngay = max(0, LUOT_NGAY - self._da_dung(tk_id, 'ngay', hom_nay.isoformat()))
        con_thang = max(0, LUOT_THANG_PRO - self._da_dung(tk_id, 'thang', hom_nay.strftime('%Y-%m'))) if pro else 0
        thang_sau = (hom_nay.replace(day=1) + timedelta(days=32)).replace(day=1)
        return {'sdt_che': che_sdt(r['sdt']), 'goi': 'pro' if pro else 'basic', 'pro_den': r['pro_den'] if pro else None,
                'luot': {'ngay_con': con_ngay, 'ngay_toi_da': LUOT_NGAY,
                         'thang_con': con_thang, 'thang_toi_da': LUOT_THANG_PRO if pro else 0,
                         'dat_lai_ngay': (hom_nay + timedelta(days=1)).isoformat() + 'T00:00:00+07:00',
                         'dat_lai_thang': thang_sau.isoformat() + 'T00:00:00+07:00'}}

    def thong_tin(self, token):
        return self._thong_tin(self.tai_khoan_cua(token))

    def giu_luot(self, tk_id):
        """Giữ chỗ một lượt AI: lượt ngày trước, hết thì kho tháng (Pro). Trả về (loai, ky) để trả lại khi gọi hỏng,
        hoặc None khi hết lượt."""
        hom_nay = self._ngay()
        with self._khoa:
            r = self._q('SELECT * FROM tai_khoan WHERE id = ?', tk_id).fetchone()
            cho = [('ngay', hom_nay.isoformat(), LUOT_NGAY)]
            if self._la_pro(r):
                cho.append(('thang', hom_nay.strftime('%Y-%m'), LUOT_THANG_PRO))
            for loai, ky, toi_da in cho:
                if self._da_dung(tk_id, loai, ky) < toi_da:
                    self._q('INSERT INTO luot (tai_khoan_id, loai, ky, da_dung) VALUES (?, ?, ?, 1) '
                            'ON CONFLICT (tai_khoan_id, loai, ky) DO UPDATE SET da_dung = da_dung + 1', tk_id, loai, ky)
                    return loai, ky
        return None

    def tra_luot(self, tk_id, giu):
        if not giu:
            return
        with self._khoa:
            self._q('UPDATE luot SET da_dung = MAX(0, da_dung - 1) WHERE tai_khoan_id = ? AND loai = ? AND ky = ?',
                    tk_id, *giu)

    # ───────────── mã kích hoạt Pro ─────────────
    @staticmethod
    def _chuan_ma(ma):
        return re.sub(r'[^A-Z0-9]', '', (ma or '').upper())

    def sinh_ma(self, so_luong=1, so_ngay=30):
        bang = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789'          # bỏ I, O, 0, 1 cho khỏi đọc nhầm
        ra = []
        for _ in range(so_luong):
            than = ''.join(secrets.choice(bang) for _ in range(8))
            ma = f'NEKET-{than[:4]}-{than[4:]}'
            self._q('INSERT INTO ma_kich_hoat (ma_bam, so_ngay, tao_luc) VALUES (?, ?, ?)',
                    _bam(self._chuan_ma(ma)), so_ngay, datetime.now(GIO_VN).isoformat(timespec='seconds'))
            ra.append(ma)
        return ra

    def kich_hoat(self, token, ma):
        tk_id = self.tai_khoan_cua(token)
        with self._khoa:
            if self._dem_sai('ma:' + str(tk_id)) >= SAI_DN_TOI_DA:
                raise LoiTaiKhoan('Nhập sai mã quá nhiều lần, thử lại sau ít phút', 429)
            r = self._q('SELECT * FROM ma_kich_hoat WHERE ma_bam = ?', _bam(self._chuan_ma(ma))).fetchone()
            if not r or r['dung_boi'] is not None:
                self._sai['ma:' + str(tk_id)].append(self.dong_ho())
                raise LoiTaiKhoan('Mã không đúng hoặc đã được dùng')
            tk = self._q('SELECT * FROM tai_khoan WHERE id = ?', tk_id).fetchone()
            hom_nay = self._ngay()
            tu = max(hom_nay, date.fromisoformat(tk['pro_den']) + timedelta(days=1)) if self._la_pro(tk) else hom_nay
            den = tu + timedelta(days=r['so_ngay'] - 1)
            self._q('UPDATE tai_khoan SET goi = ?, pro_den = ? WHERE id = ?', 'pro', den.isoformat(), tk_id)
            self._q('UPDATE ma_kich_hoat SET dung_boi = ?, dung_luc = ? WHERE ma_bam = ?',
                    tk_id, datetime.now(GIO_VN).isoformat(timespec='seconds'), r['ma_bam'])
        return self._thong_tin(tk_id)


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    a = sys.argv
    if '--sinh-ma' in a:
        n = int(a[a.index('--sinh-ma') + 1])
        so_ngay = int(a[a.index('--so-ngay') + 1]) if '--so-ngay' in a else 30
        kho = KhoTaiKhoan()
        for ma in kho.sinh_ma(n, so_ngay):
            print(ma)
        print(f'({n} mã, mỗi mã {so_ngay} ngày Pro; CSDL chỉ giữ băm — chép mã ngay, không ghi vào note/git)', file=sys.stderr)
        return
    print(__doc__)


if __name__ == '__main__':
    main()

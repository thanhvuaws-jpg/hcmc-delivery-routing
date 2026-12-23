"""
API định tuyến + web demo giao diện cơ bản (QĐ-018). Hiện chỉ chạy ở máy để test chức năng.

Mật khẩu (QĐ-017; dữ liệu TomTom gói Evaluation không được mở công khai), từ 20/11/2026 (QĐ-036):
  - Biến môi trường API_MAT_KHAU (trên VPS nằm trong .env, KHÔNG lên git). Có thì mọi đường /api/... phải gửi kèm
    "Authorization: Bearer <mật khẩu>" (hoặc "X-Mat-Khau: <mật khẩu>"), sai -> 401; một máy sai quá SAI_TOI_DA lần
    trong CUA_SO_SAI_S giây -> 429 cho tới hết cửa sổ. Trang tài liệu /docs, /redoc, /openapi.json tắt hẳn.
  - Không có biến đó thì như cũ (chạy ở máy để test), nhưng KHÔNG cho nghe ngoài 127.0.0.1.
  - API_NGUON_WEB: các nguồn (origin) được gọi từ trình duyệt, cách nhau dấu phẩy — web tĩnh đặt chỗ khác (QĐ-017).
  - Trang "/" (giao diện, không chứa dữ liệu) không cần mật khẩu; giao diện tự hỏi mật khẩu khi gặp 401.

  GET  /api/thong-tin           khoảng dữ liệu, vùng bản đồ
  POST /api/tuyen               3 phương án + thực tế đã xảy ra
  POST /api/tuyen-thay-the      các tuyến khác nhau (tốn 1–3 s, gọi khi người dùng bấm)
  GET  /api/hinh-doan           hình các đoạn chính (chỉ đổi khi dựng lại đồ thị; ETag -> 304 khi app đã có, QĐ-047)
  GET  /api/tinh-trang?luc=     r từng đoạn ở lần chụp gần thời điểm đó
  GET  /api/du-bao?luc=&tam=30  r dự báo (GBM + hồ sơ, ngoài mẫu) từng đoạn cho 15/30/45/60 phút tới (QĐ-028)
  GET  /api/ngap                điểm dễ ngập đã ghép vào bản đồ
  GET  /api/thoi-tiet?luc=      mưa (mm/h) giờ đó ở 5 điểm thời tiết, lấy số lớn nhất làm mưa mặc định cho định tuyến
  POST /api/tim-dia-diem        tìm địa điểm / đường theo tên (OSM, không gọi dịch vụ ngoài; QĐ-042)
  POST /api/ten-diem            tên chỗ gần một điểm (địa điểm trong 70 m, không thì đường gần nhất)
  (Hai đường này dùng POST để câu gõ và tọa độ — có thể là vị trí người dùng — không nằm trên URL / nhật ký truy cập.)
  POST /api/dan-duong           chỉ dẫn từng chặng + xe ảo chạy lại trên số đo thật của một tuyến
  POST /api/tinh-lai            xe đang chạy, có lần chụp mới: giữ tuyến hay đổi tuyến
  POST /api/hoi-luat            trợ lý luật giao thông (QĐ-049, QĐ-068): che_do "trich" = nguyên văn đoạn luật (miễn phí,
                                không cần đăng nhập); "ai" = Claude, cần đăng nhập (X-Phien), trừ lượt; hết lượt / lỗi -> trích
  POST /api/tai-khoan/gui-ma    gửi mã OTP 6 số (bản demo trả mã trong phản hồi)        (QĐ-068)
  POST /api/tai-khoan/dang-ky   số + mã + mật khẩu -> token phiên
  POST /api/tai-khoan/dang-nhap số + mật khẩu -> token phiên
  POST /api/tai-khoan/dat-lai-mk quên mật khẩu: số + mã + mật khẩu mới
  GET  /api/tai-khoan/toi       gói, lượt AI còn lại (X-Phien)
  POST /api/tai-khoan/dang-xuat
  POST /api/tai-khoan/kich-hoat mã kích hoạt Pro (bản demo; thanh toán thật sau)
  Phiên đăng nhập gửi bằng tiêu đề "X-Phien: <token>" (Authorization đã dùng cho mật khẩu API, QĐ-036).

Chạy:  python he_thong/api/may_chu.py [--cong=8770] [--host=127.0.0.1]
       python he_thong/api/may_chu.py --dung-ho-so    (tính lại hồ sơ tốc độ sau khi kéo dữ liệu mới)
"""
import hashlib
import hmac
import json
import os
import sys
import threading
import time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from typing import Optional

import uvicorn
from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic import BaseModel, Field

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dich_vu import DichVu, LoiYeuCau, dung_ho_so  # noqa: E402
from tai_khoan import KhoTaiKhoan, LoiTaiKhoan  # noqa: E402

WEB = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'web'))
dv = None
kho_tk = None

MAT_KHAU = os.environ.get('API_MAT_KHAU', '')
NGUON_WEB = [n.strip() for n in os.environ.get('API_NGUON_WEB', '').split(',') if n.strip()]
DO_DAI_TOI_THIEU = 12               # mật khẩu khi nghe ngoài máy
SAI_TOI_DA, CUA_SO_SAI_S = 10, 600
MAY_TRONG_MAY = ('127.0.0.1', 'localhost', '::1')
_sai = defaultdict(deque)           # máy -> các lần gửi sai mật khẩu (giây) trong cửa sổ
_khoa_sai = threading.Lock()


def kiem_cau_hinh(host, mat_khau):
    """Chặn chạy API ra ngoài máy khi chưa có mật khẩu đủ dài. Trả về lời báo lỗi, hoặc None nếu được chạy."""
    if host in MAY_TRONG_MAY:
        return None
    if not mat_khau:
        return f'Nghe {host} (ngoai may) ma chua dat API_MAT_KHAU: du lieu TomTom khong duoc mo cong khai (QĐ-017)'
    if len(mat_khau) < DO_DAI_TOI_THIEU:
        return f'API_MAT_KHAU qua ngan (can it nhat {DO_DAI_TOI_THIEU} ky tu) khi nghe ngoai may'
    return None


def _may_gui(request):
    """Máy gửi: sau Cloudflare thì lấy CF-Connecting-IP (Caddy chỉ nhận Cloudflare), ở máy thì địa chỉ kết nối."""
    return request.headers.get('cf-connecting-ip') or (request.client.host if request.client else '?')


def _mat_khau_gui(request):
    tieu_de = request.headers.get('authorization', '')
    if tieu_de.lower().startswith('bearer '):
        return tieu_de[7:].strip()
    return request.headers.get('x-mat-khau', '')


def _dem_sai(may, bay_gio):
    """Bỏ các lần sai đã ra khỏi cửa sổ; trả về số lần sai còn trong cửa sổ."""
    q = _sai[may]
    while q and q[0] <= bay_gio - CUA_SO_SAI_S:
        q.popleft()
    if not q:
        _sai.pop(may, None)
    return len(q)


@asynccontextmanager
async def vong_doi(_app):
    global dv, kho_tk
    dv = DichVu()
    kho_tk = KhoTaiKhoan()
    dung = threading.Event()
    threading.Thread(target=dv.giu_nong, args=(dung,), daemon=True).start()
    print('San sang.', flush=True)
    yield
    dung.set()


_tai_lieu = {} if not MAT_KHAU else {'docs_url': None, 'redoc_url': None, 'openapi_url': None}
app = FastAPI(title='Dinh tuyen giao hang xe may TP.HCM', lifespan=vong_doi, **_tai_lieu)
app.add_middleware(GZipMiddleware, minimum_size=2000)


@app.middleware('http')
async def can_mat_khau(request: Request, goi_tiep):
    if not MAT_KHAU or not request.url.path.startswith('/api/') or request.method == 'OPTIONS':
        return await goi_tiep(request)
    may, bay_gio = _may_gui(request), time.monotonic()
    with _khoa_sai:
        if _dem_sai(may, bay_gio) >= SAI_TOI_DA:
            return JSONResponse(status_code=429, content={'loi': 'Sai mat khau qua nhieu lan, thu lai sau it phut'})
    if hmac.compare_digest(_mat_khau_gui(request).encode('utf-8'), MAT_KHAU.encode('utf-8')):
        return await goi_tiep(request)
    with _khoa_sai:
        _sai[may].append(bay_gio)
    return JSONResponse(status_code=401, content={'loi': 'Can mat khau', 'can_mat_khau': True})


@app.middleware('http')
async def khong_luu_tam(request: Request, goi_tiep):
    """Số liệu theo lần chụp đổi mỗi 5 phút: mọi /api/ chưa tự đặt Cache-Control thì gắn no-store, để bộ nhớ tạm của app
    (OkHttp) và trình duyệt không ghi xuống máy. Chỉ /api/hinh-doan tự đặt max-age + ETag (QĐ-047)."""
    tl = await goi_tiep(request)
    if request.url.path.startswith('/api/') and 'cache-control' not in tl.headers:
        tl.headers['Cache-Control'] = 'no-store'
    return tl


# Thêm SAU middleware mật khẩu để nằm NGOÀI cùng: trả lời preflight và gắn tiêu đề CORS cả cho 401 / 429.
if NGUON_WEB:
    app.add_middleware(CORSMiddleware, allow_origins=NGUON_WEB, allow_methods=['GET', 'POST'],
                       allow_headers=['Authorization', 'Content-Type', 'X-Mat-Khau', 'X-Phien'], max_age=600)


class YeuCauTuyen(BaseModel):
    di: tuple[float, float] = Field(description='[vĩ độ, kinh độ] điểm đi')
    den: tuple[float, float] = Field(description='[vĩ độ, kinh độ] điểm đến')
    luc: Optional[str] = Field(None, description='Thời điểm trong dữ liệu đã thu; bỏ trống = lần chụp mới nhất')
    mua_mm: float = Field(0.0, ge=0, le=200)
    trieu_cuong: bool = False


class YeuCauDanDuong(BaseModel):
    canh: list[int] = Field(max_length=20000, description='Các cạnh của tuyến, lấy từ /api/tuyen')
    luc: Optional[str] = None


class YeuCauTinhLai(BaseModel):
    canh_vua_qua: int
    canh_con_lai: list[int] = Field(max_length=20000)
    den: tuple[float, float]
    luc: str
    mua_mm: float = Field(0.0, ge=0, le=200)
    trieu_cuong: bool = False


@app.exception_handler(LoiYeuCau)
async def loi_yeu_cau(_request, loi):
    return JSONResponse(status_code=400, content={'loi': str(loi)})


@app.exception_handler(LoiTaiKhoan)
async def loi_tai_khoan(_request, loi):
    return JSONResponse(status_code=loi.ma_http, content={'loi': str(loi), **loi.them})


@app.get('/api/thong-tin')
def thong_tin():
    return dv.thong_tin()


@app.post('/api/tuyen')
def tuyen(y: YeuCauTuyen):
    return dv.tuyen(y.di, y.den, y.luc, y.mua_mm, y.trieu_cuong)


@app.post('/api/tuyen-thay-the')
def tuyen_thay_the(y: YeuCauTuyen):
    return dv.tuyen_thay_the(y.di, y.den, y.luc, y.mua_mm, y.trieu_cuong)


@app.post('/api/dan-duong')
def dan_duong(y: YeuCauDanDuong):
    return dv.dan_duong(y.canh, y.luc)


@app.post('/api/tinh-lai')
def tinh_lai(y: YeuCauTinhLai):
    return dv.tinh_lai(y.canh_vua_qua, y.canh_con_lai, y.den, y.luc, y.mua_mm, y.trieu_cuong)


_goi_hinh = None                    # (thân JSON, ETag) của /api/hinh-doan, tính một lần


def _hinh_doan_goi():
    global _goi_hinh
    if _goi_hinh is None:
        b = json.dumps(dv.hinh_doan(), ensure_ascii=False, separators=(',', ':')).encode('utf-8')
        _goi_hinh = (b, '"' + hashlib.sha1(b).hexdigest()[:16] + '"')
    return _goi_hinh


@app.get('/api/hinh-doan')
def hinh_doan(request: Request):
    """1,42 MB (272 KB nén, đo 27/11) mà chỉ đổi khi dựng lại đồ thị: gửi ETag = băm nội dung. App (bộ nhớ tạm OkHttp) và trình
    duyệt hỏi lại kèm If-None-Match, trùng thì trả 304 không thân. So bỏ tiền tố W/ vì proxy nén có thể đổi ETag thành yếu."""
    than, the = _hinh_doan_goi()
    dau = {'Cache-Control': 'max-age=3600', 'ETag': the}
    da_co = [x.strip().removeprefix('W/') for x in request.headers.get('if-none-match', '').split(',')]
    if the in da_co or '*' in da_co:
        return Response(status_code=304, headers=dau)
    return Response(than, media_type='application/json', headers=dau)


@app.get('/api/tinh-trang')
def tinh_trang(luc: Optional[str] = Query(None)):
    return dv.tinh_trang(luc)


@app.get('/api/du-bao')
def du_bao(luc: Optional[str] = Query(None), tam: int = Query(30)):
    return dv.du_bao(luc, tam)


@app.get('/api/ngap')
def ngap():
    return dv.ngap()


@app.get('/api/thoi-tiet')
def thoi_tiet(luc: Optional[str] = Query(None)):
    return dv.thoi_tiet(luc)


class YeuCauTim(BaseModel):
    q: str = Field(..., min_length=1, max_length=80)
    vi: Optional[float] = None          # điểm tham chiếu (vị trí / tâm bản đồ): xếp chỗ gần lên trước, trả cach_m
    kinh: Optional[float] = None
    so: int = Field(8, ge=1, le=20)


class YeuCauTenDiem(BaseModel):
    vi: float
    kinh: float


@app.post('/api/tim-dia-diem')
def tim_dia_diem(y: YeuCauTim):
    return dv.tim_dia_diem(y.q, y.vi, y.kinh, y.so)


@app.post('/api/ten-diem')
def ten_diem(y: YeuCauTenDiem):
    return dv.ten_diem(y.vi, y.kinh)


class YeuCauHoiLuat(BaseModel):
    cau: str = Field(..., min_length=3, max_length=300, description='Câu hỏi luật giao thông của người dùng')
    che_do: str = Field('trich', pattern='^(trich|ai)$', description='trich: nguyên văn đoạn luật; ai: Claude (cần đăng nhập)')


class YeuCauGuiMa(BaseModel):
    sdt: str = Field(..., max_length=20)
    muc_dich: str = Field('dang_ky', pattern='^(dang_ky|dat_lai)$')


class YeuCauDangKy(BaseModel):
    sdt: str = Field(..., max_length=20)
    ma: str = Field(..., max_length=10)
    mat_khau: str = Field(..., max_length=200)


class YeuCauDangNhap(BaseModel):
    sdt: str = Field(..., max_length=20)
    mat_khau: str = Field(..., max_length=200)


class YeuCauKichHoat(BaseModel):
    ma: str = Field(..., max_length=40)


def _phien(request):
    return request.headers.get('x-phien', '').strip()


@app.post('/api/tai-khoan/gui-ma')
def gui_ma(y: YeuCauGuiMa, request: Request):
    return kho_tk.gui_ma(y.sdt, y.muc_dich, _may_gui(request))


@app.post('/api/tai-khoan/dang-ky')
def dang_ky(y: YeuCauDangKy):
    return kho_tk.dang_ky(y.sdt, y.ma, y.mat_khau)


@app.post('/api/tai-khoan/dang-nhap')
def dang_nhap(y: YeuCauDangNhap, request: Request):
    return kho_tk.dang_nhap(y.sdt, y.mat_khau, _may_gui(request))


@app.post('/api/tai-khoan/dat-lai-mk')
def dat_lai_mk(y: YeuCauDangKy):
    return kho_tk.dat_lai_mk(y.sdt, y.ma, y.mat_khau)


@app.get('/api/tai-khoan/toi')
def toi(request: Request):
    return kho_tk.thong_tin(_phien(request))


@app.post('/api/tai-khoan/dang-xuat')
def dang_xuat(request: Request):
    kho_tk.dang_xuat(_phien(request))
    return {'ok': True}


@app.post('/api/tai-khoan/kich-hoat')
def kich_hoat(y: YeuCauKichHoat, request: Request):
    return kho_tk.kich_hoat(_phien(request), y.ma)


_tro_ly = None
_khoa_tro_ly = threading.Lock()


def _nap_tro_ly():
    """Trợ lý luật nạp lần đầu có người hỏi (dựng chỉ mục BM25 vài giây), không làm chậm lúc khởi động API.
    Thiếu du_lieu/luat/doan.parquet (dữ liệu tải về, không lên git) thì báo 503."""
    global _tro_ly
    with _khoa_tro_ly:
        if _tro_ly is None:
            sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tro_ly_luat'))
            from tim_kiem import TEP_DOAN
            from tra_loi import TroLy
            if not os.path.exists(TEP_DOAN):
                raise HTTPException(503, 'Chua co du lieu luat (chay xu_ly/chia_luat.py)')
            _tro_ly = TroLy()
    return _tro_ly


def _goi_tra_loi(kq):
    """Phản hồi cho app / web: mỗi nguồn kèm nguyên văn đoạn luật và chế tài "kèm theo" theo dòng (QĐ-067), để tấm căn cứ
    trên app hiện được mà không phải hỏi lại."""
    theo_so = {d['so']: d for d in kq.get('ngu_canh', [])}
    dan = []
    for n in kq['dan']:
        d = theo_so.get(n['so'], {})
        kem = [[dong, g.strip('⟦⟧ ')] for dong, g in d.get('che_tai', [])]
        dan.append({**n, 'noi_dung': d.get('noi_dung', ''), 'kem_theo': kem})
    return {'che_do': kq['che_do'], 'tra_loi': kq['tra_loi'], 'luu_y': kq['luu_y'], 'dan': dan,
            'du_can_cu': kq.get('du_can_cu')}


@app.post('/api/hoi-luat')
def hoi_luat(y: YeuCauHoiLuat, request: Request):
    """Trợ lý luật (QĐ-049, QĐ-068). POST để câu hỏi không nằm trên URL / nhật ký truy cập.
    - che_do "trich": nguyên văn các đoạn luật liên quan nhất kèm trích dẫn — không gọi mô hình, không tốn phí, ai cũng dùng.
    - che_do "ai": cần đăng nhập. Giữ chỗ một lượt (ngày, rồi kho Pro) rồi gọi Claude; lượt chỉ bị trừ khi Claude trả lời
      được (lỗi gọi, mô hình từ chối, không đủ căn cứ -> trả lượt). Hết lượt / lỗi -> trả lời bằng tra cứu, kèm ly_do_tra_cuu."""
    tl = _nap_tro_ly()
    cau = y.cau.strip()
    if y.che_do == 'trich':
        return {**_goi_tra_loi(tl.tra_loi(cau, che_do='trich')), 'ly_do_tra_cuu': None}
    tk_id = kho_tk.tai_khoan_cua(_phien(request))
    giu = kho_tk.giu_luot(tk_id)
    ly_do = None
    if giu is None:
        kq, ly_do = tl.tra_loi(cau, che_do='trich'), 'het_luot'
    else:
        try:
            kq = tl.tra_loi(cau, che_do='claude')
        except Exception as e:                           # khóa AWS tắt, hết hạn mức, mạng… -> không trừ lượt
            print(f'hoi-luat: goi Claude loi {type(e).__name__}', flush=True)
            kq, ly_do = tl.tra_loi(cau, che_do='trich'), 'loi_ai'
        if kq['che_do'] != 'claude' or kq.get('du_can_cu') is False:
            kho_tk.tra_luot(tk_id, giu)
            if kq['che_do'] != 'claude' and ly_do is None:
                ly_do = 'loi_ai'
    return {**_goi_tra_loi(kq), 'ly_do_tra_cuu': ly_do, 'tai_khoan': kho_tk._thong_tin(tk_id)}


@app.get('/')
def trang_chu():
    tep = os.path.join(WEB, 'index.html')
    if not os.path.exists(tep):
        raise HTTPException(404, 'Chua co giao dien')
    return FileResponse(tep)


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if '--dung-ho-so' in sys.argv:
        dung_ho_so()
        print('Da tinh lai ho so toc do')
        sys.exit(0)
    cong = next((int(a.split('=', 1)[1]) for a in sys.argv if a.startswith('--cong=')), 8770)
    host = next((a.split('=', 1)[1] for a in sys.argv if a.startswith('--host=')), '127.0.0.1')
    loi = kiem_cau_hinh(host, MAT_KHAU)
    if loi:
        sys.exit('LOI: ' + loi)
    print(f'Nghe {host}:{cong}, mat khau {"BAT" if MAT_KHAU else "tat (chi trong may)"}'
          f'{", CORS " + ", ".join(NGUON_WEB) if NGUON_WEB else ""}', flush=True)
    uvicorn.run(app, host=host, port=cong, log_level='warning')

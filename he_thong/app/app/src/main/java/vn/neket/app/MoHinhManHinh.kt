package vn.neket.app

import android.app.Application
import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableLongStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import org.maplibre.android.geometry.LatLng
import org.maplibre.android.geometry.LatLngBounds
import org.json.JSONArray
import vn.neket.app.du_lieu.ApiNeKet
import vn.neket.app.du_lieu.ChuyenDaDi
import vn.neket.app.du_lieu.DiaDiem
import vn.neket.app.du_lieu.DiemNgap
import vn.neket.app.du_lieu.ThoiTiet
import vn.neket.app.du_lieu.Doan
import vn.neket.app.du_lieu.KetQuaTinhLai
import vn.neket.app.du_lieu.KetQuaTuyen
import vn.neket.app.du_lieu.LoiApi
import vn.neket.app.du_lieu.LopMuc
import vn.neket.app.du_lieu.ThongTin
import vn.neket.app.du_lieu.ViTriTrenTuyen
import vn.neket.app.du_lieu.khoangCachCauM
import vn.neket.app.du_lieu.khoangCachM
import vn.neket.app.giao_dien.Tab
import java.time.Duration
import java.time.LocalDateTime
import java.time.ZoneId
import java.time.format.DateTimeFormatter

/** Tỉ lệ chiều dài đường chính theo mức, trong khung nhìn (Figma màn 01). */
data class TyLe(val ket: Double, val dong: Double, val thong: Double, val km: Double)

sealed interface TrangThai {
    data object DangNap : TrangThai
    data class Loi(val loi: LoiApi) : TrangThai
    data object SanSang : TrangThai
}

/** Điểm đi lấy từ đâu: điểm mẫu (chưa có vị trí), vị trí thật (GPS), hay người dùng tự chọn (tìm / giữ lâu). */
enum class NguonDi { MAU, VI_TRI, CHON }

/** Ô đang tìm cho điểm nào (màn 06). Giữ lâu trên bản đồ cũng đặt theo ô này. */
enum class OTim { DI, DEN }

/** Mưa đưa vào bộ định tuyến: theo trời lúc đi (Open-Meteo, /api/thoi-tiet) hoặc người dùng giả sử. */
enum class CheDoMua(val mm: Double?) { THEO_TROI(null), KHONG(0.0), VUA(3.0), TO(10.0) }

/** Màn phụ mở từ hai nút tròn ở trang chủ (màn 10, 11). */
enum class ManPhu { LICH_SU, CAI_DAT }

/** Dẫn đường bằng xe ảo chạy lại dữ liệu đã thu (màn 03) hay bằng GPS thật (màn 09). */
enum class CheDoDan { XE_AO, GPS }

/** Thẻ vị trí đang hiện (màn 07). */
sealed interface TheViTri {
    data object XinQuyen : TheViTri
    data object TuChoi : TheViTri
    data object KhongLayDuoc : TheViTri
    data class NgoaiVung(val cachKm: Double) : TheViTri
}

class MoHinhManHinh(app: Application) : AndroidViewModel(app) {
    val api = ApiNeKet(BuildConfig.API_GOC, BuildConfig.API_MAT_KHAU, app.cacheDir)

    var trangThai by mutableStateOf<TrangThai>(TrangThai.DangNap); private set
    var thongTin by mutableStateOf<ThongTin?>(null); private set
    var doan by mutableStateOf<Map<Int, Doan>>(emptyMap()); private set
    var lopBayGio by mutableStateOf<LopMuc?>(null); private set
    val lopDuBao = mutableStateMapOf<Int, LopMuc>()
    var tam by mutableIntStateOf(0); private set
    var loiDuBao by mutableStateOf<String?>(null); private set
    var khungNhin by mutableStateOf<LatLngBounds?>(null)
    // Mép (px, tính từ đỉnh bản đồ) của thẻ phía trên và khay phía dưới đang che bản đồ, do giao diện đo; camera canh vào phần còn hở.
    var mepThe by mutableIntStateOf(0)
    var mepKhay by mutableIntStateOf(0)

    // Chọn tuyến. Điểm đi: vị trí thật nếu đã cho quyền và ở trong vùng, hoặc tự chọn; không thì điểm mẫu Chợ Bến Thành.
    // Điểm đến: ô tìm (màn 06) hoặc giữ lâu trên bản đồ.
    var diemDi by mutableStateOf(DIEM_MAU); private set
    var tenDiemDi by mutableStateOf(TEN_DIEM_MAU); private set
    var nguonDi by mutableStateOf(NguonDi.MAU); private set
    var diemDen by mutableStateOf<Pair<Double, Double>?>(null); private set
    var tenDiemDen by mutableStateOf<String?>(null); private set
    var tuyen by mutableStateOf<KetQuaTuyen?>(null); private set
    var dangTimTuyen by mutableStateOf(false); private set
    var loiTuyen by mutableStateOf<String?>(null); private set
    var chon by mutableStateOf("toi_uu")
    var thongBao by mutableStateOf<String?>(null)
    private var viecTuyen: Job? = null

    // Giờ đi: null = lần chụp mới nhất; hoặc chạy lại một thời điểm trong dữ liệu đã thu (để xe ảo có lần chụp kế tiếp).
    var gioDi by mutableStateOf<String?>(null); private set
    var lopTuyen by mutableStateOf<LopMuc?>(null); private set      // mức kẹt đúng lúc lập tuyến (khi chạy lại)

    /** Chỉ bản debug: mở thẳng một chuyến (adb am start --ef den_vi … --ef den_kinh … --es gio_di "…") để kiểm thử. */
    fun moChuyenThu(den: Pair<Double, Double>, gio: String?) {
        gioDi = gio
        lopTuyen = null
        // Luôn đi từ Chợ Bến Thành để số khớp chuyến thử ghi trong README / QĐ-041, kể cả khi máy đã có vị trí
        // (nguồn CHON: vị trí thật tới sau cũng không đè).
        diemDi = DIEM_MAU; tenDiemDi = TEN_DIEM_MAU; nguonDi = NguonDi.CHON
        gio?.let { g -> viewModelScope.launch { runCatching { lopTuyen = api.tinhTrang(g) } } }
        chonDiemDen(den)
    }

    fun doiGioDi() {
        val k = GIO_MAU.indexOfFirst { it.first == gioDi }
        gioDi = GIO_MAU[(k + 1) % GIO_MAU.size].first
        lopTuyen = null
        gioDi?.let { g -> viewModelScope.launch { runCatching { lopTuyen = api.tinhTrang(g) } } }
        diemDen?.let { chonDiemDen(it, tenDiemDen) }
    }

    // ── Lịch sử chuyến (màn 10) + cài đặt (màn 11): chỉ lưu trên máy ──
    var manPhu by mutableStateOf<ManPhu?>(null)
    val lichSu = mutableStateListOf<ChuyenDaDi>()
    var giuManHinh by mutableStateOf(true); private set
    private var daLuuChuyen = false
    private var batDauChu = ""

    private fun napCaiDat() {
        giuManHinh = kho.getBoolean("giu_man_hinh", true)
        // 0.4 (QĐ-071): bỏ cài đặt "mưa lúc lập tuyến" / "tua xe ảo" — đổi ngay ở màn chọn tuyến / dẫn đường.
        kho.edit().remove("mua_mac_dinh").remove("tua_mac_dinh").apply()
        cheDoMua = CheDoMua.THEO_TROI; tocDo = TUA_MAC_DINH
        lichSu.clear(); lichSu.addAll(ChuyenDaDi.docDanhSach(kho.getString("lich_su", "[]")))
    }

    fun datGiuManHinh(b: Boolean) { giuManHinh = b; kho.edit().putBoolean("giu_man_hinh", b).apply() }

    fun xoaLichSu() { lichSu.clear(); kho.edit().putString("lich_su", "[]").apply() }

    fun xoaGanDay() { ganDay.clear(); kho.edit().putString("gan_day", "[]").apply() }

    /** Chọn lại điểm đến của một chuyến cũ ("Đi lại"). */
    fun diLai(c: ChuyenDaDi) { manPhu = null; tab = Tab.BAN_DO; chonDiemDen(c.den, c.tenDen) }

    /** Mục đang mở ở thanh điều hướng 4 mục (giao diện 0.3). */
    var tab by mutableStateOf(Tab.BAN_DO)

    /** Ghi chuyến vừa đi (tới nơi, hoặc bấm Kết thúc khi đã đi hơn 100 m). Mới nhất lên đầu, giữ LICH_SU_TOI_DA chuyến. */
    private fun luuChuyen(xong: Boolean) {
        if (daLuuChuyen) return
        daLuuChuyen = true
        val c = ChuyenDaDi(batDauChu, cheDoDan == CheDoDan.GPS, chuDiemDiNgan(), tenDiemDen ?: "Điểm đã chọn",
            diemDen ?: return, tongDaDiM / 1000, phutThat, duKienBanDauPhut, soLanTimLai, soLanDoi, xong,
            chuyen?.dd?.let { ChuyenDaDi.rutGon(it.vi, it.kinh) } ?: emptyList())
        lichSu.add(0, c)
        while (lichSu.size > LICH_SU_TOI_DA) lichSu.removeAt(lichSu.lastIndex)
        kho.edit().putString("lich_su", ChuyenDaDi.ghiDanhSach(lichSu)).apply()
    }

    private fun chuDiemDi(): String = if (nguonDi == NguonDi.VI_TRI && tenDiemDi != "Vị trí của bạn") "gần $tenDiemDi" else tenDiemDi
    private fun chuDiemDiNgan(): String = chuDiemDi().removePrefix("gần ").let { if (nguonDi == NguonDi.VI_TRI) "Gần $it" else it }

    // ── Mưa, triều, điểm dễ ngập ──
    // Bộ định tuyến (ba_phuong_an) phạt cạnh dễ ngập do mưa khi mưa ≥ 1 mm/h (nặng hơn khi ≥ 5), cạnh dễ ngập do triều khi
    // bật triều cường; chỉ phương án Tối ưu né. Chưa có lịch triều nên triều bật tay.
    var cheDoMua by mutableStateOf(CheDoMua.THEO_TROI); private set
    var thoiTiet by mutableStateOf<ThoiTiet?>(null); private set
    var trieuCuong by mutableStateOf(false); private set
    var muaTuyen by mutableStateOf(0.0); private set                 // mưa đã dùng cho tuyến đang hiện / đang đi
    var diemNgap by mutableStateOf<List<DiemNgap>>(emptyList()); private set
    var hienNgapMua by mutableStateOf(false); private set            // hai nút lớp ở trang chủ (Figma màn 01)
    var hienNgapTrieu by mutableStateOf(false); private set
    var ngapChon by mutableStateOf<DiemNgap?>(null)

    private suspend fun muaLucDi(): Double {
        cheDoMua.mm?.let { return it }
        val tt = thoiTiet
        if (tt == null || tt.luc != gioDi) thoiTiet = runCatching { api.thoiTiet(gioDi) }.getOrNull()
        return thoiTiet?.muaMm ?: 0.0
    }

    fun doiMua() {
        cheDoMua = CheDoMua.entries[(cheDoMua.ordinal + 1) % CheDoMua.entries.size]
        diemDen?.let { chonDiemDen(it, tenDiemDen) }
    }

    fun doiTrieu() {
        trieuCuong = !trieuCuong
        diemDen?.let { chonDiemDen(it, tenDiemDen) }
    }

    fun batLopNgap(doMua: Boolean) {
        if (doMua) hienNgapMua = !hienNgapMua else hienNgapTrieu = !hienNgapTrieu
        napNgap()
    }

    private fun napNgap() {
        if (diemNgap.isNotEmpty()) return
        viewModelScope.launch { runCatching { api.ngap() }.onSuccess { diemNgap = it } }
    }

    fun chonNgap(stt: Int) { ngapChon = diemNgap.firstOrNull { it.stt == stt } }

    /** Điểm ngập đang vẽ: theo 2 nút lớp, cộng thêm loại đang được tính vào tuyến (khi đã chọn điểm giao). */
    val ngapDangVe: List<DiemNgap>
        get() {
            val mua = hienNgapMua || (diemDen != null && muaTuyen >= 1)
            val trieu = hienNgapTrieu || (diemDen != null && trieuCuong)
            return diemNgap.filter { if (it.doMua) mua else trieu }
        }

    // ── Tìm điểm (màn 06, QĐ-042) ──
    var dangTim by mutableStateOf<OTim?>(null); private set
    var cauTim by mutableStateOf(""); private set
    var ketQuaTim by mutableStateOf<List<DiaDiem>>(emptyList()); private set
    var dangGoiTim by mutableStateOf(false); private set
    var loiTim by mutableStateOf<String?>(null); private set
    var giuLauLa by mutableStateOf(OTim.DEN); private set
    var goiYGiuLau by mutableStateOf<String?>(null); private set
    val ganDay = mutableStateListOf<DiaDiem>()
    private var viecTim: Job? = null
    private val kho = app.getSharedPreferences("ne_ket", Context.MODE_PRIVATE)

    fun moTim(o: OTim) {
        dangTim = o; cauTim = ""; ketQuaTim = emptyList(); loiTim = null; goiYGiuLau = null
    }

    fun dongTim() { viecTim?.cancel(); dangTim = null; dangGoiTim = false }

    /** Chỗ để xếp kết quả gần trước: vị trí thật (nếu trong vùng), không thì điểm đi. */
    private fun diemThamChieu(): Pair<Double, Double> = viTri?.takeIf { trongVung(it) } ?: diemDi

    fun goTim(s: String) {
        cauTim = s; loiTim = null
        viecTim?.cancel()
        if (s.isBlank()) { ketQuaTim = emptyList(); dangGoiTim = false; return }
        viecTim = viewModelScope.launch {
            delay(220)                                   // gõ liền tay thì chỉ gọi lần cuối
            dangGoiTim = true
            try { ketQuaTim = api.timDiaDiem(s, diemThamChieu()) }
            catch (e: LoiApi) { loiTim = e.message }
            finally { dangGoiTim = false }
        }
    }

    fun chonKetQua(d: DiaDiem) {
        luuGanDay(d)
        val o = dangTim ?: OTim.DEN
        dongTim()
        if (o == OTim.DI) datDiemDi(d.diem, d.ten, NguonDi.CHON) else chonDiemDen(d.diem, d.ten)
    }

    /** "Chọn trên bản đồ": đóng ô tìm, lần giữ lâu tới đặt điểm của ô vừa mở. */
    fun chonTrenBanDo() {
        giuLauLa = dangTim ?: OTim.DEN
        goiYGiuLau = "Giữ lâu trên bản đồ để chọn " + if (giuLauLa == OTim.DI) "điểm đi" else "điểm giao"
        dongTim()
    }

    fun giuLau(p: Pair<Double, Double>) {
        if (chuyen != null) return
        goiYGiuLau = null
        if (giuLauLa == OTim.DI) { giuLauLa = OTim.DEN; datDiemDi(p, null, NguonDi.CHON) } else chonDiemDen(p)
    }

    private fun datDiemDi(p: Pair<Double, Double>, ten: String?, nguon: NguonDi) {
        diemDi = p; nguonDi = nguon
        tenDiemDi = ten ?: if (nguon == NguonDi.VI_TRI) "Vị trí của bạn" else "Điểm đã chọn"
        if (ten == null) viewModelScope.launch {
            runCatching { api.tenDiem(p) }.onSuccess { if (diemDi == p) tenDiemDi = it.ten }
        }
        diemDen?.let { chonDiemDen(it, tenDiemDen) }     // đổi điểm đi thì tính lại tuyến
    }

    fun dungDiemMau() {
        theViTri = null
        if (nguonDi != NguonDi.MAU) datDiemDi(DIEM_MAU, TEN_DIEM_MAU, NguonDi.MAU)
    }

    private fun napGanDay() {
        runCatching {
            val a = JSONArray(kho.getString("gan_day", "[]"))
            ganDay.clear()
            for (i in 0 until a.length()) ganDay.add(DiaDiem.tuJson(a.getJSONObject(i)))
        }
    }

    private fun luuGanDay(d: DiaDiem) {
        ganDay.removeAll { it.ten == d.ten && khoangCachM(it.vi, it.kinh, d.vi, d.kinh) < 50 }
        ganDay.add(0, d.copy(cachM = null, dam = emptyList()))
        while (ganDay.size > GAN_DAY_TOI_DA) ganDay.removeAt(ganDay.lastIndex)
        kho.edit().putString("gan_day", JSONArray(ganDay.map { it.json() }).toString()).apply()
    }

    // ── Vị trí thật (màn 07) ──
    var theViTri by mutableStateOf<TheViTri?>(null)
    var viTri by mutableStateOf<Pair<Double, Double>?>(null); private set
    var dangLayViTri by mutableStateOf(false); private set
    var nhinViTri by mutableIntStateOf(0); private set               // tăng khi cần đưa bản đồ về chỗ người dùng

    fun trongVung(p: Pair<Double, Double>): Boolean {
        val v = thongTin?.vung ?: VUNG
        return p.first in v[0]..v[2] && p.second in v[1]..v[3]
    }

    fun batDauLayViTri() { dangLayViTri = true; theViTri = null }

    /** imLang: lần lấy tự động lúc mở app — không được thì thôi, không bật thẻ nào. */
    fun nhanViTri(p: Pair<Double, Double>?, imLang: Boolean = false) {
        dangLayViTri = false
        if (p == null) { if (!imLang) theViTri = TheViTri.KhongLayDuoc; muonViTri = false; return }
        viTri = p
        if (!trongVung(p)) {
            muonViTri = false
            if (nguonDi == NguonDi.VI_TRI) datDiemDi(DIEM_MAU, TEN_DIEM_MAU, NguonDi.MAU)   // vị trí cũ không còn đúng
            if (!imLang) theViTri = TheViTri.NgoaiVung(khoangCachCauM(p.first, p.second, DIEM_MAU.first, DIEM_MAU.second) / 1000)
            return
        }
        theViTri = null
        nhinViTri++
        // Điểm đi người dùng tự chọn thì vị trí tới sau không đè, trừ khi họ vừa bấm "Vị trí của tôi". Xê dịch vài mét thì khỏi tính lại tuyến.
        val theoViTri = nguonDi != NguonDi.CHON || muonViTri
        muonViTri = false
        if (theoViTri && !(nguonDi == NguonDi.VI_TRI && diemDen != null && khoangCachM(diemDi.first, diemDi.second, p.first, p.second) < 30))
            datDiemDi(p, null, NguonDi.VI_TRI)
    }

    private var muonViTri = false

    /** Chip "Vị trí của tôi" ở ô Đi từ đâu: dùng ngay vị trí đang biết (nếu có), vị trí mới lấy về sẽ thay vào. */
    fun chonViTriCuaToi() {
        muonViTri = true
        viTri?.takeIf { trongVung(it) }?.let { datDiemDi(it, null, NguonDi.VI_TRI) }
    }

    // ── Dẫn đường (màn 03) + đổi tuyến (màn 04) ──
    var chuyen by mutableStateOf<ViTriTrenTuyen?>(null); private set
    var nhip by mutableIntStateOf(0); private set                    // tăng mỗi bước để giao diện vẽ lại
    var tocDo by mutableIntStateOf(10); private set                  // tua xe ảo ×10
    var dangMoDanDuong by mutableStateOf(false); private set
    var dangKiem by mutableStateOf(false); private set
    var hoiDoi by mutableStateOf<KetQuaTinhLai?>(null); private set  // chờ người dùng chọn (QĐ-039: luôn hỏi)
    var hoiDoiDaDiM by mutableStateOf(0.0); private set
    var hetDuLieu by mutableStateOf(false); private set
    var soLanDoi by mutableIntStateOf(0); private set
    var theoXe by mutableStateOf(true)
    var xem3d by mutableStateOf(false)                                // nút 3D ở trang chủ; dẫn đường thì luôn 3D
    var loiDanDuong by mutableStateOf<String?>(null); private set
    private var gioBatDau: LocalDateTime = LocalDateTime.now()
    private var tAo = 0.0
    private var lanKiemTiep: LocalDateTime = LocalDateTime.now()
    private var tongTruocM = 0.0
    private var duKienBanDauPhut = 0.0
    private var viecChay: Job? = null

    // ── GPS thật (màn 09) ──
    var cheDoDan by mutableStateOf(CheDoDan.XE_AO); private set
    var cachTuyenM by mutableStateOf(0.0); private set                // GPS cách tuyến bao xa (m)
    var dangTimLai by mutableStateOf(false); private set
    var soLanTimLai by mutableIntStateOf(0); private set
    var matGps by mutableStateOf(false); private set
    var lanChupBiet by mutableStateOf<String?>(null); private set     // lần chụp kẹt xe tuyến đang theo
    private var lanCuoiGps = 0L
    private var demLech = 0
    // Tuyến bắt đầu ở nút đường gần điểm đi nhất, có thể cách chỗ đứng hàng chục mét (giữa Chợ Bến Thành: 54 m, thử 27/11).
    // Chưa "vào tuyến" (chưa lần nào cách dưới LECH_M) thì chỉ coi là lệch khi càng đi càng xa hơn lúc đầu thêm LECH_M.
    private var daVaoTuyen = false
    private var cachBanDau = -1.0
    var dangLech by mutableStateOf(false); private set
    var huongGps by mutableStateOf<Double?>(null); private set       // hướng theo hai vị trí GPS gần nhất (khi lệch tuyến)
    private var batDauThatMs = 0L

    /** Điểm đi là chỗ đang đứng (GPS, trong vùng) và giờ đi "mới nhất" thì dẫn bằng GPS thật; còn lại chạy xe ảo. */
    val coTheDanGps: Boolean
        get() = nguonDi == NguonDi.VI_TRI && gioDi == null && viTri?.let { trongVung(it) } == true

    val lechTuyen: Boolean get() = cheDoDan == CheDoDan.GPS && (dangTimLai || dangLech)

    private fun tuyenMoiChoGps() { daVaoTuyen = false; cachBanDau = -1.0; demLech = 0; dangLech = false }

    val gioAo: LocalDateTime
        get() = if (cheDoDan == CheDoDan.GPS) LocalDateTime.now() else gioBatDau.plusNanos((tAo * 1e9).toLong())
    val tongDaDiM: Double get() = tongTruocM + (chuyen?.daDiM ?: 0.0)
    val lanKiemTiepChu: String get() = lanKiemTiep.format(GIO)
    val duKienBanDau: Double get() = duKienBanDauPhut
    val phutThat: Double
        get() = if (cheDoDan == CheDoDan.GPS) (System.currentTimeMillis() - batDauThatMs) / 60000.0 else tAo / 60

    fun batDauDi() {
        val t = tuyen ?: return
        val pa = t.phuongAn[chon] ?: return
        dangMoDanDuong = true; loiDanDuong = null
        viewModelScope.launch {
            try {
                val dd = api.danDuong(pa.canh, t.lanChup)
                gioBatDau = thoiDiem(dd.luc); tAo = 0.0; tongTruocM = 0.0; soLanDoi = 0
                lanKiemTiep = thoiDiem(dd.lanChup).plusMinutes(5)
                duKienBanDauPhut = dd.duKien.sum() / 60
                hetDuLieu = false; hoiDoi = null; theoXe = true
                soLanTimLai = 0; cachTuyenM = 0.0; demLech = 0
                cheDoDan = if (coTheDanGps) CheDoDan.GPS else CheDoDan.XE_AO
                daLuuChuyen = false
                batDauChu = (if (cheDoDan == CheDoDan.GPS) LocalDateTime.now() else gioBatDau).format(PHUT)
                if (cheDoDan == CheDoDan.XE_AO) tocDo = TUA_MAC_DINH
                tuyenMoiChoGps()
                chuyen = ViTriTrenTuyen(dd)
                if (cheDoDan == CheDoDan.GPS) theoDoiGps(dd.lanChup) else chayXe()
            } catch (e: LoiApi) {
                loiDanDuong = e.message
            } finally {
                dangMoDanDuong = false
            }
        }
    }

    fun doiTocDo() { tocDo = when (tocDo) { 5 -> 10; 10 -> 30; else -> 5 } }

    private fun chayXe() {
        viecChay?.cancel()
        viecChay = viewModelScope.launch {
            while (isActive) {
                delay(200)
                val c = chuyen ?: break
                if (c.xong) { luuChuyen(true); nhip++; break }
                if (hoiDoi != null || dangKiem) continue
                val dt = 0.2 * tocDo
                val qua = c.tien(dt)
                tAo += dt
                if (qua > 0 && !c.xong && !hetDuLieu && !gioAo.isBefore(lanKiemTiep)) kiemLai(c)
                nhip++
            }
        }
    }

    /** Xe vừa qua mép cạnh và đã sang lần chụp mới: hỏi API có đường nhanh hơn không (QĐ-013), cập nhật điều biết. */
    private suspend fun kiemLai(c: ViTriTrenTuyen) {
        dangKiem = true
        val luc = lanKiemTiep
        while (!lanKiemTiep.isAfter(gioAo)) lanKiemTiep = lanKiemTiep.plusMinutes(5)
        try {
            // Giữ mưa / triều lúc xuất phát cho cả chuyến (chưa cập nhật mưa theo từng lần chụp).
            val kq = api.tinhLai(c.dd.canh[c.i - 1], c.dd.canh.copyOfRange(c.i, c.soCanh), diemDen ?: return, luc.format(DOC),
                muaTuyen, trieuCuong)
            loiDanDuong = null                  // lần trước lỗi mạng thì giờ đã qua
            if (kq.hetDuLieu) { hetDuLieu = true; return }
            c.capNhatBiet(kq.duKien, kq.rBiet)
            kq.canhBao?.let { c.dd.capNhatCanhBao(c.i, it, kq.lanChup) }          // phần còn lại bắt đầu ở cạnh i
            if (kq.doi && kq.moi != null) { hoiDoi = kq; hoiDoiDaDiM = tongDaDiM }
        } catch (e: LoiApi) {
            loiDanDuong = e.message
        } finally {
            dangKiem = false
        }
    }

    /** Mỗi lần GPS báo vị trí (khoảng 1 giây): bắt vào tuyến; lệch quá LECH_M hai lần liền thì tự tìm đường mới (không hỏi). */
    fun nhanViTriDan(p: Pair<Double, Double>) {
        val c = chuyen ?: return
        if (cheDoDan != CheDoDan.GPS || c.xong) return
        lanCuoiGps = System.currentTimeMillis(); matGps = false
        viTri?.let { q -> if (khoangCachM(q.first, q.second, p.first, p.second) >= 5) huongGps = vn.neket.app.du_lieu.phuongVi(q.first, q.second, p.first, p.second) }
        viTri = p
        if (!dangTimLai) {
            cachTuyenM = c.batVaoTuyen(p.first, p.second)
            if (!daVaoTuyen) {
                if (cachBanDau < 0) cachBanDau = cachTuyenM
                if (cachTuyenM <= LECH_M) daVaoTuyen = true
            }
            dangLech = if (daVaoTuyen) cachTuyenM > LECH_M else cachTuyenM > cachBanDau + LECH_M
            if (BuildConfig.DEBUG) android.util.Log.d("NeKetGps", "cach=${"%.1f".format(cachTuyenM)} i=${c.i}/${c.soCanh} " +
                "daDi=${"%.0f".format(c.daDiM)} vao=$daVaoTuyen lech=$dangLech")
            if (dangLech) { if (++demLech >= 2) timLai(p) } else demLech = 0
        }
        nhip++
    }

    /** Lệch tuyến: tuyến cũ không đi theo được nữa nên tìm lại ngay từ chỗ đứng (khác đổi sang đường nhanh hơn — vẫn hỏi). */
    private fun timLai(p: Pair<Double, Double>) {
        val den = diemDen ?: return
        if (!trongVung(p)) return
        dangTimLai = true; demLech = 0
        viewModelScope.launch {
            try {
                val kq = api.tuyen(p, den, null, muaTuyen, trieuCuong)
                val pa = kq.phuongAn["toi_uu"] ?: kq.phuongAn.values.first()
                val dd = api.danDuong(pa.canh, kq.lanChup)
                if (BuildConfig.DEBUG) android.util.Log.d("NeKetGps", "timLai: tuyen moi ${"%.0f".format(dd.tongM)} m")
                chuyen?.let { c -> tongTruocM += c.daDiM; c.doiTuyen(dd) }
                tuyenMoiChoGps()
                lanChupBiet = dd.lanChup
                soLanTimLai++
                cachTuyenM = 0.0
                hoiDoi = null
            } catch (e: LoiApi) {
                loiDanDuong = e.message
            } finally {
                dangTimLai = false; nhip++
            }
        }
    }

    /** Nhịp 1 giây khi dẫn GPS: báo mất GPS; mỗi phút hỏi API có lần chụp mới không, có thì kiểm tra lại đường phía trước. */
    private fun theoDoiGps(lanChup: String) {
        lanChupBiet = lanChup; lanCuoiGps = System.currentTimeMillis(); batDauThatMs = lanCuoiGps; matGps = false
        viecChay?.cancel()
        viecChay = viewModelScope.launch {
            var giay = 0
            while (isActive) {
                delay(1000); giay++
                val c = chuyen ?: break
                if (c.xong) { luuChuyen(true); nhip++; break }
                matGps = System.currentTimeMillis() - lanCuoiGps > MAT_GPS_MS
                if (giay % 60 == 0 && hoiDoi == null && !dangTimLai && !dangKiem && !matGps && c.i < c.soCanh - 1) {
                    val moi = runCatching { api.thongTin().moiNhat }.getOrNull()
                    if (moi != null && moi != lanChupBiet) { lanChupBiet = moi; kiemLaiGps(c, moi) }
                }
                nhip++
            }
        }
    }

    /** Như kiemLai nhưng xe đang ở GIỮA cạnh i: tính lại từ cuối cạnh i (chỗ xe sắp tới), vẫn hỏi nếu có đường nhanh hơn. */
    private suspend fun kiemLaiGps(c: ViTriTrenTuyen, luc: String) {
        dangKiem = true
        try {
            val tu = c.i + 1                    // GPS có thể dời c.i trong lúc chờ API: giữ chỗ bắt đầu phần đã hỏi
            val dd = c.dd
            val kq = api.tinhLai(c.dd.canh[c.i], c.dd.canh.copyOfRange(c.i + 1, c.soCanh), diemDen ?: return, luc.take(19),
                muaTuyen, trieuCuong)
            loiDanDuong = null
            if (kq.hetDuLieu) return
            val du = kq.duKien; val rb = kq.rBiet
            if (du != null && du.size == c.soCanh - c.i - 1) du.copyInto(c.dd.duKien, c.i + 1)
            if (rb != null && rb.size == c.soCanh - c.i - 1) rb.copyInto(c.dd.rBiet, c.i + 1)
            if (c.dd === dd) kq.canhBao?.let { dd.capNhatCanhBao(tu, it, kq.lanChup) }   // tuyến chưa bị thay trong lúc chờ
            if (kq.doi && kq.moi != null) { hoiDoi = kq; hoiDoiDaDiM = tongDaDiM }
        } catch (e: LoiApi) {
            loiDanDuong = e.message
        } finally {
            dangKiem = false
        }
    }

    fun dongYDoi() {
        val c = chuyen ?: return
        val moi = hoiDoi?.moi ?: return
        tongTruocM += c.daDiM
        c.doiTuyen(moi)
        tuyenMoiChoGps()
        soLanDoi++
        hoiDoi = null; nhip++
    }

    fun giuTuyenCu() { hoiDoi = null; nhip++ }

    fun ketThucDi() {
        if (chuyen != null && tongDaDiM > 100) luuChuyen(chuyen?.xong == true)
        viecChay?.cancel()
        chuyen = null; hoiDoi = null; dangKiem = false
    }

    val lopDangXem: LopMuc? get() = if (tam == 0) lopBayGio else lopDuBao[tam]

    init {
        napLai(); napGanDay(); napCaiDat()
        viewModelScope.launch { while (isActive) { delay(LAM_MOI_MS); if (dangMo) lamMoiNeuCan(ep = true) } }
    }

    // ── Kẹt xe "bây giờ" tự nạp lại (13/12) ──
    // Trước đây chỉ nạp một lần lúc mở app. Giờ: app đang hiện thì mỗi phút hỏi /api/thong-tin một lần, mở lại app (ON_RESUME)
    // cũng hỏi; máy chủ có lần chụp mới hơn lớp đang vẽ thì mới tải lớp mới và bỏ các lớp dự báo cũ (dự báo tính từ lần chụp).
    var dangMo = true
    var hoiLuc by mutableLongStateOf(0L); private set              // lần hỏi gần nhất (đọc để chữ "cũ bao lâu" vẽ lại)
    private var viecLamMoi: Job? = null

    fun lamMoiNeuCan(ep: Boolean = false) {
        if (trangThai !is TrangThai.SanSang || viecLamMoi?.isActive == true) return
        val bay = System.currentTimeMillis()
        if (!ep && bay - hoiLuc < 20_000) return                      // vừa hỏi chưa tới 20 giây thì thôi
        hoiLuc = bay
        viecLamMoi = viewModelScope.launch {
            val tt = runCatching { api.thongTin() }.getOrNull() ?: return@launch
            thongTin = tt
            val dang = lopBayGio
            if (dang != null && runCatching { thoiDiem(tt.moiNhat) <= thoiDiem(dang.lanChup) }.getOrDefault(true)) return@launch
            val moi = runCatching { api.tinhTrang() }.getOrNull() ?: return@launch
            lopBayGio = moi
            lopDuBao.clear(); loiDuBao = null
            if (tam != 0) chonTam(tam)
        }
    }

    /** Lần chụp đang vẽ cũ hơn bao nhiêu phút so với đồng hồ Việt Nam (null nếu chưa có). */
    fun cuPhut(): Long? = lopBayGio?.let { cuPhut(it.lanChup) }

    fun cuPhut(lanChup: String): Long? =
        runCatching { Duration.between(thoiDiem(lanChup), LocalDateTime.now(GIO_VN)).toMinutes() }.getOrNull()

    fun napLai() {
        trangThai = TrangThai.DangNap
        viewModelScope.launch {
            try {
                thongTin = api.thongTin()
                doan = api.hinhDoan().associateBy { it.id }
                lopBayGio = api.tinhTrang()
                trangThai = TrangThai.SanSang
            } catch (e: LoiApi) {
                trangThai = TrangThai.Loi(e)
            }
        }
    }

    fun chonTam(t: Int) {
        tam = t
        loiDuBao = null
        if (t == 0 || lopDuBao.containsKey(t)) return
        viewModelScope.launch {
            try { lopDuBao[t] = api.duBao(t) } catch (e: LoiApi) { loiDuBao = e.message }
        }
    }

    fun tyLe(lop: LopMuc?): TyLe? {
        lop ?: return null
        val khung = khungNhin
        var ket = 0.0; var dg = 0.0; var th = 0.0
        for (k in lop.doan.indices) {
            val d = doan[lop.doan[k]] ?: continue
            if (khung != null && !khung.contains(LatLng(d.giuaVi, d.giuaKinh))) continue
            val r = lop.r[k]
            when {
                r < 0 -> {}
                r < 40 -> ket += d.daiM
                r < 75 -> dg += d.daiM
                else -> th += d.daiM
            }
        }
        val tong = ket + dg + th
        if (tong <= 0) return null
        return TyLe(100 * ket / tong, 100 * dg / tong, 100 * th / tong, tong / 1000)
    }

    fun chonDiemDen(p: Pair<Double, Double>, ten: String? = null) {
        // Điểm đi "vị trí của bạn": lấy chỗ đứng MỚI NHẤT — sau một chuyến dẫn GPS, viTri đã ở xa điểm đi cũ (thử 27/11).
        if (nguonDi == NguonDi.VI_TRI) viTri?.let { v ->
            if (trongVung(v) && khoangCachM(v.first, v.second, diemDi.first, diemDi.second) > 30) {
                diemDi = v; tenDiemDi = "Vị trí của bạn"
                viewModelScope.launch { runCatching { api.tenDiem(v) }.onSuccess { if (diemDi == v) tenDiemDi = it.ten } }
            }
        }
        diemDen = p
        tenDiemDen = ten
        if (ten == null) viewModelScope.launch {
            runCatching { api.tenDiem(p) }.onSuccess { if (diemDen == p) tenDiemDen = it.ten }
        }
        tuyen = null; loiTuyen = null; chon = "toi_uu"; dangTimTuyen = true
        viecTuyen?.cancel()
        viecTuyen = viewModelScope.launch {
            try {
                val mm = muaLucDi()
                muaTuyen = mm
                if (mm >= 1 || trieuCuong) napNgap()
                val kq = api.tuyen(diemDi, p, gioDi, mm, trieuCuong)
                tuyen = kq
                if (!kq.phuongAn.containsKey(chon)) chon = kq.phuongAn.keys.first()
            } catch (e: LoiApi) {
                loiTuyen = e.message
            } finally {
                dangTimTuyen = false
            }
        }
    }

    fun boChonTuyen() {
        viecTuyen?.cancel()
        ketThucDi()
        diemDen = null; tenDiemDen = null; tuyen = null; loiTuyen = null; dangTimTuyen = false; thongBao = null
        giuLauLa = OTim.DEN; goiYGiuLau = null
        if (viTri?.let { trongVung(it) } == true) nhinViTri++          // về trang chủ thì nhìn lại chỗ mình đứng, không để bản đồ thu nhỏ theo tuyến
    }

    /** Giờ đến của một phương án. Đi "mới nhất" thì tính từ BÂY GIỜ (lần chụp kẹt xe thường cũ 5–10 phút), chạy lại lúc khác thì từ lúc đó. */
    fun gioDenKhoang(lanChup: String, phut: Double): String =
        (if (gioDi == null) LocalDateTime.now(GIO_VN) else thoiDiem(lanChup)).plusSeconds((phut * 60).toLong()).format(GIO)

    companion object {
        const val CU_PHUT = 30L           // lần chụp cũ hơn chừng này thì mọi màn phải nói là dữ liệu cũ
        const val LECH_M = 40.0          // GPS cách tuyến quá chừng này (2 lần liền) thì tìm đường mới
        const val MAT_GPS_MS = 10_000L    // không có vị trí mới quá chừng này thì báo mất GPS
        val DIEM_MAU = 10.77210 to 106.69830
        const val TEN_DIEM_MAU = "Chợ Bến Thành"
        /** Vùng 30 ô TomTom (nam, tây, bắc, đông): lấy theo /api/thong-tin, đây là giá trị dự phòng. */
        val VUNG = doubleArrayOf(10.721, 106.607, 10.838, 106.748)
        const val GAN_DAY_TOI_DA = 6
        const val LICH_SU_TOI_DA = 100
        private val PHUT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm")
        /** Giờ đi mẫu để chạy lại dữ liệu đã thu (thứ Tư 25/11: ngày thường, đủ 288/288 lượt). */
        val GIO_MAU = listOf<Pair<String?, String>>(
            null to "Mới nhất",
            "2026-11-25 17:45:00" to "17:45 · T4 25/11",
            "2026-11-25 07:45:00" to "07:45 · T4 25/11",
        )
        private val DOC = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")
        private val GIO = DateTimeFormatter.ofPattern("HH:mm")
        private val NGAY = DateTimeFormatter.ofPattern("dd/MM")

        fun thoiDiem(s: String): LocalDateTime = LocalDateTime.parse(s.take(19), DOC)
        const val LAM_MOI_MS = 60_000L         // /api/thong-tin chỉ vài trăm byte; lớp kẹt chỉ tải lại khi có lần chụp mới
        const val TUA_MAC_DINH = 10
        val GIO_VN: ZoneId = ZoneId.of("Asia/Ho_Chi_Minh")
        fun gio(s: String): String = thoiDiem(s).format(GIO)
        fun gioNgay(s: String): String = thoiDiem(s).let { "${it.format(GIO)} · ${it.format(NGAY)}" }
        fun gioCong(s: String, phut: Double): String = thoiDiem(s).plusSeconds((phut * 60).toLong()).format(GIO)
    }
}

package vn.neket.app

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import org.maplibre.android.geometry.LatLng
import org.maplibre.android.geometry.LatLngBounds
import vn.neket.app.du_lieu.ApiNeKet
import vn.neket.app.du_lieu.Doan
import vn.neket.app.du_lieu.KetQuaTinhLai
import vn.neket.app.du_lieu.KetQuaTuyen
import vn.neket.app.du_lieu.LoiApi
import vn.neket.app.du_lieu.LopMuc
import vn.neket.app.du_lieu.ThongTin
import vn.neket.app.du_lieu.ViTriTrenTuyen
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

/** Tỉ lệ chiều dài đường chính theo mức, trong khung nhìn (Figma màn 01). */
data class TyLe(val ket: Double, val dong: Double, val thong: Double, val km: Double)

sealed interface TrangThai {
    data object DangNap : TrangThai
    data class Loi(val loi: LoiApi) : TrangThai
    data object SanSang : TrangThai
}

class MoHinhManHinh : ViewModel() {
    val api = ApiNeKet(BuildConfig.API_GOC, BuildConfig.API_MAT_KHAU)

    var trangThai by mutableStateOf<TrangThai>(TrangThai.DangNap); private set
    var thongTin by mutableStateOf<ThongTin?>(null); private set
    var doan by mutableStateOf<Map<Int, Doan>>(emptyMap()); private set
    var lopBayGio by mutableStateOf<LopMuc?>(null); private set
    val lopDuBao = mutableStateMapOf<Int, LopMuc>()
    var tam by mutableIntStateOf(0); private set
    var loiDuBao by mutableStateOf<String?>(null); private set
    var khungNhin by mutableStateOf<LatLngBounds?>(null)

    // Chọn tuyến. Chưa có GPS / tìm địa chỉ (bước sau): điểm đi mẫu là Chợ Bến Thành, điểm đến chọn bằng giữ lâu trên bản đồ.
    val diemDi = 10.77210 to 106.69830
    val tenDiemDi = "Chợ Bến Thành"
    var diemDen by mutableStateOf<Pair<Double, Double>?>(null); private set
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
        gio?.let { g -> viewModelScope.launch { runCatching { lopTuyen = api.tinhTrang(g) } } }
        chonDiemDen(den)
    }

    fun doiGioDi() {
        val k = GIO_MAU.indexOfFirst { it.first == gioDi }
        gioDi = GIO_MAU[(k + 1) % GIO_MAU.size].first
        lopTuyen = null
        gioDi?.let { g -> viewModelScope.launch { runCatching { lopTuyen = api.tinhTrang(g) } } }
        diemDen?.let { chonDiemDen(it) }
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
    var loiDanDuong by mutableStateOf<String?>(null); private set
    private var gioBatDau: LocalDateTime = LocalDateTime.now()
    private var tAo = 0.0
    private var lanKiemTiep: LocalDateTime = LocalDateTime.now()
    private var tongTruocM = 0.0
    private var duKienBanDauPhut = 0.0
    private var viecChay: Job? = null

    val gioAo: LocalDateTime get() = gioBatDau.plusNanos((tAo * 1e9).toLong())
    val tongDaDiM: Double get() = tongTruocM + (chuyen?.daDiM ?: 0.0)
    val lanKiemTiepChu: String get() = lanKiemTiep.format(GIO)
    val duKienBanDau: Double get() = duKienBanDauPhut
    val phutThat: Double get() = tAo / 60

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
                chuyen = ViTriTrenTuyen(dd)
                chayXe()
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
                if (c.xong) { nhip++; break }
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
            val kq = api.tinhLai(c.dd.canh[c.i - 1], c.dd.canh.copyOfRange(c.i, c.soCanh), diemDen ?: return, luc.format(DOC))
            if (kq.hetDuLieu) { hetDuLieu = true; return }
            c.capNhatBiet(kq.duKien, kq.rBiet)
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
        soLanDoi++
        hoiDoi = null; nhip++
    }

    fun giuTuyenCu() { hoiDoi = null; nhip++ }

    fun ketThucDi() {
        viecChay?.cancel()
        chuyen = null; hoiDoi = null; dangKiem = false
    }

    val lopDangXem: LopMuc? get() = if (tam == 0) lopBayGio else lopDuBao[tam]

    init { napLai() }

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

    fun chonDiemDen(p: Pair<Double, Double>) {
        diemDen = p
        tuyen = null; loiTuyen = null; chon = "toi_uu"; dangTimTuyen = true
        viecTuyen?.cancel()
        viecTuyen = viewModelScope.launch {
            try {
                val kq = api.tuyen(diemDi, p, gioDi)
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
        diemDen = null; tuyen = null; loiTuyen = null; dangTimTuyen = false; thongBao = null
    }

    companion object {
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
        fun gio(s: String): String = thoiDiem(s).format(GIO)
        fun gioNgay(s: String): String = thoiDiem(s).let { "${it.format(GIO)} · ${it.format(NGAY)}" }
        fun gioCong(s: String, phut: Double): String = thoiDiem(s).plusSeconds((phut * 60).toLong()).format(GIO)
    }
}

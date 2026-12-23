package vn.neket.app

import android.app.Application
import android.content.Context
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.lifecycle.AndroidViewModel
import androidx.lifecycle.viewModelScope
import kotlinx.coroutines.Job
import kotlinx.coroutines.delay
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import vn.neket.app.du_lieu.ApiNeKet
import vn.neket.app.du_lieu.KetQuaGuiMa
import vn.neket.app.du_lieu.KhoPhien
import vn.neket.app.du_lieu.LoiApi
import vn.neket.app.du_lieu.NguonLuat
import vn.neket.app.du_lieu.TaiKhoan
import vn.neket.app.du_lieu.TraLoiLuat
import vn.neket.app.giao_dien.ChuDe
import java.time.LocalTime

/** Màn tài khoản phủ toàn màn hình (giao diện 0.3, màn 01–04, 15). */
enum class ManTk { CHAO, DANG_KY, OTP, DANG_NHAP, QUEN_MK, NANG_CAP }

/** Nền tối: tự động khi trời tối (18:00–06:00), hoặc luôn sáng / luôn tối. */
enum class CheDoNen { TU_DONG, SANG, TOI }

/** Một tin trong khung trợ lý. Câu trả lời mới hiện dần như đang gõ; daGo = true thì hiện ngay (khỏi chạy lại khi cuộn). */
class TinNhan(val id: Long, val nguoi: Boolean, val chu: String, val tl: TraLoiLuat? = null, val loi: String? = null) {
    var daGo by mutableStateOf(nguoi || tl == null)
}

/**
 * Tài khoản Basic / Pro, trợ lý luật, nền sáng / tối (QĐ-068, QĐ-069). Mã phiên giữ trong KhoPhien (Android Keystore);
 * app không lưu số điện thoại đầy đủ hay mật khẩu. Lịch sử hỏi chỉ ở trong bộ nhớ, đóng app là mất.
 */
class MoHinhTaiKhoan(app: Application) : AndroidViewModel(app) {
    private val api = ApiNeKet(BuildConfig.API_GOC, BuildConfig.API_MAT_KHAU)
    private val kho = app.getSharedPreferences("ne_ket", Context.MODE_PRIVATE)
    private var phien: String? = KhoPhien.doc(app)

    var coPhien by mutableStateOf(phien != null); private set
    var taiKhoan by mutableStateOf<TaiKhoan?>(null); private set
    var dangNapTk by mutableStateOf(false); private set
    var loiTk by mutableStateOf<String?>(null); private set
    var thongBao by mutableStateOf<String?>(null)

    // ── Màn đăng ký / OTP / đăng nhập / quên mật khẩu / nâng cấp ──
    var man by mutableStateOf<ManTk?>(if (kho.getBoolean("da_chao", false)) null else ManTk.CHAO); private set
    private var manTruoc: ManTk? = null
    var sdt by mutableStateOf(""); private set
    var matKhau by mutableStateOf(""); private set
    var ma by mutableStateOf(""); private set
    var mucDich by mutableStateOf("dang_ky"); private set           // dang_ky | dat_lai
    var guiMa by mutableStateOf<KetQuaGuiMa?>(null); private set
    var guiLaiCon by mutableIntStateOf(0); private set
    var dangGui by mutableStateOf(false); private set
    var loiForm by mutableStateOf<String?>(null); private set
    private var demNguoc: Job? = null

    var maKichHoat by mutableStateOf(""); private set
    var ketQuaKichHoat by mutableStateOf<String?>(null); private set
    var kichHoatOk by mutableStateOf(false); private set

    // ── Trợ lý luật ──
    val tin = mutableStateListOf<TinNhan>()
    var cheDoHoi by mutableStateOf(if (phien != null) "ai" else "trich"); private set
    var cauHoi by mutableStateOf("")
    var dangHoi by mutableStateOf(false); private set
    var nguonMo by mutableStateOf<Pair<NguonLuat, String>?>(null)      // (nguồn, câu hỏi) cho tấm căn cứ
    private var dem = 0L

    // ── Nền sáng / tối ──
    var cheDoNen by mutableStateOf(runCatching { CheDoNen.valueOf(kho.getString("che_do_nen", "TU_DONG")!!) }.getOrDefault(CheDoNen.TU_DONG))
        private set

    init {
        capNhatNen()
        viewModelScope.launch { while (isActive) { delay(60_000); capNhatNen() } }
        if (phien != null) napTaiKhoan()
    }

    fun datCheDoNen(c: CheDoNen) { cheDoNen = c; kho.edit().putString("che_do_nen", c.name).apply(); capNhatNen() }

    private fun capNhatNen() {
        ChuDe.toi = when (cheDoNen) {
            CheDoNen.TOI -> true
            CheDoNen.SANG -> false
            CheDoNen.TU_DONG -> LocalTime.now().let { it.hour >= 18 || it.hour < 6 }
        }
    }

    // ───────────── Phiên ─────────────

    private fun luuPhien(token: String, tk: TaiKhoan) {
        phien = token; KhoPhien.luu(getApplication(), token)
        coPhien = true; taiKhoan = tk; loiTk = null
        cheDoHoi = "ai"
    }

    private fun xoaPhien() {
        phien = null; KhoPhien.luu(getApplication(), null)
        coPhien = false; taiKhoan = null
        cheDoHoi = "trich"
    }

    fun napTaiKhoan() {
        val p = phien ?: return
        dangNapTk = true; loiTk = null
        viewModelScope.launch {
            try { taiKhoan = api.toi(p) }
            catch (e: LoiApi) {
                if (e.loai == LoiApi.Loai.HET_PHIEN) { xoaPhien(); thongBao = e.message } else loiTk = e.message
            } finally { dangNapTk = false }
        }
    }

    fun dangXuat() {
        val p = phien
        xoaPhien()
        thongBao = "Đã đăng xuất"
        if (p != null) viewModelScope.launch { runCatching { api.dangXuat(p) } }
    }

    // ───────────── Các màn tài khoản ─────────────

    fun moMan(m: ManTk) {
        loiForm = null
        if (m == ManTk.DANG_KY || m == ManTk.QUEN_MK || m == ManTk.DANG_NHAP) { matKhau = ""; ma = "" }
        if (m == ManTk.NANG_CAP) { ketQuaKichHoat = null; kichHoatOk = false; maKichHoat = "" }
        manTruoc = man.takeIf { it == ManTk.CHAO }
        man = m
    }

    fun dongMan() {
        loiForm = null
        man = when (man) {
            ManTk.OTP -> if (mucDich == "dang_ky") ManTk.DANG_KY else ManTk.QUEN_MK
            ManTk.CHAO -> { kho.edit().putBoolean("da_chao", true).apply(); null }
            else -> manTruoc.also { manTruoc = null }
        }
    }

    // Gõ lại thì bỏ dòng lỗi cũ: để nguyên thì số đã sửa đúng mà dòng đỏ "số chưa đúng" vẫn nằm đó (23/12).
    fun goSdt(s: String) { sdt = s.filter { it.isDigit() || it == '+' || it == ' ' }.take(16); loiForm = null }
    fun goMatKhau(s: String) { matKhau = s.take(128); loiForm = null }
    fun goMa(s: String) { ma = s; loiForm = null }
    fun goMaKichHoat(s: String) { maKichHoat = s.uppercase().take(24); ketQuaKichHoat = null }

    fun boQuaChao() { kho.edit().putBoolean("da_chao", true).apply(); man = null; manTruoc = null }

    private fun xong(chu: String) {
        kho.edit().putBoolean("da_chao", true).apply()
        man = null; manTruoc = null; matKhau = ""; ma = ""; guiMa = null; demNguoc?.cancel()
        thongBao = chu
    }

    /** Số Việt Nam: 0xxxxxxxxx / 84… / +84…, đầu số di động 3, 5, 7, 8, 9 — máy chủ kiểm lại lần nữa. */
    private fun sdtHopLe(): Boolean = sdt.filter { it.isDigit() }.let { d ->
        val s = when { d.startsWith("84") -> d.drop(2); d.startsWith("0") -> d.drop(1); else -> d }
        s.length == 9 && s[0] in "35789"
    }

    /** Màn đăng ký (dang_ky) / quên mật khẩu (dat_lai): kiểm ô rồi xin mã 6 số. */
    fun xinMa(md: String) {
        loiForm = when {
            !sdtHopLe() -> "Số điện thoại chưa đúng (10 số, bắt đầu bằng 03, 05, 07, 08, 09)"
            matKhau.length < 8 -> "Mật khẩu cần ít nhất 8 ký tự"
            else -> null
        }
        if (loiForm != null) return
        mucDich = md
        guiMaMoi(chuyenMan = true)
    }

    fun guiLaiMa() { if (guiLaiCon == 0 && !dangGui) guiMaMoi(chuyenMan = false) }

    private fun guiMaMoi(chuyenMan: Boolean) {
        dangGui = true; loiForm = null
        viewModelScope.launch {
            try {
                val kq = api.guiMa(sdt, mucDich)
                guiMa = kq; ma = ""
                if (chuyenMan) man = ManTk.OTP
                chayDemNguoc(kq.guiLaiSau)
            } catch (e: LoiApi) {
                // Vừa xin mã cho số này chưa tới 60 giây (vd quay lại màn trước rồi bấm lại): mã cũ vẫn dùng được.
                if (e.choGiay != null && guiMa != null && chuyenMan) { man = ManTk.OTP; chayDemNguoc(e.choGiay) }
                else loiForm = e.message
            } finally { dangGui = false }
        }
    }

    private fun chayDemNguoc(giay: Int) {
        demNguoc?.cancel()
        guiLaiCon = giay
        demNguoc = viewModelScope.launch { while (guiLaiCon > 0) { delay(1000); guiLaiCon-- } }
    }

    fun xacNhanMa() {
        if (ma.length != 6 || dangGui) return
        dangGui = true; loiForm = null
        viewModelScope.launch {
            try {
                val (token, tk) = if (mucDich == "dang_ky") api.dangKy(sdt, ma, matKhau) else api.datLaiMatKhau(sdt, ma, matKhau)
                luuPhien(token, tk)
                xong(if (mucDich == "dang_ky") "Đã tạo tài khoản · 5 câu hỏi AI mỗi ngày" else "Đã đặt mật khẩu mới")
            } catch (e: LoiApi) {
                loiForm = e.message; ma = ""
            } finally { dangGui = false }
        }
    }

    fun dangNhap() {
        loiForm = when {
            !sdtHopLe() -> "Số điện thoại chưa đúng"
            matKhau.isEmpty() -> "Nhập mật khẩu"
            else -> null
        }
        if (loiForm != null || dangGui) return
        dangGui = true
        viewModelScope.launch {
            try {
                val (token, tk) = api.dangNhap(sdt, matKhau)
                luuPhien(token, tk)
                xong("Đã đăng nhập")
            } catch (e: LoiApi) { loiForm = e.message } finally { dangGui = false }
        }
    }

    fun kichHoat() {
        val p = phien ?: run { moMan(ManTk.DANG_KY); return }
        if (maKichHoat.isBlank() || dangGui) return
        dangGui = true; ketQuaKichHoat = null
        viewModelScope.launch {
            try {
                val tk = api.kichHoat(p, maKichHoat)
                taiKhoan = tk; kichHoatOk = true
                ketQuaKichHoat = "Đã kích hoạt Pro đến ${ngayVn(tk.proDen)}"
            } catch (e: LoiApi) {
                kichHoatOk = false; ketQuaKichHoat = e.message
                if (e.loai == LoiApi.Loai.HET_PHIEN) xoaPhien()
            } finally { dangGui = false }
        }
    }

    // ───────────── Trợ lý luật ─────────────

    /** "ai" cần tài khoản: chưa đăng nhập thì mở màn tạo tài khoản. */
    fun chonCheDo(c: String) {
        if (c == "ai" && !coPhien) { moMan(ManTk.DANG_KY); return }
        cheDoHoi = c
    }

    fun hoi(cauGo: String = cauHoi) {
        val cau = cauGo.trim().take(300)
        if (cau.length < 3 || dangHoi) return
        cauHoi = ""
        tin.add(TinNhan(++dem, true, cau))
        dangHoi = true
        viewModelScope.launch {
            val cd = if (cheDoHoi == "ai" && phien != null) "ai" else "trich"
            try {
                val tl = try { api.hoiLuat(cau, cd, phien) } catch (e: LoiApi) {
                    if (e.loai != LoiApi.Loai.HET_PHIEN) throw e
                    xoaPhien(); thongBao = "Phiên đăng nhập đã hết · câu này trả bằng tra cứu"
                    api.hoiLuat(cau, "trich", null)
                }
                tl.taiKhoan?.let { taiKhoan = it }
                tin.add(TinNhan(++dem, false, tl.traLoi, tl))
            } catch (e: LoiApi) {
                tin.add(TinNhan(++dem, false, "", loi = e.message))
            } finally { dangHoi = false }
        }
    }

    fun xoaHoi() { tin.clear() }

    companion object {
        /** "2027-01-10" → "10/01/2027". */
        fun ngayVn(s: String?): String = s?.split("-")?.takeIf { it.size == 3 }?.let { "${it[2]}/${it[1]}/${it[0]}" } ?: (s ?: "")
    }
}

package vn.neket.app.giao_dien

import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import vn.neket.app.R

/**
 * Nền sáng / tối (giao diện 0.3, QĐ-069). Đọc trong lúc vẽ nên đổi cờ là cả app vẽ lại theo bộ màu kia.
 * Cờ do MoHinhTaiKhoan đặt theo cài đặt "Nền tối": tự động (18:00–06:00), luôn sáng, luôn tối.
 */
object ChuDe {
    var toi by mutableStateOf(false)
}

private fun c(sang: Long, toi: Long) = if (ChuDe.toi) Color(toi) else Color(sang)

/**
 * Bộ màu Né Kẹt (Figma trang 01, QĐ-038; thêm bản tối và màu PRO ở QĐ-069). Ba màu kẹt / đông / thông CHỈ dùng cho tình
 * trạng đường. Màu PRO tím–xanh cố ý khác màu "đông".
 */
object Mau {
    val nen get() = c(0xFFF4F1EA, 0xFF0C1424)
    val mat get() = c(0xFFFFFFFF, 0xFF141E33)
    val kinh get() = c(0xEBFFFFFF, 0xEB141E33)              // thẻ "kính" nổi trên bản đồ (không có blur nền: giả bằng độ trong)
    val vienKinh get() = c(0xA6FFFFFF, 0x14FFFFFF)
    val vien get() = c(0xFFE4DED2, 0xFF24304A)
    val vien2 get() = c(0xFFD6CFC1, 0xFF2E3B58)
    val muc get() = c(0xFF14213D, 0xFFEEF2FA)
    val mucPhu get() = c(0xFF4B5568, 0xFFB3BCCF)
    val mucMo get() = c(0xFF646C7C, 0xFF8E98AE)
    val nhan get() = c(0xFF1846C8, 0xFF5B8CFF)
    val nhanDam get() = c(0xFF0E2C86, 0xFF8FB0FF)
    val nhanNhat get() = c(0xFFE8EEFC, 0xFF1B2848)
    val trenNhan get() = c(0xFFFFFFFF, 0xFF06102A)          // chữ / icon trên nền màu nhấn
    val thong get() = c(0xFF2E9E5B, 0xFF3CC074)
    val dong get() = c(0xFFE8A23A, 0xFFF2B14E)
    val ket get() = c(0xFFD23B2E, 0xFFF05A4B)
    val dongDuong get() = c(0xFF3C3A36, 0xFF8A8F99)
    val ketNhat get() = c(0xFFFBE5E2, 0xFF3A1C22)
    val chuKet get() = c(0xFF9E2418, 0xFFFF9A8E)
    // Lớp điểm dễ ngập: màu nước, khác 3 màu kẹt / đông / thông và màu tuyến.
    val ngap get() = c(0xFF0A8DAF, 0xFF2BB3D6)
    val ngapNhat get() = c(0xFFDDF1F6, 0xFF0F2E3A)
    val chuNgap get() = c(0xFF066A84, 0xFF7FD3EA)
    val theRe get() = c(0xFF14213D, 0xFF1B2742)             // thẻ lệnh rẽ khi dẫn đường
    val theRePhu get() = c(0xFF0B1730, 0xFF141E33)
    val proA = Color(0xFF7B5CFF)
    val proB = Color(0xFF1846C8)
    val proNhat get() = c(0xFFEFEBFF, 0xFF231C46)
    val pro get() = Brush.linearGradient(listOf(proA, proB))
    val mo get() = Color(0x6B060A16)                        // lớp tối phía sau tấm kéo

    // Dạng chuỗi cho kiểu bản đồ MapLibre (lớp vẽ chồng; nền bản đồ đổi theo LopBanDo.datNenToi).
    const val HEX_THONG = "#2E9E5B"
    const val HEX_DONG = "#E8A23A"
    const val HEX_KET = "#D23B2E"
    const val HEX_DONG_DUONG = "#3C3A36"
    const val HEX_NHAN = "#1846C8"
    const val HEX_NHAN_DAM = "#0E2C86"
    const val HEX_TUYEN_KHAC = "#8E97A8"
    const val HEX_TUYEN_KHAC_VIEN = "#6B7486"
    const val HEX_MUC = "#14213D"
    const val HEX_NGAP = "#0A8DAF"
}

/** Thang kẹt (giống web, API, khai phá): r < 40 kẹt, 40–75 đông, ≥ 75 thông; r < 0 = đường đóng. */
enum class MucKet(val ten: String) {
    KET("Kẹt"), DONG("Đông"), THONG("Thông"), DONG_DUONG("Đóng");

    val mau: Color
        get() = when (this) { KET -> Mau.ket; DONG -> Mau.dong; THONG -> Mau.thong; DONG_DUONG -> Mau.dongDuong }

    companion object {
        fun cua(r: Int): MucKet = when {
            r < 0 -> DONG_DUONG
            r < 40 -> KET
            r < 75 -> DONG
            else -> THONG
        }
    }
}

val Lexend = FontFamily(
    Font(R.font.lexend_thuong, FontWeight.Normal),
    Font(R.font.lexend_vua, FontWeight.Medium),
    Font(R.font.lexend_dam, FontWeight.SemiBold),
)

/** Thang chữ (Figma trang 01, bảng "Chữ — Lexend"). Kiểu có màu đọc Mau lúc dùng để theo nền sáng / tối. */
object Chu {
    val khoangCachRe = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 34.sp, letterSpacing = (-0.02).em)
    val soLon = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 26.sp, letterSpacing = (-0.02).em)
    val tieuDe = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 19.sp)
    val tieuDeLon = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 26.sp, letterSpacing = (-0.02).em, lineHeight = 32.sp)
    val lenh = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.Medium, fontSize = 17.sp)
    val than = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.Normal, fontSize = 15.sp)
    val thanVua = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.Medium, fontSize = 15.sp)
    val phu get() = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.Normal, fontSize = 13.sp, color = Mau.mucPhu)
    val chuThich get() = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.Normal, fontSize = 11.5.sp, color = Mau.mucMo, lineHeight = 16.sp)
    val nhan = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 11.sp, letterSpacing = 0.04.em)
    val nut = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
}

/** Số kiểu Việt: dấu phẩy thập phân (23,9). */
fun soVn(x: Double, chuSo: Int = 1): String = String.format(java.util.Locale.US, "%.${chuSo}f", x).replace('.', ',')

/** OSM có chỗ gõ "Ð" (U+00D0) thay "Đ" (U+0110), vd "Nguyễn Ðình Chiểu" (CAN_NHO 26/11). */
fun sachTen(t: String): String = t.replace('Ð', 'Đ')

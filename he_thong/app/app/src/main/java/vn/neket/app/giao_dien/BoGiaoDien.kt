package vn.neket.app.giao_dien

import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import vn.neket.app.R

/** Bộ màu Né Kẹt (Figma trang 01, QĐ-038). Ba màu kẹt / đông / thông CHỈ dùng cho tình trạng đường. */
object Mau {
    val nen = Color(0xFFF4F1EA)
    val mat = Color(0xFFFFFFFF)
    val vien = Color(0xFFE4DED2)
    val vien2 = Color(0xFFD6CFC1)
    val muc = Color(0xFF14213D)
    val mucPhu = Color(0xFF4B5568)
    val mucMo = Color(0xFF858D9E)
    val nhan = Color(0xFF1846C8)
    val nhanDam = Color(0xFF0E2C86)
    val nhanNhat = Color(0xFFE8EEFC)
    val thong = Color(0xFF2E9E5B)
    val dong = Color(0xFFE8A23A)
    val ket = Color(0xFFD23B2E)
    val dongDuong = Color(0xFF3C3A36)
    val ketNhat = Color(0xFFFBE5E2)
    val chuKet = Color(0xFF9E2418)
    // Lớp điểm dễ ngập: màu nước, khác 3 màu kẹt / đông / thông và màu tuyến (xanh dương #1846C8).
    val ngap = Color(0xFF0A8DAF)
    val ngapNhat = Color(0xFFDDF1F6)
    val chuNgap = Color(0xFF066A84)

    // Dạng chuỗi cho kiểu bản đồ MapLibre.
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
enum class MucKet(val ten: String, val mau: Color) {
    KET("Kẹt", Mau.ket), DONG("Đông", Mau.dong), THONG("Thông", Mau.thong), DONG_DUONG("Đóng", Mau.dongDuong);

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

/** Thang chữ (Figma trang 01, bảng "Chữ — Lexend"). */
object Chu {
    val khoangCachRe = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 34.sp, letterSpacing = (-0.02).em)
    val soLon = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 26.sp, letterSpacing = (-0.02).em)
    val tieuDe = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 19.sp)
    val lenh = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.Medium, fontSize = 17.sp)
    val than = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.Normal, fontSize = 15.sp)
    val thanVua = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.Medium, fontSize = 15.sp)
    val phu = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.Normal, fontSize = 13.sp, color = Mau.mucPhu)
    val chuThich = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.Normal, fontSize = 11.5.sp, color = Mau.mucMo, lineHeight = 16.sp)
    val nhan = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 11.sp, letterSpacing = 0.04.em)
    val nut = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 16.sp)
}

/** Số kiểu Việt: dấu phẩy thập phân (23,9). */
fun soVn(x: Double, chuSo: Int = 1): String = String.format(java.util.Locale.US, "%.${chuSo}f", x).replace('.', ',')

/** OSM có chỗ gõ "Ð" (U+00D0) thay "Đ" (U+0110), vd "Nguyễn Ðình Chiểu" (CAN_NHO 26/11). */
fun sachTen(t: String): String = t.replace('Ð', 'Đ')

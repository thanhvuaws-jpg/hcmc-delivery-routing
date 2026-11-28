package vn.neket.app.du_lieu

import org.json.JSONArray
import java.time.LocalDateTime
import java.time.format.DateTimeFormatter

/**
 * Cảnh báo dọc tuyến (canh_bao của /api/dan-duong, /api/tinh-lai, /api/tuyen; QĐ-048): sự cố TomTom sửa / đóng đường
 * còn thấy ở lần chụp, hoặc cạnh đóng một phần trên số đo. CHỈ ĐỂ BÁO, không đổi tuyến.
 *  loai: sua_duong | dong_duong | dong_mot_phan | dong_han
 *  iDau, iCuoi: chỉ số cạnh trong tuyến (gồm cả cuối); cachM: từ đầu tuyến tới đầu đoạn; daiM: dài đoạn.
 *  coSoDo, r, phanDong: số đo lúc đó ở các cạnh ấy (r = % tốc độ thường của phần còn mở).
 */
data class CanhBao(
    val loai: String, val iDau: Int, val iCuoi: Int, val cachM: Double, val daiM: Double, val ten: String?,
    val coSoDo: Boolean, val r: Int?, val phanDong: Int,
    val moTa: String? = null, val tu: String? = null, val den: String? = null, val tuLuc: String? = null,
) {
    val laSuaDuong: Boolean get() = loai == "sua_duong"

    /** Dời sang hệ của tuyến dài hơn: phần tuyến được báo bắt đầu ở cạnh tu, cách đầu tuyến tuM mét. */
    fun dich(tu: Int, tuM: Double) = copy(iDau = iDau + tu, iCuoi = iCuoi + tu, cachM = cachM + tuM)

    companion object {
        fun docDs(a: JSONArray?): List<CanhBao> {
            a ?: return emptyList()
            return (0 until a.length()).map { k ->
                val o = a.getJSONObject(k)
                val sd = o.getJSONObject("so_do")
                fun chu(t: String) = if (o.isNull(t)) null else o.optString(t).takeIf { it.isNotEmpty() }
                CanhBao(
                    loai = o.getString("loai"), iDau = o.getInt("i_dau"), iCuoi = o.getInt("i_cuoi"),
                    cachM = o.getDouble("cach_m"), daiM = o.getDouble("dai_m"), ten = chu("ten"),
                    coSoDo = sd.optBoolean("co_so_do"), r = if (sd.isNull("r")) null else sd.getInt("r"),
                    phanDong = sd.optInt("phan_dong"), moTa = chu("mo_ta"), tu = chu("tu"), den = chu("den"), tuLuc = chu("tu_luc"),
                )
            }
        }
    }
}

/** Chữ trên thẻ cảnh báo (màn 12, luật ở thiet_ke_app/man_canh_bao.py). suaDuong: icon nón (sửa đường) hay biển cấm. */
data class NoiDungCanhBao(val suaDuong: Boolean, val tieuDe: String, val duong: String, val giaiThich: String)

private val DOC = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss")
private val GIO = DateTimeFormatter.ofPattern("HH:mm")
private val NGAY_GIO = DateTimeFormatter.ofPattern("dd/MM HH:mm")

private fun thoiDiem(s: String): LocalDateTime = LocalDateTime.parse(s.take(19).let { if (it.length == 16) "$it:00" else it }, DOC)

/** "15:55" nếu cùng ngày với luc, không thì "23/11 20:20". */
private fun mocTu(t: String, luc: String): String {
    val a = thoiDiem(t); val b = thoiDiem(luc)
    return if (a.toLocalDate() == b.toLocalDate()) a.format(GIO) else a.format(NGAY_GIO)
}

private fun sach(t: String) = t.replace('Ð', 'Đ')

/**
 * luc: giờ hiện tại của chuyến (để ghi "từ 15:55" hay "từ 23/11 20:20"); lanChup: lần chụp TomTom app đang biết.
 * Chữ đổi theo việc TomTom báo gì và số đo thấy gì, để không báo "đóng" khi xe vẫn chạy.
 */
fun noiDung(cb: CanhBao, luc: String, lanChup: String): NoiDungCanhBao {
    var duong = sach(cb.ten ?: "Đường không tên")
    if (cb.tu != null && cb.den != null)
        duong += " · đoạn ${sach(cb.tu).removePrefix("Đường ")} → ${sach(cb.den).removePrefix("Đường ")}"
    val chup = thoiDiem(lanChup).format(GIO)
    val tu = cb.tuLuc?.let { mocTu(it, luc) }
    return when {
        cb.loai == "sua_duong" -> NoiDungCanhBao(true, "Sửa đường", duong,
            "TomTom báo từ $tu · lần chụp $chup " +
                (if (cb.coSoDo && cb.r != null) "xe vẫn qua được, chậm (${cb.r}% tốc độ thường)." else "đoạn này chưa có số đo tốc độ."))
        cb.loai == "dong_duong" && !cb.coSoDo -> NoiDungCanhBao(false, "Có thể đang đóng đường", duong,
            "TomTom báo đóng từ $tu. Đoạn này chưa có số đo nên tuyến chưa né được: gặp rào thì rẽ đường khác, app tự tìm lại.")
        cb.loai == "dong_duong" -> NoiDungCanhBao(false, "Báo đóng đường", duong,
            "TomTom báo đóng từ $tu, nhưng lần chụp $chup vẫn thấy xe chạy (${cb.r}%): có thể chỉ đóng một phần.")
        cb.loai == "dong_mot_phan" -> NoiDungCanhBao(false, "Đóng một phần", duong,
            "Lần chụp $chup có phần đường đóng; phần còn mở xe chạy ${cb.r}% tốc độ thường. Đi chậm, để ý biển báo.")
        else -> NoiDungCanhBao(false, "Đường đóng", duong, "Lần chụp $chup thấy đóng hẳn, không còn đường khác.")
    }
}

/** Cảnh báo đang hiện: conM = còn bao xa tới đầu đoạn, hoặc tới cuối đoạn khi đang qua. */
data class CanhBaoHien(val cb: CanhBao, val conM: Double, val dangQua: Boolean)

/** Cảnh báo GẦN NHẤT chưa qua hết, ở chỗ đã đi daDiM; chỉ hiện khi đầu đoạn còn ≤ hienTuM. */
fun canhBaoHien(ds: List<CanhBao>, daDiM: Double, hienTuM: Double = HIEN_TU_M): CanhBaoHien? {
    val cb = ds.filter { it.cachM + it.daiM > daDiM }.minByOrNull { it.cachM } ?: return null
    return when {
        cb.cachM <= daDiM -> CanhBaoHien(cb, cb.cachM + cb.daiM - daDiM, true)
        cb.cachM - daDiM <= hienTuM -> CanhBaoHien(cb, cb.cachM - daDiM, false)
        else -> null
    }
}

const val HIEN_TU_M = 800.0

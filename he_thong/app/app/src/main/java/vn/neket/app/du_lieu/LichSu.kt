package vn.neket.app.du_lieu

import org.json.JSONArray
import org.json.JSONObject

/**
 * Một chuyến đã đi (màn 10). Chỉ lưu trên máy (SharedPreferences), không gửi đi đâu.
 *  batDau: "yyyy-MM-dd HH:mm" — giờ thật nếu dẫn GPS, giờ trong dữ liệu đã thu nếu chạy lại bằng xe ảo.
 *  phutDuKien: giờ đến app báo lúc bấm "Bắt đầu đi"; phutDi: thời gian đi thật (GPS) / chạy lại (xe ảo).
 *  xong = false: bấm Kết thúc giữa đường.
 */
data class ChuyenDaDi(
    val batDau: String, val gps: Boolean,
    val tenDi: String, val tenDen: String, val den: Pair<Double, Double>,
    val km: Double, val phutDi: Double, val phutDuKien: Double,
    val soLanTimLai: Int, val soLanDoi: Int, val xong: Boolean,
) {
    val ngay: String get() = batDau.take(10)

    fun json(): JSONObject = JSONObject().put("bat_dau", batDau).put("gps", gps).put("ten_di", tenDi).put("ten_den", tenDen)
        .put("den", JSONArray(listOf(den.first, den.second))).put("km", km).put("phut_di", phutDi).put("phut_du_kien", phutDuKien)
        .put("tim_lai", soLanTimLai).put("doi", soLanDoi).put("xong", xong)

    companion object {
        fun tuJson(j: JSONObject): ChuyenDaDi {
            val d = j.getJSONArray("den")
            return ChuyenDaDi(j.getString("bat_dau"), j.optBoolean("gps"), j.optString("ten_di"), j.optString("ten_den"),
                d.getDouble(0) to d.getDouble(1), j.optDouble("km", 0.0), j.optDouble("phut_di", 0.0), j.optDouble("phut_du_kien", 0.0),
                j.optInt("tim_lai"), j.optInt("doi"), j.optBoolean("xong", true))
        }

        fun docDanhSach(chu: String?): List<ChuyenDaDi> = runCatching {
            val a = JSONArray(chu ?: "[]")
            (0 until a.length()).map { tuJson(a.getJSONObject(it)) }
        }.getOrDefault(emptyList())

        fun ghiDanhSach(ds: List<ChuyenDaDi>): String = JSONArray(ds.map { it.json() }).toString()
    }
}

data class TomTatLichSu(val soChuyen: Int, val km: Double, val timLai: Int, val doi: Int)

fun tomTat(ds: List<ChuyenDaDi>) = TomTatLichSu(ds.size, ds.sumOf { it.km }, ds.sumOf { it.soLanTimLai }, ds.sumOf { it.soLanDoi })

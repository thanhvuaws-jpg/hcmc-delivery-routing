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
    val hinh: List<Pair<Double, Double>> = emptyList(),      // tuyến cuối, đã rút gọn (≤ 48 điểm) để vẽ tuyến thu nhỏ (0.3)
) {
    val ngay: String get() = batDau.take(10)

    fun json(): JSONObject = JSONObject().put("bat_dau", batDau).put("gps", gps).put("ten_di", tenDi).put("ten_den", tenDen)
        .put("den", JSONArray(listOf(den.first, den.second))).put("km", km).put("phut_di", phutDi).put("phut_du_kien", phutDuKien)
        .put("tim_lai", soLanTimLai).put("doi", soLanDoi).put("xong", xong)
        .put("hinh", JSONArray(hinh.map { JSONArray(listOf(Math.round(it.first * 1e5) / 1e5, Math.round(it.second * 1e5) / 1e5)) }))

    companion object {
        fun tuJson(j: JSONObject): ChuyenDaDi {
            val d = j.getJSONArray("den")
            return ChuyenDaDi(j.getString("bat_dau"), j.optBoolean("gps"), j.optString("ten_di"), j.optString("ten_den"),
                d.getDouble(0) to d.getDouble(1), j.optDouble("km", 0.0), j.optDouble("phut_di", 0.0), j.optDouble("phut_du_kien", 0.0),
                j.optInt("tim_lai"), j.optInt("doi"), j.optBoolean("xong", true),
                j.optJSONArray("hinh")?.let { h -> (0 until h.length()).map { h.getJSONArray(it).let { p -> p.getDouble(0) to p.getDouble(1) } } }
                    ?: emptyList())
        }

        fun docDanhSach(chu: String?): List<ChuyenDaDi> = runCatching {
            val a = JSONArray(chu ?: "[]")
            (0 until a.length()).map { tuJson(a.getJSONObject(it)) }
        }.getOrDefault(emptyList())

        fun ghiDanhSach(ds: List<ChuyenDaDi>): String = JSONArray(ds.map { it.json() }).toString()

        /** Rút gọn tuyến còn tối đa toiDa điểm (lấy đều theo chỉ số, giữ hai đầu) — chỉ để vẽ hình nhỏ. */
        fun rutGon(vi: DoubleArray, kinh: DoubleArray, toiDa: Int = 48): List<Pair<Double, Double>> {
            val n = minOf(vi.size, kinh.size)
            if (n <= toiDa) return (0 until n).map { vi[it] to kinh[it] }
            return (0 until toiDa).map { k -> ((k.toLong() * (n - 1)) / (toiDa - 1)).toInt().let { vi[it] to kinh[it] } }
        }
    }
}

data class TomTatLichSu(val soChuyen: Int, val km: Double, val timLai: Int, val doi: Int)

fun tomTat(ds: List<ChuyenDaDi>) = TomTatLichSu(ds.size, ds.sumOf { it.km }, ds.sumOf { it.soLanTimLai }, ds.sumOf { it.soLanDoi })

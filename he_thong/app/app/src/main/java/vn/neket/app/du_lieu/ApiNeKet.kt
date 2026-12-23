package vn.neket.app.du_lieu

import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.async
import kotlinx.coroutines.awaitAll
import kotlinx.coroutines.coroutineScope
import kotlinx.coroutines.withContext
import okhttp3.Cache
import okhttp3.MediaType.Companion.toMediaType
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.RequestBody.Companion.toRequestBody
import org.json.JSONArray
import org.json.JSONObject
import java.util.concurrent.TimeUnit
import kotlin.math.cos
import kotlin.math.sqrt

/** Lỗi gọi API, kèm câu tiếng Việt để hiện trên thẻ báo lỗi tự vẽ (không dùng Toast / hộp thoại mặc định). */
class LoiApi(val loai: Loai, message: String, val choGiay: Int? = null) : Exception(message) {
    /** TAI_KHOAN: lỗi tài khoản có câu tiếng Việt của máy chủ (trùng số, sai mật khẩu, gửi mã quá sớm…);
     *  HET_PHIEN: mã phiên không còn hiệu lực, phải đăng nhập lại. */
    enum class Loai { KHONG_KET_NOI, CAN_MAT_KHAU, YEU_CAU_SAI, MAY_CHU, TAI_KHOAN, HET_PHIEN }
}

/** vung: nam, tây, bắc, đông của vùng bản đồ có dữ liệu (30 ô TomTom). */
data class ThongTin(val moiNhat: String, val khoangDuBao: Pair<String, String>?, val vung: DoubleArray?)

/** Đoạn đường chính (API /api/hinh-doan): hình [vĩ, kinh] + chiều dài và điểm giữa để tính "quanh bạn". */
class Doan(val id: Int, val vi: DoubleArray, val kinh: DoubleArray) {
    val daiM: Double
    val giuaVi: Double
    val giuaKinh: Double

    init {
        var s = 0.0
        for (i in 1 until vi.size) s += khoangCachM(vi[i - 1], kinh[i - 1], vi[i], kinh[i])
        daiM = s
        val k = vi.size / 2
        giuaVi = vi[k]; giuaKinh = kinh[k]
    }
}

/** Mức r (điểm %) từng đoạn ở một thời điểm: tình trạng (bây giờ) hoặc dự báo (tam phút). */
data class LopMuc(val lanChup: String, val tamPhut: Int, val khungDich: String?, val doan: IntArray, val r: IntArray)

data class PhuongAn(
    val ma: String,                 // ngan_nhat | nhanh_nhat | toi_uu
    val viKinh: List<Pair<Double, Double>>,
    val canh: List<Int>,
    val daiM: Double,
    val phut: Double,
    val soCanhKet: Int,
    val soReTraiLon: Int,
    val tenDuong: List<String>,
    val kmKet: Double,              // từ /api/dan-duong: tổng dài các cạnh r < 40 lúc lập tuyến
    val mNgap: Double = 0.0,        // mét đi qua cạnh dễ ngập đang bị phạt (chỉ > 0 khi tính mưa ≥ 1 mm/h / triều cường)
    val canhBao: List<CanhBao> = emptyList(),   // sửa / đóng đường dọc tuyến lúc lập tuyến (QĐ-048)
) {
    val soHem: Int get() = tenDuong.filter { it.startsWith("Hẻm") }.toSet().size
}

/** quaDuongDong: đường đóng bít mọi lối nên tuyến buộc phải qua đoạn đóng (QĐ-076) — phải nói rõ cho người dùng.
 *  tinhDuBao: chọn đường và giờ đến có tính kẹt xe dự báo cho từng khe 15 phút sau lúc đi (QĐ-075). */
data class KetQuaTuyen(val lanChup: String, val phuongAn: Map<String, PhuongAn>, val quaDuongDong: Boolean = false,
                       val tinhDuBao: Boolean = false)

/** Mưa giờ đó (/api/thoi-tiet): số lớn nhất trong 5 điểm thời tiết; null = chưa có số đo giờ đó. luc: giờ đã hỏi. */
data class ThoiTiet(val luc: String?, val gio: String, val muaMm: Double?, val nguon: String?)

/** Điểm dễ ngập (/api/ngap, danh sách PC08 06/10/2026) đã ghép vào các cạnh: mỗi cạnh là một đường gấp khúc. */
data class DiemNgap(val stt: Int, val doMua: Boolean, val duong: String, val moTa: String,
                    val canh: List<List<Pair<Double, Double>>>)

data class Buoc(val kieu: String, val ten: String, val taiM: Double, val chu: String)

/**
 * Dữ liệu dẫn đường một tuyến (/api/dan-duong), các mảng theo CẠNH.
 *  duKien, rBiet: điều hệ thống BIẾT lúc lập / tính lại tuyến — dùng cho giờ đến, màu đường phía trước.
 *  giay: thời gian thật đi qua từng cạnh, chạy lại từ dữ liệu đã thu — chỉ để xe ảo di chuyển, không hiện như "biết trước".
 */
class DanDuong(
    val luc: String, val lanChup: String, val canh: IntArray,
    val vi: DoubleArray, val kinh: DoubleArray,           // toạ độ nút: dài = số cạnh + 1
    val dai: DoubleArray, val buoc: List<Buoc>,
    val duKien: DoubleArray, val rBiet: IntArray, val giay: DoubleArray,
    val hetDuLieu: Boolean,
    canhBao: List<CanhBao> = emptyList(),
) {
    val tichLuyM = DoubleArray(dai.size + 1).also { for (i in dai.indices) it[i + 1] = it[i] + dai[i] }
    val tongM get() = tichLuyM[dai.size]

    /** Sửa / đóng đường dọc tuyến (QĐ-048), theo lần chupCanhBao; mỗi lần chụp mới thay phần còn lại. */
    var canhBao: List<CanhBao> = canhBao; private set
    var chupCanhBao: String = lanChup; private set

    /** /api/tinh-lai trả cảnh báo của phần tuyến bắt đầu ở cạnh tu (i_dau tính từ đó): thay mọi cảnh báo chưa qua hết cạnh tu. */
    fun capNhatCanhBao(tu: Int, moi: List<CanhBao>, lanChup: String?) {
        if (tu !in 0..dai.size) return
        canhBao = canhBao.filter { it.iCuoi < tu } + moi.map { it.dich(tu, tichLuyM[tu]) }
        if (lanChup != null) chupCanhBao = lanChup
    }
}

/** Kết quả /api/tinh-lai: xe vừa đi hết một cạnh, có lần chụp mới. */
data class KetQuaTinhLai(
    val hetDuLieu: Boolean, val doi: Boolean, val lyDo: String?, val lanChup: String?,
    val phutCu: Double?, val phutMoi: Double?,
    val duKien: DoubleArray?, val rBiet: IntArray?,       // của phần còn lại tuyến CŨ, theo lần chụp mới
    val moi: DanDuong?,
    val canhBao: List<CanhBao>? = null,                   // cảnh báo của phần còn lại tuyến CŨ (i_dau từ cạnh đầu của nó)
)

/**
 * Một kết quả tìm (/api/tim-dia-diem, QĐ-042) hoặc tên một điểm (/api/ten-diem). Nguồn OSM, tìm ngay trên API.
 * nhom: hoc | y_te | mua_sam | tho_tu | xe | duong | khac (chọn icon). dam: các khúc của tên khớp câu gõ (in đậm).
 */
data class DiaDiem(
    val ten: String, val nhan: String, val nhom: String, val phu: String,
    val vi: Double, val kinh: Double, val cachM: Int? = null, val dam: List<IntRange> = emptyList(),
) {
    val diem: Pair<Double, Double> get() = vi to kinh

    /** Lưu "gần đây" trên máy (không gửi đi đâu). */
    fun json(): JSONObject = JSONObject().put("ten", ten).put("nhan", nhan).put("nhom", nhom).put("phu", phu)
        .put("vi", vi).put("kinh", kinh)

    companion object {
        fun tuJson(j: JSONObject) = DiaDiem(
            ten = j.getString("ten"), nhan = j.optString("nhan"), nhom = j.optString("nhom", "khac"),
            phu = j.optString("phu"), vi = j.getDouble("vi"), kinh = j.getDouble("kinh"),
            cachM = if (j.isNull("cach_m") || !j.has("cach_m")) null else j.getInt("cach_m"),
            dam = j.optJSONArray("dam")?.let { a -> (0 until a.length()).map { a.getJSONArray(it).let { k -> k.getInt(0) until k.getInt(1) } } }
                ?: emptyList(),
        )
    }
}

/** Khoảng cách theo mặt cầu (haversine), cho khoảng xa: công thức phẳng ở dưới sai hẳn khi cách hàng nghìn km. */
fun khoangCachCauM(a1: Double, b1: Double, a2: Double, b2: Double): Double {
    val p1 = Math.toRadians(a1); val p2 = Math.toRadians(a2)
    val dp = p2 - p1; val dl = Math.toRadians(b2 - b1)
    val h = Math.sin(dp / 2).let { it * it } + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2).let { it * it }
    return 2 * 6_371_000.0 * Math.asin(Math.sqrt(h.coerceIn(0.0, 1.0)))
}

/** Phương vị từ điểm 1 tới điểm 2 (độ, 0 = Bắc, 90 = Đông), xấp xỉ phẳng — đủ cho vài trăm mét. */
fun phuongVi(a1: Double, b1: Double, a2: Double, b2: Double): Double {
    val dy = (a2 - a1) * 110574.0
    val dx = (b2 - b1) * 111320.0 * cos(Math.toRadians((a1 + a2) / 2))
    return (Math.toDegrees(Math.atan2(dx, dy)) + 360.0) % 360.0
}

/** Xấp xỉ phẳng, đủ cho trong thành phố (vài chục km). */
fun khoangCachM(a1: Double, b1: Double, a2: Double, b2: Double): Double {
    val dy = (a2 - a1) * 110574.0
    val dx = (b2 - b1) * 111320.0 * cos(Math.toRadians((a1 + a2) / 2))
    return sqrt(dx * dx + dy * dy)
}

/**
 * Gọi API của đề tài (he_thong/api/may_chu.py). Làm local: API chạy trên máy tính, máy ảo gọi qua 10.0.2.2.
 * Mật khẩu (QĐ-036) chỉ gửi khi có cấu hình; API local không đặt mật khẩu.
 * thuMucTam: bộ nhớ tạm HTTP (QĐ-047). Chỉ /api/hinh-doan có Cache-Control + ETag nên chỉ nó được giữ: mở lại app trong
 * 1 giờ thì không gọi mạng, quá 1 giờ thì hỏi kèm If-None-Match, API trả 304 (vài trăm byte) thay vì 272 KB.
 */
class ApiNeKet(private val goc: String, private val matKhau: String, thuMucTam: java.io.File? = null) {
    private val http = OkHttpClient.Builder()
        .connectTimeout(8, TimeUnit.SECONDS)
        .readTimeout(90, TimeUnit.SECONDS)     // lần đầu API nạp đồ thị + hồ sơ có thể lâu
        .apply { if (thuMucTam != null) cache(Cache(java.io.File(thuMucTam, "http"), 8L * 1024 * 1024)) }
        .build()

    /** phien: mã phiên tài khoản (QĐ-068) gửi qua X-Phien — Authorization đã dành cho mật khẩu API (QĐ-036). */
    private suspend fun goi(duong: String, than: JSONObject? = null, phien: String? = null): String = withContext(Dispatchers.IO) {
        val b = Request.Builder().url(goc.trimEnd('/') + duong)
        if (matKhau.isNotEmpty()) b.header("Authorization", "Bearer $matKhau")
        if (phien != null) b.header("X-Phien", phien)
        if (than != null) b.post(than.toString().toRequestBody("application/json".toMediaType()))
        val tl = try {
            http.newCall(b.build()).execute()
        } catch (e: java.io.IOException) {
            throw LoiApi(LoiApi.Loai.KHONG_KET_NOI, "Không có mạng hoặc máy chủ đang tắt")
        }
        tl.use {
            // Mạng đứt giữa lúc đang nhận (đi xe qua chỗ sóng yếu) cũng là không kết nối được, không để app văng.
            val chu = try {
                it.body?.string().orEmpty()
            } catch (e: java.io.IOException) {
                throw LoiApi(LoiApi.Loai.KHONG_KET_NOI, "Mạng yếu, dữ liệu tải về bị đứt giữa chừng")
            }
            if (!it.isSuccessful) {
                val j = runCatching { JSONObject(chu) }.getOrNull()
                val loi = j?.optString("loi").orEmpty()
                when {
                    it.code == 401 && j?.optBoolean("het_phien") == true ->
                        throw LoiApi(LoiApi.Loai.HET_PHIEN, loi.ifEmpty { "Phiên đăng nhập đã hết, đăng nhập lại" })
                    it.code == 401 && loi.isNotEmpty() && j?.optBoolean("can_mat_khau") != true -> throw LoiApi(LoiApi.Loai.TAI_KHOAN, loi)
                    it.code == 401 -> throw LoiApi(LoiApi.Loai.CAN_MAT_KHAU, "Máy chủ cần mật khẩu")
                    it.code == 400 -> throw LoiApi(LoiApi.Loai.YEU_CAU_SAI, loi.ifEmpty { "Yêu cầu không hợp lệ" })
                    it.code in 402..499 && loi.isNotEmpty() ->
                        throw LoiApi(LoiApi.Loai.TAI_KHOAN, loi, j?.optInt("cho_giay")?.takeIf { g -> g > 0 })
                    else -> throw LoiApi(LoiApi.Loai.MAY_CHU, "Máy chủ đang lỗi, thử lại sau ít phút (mã ${it.code})")
                }
            }
            // Wifi công cộng hay chèn trang đăng nhập HTML với mã 200: không phải dữ liệu của mình.
            if (chu.trimStart().firstOrNull().let { c -> c != '{' && c != '[' })
                throw LoiApi(LoiApi.Loai.MAY_CHU, "Mạng đang chặn: thử mở trình duyệt đăng nhập wifi hoặc dùng 4G")
            chu
        }
    }

    // ── Tài khoản Basic / Pro (QĐ-068). Số điện thoại và mật khẩu chỉ đi trong thân POST, không nằm trên URL. ──

    suspend fun guiMa(sdt: String, mucDich: String): KetQuaGuiMa {
        val j = JSONObject(goi("/api/tai-khoan/gui-ma", JSONObject().put("sdt", sdt).put("muc_dich", mucDich)))
        return KetQuaGuiMa(j.optString("sdt_che"), j.optInt("han_giay", 300), j.optInt("gui_lai_sau", 60),
            j.optString("ma_demo").takeIf { it.isNotEmpty() && it != "null" })
    }

    private fun docPhien(chu: String): Pair<String, TaiKhoan> =
        JSONObject(chu).let { it.getString("token") to TaiKhoan.tuJson(it.getJSONObject("tai_khoan")) }

    suspend fun dangKy(sdt: String, ma: String, matKhau: String) =
        docPhien(goi("/api/tai-khoan/dang-ky", JSONObject().put("sdt", sdt).put("ma", ma).put("mat_khau", matKhau)))

    suspend fun datLaiMatKhau(sdt: String, ma: String, matKhau: String) =
        docPhien(goi("/api/tai-khoan/dat-lai-mk", JSONObject().put("sdt", sdt).put("ma", ma).put("mat_khau", matKhau)))

    suspend fun dangNhap(sdt: String, matKhau: String) =
        docPhien(goi("/api/tai-khoan/dang-nhap", JSONObject().put("sdt", sdt).put("mat_khau", matKhau)))

    suspend fun toi(phien: String): TaiKhoan = TaiKhoan.tuJson(JSONObject(goi("/api/tai-khoan/toi", phien = phien)))

    suspend fun dangXuat(phien: String) { goi("/api/tai-khoan/dang-xuat", JSONObject(), phien) }

    suspend fun kichHoat(phien: String, ma: String): TaiKhoan =
        TaiKhoan.tuJson(JSONObject(goi("/api/tai-khoan/kich-hoat", JSONObject().put("ma", ma), phien)))

    /** cheDo "trich" (ai cũng dùng, không gọi mô hình) hoặc "ai" (cần phien, trừ lượt khi AI trả lời được). */
    suspend fun hoiLuat(cau: String, cheDo: String, phien: String?): TraLoiLuat =
        TraLoiLuat.tuJson(JSONObject(goi("/api/hoi-luat", JSONObject().put("cau", cau).put("che_do", cheDo), phien)))

    suspend fun thongTin(): ThongTin {
        val j = JSONObject(goi("/api/thong-tin"))
        val kd = j.optJSONArray("khoang_du_bao")
        val v = j.optJSONArray("vung")?.takeIf { it.length() == 4 }
        return ThongTin(j.getString("moi_nhat"), kd?.let { it.getString(0) to it.getString(1) },
            v?.let { a -> DoubleArray(4) { a.getDouble(it) } })
    }

    suspend fun hinhDoan(): List<Doan> = withContext(Dispatchers.Default) {
        val j = JSONObject(goi("/api/hinh-doan"))
        val ra = ArrayList<Doan>(j.length())
        for (k in j.keys()) {
            val a = j.getJSONArray(k)
            val vi = DoubleArray(a.length()); val kinh = DoubleArray(a.length())
            for (i in 0 until a.length()) {
                val p = a.getJSONArray(i); vi[i] = p.getDouble(0); kinh[i] = p.getDouble(1)
            }
            if (a.length() >= 2) ra.add(Doan(k.toInt(), vi, kinh))
        }
        ra
    }

    private fun docLop(j: JSONObject, tam: Int): LopMuc {
        val d = j.getJSONArray("doan"); val r = j.getJSONArray("r")
        return LopMuc(j.getString("lan_chup"), tam, j.optString("khung_dich").ifEmpty { null },
            IntArray(d.length()) { d.getInt(it) }, IntArray(r.length()) { r.getInt(it) })
    }

    private fun maHoa(s: String) = java.net.URLEncoder.encode(s, "UTF-8")

    /** luc = null: lần chụp mới nhất; có giá trị: lần chụp gần thời điểm đó trong dữ liệu đã thu (chạy lại). */
    suspend fun tinhTrang(luc: String? = null): LopMuc =
        docLop(JSONObject(goi("/api/tinh-trang" + (luc?.let { "?luc=${maHoa(it)}" } ?: ""))), 0)

    suspend fun duBao(tam: Int): LopMuc = docLop(JSONObject(goi("/api/du-bao?tam=$tam")), tam)

    private fun docDanDuong(j: JSONObject): DanDuong {
        fun so(a: JSONArray) = DoubleArray(a.length()) { if (a.isNull(it)) 0.0 else a.getDouble(it) }
        val td = j.getJSONArray("toa_do"); val canh = j.getJSONArray("canh"); val r = j.getJSONArray("r_biet")
        val bu = j.getJSONArray("buoc")
        return DanDuong(
            luc = j.getString("luc"), lanChup = j.getString("lan_chup"),
            canh = IntArray(canh.length()) { canh.getInt(it) },
            vi = DoubleArray(td.length()) { td.getJSONArray(it).getDouble(0) },
            kinh = DoubleArray(td.length()) { td.getJSONArray(it).getDouble(1) },
            dai = so(j.getJSONArray("dai")),
            buoc = (0 until bu.length()).map { bu.getJSONObject(it).let { b -> Buoc(b.getString("kieu"), b.optString("ten"), b.getDouble("tai_m"), b.getString("chu")) } },
            duKien = so(j.getJSONArray("du_kien")),
            rBiet = IntArray(r.length()) { if (r.isNull(it)) 100 else r.getInt(it) },
            giay = so(j.getJSONArray("giay")),
            hetDuLieu = j.optBoolean("het_du_lieu"),
            canhBao = CanhBao.docDs(j.optJSONArray("canh_bao")),
        )
    }

    suspend fun danDuong(canh: List<Int>, luc: String?): DanDuong {
        val yc = JSONObject().put("canh", JSONArray(canh))
        if (luc != null) yc.put("luc", luc)
        return docDanDuong(JSONObject(goi("/api/dan-duong", yc)))
    }

    suspend fun tinhLai(vuaQua: Int, conLai: IntArray, den: Pair<Double, Double>, luc: String,
                        muaMm: Double = 0.0, trieuCuong: Boolean = false): KetQuaTinhLai {
        val yc = JSONObject().put("canh_vua_qua", vuaQua).put("canh_con_lai", JSONArray(conLai.toList()))
            .put("den", JSONArray(listOf(den.first, den.second))).put("luc", luc).put("mua_mm", muaMm).put("trieu_cuong", trieuCuong)
        val j = JSONObject(goi("/api/tinh-lai", yc))
        fun so(k: String) = j.optJSONArray(k)?.let { a -> DoubleArray(a.length()) { a.getDouble(it) } }
        return KetQuaTinhLai(
            hetDuLieu = j.optBoolean("het_du_lieu"), doi = j.optBoolean("doi"),
            lyDo = j.optString("ly_do").takeIf { it.isNotEmpty() && it != "null" },
            lanChup = j.optString("lan_chup").takeIf { it.isNotEmpty() },
            phutCu = j.optDouble("phut_cu").takeIf { !it.isNaN() }, phutMoi = j.optDouble("phut_moi").takeIf { !it.isNaN() },
            duKien = so("du_kien"),
            rBiet = j.optJSONArray("r_biet")?.let { a -> IntArray(a.length()) { if (a.isNull(it)) 100 else a.getInt(it) } },
            moi = j.optJSONObject("dan_duong")?.let { docDanDuong(it) },
            canhBao = j.optJSONArray("canh_bao")?.let { CanhBao.docDs(it) },
        )
    }

    /**
     * Tìm địa điểm / đường theo tên. gan: điểm tham chiếu để xếp chỗ gần lên trước và tính cach_m.
     * Gửi bằng POST: câu gõ và toạ độ không nằm trên URL (không vào nhật ký truy cập của API).
     */
    suspend fun timDiaDiem(q: String, gan: Pair<Double, Double>?, so: Int = 8): List<DiaDiem> {
        val yc = JSONObject().put("q", q).put("so", so)
        if (gan != null) yc.put("vi", gan.first).put("kinh", gan.second)
        val a = JSONObject(goi("/api/tim-dia-diem", yc)).getJSONArray("ket_qua")
        return (0 until a.length()).map { DiaDiem.tuJson(a.getJSONObject(it)) }
    }

    /** Tên chỗ gần một điểm: địa điểm trong 70 m, không thì đường gần nhất, không nữa thì "Điểm đã chọn". */
    suspend fun tenDiem(p: Pair<Double, Double>): DiaDiem {
        val j = JSONObject(goi("/api/ten-diem", JSONObject().put("vi", p.first).put("kinh", p.second)))
        return DiaDiem.tuJson(j.put("phu", j.optString("nhan")))
    }

    suspend fun thoiTiet(luc: String?): ThoiTiet {
        val j = JSONObject(goi("/api/thoi-tiet" + (luc?.let { "?luc=${maHoa(it)}" } ?: "")))
        return ThoiTiet(luc, j.getString("gio"), if (j.isNull("mua_mm")) null else j.getDouble("mua_mm"),
            j.optString("nguon").takeIf { it.isNotEmpty() && it != "null" })
    }

    suspend fun ngap(): List<DiemNgap> {
        val a = JSONArray(goi("/api/ngap"))
        return withContext(Dispatchers.Default) {
            (0 until a.length()).map { k ->
                val o = a.getJSONObject(k)
                val c = o.getJSONArray("canh")
                DiemNgap(o.getInt("stt"), o.getString("nguyen_nhan") == "mua", o.optString("duong"), o.optString("mo_ta"),
                    (0 until c.length()).map { i ->
                        val l = c.getJSONArray(i)
                        (0 until l.length()).map { m -> l.getJSONArray(m).let { p -> p.getDouble(0) to p.getDouble(1) } }
                    })
            }
        }
    }

    /** 3 phương án (/api/tuyen). km_ket có sẵn trong đó (QĐ-076); API cũ chưa có thì hỏi /api/dan-duong từng tuyến như trước. */
    suspend fun tuyen(di: Pair<Double, Double>, den: Pair<Double, Double>, luc: String? = null,
                      muaMm: Double = 0.0, trieuCuong: Boolean = false): KetQuaTuyen = coroutineScope {
        val yc = JSONObject().put("di", JSONArray(listOf(di.first, di.second)))
            .put("den", JSONArray(listOf(den.first, den.second))).put("mua_mm", muaMm).put("trieu_cuong", trieuCuong)
        if (luc != null) yc.put("luc", luc)
        val j = JSONObject(goi("/api/tuyen", yc))
        val pa = j.getJSONObject("phuong_an")
        val tho = listOf("toi_uu", "nhanh_nhat", "ngan_nhat").mapNotNull { ma ->
            if (pa.isNull(ma)) null else ma to pa.getJSONObject(ma)
        }
        val kmKet = tho.map { (_, x) ->
            async {
                if (x.has("km_ket")) return@async x.getDouble("km_ket")
                val canh = x.getJSONArray("canh")
                val dd = JSONObject(goi("/api/dan-duong", JSONObject().put("canh", canh).also { if (luc != null) it.put("luc", luc) }))
                val dai = dd.getJSONArray("dai"); val r = dd.getJSONArray("r")
                var s = 0.0
                for (i in 0 until dai.length()) if (!r.isNull(i) && r.getInt(i) < 40) s += dai.getDouble(i)
                s / 1000
            }
        }.awaitAll()
        val ra = LinkedHashMap<String, PhuongAn>()
        tho.forEachIndexed { k, (ma, x) ->
            val td = x.getJSONArray("toa_do"); val canh = x.getJSONArray("canh"); val ten = x.getJSONArray("ten_duong")
            ra[ma] = PhuongAn(
                ma = ma,
                viKinh = (0 until td.length()).map { td.getJSONArray(it).let { p -> p.getDouble(0) to p.getDouble(1) } },
                canh = (0 until canh.length()).map { canh.getInt(it) },
                daiM = x.getDouble("dai_m"), phut = x.getDouble("phut"),
                soCanhKet = x.optInt("so_canh_ket"), soReTraiLon = x.optInt("so_re_trai_lon"),
                tenDuong = (0 until ten.length()).map { ten.getString(it) },
                kmKet = kmKet[k],
                mNgap = x.optDouble("m_ngap", 0.0),
                canhBao = CanhBao.docDs(x.optJSONArray("canh_bao")),
            )
        }
        KetQuaTuyen(j.getString("lan_chup"), ra, j.optBoolean("qua_duong_dong"), j.optBoolean("tinh_du_bao"))
    }
}

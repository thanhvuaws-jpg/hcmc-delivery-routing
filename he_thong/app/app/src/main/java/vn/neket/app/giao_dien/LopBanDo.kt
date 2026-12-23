package vn.neket.app.giao_dien

import android.content.Context
import android.graphics.Color
import android.graphics.PointF
import android.os.SystemClock
import androidx.core.content.res.ResourcesCompat
import org.maplibre.android.camera.CameraPosition
import org.maplibre.android.camera.CameraUpdateFactory
import org.maplibre.android.geometry.LatLng
import org.maplibre.android.geometry.LatLngBounds
import org.maplibre.android.maps.MapLibreMap
import org.maplibre.android.maps.Style
import org.maplibre.android.style.expressions.Expression.color
import org.maplibre.android.style.expressions.Expression.eq
import org.maplibre.android.style.expressions.Expression.literal
import org.maplibre.android.style.expressions.Expression.get
import org.maplibre.android.style.expressions.Expression.interpolate
import org.maplibre.android.style.expressions.Expression.linear
import org.maplibre.android.style.expressions.Expression.step
import org.maplibre.android.style.expressions.Expression.stop
import org.maplibre.android.style.expressions.Expression.zoom
import org.maplibre.android.style.layers.CircleLayer
import org.maplibre.android.style.layers.FillExtrusionLayer
import org.maplibre.android.style.layers.LineLayer
import org.maplibre.android.style.layers.SymbolLayer
import org.maplibre.android.style.layers.PropertyFactory.circlePitchAlignment
import org.maplibre.android.style.layers.PropertyFactory.iconAllowOverlap
import org.maplibre.android.style.layers.PropertyFactory.iconIgnorePlacement
import org.maplibre.android.style.layers.PropertyFactory.iconImage
import org.maplibre.android.style.layers.PropertyFactory.iconPitchAlignment
import org.maplibre.android.style.layers.PropertyFactory.iconRotate
import org.maplibre.android.style.layers.PropertyFactory.iconRotationAlignment
import org.maplibre.android.style.layers.PropertyFactory.iconSize
import org.maplibre.android.style.layers.Property
import org.maplibre.android.style.layers.PropertyFactory.circleColor
import org.maplibre.android.style.layers.PropertyFactory.backgroundColor
import org.maplibre.android.style.layers.PropertyFactory.fillColor
import org.maplibre.android.style.layers.PropertyFactory.fillOutlineColor
import org.maplibre.android.style.layers.PropertyFactory.fillExtrusionBase
import org.maplibre.android.style.layers.PropertyFactory.fillExtrusionColor
import org.maplibre.android.style.layers.PropertyFactory.fillExtrusionHeight
import org.maplibre.android.style.layers.PropertyFactory.fillExtrusionOpacity
import org.maplibre.android.style.layers.PropertyFactory.visibility
import org.maplibre.android.style.layers.PropertyFactory.textColor
import org.maplibre.android.style.layers.PropertyFactory.textHaloColor
import org.maplibre.android.style.layers.PropertyFactory.circleRadius
import org.maplibre.android.style.layers.PropertyFactory.circleStrokeColor
import org.maplibre.android.style.layers.PropertyFactory.circleStrokeWidth
import org.maplibre.android.style.layers.PropertyFactory.lineCap
import org.maplibre.android.style.layers.PropertyFactory.lineDasharray
import org.maplibre.android.style.layers.PropertyFactory.lineColor
import org.maplibre.android.style.layers.PropertyFactory.lineJoin
import org.maplibre.android.style.layers.PropertyFactory.lineOpacity
import org.maplibre.android.style.layers.PropertyFactory.lineWidth
import org.maplibre.android.style.sources.GeoJsonSource
import vn.neket.app.du_lieu.CanhBao
import vn.neket.app.du_lieu.DiemNgap
import vn.neket.app.du_lieu.Doan
import vn.neket.app.du_lieu.LopMuc
import vn.neket.app.du_lieu.PhuongAn

/**
 * Các lớp vẽ chồng lên nền bản đồ: mức kẹt từng đoạn chính (tô theo thang kẹt), các tuyến, ghim điểm đi / đến.
 * Nền là ban_do_nen.json (OpenFreeMap). Chỉ gọi trên luồng giao diện, sau khi kiểu bản đồ nạp xong.
 */
class LopBanDo(private val map: MapLibreMap, private val style: Style, ctx: Context) {
    private val nguonKet = GeoJsonSource("ket", RONG)
    private val nguonTuyenKhac = GeoJsonSource("tuyen-khac", RONG)
    private val nguonTuyenChon = GeoJsonSource("tuyen-chon", RONG)
    private val nguonDiem = GeoJsonSource("diem", RONG)
    // Khai báo TRƯỚC init: Kotlin chạy khởi tạo thuộc tính và init theo thứ tự trong tệp.
    private val nguonDdQua = GeoJsonSource("dd-qua", RONG)
    private val nguonDdCon = GeoJsonSource("dd-con", RONG)
    private val nguonXe = GeoJsonSource("xe", RONG)
    private val nguonBan = GeoJsonSource("ban", RONG)            // vị trí thật của người dùng (màn 07)
    private val nguonNgap = GeoJsonSource("ngap", RONG)          // điểm dễ ngập (PC08): mưa nét liền, triều nét đứt
    // Sửa / đóng đường dọc tuyến (màn 12, QĐ-048): đoạn tô sọc đen trắng + ghim ở đầu đoạn. Đang dẫn thì lấy theo chuyến,
    // không thì theo phương án đang chọn ở màn chọn tuyến.
    private val nguonCb = GeoJsonSource("canh-bao", RONG)
    private val nguonCbGhim = GeoJsonSource("canh-bao-ghim", RONG)
    private var cbPhuongAn: Pair<String, String> = RONG to RONG
    private var dangDan = false
    private val lopKet: LineLayer
    // Khối nhà 3D (QĐ-077): chỉ bật khi dẫn đường, lúc camera nghiêng. Nằm DƯỚI mọi lớp đường nên không che tuyến.
    private val nha3d = FillExtrusionLayer("nha-3d", "omt").apply {
        sourceLayer = "building"; minZoom = 15f
        setProperties(fillExtrusionColor(NHA_SANG), fillExtrusionOpacity(0.72f), fillExtrusionHeight(get("render_height")),
            fillExtrusionBase(get("render_min_height")), visibility(Property.NONE))
    }

    init {
        style.addLayerBelow(nha3d, "ten-duong")
        style.addSource(nguonKet)
        style.addSource(nguonTuyenKhac)
        style.addSource(nguonTuyenChon)
        style.addSource(nguonDiem)
        val rongKet = interpolate(linear(), zoom(), stop(10, 1.2f), stop(13, 2.4f), stop(16, 5f), stop(18, 9f))
        lopKet = LineLayer("lop-ket", "ket").withProperties(
            lineColor(step(get("r"), color(Color.parseColor(Mau.HEX_DONG_DUONG)),
                stop(0, color(Color.parseColor(Mau.HEX_KET))),
                stop(40, color(Color.parseColor(Mau.HEX_DONG))),
                stop(75, color(Color.parseColor(Mau.HEX_THONG))))),
            lineWidth(rongKet), lineOpacity(0.9f),
            lineCap(Property.LINE_CAP_ROUND), lineJoin(Property.LINE_JOIN_ROUND))
        style.addLayerBelow(lopKet, "ten-duong")
        fun duong(id: String, nguon: String, mau: String, rong: Float) = LineLayer(id, nguon).withProperties(
            lineColor(mau), lineWidth(interpolate(linear(), zoom(), stop(11, rong * 0.6f), stop(15, rong), stop(18, rong * 2f))),
            lineCap(Property.LINE_CAP_ROUND), lineJoin(Property.LINE_JOIN_ROUND))
        style.addLayer(duong("tuyen-khac-vien", "tuyen-khac", Mau.HEX_TUYEN_KHAC_VIEN, 6.5f))
        style.addLayer(duong("tuyen-khac", "tuyen-khac", Mau.HEX_TUYEN_KHAC, 4.2f))
        style.addLayer(duong("tuyen-chon-vien", "tuyen-chon", Mau.HEX_NHAN_DAM, 8.5f))
        style.addLayer(duong("tuyen-chon", "tuyen-chon", Mau.HEX_NHAN, 5.8f))
        // Lớp ngập nằm dưới các tuyến, trên lớp kẹt: viền trắng + màu nước.
        style.addSource(nguonNgap)
        // Rộng hơn viền tuyến (8,5 ở z15): tuyến đi qua chỗ ngập thì vệt ngập lộ ra hai bên, không bị tuyến che (thử 27/11).
        val rongNgap = interpolate(linear(), zoom(), stop(11, 5f), stop(15, 13f), stop(18, 22f))
        style.addLayerBelow(LineLayer("ngap-vien", "ngap").withProperties(lineColor("#FFFFFF"),
            lineWidth(interpolate(linear(), zoom(), stop(11, 7f), stop(15, 16f), stop(18, 26f))),
            lineCap(Property.LINE_CAP_ROUND), lineJoin(Property.LINE_JOIN_ROUND)), "tuyen-khac-vien")
        style.addLayerBelow(LineLayer("ngap-mua", "ngap").withFilter(eq(get("mua"), literal(true))).withProperties(
            lineColor(Mau.HEX_NGAP), lineWidth(rongNgap), lineCap(Property.LINE_CAP_ROUND), lineJoin(Property.LINE_JOIN_ROUND)),
            "tuyen-khac-vien")
        style.addLayerBelow(LineLayer("ngap-trieu", "ngap").withFilter(eq(get("mua"), literal(false))).withProperties(
            lineColor(Mau.HEX_NGAP), lineWidth(rongNgap), lineDasharray(arrayOf(1.4f, 1.1f)), lineJoin(Property.LINE_JOIN_ROUND)),
            "tuyen-khac-vien")
        style.addLayer(CircleLayer("diem", "diem").withProperties(
            circleRadius(7f), circleStrokeWidth(3f), circleStrokeColor("#FFFFFF"),
            circleColor(step(get("loai"), color(Color.parseColor(Mau.HEX_MUC)),
                stop(1, color(Color.parseColor(Mau.HEX_KET)))))))
        // Ghim "Bạn" như Figma trang 01: chấm xanh viền trắng, quầng nhạt.
        style.addSource(nguonBan)
        style.addLayer(CircleLayer("ban-quang", "ban").withProperties(circleRadius(16f), circleColor(Mau.HEX_NHAN),
            org.maplibre.android.style.layers.PropertyFactory.circleOpacity(0.18f)))
        style.addLayer(CircleLayer("ban", "ban").withProperties(circleRadius(8f), circleColor(Mau.HEX_NHAN),
            circleStrokeWidth(3f), circleStrokeColor("#FFFFFF")))

        // Dẫn đường (màn 03): đã đi xám; phía trước tô theo điều hệ thống biết (rBiet); chấm xe ảo.
        style.addSource(nguonDdQua); style.addSource(nguonDdCon); style.addSource(nguonXe)
        val rongDd = interpolate(linear(), zoom(), stop(12, 3.5f), stop(16, 8f), stop(18, 14f))
        style.addLayerBelow(LineLayer("dd-qua", "dd-qua").withProperties(lineColor("#B9C0CC"), lineWidth(rongDd),
            lineCap(Property.LINE_CAP_ROUND), lineJoin(Property.LINE_JOIN_ROUND)), "diem")
        style.addLayerBelow(LineLayer("dd-con-vien", "dd-con").withProperties(lineColor("#FFFFFF"),
            lineWidth(interpolate(linear(), zoom(), stop(12, 6f), stop(16, 12f), stop(18, 19f))),
            lineCap(Property.LINE_CAP_ROUND), lineJoin(Property.LINE_JOIN_ROUND)), "diem")
        style.addLayerBelow(LineLayer("dd-con", "dd-con").withProperties(
            lineColor(step(get("r"), color(Color.parseColor(Mau.HEX_DONG_DUONG)),
                stop(0, color(Color.parseColor(Mau.HEX_KET))), stop(40, color(Color.parseColor(Mau.HEX_DONG))),
                stop(75, color(Color.parseColor(Mau.HEX_THONG))))),
            lineWidth(rongDd), lineCap(Property.LINE_CAP_ROUND), lineJoin(Property.LINE_JOIN_ROUND)), "diem")
        // Đoạn bị báo: nền đen than đè lên màu tuyến, sọc trắng đứt như rào chắn (không dùng vàng / đỏ: lẫn với đông / kẹt).
        style.addSource(nguonCb); style.addSource(nguonCbGhim)
        style.addLayerBelow(LineLayer("cb-nen", "canh-bao").withProperties(lineColor(Mau.HEX_DONG_DUONG),
            lineWidth(interpolate(linear(), zoom(), stop(12, 4.5f), stop(16, 9f), stop(18, 15f))),
            lineCap(Property.LINE_CAP_BUTT), lineJoin(Property.LINE_JOIN_ROUND)), "diem")
        style.addLayerBelow(LineLayer("cb-soc", "canh-bao").withProperties(lineColor("#FFFFFF"),
            lineWidth(interpolate(linear(), zoom(), stop(12, 1.4f), stop(16, 3f), stop(18, 5f))),
            lineDasharray(arrayOf(1.2f, 1.4f)), lineJoin(Property.LINE_JOIN_ROUND)), "diem")
        // Xe: quầng tròn nằm phẳng trên mặt đường + mũi tên xoay theo hướng đi (bản đồ nghiêng khi dẫn đường).
        style.addImage("mui-xe", ResourcesCompat.getDrawable(ctx.resources, vn.neket.app.R.drawable.ic_mui_xe, null)!!)
        style.addLayer(CircleLayer("xe-quang", "xe").withProperties(circleRadius(18f), circleColor(Mau.HEX_NHAN),
            circlePitchAlignment(Property.CIRCLE_PITCH_ALIGNMENT_MAP),
            org.maplibre.android.style.layers.PropertyFactory.circleOpacity(0.18f)))
        style.addLayer(SymbolLayer("xe", "xe").withProperties(iconImage("mui-xe"), iconRotate(get("huong")),
            iconRotationAlignment(Property.ICON_ROTATION_ALIGNMENT_MAP), iconPitchAlignment(Property.ICON_PITCH_ALIGNMENT_MAP),
            iconAllowOverlap(true), iconIgnorePlacement(true),
            iconSize(interpolate(linear(), zoom(), stop(13, 0.7f), stop(17, 1.0f)))))
        // Ghim đứng thẳng theo màn hình (bản đồ nghiêng vẫn đọc được), nằm dưới mũi tên xe.
        style.addImage("ghim-sua", ResourcesCompat.getDrawable(ctx.resources, vn.neket.app.R.drawable.ic_ghim_sua_duong, null)!!)
        style.addImage("ghim-dong", ResourcesCompat.getDrawable(ctx.resources, vn.neket.app.R.drawable.ic_ghim_dong_duong, null)!!)
        style.addLayerBelow(SymbolLayer("cb-ghim", "canh-bao-ghim").withProperties(iconImage(get("anh")),
            iconAllowOverlap(true), iconIgnorePlacement(true),
            iconSize(interpolate(linear(), zoom(), stop(12, 0.75f), stop(16, 1.0f)))), "xe-quang")
    }

    /** GeoJSON (đường, ghim) của các cảnh báo: diem(k) = toạ độ nút k của tuyến; bỏ đoạn đã qua hết daDiM. */
    private fun gomCanhBao(ds: List<CanhBao>, soNut: Int, diem: (Int) -> Pair<Double, Double>, daDiM: Double = -1.0,
                           i: Int = 0, viTri: Pair<Double, Double>? = null): Pair<String, String> {
        val duong = StringBuilder("{\"type\":\"FeatureCollection\",\"features\":[")
        val ghim = StringBuilder("{\"type\":\"FeatureCollection\",\"features\":[")
        var d1 = true; var g1 = true
        for (cb in ds) {
            if (cb.cachM + cb.daiM <= daDiM) continue
            val dangQua = viTri != null && cb.cachM <= daDiM
            val nut = ((if (dangQua) maxOf(cb.iDau, i) + 1 else cb.iDau)..minOf(cb.iCuoi + 1, soNut - 1)).map(diem)
            val ds2 = if (dangQua) listOf(viTri!!) + nut else nut
            if (ds2.size >= 2) {
                if (!d1) duong.append(','); d1 = false
                duong.append("{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"LineString\",\"coordinates\":[")
                    .append(ds2.joinToString(",") { "[${it.second},${it.first}]" }).append("]}}")
            }
            if (!dangQua) {
                val (v, k) = diem(cb.iDau)
                if (!g1) ghim.append(','); g1 = false
                ghim.append("{\"type\":\"Feature\",\"properties\":{\"anh\":\"").append(if (cb.laSuaDuong) "ghim-sua" else "ghim-dong")
                    .append("\"},\"geometry\":{\"type\":\"Point\",\"coordinates\":[$k,$v]}}")
            }
        }
        return duong.append("]}").toString() to ghim.append("]}").toString()
    }

    private fun hienCanhBao(g: Pair<String, String>) { nguonCb.setGeoJson(g.first); nguonCbGhim.setGeoJson(g.second) }

    /** Bật / tắt khối nhà 3D; tắt thì trở lại hình nhà phẳng của nền. */
    fun dat3d(bat: Boolean) {
        nha3d.setProperties(visibility(if (bat) Property.VISIBLE else Property.NONE))
        style.getLayer("nha")?.setProperties(visibility(if (bat) Property.NONE else Property.VISIBLE))
    }

    private var dem = doubleArrayOf(0.0, 0.0, 0.0, 0.0)              // khoảng bản đồ bị thẻ / khay che ở trang chủ (trái, trên, phải, dưới)
    private var dangBay: Triple<LatLng, Double, Long>? = null         // đích, mức phóng và lúc xuất phát của lần bay gần nhất

    /**
     * Camera trang chủ: tâm nhìn nằm giữa phần bản đồ còn hở (tren / duoi px bị che). Nút 3D: nghiêng và phóng tới mức thấy khối nhà
     * (nhà chỉ có từ mức 15); tắt thì nhìn thẳng lại. Gọi lại giữa lúc đang bay thì bay tiếp tới đúng đích cũ.
     */
    fun nhinTrangChu(tren: Int, duoi: Int, nghieng: Boolean) {
        val cp = map.cameraPosition
        dem = doubleArrayOf(0.0, tren.toDouble(), 0.0, duoi.toDouble())
        val d = dangBay?.takeIf { SystemClock.uptimeMillis() - it.third < MS_BAY }
        val muc = d?.second ?: cp.zoom
        val tilt = if (nghieng) NGHIENG else 0.0
        if (d == null && cp.tilt == tilt && cp.padding?.contentEquals(dem) == true) return
        map.animateCamera(CameraUpdateFactory.newCameraPosition(CameraPosition.Builder(cp).target(d?.first ?: cp.target).tilt(tilt)
            .zoom(if (nghieng) maxOf(muc, 16.0) else muc).padding(dem).build()), MS_BAY)
    }

    /** Bỏ khoảng đệm mà hình đang thấy không nhảy: lấy điểm đang ở giữa màn hình làm tâm mới. */
    private fun boDem() {
        val cp = map.cameraPosition
        if (cp.padding?.all { it == 0.0 } != false) return
        map.moveCamera(CameraUpdateFactory.newCameraPosition(CameraPosition.Builder(cp)
            .target(map.projection.fromScreenLocation(PointF(map.width / 2f, map.height / 2f))).padding(0.0, 0.0, 0.0, 0.0).build()))
    }

    fun datDanDuong(c: vn.neket.app.du_lieu.ViTriTrenTuyen?) {
        if (c == null) {
            nguonDdQua.setGeoJson(RONG); nguonDdCon.setGeoJson(RONG); nguonXe.setGeoJson(RONG)
            dangDan = false; hienCanhBao(cbPhuongAn); return
        }
        val dd = c.dd
        val (pv, pk) = c.viTri()
        dangDan = true
        hienCanhBao(gomCanhBao(dd.canhBao, dd.vi.size, { dd.vi[it] to dd.kinh[it] }, c.daDiM, c.i, pv to pk))
        val qua = StringBuilder("{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"LineString\",\"coordinates\":[")
        for (k in 0..minOf(c.i, dd.vi.size - 1)) qua.append('[').append(dd.kinh[k]).append(',').append(dd.vi[k]).append("],")
        qua.append('[').append(pk).append(',').append(pv).append("]]}}")
        nguonDdQua.setGeoJson(qua.toString())
        val con = StringBuilder("{\"type\":\"FeatureCollection\",\"features\":[")
        var dau = true
        for (k in c.i until c.soCanh) {
            val (av, ak) = if (k == c.i) pv to pk else dd.vi[k] to dd.kinh[k]
            if (!dau) con.append(',')
            dau = false
            con.append("{\"type\":\"Feature\",\"properties\":{\"r\":").append(dd.rBiet[k])
                .append("},\"geometry\":{\"type\":\"LineString\",\"coordinates\":[[").append(ak).append(',').append(av)
                .append("],[").append(dd.kinh[k + 1]).append(',').append(dd.vi[k + 1]).append("]]}}")
        }
        nguonDdCon.setGeoJson(con.append("]}").toString())
        nguonXe.setGeoJson("{\"type\":\"Feature\",\"properties\":{\"huong\":${c.huong()}},\"geometry\":{\"type\":\"Point\",\"coordinates\":[$pk,$pv]}}")
    }

    fun datNgap(ds: List<DiemNgap>) {
        val sb = StringBuilder("{\"type\":\"FeatureCollection\",\"features\":[")
        var dau = true
        for (d in ds) for (c in d.canh) {
            if (c.size < 2) continue
            if (!dau) sb.append(',')
            dau = false
            sb.append("{\"type\":\"Feature\",\"properties\":{\"mua\":").append(d.doMua).append(",\"stt\":").append(d.stt)
                .append("},\"geometry\":{\"type\":\"LineString\",\"coordinates\":[")
                .append(c.joinToString(",") { "[${it.second},${it.first}]" }).append("]}}")
        }
        nguonNgap.setGeoJson(sb.append("]}").toString())
    }

    /** Điểm ngập dưới chỗ bấm (trong ô vuông ±14 px), null nếu không có. */
    fun ngapTai(p: LatLng): Int? {
        val o = map.projection.toScreenLocation(p)
        val f = map.queryRenderedFeatures(android.graphics.RectF(o.x - 14, o.y - 14, o.x + 14, o.y + 14), "ngap-mua", "ngap-trieu")
        return f.firstOrNull()?.getNumberProperty("stt")?.toInt()
    }

    /**
     * Nền bản đồ sáng / tối (giao diện 0.3): đổi màu các lớp nền của ban_do_nen.json tại chỗ, không nạp lại kiểu (nạp lại
     * thì mất hết lớp vẽ chồng). Màu tối lấy theo bản xem trước (--bd-nen, --bd-duong, --bd-nuoc…).
     */
    fun datNenToi(toi: Boolean) {
        fun m(sang: String, t: String) = if (toi) t else sang
        style.getLayer("nen")?.setProperties(backgroundColor(m("#ECE8DF", "#0F1A2E")))
        style.getLayer("cong-vien")?.setProperties(fillColor(m("#E4E6D8", "#11302A")))
        style.getLayer("phu-xanh")?.setProperties(fillColor(m("#E4E6D8", "#11302A")))
        style.getLayer("nuoc")?.setProperties(fillColor(m("#CFDCE6", "#0F2E47")))
        style.getLayer("song-rach")?.setProperties(lineColor(m("#CFDCE6", "#0F2E47")))
        style.getLayer("nha")?.setProperties(fillColor(m("#E2DDD2", "#15223A")), fillOutlineColor(m("#D8D1C3", "#0A1222")))
        nha3d.setProperties(fillExtrusionColor(m(NHA_SANG, "#1C2C49")))
        style.getLayer("duong-nho-vien")?.setProperties(lineColor(m("#D8D1C3", "#0A1222")))
        style.getLayer("duong-nho")?.setProperties(lineColor(m("#FCFBF8", "#1A263E")))
        style.getLayer("duong-lon-vien")?.setProperties(lineColor(m("#D3CBBB", "#0A1222")))
        style.getLayer("duong-lon")?.setProperties(lineColor(m("#FFFFFF", "#22304C")))
        style.getLayer("ten-duong")?.setProperties(textColor(m("#5E584D", "#8E98AE")), textHaloColor(m("#FFFFFF", "#0F1A2E")))
        style.getLayer("ten-khu")?.setProperties(textColor(m("#8A8274", "#6F7A92")), textHaloColor(m("#ECE8DF", "#0F1A2E")))
        // Viền trắng quanh tuyến dẫn đường / đoạn ngập: trên nền tối đổi sang màu nền cho khỏi chói.
        style.getLayer("dd-con-vien")?.setProperties(lineColor(m("#FFFFFF", "#0F1A2E")))
        style.getLayer("ngap-vien")?.setProperties(lineColor(m("#FFFFFF", "#0F1A2E")))
    }

    fun datViTri(p: Pair<Double, Double>?) {
        nguonBan.setGeoJson(p?.let { "{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"Point\",\"coordinates\":[${it.second},${it.first}]}}" } ?: RONG)
    }

    fun bayToi(p: Pair<Double, Double>, muc: Double = 14.5) {
        val dich = LatLng(p.first, p.second)
        val z = if (map.cameraPosition.tilt > 0) maxOf(muc, 16.0) else muc
        dangBay = Triple(dich, z, SystemClock.uptimeMillis())
        map.animateCamera(CameraUpdateFactory.newCameraPosition(CameraPosition.Builder(map.cameraPosition).target(dich).zoom(z).padding(dem).build()), MS_BAY)
    }

    /**
     * Camera dẫn đường như các app chỉ đường: bản đồ xoay theo hướng đi (hướng đi luôn ở phía trên màn hình), nghiêng
     * NGHIENG độ nhìn từ phía sau xe; tren / duoi (px) đẩy xe xuống dưới thẻ lệnh rẽ để thấy nhiều đường phía trước.
     */
    fun theoXe(p: Pair<Double, Double>, huong: Double, coZoom: Boolean, ms: Int, tren: Int, duoi: Int) {
        // Lần đầu nhảy thẳng tới mức phóng to: hoạt ảnh zoom bị các lệnh bám xe kế tiếp (5 lần/giây) cắt ngang.
        val cp = CameraPosition.Builder().target(LatLng(p.first, p.second)).bearing(huong).tilt(NGHIENG)
            .zoom(if (coZoom) 17.0 else map.cameraPosition.zoom)
            .padding(0.0, tren.toDouble(), 0.0, duoi.toDouble()).build()
        if (coZoom) map.moveCamera(CameraUpdateFactory.newCameraPosition(cp))
        else map.animateCamera(CameraUpdateFactory.newCameraPosition(cp), ms)
    }

    /** Hết dẫn đường: trả bản đồ về hướng Bắc, không nghiêng, bỏ khoảng đệm của camera dẫn đường. */
    fun veThang() {
        boDem()
        val cp = map.cameraPosition
        if (cp.bearing == 0.0 && cp.tilt == 0.0) return
        map.moveCamera(CameraUpdateFactory.newCameraPosition(CameraPosition.Builder(cp).bearing(0.0).tilt(0.0)
            .padding(0.0, 0.0, 0.0, 0.0).build()))
    }

    fun nhinDanDuong(c: vn.neket.app.du_lieu.ViTriTrenTuyen, tren: Int, duoi: Int, ngang: Int) {
        val b = LatLngBounds.Builder()
        val (pv, pk) = c.viTri()
        b.include(LatLng(pv, pk))
        for (k in c.i + 1 until c.dd.vi.size) b.include(LatLng(c.dd.vi[k], c.dd.kinh[k]))
        if (c.dd.vi.size - c.i < 2) return
        veThang()
        map.easeCamera(CameraUpdateFactory.newLatLngBounds(b.build(), ngang, tren, ngang, duoi), 600)
    }

    /** Tô mức kẹt (bây giờ hoặc dự báo) lên các đoạn chính. doDam: 1 lúc xem kẹt, nhạt đi khi đang chọn tuyến. */
    fun datKet(doan: Map<Int, Doan>, lop: LopMuc?, doDam: Float = 0.9f) {
        lopKet.setProperties(lineOpacity(doDam))
        if (lop == null) { nguonKet.setGeoJson(RONG); return }
        val sb = StringBuilder(lop.doan.size * 220).append("{\"type\":\"FeatureCollection\",\"features\":[")
        var dau = true
        for (k in lop.doan.indices) {
            val d = doan[lop.doan[k]] ?: continue
            if (!dau) sb.append(',')
            dau = false
            sb.append("{\"type\":\"Feature\",\"properties\":{\"r\":").append(lop.r[k])
                .append("},\"geometry\":{\"type\":\"LineString\",\"coordinates\":[")
            for (i in d.vi.indices) {
                if (i > 0) sb.append(',')
                sb.append('[').append(d.kinh[i]).append(',').append(d.vi[i]).append(']')
            }
            sb.append("]}}")
        }
        nguonKet.setGeoJson(sb.append("]}").toString())
    }

    fun datTuyen(cac: Collection<PhuongAn>, chon: String?) {
        nguonTuyenKhac.setGeoJson(gom(cac.filter { it.ma != chon }))
        nguonTuyenChon.setGeoJson(gom(cac.filter { it.ma == chon }))
        val pa = cac.firstOrNull { it.ma == chon }
        cbPhuongAn = pa?.let { gomCanhBao(it.canhBao, it.viKinh.size, { k -> it.viKinh[k] }) } ?: (RONG to RONG)
        if (!dangDan) hienCanhBao(cbPhuongAn)
    }

    fun datDiem(di: Pair<Double, Double>?, den: Pair<Double, Double>?) {
        val f = listOfNotNull(di?.let { it to 0 }, den?.let { it to 1 }).joinToString(",") { (p, loai) ->
            "{\"type\":\"Feature\",\"properties\":{\"loai\":$loai},\"geometry\":{\"type\":\"Point\",\"coordinates\":[${p.second},${p.first}]}}"
        }
        nguonDiem.setGeoJson("{\"type\":\"FeatureCollection\",\"features\":[$f]}")
    }

    /** Đưa cả các tuyến vào khung nhìn, chừa chỗ cho thẻ trên và khay dưới (px). */
    fun nhinTuyen(cac: Collection<PhuongAn>, tren: Int, duoi: Int, ngang: Int) {
        val b = LatLngBounds.Builder()
        var co = 0
        cac.forEach { pa -> pa.viKinh.forEach { b.include(LatLng(it.first, it.second)); co++ } }
        if (co < 2) return
        veThang()
        map.easeCamera(CameraUpdateFactory.newLatLngBounds(b.build(), ngang, tren, ngang, duoi), 700)
    }

    private fun gom(cac: List<PhuongAn>): String = cac.joinToString(",",
        "{\"type\":\"FeatureCollection\",\"features\":[", "]}") { pa ->
        "{\"type\":\"Feature\",\"properties\":{},\"geometry\":{\"type\":\"LineString\",\"coordinates\":[" +
            pa.viKinh.joinToString(",") { "[${it.second},${it.first}]" } + "]}}"
    }

    companion object {
        const val NGHIENG = 50.0
        private const val MS_BAY = 700
        private const val NHA_SANG = "#DAD3C5"
        const val RONG = "{\"type\":\"FeatureCollection\",\"features\":[]}"
    }
}

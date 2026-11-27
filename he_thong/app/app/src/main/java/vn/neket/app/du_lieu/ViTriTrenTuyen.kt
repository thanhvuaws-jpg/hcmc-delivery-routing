package vn.neket.app.du_lieu

import kotlin.math.cos
import kotlin.math.hypot

/**
 * Vị trí xe ảo dọc một tuyến (chưa có GPS thật — "xe ảo chạy lại tốc độ thật" như web demo, QĐ-018).
 *  - Xe DI CHUYỂN theo `giay` (thời gian thật đã đo khi chạy lại dữ liệu); cạnh không có số thì theo `duKien`.
 *  - Mọi số HIỂN THỊ (còn bao lâu, kẹt phía trước, màu đường) chỉ lấy từ `duKien` / `rBiet` — điều hệ thống biết
 *    tại lúc đó, không dùng số đo tương lai.
 * Thuần Kotlin, không phụ thuộc Android (có unit test).
 */
class ViTriTrenTuyen(dd: DanDuong) {
    var dd: DanDuong = dd; private set
    var i = 0; private set              // đang đi trên cạnh thứ i
    var tCanh = 0.0; private set        // số giây đã đi trong cạnh i

    val soCanh get() = dd.canh.size
    val xong get() = i >= soCanh

    fun giayCanh(k: Int): Double = dd.giay[k].takeIf { it > 0.05 } ?: dd.duKien[k].coerceAtLeast(0.5)

    /** Tiến dt giây. Trả về số cạnh vừa đi hết (> 0 nghĩa là xe đang ở mép đầu cạnh i). */
    fun tien(dt: Double): Int {
        var con = dt
        var qua = 0
        while (con > 1e-9 && !xong) {
            val het = giayCanh(i) - tCanh
            if (con >= het) { con -= het; i++; tCanh = 0.0; qua++ } else { tCanh += con; con = 0.0 }
        }
        return qua
    }

    val phan: Double get() = if (xong) 1.0 else (tCanh / giayCanh(i)).coerceIn(0.0, 1.0)
    val daDiM: Double get() = if (xong) dd.tongM else dd.tichLuyM[i] + phan * dd.dai[i]
    val conLaiM: Double get() = dd.tongM - daDiM

    fun viTri(): Pair<Double, Double> {
        if (xong) return dd.vi.last() to dd.kinh.last()
        val f = phan
        return (dd.vi[i] + (dd.vi[i + 1] - dd.vi[i]) * f) to (dd.kinh[i] + (dd.kinh[i + 1] - dd.kinh[i]) * f)
    }

    /** Giây còn lại theo điều hệ thống biết (duKien). */
    fun conLaiGiay(): Double {
        if (xong) return 0.0
        var s = (1 - phan) * dd.duKien[i]
        for (k in i + 1 until soCanh) s += dd.duKien[k]
        return s
    }

    /** Hai lệnh kế tiếp (lệnh, còn bao nhiêu mét). */
    fun buocToi(): List<Pair<Buoc, Double>> {
        val m = daDiM
        return dd.buoc.filter { it.taiM > m + 1.0 }.take(2).map { it to (it.taiM - m) }
    }

    /** Đoạn kẹt (rBiet < 40) liền nhau đầu tiên phía trước, dài ≥ toiThieuM: (cách bao xa, dài bao nhiêu), mét. */
    fun ketPhiaTruoc(toiThieuM: Double = 60.0): Pair<Double, Double>? {
        if (xong) return null
        val m0 = daDiM
        var dau = -1.0
        var dai = 0.0
        for (k in i until soCanh) {
            val bd = maxOf(dd.tichLuyM[k], m0)
            val l = dd.tichLuyM[k + 1] - bd
            if (l <= 0) continue
            if (dd.rBiet[k] < 40) {
                if (dau < 0) dau = bd - m0
                dai += l
            } else if (dau >= 0) {
                if (dai >= toiThieuM) return dau to dai
                dau = -1.0; dai = 0.0
            }
        }
        return if (dau >= 0 && dai >= toiThieuM) dau to dai else null
    }

    /** Dải tình trạng phía trước: các khúc (rBiet đại diện, mét), gộp khúc liền nhau cùng mức. */
    fun daiTinhTrang(): List<Pair<Int, Double>> {
        if (xong) return emptyList()
        val ra = ArrayList<Pair<Int, Double>>()
        val m0 = daDiM
        for (k in i until soCanh) {
            val l = dd.tichLuyM[k + 1] - maxOf(dd.tichLuyM[k], m0)
            if (l <= 0) continue
            val r = dd.rBiet[k]
            val cungMuc = ra.isNotEmpty() && muc(ra.last().first) == muc(r)
            if (cungMuc) ra[ra.size - 1] = ra.last().first to ra.last().second + l else ra.add(r to l)
        }
        return ra
    }

    /** Lần chụp mới: cập nhật điều biết về phần còn lại (mảng dài = soCanh − i, theo /api/tinh-lai). */
    fun capNhatBiet(duKien: DoubleArray?, rBiet: IntArray?) {
        if (duKien != null && duKien.size == soCanh - i) duKien.copyInto(dd.duKien, i)
        if (rBiet != null && rBiet.size == soCanh - i) rBiet.copyInto(dd.rBiet, i)
    }

    /** Đổi sang tuyến mới — tuyến mới bắt đầu đúng ở mép đầu cạnh i (nơi xe đang đứng). */
    fun doiTuyen(moi: DanDuong) {
        dd = moi; i = 0; tCanh = 0.0
    }

    /**
     * GPS thật (màn 09): bắt điểm (vĩ, kinh) vào tuyến. Tìm từ LUI_M mét phía sau tới cuaSoM mét phía trước chỗ đang đứng,
     * lấy điểm gần nhất trên tuyến; GPS nhảy lùi quá LUI_M thì giữ chỗ cũ. Còn dưới DEN_NOI_M mét là tới nơi.
     * Trả khoảng cách (m) từ điểm GPS tới tuyến — lớn hơn ngưỡng lệch thì nơi gọi tìm đường mới.
     */
    fun batVaoTuyen(vi: Double, kinh: Double, cuaSoM: Double = 600.0): Double {
        if (xong || soCanh == 0) return 0.0
        val m0 = daDiM
        val ky = 110574.0
        val kx = 111320.0 * cos(Math.toRadians(vi))
        val px = kinh * kx; val py = vi * ky
        var k = i
        while (k > 0 && dd.tichLuyM[k] > m0 - LUI_M) k--
        var tot = Double.MAX_VALUE; var kTot = i; var fTot = 0.0
        while (k < soCanh && dd.tichLuyM[k] <= m0 + cuaSoM) {
            val ax = dd.kinh[k] * kx; val ay = dd.vi[k] * ky
            val dx = dd.kinh[k + 1] * kx - ax; val dy = dd.vi[k + 1] * ky - ay
            val l2 = dx * dx + dy * dy
            val f = if (l2 < 1e-9) 0.0 else (((px - ax) * dx + (py - ay) * dy) / l2).coerceIn(0.0, 1.0)
            val d = hypot(px - ax - f * dx, py - ay - f * dy)
            if (d < tot - 0.01) { tot = d; kTot = k; fTot = f }
            k++
        }
        if (dd.tichLuyM[kTot] + fTot * dd.dai[kTot] >= m0 - LUI_M) { i = kTot; tCanh = fTot * giayCanh(kTot) }
        if (conLaiM < DEN_NOI_M) { i = soCanh; tCanh = 0.0 }
        return tot
    }

    /**
     * Hướng đi (độ, 0 = Bắc, theo chiều kim đồng hồ) để xoay bản đồ và mũi tên xe: từ chỗ đứng tới điểm nhinTruocM mét phía
     * trước trên tuyến — nhìn trước một đoạn để không giật theo từng cạnh ngắn của OSM.
     */
    fun huong(nhinTruocM: Double = 25.0): Double {
        if (soCanh == 0) return 0.0
        val (v0, k0) = viTri()
        val dich = minOf(daDiM + nhinTruocM, dd.tongM)
        var k = i.coerceAtMost(soCanh - 1)
        while (k < soCanh - 1 && dd.tichLuyM[k + 1] < dich) k++
        val f = ((dich - dd.tichLuyM[k]) / dd.dai[k].coerceAtLeast(1e-6)).coerceIn(0.0, 1.0)
        val v1 = dd.vi[k] + (dd.vi[k + 1] - dd.vi[k]) * f
        val k1 = dd.kinh[k] + (dd.kinh[k + 1] - dd.kinh[k]) * f
        if (khoangCachM(v0, k0, v1, k1) < 1.0) {               // đã tới cuối: theo hướng cạnh cuối
            val a = soCanh - 1
            return phuongVi(dd.vi[a], dd.kinh[a], dd.vi[a + 1], dd.kinh[a + 1])
        }
        return phuongVi(v0, k0, v1, k1)
    }

    companion object {
        const val LUI_M = 30.0
        const val DEN_NOI_M = 20.0
        fun muc(r: Int) = when { r < 0 -> 3; r < 40 -> 0; r < 75 -> 1; else -> 2 }
    }
}

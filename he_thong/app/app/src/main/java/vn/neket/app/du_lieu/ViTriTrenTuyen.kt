package vn.neket.app.du_lieu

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

    companion object {
        fun muc(r: Int) = when { r < 0 -> 3; r < 40 -> 0; r < 75 -> 1; else -> 2 }
    }
}

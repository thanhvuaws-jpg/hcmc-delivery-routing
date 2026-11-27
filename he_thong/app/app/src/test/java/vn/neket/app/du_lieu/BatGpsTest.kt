package vn.neket.app.du_lieu

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test

/** Bắt vị trí GPS thật vào tuyến (màn 09). Tuyến 4 cạnh × 100 m đi thẳng lên Bắc ở TP.HCM — tọa độ thật, không phải độ giả. */
class BatGpsTest {
    private val vi0 = 10.7700
    private val kinh0 = 106.7000
    private val dVi = 100.0 / 110574          // 100 m theo Bắc
    private val dKinh = 1.0 / (111320 * Math.cos(Math.toRadians(vi0)))   // 1 m theo Đông

    private fun tuyen() = DanDuong(
        luc = "2026-11-27 16:10:00", lanChup = "2026-11-27 16:10:00", canh = intArrayOf(1, 2, 3, 4),
        vi = DoubleArray(5) { vi0 + it * dVi }, kinh = DoubleArray(5) { kinh0 },
        dai = doubleArrayOf(100.0, 100.0, 100.0, 100.0),
        buoc = listOf(Buoc("xuat_phat", "A", 0.0, "Đi"), Buoc("den_noi", "", 400.0, "Đến nơi")),
        duKien = doubleArrayOf(12.0, 12.0, 12.0, 12.0), rBiet = intArrayOf(80, 80, 80, 80),
        giay = doubleArrayOf(10.0, 10.0, 10.0, 10.0), hetDuLieu = false,
    )

    @Test fun bat_dung_cho_va_tra_khoang_cach_toi_tuyen() {
        val v = ViTriTrenTuyen(tuyen())
        val d = v.batVaoTuyen(vi0 + 1.5 * dVi, kinh0 + 10 * dKinh)    // ở 150 m, lệch Đông 10 m
        assertEquals(10.0, d, 0.5)
        assertEquals(1, v.i)
        assertEquals(150.0, v.daDiM, 1.0)
    }

    @Test fun di_lech_xa_thi_khoang_cach_lon_hon_nguong() {
        val v = ViTriTrenTuyen(tuyen())
        v.batVaoTuyen(vi0 + 1.5 * dVi, kinh0)
        val d = v.batVaoTuyen(vi0 + 1.6 * dVi, kinh0 + 80 * dKinh)     // rẽ nhầm sang Đông 80 m
        assertEquals(80.0, d, 1.0)
        assertTrue(d > 40)
    }

    @Test fun gps_nhay_lui_khong_lui_qua_nguong() {
        val v = ViTriTrenTuyen(tuyen())
        v.batVaoTuyen(vi0 + 2.5 * dVi, kinh0)                          // 250 m
        v.batVaoTuyen(vi0 + 1.5 * dVi, kinh0)                          // GPS nhảy lùi 100 m
        assertTrue(v.daDiM >= 250.0 - ViTriTrenTuyen.LUI_M - 0.5)
    }

    @Test fun sat_dich_thi_den_noi() {
        val v = ViTriTrenTuyen(tuyen())
        v.batVaoTuyen(vi0 + 3.5 * dVi, kinh0)
        v.batVaoTuyen(vi0 + 3.9 * dVi, kinh0)                          // còn 10 m
        assertTrue(v.xong)
        assertEquals(400.0, v.daDiM, 1e-9)
    }

    @Test fun huong_di_theo_tuyen() {
        val v = ViTriTrenTuyen(tuyen())
        assertEquals(0.0, v.huong(), 0.5)                                // tuyến đi thẳng lên Bắc
        assertEquals(90.0, phuongVi(vi0, kinh0, vi0, kinh0 + 50 * dKinh), 0.5)   // sang Đông
        assertEquals(225.0, phuongVi(vi0, kinh0, vi0 - 50 / 110574.0, kinh0 - 50 * dKinh), 0.5)   // Tây Nam
    }
}

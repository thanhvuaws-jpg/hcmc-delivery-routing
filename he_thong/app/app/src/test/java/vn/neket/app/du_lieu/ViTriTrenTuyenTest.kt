package vn.neket.app.du_lieu

import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

class ViTriTrenTuyenTest {
    // 4 cạnh dài 100 m; thời gian thật 10 s / cạnh (cạnh 2 không có số → theo dự kiến 20 s); cạnh 1–2 đang kẹt.
    private fun tuyen() = DanDuong(
        luc = "2026-11-25 17:45:00", lanChup = "2026-11-25 17:45:00", canh = intArrayOf(10, 11, 12, 13),
        vi = doubleArrayOf(0.0, 1.0, 2.0, 3.0, 4.0), kinh = doubleArrayOf(0.0, 0.0, 0.0, 0.0, 0.0),
        dai = doubleArrayOf(100.0, 100.0, 100.0, 100.0),
        buoc = listOf(Buoc("xuat_phat", "A", 0.0, "Đi"), Buoc("re_phai", "B", 150.0, "Rẽ phải vào B"),
            Buoc("re_trai", "C", 310.0, "Rẽ trái vào C"), Buoc("den_noi", "", 400.0, "Đến nơi")),
        duKien = doubleArrayOf(12.0, 30.0, 20.0, 12.0), rBiet = intArrayOf(80, 30, 35, 60),
        giay = doubleArrayOf(10.0, 10.0, 0.0, 10.0), hetDuLieu = false,
    )

    @Test fun tien_qua_mep_canh_va_dung_giay_that() {
        val v = ViTriTrenTuyen(tuyen())
        assertEquals(0, v.tien(5.0))
        assertEquals(50.0, v.daDiM, 1e-9)
        assertEquals(1, v.tien(5.0))                   // hết cạnh 0 sau đúng 10 s thật
        assertEquals(1, v.i)
        v.tien(10.0 + 10.0)                            // cạnh 1 (10 s) + nửa cạnh 2 (thiếu số → 20 s dự kiến)
        assertEquals(2, v.i)
        assertEquals(250.0, v.daDiM, 1e-9)
    }

    @Test fun con_lai_theo_du_kien_khong_theo_giay_that() {
        val v = ViTriTrenTuyen(tuyen())
        v.tien(5.0)                                    // nửa cạnh 0
        assertEquals(0.5 * 12 + 30 + 20 + 12, v.conLaiGiay(), 1e-9)
    }

    @Test fun buoc_toi_va_khoang_cach() {
        val v = ViTriTrenTuyen(tuyen())
        v.tien(10.0)                                   // ở 100 m
        val b = v.buocToi()
        assertEquals("Rẽ phải vào B", b[0].first.chu)
        assertEquals(50.0, b[0].second, 1e-9)
        assertEquals(210.0, b[1].second, 1e-9)
    }

    @Test fun ket_phia_truoc_gop_canh_lien_nhau() {
        val v = ViTriTrenTuyen(tuyen())
        v.tien(5.0)                                    // ở 50 m; kẹt từ 100 m tới 300 m
        val k = v.ketPhiaTruoc()!!
        assertEquals(50.0, k.first, 1e-9)
        assertEquals(200.0, k.second, 1e-9)
        v.tien(100.0)
        assertNull(v.ketPhiaTruoc())                   // đã qua hết đoạn kẹt
    }

    @Test fun dai_tinh_trang_gop_cung_muc() {
        val d = ViTriTrenTuyen(tuyen()).daiTinhTrang()
        assertEquals(listOf(0 to 100.0, 0 to 200.0, 0 to 100.0).size, d.size)
        assertEquals(200.0, d[1].second, 1e-9)       // cạnh 1–2 cùng mức kẹt gộp thành một khúc
    }

    @Test fun cap_nhat_biet_va_doi_tuyen() {
        val v = ViTriTrenTuyen(tuyen())
        v.tien(10.0)                                   // đầu cạnh 1, còn 3 cạnh
        v.capNhatBiet(doubleArrayOf(5.0, 5.0, 5.0), intArrayOf(90, 90, 90))
        assertEquals(15.0, v.conLaiGiay(), 1e-9)
        assertNull(v.ketPhiaTruoc())
        v.doiTuyen(tuyen())
        assertEquals(0, v.i)
        assertTrue(!v.xong)
        v.tien(1000.0)
        assertTrue(v.xong)
        assertEquals(400.0, v.daDiM, 1e-9)
    }
}

package vn.neket.app.du_lieu

import org.junit.Assert.assertEquals
import org.junit.Test

/** Lịch sử chuyến (màn 10): ghi / đọc lại đúng, tệp hỏng thì ra danh sách rỗng chứ không văng. */
class LichSuTest {
    private val a = ChuyenDaDi("2026-11-27 18:11", true, "Chợ Bến Thành", "Trường ĐH Bách khoa", 10.773424 to 106.659661,
        5.8, 5.7, 23.5, 1, 0, true)
    private val b = ChuyenDaDi("2026-11-25 17:45", false, "Chợ Bến Thành", "Lý Thường Kiệt", 10.7726 to 106.658,
        6.2, 23.9, 23.8, 0, 0, true)

    @Test fun ghi_roi_doc_lai_y_nguyen() {
        assertEquals(listOf(a, b), ChuyenDaDi.docDanhSach(ChuyenDaDi.ghiDanhSach(listOf(a, b))))
    }

    @Test fun tep_hong_thi_rong() {
        assertEquals(emptyList<ChuyenDaDi>(), ChuyenDaDi.docDanhSach("{khong phai json"))
        assertEquals(emptyList<ChuyenDaDi>(), ChuyenDaDi.docDanhSach(null))
    }

    @Test fun tom_tat() {
        val t = tomTat(listOf(a, b))
        assertEquals(2, t.soChuyen)
        assertEquals(12.0, t.km, 1e-9)
        assertEquals(1, t.timLai)
        assertEquals("2026-11-27", a.ngay)
    }
}

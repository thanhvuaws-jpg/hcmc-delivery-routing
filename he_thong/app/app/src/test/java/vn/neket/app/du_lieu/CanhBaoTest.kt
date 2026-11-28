package vn.neket.app.du_lieu

import org.json.JSONArray
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertTrue
import org.junit.Test

/** Cảnh báo sửa / đóng đường (màn 12, QĐ-048): đọc JSON của API, chữ trên thẻ, chọn cái đang hiện, cập nhật theo lần chụp. */
class CanhBaoTest {
    // Như API trả cho chuyến z80 lúc 17:45 25/11 (Cộng Hòa) và z273 lúc 07:45 (Ngô Thị Thu Minh).
    private val json = """[
      {"loai":"sua_duong","i_dau":2,"i_cuoi":3,"canh_dau":5,"canh_cuoi":6,"cach_m":150,"dai_m":100,"ten":"Cộng Hòa",
       "so_do":{"co_so_do":true,"r":51,"phan_dong":0},"mo_ta":"Roadworks","tu":"Đường Ngô Bệ","den":"Đường Lê Văn Huân",
       "tu_luc":"2026-11-25 15:55:00"},
      {"loai":"dong_duong","i_dau":5,"i_cuoi":5,"canh_dau":8,"canh_cuoi":8,"cach_m":330,"dai_m":200,"ten":null,
       "so_do":{"co_so_do":false,"r":null,"phan_dong":0},"mo_ta":"Closed","tu":"Đường Phạm Văn Hai","den":null,
       "tu_luc":"2026-11-23 20:20:00"}]"""

    @Test fun doc_json_cua_api() {
        val ds = CanhBao.docDs(JSONArray(json))
        assertEquals(2, ds.size)
        val a = ds[0]
        assertEquals("sua_duong", a.loai); assertTrue(a.laSuaDuong)
        assertEquals(2, a.iDau); assertEquals(3, a.iCuoi); assertEquals(150.0, a.cachM, 0.0); assertEquals(100.0, a.daiM, 0.0)
        assertTrue(a.coSoDo); assertEquals(51, a.r); assertEquals("Đường Ngô Bệ", a.tu)
        val b = ds[1]
        assertNull(b.ten); assertNull(b.r); assertFalse(b.coSoDo); assertNull(b.den)
        assertEquals(emptyList<CanhBao>(), CanhBao.docDs(null))
    }

    @Test fun chu_doi_theo_so_do() {
        val (a, b) = CanhBao.docDs(JSONArray(json))
        val na = noiDung(a, "2026-11-25 17:50:00", "2026-11-25 17:45:00")
        assertTrue(na.suaDuong)
        assertEquals("Sửa đường", na.tieuDe)
        assertEquals("Cộng Hòa · đoạn Ngô Bệ → Lê Văn Huân", na.duong)
        assertEquals("TomTom báo từ 15:55 · lần chụp 17:45 xe vẫn qua được, chậm (51% tốc độ thường).", na.giaiThich)
        val nb = noiDung(b, "2026-11-25 07:45:00", "2026-11-25 07:45:00")
        assertEquals("Có thể đang đóng đường", nb.tieuDe)
        assertEquals("Đường không tên", nb.duong)                              // thiếu "den" thì không ghi đoạn
        assertTrue(nb.giaiThich.startsWith("TomTom báo đóng từ 23/11 20:20."))   // khác ngày: ghi cả ngày
        // báo đóng nhưng số đo vẫn thấy xe chạy -> không nói "đóng" chắc chắn
        val c = b.copy(coSoDo = true, r = 40)
        assertEquals("Báo đóng đường", noiDung(c, "2026-11-25 07:45:00", "2026-11-25 07:45:00").tieuDe)
        assertTrue(noiDung(c, "2026-11-25 07:45:00", "2026-11-25 07:45:00").giaiThich.contains("có thể chỉ đóng một phần"))
    }

    @Test fun chon_canh_bao_dang_hien() {
        val ds = CanhBao.docDs(JSONArray(json))
        assertNull(canhBaoHien(ds, 0.0, hienTuM = 100.0))                  // đầu đoạn còn 150 m > 100 m: chưa hiện
        canhBaoHien(ds, 0.0)!!.let { assertEquals("sua_duong", it.cb.loai); assertEquals(150.0, it.conM, 1e-9); assertFalse(it.dangQua) }
        canhBaoHien(ds, 200.0)!!.let { assertTrue(it.dangQua); assertEquals(50.0, it.conM, 1e-9) }   // đang qua: còn tới cuối đoạn
        canhBaoHien(ds, 260.0)!!.let { assertEquals("dong_duong", it.cb.loai); assertEquals(70.0, it.conM, 1e-9) }
        assertNull(canhBaoHien(ds, 600.0))                                    // qua hết cả hai
    }

    @Test fun lan_chup_moi_thay_phan_con_lai() {
        // 8 cạnh dài 50 m; đang có 2 cảnh báo (cạnh 2–3 và 5); lần chụp mới hỏi từ cạnh 4: cảnh báo cạnh 5 hết, có cái mới ở cạnh 4+1
        val dd = DanDuong(luc = "2026-11-25 17:45:00", lanChup = "2026-11-25 17:45:00", canh = IntArray(8) { it },
            vi = DoubleArray(9) { it.toDouble() }, kinh = DoubleArray(9), dai = DoubleArray(8) { 50.0 }, buoc = emptyList(),
            duKien = DoubleArray(8) { 5.0 }, rBiet = IntArray(8) { 80 }, giay = DoubleArray(8) { 5.0 }, hetDuLieu = false,
            canhBao = CanhBao.docDs(JSONArray(json)))
        val moi = CanhBao("dong_mot_phan", 1, 1, 50.0, 50.0, "Nguyễn Thị Minh Khai", true, 47, 100)
        dd.capNhatCanhBao(4, listOf(moi), "2026-11-25 17:50:00")
        assertEquals(listOf("sua_duong", "dong_mot_phan"), dd.canhBao.map { it.loai })
        val x = dd.canhBao[1]
        assertEquals(5, x.iDau); assertEquals(250.0, x.cachM, 1e-9)            // 4 cạnh × 50 m + 50 m
        assertEquals("2026-11-25 17:50:00", dd.chupCanhBao)
    }
}

package vn.neket.app.du_lieu

import org.junit.Assert.assertEquals
import org.junit.Test

class DongLuatTest {
    private val khoan7 = listOf(
        "Điều 7. Xử phạt, trừ điểm giấy phép lái của người điều khiển xe mô tô, xe gắn máy",
        "7. Phạt tiền từ 4.000.000 đồng đến 6.000.000 đồng đối với người điều khiển xe thực hiện một trong các hành vi vi phạm sau đây:",
        "a) Đi ngược chiều của đường một chiều, đi ngược chiều trên đường có biển “Cấm đi ngược chiều”;",
        "b) Điều khiển xe đi vào đường cao tốc;",
        "c) Không chấp hành hiệu lệnh của đèn tín hiệu giao thông;",
    )

    @Test fun coDau() = assertEquals(listOf(4), DongLuat.lienQuan(khoan7, "Vượt đèn đỏ bị phạt bao nhiêu?"))

    @Test fun khongDauRaCungDong() {
        assertEquals(listOf(4), DongLuat.lienQuan(khoan7, "vuot den do bi phat bao nhieu"))
        assertEquals(DongLuat.lienQuan(khoan7, "đi ngược chiều"), DongLuat.lienQuan(khoan7, "di nguoc chieu"))
    }

    @Test fun khongCoChuNaoChungThiKhongTo() = assertEquals(emptyList<Int>(), DongLuat.lienQuan(khoan7, "nồng độ cồn"))

    @Test fun boDauTiengViet() = assertEquals("Duong Dien Bien Phu", DongLuat.khongDau("Đường Điện Biên Phủ"))
}

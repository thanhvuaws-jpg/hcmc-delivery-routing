package vn.neket.app.du_lieu

import org.junit.Assert.assertEquals
import org.junit.Test

class KhoangCachTest {
    @Test fun gan_thi_cong_thuc_phang_lech_duoi_nua_phan_tram() {
        // Chợ Bến Thành -> gần Dinh Độc Lập (~630 m): phẳng dùng được trong thành phố
        val a = khoangCachM(10.7721, 106.6983, 10.7770, 106.6953)
        val b = khoangCachCauM(10.7721, 106.6983, 10.7770, 106.6953)
        assertEquals(b, a, b * 0.005)
    }

    @Test fun xa_thi_dung_mat_cau() {
        // Mountain View (vị trí mặc định máy ảo) -> Chợ Bến Thành. Kiểm độc lập 27/11 bằng Python:
        // vectơ 3D trên cầu 12.632,8 km; Vincenty trên WGS84 12.648,1 km. Công thức phẳng từng báo 23.435 km.
        val km = khoangCachCauM(37.422, -122.084, 10.7721, 106.6983) / 1000
        assertEquals(12_648.1, km, 30.0)
    }
}

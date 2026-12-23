package vn.neket.app.du_lieu

import java.net.InetAddress
import java.net.ServerSocket
import kotlin.concurrent.thread
import kotlinx.coroutines.runBlocking
import org.junit.Assert.assertEquals
import org.junit.Assert.fail
import org.junit.Test

/** Mạng xấu ngoài đường phải thành LoiApi để màn hình báo câu dễ hiểu, không để app văng (lỗi 23/12: đứt giữa lúc nhận dữ liệu). */
class MangYeuTest {
    /** Máy chủ giả trả nguyên văn [traLoi] cho mỗi kết nối rồi đóng. */
    private fun goi(traLoi: String): LoiApi.Loai {
        ServerSocket(0, 5, InetAddress.getByName("127.0.0.1")).use { sv ->
            thread(isDaemon = true) {
                runCatching {
                    while (true) sv.accept().use { s ->
                        val doc = s.getInputStream().bufferedReader()
                        while (!doc.readLine().isNullOrEmpty()) Unit
                        s.getOutputStream().apply { write(traLoi.toByteArray()); flush() }
                    }
                }
            }
            try {
                runBlocking { ApiNeKet("http://127.0.0.1:${sv.localPort}", "").thongTin() }
            } catch (e: LoiApi) {
                return e.loai
            }
        }
        fail("phải báo LoiApi")
        throw AssertionError()
    }

    @Test fun dutGiuaLucNhan() =
        assertEquals(LoiApi.Loai.KHONG_KET_NOI, goi("HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: 5000\r\n\r\n{\"moi_nhat\":"))

    @Test fun wifiChenTrangDangNhap() =
        assertEquals(LoiApi.Loai.MAY_CHU, goi("HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: 13\r\n\r\n<html></html>"))
}

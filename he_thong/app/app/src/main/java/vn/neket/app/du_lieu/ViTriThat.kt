package vn.neket.app.du_lieu

import android.Manifest
import android.annotation.SuppressLint
import android.content.Context
import android.content.pm.PackageManager
import android.location.Location
import android.location.LocationListener
import android.location.LocationManager
import android.os.Build
import android.os.Bundle
import android.os.CancellationSignal
import android.os.Handler
import android.os.Looper
import androidx.core.content.ContextCompat

/**
 * Lấy vị trí thật một lần (màn 07) bằng LocationManager của Android: không cần Google Play Services, chạy được trên
 * máy ảo (đặt vị trí bằng `adb emu geo fix <kinh> <vĩ>`). Vị trí không lưu lại, chỉ gửi API khi tìm tuyến / gọi tên chỗ.
 */
object ViTriThat {
    val QUYEN = arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION)
    private const val CU_TOI_DA_MS = 30_000L            // vị trí biết trước đó còn mới thì dùng luôn (nút vị trí bấm liền tay)
    private const val CHO_TOI_DA_MS = 15_000L

    fun coQuyen(ctx: Context): Boolean = QUYEN.any { ContextCompat.checkSelfPermission(ctx, it) == PackageManager.PERMISSION_GRANTED }

    /** Theo dõi liên tục (~1 giây/lần) khi dẫn đường GPS; trả hàm dừng. GPS tắt thì dùng mạng. */
    @SuppressLint("MissingPermission")
    fun theoDoi(ctx: Context, nhan: (Pair<Double, Double>) -> Unit): () -> Unit {
        if (!coQuyen(ctx)) return {}
        val lm = ctx.getSystemService(LocationManager::class.java)
        val nghe = object : LocationListener {
            override fun onLocationChanged(l: Location) = nhan(l.latitude to l.longitude)
            @Deprecated("API cũ") override fun onStatusChanged(p: String?, s: Int, e: Bundle?) {}
            override fun onProviderEnabled(p: String) {}
            override fun onProviderDisabled(p: String) {}
        }
        val nhaCC = listOf(LocationManager.GPS_PROVIDER, LocationManager.NETWORK_PROVIDER).firstOrNull { lm.isProviderEnabled(it) }
            ?: return {}
        runCatching { lm.requestLocationUpdates(nhaCC, 1000L, 0f, nghe, Looper.getMainLooper()) }
        return { lm.removeUpdates(nghe) }
    }

    /** Gọi xong(vĩ, kinh) đúng MỘT lần trên luồng giao diện; null nếu tắt định vị / quá CHO_TOI_DA_MS không có. */
    @SuppressLint("MissingPermission")
    fun lay(ctx: Context, layMoi: Boolean = false, xong: (Pair<Double, Double>?) -> Unit) {
        if (!coQuyen(ctx)) { xong(null); return }
        val lm = ctx.getSystemService(LocationManager::class.java)
        val nhaCC = listOf(LocationManager.GPS_PROVIDER, LocationManager.NETWORK_PROVIDER).filter { lm.isProviderEnabled(it) }
        if (nhaCC.isEmpty()) { xong(null); return }
        val cu = nhaCC.mapNotNull { runCatching { lm.getLastKnownLocation(it) }.getOrNull() }.maxByOrNull { it.time }
        if (!layMoi && cu != null && System.currentTimeMillis() - cu.time < CU_TOI_DA_MS) { xong(cu.latitude to cu.longitude); return }

        val chinh = Handler(Looper.getMainLooper())
        var daXong = false
        val huy = CancellationSignal()
        lateinit var ngheCu: LocationListener
        fun ket(l: Location?) {
            if (daXong) return
            daXong = true
            huy.cancel()
            if (Build.VERSION.SDK_INT < 30) lm.removeUpdates(ngheCu)
            val p = l ?: cu
            xong(p?.let { it.latitude to it.longitude })
        }
        chinh.postDelayed({ ket(null) }, CHO_TOI_DA_MS)
        if (Build.VERSION.SDK_INT >= 30) {
            lm.getCurrentLocation(nhaCC.first(), huy, ctx.mainExecutor) { l -> chinh.post { ket(l) } }
        } else {
            // Android 10 trở xuống: requestSingleUpdate. Phải tự viết đủ các hàm của LocationListener — trên API 29
            // chúng chưa có thân mặc định, thiếu là văng AbstractMethodError khi hệ thống gọi.
            ngheCu = object : LocationListener {
                override fun onLocationChanged(l: Location) = ket(l)
                @Deprecated("API cũ") override fun onStatusChanged(p: String?, s: Int, e: Bundle?) {}
                override fun onProviderEnabled(p: String) {}
                override fun onProviderDisabled(p: String) {}
            }
            @Suppress("DEPRECATION")
            lm.requestSingleUpdate(nhaCC.first(), ngheCu, Looper.getMainLooper())
        }
    }
}

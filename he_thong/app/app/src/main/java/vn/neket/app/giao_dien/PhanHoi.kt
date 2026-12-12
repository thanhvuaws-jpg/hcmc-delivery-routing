package vn.neket.app.giao_dien

import android.content.Context
import android.content.SharedPreferences
import android.media.AudioAttributes
import android.media.SoundPool
import android.os.Build
import android.os.SystemClock
import android.view.HapticFeedbackConstants
import android.view.View
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import vn.neket.app.R

/** Bộ tiếng tự tạo bằng `cong_cu/tao_tieng.py` (QĐ-071). */
enum class Tieng(val raw: Int, val am: Float) {
    CHAM(R.raw.tieng_cham, 0.85f),   // nút, thẻ, dòng
    BAT(R.raw.tieng_bat, 0.85f),     // công tắc / chip bật
    TAT(R.raw.tieng_tat, 0.8f),      // công tắc / chip tắt
    TICH(R.raw.tieng_tich, 0.55f),   // tab, ô chọn, từng nấc zoom bản đồ
    XONG(R.raw.tieng_xong, 0.7f),    // tìm được tuyến, đăng nhập / kích hoạt xong
    LOI(R.raw.tieng_loi, 0.75f),     // báo lỗi
}

/**
 * Tiếng bấm + rung nhẹ cho mọi nút (gắn sẵn trong `bamDuoc` / `nhanDuoc`).
 * - Tiếng phát trên luồng hệ thống (USAGE_ASSISTANCE_SONIFICATION): máy để im lặng / rung thì không kêu.
 * - Rung bằng performHapticFeedback: theo cài đặt "phản hồi xúc giác" của máy, không cần quyền VIBRATE.
 * - Người dùng tắt được từng thứ ở tab Tài khoản (lưu trong ne_ket.xml).
 */
object PhanHoi {
    private var pool: SoundPool? = null
    private val ma = IntArray(Tieng.entries.size)
    private val lanCuoi = LongArray(Tieng.entries.size)
    private var kho: SharedPreferences? = null

    var amThanh by mutableStateOf(true); private set
    var rung by mutableStateOf(true); private set

    fun khoiTao(ctx: Context) {
        if (pool != null) return
        val app = ctx.applicationContext
        val k = app.getSharedPreferences("ne_ket", Context.MODE_PRIVATE).also { kho = it }
        amThanh = k.getBoolean("am_thanh", true)
        rung = k.getBoolean("rung", true)
        val p = SoundPool.Builder().setMaxStreams(4).setAudioAttributes(
            AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ASSISTANCE_SONIFICATION)
                .setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build()
        ).build()
        Tieng.entries.forEach { ma[it.ordinal] = p.load(app, it.raw, 1) }
        pool = p
    }

    fun datAmThanh(b: Boolean) { amThanh = b; kho?.edit()?.putBoolean("am_thanh", b)?.apply() }
    fun datRung(b: Boolean) { rung = b; kho?.edit()?.putBoolean("rung", b)?.apply() }

    /** Phát tiếng [t] (+ rung nếu có [v]). Cùng một tiếng gọi dồn trong 45 ms thì chỉ kêu một lần (zoom nhanh, chạm đúp). */
    fun phat(t: Tieng, v: View? = null) {
        val bay = SystemClock.uptimeMillis()
        if (bay - lanCuoi[t.ordinal] < 45) return
        lanCuoi[t.ordinal] = bay
        if (amThanh) pool?.play(ma[t.ordinal], t.am, t.am, 1, 0, 1f)
        if (rung && v != null) v.performHapticFeedback(kieuRung(t))
    }

    /** Giữ lâu trên bản đồ: tiếng "bật" + rung mạnh hơn. */
    fun giuLau(v: View?) {
        if (amThanh) pool?.play(ma[Tieng.BAT.ordinal], 0.8f, 0.8f, 1, 0, 1f)
        if (rung) v?.performHapticFeedback(HapticFeedbackConstants.LONG_PRESS)
    }

    private fun kieuRung(t: Tieng): Int = when (t) {
        Tieng.CHAM -> HapticFeedbackConstants.KEYBOARD_TAP
        Tieng.TICH -> HapticFeedbackConstants.CLOCK_TICK
        Tieng.BAT -> if (Build.VERSION.SDK_INT >= 34) HapticFeedbackConstants.TOGGLE_ON else HapticFeedbackConstants.CONTEXT_CLICK
        Tieng.TAT -> if (Build.VERSION.SDK_INT >= 34) HapticFeedbackConstants.TOGGLE_OFF else HapticFeedbackConstants.CLOCK_TICK
        Tieng.XONG -> if (Build.VERSION.SDK_INT >= 30) HapticFeedbackConstants.CONFIRM else HapticFeedbackConstants.CONTEXT_CLICK
        Tieng.LOI -> if (Build.VERSION.SDK_INT >= 30) HapticFeedbackConstants.REJECT else HapticFeedbackConstants.LONG_PRESS
    }
}

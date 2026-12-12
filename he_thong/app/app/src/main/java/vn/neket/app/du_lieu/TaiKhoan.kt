package vn.neket.app.du_lieu

import android.content.Context
import android.security.keystore.KeyGenParameterSpec
import android.security.keystore.KeyProperties
import android.util.Base64
import org.json.JSONArray
import org.json.JSONObject
import java.security.KeyStore
import javax.crypto.Cipher
import javax.crypto.KeyGenerator
import javax.crypto.SecretKey
import javax.crypto.spec.GCMParameterSpec

/** Lượt hỏi AI (QĐ-068): đếm trên máy chủ. ngay: 5 câu/ngày (giờ VN); thang: kho Pro 100 câu/tháng (0/0 nếu Basic). */
data class Luot(val ngayCon: Int, val ngayToiDa: Int, val thangCon: Int, val thangToiDa: Int, val datLaiNgay: String, val datLaiThang: String)

/** Tài khoản đang đăng nhập. sdtChe: số đã che ("09•• ••• 678") — app không giữ số đầy đủ. */
data class TaiKhoan(val sdtChe: String, val goi: String, val proDen: String?, val luot: Luot) {
    val laPro: Boolean get() = goi == "pro"

    companion object {
        fun tuJson(j: JSONObject): TaiKhoan {
            val l = j.getJSONObject("luot")
            return TaiKhoan(j.getString("sdt_che"), j.optString("goi", "basic"),
                j.optString("pro_den").takeIf { it.isNotEmpty() && it != "null" },
                Luot(l.optInt("ngay_con"), l.optInt("ngay_toi_da", 5), l.optInt("thang_con"), l.optInt("thang_toi_da"),
                    l.optString("dat_lai_ngay"), l.optString("dat_lai_thang")))
        }
    }
}

/** Kết quả xin mã OTP. maDemo chỉ có khi máy chủ chạy chế độ demo (OTP_DEMO=1, chưa gửi SMS thật). */
data class KetQuaGuiMa(val sdtChe: String, val hanGiay: Int, val guiLaiSau: Int, val maDemo: String?)

/** Một nguồn luật trong câu trả lời: nguyên văn đoạn + chế tài "kèm theo" theo dòng (QĐ-067). kemTheo: (chỉ số dòng, ghi chú). */
data class NguonLuat(
    val so: Int, val trichDan: String, val url: String?, val hieuLucTu: String?, val biSua: Boolean, val suaCho: Int?,
    val noiDung: String, val kemTheo: List<Pair<Int, String>>,
) {
    /** "Khoản 7 Điều 7 Nghị định số 168/2024/NĐ-CP" → "Khoản 7 Điều 7 · NĐ 168/2024" cho thẻ nguồn ngắn. */
    val ngan: String
        get() = trichDan.replace(Regex("""\s+Nghị định số\s+(\d+/\d{4})/NĐ-CP"""), " · NĐ $1")
            .replace(Regex("""\s+Luật\s+"""), " · Luật ")

    companion object {
        fun tuJson(j: JSONObject): NguonLuat {
            val k = j.optJSONArray("kem_theo") ?: JSONArray()
            return NguonLuat(j.getInt("so"), j.optString("trich_dan"), j.optString("url").takeIf { it.isNotEmpty() && it != "null" },
                j.optString("hieu_luc_tu").takeIf { it.isNotEmpty() && it != "null" }, j.optBoolean("bi_sua"),
                if (j.isNull("sua_cho") || !j.has("sua_cho")) null else j.getInt("sua_cho"), j.optString("noi_dung"),
                (0 until k.length()).map { k.getJSONArray(it).let { a -> a.getInt(0) to a.getString(1) } })
        }
    }
}

/**
 * Câu trả lời /api/hoi-luat. cheDo: "claude" (AI tóm ý, có [số] dẫn nguồn) hoặc "trich" (nguyên văn đoạn luật).
 * lyDoTraCuu: hỏi AI mà phải trả bằng tra cứu — "het_luot" | "loi_ai"; null nếu không. taiKhoan: lượt sau câu hỏi (chế độ AI).
 */
data class TraLoiLuat(
    val cheDo: String, val traLoi: String, val luuY: String, val dan: List<NguonLuat>, val duCanCu: Boolean?,
    val lyDoTraCuu: String?, val taiKhoan: TaiKhoan?,
) {
    companion object {
        fun tuJson(j: JSONObject): TraLoiLuat {
            val d = j.optJSONArray("dan") ?: JSONArray()
            return TraLoiLuat(j.optString("che_do", "trich"), j.optString("tra_loi"), j.optString("luu_y"),
                (0 until d.length()).map { NguonLuat.tuJson(d.getJSONObject(it)) },
                if (j.isNull("du_can_cu") || !j.has("du_can_cu")) null else j.getBoolean("du_can_cu"),
                j.optString("ly_do_tra_cuu").takeIf { it.isNotEmpty() && it != "null" },
                j.optJSONObject("tai_khoan")?.let { TaiKhoan.tuJson(it) })
        }
    }
}

/**
 * Giữ mã phiên đăng nhập trên máy, mã hóa AES-GCM bằng khóa trong Android Keystore (khóa không rời phần cứng, không sao
 * lưu được: cài lại / đổi máy thì phải đăng nhập lại). Máy chủ chỉ lưu băm SHA-256 của mã phiên.
 */
object KhoPhien {
    private const val BI_DANH = "neket_phien"
    private const val TEP = "ne_ket_phien"

    private fun khoa(): SecretKey {
        val ks = KeyStore.getInstance("AndroidKeyStore").apply { load(null) }
        (ks.getKey(BI_DANH, null) as? SecretKey)?.let { return it }
        val kg = KeyGenerator.getInstance(KeyProperties.KEY_ALGORITHM_AES, "AndroidKeyStore")
        kg.init(KeyGenParameterSpec.Builder(BI_DANH, KeyProperties.PURPOSE_ENCRYPT or KeyProperties.PURPOSE_DECRYPT)
            .setBlockModes(KeyProperties.BLOCK_MODE_GCM).setEncryptionPaddings(KeyProperties.ENCRYPTION_PADDING_NONE)
            .setKeySize(256).build())
        return kg.generateKey()
    }

    fun luu(ctx: Context, token: String?) {
        val kho = ctx.getSharedPreferences(TEP, Context.MODE_PRIVATE)
        if (token == null) { kho.edit().remove("phien").apply(); return }
        runCatching {
            val c = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.ENCRYPT_MODE, khoa()) }
            val ma = c.doFinal(token.toByteArray(Charsets.UTF_8))
            kho.edit().putString("phien", Base64.encodeToString(c.iv + ma, Base64.NO_WRAP)).apply()
        }
    }

    fun doc(ctx: Context): String? = runCatching {
        val b = Base64.decode(ctx.getSharedPreferences(TEP, Context.MODE_PRIVATE).getString("phien", null) ?: return null, Base64.NO_WRAP)
        val c = Cipher.getInstance("AES/GCM/NoPadding").apply { init(Cipher.DECRYPT_MODE, khoa(), GCMParameterSpec(128, b, 0, 12)) }
        String(c.doFinal(b, 12, b.size - 12), Charsets.UTF_8)
    }.getOrNull()
}

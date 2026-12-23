package vn.neket.app.du_lieu

import java.text.Normalizer

/** Tìm dòng nên tô sáng trong một đoạn luật. Chỉ để dễ đọc, không phải kết luận pháp lý. */
object DongLuat {
    private val BO_QUA = setOf("bị", "phạt", "bao", "nhiêu", "tiền", "có", "không", "thì", "là", "và", "của", "khi", "người", "xe", "máy",
        "điều", "khiển", "đối", "với", "các", "những", "một", "được", "thế", "nào", "gì", "trên", "đường", "the", "theo", "hành", "vi")
    private val DAU = Regex("""\p{Mn}+""")
    private val NGAN_CACH = Regex("""[^\p{L}\p{N}]+""")
    private val BO_QUA_KHONG_DAU = BO_QUA.map(::khongDau).toSet()

    fun khongDau(s: String): String = DAU.replace(Normalizer.normalize(s, Normalizer.Form.NFD), "").replace('đ', 'd').replace('Đ', 'D')

    /** Dòng dẫn của khoản ("7. Phạt tiền từ … đối với …"): dòng 0 thường là tên Điều, bỏ qua để thẻ trích nói ngay mức phạt. */
    fun dongDan(dong: List<String>): Int = if (dong.size > 1 && dong[0].trimStart().startsWith("Điều")) 1 else 0

    /**
     * Các dòng (chỉ số) chung nhiều chữ nhất với câu hỏi. Chỉ xét các điểm (a, b, c…) bên dưới dòng dẫn của khoản; chung 1 từ
     * cũng nhận (vd "vượt đèn đỏ" ↔ "hiệu lệnh của đèn tín hiệu": chỉ chung chữ "đèn").
     * Câu gõ không dấu thì bỏ dấu cả hai bên rồi mới so: so nguyên dấu thì "den" không khớp "đèn" (23/12).
     */
    fun lienQuan(dong: List<String>, cau: String): List<Int> {
        val coDau = khongDau(cau) != cau
        val boQua = if (coDau) BO_QUA else BO_QUA_KHONG_DAU
        fun tu(s: String) = (if (coDau) s else khongDau(s)).lowercase().split(NGAN_CACH).filter { it.length > 1 && it !in boQua }.toSet()
        val q = tu(cau)
        if (q.isEmpty()) return emptyList()
        val tu0 = dongDan(dong) + 1
        val diem = dong.mapIndexed { i, d -> i to (tu(d) intersect q).size }.filter { it.first >= tu0 && it.second >= 1 }
        val max = diem.maxOfOrNull { it.second } ?: return emptyList()
        return diem.filter { it.second == max }.map { it.first }
    }
}

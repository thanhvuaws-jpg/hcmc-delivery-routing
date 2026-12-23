package vn.neket.app.giao_dien

import android.content.Intent
import android.net.Uri
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.lazy.rememberLazyListState
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.InlineTextContent
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.text.appendInlineContent
import androidx.compose.foundation.text.selection.SelectionContainer
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.Placeholder
import androidx.compose.ui.text.PlaceholderVerticalAlign
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay
import vn.neket.app.ManTk
import vn.neket.app.MoHinhTaiKhoan
import vn.neket.app.R
import vn.neket.app.TinNhan
import vn.neket.app.du_lieu.DongLuat
import vn.neket.app.du_lieu.NguonLuat
import vn.neket.app.du_lieu.TaiKhoan
import vn.neket.app.du_lieu.TraLoiLuat

// ───────────────────────── Màn 11–13: trợ lý luật giao thông (QĐ-049, QĐ-067, QĐ-068) ─────────────────────────

private val GOI_Y = listOf(
    "Vượt đèn đỏ bị phạt bao nhiêu?",
    "Không đội mũ bảo hiểm phạt bao nhiêu?",
    "Chở 3 người trên xe máy bị phạt thế nào?",
    "Vừa lái xe máy vừa dùng điện thoại",
    "Đi vào đường một chiều bị phạt bao nhiêu?",
)

private val DAN = Regex("""\[(\d+(?:\s*[,–-]\s*\d+)*)]""")

@Composable
fun ManTroLy(tk: MoHinhTaiKhoan) {
    val ai = tk.cheDoHoi == "ai"
    Box(Modifier.fillMaxSize().background(Mau.nen)) {
        // imePadding: thiếu nó thì bàn phím che mất ô nhập, gõ mà không thấy chữ (23/12).
        Column(Modifier.fillMaxSize().imePadding()) {
            DauChat(tk, ai)
            PhanDoan(listOf("ai" to "AI trả lời", "trich" to "Tra cứu nhanh"), tk.cheDoHoi,
                Modifier.fillMaxWidth().padding(horizontal = 16.dp, vertical = 8.dp),
                icon = { if (it == "ai") R.drawable.ic_sao else R.drawable.ic_sach }) { tk.chonCheDo(it) }
            Box(Modifier.weight(1f).fillMaxWidth()) {
                if (tk.tin.isEmpty() && !tk.dangHoi) ChatTrong(tk, ai) else DanhSachTin(tk)
            }
            if (tk.tin.isNotEmpty() && !tk.dangHoi) {
                Row(Modifier.fillMaxWidth().horizontalScroll(rememberScrollState()).padding(horizontal = 14.dp, vertical = 6.dp),
                    horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    GOI_Y.filter { g -> tk.tin.none { it.nguoi && it.chu == g } }.forEach { g -> Chip(g, R.drawable.ic_sao) { tk.hoi(g) } }
                }
            }
            OHoi(tk)
        }
        TamCanCu(tk)
    }
}

@Composable
private fun DauChat(tk: MoHinhTaiKhoan, ai: Boolean) {
    Row(Modifier.fillMaxWidth().background(Mau.kinh).statusBarsPadding().padding(start = 16.dp, end = 16.dp, top = 10.dp, bottom = 8.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Box(Modifier.size(42.dp).shadow(if (ai) 8.dp else 0.dp, RoundedCornerShape(14.dp), spotColor = Mau.nhan)
            .clip(RoundedCornerShape(14.dp))
            .background(if (ai) Brush.linearGradient(listOf(Mau.nhan, Mau.proA)) else SolidColor(Mau.vien2)),
            contentAlignment = Alignment.Center) {
            Icon24(if (ai) R.drawable.ic_sao else R.drawable.ic_sach, if (ai) Color.White else Mau.mucPhu)
        }
        Column(Modifier.weight(1f)) {
            Text("Trợ lý luật", style = Chu.thanVua.copy(fontSize = 16.sp, fontWeight = FontWeight.SemiBold), color = Mau.muc)
            Text(if (ai) "Trả lời có dẫn nguồn luật" else "Đang dùng tra cứu nhanh (miễn phí)", style = Chu.chuThich, maxLines = 1)
        }
        val t = tk.taiKhoan
        if (ai && t != null) OLuot(t)
        if (tk.tin.isNotEmpty()) Box(Modifier.size(36.dp).clip(CircleShape).bamDuoc { tk.xoaHoi() }, contentAlignment = Alignment.Center) {
            Icon24(R.drawable.ic_thung_rac, Mau.mucMo, 18.dp)
        }
    }
}

/** Ô lượt: vòng nhỏ + "4/5"; hết lượt ngày mà còn kho Pro thì hiện kho Pro. */
@Composable
private fun OLuot(t: TaiKhoan) {
    val l = t.luot
    val dungPro = l.ngayCon == 0 && l.thangToiDa > 0
    Row(Modifier.clip(CircleShape).background(Mau.nen).padding(start = 4.dp, end = 10.dp, top = 4.dp, bottom = 4.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        if (dungPro) VongLuot(l.thangCon / l.thangToiDa.toFloat(), 28.dp, 3.5.dp, Mau.pro) {
            Text("${l.thangCon}", style = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 9.sp), color = Mau.muc)
        } else VongLuot(l.ngayCon / l.ngayToiDa.coerceAtLeast(1).toFloat(), 28.dp, 3.5.dp) {
            Text("${l.ngayCon}", style = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 10.sp), color = Mau.muc)
        }
        Text(if (dungPro) "Pro" else "/${l.ngayToiDa}", style = Chu.thanVua.copy(fontSize = 12.sp, fontWeight = FontWeight.SemiBold),
            color = if (l.ngayCon == 0 && !dungPro) Mau.mucMo else Mau.muc)
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun ChatTrong(tk: MoHinhTaiKhoan, ai: Boolean) {
    Column(Modifier.fillMaxSize().padding(horizontal = 20.dp), verticalArrangement = Arrangement.Center) {
        Box(Modifier.hienLen(0).size(64.dp).clip(RoundedCornerShape(20.dp))
            .background(Brush.linearGradient(listOf(Mau.nhan, Mau.proA))), contentAlignment = Alignment.Center) {
            Icon24(R.drawable.ic_tro_ly, Color.White, 32.dp)
        }
        Spacer(Modifier.height(16.dp))
        Text("Hỏi về luật giao thông", style = Chu.tieuDeLon.copy(fontSize = 22.sp), color = Mau.muc, modifier = Modifier.hienLen(60))
        Spacer(Modifier.height(8.dp))
        Text(if (ai) "AI tóm ý và ghi số dẫn nguồn sau mỗi ý; bấm số để đọc nguyên văn điều luật. Mỗi câu dùng 1 lượt, " +
                "AI không trả lời được thì không trừ."
             else "Tra cứu nhanh trả về nguyên văn các khoản luật liên quan nhất, kèm phần trừ điểm / tước bằng. Miễn phí, không giới hạn.",
            style = Chu.phu.copy(fontSize = 14.sp, lineHeight = 21.sp), modifier = Modifier.hienLen(120))
        Spacer(Modifier.height(18.dp))
        FlowRow(Modifier.hienLen(180), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            GOI_Y.forEach { g -> Chip(g, R.drawable.ic_sao) { tk.hoi(g) } }
        }
        Spacer(Modifier.height(18.dp))
        Text("Nguồn: Luật Trật tự, an toàn giao thông đường bộ 2024, Nghị định 168/2024/NĐ-CP và văn bản sửa đổi đã thu. " +
            "Thông tin tham khảo, không thay tư vấn pháp lý.", style = Chu.chuThich, modifier = Modifier.hienLen(240))
    }
}

@Composable
private fun DanhSachTin(tk: MoHinhTaiKhoan) {
    val ds = remember(tk.tin.size) { tk.tin.toList().asReversed() }
    val st = rememberLazyListState()
    val hoCauHoi = with(LocalDensity.current) { 64.dp.roundToPx() }
    LaunchedEffect(tk.tin.size, tk.dangHoi) {
        st.animateScrollToItem(0)
        // Câu tra cứu hiện nguyên một lần và thường dài hơn màn hình: kéo tới ĐẦU câu trả lời (chừa chỗ thấy câu hỏi), vì mức
        // phạt nằm ở đầu. Câu AI "gõ" dần thì vẫn bám đáy.
        val m = tk.tin.lastOrNull()
        if (tk.dangHoi || m == null || m.nguoi || m.tl?.cheDo == "claude") return@LaunchedEffect
        // Bàn phím đang thu xuống thì khung còn đổi chiều cao: chờ đứng yên rồi mới tính chỗ kéo tới.
        var truoc = -1
        for (k in 1..8) { val h = st.layoutInfo.viewportSize.height; if (h == truoc) break; truoc = h; delay(120) }
        val l = st.layoutInfo
        val cao = l.viewportSize.height - l.beforeContentPadding - l.afterContentPadding
        val o = l.visibleItemsInfo.firstOrNull { it.index == 0 } ?: return@LaunchedEffect
        if (o.size + hoCauHoi > cao) st.animateScrollToItem(0, o.size + hoCauHoi - cao)
    }
    // reverseLayout: tin mới ở dưới, câu trả lời dài ra khi đang "gõ" vẫn bám đáy.
    LazyColumn(Modifier.fillMaxSize(), state = st, reverseLayout = true,
        contentPadding = PaddingValues(horizontal = 14.dp, vertical = 10.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        if (tk.dangHoi) item(key = "go") {
            Box(Modifier.hienLen(0, 10.dp).clip(RoundedCornerShape(20.dp, 20.dp, 20.dp, 6.dp)).background(Mau.mat)
                .padding(horizontal = 14.dp, vertical = 10.dp)) { ChamGo() }
        }
        items(ds, key = { it.id }) { m ->
            if (m.nguoi) BongNguoi(m.chu) else BongTroLy(tk, m)
        }
    }
}

@Composable
private fun BongNguoi(chu: String) {
    Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.CenterEnd) {
        Text(chu, style = Chu.than.copy(fontSize = 14.5.sp, lineHeight = 21.sp), color = Mau.trenNhan,
            modifier = Modifier.hienLen(0, 10.dp).widthIn(max = 290.dp)
                .shadow(6.dp, RoundedCornerShape(20.dp, 20.dp, 6.dp, 20.dp), spotColor = Mau.nhan)
                .clip(RoundedCornerShape(20.dp, 20.dp, 6.dp, 20.dp)).background(Mau.nhan)
                .padding(horizontal = 14.dp, vertical = 11.dp))
    }
}

@Composable
private fun BongTroLy(tk: MoHinhTaiKhoan, m: TinNhan) {
    val tl = m.tl
    val cauHoi = remember(m.id) { tk.tin.lastOrNull { it.nguoi && it.id < m.id }?.chu.orEmpty() }
    Column(Modifier.fillMaxWidth().hienLen(0, 10.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
        if (tl?.lyDoTraCuu != null) BaoTraCuu(tl.lyDoTraCuu, tk.taiKhoan)
        Column(Modifier.widthIn(max = 330.dp).shadow(3.dp, RoundedCornerShape(20.dp, 20.dp, 20.dp, 6.dp))
            .clip(RoundedCornerShape(20.dp, 20.dp, 20.dp, 6.dp)).background(Mau.mat).padding(horizontal = 14.dp, vertical = 13.dp)) {
            when {
                m.loi != null -> Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Icon24(R.drawable.ic_canh_bao, Mau.ket, 18.dp)
                    Text(m.loi, style = Chu.phu, color = Mau.chuKet)
                }
                tl == null -> {}
                tl.cheDo == "claude" -> TraLoiAi(tk, m, tl, cauHoi)
                else -> TraLoiTrich(tk, tl, cauHoi)
            }
        }
        if (tl?.lyDoTraCuu == "het_luot" && tk.taiKhoan?.laPro != true) ThePro { tk.moMan(ManTk.NANG_CAP) }
    }
}

@Composable
private fun BaoTraCuu(lyDo: String, t: TaiKhoan?) {
    Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp)).background(Mau.nhanNhat).padding(14.dp),
        horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Icon24(R.drawable.ic_tin, Mau.nhan, 20.dp)
        Text(buildAnnotatedString {
            if (lyDo == "het_luot") {
                pushStyle(androidx.compose.ui.text.SpanStyle(fontWeight = FontWeight.SemiBold))
                append(if (t?.laPro == true) "Bạn đã dùng hết lượt AI hôm nay và kho Pro tháng này." else "Bạn đã dùng hết ${t?.luot?.ngayToiDa ?: 5} câu AI hôm nay.")
                pop()
                append(" Câu hỏi được trả lời bằng tra cứu nhanh, không giới hạn. Lượt AI mới lúc 00:00.")
            } else append("AI đang tạm không trả lời được nên câu này dùng tra cứu nhanh. Không trừ lượt.")
        }, style = Chu.phu.copy(color = Mau.muc, lineHeight = 19.sp))
    }
}

@Composable
private fun ThePro(moi: () -> Unit) {
    Column(Modifier.fillMaxWidth().shadow(3.dp, RoundedCornerShape(20.dp)).clip(RoundedCornerShape(20.dp)).background(Mau.mat).padding(16.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            NhanPro(); Text("Thêm 100 câu AI mỗi tháng", style = Chu.thanVua.copy(fontWeight = FontWeight.SemiBold), color = Mau.muc)
        }
        Text("Hết lượt ngày thì dùng tiếp kho Pro, AI tóm ý và dẫn nguồn cho bạn.", style = Chu.phu.copy(lineHeight = 19.sp),
            modifier = Modifier.padding(top = 8.dp, bottom = 12.dp))
        Box(Modifier.fillMaxWidth().height(46.dp).nhanDuoc(onClick = moi).clip(RoundedCornerShape(15.dp)).background(Mau.pro),
            contentAlignment = Alignment.Center) { Text("Xem gói Pro", style = Chu.nut.copy(fontSize = 15.sp), color = Color.White) }
    }
}

/** Câu trả lời AI hiện dần (~190 ký tự/giây); số dẫn nguồn [n] thành ô bấm được, mở tấm căn cứ. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun TraLoiAi(tk: MoHinhTaiKhoan, m: TinNhan, tl: TraLoiLuat, cauHoi: String) {
    val chu = tl.traLoi
    val moc = remember(chu) { DAN.findAll(chu).map { it.range }.toList() }
    val giam = giamChuyenDong()
    var hien by remember(m.id) { mutableIntStateOf(if (m.daGo || giam) chu.length else 0) }
    LaunchedEffect(m.id) {
        if (m.daGo || giam) return@LaunchedEffect
        while (hien < chu.length) { delay(16); hien = (hien + 3).coerceAtMost(chu.length) }
        m.daGo = true
    }
    // Không cắt giữa "[1, 2]": lùi về đầu ngoặc.
    val cat = moc.firstOrNull { hien > it.first && hien <= it.last }?.first ?: hien
    val theoSo = remember(tl) { tl.dan.associateBy { it.so } }
    val (van, oDan) = remember(chu, cat) { dungVan(chu.substring(0, cat), theoSo) }
    Text(van, style = Chu.than.copy(fontSize = 14.5.sp, lineHeight = 22.sp), color = Mau.muc,
        inlineContent = oDan.associate { so ->
            "dan$so" to InlineTextContent(Placeholder(22.sp, 18.sp, PlaceholderVerticalAlign.TextCenter)) {
                Box(Modifier.fillMaxSize().padding(horizontal = 1.dp).clip(RoundedCornerShape(6.dp)).background(Mau.nhanNhat)
                    .bamDuoc { theoSo[so]?.let { tk.nguonMo = it to cauHoi } }, contentAlignment = Alignment.Center) {
                    Text("$so", style = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 11.sp), color = Mau.nhan)
                }
            }
        })
    AnimatedVisibility(m.daGo || hien >= chu.length, enter = fadeIn(tween(400))) {
        Column {
            if (tl.duCanCu == false) Text("Các văn bản đã thu chưa đủ căn cứ cho câu này: không trừ lượt.", style = Chu.chuThich,
                color = Mau.mucPhu, modifier = Modifier.padding(top = 8.dp))
            val dung = tl.dan.filter { n -> DAN.findAll(chu).any { r -> soTrong(r.groupValues[1]).contains(n.so) } }.ifEmpty { tl.dan }
            FlowRow(Modifier.padding(top = 10.dp), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                dung.forEach { n -> TheNguon(n) { tk.nguonMo = n to cauHoi } }
            }
            LuuY(tl.luuY)
        }
    }
}

private fun soTrong(s: String): List<Int> = s.split(Regex("""\s*,\s*""")).flatMap { p ->
    val ab = p.split(Regex("""\s*[–-]\s*""")).mapNotNull { it.trim().toIntOrNull() }
    if (ab.size == 2 && ab[1] >= ab[0] && ab[1] - ab[0] < 20) (ab[0]..ab[1]).toList() else ab
}

/** Văn bản có ô dẫn nguồn chèn giữa dòng; trả về cả danh sách số nguồn đã chèn. */
private fun dungVan(chu: String, theoSo: Map<Int, NguonLuat>): Pair<AnnotatedString, List<Int>> {
    val oDan = mutableSetOf<Int>()
    val van = buildAnnotatedString {
        var i = 0
        DAN.findAll(chu).forEach { r ->
            append(chu.substring(i, r.range.first))
            soTrong(r.groupValues[1]).forEach { so ->
                if (theoSo.containsKey(so)) { appendInlineContent("dan$so", "[$so]"); oDan += so } else append("[$so]")
            }
            i = r.range.last + 1
        }
        append(chu.substring(i))
    }
    return van to oDan.toList()
}

@Composable
private fun TheNguon(n: NguonLuat, mo: () -> Unit) {
    Row(Modifier.nhanDuoc(onClick = mo).clip(RoundedCornerShape(10.dp)).background(Mau.nen).border(1.dp, Mau.vien, RoundedCornerShape(10.dp))
        .padding(start = 6.dp, end = 10.dp, top = 6.dp, bottom = 6.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Box(Modifier.size(18.dp).clip(RoundedCornerShape(5.dp)).background(Mau.nhan), contentAlignment = Alignment.Center) {
            Text("${n.so}", style = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = 10.sp), color = Mau.trenNhan)
        }
        Text(n.ngan, style = Chu.phu.copy(fontSize = 12.sp, color = Mau.muc), maxLines = 1, overflow = TextOverflow.Ellipsis,
            modifier = Modifier.widthIn(max = 230.dp))
    }
}

@Composable
private fun LuuY(chu: String) {
    if (chu.isBlank()) return
    Row(Modifier.padding(top = 10.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Icon24(R.drawable.ic_tin, Mau.mucMo, 14.dp)
        Text(chu, style = Chu.chuThich)
    }
}

/** Tra cứu (hoặc AI phải nhường): đoạn đầu hiện dòng liên quan nhất + chế tài kèm theo; các đoạn sau bấm để mở. */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun TraLoiTrich(tk: MoHinhTaiKhoan, tl: TraLoiLuat, cauHoi: String) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Icon24(R.drawable.ic_sach, Mau.mucPhu, 16.dp)
        Text("Tra cứu · ${tl.dan.size} đoạn luật liên quan".uppercase(), style = Chu.nhan, color = Mau.mucPhu)
    }
    val dau = tl.dan.firstOrNull()
    if (dau == null) { Text("Chưa tìm thấy đoạn luật nào khớp câu hỏi.", style = Chu.phu, modifier = Modifier.padding(top = 8.dp)); return }
    Text("[${dau.so}] ${dau.trichDan}", style = Chu.phu.copy(fontWeight = FontWeight.SemiBold, color = Mau.muc),
        modifier = Modifier.padding(top = 8.dp).bamDuoc { tk.nguonMo = dau to cauHoi })
    val dong = remember(dau) { dau.noiDung.split('\n') }
    val sang = remember(dau, cauHoi) { DongLuat.lienQuan(dong, cauHoi) }
    Column(Modifier.padding(top = 8.dp).fillMaxWidth().clip(RoundedCornerShape(14.dp)).background(Mau.nen)
        .bamDuoc { tk.nguonMo = dau to cauHoi }.padding(horizontal = 12.dp, vertical = 10.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        val dan = DongLuat.dongDan(dong)
        dong.getOrNull(dan)?.let { Text(it, style = Chu.phu.copy(fontSize = 12.5.sp, color = Mau.muc, lineHeight = 19.sp), maxLines = 3, overflow = TextOverflow.Ellipsis) }
        val k = sang.firstOrNull()
        if (k != null) DongSang(dong[k], dau.kemTheo.filter { it.first == k }.map { it.second })
        val con = dong.size - dan - 1 - (if (k != null) 1 else 0)
        if (con > 0) Text("… và $con dòng nữa · bấm để đọc đủ", style = Chu.chuThich)
    }
    if (tl.dan.size > 1) FlowRow(Modifier.padding(top = 10.dp), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
        tl.dan.drop(1).forEach { n -> TheNguon(n) { tk.nguonMo = n to cauHoi } }
    }
    LuuY(tl.luuY)
}

@Composable
private fun DongSang(chu: String, kem: List<String>) {
    val vach = Mau.nhan
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp)).background(vach.copy(alpha = 0.13f))
        .drawBehind { drawRect(vach, size = androidx.compose.ui.geometry.Size(3.dp.toPx(), size.height)) }
        .padding(start = 11.dp, end = 8.dp, top = 6.dp, bottom = 6.dp)) {
        Text(chu, style = Chu.phu.copy(fontSize = 12.5.sp, color = Mau.muc, lineHeight = 19.sp))
        kem.forEach { KemTheo(it) }
    }
}

@Composable
private fun KemTheo(chu: String) {
    Row(Modifier.padding(top = 6.dp).clip(RoundedCornerShape(8.dp)).background(Mau.mat).border(1.dp, Mau.vien, RoundedCornerShape(8.dp))
        .padding(horizontal = 9.dp, vertical = 4.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Icon24(R.drawable.ic_tia, Mau.nhan, 14.dp)
        Text(chu.replaceFirstChar { it.uppercase() }, style = Chu.phu.copy(fontSize = 12.sp, fontWeight = FontWeight.Medium, color = Mau.muc))
    }
}

@Composable
private fun OHoi(tk: MoHinhTaiKhoan) {
    val duoc = tk.cauHoi.trim().length >= 3 && !tk.dangHoi
    val quanLy = LocalFocusManager.current
    val gui = { if (duoc) { quanLy.clearFocus(); tk.hoi() } }      // gửi xong cất bàn phím, nhường chỗ cho câu trả lời
    Row(Modifier.fillMaxWidth().padding(start = 12.dp, end = 12.dp, top = 4.dp, bottom = 10.dp).height(58.dp).kinh(20.dp)
        .padding(start = 16.dp, end = 7.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Box(Modifier.weight(1f)) {
            if (tk.cauHoi.isEmpty()) Text("Hỏi về luật giao thông…", style = Chu.than, color = Mau.mucMo, maxLines = 1)
            BasicTextField(tk.cauHoi, { tk.cauHoi = it.take(300) }, Modifier.fillMaxWidth(), singleLine = true,
                textStyle = Chu.than.copy(color = Mau.muc), cursorBrush = SolidColor(Mau.nhan),
                // Tắt tự sửa như ô tìm chỗ: bàn phím tiếng Anh sửa "xe may di vao" thành "we may do vao" (thử trên máy ảo 23/12).
                keyboardOptions = KeyboardOptions(imeAction = ImeAction.Send, autoCorrectEnabled = false), keyboardActions = KeyboardActions(onSend = { gui() }))
        }
        Box(Modifier.size(44.dp).nhanDuoc(duoc) { gui() }.clip(RoundedCornerShape(15.dp)).background(if (duoc) Mau.nhan else Mau.vien2),
            contentAlignment = Alignment.Center) { Icon24(R.drawable.ic_gui, if (duoc) Mau.trenNhan else Mau.mucMo, 20.dp) }
    }
}

/** Màn 12: tấm căn cứ — nguyên văn đoạn luật, dòng liên quan được tô, kèm chế tài "kèm theo" (trừ điểm, tước bằng…). */
@Composable
private fun TamCanCu(tk: MoHinhTaiKhoan) {
    val ctx = LocalContext.current
    val mo = tk.nguonMo
    // Giữ nội dung lúc tấm đang trượt xuống.
    val giu = remember { arrayOfNulls<Pair<NguonLuat, String>>(1) }
    if (mo != null) giu[0] = mo
    val (n, cau) = giu[0] ?: return
    TamKeo(mo != null, { tk.nguonMo = null }) {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Box(Modifier.size(28.dp).clip(RoundedCornerShape(8.dp)).background(Mau.nhan), contentAlignment = Alignment.Center) {
                Text("${n.so}", style = Chu.thanVua.copy(fontSize = 13.sp, fontWeight = FontWeight.SemiBold), color = Mau.trenNhan)
            }
            Text("Căn cứ pháp luật".uppercase(), style = Chu.nhan, color = Mau.mucPhu)
        }
        Spacer(Modifier.height(10.dp))
        Text(n.trichDan, style = Chu.tieuDe.copy(fontSize = 17.sp, lineHeight = 23.sp), color = Mau.muc)
        Row(Modifier.padding(top = 8.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
            n.hieuLucTu?.let { TheNho("Hiệu lực từ ${MoHinhTaiKhoan.ngayVn(it)}") }
            if (n.biSua) TheNho("Đã bị sửa đổi", nen = Mau.ketNhat, mauChu = Mau.chuKet)
            if (n.suaCho != null) TheNho("Sửa đổi đoạn [${n.suaCho}]", nen = Mau.nhanNhat, mauChu = Mau.nhanDam)
        }
        val dong = remember(n) { n.noiDung.split('\n') }
        val sang = remember(n, cau) { DongLuat.lienQuan(dong, cau).toSet() }
        val kem = remember(n) { n.kemTheo.groupBy({ it.first }, { it.second }) }
        SelectionContainer {
            Column(Modifier.padding(top = 12.dp).fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(Mau.nen).padding(14.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)) {
                dong.forEachIndexed { i, d ->
                    if (i in sang) DongSang(d, kem[i].orEmpty())
                    else Column {
                        Text(d, style = Chu.phu.copy(fontSize = 13.5.sp, color = Mau.muc, lineHeight = 21.sp))
                        kem[i].orEmpty().forEach { KemTheo(it) }
                    }
                }
            }
        }
        if (sang.isNotEmpty()) Text("Dòng tô sáng: dòng có nhiều chữ trùng câu hỏi nhất, chỉ để dễ tìm.", style = Chu.chuThich,
            modifier = Modifier.padding(top = 8.dp))
        n.url?.let { u ->
            Spacer(Modifier.height(12.dp))
            Row(Modifier.fillMaxWidth().nhanDuoc { runCatching { ctx.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(u))) } }
                .clip(RoundedCornerShape(14.dp)).border(1.5.dp, Mau.vien2, RoundedCornerShape(14.dp)).padding(horizontal = 14.dp, vertical = 12.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Icon24(R.drawable.ic_sach, Mau.nhan, 18.dp)
                Column(Modifier.weight(1f)) {
                    Text("Mở văn bản gốc", style = Chu.thanVua.copy(fontSize = 14.sp), color = Mau.muc)
                    Text(Uri.parse(u).host ?: u, style = Chu.chuThich, maxLines = 1)
                }
                Icon24(R.drawable.ic_phai, Mau.mucMo, 18.dp)
            }
        }
        LuuY("Thông tin tham khảo, trích từ văn bản pháp luật đã thu thập; không thay cho tư vấn pháp lý.")
    }
}

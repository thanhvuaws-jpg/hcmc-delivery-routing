package vn.neket.app.giao_dien

import androidx.annotation.DrawableRes
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.tween
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.spring
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateMapOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.CornerRadius
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathEffect
import androidx.compose.ui.graphics.PathMeasure
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.layout.onPlaced
import androidx.compose.ui.layout.positionInParent
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import vn.neket.app.MoHinhManHinh
import vn.neket.app.R
import vn.neket.app.du_lieu.ChuyenDaDi
import vn.neket.app.du_lieu.tomTat
import java.time.LocalDate

// ───────────────── Tab Chuyến đi (màn 16, giao diện 0.3) + các dòng cài đặt dùng chung cho tab Tài khoản ─────────────────

/** Dải nền sau thanh trạng thái: cuộn danh sách thì chữ không chạy đè lên giờ và pin. */
@Composable
internal fun DaiTrangThai() = Box(Modifier.fillMaxWidth().background(Mau.nen.copy(alpha = 0.95f)).statusBarsPadding())

@Composable
internal fun NhanNhom(chu: String) = Text(chu.uppercase(), style = Chu.nhan.copy(fontSize = 11.5.sp, letterSpacing = 0.07.em),
    color = Mau.mucMo, modifier = Modifier.padding(start = 4.dp, bottom = 8.dp))

@Composable
internal fun Khung(noiDung: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.fillMaxWidth().shadow(3.dp, RoundedCornerShape(22.dp)).clip(RoundedCornerShape(22.dp)).background(Mau.mat)
        .padding(horizontal = 2.dp, vertical = 2.dp), content = noiDung)
}

@Composable
internal fun Ke() = Box(Modifier.fillMaxWidth().height(1.dp).background(Mau.vien))

/** Nút "Xóa" hỏi lại ngay tại chỗ (không dùng hộp thoại mặc định): bấm lần 1 đổi chữ, bấm lần 2 trong 4 giây mới xóa. */
@Composable
internal fun NutXoa(chuHoi: String, coChu: Boolean = true, @DrawableRes icon: Int = R.drawable.ic_thung_rac, chu: String = "Xóa", xoa: () -> Unit) {
    var hoi by remember { mutableStateOf(false) }
    LaunchedEffect(hoi) { if (hoi) { delay(4000); hoi = false } }
    Row(Modifier.height(34.dp).clip(RoundedCornerShape(11.dp)).background(if (hoi) Mau.ketNhat else Mau.mat)
        .border(1.5.dp, if (hoi) Mau.ket.copy(alpha = 0.4f) else Mau.vien2, RoundedCornerShape(11.dp))
        .bamDuoc(if (hoi) Tieng.TAT else Tieng.CHAM) { if (hoi) { hoi = false; xoa() } else hoi = true }.padding(horizontal = 12.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Icon24(icon, if (hoi) Mau.chuKet else Mau.mucPhu, 16.dp)
        if (coChu || hoi) Text(if (hoi) chuHoi else chu, style = Chu.phu.copy(fontWeight = FontWeight.Medium),
            color = if (hoi) Mau.chuKet else Mau.muc, maxLines = 1)
    }
}

private fun ngayChu(ngay: String): String {
    val d = runCatching { LocalDate.parse(ngay) }.getOrNull() ?: return ngay
    val nhan = when (d) { LocalDate.now() -> "Hôm nay · "; LocalDate.now().minusDays(1) -> "Hôm qua · "; else -> "" }
    return nhan + "%02d/%02d".format(d.dayOfMonth, d.monthValue)
}

/** Màn 16 (tab "Chuyến đi"): thẻ từng chuyến có tuyến thu nhỏ tự vẽ dần, giờ đi thật so với dự kiến. */
@Composable
fun ManLichSu(vm: MoHinhManHinh) {
    val ds = vm.lichSu.toList()
    LazyColumn(Modifier.fillMaxSize().background(Mau.nen), contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 16.dp, bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)) {
        item { Spacer(Modifier.statusBarsPadding()) }
        item {
            Column(Modifier.hienLen(0)) {
                Text("Chuyến đi", style = Chu.tieuDeLon, color = Mau.muc)
                Text("Chỉ lưu trên máy này, tối đa ${MoHinhManHinh.LICH_SU_TOI_DA} chuyến.", style = Chu.phu, modifier = Modifier.padding(top = 6.dp))
            }
        }
        if (ds.isNotEmpty()) item {
            val t = tomTat(ds)
            Row(Modifier.hienLen(60), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf(Triple("Chuyến", t.soChuyen.toDouble(), 0), Triple("Km đã đi", t.km, 1), Triple("Tìm lại / đổi", (t.timLai + t.doi).toDouble(), 0))
                    .forEach { (k, v, so) ->
                        Column(Modifier.weight(1f).shadow(3.dp, RoundedCornerShape(16.dp)).clip(RoundedCornerShape(16.dp)).background(Mau.mat)
                            .padding(horizontal = 12.dp, vertical = 10.dp)) {
                            Text(k, style = Chu.chuThich, maxLines = 1)
                            SoChay(v, Chu.soLon.copy(fontSize = 20.sp), Mau.muc, chuSo = so)
                        }
                    }
            }
        }
        ds.groupBy { it.ngay }.entries.forEachIndexed { k, (ngay, nhom) ->
            item(key = ngay) {
                Column(Modifier.hienLen(100 + 60 * k.coerceAtMost(4)), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                    NhanNhom(ngayChu(ngay))
                    nhom.forEach { c -> TheChuyen(c) { vm.diLai(c) } }
                }
            }
        }
        item {
            if (ds.isEmpty()) {
                val vienDut = Mau.vien2
                Column(Modifier.hienLen(120).fillMaxWidth().drawBehind {
                    drawRoundRect(vienDut, style = Stroke(1.5.dp.toPx(), pathEffect = PathEffect.dashPathEffect(floatArrayOf(10f, 8f))),
                        cornerRadius = CornerRadius(22.dp.toPx()))
                }.padding(horizontal = 18.dp, vertical = 24.dp), horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Box(Modifier.size(44.dp).clip(RoundedCornerShape(14.dp)).background(Mau.mat), contentAlignment = Alignment.Center) {
                        Icon24(R.drawable.ic_chuyen, Mau.mucPhu, 22.dp)
                    }
                    Text("Các chuyến sẽ hiện ở đây", style = Chu.thanVua.copy(fontWeight = FontWeight.SemiBold), color = Mau.muc)
                    Text("Đi xong một chuyến (GPS hoặc xe ảo): giờ đi, tuyến, thời gian đi thật so với dự kiến, số lần tìm lại / đổi đường.",
                        style = Chu.phu, textAlign = TextAlign.Center)
                }
            } else {
                Text("“Dự kiến” là giờ đến app báo lúc bấm Bắt đầu đi; so với thời gian đi thật để xem app đoán đúng tới đâu. " +
                    "Bấm một chuyến để đi lại tới đó.", style = Chu.chuThich, modifier = Modifier.padding(horizontal = 4.dp))
                Spacer(Modifier.height(12.dp))
                Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
                    NutXoa("Bấm lần nữa để xóa ${ds.size} chuyến") { vm.xoaLichSu() }
                }
            }
        }
    }
}

@Composable
private fun TheChuyen(c: ChuyenDaDi, onClick: () -> Unit) {
    val lech = c.phutDi - c.phutDuKien
    Column(Modifier.fillMaxWidth().nhanDuoc(onClick = onClick).shadow(6.dp, RoundedCornerShape(22.dp)).clip(RoundedCornerShape(22.dp))
        .background(Mau.mat).padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Text(((if (c.gps) "GPS" else "Chạy thử") + " · " + c.batDau.drop(11)).uppercase(), style = Chu.nhan, color = Mau.mucPhu)
            when {
                !c.xong -> TheNho("Dừng giữa đường")
                kotlin.math.abs(lech) < 0.05 -> TheNho("Đúng dự kiến", nen = Mau.nhanNhat, mauChu = Mau.nhan)
                else -> TheNho("Lệch " + (if (lech > 0) "+" else "−") + soVn(kotlin.math.abs(lech)) + " phút", nen = Mau.nhanNhat, mauChu = Mau.nhan)
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Column(Modifier.padding(top = 4.dp), horizontalAlignment = Alignment.CenterHorizontally) {
                Box(Modifier.size(10.dp).clip(CircleShape).border(2.5.dp, Mau.nhan, CircleShape))
                Box(Modifier.width(2.dp).height(18.dp).background(Mau.vien2))
                Box(Modifier.size(10.dp).clip(RoundedCornerShape(3.dp)).background(Mau.muc))
            }
            Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text(sachTen(c.tenDi), style = Chu.thanVua.copy(fontSize = 14.sp), color = Mau.muc, maxLines = 1, overflow = TextOverflow.Ellipsis)
                Text(sachTen(c.tenDen), style = Chu.thanVua.copy(fontSize = 14.sp), color = Mau.muc, maxLines = 1, overflow = TextOverflow.Ellipsis)
            }
        }
        if (c.hinh.size >= 2) TuyenNho(c.hinh)
        Row(horizontalArrangement = Arrangement.spacedBy(18.dp), verticalAlignment = Alignment.Bottom) {
            listOf(soVn(c.phutDi) to "phút", soVn(c.km) to "km").forEach { (so, dv) ->
                Row(verticalAlignment = Alignment.Bottom) {
                    Text(so, style = Chu.soLon.copy(fontSize = 20.sp), color = Mau.muc)
                    Text(" $dv", style = Chu.phu, modifier = Modifier.padding(bottom = 2.dp))
                }
            }
            if (c.xong) Text("dự kiến ${soVn(c.phutDuKien)} phút", style = Chu.chuThich, modifier = Modifier.padding(bottom = 3.dp))
        }
        if (c.soLanTimLai + c.soLanDoi > 0) Text("Tìm lại tuyến ${c.soLanTimLai} lần · đổi đường ${c.soLanDoi} lần", style = Chu.chuThich)
    }
}

/** Tuyến thu nhỏ: chuẩn hóa toạ độ vào khung, vẽ dần (1,7 s) — không dùng nền bản đồ / dữ liệu TomTom. */
@Composable
private fun TuyenNho(hinh: List<Pair<Double, Double>>) {
    val giam = giamChuyenDong()
    val t = remember { Animatable(if (giam) 1f else 0f) }
    LaunchedEffect(Unit) { t.animateTo(1f, tween(1700, easing = EM)) }
    val nhan = Mau.nhan; val muc = Mau.muc; val mat = Mau.mat
    Canvas(Modifier.fillMaxWidth().height(70.dp).clip(RoundedCornerShape(14.dp)).background(Mau.nen)) {
        val vi = hinh.map { it.first }; val kinh = hinh.map { it.second }
        val cosv = kotlin.math.cos(Math.toRadians(vi.average()))
        val x0 = kinh.min(); val x1 = kinh.max(); val y0 = vi.min(); val y1 = vi.max()
        val rong = ((x1 - x0) * cosv).coerceAtLeast(1e-6); val cao = (y1 - y0).coerceAtLeast(1e-6)
        val le = 14.dp.toPx()
        val k = minOf((size.width - 2 * le) / rong, (size.height - 2 * le) / cao)
        val dx = (size.width - rong * k) / 2; val dy = (size.height - cao * k) / 2
        fun diem(p: Pair<Double, Double>) = Offset((dx + (p.second - x0) * cosv * k).toFloat(), (dy + (y1 - p.first) * k).toFloat())
        val duong = Path().apply { hinh.forEachIndexed { i, p -> val o = diem(p); if (i == 0) moveTo(o.x, o.y) else lineTo(o.x, o.y) } }
        val pm = PathMeasure().apply { setPath(duong, false) }
        val phan = Path(); pm.getSegment(0f, pm.length * t.value, phan, true)
        drawPath(phan, nhan, style = Stroke(3.5.dp.toPx(), cap = StrokeCap.Round, join = StrokeJoin.Round))
        val a = diem(hinh.first()); val b = diem(hinh.last())
        drawCircle(mat, 5.dp.toPx(), a); drawCircle(nhan, 5.dp.toPx(), a, style = Stroke(2.5.dp.toPx()))
        drawRoundRect(muc, Offset(b.x - 4.5.dp.toPx(), b.y - 4.5.dp.toPx()), Size(9.dp.toPx(), 9.dp.toPx()), CornerRadius(2.5.dp.toPx()))
    }
}

// ───────────────────────── Dòng cài đặt ─────────────────────────

@Composable
internal fun DongCaiDat(tieu: String, phu: String, phai: @Composable () -> Unit) {
    Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Column(Modifier.weight(1f)) {
            Text(tieu, style = Chu.thanVua.copy(fontSize = 14.5.sp), color = Mau.muc)
            Text(phu, style = Chu.chuThich, modifier = Modifier.padding(top = 2.dp))
        }
        phai()
    }
}

/** Công tắc (QĐ-071): cục tròn trượt có nảy, nền đổi màu dần, nhấn giữ thì cục tròn bè ra; tiếng bật / tắt khác nhau. */
@Composable
internal fun CongTac(bat: Boolean, doi: (Boolean) -> Unit) {
    val v = LocalView.current
    val nguon = remember { MutableInteractionSource() }
    val an by nguon.collectIsPressedAsState()
    val x by animateDpAsState(if (bat) 18.dp else 0.dp, spring(dampingRatio = 0.55f, stiffness = 700f), label = "x")
    val rong by animateDpAsState(if (an) 27.dp else 22.dp, spring(dampingRatio = 0.6f, stiffness = 800f), label = "rong")
    val nen by animateColorAsState(if (bat) Mau.nhan else Mau.vien2, tween(240, easing = EM), label = "nen")
    Box(Modifier.width(46.dp).height(28.dp).clip(RoundedCornerShape(14.dp)).background(nen)
        .clickable(nguon, null) { doi(!bat); PhanHoi.phat(if (bat) Tieng.TAT else Tieng.BAT, v) }.padding(3.dp)) {
        // Đang bật thì giữ mép phải cục tròn sát mép, bè ra về bên trái.
        Box(Modifier.offset(x = if (bat) x - (rong - 22.dp) else x).width(rong).height(22.dp)
            .shadow(2.dp, RoundedCornerShape(11.dp)).clip(RoundedCornerShape(11.dp)).background(Color.White))
    }
}

/** Ô chọn nhỏ (QĐ-071): nền trắng trượt theo lựa chọn (đo vị trí từng chữ), chữ đổi màu dần, tiếng "tích". */
@Composable
internal fun <T> ChonNho(cac: List<Pair<T, String>>, dang: T, chon: (T) -> Unit) {
    val viTri = remember { mutableStateMapOf<Int, Pair<Float, Float>>() }
    val k = cac.indexOfFirst { it.first == dang }.coerceAtLeast(0)
    val x = remember { Animatable(0f) }
    val w = remember { Animatable(0f) }
    val dich = viTri[k]
    LaunchedEffect(dich) {
        val (x0, w0) = dich ?: return@LaunchedEffect
        if (w.value == 0f) { x.snapTo(x0); w.snapTo(w0); return@LaunchedEffect }
        launch { x.animateTo(x0, spring(dampingRatio = 0.72f, stiffness = 520f)) }
        w.animateTo(w0, spring(dampingRatio = 0.72f, stiffness = 520f))
    }
    val mat = Mau.mat
    val bong = Mau.muc.copy(alpha = 0.10f)
    Row(Modifier.clip(RoundedCornerShape(11.dp)).background(Mau.nen).padding(3.dp)
        .drawBehind {
            if (w.value > 0f) {
                val r = CornerRadius(9.dp.toPx())
                drawRoundRect(bong, Offset(x.value, 1.dp.toPx()), Size(w.value, size.height), r)
                drawRoundRect(mat, Offset(x.value, 0f), Size(w.value, size.height), r)
            }
        }, horizontalArrangement = Arrangement.spacedBy(3.dp)) {
        cac.forEachIndexed { i, (gt, chu) ->
            val bat = gt == dang
            val mau by animateColorAsState(if (bat) Mau.muc else Mau.mucPhu, tween(220), label = "mau")
            Text(chu, style = Chu.phu.copy(fontSize = 12.5.sp, fontWeight = if (bat) FontWeight.SemiBold else FontWeight.Normal),
                color = mau, maxLines = 1,
                modifier = Modifier.onPlaced { viTri[i] = it.positionInParent().x to it.size.width.toFloat() }
                    .clip(RoundedCornerShape(9.dp)).bamDuoc(if (bat) null else Tieng.TICH) { chon(gt) }
                    .padding(horizontal = 10.dp, vertical = 6.dp))
        }
    }
}

@Composable
internal fun NutNho(chu: String, @DrawableRes icon: Int? = null, onClick: () -> Unit) {
    Row(Modifier.height(34.dp).clip(RoundedCornerShape(11.dp)).background(Mau.mat).border(1.5.dp, Mau.vien2, RoundedCornerShape(11.dp))
        .bamDuoc(onClick).padding(horizontal = 12.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        if (icon != null) Icon24(icon, Mau.mucPhu, 16.dp)
        Text(chu, style = Chu.phu.copy(fontWeight = FontWeight.Medium), color = Mau.muc, maxLines = 1)
    }
}

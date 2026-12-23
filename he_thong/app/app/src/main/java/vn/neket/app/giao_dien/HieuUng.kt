package vn.neket.app.giao_dien

import android.provider.Settings
import androidx.activity.compose.BackHandler
import androidx.annotation.DrawableRes
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.animateColorAsState
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.CubicBezierEasing
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.Spring
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.interaction.collectIsFocusedAsState
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxScope
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.FocusDirection
import androidx.compose.ui.platform.LocalFocusManager
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.text.input.VisualTransformation
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import vn.neket.app.R
import kotlin.math.PI
import kotlin.math.sin

// ───────────── Chuyển động giao diện 0.3 (QĐ-069): vào màn, lò xo, số chạy, vòng lượt, chấm đang gõ, khung xương ─────────────
// Máy tắt hiệu ứng (Tùy chọn nhà phát triển → tỉ lệ hoạt ảnh = 0, hoặc trợ năng "Xóa hiệu ứng") thì mọi thứ đứng yên ở trạng thái cuối.

val EM = CubicBezierEasing(0.2f, 0.8f, 0.2f, 1f)

@Composable
fun giamChuyenDong(): Boolean {
    val ctx = LocalContext.current
    return remember { Settings.Global.getFloat(ctx.contentResolver, Settings.Global.ANIMATOR_DURATION_SCALE, 1f) == 0f }
}

/** Trượt lên + hiện dần khi khối xuất hiện (0,6 s). tre: độ trễ (ms) để các khối hiện so le 60–120 ms. */
fun Modifier.hienLen(tre: Int = 0, khoang: Dp = 18.dp): Modifier = composed {
    val giam = giamChuyenDong()
    var bat by remember { mutableStateOf(giam) }
    LaunchedEffect(Unit) { bat = true }
    val t by animateFloatAsState(if (bat) 1f else 0f, tween(if (giam) 0 else 600, delayMillis = if (giam) 0 else tre, easing = EM), label = "hienLen")
    val px = with(LocalDensity.current) { khoang.toPx() }
    graphicsLayer { alpha = t; translationY = (1f - t) * px }
}

/** Bấm được + lún 5 % khi đang nhấn, buông ra thì nảy lại (nút, thẻ, chip) + tiếng [tieng] + rung nhẹ (QĐ-071). */
fun Modifier.nhanDuoc(bat: Boolean = true, tieng: Tieng? = Tieng.CHAM, onClick: () -> Unit): Modifier = composed {
    val v = LocalView.current
    val nguon = remember { MutableInteractionSource() }
    val an by nguon.collectIsPressedAsState()
    val s by animateFloatAsState(if (an && bat) 0.95f else 1f,
        if (an) tween(110, easing = EM) else spring(dampingRatio = 0.42f, stiffness = 650f), label = "nhan")
    graphicsLayer { scaleX = s; scaleY = s }.clickable(nguon, null, enabled = bat) { tieng?.let { PhanHoi.phat(it, v) }; onClick() }
}

/** Thẻ "kính" nổi trên bản đồ: mặt trong mờ + viền sáng + bóng. */
fun Modifier.kinh(bo: Dp = 20.dp, bong: Dp = 12.dp): Modifier = composed {
    val hinh = RoundedCornerShape(bo)
    shadow(bong, hinh, ambientColor = Color(0xFF14213D), spotColor = Color(0x4014213D)).clip(hinh)
        .background(Mau.kinh).border(1.dp, Mau.vienKinh, hinh)
}

/** Số đếm chạy tới giá trị (0,9 s); đổi giá trị thì chạy từ số cũ sang số mới. */
@Composable
fun SoChay(gt: Double, style: TextStyle, mau: Color, modifier: Modifier = Modifier, chuSo: Int = 1, duoi: String = "") {
    val giam = giamChuyenDong()
    val a = remember { Animatable(if (giam) gt.toFloat() else 0f) }
    LaunchedEffect(gt) { if (giam) a.snapTo(gt.toFloat()) else a.animateTo(gt.toFloat(), tween(900, easing = EM)) }
    Text(soVn(a.value.toDouble(), chuSo) + duoi, style = style, color = mau, modifier = modifier, maxLines = 1)
}

/** Vòng lượt: nền xám, phần đã có tô màu, tự lấp đầy (1,1 s). */
@Composable
fun VongLuot(tyLe: Float, co: Dp, net: Dp = co / 9, mau: Brush = SolidColor(Mau.nhan), noiDung: @Composable BoxScope.() -> Unit = {}) {
    val giam = giamChuyenDong()
    val dich = tyLe.coerceIn(0f, 1f)
    val a = remember { Animatable(if (giam) dich else 0f) }
    LaunchedEffect(dich) { if (giam) a.snapTo(dich) else a.animateTo(dich, tween(1100, easing = EM)) }
    val nenV = Mau.vien
    Box(Modifier.size(co).drawBehind {
        val w = net.toPx()
        val o = Offset(w / 2, w / 2)
        val s = Size(size.width - w, size.height - w)
        drawArc(nenV, 0f, 360f, false, o, s, style = Stroke(w))
        if (a.value > 0.002f) drawArc(mau, -90f, 360f * a.value, false, o, s, style = Stroke(w, cap = StrokeCap.Round))
    }, contentAlignment = Alignment.Center, content = noiDung)
}

/** Ba chấm nhảy khi trợ lý đang soạn câu trả lời. */
@Composable
fun ChamGo(mau: Color = Mau.mucMo) {
    val giam = giamChuyenDong()
    val t = rememberInfiniteTransition(label = "go")
    val p by t.animateFloat(0f, 1f, infiniteRepeatable(tween(1200, easing = LinearEasing)), label = "p")
    Row(Modifier.padding(vertical = 6.dp, horizontal = 2.dp), horizontalArrangement = Arrangement.spacedBy(5.dp)) {
        repeat(3) { i ->
            val k = if (giam) 0f else ((p - i * 0.125f + 1f) % 1f).let { if (it < 0.3f) sin(it / 0.3f * PI).toFloat() else 0f }
            Box(Modifier.size(7.dp).graphicsLayer { translationY = -5.dp.toPx() * k; alpha = 0.45f + 0.55f * k }
                .clip(CircleShape).background(mau))
        }
    }
}

/** Khung xương khi đang nạp: dải sáng lướt qua (đứng yên nếu máy tắt hiệu ứng). */
@Composable
fun KhungXuong(modifier: Modifier, bo: Dp = 10.dp) {
    val giam = giamChuyenDong()
    val t = rememberInfiniteTransition(label = "xuong")
    val x by t.animateFloat(-0.6f, 1.6f, infiniteRepeatable(tween(1300, easing = LinearEasing)), label = "x")
    val nen = Mau.vien
    val sang = Mau.nen
    Box(modifier.clip(RoundedCornerShape(bo)).drawBehind {
        if (giam) drawRect(nen)
        else drawRect(Brush.linearGradient(listOf(nen, sang, nen),
            start = Offset(size.width * (x - 0.4f), 0f), end = Offset(size.width * (x + 0.4f), 0f)))
    })
}

/** Nhãn PRO tím–xanh. */
@Composable
fun NhanPro(lon: Boolean = false) {
    Row(Modifier.height(if (lon) 34.dp else 22.dp).clip(RoundedCornerShape(if (lon) 11.dp else 7.dp)).background(Mau.pro)
        .padding(horizontal = if (lon) 14.dp else 8.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        Icon24(R.drawable.ic_tia, Color.White, if (lon) 16.dp else 12.dp)
        Text("PRO", style = TextStyle(fontFamily = Lexend, fontWeight = FontWeight.SemiBold, fontSize = if (lon) 15.sp else 11.sp,
            letterSpacing = 0.09.em), color = Color.White)
    }
}

/** Ảnh đại diện; tài khoản Pro có vòng sáng tím–xanh quay chậm quanh ảnh. */
@Composable
fun DaiDien(pro: Boolean, co: Dp = 40.dp, onClick: (() -> Unit)? = null) {
    val giam = giamChuyenDong()
    val t = rememberInfiniteTransition(label = "vong")
    val goc by t.animateFloat(0f, 360f, infiniteRepeatable(tween(5000, easing = LinearEasing)), label = "goc")
    Box(Modifier.size(co + 6.dp).then(if (onClick != null) Modifier.nhanDuoc(onClick = onClick).semantics { contentDescription = "Tài khoản" } else Modifier),
        contentAlignment = Alignment.Center) {
        if (pro) {
            Box(Modifier.size(co + 6.dp).graphicsLayer { rotationZ = if (giam) 0f else goc }.clip(CircleShape)
                .background(Brush.sweepGradient(listOf(Mau.proA, Mau.proB, Color(0xFFA9C2FF), Mau.proA))))
            Box(Modifier.size(co + 2.dp).clip(CircleShape).background(Mau.mat))
        }
        Box(Modifier.size(co).clip(CircleShape).background(Mau.nhanNhat), contentAlignment = Alignment.Center) {
            Icon24(R.drawable.ic_nguoi, Mau.nhan, co * 0.45f)
        }
    }
}

/** Phân đoạn có viên chọn trượt theo lò xo (Bây giờ / 15 / 30 / 60; AI / Tra cứu…). */
@Composable
fun <T> PhanDoan(cac: List<Pair<T, String>>, dang: T, modifier: Modifier = Modifier, cao: Dp = 36.dp,
                 icon: (T) -> Int? = { null }, chon: (T) -> Unit) {
    val k = cac.indexOfFirst { it.first == dang }.coerceAtLeast(0)
    BoxWithConstraints(modifier.clip(RoundedCornerShape(13.dp)).background(Mau.nen).padding(3.dp)) {
        val w = maxWidth / cac.size
        val x by animateDpAsState(w * k, spring(dampingRatio = 0.78f, stiffness = Spring.StiffnessMediumLow), label = "vien")
        Box(Modifier.offset(x = x).width(w).height(cao).shadow(3.dp, RoundedCornerShape(10.dp)).clip(RoundedCornerShape(10.dp))
            .background(Mau.mat))
        Row(Modifier.fillMaxWidth()) {
            cac.forEach { (gt, chu) ->
                val bat = gt == dang
                val mau by animateColorAsState(if (bat) Mau.muc else Mau.mucPhu, tween(250), label = "mau")
                Row(Modifier.weight(1f).height(cao).clip(RoundedCornerShape(10.dp)).bamDuoc(if (bat) null else Tieng.TICH) { chon(gt) },
                    horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically) {
                    icon(gt)?.let { Icon24(it, mau, 16.dp); Spacer(Modifier.width(5.dp)) }
                    Text(chu, style = Chu.thanVua.copy(fontSize = 13.sp, fontWeight = if (bat) FontWeight.SemiBold else FontWeight.Medium),
                        color = mau, maxLines = 1)
                }
            }
        }
    }
}

/** Ô nhập tự vẽ: viền sáng lên khi đang gõ, có tiền tố (+84) hoặc icon, nút hiện / ẩn mật khẩu. */
@Composable
fun ONhap(gt: String, doi: (String) -> Unit, goiY: String, modifier: Modifier = Modifier, dauSo: String? = null,
          @DrawableRes icon: Int? = null, matKhau: Boolean = false, kieu: KeyboardType = KeyboardType.Text,
          xong: ImeAction = ImeAction.Next, loi: Boolean = false, tuFocus: Boolean = false, onXong: () -> Unit = {}) {
    val nguon = remember { MutableInteractionSource() }
    val dangGo by nguon.collectIsFocusedAsState()
    var hien by remember { mutableStateOf(false) }
    val focus = remember { FocusRequester() }
    val quanLy = LocalFocusManager.current
    // Chỉ xét lúc ô vừa hiện ra. Viết `if (tuFocus) LaunchedEffect(Unit)` thì khi điều kiện đổi giữa chừng (vd ô mật khẩu
    // `tuFocus = sdt.isNotEmpty()`), hiệu ứng mới vào cây và giật con trỏ khỏi ô đang gõ (13/12: gõ "9" là nhảy sang mật khẩu).
    val tuFocusLucDau = remember { tuFocus }
    LaunchedEffect(Unit) { if (tuFocusLucDau) runCatching { focus.requestFocus() } }
    val vienMau by animateColorAsState(when { loi -> Mau.ket; dangGo -> Mau.nhan; else -> Mau.vien2 }, tween(200), label = "vien")
    val sang by animateFloatAsState(if (dangGo || loi) 1f else 0f, tween(200), label = "sang")
    val hinh = RoundedCornerShape(17.dp)
    BasicTextField(
        gt, doi, modifier.fillMaxWidth().focusRequester(focus), singleLine = true, interactionSource = nguon,
        textStyle = Chu.than.copy(fontSize = 16.sp, color = Mau.muc, letterSpacing = 0.02.em),
        cursorBrush = SolidColor(Mau.nhan),
        visualTransformation = if (matKhau && !hien) PasswordVisualTransformation() else VisualTransformation.None,
        keyboardOptions = KeyboardOptions(keyboardType = kieu, imeAction = xong, autoCorrectEnabled = false),
        // "Tiếp" trên bàn phím: sang ô dưới; "Xong": chạy việc của ô (gửi mã, đăng nhập…).
        keyboardActions = KeyboardActions(onAny = { if (xong == ImeAction.Next) quanLy.moveFocus(FocusDirection.Down) else onXong() }),
        decorationBox = { o ->
            Row(Modifier.fillMaxWidth().height(56.dp)
                .drawBehind {
                    if (sang > 0f) drawRoundRect((if (loi) Color(0xFFD23B2E) else Color(0xFF1846C8)).copy(alpha = 0.16f * sang),
                        topLeft = Offset(-4.dp.toPx(), -4.dp.toPx()), size = Size(size.width + 8.dp.toPx(), size.height + 8.dp.toPx()),
                        cornerRadius = androidx.compose.ui.geometry.CornerRadius(21.dp.toPx()))
                }
                .clip(hinh).background(Mau.mat).border(1.5.dp, vienMau, hinh).padding(horizontal = 14.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                if (dauSo != null) {
                    Text(dauSo, style = Chu.thanVua.copy(fontWeight = FontWeight.SemiBold), color = Mau.muc)
                    Box(Modifier.width(1.dp).height(24.dp).background(Mau.vien))
                }
                if (icon != null) Icon24(icon, Mau.mucMo, 18.dp)
                Box(Modifier.weight(1f)) {
                    if (gt.isEmpty()) Text(goiY, style = Chu.than.copy(fontSize = 16.sp), color = Mau.mucMo, maxLines = 1)
                    o()
                }
                if (matKhau) Box(Modifier.size(36.dp).clip(CircleShape).bamDuoc { hien = !hien }, contentAlignment = Alignment.Center) {
                    Icon24(R.drawable.ic_mat, if (hien) Mau.nhan else Mau.mucMo, 18.dp)
                }
            }
        },
    )
}

/** Ô mã 6 số: từng ô nảy lên khi điền, đủ 6 số thì cả hàng đổi màu. */
@Composable
fun OOtp(gt: String, doi: (String) -> Unit, onDu: () -> Unit) {
    val focus = remember { FocusRequester() }
    LaunchedEffect(Unit) { runCatching { focus.requestFocus() } }
    BasicTextField(gt, { s -> val so = s.filter { it.isDigit() }.take(6); doi(so); if (so.length == 6) onDu() },
        Modifier.fillMaxWidth().focusRequester(focus), singleLine = true,
        textStyle = TextStyle(color = Color.Transparent), cursorBrush = SolidColor(Color.Transparent),
        keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.NumberPassword, imeAction = ImeAction.Done),
        decorationBox = { o ->
            Box {
                Box(Modifier.size(1.dp)) { o() }
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    repeat(6) { i ->
                        val co = i < gt.length
                        val du = gt.length == 6
                        val y by animateDpAsState(if (co && !du) (-3).dp else 0.dp, spring(dampingRatio = 0.45f, stiffness = 500f), label = "y")
                        val vien by animateColorAsState(if (co || i == gt.length) Mau.nhan else Mau.vien2, tween(200), label = "v")
                        Box(Modifier.weight(1f).height(58.dp).offset(y = y).clip(RoundedCornerShape(15.dp))
                            .background(if (du) Mau.nhanNhat else Mau.mat).border(1.5.dp, vien, RoundedCornerShape(15.dp)),
                            contentAlignment = Alignment.Center) {
                            Text(gt.getOrNull(i)?.toString() ?: "", style = Chu.soLon.copy(fontSize = 24.sp), color = Mau.muc,
                                textAlign = TextAlign.Center)
                        }
                    }
                }
            }
        })
}

/** Tấm kéo từ dưới lên theo lò xo, nền phía sau tối đi; bấm ra ngoài hoặc nút Quay lại để đóng. */
@Composable
fun TamKeo(mo: Boolean, dong: () -> Unit, noiDung: @Composable ColumnScope.() -> Unit) {
    BackHandler(enabled = mo) { dong() }
    val cao = LocalConfiguration.current.screenHeightDp.dp * 0.82f
    Box(Modifier.fillMaxSize(), contentAlignment = Alignment.BottomCenter) {
        AnimatedVisibility(mo, enter = fadeIn(tween(300)), exit = fadeOut(tween(250))) {
            Box(Modifier.fillMaxSize().background(Mau.mo).bamDuoc(dong))
        }
        AnimatedVisibility(mo, enter = slideInVertically(spring(dampingRatio = 0.8f, stiffness = 320f)) { it },
            exit = slideOutVertically(tween(260, easing = EM)) { it }) {
            Column(Modifier.fillMaxWidth().heightIn(max = cao)
                .shadow(20.dp, RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp))
                .clip(RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp)).background(Mau.mat)
                .bamDuoc { }                                   // chặn bấm xuyên xuống lớp tối
                .navigationBarsPadding().imePadding().verticalScroll(rememberScrollState())
                .padding(start = 18.dp, end = 18.dp, top = 10.dp, bottom = 22.dp)) {
                Box(Modifier.align(Alignment.CenterHorizontally).size(40.dp, 4.dp).clip(CircleShape).background(Mau.vien2))
                Spacer(Modifier.height(14.dp))
                noiDung()
            }
        }
    }
}

/** Thanh điều hướng 4 mục (ẩn khi đang chọn tuyến / dẫn đường). */
enum class Tab(val ten: String, @DrawableRes val icon: Int) {
    BAN_DO("Bản đồ", R.drawable.ic_ban_do), TRO_LY("Trợ lý", R.drawable.ic_tro_ly),
    CHUYEN_DI("Chuyến đi", R.drawable.ic_chuyen), TAI_KHOAN("Tài khoản", R.drawable.ic_nguoi),
}

@Composable
fun ThanhDieuHuong(dang: Tab, chon: (Tab) -> Unit) {
    Column(Modifier.fillMaxWidth().background(Mau.kinh)) {
        Box(Modifier.fillMaxWidth().height(1.dp).background(Mau.vien.copy(alpha = 0.7f)))
        Row(Modifier.fillMaxWidth().navigationBarsPadding().height(68.dp).padding(horizontal = 8.dp, vertical = 6.dp)) {
            Tab.entries.forEach { t ->
                val bat = t == dang
                val nen by animateColorAsState(if (bat) Mau.nhanNhat else Color.Transparent, tween(350, easing = EM), label = "nen")
                val s by animateFloatAsState(if (bat) 1f else 0.86f, spring(dampingRatio = 0.5f, stiffness = 500f), label = "s")
                val mau by animateColorAsState(if (bat) Mau.nhan else Mau.mucMo, tween(250), label = "mau")
                Column(Modifier.weight(1f).fillMaxHeight().bamDuoc(if (bat) null else Tieng.TICH) { chon(t) }, horizontalAlignment = Alignment.CenterHorizontally,
                    verticalArrangement = Arrangement.spacedBy(4.dp, Alignment.CenterVertically)) {
                    Box(Modifier.size(58.dp, 30.dp).graphicsLayer { scaleX = s; scaleY = s }.clip(RoundedCornerShape(15.dp)).background(nen),
                        contentAlignment = Alignment.Center) { Icon24(t.icon, mau, 22.dp) }
                    Text(t.ten, style = TextStyle(fontFamily = Lexend, fontSize = 11.sp,
                        fontWeight = if (bat) FontWeight.SemiBold else FontWeight.Medium), color = mau, maxLines = 1)
                }
            }
        }
    }
}

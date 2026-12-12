package vn.neket.app.giao_dien

import android.content.Intent
import android.net.Uri
import android.provider.Settings
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.scaleIn
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Brush
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.PathMeasure
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import vn.neket.app.BuildConfig
import vn.neket.app.CheDoNen
import vn.neket.app.ManTk
import vn.neket.app.MoHinhManHinh
import vn.neket.app.MoHinhTaiKhoan
import vn.neket.app.R
import vn.neket.app.du_lieu.ViTriThat

// ───────────────────────── Màn 01–04, 14, 15: vào app, tài khoản, nâng cấp Pro (QĐ-068, QĐ-069) ─────────────────────────

/** Các màn phủ toàn màn hình (đăng ký, OTP, đăng nhập, quên mật khẩu, nâng cấp). Màn chào nằm trên bản đồ. */
@Composable
fun ManTaiKhoanPhu(tk: MoHinhTaiKhoan, man: ManTk? = tk.man) {
    // AnimatedContent truyền man của từng lớp: lớp đang rời đi phải vẽ màn cũ, không đọc tk.man (đã là màn mới).
    when (man) {
        ManTk.CHAO -> ManChao(tk)
        ManTk.DANG_KY -> ManDangKy(tk)
        ManTk.OTP -> ManOtp(tk)
        ManTk.DANG_NHAP -> ManDangNhap(tk)
        ManTk.QUEN_MK -> ManQuenMk(tk)
        ManTk.NANG_CAP -> ManNangCap(tk)
        null -> {}
    }
}

@Composable
private fun NutQuayLai(icon: Int = R.drawable.ic_quay_lai, bam: () -> Unit) {
    Box(Modifier.size(44.dp).nhanDuoc(onClick = bam).clip(RoundedCornerShape(14.dp)).background(Mau.mat)
        .border(1.dp, Mau.vien, RoundedCornerShape(14.dp)), contentAlignment = Alignment.Center) { Icon24(icon, Mau.muc, 20.dp) }
}

@Composable
private fun NhanNho(chu: String) = Text(chu.uppercase(), style = Chu.nhan.copy(letterSpacing = 0.08.em), color = Mau.nhan)

@Composable
private fun NhanO(chu: String) = Text(chu, style = Chu.thanVua.copy(fontSize = 13.sp), color = Mau.mucPhu,
    modifier = Modifier.padding(start = 2.dp, bottom = 8.dp))

@Composable
private fun LienKet(chu: String, bam: () -> Unit) = Text(chu, style = Chu.thanVua.copy(fontSize = 14.sp, fontWeight = FontWeight.SemiBold),
    color = Mau.nhan, modifier = Modifier.clip(RoundedCornerShape(8.dp)).bamDuoc(bam).padding(horizontal = 4.dp, vertical = 6.dp))

@Composable
private fun DongLoi(chu: String?) {
    val v = LocalView.current
    LaunchedEffect(chu) { if (chu != null) PhanHoi.phat(Tieng.LOI, v) }
    AnimatedVisibility(chu != null, enter = fadeIn(tween(200))) {
        Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)).background(Mau.ketNhat).padding(12.dp),
            horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically) {
            Icon24(R.drawable.ic_canh_bao, Mau.ket, 18.dp)
            Text(chu.orEmpty(), style = Chu.phu, color = Mau.chuKet)
        }
    }
}

/** Khung chung các màn biểu mẫu: cuộn được, chừa bàn phím, nút chính dính đáy. */
@Composable
// Dòng lỗi nằm ở phần dính đáy, ngay trên nút: để trong vùng cuộn thì bàn phím mở là che mất (13/12: sai mật khẩu mà
// trông như app không phản hồi).
private fun KhungBieuMau(loi: String?, day: @Composable ColumnScope.() -> Unit, noiDung: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.fillMaxSize().background(Mau.nen).bamDuoc { }.statusBarsPadding().navigationBarsPadding().imePadding()) {
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState()).padding(horizontal = 22.dp, vertical = 14.dp),
            verticalArrangement = Arrangement.spacedBy(22.dp), content = noiDung)
        Column(Modifier.fillMaxWidth().padding(start = 22.dp, end = 22.dp, bottom = 16.dp, top = 6.dp).hienLen(320),
            horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(12.dp)) {
            DongLoi(loi)
            day()
        }
    }
}

private fun doManh(mk: String): Int {
    if (mk.length < 8) return 0
    var d = 1
    if (mk.length >= 12) d++
    if (mk.any { it.isDigit() } && mk.any { it.isLetter() }) d++
    if (mk.any { !it.isLetterOrDigit() } || (mk.any { it.isUpperCase() } && mk.any { it.isLowerCase() })) d++
    return d.coerceAtMost(4)
}

@Composable
private fun ThanhDoManh(mk: String) {
    val d = doManh(mk)
    Row(Modifier.fillMaxWidth().padding(top = 10.dp), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        repeat(4) { i -> Box(Modifier.weight(1f).height(4.dp).clip(RoundedCornerShape(2.dp)).background(if (i < d) Mau.nhan else Mau.vien)) }
    }
    Text("Ít nhất 8 ký tự · độ mạnh: " + listOf("chưa đủ", "yếu", "khá", "mạnh", "rất mạnh")[d], style = Chu.chuThich,
        modifier = Modifier.padding(top = 6.dp))
}

// ── 01 · Chào ──

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun ManChao(tk: MoHinhTaiKhoan) {
    val nen = Mau.nen
    Box(Modifier.fillMaxSize().bamDuoc { }.background(Brush.verticalGradient(0f to nen.copy(alpha = 0.55f), 0.45f to nen.copy(alpha = 0.82f), 1f to nen))) {
        TuyenVeDan(Modifier.fillMaxWidth().statusBarsPadding().height(230.dp))
        Column(Modifier.fillMaxSize().statusBarsPadding().navigationBarsPadding().padding(horizontal = 24.dp, vertical = 18.dp)) {
            Spacer(Modifier.weight(1f))
            val s = remember { Animatable(0.6f) }
            LaunchedEffect(Unit) { s.animateTo(1f, spring(dampingRatio = 0.5f, stiffness = 260f)) }
            Image(painterResource(R.drawable.ic_logo), null, Modifier.size(84.dp).hienLen(0)
                .graphicsLayer { scaleX = s.value; scaleY = s.value })
            Spacer(Modifier.height(18.dp))
            Text("Né Kẹt", style = Chu.tieuDeLon.copy(fontSize = 38.sp, lineHeight = 44.sp), color = Mau.muc, modifier = Modifier.hienLen(200))
            Text("Né đường kẹt, giao hàng đúng giờ ở TP. Hồ Chí Minh", style = Chu.than.copy(fontSize = 16.sp, lineHeight = 23.sp),
                color = Mau.mucPhu, modifier = Modifier.padding(top = 6.dp).hienLen(320))
            FlowRow(Modifier.padding(top = 18.dp).hienLen(450), horizontalArrangement = Arrangement.spacedBy(8.dp),
                verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Chip("Dự báo kẹt 15–60 phút", R.drawable.ic_dong_ho)
                Chip("Dẫn đường xe máy", R.drawable.ic_xe_may)
                Chip("Hỏi luật giao thông", R.drawable.ic_sach)
            }
            Spacer(Modifier.weight(1.2f))
            NutChinh("Tạo tài khoản bằng số điện thoại", Modifier.hienLen(600), icon = R.drawable.ic_dien_thoai) { tk.moMan(ManTk.DANG_KY) }
            Spacer(Modifier.height(10.dp))
            Box(Modifier.fillMaxWidth().height(54.dp).hienLen(680).nhanDuoc { tk.moMan(ManTk.DANG_NHAP) }.clip(RoundedCornerShape(17.dp))
                .background(Mau.nhanNhat), contentAlignment = Alignment.Center) { Text("Đăng nhập", style = Chu.nut, color = Mau.nhan) }
            Box(Modifier.fillMaxWidth().padding(top = 8.dp).hienLen(760), contentAlignment = Alignment.Center) {
                LienKet("Dùng thử, chưa cần tài khoản") { tk.boQuaChao() }
            }
        }
    }
}

/** Đường tuyến tự vẽ dần trên nền bản đồ (trang trí màn chào, 1,7 s). */
@Composable
private fun TuyenVeDan(modifier: Modifier) {
    val giam = giamChuyenDong()
    val t = remember { Animatable(if (giam) 1f else 0f) }
    LaunchedEffect(Unit) { t.animateTo(1f, tween(1700, delayMillis = 300, easing = EM)) }
    val nhan = Mau.nhan
    val mat = Mau.mat
    Canvas(modifier) {
        val w = size.width; val h = size.height
        val p = Path().apply {
            moveTo(w * 0.90f, h * 0.88f)
            cubicTo(w * 0.78f, h * 0.90f, w * 0.68f, h * 0.94f, w * 0.58f, h * 0.96f)
            cubicTo(w * 0.55f, h * 0.70f, w * 0.56f, h * 0.45f, w * 0.60f, h * 0.30f)
            lineTo(w * 0.52f, h * 0.12f)
        }
        val pm = PathMeasure().apply { setPath(p, false) }
        val phan = Path()
        pm.getSegment(0f, pm.length * t.value, phan, true)
        drawPath(phan, nhan.copy(alpha = 0.85f), style = Stroke(6.dp.toPx(), cap = StrokeCap.Round))
        drawCircle(mat, 9.dp.toPx(), Offset(w * 0.90f, h * 0.88f))
        drawCircle(nhan, 6.dp.toPx(), Offset(w * 0.90f, h * 0.88f))
        if (t.value > 0.98f) drawCircle(nhan, 6.dp.toPx(), Offset(w * 0.52f, h * 0.12f))
    }
}

// ── 02 · Đăng ký ──

@Composable
private fun ManDangKy(tk: MoHinhTaiKhoan) {
    KhungBieuMau(tk.loiForm, day = {
        NutChinh(if (tk.dangGui) "Đang gửi mã…" else "Gửi mã xác nhận", bat = !tk.dangGui) { tk.xinMa("dang_ky") }
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("Đã có tài khoản?", style = Chu.phu.copy(fontSize = 14.sp)); LienKet("Đăng nhập") { tk.moMan(ManTk.DANG_NHAP) }
        }
    }) {
        NutQuayLai { tk.dongMan() }
        Column(Modifier.hienLen(0)) {
            NhanNho("Bước 1/2"); Spacer(Modifier.height(8.dp))
            Text("Tạo tài khoản", style = Chu.tieuDeLon, color = Mau.muc)
            Text("Mỗi ngày có 5 câu hỏi AI miễn phí. Tra cứu luật thì không giới hạn.", style = Chu.phu.copy(fontSize = 14.sp, lineHeight = 21.sp),
                modifier = Modifier.padding(top = 8.dp))
        }
        Column(Modifier.hienLen(100)) {
            NhanO("Số điện thoại")
            ONhap(tk.sdt, { tk.sdt = it.filter { c -> c.isDigit() || c == '+' || c == ' ' }.take(16) }, "Số điện thoại của bạn",
                dauSo = "+84", kieu = KeyboardType.Phone, tuFocus = true)
        }
        Column(Modifier.hienLen(180)) {
            NhanO("Mật khẩu")
            ONhap(tk.matKhau, { tk.matKhau = it.take(128) }, "Ít nhất 8 ký tự", icon = R.drawable.ic_khoa, matKhau = true,
                kieu = KeyboardType.Password, xong = ImeAction.Done) { tk.xinMa("dang_ky") }
            ThanhDoManh(tk.matKhau)
        }
        Row(Modifier.hienLen(260).fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(Mau.nhanNhat).padding(14.dp),
            horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Icon24(R.drawable.ic_khien, Mau.nhan, 20.dp)
            Text(buildAnnotatedString {
                append("Mỗi số điện thoại chỉ tạo được "); withStyle(SpanStyle(fontWeight = FontWeight.SemiBold)) { append("một") }
                append(" tài khoản. Bạn sẽ nhận mã 6 số để xác nhận số này là của bạn.")
            }, style = Chu.phu.copy(color = Mau.muc, lineHeight = 19.sp))
        }
    }
}

// ── 03 · OTP ──

@Composable
private fun ManOtp(tk: MoHinhTaiKhoan) {
    val kq = tk.guiMa
    KhungBieuMau(tk.loiForm, day = {
        NutChinh(if (tk.dangGui) "Đang xác nhận…" else "Xác nhận", bat = tk.ma.length == 6 && !tk.dangGui) { tk.xacNhanMa() }
    }) {
        NutQuayLai { tk.dongMan() }
        Column(Modifier.hienLen(0)) {
            NhanNho("Bước 2/2"); Spacer(Modifier.height(8.dp))
            Text(if (tk.mucDich == "dang_ky") "Nhập mã xác nhận" else "Mã đặt lại mật khẩu", style = Chu.tieuDeLon, color = Mau.muc)
            Row(Modifier.padding(top = 6.dp), verticalAlignment = Alignment.CenterVertically) {
                Text(buildAnnotatedString {
                    append("Mã 6 số đã gửi tới ")
                    withStyle(SpanStyle(fontWeight = FontWeight.SemiBold, color = Mau.muc)) { append(kq?.sdtChe ?: "số của bạn") }
                    append(".")
                }, style = Chu.phu.copy(fontSize = 14.sp))
                LienKet("Đổi số") { tk.dongMan() }
            }
        }
        Box(Modifier.hienLen(100)) { OOtp(tk.ma, { tk.ma = it }) { tk.xacNhanMa() } }
        Column(Modifier.hienLen(180), verticalArrangement = Arrangement.spacedBy(14.dp)) {
            kq?.maDemo?.let { m ->
                // Bản demo chưa gửi SMS thật (QĐ-068): mã hiện ngay ở đây, bấm để điền.
                Row(Modifier.nhanDuoc { tk.ma = m; tk.xacNhanMa() }.clip(RoundedCornerShape(12.dp)).background(Mau.proNhat)
                    .border(1.5.dp, Mau.proA.copy(alpha = 0.55f), RoundedCornerShape(12.dp)).padding(horizontal = 12.dp, vertical = 9.dp),
                    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Icon24(R.drawable.ic_sao, Mau.proA, 18.dp)
                    Text(buildAnnotatedString {
                        append("Bản demo, chưa gửi SMS thật · mã ")
                        withStyle(SpanStyle(fontWeight = FontWeight.SemiBold, letterSpacing = 0.14.em)) { append(m.chunked(3).joinToString(" ")) }
                    }, style = Chu.phu.copy(color = Mau.muc))
                }
            }
            if (tk.guiLaiCon > 0) Text(buildAnnotatedString {
                append("Gửi lại mã sau ")
                withStyle(SpanStyle(fontWeight = FontWeight.SemiBold, color = Mau.muc)) { append("%d:%02d".format(tk.guiLaiCon / 60, tk.guiLaiCon % 60)) }
            }, style = Chu.phu.copy(fontSize = 14.sp))
            else Row(verticalAlignment = Alignment.CenterVertically) {
                Text("Chưa nhận được mã?", style = Chu.phu.copy(fontSize = 14.sp)); LienKet("Gửi lại") { tk.guiLaiMa() }
            }
            Text("Mã có hiệu lực 5 phút; nhập sai 5 lần thì mã bị hủy.", style = Chu.chuThich)
        }
    }
}

// ── 04 · Đăng nhập ──

@Composable
private fun ManDangNhap(tk: MoHinhTaiKhoan) {
    KhungBieuMau(tk.loiForm, day = {
        NutChinh(if (tk.dangGui) "Đang đăng nhập…" else "Đăng nhập", bat = !tk.dangGui) { tk.dangNhap() }
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("Chưa có tài khoản?", style = Chu.phu.copy(fontSize = 14.sp)); LienKet("Tạo tài khoản") { tk.moMan(ManTk.DANG_KY) }
        }
    }) {
        NutQuayLai(R.drawable.ic_dong) { tk.dongMan() }
        Image(painterResource(R.drawable.ic_logo), null, Modifier.size(52.dp).hienLen(0))
        Column(Modifier.hienLen(80)) {
            Text("Chào mừng trở lại", style = Chu.tieuDeLon, color = Mau.muc)
            Text("Đăng nhập để hỏi AI về luật giao thông.", style = Chu.phu.copy(fontSize = 14.sp), modifier = Modifier.padding(top = 8.dp))
        }
        Column(Modifier.hienLen(150)) {
            NhanO("Số điện thoại")
            ONhap(tk.sdt, { tk.sdt = it.filter { c -> c.isDigit() || c == '+' || c == ' ' }.take(16) }, "Số điện thoại", dauSo = "+84",
                kieu = KeyboardType.Phone, tuFocus = tk.sdt.isEmpty())
        }
        Column(Modifier.hienLen(220)) {
            NhanO("Mật khẩu")
            ONhap(tk.matKhau, { tk.matKhau = it.take(128) }, "Mật khẩu", icon = R.drawable.ic_khoa, matKhau = true,
                kieu = KeyboardType.Password, xong = ImeAction.Done, tuFocus = tk.sdt.isNotEmpty()) { tk.dangNhap() }
            Box(Modifier.fillMaxWidth().padding(top = 6.dp), contentAlignment = Alignment.CenterEnd) {
                LienKet("Quên mật khẩu?") { tk.moMan(ManTk.QUEN_MK) }
            }
        }
    }
}

// ── Quên / đổi mật khẩu ──

@Composable
private fun ManQuenMk(tk: MoHinhTaiKhoan) {
    KhungBieuMau(tk.loiForm, day = {
        NutChinh(if (tk.dangGui) "Đang gửi mã…" else "Gửi mã xác nhận", bat = !tk.dangGui) { tk.xinMa("dat_lai") }
    }) {
        NutQuayLai { tk.dongMan() }
        Column(Modifier.hienLen(0)) {
            Text("Đặt lại mật khẩu", style = Chu.tieuDeLon, color = Mau.muc)
            Text("Nhập số đã đăng ký và mật khẩu mới, rồi xác nhận bằng mã 6 số. Các máy khác đang đăng nhập sẽ phải đăng nhập lại.",
                style = Chu.phu.copy(fontSize = 14.sp, lineHeight = 21.sp), modifier = Modifier.padding(top = 8.dp))
        }
        Column(Modifier.hienLen(100)) {
            NhanO("Số điện thoại")
            ONhap(tk.sdt, { tk.sdt = it.filter { c -> c.isDigit() || c == '+' || c == ' ' }.take(16) }, "Số điện thoại", dauSo = "+84",
                kieu = KeyboardType.Phone, tuFocus = tk.sdt.isEmpty())
        }
        Column(Modifier.hienLen(180)) {
            NhanO("Mật khẩu mới")
            ONhap(tk.matKhau, { tk.matKhau = it.take(128) }, "Ít nhất 8 ký tự", icon = R.drawable.ic_khoa, matKhau = true,
                kieu = KeyboardType.Password, xong = ImeAction.Done) { tk.xinMa("dat_lai") }
            ThanhDoManh(tk.matKhau)
        }
    }
}

// ── 15 · Nâng cấp Pro ──

@Composable
private fun ManNangCap(tk: MoHinhTaiKhoan) {
    Column(Modifier.fillMaxSize().background(Mau.nen).bamDuoc { }.statusBarsPadding().navigationBarsPadding().imePadding()
        .verticalScroll(rememberScrollState()).padding(horizontal = 20.dp, vertical = 12.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
        NutQuayLai(R.drawable.ic_dong) { tk.dongMan() }
        Column(Modifier.fillMaxWidth().hienLen(0), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Box(Modifier.shadow(18.dp, RoundedCornerShape(11.dp), spotColor = Mau.proA)) { NhanPro(lon = true) }
            Text("Hỏi luật thoải mái hơn", style = Chu.tieuDeLon.copy(fontSize = 25.sp), color = Mau.muc, textAlign = TextAlign.Center)
            Text("Giữ 5 câu mỗi ngày, cộng thêm kho 100 câu AI mỗi tháng.", style = Chu.phu.copy(fontSize = 14.sp, lineHeight = 21.sp),
                textAlign = TextAlign.Center, modifier = Modifier.padding(horizontal = 24.dp))
        }
        BangGoi(Modifier.hienLen(100))
        val t = tk.taiKhoan
        if (tk.kichHoatOk && t != null) {
            Column(Modifier.fillMaxWidth().hienLen(0).shadow(6.dp, RoundedCornerShape(22.dp)).clip(RoundedCornerShape(22.dp)).background(Mau.mat)
                .padding(20.dp), horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(10.dp)) {
                AnimatedVisibility(true, enter = scaleIn(spring(dampingRatio = 0.45f, stiffness = 300f))) {
                    Box(Modifier.size(64.dp).clip(CircleShape).background(Mau.pro), contentAlignment = Alignment.Center) {
                        Icon24(R.drawable.ic_dung, Color.White, 34.dp)
                    }
                }
                Text(tk.ketQuaKichHoat.orEmpty(), style = Chu.tieuDe.copy(fontSize = 17.sp), color = Mau.muc, textAlign = TextAlign.Center)
                Text("Kho Pro: ${t.luot.thangCon}/${t.luot.thangToiDa} câu tháng này.", style = Chu.phu)
                NutChinh("Xong") { tk.dongMan() }
            }
        } else if (!tk.coPhien) {
            Column(Modifier.hienLen(180), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("Cần tài khoản để kích hoạt Pro.", style = Chu.phu)
                NutChinh("Tạo tài khoản bằng số điện thoại", icon = R.drawable.ic_dien_thoai) { tk.moMan(ManTk.DANG_KY) }
            }
        } else {
            Column(Modifier.hienLen(180)) {
                NhanO("Có mã kích hoạt?")
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
                    ONhap(tk.maKichHoat, { tk.maKichHoat = it.uppercase().take(24) }, "NEKET-XXXX-XXXX", Modifier.weight(1f),
                        kieu = KeyboardType.Ascii, xong = ImeAction.Done, loi = tk.ketQuaKichHoat != null && !tk.kichHoatOk) { tk.kichHoat() }
                    Box(Modifier.height(56.dp).nhanDuoc(tk.maKichHoat.isNotBlank() && !tk.dangGui) { tk.kichHoat() }.clip(RoundedCornerShape(17.dp))
                        .background(if (tk.maKichHoat.isNotBlank()) Mau.pro else SolidColor(Mau.vien2)).padding(horizontal = 18.dp),
                        contentAlignment = Alignment.Center) {
                        Text(if (tk.dangGui) "…" else "Kích hoạt", style = Chu.nut.copy(fontSize = 15.sp),
                            color = if (tk.maKichHoat.isNotBlank()) Color.White else Mau.mucPhu)
                    }
                }
                Text(tk.ketQuaKichHoat ?: "Giá gói: chưa chốt.", style = Chu.chuThich,
                    color = if (tk.ketQuaKichHoat != null) Mau.chuKet else Mau.mucMo, modifier = Modifier.padding(top = 8.dp))
            }
        }
        Spacer(Modifier.weight(1f))
        Text("Bản demo kích hoạt bằng mã. Thanh toán qua Google Play, MoMo hoặc VNPay sẽ có ở bản sau.",
            style = Chu.chuThich, textAlign = TextAlign.Center, modifier = Modifier.fillMaxWidth().hienLen(240))
    }
}

@Composable
private fun BangGoi(modifier: Modifier) {
    val hang = listOf(
        Triple("Câu AI mỗi ngày", "5", "5"),
        Triple("Kho câu AI thêm mỗi tháng", "—", "100"),
        Triple("Tra cứu luật nhanh", "Không giới hạn", "Không giới hạn"),
        Triple("Bản đồ, dự báo, dẫn đường", "✓", "✓"),
        Triple("Nhãn PRO trên tài khoản", "—", "✓"),
    )
    Column(modifier.fillMaxWidth().shadow(6.dp, RoundedCornerShape(22.dp)).clip(RoundedCornerShape(22.dp)).background(Mau.mat).padding(16.dp)) {
        Row(Modifier.fillMaxWidth().padding(bottom = 6.dp)) {
            Text("Quyền lợi", style = Chu.chuThich, modifier = Modifier.weight(1.6f))
            Text("Basic", style = Chu.chuThich, modifier = Modifier.weight(1f), textAlign = TextAlign.Center)
            Text("Pro", style = Chu.chuThich.copy(fontWeight = FontWeight.SemiBold), color = Mau.proA, modifier = Modifier.weight(1f), textAlign = TextAlign.Center)
        }
        hang.forEachIndexed { i, (q, b, p) ->
            if (i > 0) Box(Modifier.fillMaxWidth().height(1.dp).background(Mau.vien))
            Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                Text(q, style = Chu.phu.copy(fontSize = 12.5.sp, color = Mau.muc), modifier = Modifier.weight(1.6f).padding(vertical = 9.dp))
                Text(b, style = Chu.phu.copy(fontSize = 12.5.sp), color = if (b == "—") Mau.mucMo else Mau.muc,
                    modifier = Modifier.weight(1f), textAlign = TextAlign.Center)
                Text(p, style = Chu.phu.copy(fontSize = 12.5.sp, fontWeight = FontWeight.SemiBold, color = Mau.muc),
                    modifier = Modifier.weight(1f).background(Mau.proNhat).padding(vertical = 9.dp), textAlign = TextAlign.Center)
            }
        }
    }
}

// ── 14 · Tab Tài khoản (gộp cài đặt cũ, màn 11) ──

@Composable
fun TabTaiKhoan(tk: MoHinhTaiKhoan, vm: MoHinhManHinh) {
    val ctx = LocalContext.current
    val t = tk.taiKhoan
    LazyColumn(Modifier.fillMaxSize().background(Mau.nen), contentPadding = PaddingValues(start = 16.dp, end = 16.dp, top = 16.dp, bottom = 24.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp)) {
        item { Spacer(Modifier.statusBarsPadding()) }
        item {
            Row(Modifier.hienLen(0), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                DaiDien(t?.laPro == true, 70.dp)
                Column(Modifier.weight(1f)) {
                    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Text(when { t != null -> t.sdtChe; tk.coPhien -> "Đang tải…"; else -> "Chưa đăng nhập" },
                            style = Chu.tieuDe, color = Mau.muc, maxLines = 1)
                        if (t?.laPro == true) NhanPro()
                    }
                    Text(when {
                        t?.laPro == true -> "Pro đến ${MoHinhTaiKhoan.ngayVn(t.proDen)}"
                        t != null -> "Gói Basic · 5 câu hỏi AI mỗi ngày"
                        tk.coPhien -> tk.loiTk ?: "Đang lấy thông tin tài khoản"
                        else -> "Bản đồ, dẫn đường, tra cứu luật vẫn dùng được"
                    }, style = Chu.phu, modifier = Modifier.padding(top = 4.dp))
                }
            }
        }
        if (!tk.coPhien) item {
            Column(Modifier.hienLen(100).fillMaxWidth().shadow(6.dp, RoundedCornerShape(22.dp)).clip(RoundedCornerShape(22.dp)).background(Mau.mat)
                .padding(16.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Text("Hỏi AI về luật giao thông", style = Chu.thanVua.copy(fontWeight = FontWeight.SemiBold), color = Mau.muc)
                Text("Tạo tài khoản bằng số điện thoại để có 5 câu hỏi AI mỗi ngày. Mỗi số chỉ một tài khoản.", style = Chu.phu.copy(lineHeight = 19.sp))
                NutChinh("Tạo tài khoản", icon = R.drawable.ic_dien_thoai) { tk.moMan(ManTk.DANG_KY) }
                Box(Modifier.fillMaxWidth().height(50.dp).nhanDuoc { tk.moMan(ManTk.DANG_NHAP) }.clip(RoundedCornerShape(17.dp))
                    .background(Mau.nhanNhat), contentAlignment = Alignment.Center) { Text("Đăng nhập", style = Chu.nut, color = Mau.nhan) }
            }
        }
        if (tk.coPhien && t == null && tk.loiTk != null) item {
            NutPhu("Thử lại", Modifier.fillMaxWidth()) { tk.napTaiKhoan() }
        }
        if (t != null) item {
            Column(Modifier.hienLen(100).fillMaxWidth().shadow(6.dp, RoundedCornerShape(22.dp)).clip(RoundedCornerShape(22.dp)).background(Mau.mat).padding(16.dp)) {
                Text("Lượt hỏi AI", style = Chu.thanVua.copy(fontWeight = FontWeight.SemiBold), color = Mau.muc)
                Spacer(Modifier.height(14.dp))
                Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    val l = t.luot
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        VongLuot(l.ngayCon / l.ngayToiDa.coerceAtLeast(1).toFloat(), 60.dp, 6.dp) {
                            Text("${l.ngayCon}/${l.ngayToiDa}", style = Chu.thanVua.copy(fontSize = 14.sp, fontWeight = FontWeight.SemiBold), color = Mau.muc)
                        }
                        Text("Hôm nay", style = Chu.thanVua.copy(fontSize = 14.sp, fontWeight = FontWeight.SemiBold), color = Mau.muc)
                        Text("đặt lại lúc 00:00", style = Chu.chuThich)
                    }
                    Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        if (t.laPro) {
                            VongLuot(l.thangCon / l.thangToiDa.coerceAtLeast(1).toFloat(), 60.dp, 6.dp, Mau.pro) {
                                Text("${l.thangCon}", style = Chu.thanVua.copy(fontSize = 14.sp, fontWeight = FontWeight.SemiBold), color = Mau.muc)
                            }
                            Text("Kho Pro", style = Chu.thanVua.copy(fontSize = 14.sp, fontWeight = FontWeight.SemiBold), color = Mau.muc)
                            Text("${l.thangCon}/${l.thangToiDa} câu · tháng ${java.time.LocalDate.now(java.time.ZoneId.of("Asia/Ho_Chi_Minh")).monthValue}",
                                style = Chu.chuThich)
                        } else {
                            VongLuot(0f, 60.dp, 6.dp, Mau.pro) { Icon24(R.drawable.ic_tia, Mau.proA, 22.dp) }
                            Text("Kho Pro", style = Chu.thanVua.copy(fontSize = 14.sp, fontWeight = FontWeight.SemiBold), color = Mau.muc)
                            Text("thêm 100 câu / tháng", style = Chu.chuThich)
                        }
                    }
                }
                Spacer(Modifier.height(12.dp))
                Text(if (t.laPro) "Hết lượt hôm nay sẽ dùng tới kho Pro; hết cả hai thì chuyển sang tra cứu."
                     else "Hết lượt hôm nay thì câu hỏi được trả lời bằng tra cứu nhanh (miễn phí).", style = Chu.chuThich)
                if (!t.laPro) {
                    Spacer(Modifier.height(12.dp))
                    Box(Modifier.fillMaxWidth().height(48.dp).nhanDuoc { tk.moMan(ManTk.NANG_CAP) }.clip(RoundedCornerShape(15.dp)).background(Mau.pro),
                        contentAlignment = Alignment.Center) {
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                            Icon24(R.drawable.ic_tia, Color.White, 18.dp); Text("Nâng cấp Pro", style = Chu.nut.copy(fontSize = 15.sp), color = Color.White)
                        }
                    }
                }
            }
        }
        item {
            NhanNhom("Giao diện")
            Khung {
                DongCaiDat("Nền tối", "Tự động: tối từ 18:00 đến 06:00") {
                    ChonNho(listOf(CheDoNen.TU_DONG to "Tự động", CheDoNen.SANG to "Sáng", CheDoNen.TOI to "Tối"), tk.cheDoNen) { tk.datCheDoNen(it) }
                }
                Ke()
                DongCaiDat("Âm thanh khi bấm", "Máy để im lặng thì không kêu") { CongTac(PhanHoi.amThanh) { PhanHoi.datAmThanh(it) } }
                Ke()
                DongCaiDat("Rung khi bấm", "Rung nhẹ theo cài đặt rung của máy") { CongTac(PhanHoi.rung) { PhanHoi.datRung(it) } }
            }
        }
        item {
            NhanNhom("Dẫn đường")
            Khung {
                DongCaiDat("Giữ màn hình sáng", "Khi đang dẫn đường") { CongTac(vm.giuManHinh) { vm.datGiuManHinh(it) } }
                Ke()
                DongCaiDat("Quyền vị trí", if (ViTriThat.coQuyen(ctx)) "Đã cho phép khi dùng app" else "Chưa cho phép") {
                    NutNho("Mở cài đặt") {
                        ctx.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", ctx.packageName, null)))
                    }
                }
            }
        }
        item {
            NhanNhom("Dữ liệu trên máy")
            Khung {
                DongCaiDat("Tìm gần đây", "${vm.ganDay.size} chỗ · chỉ trên máy này") { NutXoa("Xóa ${vm.ganDay.size} chỗ?") { vm.xoaGanDay() } }
                Ke()
                DongCaiDat("Lịch sử chuyến", "${vm.lichSu.size} chuyến · chỉ trên máy này") { NutXoa("Xóa ${vm.lichSu.size} chuyến?") { vm.xoaLichSu() } }
            }
        }
        if (tk.coPhien) item {
            NhanNhom("Tài khoản")
            Khung {
                DongCaiDat("Đổi mật khẩu", "Xác nhận bằng mã 6 số gửi tới số đã đăng ký") { NutNho("Đổi", R.drawable.ic_khoa) { tk.moMan(ManTk.QUEN_MK) } }
                Ke()
                DongCaiDat("Đăng xuất", "Thoát tài khoản trên máy này") { NutXoa("Bấm lần nữa để đăng xuất", icon = R.drawable.ic_ra, chu = "Đăng xuất") { tk.dangXuat() } }
            }
        }
        item {
            Text("Né Kẹt ${BuildConfig.VERSION_NAME} · Bản đồ © OpenStreetMap, OpenFreeMap · Kẹt xe: TomTom · Mưa: Open-Meteo · " +
                "Điểm ngập: PC08 · Văn bản luật: vbpl.vn", style = Chu.chuThich, modifier = Modifier.padding(horizontal = 4.dp))
        }
    }
}

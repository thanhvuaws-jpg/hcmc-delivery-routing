package vn.neket.app.giao_dien

import androidx.annotation.DrawableRes
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.animation.core.tween
import androidx.compose.foundation.clickable
import androidx.compose.foundation.interaction.collectIsPressedAsState
import androidx.compose.foundation.interaction.MutableInteractionSource
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ColumnScope
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.composed
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.toggleableState
import androidx.compose.ui.state.ToggleableState
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.material3.Text
import vn.neket.app.R
import vn.neket.app.TyLe

// Thành phần tự vẽ theo Figma trang 01 (bảng "Thành phần"). Không dùng Toast / hộp thoại / nút mặc định của Android.

fun Modifier.bamDuoc(onClick: () -> Unit): Modifier = bamDuoc(Tieng.CHAM, onClick)

/** Bấm được + tiếng [tieng] (null = im) + rung nhẹ + mờ đi một chút khi đang nhấn (QĐ-071). */
fun Modifier.bamDuoc(tieng: Tieng?, onClick: () -> Unit): Modifier = composed {
    val v = LocalView.current
    val nguon = remember { MutableInteractionSource() }
    val an by nguon.collectIsPressedAsState()
    val a by animateFloatAsState(if (an) 0.62f else 1f, if (an) tween(70) else tween(220), label = "mo")
    graphicsLayer { alpha = a }.clickable(nguon, null) { tieng?.let { PhanHoi.phat(it, v) }; onClick() }
}

@Composable
fun Icon24(@DrawableRes id: Int, mau: Color = Mau.muc, co: Dp = 22.dp) {
    Image(painterResource(id), null, Modifier.size(co), colorFilter = ColorFilter.tint(mau))
}

@Composable
fun TheTrang(modifier: Modifier = Modifier, bo: Dp = 22.dp, noiDung: @Composable ColumnScope.() -> Unit) {
    Column(
        modifier
            .shadow(12.dp, RoundedCornerShape(bo), ambientColor = Color(0xFF14213D), spotColor = Color(0x5914213D))
            .clip(RoundedCornerShape(bo))
            .background(Mau.mat),
        content = noiDung,
    )
}

/** Khay dưới: bo 28 dp phía trên, có tay kéo, trượt lên theo lò xo khi hiện; chừa thanh điều hướng của máy (coThanh = false
 *  khi khay nằm trên thanh điều hướng 4 mục của app). */
@Composable
fun KhayDuoi(modifier: Modifier = Modifier, coThanh: Boolean = true, noiDung: @Composable ColumnScope.() -> Unit) {
    Column(
        modifier
            .fillMaxWidth()
            .hienLen(0, 40.dp)
            .shadow(16.dp, RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp), spotColor = Color(0x6614213D))
            .clip(RoundedCornerShape(topStart = 28.dp, topEnd = 28.dp))
            .background(Mau.mat)
            .then(if (coThanh) Modifier.navigationBarsPadding() else Modifier)
            .padding(start = 16.dp, end = 16.dp, top = 10.dp, bottom = 14.dp),
    ) {
        Box(Modifier.align(Alignment.CenterHorizontally).size(40.dp, 4.dp).clip(CircleShape).background(Mau.vien2))
        Spacer(Modifier.height(12.dp))
        noiDung()
    }
}

/** Nút tròn nổi trên bản đồ, chỉ có hình: [moTa] là tên cho người dùng trình đọc màn hình. */
@Composable
fun NutTron(@DrawableRes icon: Int, moTa: String, mauIcon: Color = Mau.muc, onClick: () -> Unit) {
    Box(
        Modifier.size(48.dp).nhanDuoc(onClick = onClick).semantics { contentDescription = moTa; role = Role.Button }.kinh(24.dp, 8.dp),
        contentAlignment = Alignment.Center,
    ) { Icon24(icon, mauIcon) }
}

/** Nút tròn bật / tắt có chữ ngắn (vd "3D"). */
@Composable
fun NutTronBat(chu: String, moTa: String, bat: Boolean, onClick: () -> Unit) {
    Box(
        Modifier.size(48.dp).nhanDuoc(tieng = if (bat) Tieng.TAT else Tieng.BAT, onClick = onClick)
            .semantics { contentDescription = moTa; role = Role.Switch; toggleableState = ToggleableState(bat) }
            .kinh(24.dp, 8.dp).then(if (bat) Modifier.background(Mau.nhan) else Modifier),
        contentAlignment = Alignment.Center,
    ) { Text(chu, Modifier.clearAndSetSemantics {}, style = Chu.thanVua.copy(fontWeight = FontWeight.SemiBold), color = if (bat) Mau.trenNhan else Mau.muc) }
}

@Composable
fun NutChinh(chu: String, modifier: Modifier = Modifier, @DrawableRes icon: Int? = null, bat: Boolean = true, onClick: () -> Unit) {
    Row(
        modifier.fillMaxWidth().height(54.dp).nhanDuoc(bat) { onClick() }
            .shadow(if (bat) 10.dp else 0.dp, RoundedCornerShape(17.dp), spotColor = Mau.nhan)
            .clip(RoundedCornerShape(17.dp)).background(if (bat) Mau.nhan else Mau.vien2),
        horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically,
    ) {
        val mau = if (bat) Mau.trenNhan else Mau.mucPhu
        if (icon != null) { Icon24(icon, mau); Spacer(Modifier.width(10.dp)) }
        Text(chu, style = Chu.nut, color = mau)
    }
}

@Composable
fun NutPhu(chu: String, modifier: Modifier = Modifier, onClick: () -> Unit) {
    Box(
        modifier.height(54.dp).nhanDuoc(onClick = onClick).clip(RoundedCornerShape(17.dp)).background(Mau.mat)
            .border(BorderStroke(1.5.dp, Mau.vien2), RoundedCornerShape(17.dp)),
        contentAlignment = Alignment.Center,
    ) { Text(chu, style = Chu.nut, color = Mau.muc) }
}

@Composable
fun Chip(chu: String, @DrawableRes icon: Int? = null, bat: Boolean = false, tieng: Tieng? = Tieng.CHAM, onClick: (() -> Unit)? = null) {
    Row(
        Modifier.height(34.dp).then(if (onClick != null) Modifier.nhanDuoc(tieng = tieng, onClick = onClick) else Modifier)
            .clip(RoundedCornerShape(17.dp))
            .background(if (bat) Mau.nhanNhat else Mau.kinh)
            .border(BorderStroke(1.dp, if (bat) Mau.nhan.copy(alpha = 0.35f) else Mau.vien2), RoundedCornerShape(17.dp))
            .padding(horizontal = 11.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp),
    ) {
        if (icon != null) Icon24(icon, if (bat) Mau.nhanDam else Mau.mucPhu, 16.dp)
        Text(chu, style = Chu.phu, color = if (bat) Mau.nhanDam else Mau.mucPhu, maxLines = 1)
    }
}

/** Chọn thời điểm: Bây giờ / 15 / 30 / 60 phút. */
@Composable
fun PhanDoanThoiGian(tam: Int, onChon: (Int) -> Unit) {
    PhanDoan(listOf(0 to "Bây giờ", 15 to "15 phút", 30 to "30 phút", 60 to "60 phút"), tam, Modifier.fillMaxWidth(), chon = onChon)
}

/** Dải xếp chồng kẹt / đông / thông (khe 2 dp), kèm chữ — màu không bao giờ đứng một mình. */
@Composable
fun ThanhMuc(t: TyLe) {
    // Dải lớn dần từ trái sang khi số mới tới (1 s), như bản xem trước 0.3.
    val ds = listOf(MucKet.KET to t.ket, MucKet.DONG to t.dong, MucKet.THONG to t.thong).filter { it.second > 0.05 }
    val giam = giamChuyenDong()
    val lon = remember { androidx.compose.animation.core.Animatable(if (giam) 1f else 0f) }
    androidx.compose.runtime.LaunchedEffect(Unit) { lon.animateTo(1f, androidx.compose.animation.core.tween(if (giam) 0 else 1000, easing = EM)) }
    Row(Modifier.fillMaxWidth(lon.value.coerceAtLeast(0.001f)).height(12.dp).clip(RoundedCornerShape(6.dp)),
        horizontalArrangement = Arrangement.spacedBy(2.dp)) {
        ds.forEach { (m, v) -> Box(Modifier.weight(v.toFloat()).height(12.dp).background(m.mau)) }
    }
    Spacer(Modifier.height(10.dp))
    Row(horizontalArrangement = Arrangement.spacedBy(16.dp)) {
        listOf(MucKet.KET to t.ket, MucKet.DONG to t.dong, MucKet.THONG to t.thong).forEach { (m, v) ->
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                Box(Modifier.size(8.dp).clip(CircleShape).background(m.mau))
                Text("${m.ten} ", style = Chu.phu)
                Text("${Math.round(v)}%", style = Chu.phu.copy(color = Mau.muc, fontWeight = androidx.compose.ui.text.font.FontWeight.SemiBold))
            }
        }
    }
}

@Composable
fun TheNho(chu: String, nen: Color = Mau.nen, mauChu: Color = Mau.mucPhu, @DrawableRes icon: Int? = null, cham: Color? = null) {
    Row(
        Modifier.height(26.dp).clip(RoundedCornerShape(8.dp)).background(nen).padding(horizontal = 9.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(5.dp),
    ) {
        if (cham != null) Box(Modifier.size(7.dp).clip(CircleShape).background(cham))
        if (icon != null) Icon24(icon, mauChu, 14.dp)
        Text(chu, style = Chu.phu.copy(fontSize = Chu.chuThich.fontSize), color = mauChu, maxLines = 1, overflow = TextOverflow.Ellipsis)
    }
}

/** Thẻ báo lỗi / thông báo tự vẽ (thay hộp thoại, Toast). */
@Composable
fun TheThongBao(tieuDe: String, noiDung: String, @DrawableRes icon: Int = R.drawable.ic_canh_bao, mauIcon: Color = Mau.ket,
                chuNut: String? = null, onNut: () -> Unit = {}) {
    TheTrang(Modifier.fillMaxWidth().padding(horizontal = 12.dp)) {
        Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Icon24(icon, mauIcon)
                Text(tieuDe, style = Chu.tieuDe.copy(fontSize = Chu.lenh.fontSize), color = Mau.muc)
            }
            Text(noiDung, style = Chu.phu)
            if (chuNut != null) NutChinh(chuNut, Modifier.padding(top = 4.dp), icon = R.drawable.ic_thu_lai, onClick = onNut)
        }
    }
}

val KieuChuMacDinh: TextStyle = Chu.than

package vn.neket.app.giao_dien

import androidx.annotation.DrawableRes
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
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
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.ColorFilter
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.material3.Text
import vn.neket.app.R
import vn.neket.app.TyLe

// Thành phần tự vẽ theo Figma trang 01 (bảng "Thành phần"). Không dùng Toast / hộp thoại / nút mặc định của Android.

fun Modifier.bamDuoc(onClick: () -> Unit): Modifier = this.clickable(
    interactionSource = MutableInteractionSource(), indication = null, onClick = onClick)

@Composable
fun Icon24(@DrawableRes id: Int, mau: Color = Mau.muc, co: Dp = 22.dp) {
    Image(painterResource(id), null, Modifier.size(co), colorFilter = ColorFilter.tint(mau))
}

@Composable
fun TheTrang(modifier: Modifier = Modifier, bo: Dp = 18.dp, noiDung: @Composable ColumnScope.() -> Unit) {
    Column(
        modifier
            .shadow(10.dp, RoundedCornerShape(bo), ambientColor = Mau.muc, spotColor = Mau.muc.copy(alpha = 0.35f))
            .clip(RoundedCornerShape(bo))
            .background(Mau.mat),
        content = noiDung,
    )
}

/** Khay dưới: bo 26 dp phía trên, có tay kéo, chừa thanh điều hướng của máy. */
@Composable
fun KhayDuoi(modifier: Modifier = Modifier, noiDung: @Composable ColumnScope.() -> Unit) {
    Column(
        modifier
            .fillMaxWidth()
            .shadow(16.dp, RoundedCornerShape(topStart = 26.dp, topEnd = 26.dp), spotColor = Mau.muc.copy(alpha = 0.4f))
            .clip(RoundedCornerShape(topStart = 26.dp, topEnd = 26.dp))
            .background(Mau.mat)
            .navigationBarsPadding()
            .padding(start = 16.dp, end = 16.dp, top = 10.dp, bottom = 14.dp),
    ) {
        Box(Modifier.align(Alignment.CenterHorizontally).size(40.dp, 4.dp).clip(CircleShape).background(Mau.vien2))
        Spacer(Modifier.height(12.dp))
        noiDung()
    }
}

@Composable
fun NutTron(@DrawableRes icon: Int, mauIcon: Color = Mau.muc, onClick: () -> Unit) {
    Box(
        Modifier.size(46.dp).shadow(8.dp, RoundedCornerShape(15.dp), spotColor = Mau.muc.copy(alpha = 0.3f))
            .clip(RoundedCornerShape(15.dp)).background(Mau.mat).bamDuoc(onClick),
        contentAlignment = Alignment.Center,
    ) { Icon24(icon, mauIcon) }
}

@Composable
fun NutChinh(chu: String, modifier: Modifier = Modifier, @DrawableRes icon: Int? = null, bat: Boolean = true, onClick: () -> Unit) {
    Row(
        modifier.fillMaxWidth().height(54.dp)
            .shadow(if (bat) 8.dp else 0.dp, RoundedCornerShape(16.dp), spotColor = Mau.nhan)
            .clip(RoundedCornerShape(16.dp)).background(if (bat) Mau.nhan else Mau.vien2)
            .bamDuoc { if (bat) onClick() },
        horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically,
    ) {
        if (icon != null) { Icon24(icon, Color.White); Spacer(Modifier.width(10.dp)) }
        Text(chu, style = Chu.nut, color = Color.White)
    }
}

@Composable
fun NutPhu(chu: String, modifier: Modifier = Modifier, onClick: () -> Unit) {
    Box(
        modifier.height(54.dp).clip(RoundedCornerShape(16.dp)).background(Mau.mat)
            .border(BorderStroke(1.5.dp, Mau.vien2), RoundedCornerShape(16.dp)).bamDuoc(onClick),
        contentAlignment = Alignment.Center,
    ) { Text(chu, style = Chu.nut, color = Mau.muc) }
}

@Composable
fun Chip(chu: String, @DrawableRes icon: Int? = null, bat: Boolean = false, onClick: (() -> Unit)? = null) {
    Row(
        Modifier.height(32.dp).clip(RoundedCornerShape(16.dp))
            .background(if (bat) Mau.nhanNhat else Mau.mat)
            .border(BorderStroke(1.dp, if (bat) Color(0xFFBCCBF3) else Mau.vien2), RoundedCornerShape(16.dp))
            .then(if (onClick != null) Modifier.bamDuoc(onClick) else Modifier)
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
    Row(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)).background(Mau.nen).padding(4.dp),
        horizontalArrangement = Arrangement.spacedBy(4.dp),
    ) {
        listOf(0 to "Bây giờ", 15 to "15 phút", 30 to "30 phút", 60 to "60 phút").forEach { (t, chu) ->
            val bat = t == tam
            Box(
                Modifier.weight(1f).height(38.dp).clip(RoundedCornerShape(11.dp))
                    .background(if (bat) Mau.muc else Color.Transparent).bamDuoc { onChon(t) },
                contentAlignment = Alignment.Center,
            ) { Text(chu, style = Chu.thanVua.copy(fontSize = Chu.phu.fontSize), color = if (bat) Color.White else Mau.mucPhu) }
        }
    }
}

/** Dải xếp chồng kẹt / đông / thông (khe 2 dp), kèm chữ — màu không bao giờ đứng một mình. */
@Composable
fun ThanhMuc(t: TyLe) {
    val ds = listOf(MucKet.KET to t.ket, MucKet.DONG to t.dong, MucKet.THONG to t.thong).filter { it.second > 0.05 }
    Row(Modifier.fillMaxWidth().height(14.dp).clip(RoundedCornerShape(7.dp)), horizontalArrangement = Arrangement.spacedBy(2.dp)) {
        ds.forEach { (m, v) -> Box(Modifier.weight(v.toFloat()).height(14.dp).background(m.mau)) }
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

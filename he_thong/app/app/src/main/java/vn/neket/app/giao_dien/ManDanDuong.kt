package vn.neket.app.giao_dien

import androidx.annotation.DrawableRes
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import vn.neket.app.MoHinhManHinh
import vn.neket.app.R
import vn.neket.app.du_lieu.ViTriTrenTuyen
import java.time.format.DateTimeFormatter

private val GIO = DateTimeFormatter.ofPattern("HH:mm")
private val GIO_GIAY = DateTimeFormatter.ofPattern("HH:mm:ss")

@DrawableRes
private fun iconLenh(kieu: String): Int = when (kieu) {
    "re_phai" -> R.drawable.ic_re_phai
    "re_trai", "quay_dau" -> R.drawable.ic_re_trai
    "che_phai" -> R.drawable.ic_che_phai
    "che_trai" -> R.drawable.ic_che_trai
    "vong_xoay", "ra_vong_xoay" -> R.drawable.ic_vong_xoay
    "den_noi" -> R.drawable.ic_den_noi
    else -> R.drawable.ic_thang
}

/** 50 m / 650 m / 1,2 km — làm tròn như bảng chỉ đường. */
fun khoangCach(m: Double): String = when {
    m < 1000 -> "${maxOf(10, (Math.round(m / 10.0) * 10).toInt())} m"
    else -> "${soVn(m / 1000)} km"
}

/** Màn 03 (dẫn đường) và 04 (đổi tuyến — luôn hỏi, QĐ-039). vm.nhip đọc để vẽ lại theo từng bước xe ảo. */
@Composable
fun ManDanDuong(vm: MoHinhManHinh) {
    val nhip = vm.nhip
    val c = vm.chuyen ?: return
    Box(Modifier.fillMaxSize()) {
        Column(Modifier.statusBarsPadding().padding(horizontal = 10.dp, vertical = 6.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            if (!c.xong) TheLenh(c, nhip)
            c.ketPhiaTruoc()?.let { (sau, dai) ->
                Row(Modifier.clip(RoundedCornerShape(17.dp)).background(Mau.ketNhat)
                    .border(1.dp, Color(0xFFF0C3BD), RoundedCornerShape(17.dp)).padding(horizontal = 12.dp, vertical = 7.dp),
                    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Icon24(R.drawable.ic_canh_bao, Mau.ket, 16.dp)
                    Text("Kẹt phía trước: sau ${khoangCach(sau)}, dài ${khoangCach(dai)}", style = Chu.phu.copy(fontWeight = FontWeight.Medium), color = Mau.chuKet)
                }
            }
        }
        Column(Modifier.align(Alignment.BottomCenter)) {
            Row(Modifier.fillMaxWidth().padding(end = 12.dp, bottom = 12.dp), horizontalArrangement = Arrangement.End,
                verticalAlignment = Alignment.CenterVertically) {
                Row(Modifier.height(40.dp).shadow(6.dp, RoundedCornerShape(14.dp)).clip(RoundedCornerShape(14.dp))
                    .background(Mau.mat).bamDuoc { vm.doiTocDo() }.padding(horizontal = 12.dp),
                    verticalAlignment = Alignment.CenterVertically) {
                    Text("Tua ×${vm.tocDo}", style = Chu.thanVua.copy(fontSize = 14.sp), color = Mau.muc)
                }
                Spacer(Modifier.width(10.dp))
                NutTron(R.drawable.ic_tong_quan, if (vm.theoXe) Mau.muc else Mau.nhan) { vm.theoXe = !vm.theoXe }
            }
            val hoi = vm.hoiDoi
            when {
                c.xong -> KhayDenNoi(vm)
                hoi != null -> KhayDoiTuyen(vm)
                else -> KhayDanDuong(vm, c, nhip)
            }
        }
    }
}

@Composable
private fun TheLenh(c: ViTriTrenTuyen, nhip: Int) {
    // c là cùng một đối tượng suốt chuyến: phải ĐỌC nhip trong thân hàm, Compose mới vẽ lại (tham số không dùng bị bỏ qua khi so).
    val ds = remember(nhip) { c.buocToi() }
    val (b1, m1) = ds.firstOrNull() ?: return
    Column(Modifier.fillMaxWidth().shadow(12.dp, RoundedCornerShape(22.dp), spotColor = Mau.muc)
        .clip(RoundedCornerShape(22.dp)).background(Mau.muc)) {
        Row(Modifier.padding(16.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            Box(Modifier.size(64.dp).clip(RoundedCornerShape(18.dp)).background(Mau.nhan), contentAlignment = Alignment.Center) {
                Icon24(iconLenh(b1.kieu), Color.White, 40.dp)
            }
            Column {
                Text(khoangCach(m1), style = Chu.khoangCachRe, color = Color.White)
                Text(sachTen(b1.chu), style = Chu.lenh, color = Color.White, lineHeight = 22.sp)
            }
        }
        ds.getOrNull(1)?.let { (b2, m2) ->
            Row(Modifier.fillMaxWidth().background(Color(0xFF0B1730)).padding(horizontal = 16.dp, vertical = 10.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Icon24(iconLenh(b2.kieu), Color(0xFFC9D1E3), 18.dp)
                Text("Rồi ${sachTen(b2.chu).replaceFirstChar { it.lowercase() }}", style = Chu.phu, color = Color(0xFFC9D1E3),
                    modifier = Modifier.weight(1f), maxLines = 2)
                Text(khoangCach(m2 - m1), style = Chu.phu, color = Color(0xFF8FA0C4), maxLines = 1)
            }
        }
    }
}

@Composable
private fun KhayDanDuong(vm: MoHinhManHinh, c: ViTriTrenTuyen, nhip: Int) {
    KhayDuoi {
        val conLaiGiay = remember(nhip) { c.conLaiGiay() }
        val den = vm.gioAo.plusSeconds(conLaiGiay.toLong())
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.SpaceBetween) {
            Column(Modifier.weight(1f)) {
                Text(den.format(GIO), style = Chu.soLon.copy(fontSize = 30.sp), color = Mau.muc)
                Text("đến nơi · còn ${soVn(conLaiGiay / 60)} phút · ${soVn(c.conLaiM / 1000)} km", style = Chu.phu)
            }
            NutPhu("Kết thúc", Modifier.width(108.dp)) { vm.ketThucDi() }
        }
        Spacer(Modifier.height(14.dp))
        Text("Phía trước ${soVn(c.conLaiM / 1000)} km", style = Chu.chuThich)
        Spacer(Modifier.height(6.dp))
        val dai = remember(nhip) { c.daiTinhTrang() }
        Row(Modifier.fillMaxWidth().height(10.dp).clip(RoundedCornerShape(5.dp)), horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            dai.forEach { (r, m) -> Box(Modifier.weight(m.toFloat().coerceAtLeast(1f)).height(10.dp).background(MucKet.cua(r).mau)) }
        }
        Row(Modifier.fillMaxWidth().padding(top = 6.dp), horizontalArrangement = Arrangement.SpaceBetween) {
            Text("Bạn đang ở đây", style = Chu.chuThich); Text("Điểm giao", style = Chu.chuThich)
        }
        Spacer(Modifier.height(10.dp))
        Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(12.dp)).background(Mau.nen).padding(horizontal = 12.dp, vertical = 10.dp),
            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
            Icon24(R.drawable.ic_thu_lai, Mau.nhan, 18.dp)
            Column {
                Text(when {
                    vm.dangKiem -> "Đang kiểm tra lại đường phía trước…"
                    vm.hetDuLieu -> "Hết dữ liệu đã thu sau lúc này: không kiểm tra lại được nữa"
                    else -> "Mỗi lần chụp mới (5 phút) sẽ kiểm tra lại đường phía trước"
                }, style = Chu.phu)
                Text("Chạy lại dữ liệu lúc ${vm.gioAo.format(GIO_GIAY)} · lần kiểm kế ${vm.lanKiemTiepChu}", style = Chu.chuThich)
            }
        }
        vm.loiDanDuong?.let { Spacer(Modifier.height(6.dp)); Text(it, style = Chu.phu, color = Mau.chuKet) }
    }
}

@Composable
private fun KhayDoiTuyen(vm: MoHinhManHinh) {
    val kq = vm.hoiDoi ?: return
    val dongDuong = kq.lyDo == "duong_dong"
    KhayDuoi {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Box(Modifier.size(44.dp).clip(RoundedCornerShape(14.dp)).background(if (dongDuong) Color(0xFFECEAE6) else Mau.nhanNhat),
                contentAlignment = Alignment.Center) {
                Icon24(if (dongDuong) R.drawable.ic_dong_duong else R.drawable.ic_thu_lai, if (dongDuong) Mau.dongDuong else Mau.nhan, 24.dp)
            }
            Column {
                Text(if (dongDuong) "Đường phía trước vừa đóng" else "Có đường nhanh hơn", style = Chu.tieuDe, color = Mau.muc)
                Text("Theo lần chụp ${kq.lanChup?.let { MoHinhManHinh.gio(it) } ?: ""} · sau khi đi ${khoangCach(vm.hoiDoiDaDiM)}", style = Chu.phu)
            }
        }
        Spacer(Modifier.height(14.dp))
        val phutMoi = kq.phutMoi
        val phutCu = kq.phutCu
        Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(Color(0xFFFBFCFF))
            .border(2.dp, Mau.nhan, RoundedCornerShape(16.dp)).padding(horizontal = 14.dp, vertical = 12.dp),
            horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Column {
                Text("Đường mới", style = Chu.thanVua.copy(fontWeight = FontWeight.SemiBold), color = Mau.muc)
                Text("${soVn((kq.moi?.tongM ?: 0.0) / 1000)} km còn lại", style = Chu.phu)
            }
            Column(horizontalAlignment = Alignment.End) {
                Text(phutMoi?.let { "${soVn(it)} phút" } ?: "—", style = Chu.soLon.copy(fontSize = 22.sp), color = Mau.nhan)
                if (phutMoi != null && phutCu != null && phutCu > phutMoi) {
                    val giay = Math.round((phutCu - phutMoi) * 60)
                    Text(if (giay < 90) "nhanh hơn $giay giây" else "nhanh hơn ${soVn(phutCu - phutMoi)} phút",
                        style = Chu.chuThich.copy(fontWeight = FontWeight.SemiBold), color = Mau.thong)
                }
            }
        }
        Spacer(Modifier.height(8.dp))
        Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(Mau.mat)
            .border(1.5.dp, Mau.vien, RoundedCornerShape(16.dp)).padding(horizontal = 14.dp, vertical = 12.dp),
            horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Column {
                Text("Đường đang đi", style = Chu.thanVua.copy(fontWeight = FontWeight.SemiBold), color = Mau.muc)
                Text(if (dongDuong) "đi qua đoạn vừa đóng" else "giữ nguyên", style = Chu.phu)
            }
            Text(phutCu?.let { "${soVn(it)} phút" } ?: "—", style = Chu.tieuDe, color = Mau.mucPhu)
        }
        Spacer(Modifier.height(14.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            NutPhu("Giữ đường cũ", Modifier.weight(1f)) { vm.giuTuyenCu() }
            NutChinh("Đổi đường", Modifier.weight(1.4f)) { vm.dongYDoi() }
        }
        Spacer(Modifier.height(10.dp))
        Text("Bạn chọn thì mới đổi. Chỉ báo khi đỡ được từ 1 phút chi phí (QĐ-013).", style = Chu.chuThich,
            modifier = Modifier.fillMaxWidth())
    }
}

@Composable
private fun KhayDenNoi(vm: MoHinhManHinh) {
    KhayDuoi {
        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Box(Modifier.size(44.dp).clip(RoundedCornerShape(14.dp)).background(Mau.nhanNhat), contentAlignment = Alignment.Center) {
                Icon24(R.drawable.ic_den_noi, Mau.nhan, 24.dp)
            }
            Column {
                Text("Đã đến nơi", style = Chu.tieuDe, color = Mau.muc)
                Text("Lúc ${vm.gioAo.format(GIO)} · ${soVn(vm.tongDaDiM / 1000)} km", style = Chu.phu)
            }
        }
        Spacer(Modifier.height(12.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            listOf("Thời gian chạy lại" to "${soVn(vm.phutThat)} phút", "Dự kiến lúc đi" to "${soVn(vm.duKienBanDau)} phút",
                "Đổi tuyến" to "${vm.soLanDoi} lần").forEach { (k, v) ->
                Column(Modifier.weight(1f).clip(RoundedCornerShape(12.dp)).background(Mau.nen).padding(horizontal = 10.dp, vertical = 9.dp)) {
                    Text(k, style = Chu.chuThich, maxLines = 1)
                    Text(v, style = Chu.thanVua.copy(fontSize = 14.sp, fontWeight = FontWeight.SemiBold), color = Mau.muc, maxLines = 1)
                }
            }
        }
        Spacer(Modifier.height(8.dp))
        Text("Xe ảo đi theo tốc độ TomTom đã đo ở từng đoạn (chạy lại dữ liệu đã thu), chưa phải GPS thật.", style = Chu.chuThich)
        Spacer(Modifier.height(12.dp))
        NutChinh("Xong") { vm.boChonTuyen() }
    }
}

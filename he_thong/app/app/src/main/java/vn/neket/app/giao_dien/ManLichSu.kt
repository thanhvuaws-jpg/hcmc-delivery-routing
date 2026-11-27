package vn.neket.app.giao_dien

import android.content.Intent
import android.net.Uri
import android.provider.Settings
import androidx.annotation.DrawableRes
import androidx.compose.foundation.background
import androidx.compose.foundation.border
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
import androidx.compose.foundation.layout.navigationBarsPadding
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
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import kotlinx.coroutines.delay
import vn.neket.app.BuildConfig
import vn.neket.app.CheDoMua
import vn.neket.app.MoHinhManHinh
import vn.neket.app.R
import vn.neket.app.du_lieu.ChuyenDaDi
import vn.neket.app.du_lieu.ViTriThat
import vn.neket.app.du_lieu.tomTat
import java.time.LocalDate

// ───────────────────────── Màn 10 / 11: lịch sử chuyến, cài đặt (thiet_ke_app/man_lich_su.py) ─────────────────────────

@Composable
private fun DauManPhu(tieu: String, quayLai: () -> Unit) {
    Row(Modifier.fillMaxWidth().statusBarsPadding().padding(horizontal = 12.dp, vertical = 10.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Box(Modifier.size(40.dp).clip(RoundedCornerShape(12.dp)).background(Mau.mat)
            .border(1.dp, Mau.muc.copy(alpha = 0.06f), RoundedCornerShape(12.dp)).bamDuoc(quayLai), contentAlignment = Alignment.Center) {
            Icon24(R.drawable.ic_quay_lai, Mau.muc, 20.dp)
        }
        Text(tieu, style = Chu.tieuDe, color = Mau.muc)
    }
}

@Composable
private fun NhanNhom(chu: String) = Text(chu.uppercase(), style = Chu.nhan.copy(fontSize = 11.5.sp, letterSpacing = 0.07.em),
    color = Mau.mucMo, modifier = Modifier.padding(start = 4.dp, bottom = 8.dp))

@Composable
private fun Khung(noiDung: @Composable ColumnScope.() -> Unit) {
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp)).background(Mau.mat)
        .border(1.dp, Mau.muc.copy(alpha = 0.06f), RoundedCornerShape(18.dp)), content = noiDung)
}

@Composable
private fun Ke() = Box(Modifier.fillMaxWidth().height(1.dp).background(Mau.vien))

/** Nút "Xóa" hỏi lại ngay tại chỗ (không dùng hộp thoại mặc định): bấm lần 1 đổi chữ, bấm lần 2 trong 4 giây mới xóa. */
@Composable
private fun NutXoa(chuHoi: String, coChu: Boolean = true, xoa: () -> Unit) {
    var hoi by remember { mutableStateOf(false) }
    LaunchedEffect(hoi) { if (hoi) { delay(4000); hoi = false } }
    Row(Modifier.height(34.dp).clip(RoundedCornerShape(11.dp)).background(if (hoi) Mau.ketNhat else Mau.mat)
        .border(1.5.dp, if (hoi) Mau.ket.copy(alpha = 0.4f) else Mau.vien2, RoundedCornerShape(11.dp))
        .bamDuoc { if (hoi) { hoi = false; xoa() } else hoi = true }.padding(horizontal = 12.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        Icon24(R.drawable.ic_thung_rac, if (hoi) Mau.chuKet else Mau.mucPhu, 16.dp)
        if (coChu || hoi) Text(if (hoi) chuHoi else "Xóa", style = Chu.phu.copy(fontWeight = FontWeight.Medium),
            color = if (hoi) Mau.chuKet else Mau.muc, maxLines = 1)
    }
}

private fun ngayChu(ngay: String): String {
    val d = runCatching { LocalDate.parse(ngay) }.getOrNull() ?: return ngay
    val nhan = when (d) { LocalDate.now() -> "Hôm nay · "; LocalDate.now().minusDays(1) -> "Hôm qua · "; else -> "" }
    return nhan + "%02d/%02d".format(d.dayOfMonth, d.monthValue)
}

@Composable
fun ManLichSu(vm: MoHinhManHinh) {
    val ds = vm.lichSu.toList()
    Column(Modifier.fillMaxSize().background(Mau.nen)) {
        DauManPhu("Chuyến đã đi") { vm.manPhu = null }
        if (ds.isEmpty()) {
            Column(Modifier.fillMaxWidth().padding(horizontal = 40.dp).padding(top = 120.dp),
                horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(10.dp)) {
                Box(Modifier.size(64.dp).clip(RoundedCornerShape(20.dp)).background(Mau.nhanNhat), contentAlignment = Alignment.Center) {
                    Icon24(R.drawable.ic_lich_su, Mau.nhan, 30.dp)
                }
                Text("Chưa có chuyến nào", style = Chu.tieuDe, color = Mau.muc)
                Text("Đi xong một chuyến (GPS hoặc xe ảo) là có ở đây: đi bao lâu, app dự kiến bao lâu, có phải tìm lại hay đổi đường không.",
                    style = Chu.phu, textAlign = TextAlign.Center)
                Text("Chỉ lưu trên máy này.", style = Chu.chuThich)
            }
            return@Column
        }
        val t = tomTat(ds)
        LazyColumn(Modifier.fillMaxWidth().weight(1f), contentPadding = PaddingValues(12.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
            item {
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    listOf("Chuyến" to "${t.soChuyen}", "Đã đi" to "${soVn(t.km)} km", "Tìm lại / đổi" to "${t.timLai} / ${t.doi}").forEach { (k, v) ->
                        Column(Modifier.weight(1f).clip(RoundedCornerShape(14.dp)).background(Mau.mat)
                            .border(1.dp, Mau.muc.copy(alpha = 0.06f), RoundedCornerShape(14.dp)).padding(horizontal = 12.dp, vertical = 10.dp)) {
                            Text(k, style = Chu.chuThich, maxLines = 1)
                            Text(v, style = Chu.soLon.copy(fontSize = 20.sp), color = Mau.muc, maxLines = 1)
                        }
                    }
                }
            }
            ds.groupBy { it.ngay }.forEach { (ngay, nhom) ->
                item {
                    NhanNhom(ngayChu(ngay))
                    Khung { nhom.forEachIndexed { k, c -> if (k > 0) Ke(); DongChuyen(c) { vm.diLai(c) } } }
                }
            }
            item {
                Text("“Dự kiến lúc đi” là giờ đến app báo lúc bấm Bắt đầu đi, so với thời gian đi thật: xem app đoán đúng tới đâu. " +
                    "Bấm một chuyến để đi lại tới đó. Lịch sử chỉ lưu trên máy này, không gửi đi đâu.", style = Chu.chuThich,
                    modifier = Modifier.padding(horizontal = 4.dp))
                Spacer(Modifier.height(12.dp))
                Box(Modifier.fillMaxWidth().navigationBarsPadding(), contentAlignment = Alignment.Center) {
                    NutXoa("Bấm lần nữa để xóa ${ds.size} chuyến") { vm.xoaLichSu() }
                }
            }
        }
    }
}

@Composable
private fun DongChuyen(c: ChuyenDaDi, onClick: () -> Unit) {
    val lech = c.phutDi - c.phutDuKien
    Row(Modifier.fillMaxWidth().bamDuoc(onClick).padding(horizontal = 14.dp, vertical = 12.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        Box(Modifier.size(40.dp).clip(RoundedCornerShape(12.dp)).background(Mau.nen), contentAlignment = Alignment.Center) {
            Icon24(if (c.gps) R.drawable.ic_dinh_vi else R.drawable.ic_xe_may, if (c.gps) Mau.nhan else Mau.mucPhu, 20.dp)
        }
        Column(Modifier.weight(1f)) {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text((if (c.gps) "" else "Chạy lại ") + c.batDau.drop(11) + " · " + (if (c.gps) "GPS" else "Xe ảo") +
                    if (!c.xong) " · dừng giữa đường" else "", style = Chu.phu.copy(fontSize = 12.5.sp), color = Mau.mucMo, maxLines = 1)
                Text("${soVn(c.km)} km", style = Chu.phu.copy(fontSize = 12.5.sp), color = Mau.mucMo)
            }
            Text("${sachTen(c.tenDi)} → ${sachTen(c.tenDen)}", style = Chu.thanVua, color = Mau.muc, maxLines = 1,
                overflow = TextOverflow.Ellipsis, modifier = Modifier.padding(top = 3.dp))
            Row(Modifier.padding(top = 8.dp), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                TheNho("Đi ${soVn(c.phutDi)} phút", nen = Mau.nhanNhat, mauChu = Mau.nhanDam)
                if (c.xong) {
                    TheNho("Dự kiến ${soVn(c.phutDuKien)}")
                    TheNho((if (lech > 0.05) "+" else if (lech < -0.05) "−" else "±") + soVn(kotlin.math.abs(lech)) + " phút")
                } else TheNho("Chưa tới nơi: không so với dự kiến")      // dự kiến là của cả tuyến, so với nửa chuyến là sai
            }
            Text("Tìm lại tuyến ${c.soLanTimLai} lần · đổi đường ${c.soLanDoi} lần", style = Chu.chuThich, modifier = Modifier.padding(top = 6.dp))
        }
    }
}

// ───────────────────────── Cài đặt ─────────────────────────

@Composable
private fun DongCaiDat(tieu: String, phu: String, phai: @Composable () -> Unit) {
    Row(Modifier.fillMaxWidth().padding(horizontal = 14.dp, vertical = 12.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        Column(Modifier.weight(1f)) {
            Text(tieu, style = Chu.thanVua.copy(fontSize = 14.5.sp), color = Mau.muc)
            Text(phu, style = Chu.chuThich, modifier = Modifier.padding(top = 2.dp))
        }
        phai()
    }
}

@Composable
private fun CongTac(bat: Boolean, doi: (Boolean) -> Unit) {
    Box(Modifier.width(46.dp).height(28.dp).clip(RoundedCornerShape(14.dp)).background(if (bat) Mau.nhan else Mau.vien2)
        .bamDuoc { doi(!bat) }.padding(3.dp), contentAlignment = if (bat) Alignment.CenterEnd else Alignment.CenterStart) {
        Box(Modifier.size(22.dp).clip(CircleShape).background(Color.White))
    }
}

@Composable
private fun <T> ChonNho(cac: List<Pair<T, String>>, dang: T, chon: (T) -> Unit) {
    Row(Modifier.clip(RoundedCornerShape(11.dp)).background(Mau.nen).padding(3.dp), horizontalArrangement = Arrangement.spacedBy(3.dp)) {
        cac.forEach { (gt, chu) ->
            Text(chu, style = Chu.phu.copy(fontSize = 12.5.sp, fontWeight = if (gt == dang) FontWeight.Medium else FontWeight.Normal),
                color = if (gt == dang) Color.White else Mau.mucPhu, maxLines = 1,
                modifier = Modifier.clip(RoundedCornerShape(9.dp)).background(if (gt == dang) Mau.muc else Color.Transparent)
                    .bamDuoc { chon(gt) }.padding(horizontal = 10.dp, vertical = 6.dp))
        }
    }
}

@Composable
private fun NutNho(chu: String, @DrawableRes icon: Int? = null, onClick: () -> Unit) {
    Row(Modifier.height(34.dp).clip(RoundedCornerShape(11.dp)).background(Mau.mat).border(1.5.dp, Mau.vien2, RoundedCornerShape(11.dp))
        .bamDuoc(onClick).padding(horizontal = 12.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
        if (icon != null) Icon24(icon, Mau.mucPhu, 16.dp)
        Text(chu, style = Chu.phu.copy(fontWeight = FontWeight.Medium), color = Mau.muc, maxLines = 1)
    }
}

@Composable
fun ManCaiDat(vm: MoHinhManHinh) {
    val ctx = LocalContext.current
    Column(Modifier.fillMaxSize().background(Mau.nen)) {
        DauManPhu("Cài đặt") { vm.manPhu = null }
        LazyColumn(Modifier.fillMaxWidth().weight(1f), contentPadding = PaddingValues(12.dp), verticalArrangement = Arrangement.spacedBy(14.dp)) {
            item {
                NhanNhom("Dẫn đường")
                Khung {
                    DongCaiDat("Giữ màn hình sáng", "Khi đang dẫn đường") { CongTac(vm.giuManHinh) { vm.datGiuManHinh(it) } }
                    Ke()
                    DongCaiDat("Mưa lúc lập tuyến", "Mặc định ô mưa ở màn chọn tuyến") {
                        ChonNho(listOf(CheDoMua.THEO_TROI to "Theo trời", CheDoMua.KHONG to "Không mưa"), vm.muaMacDinh) { vm.datMuaMacDinh(it) }
                    }
                    Ke()
                    DongCaiDat("Tua xe ảo", "Khi chạy lại dữ liệu đã thu") {
                        ChonNho(listOf(5 to "×5", 10 to "×10", 30 to "×30"), vm.tuaMacDinh) { vm.datTuaMacDinh(it) }
                    }
                }
            }
            item {
                NhanNhom("Vị trí")
                Khung {
                    DongCaiDat("Quyền vị trí", if (ViTriThat.coQuyen(ctx)) "Đã cho phép khi dùng app" else "Chưa cho phép · dùng điểm mẫu") {
                        NutNho("Mở cài đặt") {
                            ctx.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", ctx.packageName, null)))
                        }
                    }
                }
            }
            item {
                NhanNhom("Máy chủ")
                Khung {
                    val tt = vm.thongTin
                    DongCaiDat("API Né Kẹt", vm.ketQuaKiemApi ?: (tt?.let { "Kẹt xe có tới ${MoHinhManHinh.gioNgay(it.moiNhat)}" +
                        (it.khoangDuBao?.let { k -> " · dự báo tới ${MoHinhManHinh.gio(k.second)}" } ?: "") } ?: BuildConfig.API_GOC)) {
                        NutNho(if (vm.dangKiemApi) "Đang kiểm…" else "Kiểm tra") { if (!vm.dangKiemApi) vm.kiemTraApi() }
                    }
                }
            }
            item {
                NhanNhom("Dữ liệu trên máy")
                Khung {
                    DongCaiDat("Tìm gần đây", "${vm.ganDay.size} chỗ") { NutXoa("Xóa ${vm.ganDay.size} chỗ?", coChu = true) { vm.xoaGanDay() } }
                    Ke()
                    DongCaiDat("Lịch sử chuyến", "${vm.lichSu.size} chuyến") { NutXoa("Xóa ${vm.lichSu.size} chuyến?") { vm.xoaLichSu() } }
                }
            }
            item {
                Text("Né Kẹt ${BuildConfig.VERSION_NAME} · Bản đồ © OpenStreetMap, OpenFreeMap · Kẹt xe: TomTom · Mưa: Open-Meteo · " +
                    "Điểm ngập: PC08 · Tìm địa điểm: OpenStreetMap · Chữ: Lexend (SIL Open Font License 1.1)", style = Chu.chuThich,
                    modifier = Modifier.padding(horizontal = 4.dp).navigationBarsPadding())
            }
        }
    }
}

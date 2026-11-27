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
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.navigationBarsPadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.statusBarsPadding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.BasicTextField
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.focus.FocusRequester
import androidx.compose.ui.focus.focusRequester
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.em
import androidx.compose.ui.unit.sp
import vn.neket.app.MoHinhManHinh
import vn.neket.app.NguonDi
import vn.neket.app.OTim
import vn.neket.app.R
import vn.neket.app.TheViTri
import vn.neket.app.du_lieu.DiaDiem
import vn.neket.app.du_lieu.khoangCachM

// ───────────────────────── Màn 06: tìm điểm giao / điểm đi (thiet_ke_app/man_tim.py, QĐ-042) ─────────────────────────

@DrawableRes
fun iconNhom(nhom: String): Int = when (nhom) {
    "hoc" -> R.drawable.ic_hoc
    "y_te" -> R.drawable.ic_y_te
    "mua_sam" -> R.drawable.ic_mua_sam
    "tho_tu" -> R.drawable.ic_tho_tu
    "xe" -> R.drawable.ic_xe_buyt
    "duong" -> R.drawable.ic_duong
    "may_bay" -> R.drawable.ic_may_bay
    "cong_vien" -> R.drawable.ic_cay
    "an_uong" -> R.drawable.ic_an_uong
    "co_quan" -> R.drawable.ic_co_quan
    "khu" -> R.drawable.ic_tong_quan
    else -> R.drawable.ic_den_noi
}

fun chuCach(m: Double): String = if (m < 1000) "${(Math.round(m / 10) * 10)} m" else "${soVn(m / 1000)} km"

@Composable
private fun OVuong(@DrawableRes icon: Int, mau: Color = Mau.muc, nen: Color = Mau.nen, co: Int = 40, onClick: (() -> Unit)? = null) {
    Box(Modifier.size(co.dp).clip(RoundedCornerShape((co * 0.3f).dp)).background(nen)
        .then(if (onClick != null) Modifier.bamDuoc(onClick) else Modifier), contentAlignment = Alignment.Center) {
        Icon24(icon, mau, (co / 2).dp)
    }
}

@Composable
private fun ChamDi(viTri: Boolean) {
    if (viTri) Box(Modifier.size(14.dp).clip(CircleShape).background(Mau.nhan.copy(alpha = 0.22f)), contentAlignment = Alignment.Center) {
        Box(Modifier.size(10.dp).clip(CircleShape).background(Mau.nhan).border(2.dp, Color.White, CircleShape))
    } else Box(Modifier.size(12.dp).clip(CircleShape).background(Color.White).border(2.5.dp, Mau.muc, CircleShape))
}

@Composable
private fun ChamDen() = Box(Modifier.size(12.dp).clip(CircleShape).background(Mau.ket))

/** Chữ điểm đi theo nguồn: vị trí thật, điểm mẫu hay tự chọn. */
fun chuDiemDi(vm: MoHinhManHinh): Pair<String, String?> = when (vm.nguonDi) {
    NguonDi.VI_TRI -> "Vị trí của bạn" to vm.tenDiemDi.takeIf { it != "Vị trí của bạn" }?.let { "gần $it" }
    NguonDi.MAU -> vm.tenDiemDi to "điểm mẫu"
    NguonDi.CHON -> vm.tenDiemDi to null
}

@Composable
fun DongDiemDi(vm: MoHinhManHinh, modifier: Modifier = Modifier) {
    val (chinh, phu) = chuDiemDi(vm)
    Row(modifier.height(42.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
        ChamDi(vm.nguonDi == NguonDi.VI_TRI)
        Text(chinh, style = Chu.thanVua, color = Mau.muc, maxLines = 1, overflow = TextOverflow.Ellipsis,
            modifier = Modifier.weight(1f, fill = false))
        if (phu != null) Text("· $phu", style = Chu.phu, color = Mau.mucMo, maxLines = 1, overflow = TextOverflow.Ellipsis,
            modifier = Modifier.weight(1f, fill = false))
    }
}

@Composable
private fun OGo(vm: MoHinhManHinh, goiY: String, focus: FocusRequester) {
    BasicTextField(
        value = vm.cauTim, onValueChange = { vm.goTim(it) }, singleLine = true,
        textStyle = Chu.than.copy(color = Mau.muc, fontSize = 15.5.sp), cursorBrush = SolidColor(Mau.nhan),
        // Tắt tự sửa: bàn phím tiếng Anh sửa "bv tu du" thành "b to du" (thử trên máy ảo 27/11).
        keyboardOptions = KeyboardOptions(imeAction = ImeAction.Search, autoCorrectEnabled = false,
            capitalization = KeyboardCapitalization.None),
        keyboardActions = KeyboardActions(onSearch = { vm.ketQuaTim.firstOrNull()?.let { vm.chonKetQua(it) } }),
        modifier = Modifier.fillMaxWidth().focusRequester(focus),
        decorationBox = { o ->
            Row(Modifier.fillMaxWidth().height(42.dp).clip(RoundedCornerShape(12.dp)).background(Mau.nen)
                .border(1.5.dp, Mau.nhan, RoundedCornerShape(12.dp)).padding(start = 12.dp, end = 6.dp),
                verticalAlignment = Alignment.CenterVertically) {
                Box(Modifier.weight(1f)) {
                    if (vm.cauTim.isEmpty()) Text(goiY, style = Chu.than.copy(fontSize = 15.5.sp), color = Mau.mucMo, maxLines = 1)
                    o()
                }
                if (vm.cauTim.isNotEmpty()) OVuong(R.drawable.ic_xoa, Mau.mucPhu, Mau.vien, 30) { vm.goTim("") }
            }
        },
    )
}

@Composable
fun ManTim(vm: MoHinhManHinh, onViTriCuaToi: () -> Unit) {
    val o = vm.dangTim ?: return
    val focus = remember { FocusRequester() }
    LaunchedEffect(o) { focus.requestFocus() }
    val thamChieu = vm.viTri?.takeIf { vm.trongVung(it) } ?: vm.diemDi
    Column(Modifier.fillMaxSize().background(Mau.nen).statusBarsPadding().imePadding()) {
        TheTrang(Modifier.padding(start = 12.dp, end = 12.dp, top = 8.dp).fillMaxWidth()) {
            Row(Modifier.padding(10.dp), horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                OVuong(R.drawable.ic_quay_lai) { vm.dongTim() }
                Column(Modifier.weight(1f)) {
                    if (o == OTim.DI) {
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                            ChamDi(false); OGo(vm, "Đi từ đâu?", focus)
                        }
                        Box(Modifier.padding(start = 22.dp).fillMaxWidth().height(1.dp).background(Mau.vien))
                        Row(Modifier.height(42.dp).bamDuoc { vm.moTim(OTim.DEN) }, verticalAlignment = Alignment.CenterVertically,
                            horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                            ChamDen()
                            Text(vm.tenDiemDen ?: "Giao tới đâu?", style = Chu.thanVua,
                                color = if (vm.tenDiemDen != null) Mau.muc else Mau.mucMo, maxLines = 1, overflow = TextOverflow.Ellipsis)
                        }
                    } else {
                        DongDiemDi(vm, Modifier.bamDuoc { vm.moTim(OTim.DI) })
                        Box(Modifier.padding(start = 22.dp).fillMaxWidth().height(1.dp).background(Mau.vien))
                        Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                            ChamDen(); OGo(vm, "Giao tới đâu?", focus)
                        }
                    }
                }
            }
        }
        LazyColumn(Modifier.fillMaxWidth().weight(1f), contentPadding = androidx.compose.foundation.layout.PaddingValues(12.dp),
            verticalArrangement = Arrangement.spacedBy(18.dp)) {
            if (vm.cauTim.isBlank()) {
                item {
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Chip("Vị trí của tôi", R.drawable.ic_dinh_vi) { onViTriCuaToi() }
                        Chip("Chọn trên bản đồ", R.drawable.ic_tong_quan) { vm.chonTrenBanDo() }
                    }
                }
                if (vm.ganDay.isNotEmpty()) item {
                    NhanMuc("Gần đây")
                    DanhSach(vm.ganDay.toList(), "", { d -> khoangCachM(thamChieu.first, thamChieu.second, d.vi, d.kinh) }) {
                        vm.chonKetQua(it)
                    }
                }
                item {
                    NhanMuc("Gõ được gì")
                    TheDanhSach {
                        listOf(Triple(R.drawable.ic_hoc, "Trường, chợ, bệnh viện, sân bay, công viên, quán…", "cho ray"),
                            Triple(R.drawable.ic_duong, "Tên đường", "nguyen dinh chieu"),
                            Triple(R.drawable.ic_hem, "Số nhà đầu hẻm", "324 Dương Bá Trạc")).forEachIndexed { k, (ic, a, b) ->
                            if (k > 0) Box(Modifier.fillMaxWidth().height(1.dp).background(Mau.vien))
                            Row(Modifier.fillMaxWidth().bamDuoc { vm.goTim(b) }.padding(horizontal = 14.dp, vertical = 11.dp),
                                horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                OVuong(ic, Mau.mucPhu, co = 34)
                                Column {
                                    Text(a, style = Chu.than.copy(fontSize = 14.sp), color = Mau.muc)
                                    Spacer(Modifier.height(4.dp))
                                    Text(b, style = Chu.phu.copy(fontSize = 12.5.sp), color = Mau.muc,
                                        modifier = Modifier.clip(RoundedCornerShape(7.dp)).background(Mau.nen).padding(horizontal = 8.dp, vertical = 3.dp))
                                }
                            }
                        }
                    }
                    Spacer(Modifier.height(8.dp))
                    Text("Không dấu, viết tắt ĐH, BV, THPT đều được.", style = Chu.chuThich, modifier = Modifier.padding(start = 4.dp))
                }
                item {
                    Text("Địa điểm và đường trong vùng bản đồ, từ OpenStreetMap. Câu gõ chỉ gửi tới API Né Kẹt.",
                        style = Chu.chuThich, textAlign = TextAlign.Center, modifier = Modifier.fillMaxWidth().navigationBarsPadding())
                }
            } else {
                item {
                    when {
                        vm.loiTim != null -> {
                            NhanMuc("Chưa tìm được")
                            Text(vm.loiTim.orEmpty(), style = Chu.phu, color = Mau.chuKet, modifier = Modifier.padding(start = 4.dp))
                        }
                        vm.ketQuaTim.isEmpty() && vm.dangGoiTim -> NhanMuc("Đang tìm…")
                        vm.ketQuaTim.isEmpty() -> {
                            NhanMuc("Không thấy “${vm.cauTim.trim()}”")
                            Text("Thử gõ ngắn hơn (tên chính, bỏ chữ “đường”), hoặc chọn thẳng trên bản đồ.", style = Chu.phu,
                                modifier = Modifier.padding(start = 4.dp, bottom = 10.dp))
                            Chip("Chọn trên bản đồ", R.drawable.ic_tong_quan) { vm.chonTrenBanDo() }
                        }
                        else -> {
                            NhanMuc("${vm.ketQuaTim.size} kết quả · ưu tiên gần " +
                                if (vm.viTri?.let { vm.trongVung(it) } == true) "bạn" else "điểm đi")
                            DanhSach(vm.ketQuaTim, vm.cauTim, { d -> d.cachM?.toDouble() }) { vm.chonKetQua(it) }
                        }
                    }
                }
            }
        }
    }
}

@Composable
private fun NhanMuc(chu: String) {
    Text(chu.uppercase(), style = Chu.nhan.copy(fontSize = 11.5.sp, letterSpacing = 0.07.em), color = Mau.mucMo,
        modifier = Modifier.padding(start = 4.dp, bottom = 8.dp))
}

@Composable
private fun TheDanhSach(noiDung: @Composable () -> Unit) {
    Column(Modifier.fillMaxWidth().clip(RoundedCornerShape(18.dp)).background(Mau.mat)
        .border(1.dp, Mau.muc.copy(alpha = 0.06f), RoundedCornerShape(18.dp))) { noiDung() }
}

@Composable
private fun DanhSach(ds: List<DiaDiem>, cau: String, cach: (DiaDiem) -> Double?, onChon: (DiaDiem) -> Unit) {
    TheDanhSach {
        ds.forEachIndexed { k, d ->
            if (k > 0) Box(Modifier.fillMaxWidth().height(1.dp).background(Mau.vien))
            DongKetQua(d, cau.isNotBlank(), cach(d)) { onChon(d) }
        }
    }
}

@Composable
private fun DongKetQua(d: DiaDiem, toDam: Boolean, cachM: Double?, onClick: () -> Unit) {
    val ten = sachTen(d.ten)
    val chu = buildAnnotatedString {
        append(ten)
        val dam = SpanStyle(fontWeight = FontWeight.SemiBold, color = Mau.muc)
        if (!toDam) addStyle(dam, 0, ten.length)
        else d.dam.forEach { r -> if (r.first >= 0 && r.last < ten.length) addStyle(dam, r.first, r.last + 1) }
    }
    Row(Modifier.fillMaxWidth().bamDuoc(onClick).padding(horizontal = 14.dp, vertical = 11.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
        OVuong(iconNhom(d.nhom))
        Column(Modifier.weight(1f)) {
            Text(chu, style = Chu.than.copy(lineHeight = 19.sp), color = Mau.mucPhu, maxLines = 2, overflow = TextOverflow.Ellipsis)
            if (d.phu.isNotEmpty()) Text(sachTen(d.phu), style = Chu.phu.copy(fontSize = 12.5.sp), color = Mau.mucMo,
                maxLines = 1, overflow = TextOverflow.Ellipsis, modifier = Modifier.padding(top = 2.dp))
        }
        if (cachM != null) Text(chuCach(cachM), style = Chu.phu.copy(fontSize = 12.5.sp), maxLines = 1)
    }
}

// ───────────────────────── Màn 07: vị trí (thẻ tự vẽ, trước / sau hộp thoại quyền của Android) ─────────────────────────

@Composable
fun KhayViTri(vm: MoHinhManHinh, onChoPhep: () -> Unit, onThuLai: () -> Unit, onMoCaiDat: () -> Unit) {
    val the = vm.theViTri ?: return
    Box(Modifier.fillMaxSize()) {
        Box(Modifier.fillMaxSize().background(Mau.muc.copy(alpha = 0.38f)).bamDuoc { vm.theViTri = null })
        KhayDuoi(Modifier.align(Alignment.BottomCenter)) {
            when (the) {
                TheViTri.XinQuyen -> {
                    OVuong(R.drawable.ic_dinh_vi, Mau.nhan, Mau.nhanNhat, 56)
                    Spacer(Modifier.height(14.dp))
                    Text("Cho Né Kẹt biết bạn đang ở đâu?", style = Chu.tieuDe, color = Mau.muc)
                    Spacer(Modifier.height(8.dp))
                    listOf(Triple(R.drawable.ic_xe_may, "Điểm đi là chỗ bạn đứng", "Khỏi chọn tay mỗi chuyến giao."),
                        Triple(R.drawable.ic_tong_quan, "Bản đồ mở ra quanh bạn", "Thấy ngay kẹt xe gần mình."),
                        Triple(R.drawable.ic_den_noi, "Gọi tên chỗ bạn đứng", "Ví dụ: “gần Chợ Bến Thành”.")).forEachIndexed { k, (ic, a, b) ->
                        if (k > 0) Box(Modifier.fillMaxWidth().height(1.dp).background(Mau.vien))
                        Row(Modifier.padding(vertical = 9.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                            Icon24(ic, Mau.mucPhu, 20.dp)
                            Column {
                                Text(a, style = Chu.thanVua.copy(fontSize = 14.5.sp), color = Mau.muc)
                                Text(b, style = Chu.phu)
                            }
                        }
                    }
                    Text("Vị trí chỉ gửi tới API Né Kẹt khi tìm tuyến hoặc gọi tên chỗ. Bấm cho phép thì Android hỏi thêm " +
                        "một lần bằng hộp thoại của hệ thống.", style = Chu.chuThich, modifier = Modifier.padding(top = 6.dp, bottom = 14.dp))
                    NutChinh("Cho phép dùng vị trí", icon = R.drawable.ic_dinh_vi) { onChoPhep() }
                    Spacer(Modifier.height(10.dp))
                    NutPhu("Để sau, dùng điểm mẫu", Modifier.fillMaxWidth()) { vm.dungDiemMau() }
                }
                else -> {
                    val (tieu, noi, nut) = when (the) {
                        TheViTri.TuChoi -> Triple("Chưa có quyền vị trí",
                            "Né Kẹt vẫn chạy: điểm đi tạm là Chợ Bến Thành, hoặc gõ điểm đi trong ô tìm. Muốn bật lại thì mở cài đặt quyền của app.",
                            "Mở cài đặt")
                        TheViTri.KhongLayDuoc -> Triple("Chưa lấy được vị trí",
                            "Định vị của máy đang tắt, hoặc chưa bắt được tín hiệu sau 15 giây. Tạm lấy điểm đi là Chợ Bến Thành.", "Thử lại")
                        is TheViTri.NgoaiVung -> Triple("Bạn đang ở ngoài vùng có dữ liệu",
                            "Vị trí của bạn cách Chợ Bến Thành ${soNghin(the.cachKm)} km. Né Kẹt mới có kẹt xe TomTom của khoảng " +
                                "13 × 15 km quanh trung tâm TP.HCM, nên tạm lấy điểm đi là Chợ Bến Thành.", "Thử lại")
                        else -> Triple("", "", "")
                    }
                    Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                        OVuong(R.drawable.ic_canh_bao, Mau.muc, Mau.nen, 44)
                        Column(Modifier.weight(1f)) {
                            Text(tieu, style = Chu.tieuDe.copy(fontSize = 17.sp), color = Mau.muc)
                            Spacer(Modifier.height(4.dp))
                            Text(noi, style = Chu.phu)
                        }
                    }
                    Spacer(Modifier.height(16.dp))
                    Row(horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                        NutPhu(nut, Modifier.weight(1f)) { if (the == TheViTri.TuChoi) onMoCaiDat() else onThuLai() }
                        NutChinh("Dùng điểm mẫu", Modifier.weight(1.3f)) { vm.dungDiemMau() }
                    }
                }
            }
        }
    }
}

/** 13405.2 -> "13.405" (dấu chấm ngăn nghìn); dưới 100 km giữ một số lẻ. */
fun soNghin(km: Double): String =
    if (km < 100) soVn(km) else String.format(java.util.Locale.US, "%,d", Math.round(km)).replace(',', '.')

package vn.neket.app

import android.content.Intent
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.horizontalScroll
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
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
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
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.viewinterop.AndroidView
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.viewmodel.compose.viewModel
import org.maplibre.android.MapLibre
import org.maplibre.android.camera.CameraPosition
import org.maplibre.android.geometry.LatLng
import org.maplibre.android.maps.MapLibreMapOptions
import org.maplibre.android.maps.MapView
import org.maplibre.android.maps.Style
import vn.neket.app.du_lieu.LoiApi
import vn.neket.app.du_lieu.PhuongAn
import vn.neket.app.du_lieu.ViTriThat
import vn.neket.app.giao_dien.Chip
import vn.neket.app.giao_dien.Chu
import vn.neket.app.giao_dien.DongDiemDi
import vn.neket.app.giao_dien.Icon24
import vn.neket.app.giao_dien.KhayDuoi
import vn.neket.app.giao_dien.KhayViTri
import vn.neket.app.giao_dien.ManCaiDat
import vn.neket.app.giao_dien.ManLichSu
import vn.neket.app.giao_dien.ManTim
import vn.neket.app.giao_dien.chuCach
import vn.neket.app.giao_dien.khoangCach
import vn.neket.app.giao_dien.LopBanDo
import vn.neket.app.giao_dien.ManDanDuong
import vn.neket.app.giao_dien.Mau
import vn.neket.app.giao_dien.NutChinh
import vn.neket.app.giao_dien.NutTron
import vn.neket.app.giao_dien.PhanDoanThoiGian
import vn.neket.app.giao_dien.ThanhMuc
import vn.neket.app.giao_dien.TheNho
import vn.neket.app.giao_dien.TheThongBao
import vn.neket.app.giao_dien.TheTrang
import vn.neket.app.giao_dien.bamDuoc
import vn.neket.app.giao_dien.sachTen
import vn.neket.app.giao_dien.soVn

class ManHinhChinh : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        MapLibre.getInstance(this)
        enableEdgeToEdge()
        // Bản debug: nhận chuyến thử qua intent (adb), xem README. Bản phát hành bỏ qua.
        val thu = if (BuildConfig.DEBUG && intent.hasExtra("den_vi") && intent.hasExtra("den_kinh"))
            Triple(intent.getFloatExtra("den_vi", 0f).toDouble(), intent.getFloatExtra("den_kinh", 0f).toDouble(), intent.getStringExtra("gio_di"))
        else null
        setContent { UngDung(chuyenThu = thu) }
    }
}

private val TEN_PA = mapOf("toi_uu" to "Tối ưu", "nhanh_nhat" to "Nhanh nhất", "ngan_nhat" to "Ngắn nhất")

@Composable
fun UngDung(vm: MoHinhManHinh = viewModel(), chuyenThu: Triple<Double, Double, String?>? = null) {
    LaunchedEffect(vm.trangThai, chuyenThu) {
        if (chuyenThu != null && vm.trangThai is TrangThai.SanSang && vm.diemDen == null)
            vm.moChuyenThu(chuyenThu.first to chuyenThu.second, chuyenThu.third)
    }
    // Vị trí thật (màn 07): chỉ xin quyền khi người dùng bấm; đã có quyền thì lấy lặng lẽ một lần lúc mở app.
    val ctx = LocalContext.current
    val layViTri: (Boolean, Boolean) -> Unit = { imLang, layMoi ->
        vm.batDauLayViTri(); ViTriThat.lay(ctx, layMoi) { vm.nhanViTri(it, imLang) }
    }
    val xinQuyen = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) { kq ->
        if (kq.values.any { it }) layViTri(false, false) else vm.theViTri = TheViTri.TuChoi
    }
    // Bấm nút vị trí: luôn lấy lại (vị trí biết trong 2 phút thì dùng luôn, ViTriThat) rồi đưa bản đồ về đó.
    val bamViTri: () -> Unit = { if (ViTriThat.coQuyen(ctx)) layViTri(false, false) else vm.theViTri = TheViTri.XinQuyen }
    LaunchedEffect(Unit) { if (ViTriThat.coQuyen(ctx)) layViTri(true, false) }

    // Dẫn bằng GPS thật (màn 09): nghe vị trí liên tục suốt chuyến, dừng khi kết thúc.
    val danGps = vm.chuyen != null && vm.cheDoDan == CheDoDan.GPS
    androidx.compose.runtime.DisposableEffect(danGps) {
        val dung = if (danGps) ViTriThat.theoDoi(ctx) { vm.nhanViTriDan(it) } else ({})
        onDispose { dung() }
    }

    // Giữ màn hình sáng suốt chuyến (cài đặt, mặc định bật).
    val view = androidx.compose.ui.platform.LocalView.current
    val giuSang = vm.chuyen != null && vm.giuManHinh
    androidx.compose.runtime.DisposableEffect(giuSang) {
        view.keepScreenOn = giuSang
        onDispose { view.keepScreenOn = false }
    }

    BackHandler(enabled = vm.diemDen != null || vm.dangTim != null || vm.theViTri != null || vm.manPhu != null) {
        when {
            vm.theViTri != null -> vm.theViTri = null
            vm.manPhu != null -> vm.manPhu = null
            vm.dangTim != null -> vm.dongTim()
            vm.chuyen != null -> vm.ketThucDi()
            else -> vm.boChonTuyen()
        }
    }
    Box(Modifier.fillMaxSize().background(Mau.nen)) {
        BanDo(vm)
        when (val tt = vm.trangThai) {
            is TrangThai.Loi -> Box(Modifier.fillMaxSize().statusBarsPadding().padding(top = 110.dp)) { TheLoi(tt.loi) { vm.napLai() } }
            else -> when {
                vm.chuyen != null -> ManDanDuong(vm)
                vm.manPhu == ManPhu.LICH_SU -> ManLichSu(vm)
                vm.manPhu == ManPhu.CAI_DAT -> ManCaiDat(vm)
                vm.dangTim != null -> ManTim(vm) { vm.dongTim(); bamViTri() }
                vm.diemDen == null -> TrangChu(vm, bamViTri)
                else -> ChonTuyen(vm)
            }
        }
        vm.ngapChon?.let { d ->
            if (vm.chuyen == null && vm.dangTim == null)
                Box(Modifier.statusBarsPadding().padding(top = if (vm.diemDen == null) 120.dp else 200.dp)) { TheNgap(d) { vm.ngapChon = null } }
        }
        if (vm.chuyen == null) KhayViTri(vm,
            onChoPhep = { vm.theViTri = null; xinQuyen.launch(ViTriThat.QUYEN) },
            onThuLai = { if (ViTriThat.coQuyen(ctx)) layViTri(false, true) else vm.theViTri = TheViTri.XinQuyen },
            onMoCaiDat = {
                ctx.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", ctx.packageName, null)))
            })
    }
}

// ───────────────────────── Bản đồ ─────────────────────────

@Composable
private fun BanDo(vm: MoHinhManHinh) {
    val ctx = LocalContext.current
    val vong = LocalLifecycleOwner.current.lifecycle
    // TextureView: SurfaceView mặc định của MapLibre văng ở khung hình đầu trên máy ảo (SIGSEGV RenderThread, 26/11).
    val mapView = remember { MapView(ctx, MapLibreMapOptions.createFromAttributes(ctx).textureMode(true)).apply { onCreate(null) } }
    var lop by remember { mutableStateOf<LopBanDo?>(null) }
    val mat = LocalDensity.current

    DisposableEffect(vong) {
        val qs = LifecycleEventObserver { _, e ->
            when (e) {
                Lifecycle.Event.ON_START -> mapView.onStart()
                Lifecycle.Event.ON_RESUME -> mapView.onResume()
                Lifecycle.Event.ON_PAUSE -> mapView.onPause()
                Lifecycle.Event.ON_STOP -> mapView.onStop()
                else -> {}
            }
        }
        vong.addObserver(qs)
        onDispose { vong.removeObserver(qs); mapView.onDestroy() }
    }
    LaunchedEffect(mapView) {
        mapView.getMapAsync { map ->
            map.uiSettings.isLogoEnabled = false
            map.uiSettings.isAttributionEnabled = false      // ghi nguồn bằng chữ trong khay dưới
            map.uiSettings.isCompassEnabled = false
            map.uiSettings.isRotateGesturesEnabled = false
            map.uiSettings.isTiltGesturesEnabled = false
            map.cameraPosition = CameraPosition.Builder().target(LatLng(10.7745, 106.6890)).zoom(13.2).build()
            val kieu = ctx.assets.open("ban_do_nen.json").bufferedReader().readText()
            map.setStyle(Style.Builder().fromJson(kieu)) { style -> lop = LopBanDo(map, style, ctx) }
            map.addOnMapLongClickListener { p -> vm.giuLau(p.latitude to p.longitude); true }
            map.addOnMapClickListener { p ->
                val stt = lop?.ngapTai(p)
                if (stt != null) vm.chonNgap(stt) else vm.ngapChon = null
                stt != null
            }
            map.addOnCameraIdleListener { vm.khungNhin = map.projection.visibleRegion.latLngBounds }
        }
    }
    val l = lop
    val dangDi = vm.chuyen != null
    val lopVe = if (vm.diemDen != null && vm.lopTuyen != null) vm.lopTuyen else vm.lopDangXem
    val coLopNgap = vm.hienNgapMua || vm.hienNgapTrieu
    LaunchedEffect(l, vm.doan, lopVe, vm.diemDen, dangDi, coLopNgap) {
        // Bật lớp điểm ngập ở trang chủ thì lớp kẹt mờ đi cho đoạn ngập nổi lên (thiết kế màn 08).
        l?.datKet(vm.doan, lopVe, when { dangDi -> 0.3f; vm.diemDen == null -> if (coLopNgap) 0.35f else 0.9f; else -> 0.45f })
    }
    LaunchedEffect(l, vm.diemDen, dangDi) { l?.datDiem(if (vm.diemDen != null && !dangDi) vm.diemDi else null, vm.diemDen) }
    // Đang dẫn đường và còn trên tuyến thì chỉ hiện mũi tên xe; chấm GPS thô chỉ hiện khi lệch tuyến (khỏi hai chấm chồng nhau).
    LaunchedEffect(l, vm.viTri, vm.chuyen, vm.lechTuyen) {
        l?.datViTri(vm.viTri?.takeIf { vm.trongVung(it) && (vm.chuyen == null || vm.lechTuyen) })
    }
    val ngapVe = vm.ngapDangVe
    LaunchedEffect(l, ngapVe) { l?.datNgap(ngapVe) }
    LaunchedEffect(l, vm.nhinViTri) { if (vm.nhinViTri > 0 && vm.diemDen == null) vm.viTri?.let { l?.bayToi(it) } }
    LaunchedEffect(l, vm.tuyen, vm.chon, dangDi) { l?.datTuyen(if (dangDi) emptyList() else vm.tuyen?.phuongAn?.values.orEmpty(), vm.chon) }
    LaunchedEffect(l, vm.tuyen) {
        val t = vm.tuyen ?: return@LaunchedEffect
        with(mat) { l?.nhinTuyen(t.phuongAn.values, 190.dp.roundToPx(), 470.dp.roundToPx(), 36.dp.roundToPx()) }
    }
    // Dẫn đường: vẽ lại theo từng bước xe ảo; camera bám xe, hoặc nhìn tổng quan phần còn lại.
    var daZoom by remember { mutableStateOf(false) }
    LaunchedEffect(l, vm.nhip, vm.chuyen, vm.hoiDoi) {
        val c = vm.chuyen
        l?.datDanDuong(c)
        if (c == null) {
            // Hết chuyến: trả bản đồ thẳng hướng Bắc; còn ở màn chọn tuyến thì khung lại các tuyến.
            if (daZoom) {
                l?.veThang()
                vm.tuyen?.let { t -> with(mat) { l?.nhinTuyen(t.phuongAn.values, 190.dp.roundToPx(), 470.dp.roundToPx(), 36.dp.roundToPx()) } }
            }
            daZoom = false; return@LaunchedEffect
        }
        if (vm.theoXe) {
            // GPS: lệch tuyến thì bám chỗ người đang đứng (hướng theo đường GPS vừa đi), không bám điểm bắt trên tuyến cũ;
            // GPS 1 lần/giây nên lướt chậm hơn.
            val p = if (vm.lechTuyen) vm.viTri ?: c.viTri() else c.viTri()
            val h = if (vm.lechTuyen) vm.huongGps ?: c.huong() else c.huong()
            // Khay hỏi đổi tuyến / đến nơi cao hơn khay thường: đẩy xe lên để khay không che mũi tên (thử 27/11).
            val duoi = if (vm.hoiDoi != null || c.xong) 450.dp else 300.dp
            with(mat) {
                l?.theoXe(p, h, !daZoom, if (vm.cheDoDan == CheDoDan.GPS) 900 else 190, 330.dp.roundToPx(), duoi.roundToPx())
            }
            daZoom = true
        }
    }
    LaunchedEffect(l, vm.theoXe) {
        val c = vm.chuyen ?: return@LaunchedEffect
        if (!vm.theoXe) with(mat) { l?.nhinDanDuong(c, 200.dp.roundToPx(), 380.dp.roundToPx(), 40.dp.roundToPx()) }
        else daZoom = false
    }
    AndroidView({ mapView }, Modifier.fillMaxSize())
}

// ───────────────────────── Màn 01 / 05: kẹt xe bây giờ & dự báo ─────────────────────────

@Composable
private fun TrangChu(vm: MoHinhManHinh, bamViTri: () -> Unit) {
    Box(Modifier.fillMaxSize()) {
        Column(Modifier.statusBarsPadding().padding(horizontal = 12.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            TheTrang(Modifier.fillMaxWidth().bamDuoc { vm.moTim(OTim.DEN) }) {
                Row(Modifier.height(54.dp).padding(start = 10.dp, end = 8.dp), verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    Image(painterResource(R.drawable.ic_logo), null, Modifier.size(34.dp))
                    Column(Modifier.weight(1f)) {
                        Text("Giao tới đâu?", style = Chu.than, color = Mau.mucMo)
                        Text("Tên chỗ, tên đường, số hẻm…", style = Chu.chuThich, maxLines = 1)
                    }
                    Box(Modifier.size(40.dp).clip(RoundedCornerShape(12.dp)).background(Mau.nen), contentAlignment = Alignment.Center) {
                        Icon24(R.drawable.ic_tim, Mau.muc, 20.dp)
                    }
                }
            }
            val lop = vm.lopDangXem
            if (vm.tam == 0) {
                vm.lopBayGio?.let { ChipMoi("TomTom lúc ${MoHinhManHinh.gioNgay(it.lanChup)} · 5 phút/lần", Mau.thong) }
            } else {
                Row(Modifier.clip(RoundedCornerShape(15.dp)).background(Mau.nhan).padding(horizontal = 12.dp, vertical = 6.dp),
                    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Icon24(R.drawable.ic_dong_ho, Color.White, 16.dp)
                    Text("Đang xem dự báo · ${vm.tam} phút nữa", style = Chu.phu, color = Color.White)
                }
            }
            vm.goiYGiuLau?.let { ChipMoi(it, Mau.nhan) }
            if (vm.dangLayViTri) ChipMoi("Đang lấy vị trí…", Mau.nhan)
            if (vm.trangThai is TrangThai.DangNap) ChipMoi("Đang nạp kẹt xe từ API…", Mau.dong)
            if (lop == null && vm.tam != 0 && vm.loiDuBao == null) ChipMoi("Đang nạp dự báo…", Mau.dong)
        }
        // Màn 10 / 11: hai nút tròn dưới ô tìm, bên phải (chỗ Figma màn 01 để nút lớp).
        Column(Modifier.align(Alignment.TopEnd).statusBarsPadding().padding(top = 74.dp, end = 12.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)) {
            NutTron(R.drawable.ic_lich_su) { vm.manPhu = ManPhu.LICH_SU }
            NutTron(R.drawable.ic_dieu_chinh) { vm.manPhu = ManPhu.CAI_DAT }
        }
        Column(Modifier.align(Alignment.BottomCenter)) {
            Box(Modifier.fillMaxWidth().padding(end = 12.dp, bottom = 12.dp), contentAlignment = Alignment.CenterEnd) {
                NutTron(R.drawable.ic_dinh_vi, Mau.nhan) { bamViTri() }
            }
            KhayDuoi { NoiDungKhayKet(vm) }
        }
    }
}

@Composable
private fun ChipMoi(chu: String, mauCham: Color) {
    Row(Modifier.clip(RoundedCornerShape(15.dp)).background(Color.White.copy(alpha = 0.94f))
        .border(1.dp, Mau.muc.copy(alpha = 0.08f), RoundedCornerShape(15.dp)).padding(horizontal = 12.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        Box(Modifier.size(8.dp).clip(CircleShape).background(mauCham))
        Text(chu, style = Chu.phu.copy(fontSize = 12.sp))
    }
}

@Composable
private fun NoiDungKhayKet(vm: MoHinhManHinh) {
    val lop = vm.lopDangXem
    val tl = vm.tyLe(lop)
    if (vm.tam == 0) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Text("Kẹt xe quanh bạn", style = Chu.tieuDe, color = Mau.muc)
            if (tl != null) Text("${soVn(tl.km, 0)} km đường chính", style = Chu.phu)
        }
    } else {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            val tieu = lop?.khungDich?.let { "Dự báo ${MoHinhManHinh.gio(it)}–${MoHinhManHinh.gioCong(it, 15.0)}" } ?: "Dự báo ${vm.tam} phút"
            Text(tieu, style = Chu.tieuDe, color = Mau.muc)
            TheNho("GBM + hồ sơ", nen = Mau.nhanNhat, mauChu = Mau.nhanDam)
        }
    }
    Spacer(Modifier.height(12.dp))
    PhanDoanThoiGian(vm.tam) { vm.chonTam(it) }
    Spacer(Modifier.height(14.dp))
    when {
        vm.loiDuBao != null && vm.tam != 0 -> Text("Chưa có dự báo: ${vm.loiDuBao}", style = Chu.phu, color = Mau.chuKet)
        tl != null -> ThanhMuc(tl)
        else -> Text("Đang nạp…", style = Chu.phu)
    }
    if (vm.tam != 0 && tl != null) {
        val bg = vm.tyLe(vm.lopBayGio)
        if (bg != null) {
            Spacer(Modifier.height(12.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf("Kẹt" to (bg.ket to tl.ket), "Đông" to (bg.dong to tl.dong), "Thông" to (bg.thong to tl.thong)).forEach { (ten, ab) ->
                    Column(Modifier.weight(1f).clip(RoundedCornerShape(12.dp)).background(Mau.nen).padding(horizontal = 12.dp, vertical = 9.dp)) {
                        Text(ten, style = Chu.chuThich)
                        Text("${Math.round(ab.first)}% → ${Math.round(ab.second)}%", style = Chu.thanVua.copy(fontSize = 14.sp, fontWeight = FontWeight.SemiBold), color = Mau.muc, maxLines = 1)
                    }
                }
            }
        }
    }
    Spacer(Modifier.height(12.dp))
    Text(if (vm.tam == 0) "Mức = tốc độ lúc này so với lúc đường trống: kẹt dưới 40%, đông 40–75%, thông từ 75%."
         else "Sai số trung bình khi chấm trên dữ liệu mới (13–26/11): 6,4 điểm % ở tầm 30 phút.", style = Chu.chuThich)
    if (vm.tam == 0) {
        // Hai nút lớp như Figma màn 01: vẽ điểm dễ ngập (PC08) lên bản đồ, bấm vào đoạn tô để đọc mô tả.
        Spacer(Modifier.height(12.dp))
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Chip("Điểm dễ ngập", R.drawable.ic_mua, bat = vm.hienNgapMua) { vm.batLopNgap(true) }
            Chip("Triều cường", R.drawable.ic_trieu, bat = vm.hienNgapTrieu) { vm.batLopNgap(false) }
        }
    }
    Spacer(Modifier.height(8.dp))
    Text("Bản đồ © OpenStreetMap, OpenFreeMap · Kẹt xe: TomTom" + if (vm.hienNgapMua || vm.hienNgapTrieu) " · Ngập: PC08" else "",
        style = Chu.chuThich.copy(fontSize = 10.sp))
}

// ───────────────────────── Màn 02: chọn tuyến ─────────────────────────

@Composable
private fun ChonTuyen(vm: MoHinhManHinh) {
    val den = vm.diemDen ?: return
    Box(Modifier.fillMaxSize()) {
        TheTrang(Modifier.statusBarsPadding().padding(12.dp).fillMaxWidth()) {
            Column(Modifier.padding(start = 12.dp, end = 12.dp, top = 12.dp, bottom = 12.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Box(Modifier.size(40.dp).clip(RoundedCornerShape(12.dp)).background(Mau.nen).bamDuoc { vm.boChonTuyen() },
                        contentAlignment = Alignment.Center) { Icon24(R.drawable.ic_quay_lai, Mau.muc, 20.dp) }
                    Column(Modifier.weight(1f)) {
                        DongDiemDi(vm, Modifier.fillMaxWidth().bamDuoc { vm.moTim(OTim.DI) })
                        Box(Modifier.padding(start = 22.dp).fillMaxWidth().height(1.dp).background(Mau.vien))
                        Row(Modifier.fillMaxWidth().height(42.dp).bamDuoc { vm.moTim(OTim.DEN) },
                            verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                            Box(Modifier.size(12.dp).clip(CircleShape).background(Mau.ket))
                            Text(vm.tenDiemDen ?: String.format(java.util.Locale.US, "Điểm đã chọn  %.5f, %.5f", den.first, den.second),
                                style = Chu.thanVua, color = Mau.muc, maxLines = 1, overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                        }
                    }
                }
                vm.goiYGiuLau?.let { Spacer(Modifier.height(6.dp)); Text(it, style = Chu.phu, color = Mau.nhanDam) }
                Spacer(Modifier.height(10.dp))
                // Ba ô không đủ chỗ trên máy hẹp ("Triều tắt" bị cắt, 27/11): cho vuốt ngang.
                Row(Modifier.horizontalScroll(androidx.compose.foundation.rememberScrollState()), horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                    // Bấm để đổi giờ đi: mới nhất / chạy lại một lúc trong dữ liệu đã thu (có lần chụp sau đó để kiểm tra lại).
                    val lc = vm.tuyen?.lanChup ?: vm.gioDi ?: vm.lopBayGio?.lanChup
                    if (lc != null) Chip(MoHinhManHinh.gioNgay(lc) + if (vm.gioDi == null) " · mới nhất" else "",
                        R.drawable.ic_dong_ho, bat = true) { vm.doiGioDi() }
                    // Mưa: mặc định theo trời lúc đi (Open-Meteo); bấm để giả sử không mưa / mưa vừa / mưa to.
                    Chip(chuMua(vm), R.drawable.ic_mua, bat = vm.cheDoMua != CheDoMua.THEO_TROI || vm.muaTuyen >= 1) { vm.doiMua() }
                    Chip(if (vm.trieuCuong) "Triều cường" else "Triều tắt", R.drawable.ic_trieu, bat = vm.trieuCuong) { vm.doiTrieu() }
                }
                ghiChuMua(vm)?.let { Spacer(Modifier.height(8.dp)); Text(it, style = Chu.chuThich) }
            }
        }
        KhayDuoi(Modifier.align(Alignment.BottomCenter)) {
            val t = vm.tuyen
            when {
                vm.dangTimTuyen -> {
                    Text("Đang tìm 3 cách đi…", style = Chu.tieuDe, color = Mau.muc)
                    Spacer(Modifier.height(6.dp))
                    Text("API tính tuyến theo kẹt xe lần chụp mới nhất (lần đầu có thể mất vài giây).", style = Chu.phu)
                }
                vm.loiTuyen != null -> {
                    Text("Chưa tìm được tuyến", style = Chu.tieuDe, color = Mau.muc)
                    Spacer(Modifier.height(6.dp))
                    Text(vm.loiTuyen.orEmpty(), style = Chu.phu, color = Mau.chuKet)
                    Spacer(Modifier.height(12.dp))
                    NutChinh("Thử lại", icon = R.drawable.ic_thu_lai) { vm.chonDiemDen(den) }
                }
                t != null -> {
                    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
                        Text("${t.phuongAn.size} cách đi", style = Chu.tieuDe, color = Mau.muc)
                        Text("Theo kẹt xe lúc ${MoHinhManHinh.gio(t.lanChup)}", style = Chu.phu)
                    }
                    Spacer(Modifier.height(10.dp))
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        t.phuongAn.values.forEach { pa -> ThePhuongAn(pa, pa.ma == vm.chon, t.lanChup, ghiChu(pa, t.phuongAn)) { vm.chon = pa.ma } }
                    }
                    Spacer(Modifier.height(10.dp))
                    vm.loiDanDuong?.let { Text(it, style = Chu.phu, color = Mau.chuKet); Spacer(Modifier.height(8.dp)) }
                    when {
                        vm.coTheDanGps -> {
                            Text("Dẫn theo GPS thật từ chỗ bạn đứng, kẹt xe lần chụp mới nhất. Lệch tuyến thì tự tìm đường mới; " +
                                "có đường nhanh hơn thì vẫn hỏi.", style = Chu.chuThich)
                            Spacer(Modifier.height(8.dp))
                        }
                        vm.gioDi == null -> {
                            Text("Điểm đi không phải chỗ bạn đứng nên chạy bằng xe ảo. Dữ liệu mới nhất không còn lần chụp nào sau đó, " +
                                "nên sẽ không có lần kiểm tra lại: bấm ô giờ ở trên để chạy lại một lúc trong dữ liệu đã thu.", style = Chu.chuThich)
                            Spacer(Modifier.height(8.dp))
                        }
                    }
                    NutChinh(if (vm.dangMoDanDuong) "Đang mở dẫn đường…" else "Bắt đầu đi", icon = R.drawable.ic_xe_may,
                        bat = !vm.dangMoDanDuong) { vm.batDauDi() }
                }
            }
        }
    }
}

/** "Qua 1 chỗ sửa đường · Cộng Hòa, sau 3,5 km" — đếm theo loại, gọi tên chỗ gần nhất. */
private fun chuCanhBaoTuyen(ds: List<vn.neket.app.du_lieu.CanhBao>): String {
    val sua = ds.count { it.laSuaDuong }
    val loai = listOfNotNull(sua.takeIf { it > 0 }?.let { "$it chỗ sửa đường" },
        (ds.size - sua).takeIf { it > 0 }?.let { "$it chỗ báo đóng" }).joinToString(", ")
    val dau = ds.minBy { it.cachM }
    val o = if (dau.cachM < 30) "ngay đầu tuyến" else "sau ${khoangCach(dau.cachM)}"
    return "Qua $loai · ${sachTen(dau.ten ?: "đường không tên")}, $o"
}

/** Câu giải thích khi tuyến đang chọn không phải nhanh nhất — chỉ nói điều số liệu cho thấy. */
private fun ghiChu(pa: PhuongAn, tat: Map<String, PhuongAn>): String? {
    val nhanh = tat["nhanh_nhat"] ?: return null
    if (pa.ma == "nhanh_nhat") return null
    if (pa.canh == nhanh.canh) return "Lúc này đường tối ưu trùng đường nhanh nhất (QĐ-031)."
    val cham = pa.phut - nhanh.phut
    val bot = nhanh.soReTraiLon - pa.soReTraiLon
    val ne = nhanh.mNgap - pa.mNgap                     // chỉ > 0 khi đang tính mưa ≥ 1 mm/h / triều cường
    val lyDo = buildList {
        if (bot > 0) add("bớt $bot lần rẽ trái qua đường lớn")
        if (ne >= 10) add("tránh ${chuCach(ne)} đường dễ ngập")
    }.joinToString(", ")
    return when {
        cham > 0.05 && lyDo.isNotEmpty() -> "Chậm hơn “Nhanh nhất” ${soVn(cham)} phút nhưng $lyDo."
        cham > 0.05 -> "Chậm hơn “Nhanh nhất” ${soVn(cham)} phút."
        lyDo.isNotEmpty() -> "Nhanh bằng “Nhanh nhất” mà $lyDo."
        else -> null
    }
}

@Composable
private fun ThePhuongAn(pa: PhuongAn, chon: Boolean, lanChup: String, ghiChu: String?, onClick: () -> Unit) {
    val vien = if (chon) Mau.nhan else Mau.vien
    Column(
        Modifier.fillMaxWidth().clip(RoundedCornerShape(16.dp)).background(if (chon) Color(0xFFFBFCFF) else Mau.mat)
            .border(if (chon) 2.dp else 1.5.dp, vien, RoundedCornerShape(16.dp)).bamDuoc(onClick)
            .padding(horizontal = 14.dp, vertical = 10.dp),
    ) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(TEN_PA[pa.ma] ?: pa.ma, style = Chu.thanVua.copy(fontWeight = FontWeight.SemiBold, fontSize = 16.sp), color = Mau.muc)
                    if (pa.ma == "toi_uu") Text("ĐỀ XUẤT", style = Chu.nhan, color = Color.White,
                        modifier = Modifier.clip(RoundedCornerShape(6.dp)).background(Mau.nhan).padding(horizontal = 8.dp, vertical = 3.dp))
                }
                Text("${soVn(pa.daiM / 1000)} km · đến khoảng ${MoHinhManHinh.gioCong(lanChup, pa.phut)}", style = Chu.phu)
            }
            Row(verticalAlignment = Alignment.Bottom) {
                Text(soVn(pa.phut), style = if (chon) Chu.soLon else Chu.soLon.copy(fontSize = 20.sp), color = if (chon) Mau.nhan else Mau.muc)
                Text(" phút", style = Chu.phu.copy(fontWeight = FontWeight.Medium), color = if (chon) Mau.nhan else Mau.mucPhu,
                    modifier = Modifier.padding(bottom = 3.dp))
            }
        }
        if (chon) {
            Spacer(Modifier.height(8.dp))
            Row(horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                TheNho("${soVn(pa.kmKet)} km đang kẹt", nen = Mau.ketNhat, mauChu = Mau.chuKet, cham = Mau.ket)
                TheNho("${pa.soReTraiLon} lần rẽ trái lớn")
                TheNho("${pa.soHem} hẻm", icon = R.drawable.ic_hem)
            }
            if (pa.mNgap > 0) {
                Spacer(Modifier.height(6.dp))
                TheNho("${chuCach(pa.mNgap)} qua chỗ dễ ngập", nen = Mau.ngapNhat, mauChu = Mau.chuNgap, icon = R.drawable.ic_mua)
            }
            if (pa.canhBao.isNotEmpty()) {
                // Màn 12c (QĐ-048): sửa / đóng đường trên tuyến này lúc lập tuyến — chỉ báo, không đổi tuyến.
                Spacer(Modifier.height(8.dp))
                Row(Modifier.fillMaxWidth().clip(RoundedCornerShape(10.dp)).background(Mau.nen).padding(horizontal = 10.dp, vertical = 8.dp),
                    verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Icon24(if (pa.canhBao.minBy { it.cachM }.laSuaDuong) R.drawable.ic_sua_duong else R.drawable.ic_dong_duong, Mau.dongDuong, 18.dp)
                    Text(chuCanhBaoTuyen(pa.canhBao), style = Chu.phu, color = Mau.muc)
                }
            }
            if (ghiChu != null) { Spacer(Modifier.height(7.dp)); Text(ghiChu, style = Chu.chuThich) }
        }
    }
}

// ───────────────────────── Mưa, triều, điểm dễ ngập ─────────────────────────

private fun chuMua(vm: MoHinhManHinh): String = when (vm.cheDoMua) {
    CheDoMua.THEO_TROI -> vm.thoiTiet?.muaMm?.let { if (it < 0.1) "Không mưa" else "Mưa ${soVn(it)} mm/h" } ?: "Chưa rõ mưa"
    CheDoMua.KHONG -> "Giả sử không mưa"
    CheDoMua.VUA -> "Giả sử mưa 3 mm/h"
    CheDoMua.TO -> "Giả sử mưa 10 mm/h"
}

/** Nói rõ mưa lấy từ đâu và tuyến Tối ưu đang né gì; không có gì đáng nói thì null. */
private fun ghiChuMua(vm: MoHinhManHinh): String? {
    val cau = mutableListOf<String>()
    val tt = vm.thoiTiet
    if (vm.cheDoMua == CheDoMua.THEO_TROI && tt != null)
        cau += if (tt.muaMm == null) "Chưa có số mưa lúc ${MoHinhManHinh.gio(tt.gio)}, tạm tính không mưa."
        else "Mưa lúc ${MoHinhManHinh.gio(tt.gio)}: ${soVn(tt.muaMm)} mm/h (${tt.nguon ?: "Open-Meteo"}, lấy điểm mưa nhiều nhất)."
    when {
        vm.muaTuyen >= 5 -> cau += "Mưa từ 5 mm/h: tuyến Tối ưu tránh hẳn các đoạn dễ ngập do mưa."
        vm.muaTuyen >= 1 -> cau += "Mưa 1–5 mm/h: tuyến Tối ưu tránh bớt các đoạn dễ ngập do mưa."
    }
    if (vm.trieuCuong) cau += "Triều cường (bật tay, chưa có lịch triều): tuyến Tối ưu tránh các đoạn dễ ngập do triều."
    return cau.takeIf { it.isNotEmpty() }?.joinToString(" ")
}

@Composable
private fun TheNgap(d: vn.neket.app.du_lieu.DiemNgap, dong: () -> Unit) {
    TheTrang(Modifier.padding(horizontal = 12.dp).fillMaxWidth().bamDuoc(dong)) {
        Row(Modifier.padding(14.dp), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
            Box(Modifier.size(40.dp).clip(RoundedCornerShape(12.dp)).background(Mau.ngapNhat), contentAlignment = Alignment.Center) {
                Icon24(if (d.doMua) R.drawable.ic_mua else R.drawable.ic_trieu, Mau.chuNgap, 20.dp)
            }
            Column(Modifier.weight(1f)) {
                Text(if (d.doMua) "Dễ ngập khi mưa" else "Dễ ngập khi triều cường", style = Chu.nhan, color = Mau.chuNgap)
                Text(sachTen(d.duong), style = Chu.thanVua, color = Mau.muc)
                Text(d.moTa, style = Chu.phu)
                Spacer(Modifier.height(4.dp))
                Text("Danh sách điểm nguy cơ ngập PC08, 06/10/2026 · bấm để đóng", style = Chu.chuThich)
            }
        }
    }
}

// ───────────────────────── Lỗi kết nối ─────────────────────────

@Composable
private fun TheLoi(loi: LoiApi, thuLai: () -> Unit) {
    val (tieu, noi) = when (loi.loai) {
        LoiApi.Loai.KHONG_KET_NOI -> "Chưa kết nối được API" to
            "App đang gọi ${BuildConfig.API_GOC} (máy tính, nhìn từ máy ảo). Bật API trên máy tính: " +
            "python he_thong/api/may_chu.py --cong=8770, rồi bấm thử lại."
        LoiApi.Loai.CAN_MAT_KHAU -> "API cần mật khẩu" to "Ghi api.mat_khau vào he_thong/app/api.properties rồi build lại (QĐ-036)."
        else -> "API báo lỗi" to (loi.message ?: "")
    }
    Column { TheThongBao(tieu, noi, chuNut = "Thử lại", onNut = thuLai) }
}

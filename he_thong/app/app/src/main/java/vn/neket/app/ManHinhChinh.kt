package vn.neket.app

import android.os.SystemClock
import androidx.compose.animation.core.Animatable
import androidx.compose.animation.core.animateDpAsState
import androidx.compose.animation.core.animateFloatAsState
import androidx.compose.foundation.Canvas
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateListOf
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.drawscope.Stroke
import org.maplibre.android.maps.MapLibreMap
import kotlin.math.abs
import kotlin.math.floor
import vn.neket.app.giao_dien.giamChuyenDong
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
import androidx.compose.animation.AnimatedContent
import androidx.compose.animation.AnimatedVisibility
import androidx.compose.animation.core.spring
import androidx.compose.animation.core.tween
import androidx.compose.animation.fadeIn
import androidx.compose.animation.fadeOut
import androidx.compose.animation.slideInHorizontally
import androidx.compose.animation.slideInVertically
import androidx.compose.animation.slideOutVertically
import androidx.compose.animation.togetherWith
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.isImeVisible
import androidx.compose.ui.draw.shadow
import androidx.compose.ui.graphics.graphicsLayer
import androidx.compose.ui.layout.onGloballyPositioned
import androidx.compose.ui.layout.positionInRoot
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat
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
import vn.neket.app.giao_dien.DaiTrangThai
import vn.neket.app.giao_dien.PhanHoi
import vn.neket.app.giao_dien.Tieng
import vn.neket.app.giao_dien.Chu
import vn.neket.app.giao_dien.DongDiemDi
import vn.neket.app.giao_dien.Icon24
import vn.neket.app.giao_dien.KhayDuoi
import vn.neket.app.giao_dien.KhayViTri
import vn.neket.app.giao_dien.ChuDe
import vn.neket.app.giao_dien.DaiDien
import vn.neket.app.giao_dien.EM
import vn.neket.app.giao_dien.KhungXuong
import vn.neket.app.giao_dien.ManTaiKhoanPhu
import vn.neket.app.giao_dien.ManTroLy
import vn.neket.app.giao_dien.MucKet
import vn.neket.app.giao_dien.SoChay
import vn.neket.app.giao_dien.Tab
import vn.neket.app.giao_dien.TabTaiKhoan
import vn.neket.app.giao_dien.ThanhDieuHuong
import vn.neket.app.giao_dien.hienLen
import vn.neket.app.giao_dien.kinh
import vn.neket.app.giao_dien.nhanDuoc
import vn.neket.app.giao_dien.ManLichSu
import vn.neket.app.giao_dien.ManTim
import vn.neket.app.giao_dien.chuCach
import vn.neket.app.giao_dien.khoangCach
import vn.neket.app.giao_dien.LopBanDo
import vn.neket.app.giao_dien.ManDanDuong
import vn.neket.app.giao_dien.Mau
import vn.neket.app.giao_dien.NutChinh
import vn.neket.app.giao_dien.NutTron
import vn.neket.app.giao_dien.NutTronBat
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
        PhanHoi.khoiTao(this)
        enableEdgeToEdge()
        // Bản debug: nhận chuyến thử qua intent (adb), xem README. Bản phát hành bỏ qua.
        val thu = if (BuildConfig.DEBUG && intent.hasExtra("den_vi") && intent.hasExtra("den_kinh"))
            Triple(intent.getFloatExtra("den_vi", 0f).toDouble(), intent.getFloatExtra("den_kinh", 0f).toDouble(), intent.getStringExtra("gio_di"))
        else null
        setContent { UngDung(chuyenThu = thu) }
    }
}

private val TEN_PA = mapOf("toi_uu" to "Tối ưu", "nhanh_nhat" to "Nhanh nhất", "ngan_nhat" to "Ngắn nhất")

@OptIn(ExperimentalLayoutApi::class)
@Composable
fun UngDung(vm: MoHinhManHinh = viewModel(), tk: MoHinhTaiKhoan = viewModel(), chuyenThu: Triple<Double, Double, String?>? = null) {
    val vongDoi = LocalLifecycleOwner.current.lifecycle
    DisposableEffect(vongDoi) {
        val qs = LifecycleEventObserver { _, e ->
            when (e) {
                Lifecycle.Event.ON_RESUME -> { vm.dangMo = true; vm.lamMoiNeuCan() }
                Lifecycle.Event.ON_PAUSE -> vm.dangMo = false
                else -> {}
            }
        }
        vongDoi.addObserver(qs)
        onDispose { vongDoi.removeObserver(qs) }
    }
    LaunchedEffect(vm.trangThai, chuyenThu) {
        if (chuyenThu != null && vm.trangThai is TrangThai.SanSang && vm.diemDen == null) {
            tk.boQuaChao()
            vm.moChuyenThu(chuyenThu.first to chuyenThu.second, chuyenThu.third)
        }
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
    DisposableEffect(danGps) {
        val dung = if (danGps) ViTriThat.theoDoi(ctx) { vm.nhanViTriDan(it) } else ({})
        onDispose { dung() }
    }

    // Giữ màn hình sáng suốt chuyến (cài đặt, mặc định bật).
    val view = LocalView.current
    val giuSang = vm.chuyen != null && vm.giuManHinh
    DisposableEffect(giuSang) {
        view.keepScreenOn = giuSang
        onDispose { view.keepScreenOn = false }
    }
    // Nền tối: icon thanh trạng thái / điều hướng của máy đổi màu theo.
    val toi = ChuDe.toi
    LaunchedEffect(toi) {
        (ctx as? android.app.Activity)?.window?.let { w ->
            WindowCompat.getInsetsController(w, view).apply { isAppearanceLightStatusBars = !toi; isAppearanceLightNavigationBars = !toi }
        }
    }

    BackHandler(enabled = tk.man != null || vm.tab != Tab.BAN_DO || vm.diemDen != null || vm.dangTim != null ||
        vm.theViTri != null || vm.manPhu != null) {
        when {
            tk.man != null -> tk.dongMan()
            vm.tab != Tab.BAN_DO -> vm.tab = Tab.BAN_DO
            vm.theViTri != null -> vm.theViTri = null
            vm.manPhu != null -> vm.manPhu = null
            vm.dangTim != null -> vm.dongTim()
            vm.chuyen != null -> vm.ketThucDi()
            else -> vm.boChonTuyen()
        }
    }
    val banPhim = WindowInsets.isImeVisible
    val hienThanh = tk.man == null && vm.chuyen == null && !banPhim && tk.nguonMo == null &&
        (vm.tab != Tab.BAN_DO || (vm.diemDen == null && vm.dangTim == null))
    Box(Modifier.fillMaxSize().background(Mau.nen)) {
        BanDo(vm)
        // Mỗi tầng (nội dung tab, khay vị trí, màn tài khoản, thông báo) có lớp vẽ riêng (graphicsLayer): ở tầng gốc có
        // bản đồ AndroidView, các khối có bóng đổ bị Android xếp lại theo độ cao và vẽ đè lên lớp phủ phía trên (12/12:
        // ô tìm sáng nguyên trên lớp mờ của khay vị trí, vệt thanh kẹt xe lộ qua màn đăng ký). Bọc lại thì chỉ xếp trong tầng.
        // Màn tài khoản (kể cả màn chào) phủ lên thì không dựng trang chủ bên dưới: màn chào chỉ cần bản đồ làm nền.
        if (tk.man == null) Column(Modifier.fillMaxSize().graphicsLayer().background(if (vm.tab == Tab.BAN_DO) Color.Transparent else Mau.nen)) {
            Box(Modifier.weight(1f).fillMaxWidth()) {
                AnimatedContent(vm.tab, transitionSpec = { fadeIn(tween(220)) togetherWith fadeOut(tween(160)) }, label = "tab") { tab ->
                    when (tab) {
                        Tab.BAN_DO -> Box(Modifier.fillMaxSize()) {
                            when (val tt = vm.trangThai) {
                                is TrangThai.Loi -> Box(Modifier.fillMaxSize().statusBarsPadding().padding(top = 110.dp)) { TheLoi(tt.loi) { vm.napLai() } }
                                else -> when {
                                    vm.chuyen != null -> ManDanDuong(vm)
                                    vm.dangTim != null -> ManTim(vm) { vm.dongTim(); vm.chonViTriCuaToi(); bamViTri() }
                                    vm.diemDen == null -> TrangChu(vm, tk, bamViTri)
                                    else -> ChonTuyen(vm)
                                }
                            }
                            vm.ngapChon?.let { d ->
                                if (vm.chuyen == null && vm.dangTim == null)
                                    Box(Modifier.statusBarsPadding().padding(top = if (vm.diemDen == null) 128.dp else 200.dp)) { TheNgap(d) { vm.ngapChon = null } }
                            }
                        }
                        Tab.TRO_LY -> ManTroLy(tk)
                        Tab.CHUYEN_DI -> Box { ManLichSu(vm); DaiTrangThai() }
                        Tab.TAI_KHOAN -> Box { TabTaiKhoan(tk, vm); DaiTrangThai() }
                    }
                }
            }
            AnimatedVisibility(hienThanh, enter = slideInVertically(spring(dampingRatio = 0.85f, stiffness = 400f)) { it },
                exit = slideOutVertically(tween(200)) { it }) {
                ThanhDieuHuong(vm.tab) { vm.tab = it }
            }
        }
        if (tk.man == null && vm.chuyen == null && vm.tab == Tab.BAN_DO) Box(Modifier.fillMaxSize().graphicsLayer()) { KhayViTri(vm,
            onChoPhep = { vm.theViTri = null; xinQuyen.launch(ViTriThat.QUYEN) },
            onThuLai = { if (ViTriThat.coQuyen(ctx)) layViTri(false, true) else vm.theViTri = TheViTri.XinQuyen },
            onMoCaiDat = {
                ctx.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", ctx.packageName, null)))
            }) }
        AnimatedContent(tk.man, Modifier.graphicsLayer(), transitionSpec = {
            (fadeIn(tween(260)) + slideInHorizontally(tween(320, easing = EM)) { it / 6 }) togetherWith fadeOut(tween(180))
        }, label = "manTk") { m -> if (m != null) Box(Modifier.fillMaxSize()) { ManTaiKhoanPhu(tk, m) } }
        Box(Modifier.graphicsLayer()) { ThongBaoNoi(tk.thongBao) { tk.thongBao = null } }
    }
}

/** Thông báo ngắn tự vẽ ở đỉnh màn hình (thay Toast), tự ẩn sau 2,6 giây. */
@Composable
private fun ThongBaoNoi(chu: String?, an: () -> Unit) {
    val giu = remember { arrayOf("") }
    if (chu != null) giu[0] = chu
    val v = LocalView.current
    LaunchedEffect(chu) { if (chu != null) { PhanHoi.phat(Tieng.XONG, v); kotlinx.coroutines.delay(2600); an() } }
    Box(Modifier.fillMaxWidth().statusBarsPadding().padding(top = 10.dp), contentAlignment = Alignment.TopCenter) {
        AnimatedVisibility(chu != null, enter = slideInVertically(spring(dampingRatio = 0.7f, stiffness = 400f)) { -it } + fadeIn(),
            exit = slideOutVertically(tween(200)) { -it } + fadeOut(tween(200))) {
            Row(Modifier.padding(horizontal = 24.dp).shadow(14.dp, RoundedCornerShape(18.dp)).clip(RoundedCornerShape(18.dp))
                .background(Mau.theRe).bamDuoc(an).padding(horizontal = 16.dp, vertical = 11.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Icon24(R.drawable.ic_dung, Mau.thong, 18.dp)
                Text(giu[0], style = Chu.thanVua.copy(fontSize = 14.sp), color = Color.White)
            }
        }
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
    // Hiệu ứng chạm (QĐ-071): vòng sóng tại chỗ chạm / giữ lâu; thước tỉ lệ khi người dùng phóng to, thu nhỏ bằng tay.
    val gon = remember { mutableStateListOf<GonCham>() }
    var thuoc by remember { mutableStateOf<ThuocTiLe?>(null) }
    val thuocToiDa = with(mat) { 96.dp.toPx() }
    val giamHieuUng = giamChuyenDong()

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
            fun themGon(p: LatLng, lon: Boolean) {
                if (giamHieuUng) return
                val d = map.projection.toScreenLocation(p)
                gon.add(GonCham(d.x, d.y, lon, SystemClock.uptimeMillis()))
                if (gon.size > 6) gon.removeAt(0)
            }
            map.addOnMapLongClickListener { p -> themGon(p, true); PhanHoi.giuLau(mapView); vm.giuLau(p.latitude to p.longitude); true }
            map.addOnMapClickListener { p ->
                themGon(p, false)
                val stt = lop?.ngapTai(p)
                PhanHoi.phat(if (stt != null) Tieng.CHAM else Tieng.TICH, mapView)
                if (stt != null) vm.chonNgap(stt) else vm.ngapChon = null
                stt != null
            }
            // Chỉ khi người dùng tự kéo / chụm ngón (không phải camera tự bám xe, bay tới): mỗi nấc zoom nguyên kêu "tích" + rung nhẹ.
            var bangTay = false
            var nac = 0
            var zoomDau = 0.0
            map.addOnCameraMoveStartedListener { lyDo ->
                bangTay = lyDo == MapLibreMap.OnCameraMoveStartedListener.REASON_API_GESTURE
                zoomDau = map.cameraPosition.zoom
                nac = floor(zoomDau).toInt()
            }
            map.addOnCameraMoveListener {
                if (!bangTay) return@addOnCameraMoveListener
                val z = map.cameraPosition.zoom
                if (abs(z - zoomDau) > 0.03) thuoc = ThuocTiLe.tinh(map, thuocToiDa)
                val n = floor(z).toInt()
                if (n != nac) { nac = n; PhanHoi.phat(Tieng.TICH, mapView) }
            }
            map.addOnCameraIdleListener { vm.khungNhin = map.projection.getVisibleRegion(false).latLngBounds; bangTay = false }
        }
    }
    val l = lop
    val dangDi = vm.chuyen != null
    // Khung lại các tuyến vào phần bản đồ còn hở giữa thẻ điểm đi / đến và khay chọn tuyến (đo thật, chừa thêm chỗ cho ghim).
    fun khungTuyen(t: vn.neket.app.du_lieu.KetQuaTuyen) = with(mat) {
        val duoi = if (vm.mepKhay in 1..<mapView.height) mapView.height - vm.mepKhay else 470.dp.roundToPx()
        l?.nhinTuyen(t.phuongAn.values, maxOf(vm.mepThe, 190.dp.roundToPx()) + 30.dp.roundToPx(), duoi + 18.dp.roundToPx(), 36.dp.roundToPx())
    }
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
        kotlinx.coroutines.delay(80)                                  // chờ khay ba tuyến lên hình để đo đúng mép
        khungTuyen(t)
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
                vm.tuyen?.let { t -> kotlinx.coroutines.delay(80); khungTuyen(t) }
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
    // Nền tối (giao diện 0.3): đổi màu lớp nền tại chỗ khi ChuDe.toi đổi.
    val toi = ChuDe.toi
    LaunchedEffect(l, toi) { l?.datNenToi(toi) }
    val trangChu = vm.diemDen == null && !dangDi
    LaunchedEffect(l, dangDi, vm.theoXe, vm.xem3d, trangChu) { l?.dat3d((dangDi && vm.theoXe) || (trangChu && vm.xem3d)) }
    LaunchedEffect(l, vm.xem3d, trangChu, vm.mepKhay) {
        if (trangChu && vm.mepKhay in 1..<mapView.height) with(mat) { l?.nhinTrangChu(140.dp.roundToPx(), mapView.height - vm.mepKhay, vm.xem3d) }
    }
    Box(Modifier.fillMaxSize()) {
        AndroidView({ mapView }, Modifier.fillMaxSize())
        // Lớp vẽ không bắt chạm (không có pointerInput) nên mọi cử chỉ vẫn tới bản đồ bên dưới.
        gon.forEach { g -> key(g.id) { VongCham(g) { gon.remove(g) } } }
        ThuocZoom(thuoc)
    }
}

/** Một vòng sóng tại chỗ chạm (px trong bản đồ). lon = giữ lâu. */
private data class GonCham(val x: Float, val y: Float, val lon: Boolean, val id: Long)

@Composable
private fun VongCham(g: GonCham, xong: () -> Unit) {
    val t = remember { Animatable(0f) }
    LaunchedEffect(g.id) { t.animateTo(1f, tween(if (g.lon) 760 else 520, easing = EM)); xong() }
    val mau = Mau.nhan
    Canvas(Modifier.fillMaxSize()) {
        val tam = Offset(g.x, g.y)
        val r0 = 6.dp.toPx()
        val r = r0 + ((if (g.lon) 70.dp else 42.dp).toPx() - r0) * t.value
        val a = 1f - t.value
        drawCircle(mau.copy(alpha = 0.16f * a), r, tam)
        drawCircle(mau.copy(alpha = 0.8f * a), r, tam, style = Stroke(2.dp.toPx()))
        if (g.lon) {
            drawCircle(mau.copy(alpha = 0.55f * a), r * 0.55f, tam, style = Stroke(1.5.dp.toPx()))
            drawCircle(mau.copy(alpha = a), 5.dp.toPx() * (1f - 0.5f * t.value), tam)
        }
    }
}

/** Thước tỉ lệ: dài [px] điểm ảnh ứng với [chu] (vd "500 m"); [luc] để biết vừa đổi. */
private class ThuocTiLe(val px: Float, val chu: String, val luc: Long) {
    companion object {
        private val BUOC = intArrayOf(10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10_000, 20_000, 50_000)
        fun tinh(map: MapLibreMap, toiDaPx: Float): ThuocTiLe {
            val mpp = map.projection.getMetersPerPixelAtLatitude(map.cameraPosition.target?.latitude ?: 10.77)
            val m = BUOC.lastOrNull { it / mpp <= toiDaPx } ?: BUOC.first()
            return ThuocTiLe((m / mpp).toFloat(), if (m >= 1000) "${m / 1000} km" else "$m m", SystemClock.uptimeMillis())
        }
    }
}

/** Hiện thước tỉ lệ ở mép trái trong lúc phóng to / thu nhỏ, đứng yên 1,3 s thì mờ đi. */
@Composable
private fun ThuocZoom(th: ThuocTiLe?) {
    var hien by remember { mutableStateOf(false) }
    LaunchedEffect(th?.luc) { if (th != null) { hien = true; kotlinx.coroutines.delay(1300); hien = false } }
    val a by animateFloatAsState(if (hien) 1f else 0f, tween(if (hien) 140 else 450, easing = EM), label = "thuoc")
    if (th == null || a == 0f) return
    val w by animateDpAsState(with(LocalDensity.current) { th.px.toDp() }, tween(120), label = "w")
    val mau = Mau.muc
    Box(Modifier.fillMaxSize().padding(start = 14.dp), contentAlignment = Alignment.CenterStart) {
        Column(Modifier.graphicsLayer { alpha = a; translationX = (1f - a) * -24.dp.toPx() }.kinh(14.dp, 6.dp)
            .padding(horizontal = 11.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(5.dp)) {
            Text(th.chu, style = Chu.phu.copy(fontSize = 12.5.sp, fontWeight = FontWeight.SemiBold), color = mau)
            Canvas(Modifier.width(w).height(7.dp)) {
                val n = 2.dp.toPx()
                drawLine(mau, Offset(n / 2, size.height - n / 2), Offset(size.width - n / 2, size.height - n / 2), n, StrokeCap.Round)
                drawLine(mau, Offset(n / 2, 0f), Offset(n / 2, size.height), n, StrokeCap.Round)
                drawLine(mau, Offset(size.width - n / 2, 0f), Offset(size.width - n / 2, size.height), n, StrokeCap.Round)
            }
        }
    }
}

// ───────────────────────── Màn 05 (0.3): kẹt xe bây giờ & dự báo ─────────────────────────

@Composable
private fun TrangChu(vm: MoHinhManHinh, tk: MoHinhTaiKhoan, bamViTri: () -> Unit) {
    Box(Modifier.fillMaxSize()) {
        Column(Modifier.statusBarsPadding().padding(horizontal = 14.dp, vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(10.dp)) {
            // Thanh tìm kiểu kính, bên phải là ảnh đại diện (vòng PRO nếu là tài khoản Pro).
            Row(Modifier.fillMaxWidth().height(58.dp).hienLen(0).nhanDuoc { vm.moTim(OTim.DEN) }.kinh(20.dp)
                .padding(start = 16.dp, end = 8.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Icon24(R.drawable.ic_tim, Mau.mucPhu)
                Column(Modifier.weight(1f)) {
                    Text("Giao tới đâu?", style = Chu.thanVua.copy(fontSize = 16.sp), color = Mau.mucPhu)
                    Text("Tên chỗ, tên đường, số hẻm…", style = Chu.chuThich, maxLines = 1)
                }
                DaiDien(tk.taiKhoan?.laPro == true, 34.dp) { vm.tab = Tab.TAI_KHOAN }
            }
            Row(Modifier.fillMaxWidth().horizontalScroll(androidx.compose.foundation.rememberScrollState()).hienLen(100),
                horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Chip("Điểm dễ ngập", R.drawable.ic_giot, bat = vm.hienNgapMua, tieng = if (vm.hienNgapMua) Tieng.TAT else Tieng.BAT) { vm.batLopNgap(true) }
                Chip("Triều cường", R.drawable.ic_trieu, bat = vm.hienNgapTrieu, tieng = if (vm.hienNgapTrieu) Tieng.TAT else Tieng.BAT) { vm.batLopNgap(false) }
            }
            vm.goiYGiuLau?.let { ChipMoi(it, Mau.nhan) }
            if (vm.dangLayViTri) ChipMoi("Đang lấy vị trí…", Mau.nhan)
        }
        Column(Modifier.align(Alignment.BottomCenter)) {
            Column(Modifier.align(Alignment.End).padding(end = 14.dp, bottom = 12.dp).hienLen(160), verticalArrangement = Arrangement.spacedBy(10.dp)) {
                NutTronBat("3D", if (vm.xem3d) "Đang xem bản đồ 3D" else "Xem bản đồ 3D", vm.xem3d) { vm.xem3d = !vm.xem3d }
                NutTron(R.drawable.ic_dinh_vi, "Về vị trí của tôi", Mau.nhan) { bamViTri() }
            }
            KhayDuoi(Modifier.onGloballyPositioned { vm.mepKhay = it.positionInRoot().y.toInt() }, coThanh = false) { NoiDungKhayKet(vm) }
        }
    }
}

@Composable
private fun ChipMoi(chu: String, mauCham: Color) {
    Row(Modifier.kinh(15.dp, 4.dp).padding(horizontal = 12.dp, vertical = 6.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        Box(Modifier.size(8.dp).clip(CircleShape).background(mauCham))
        Text(chu, style = Chu.phu.copy(fontSize = 12.sp))
    }
}

private fun chuCu(phut: Long): String = when {
    phut < 120 -> "cũ $phut phút"
    phut < 48 * 60 -> "cũ ${phut / 60} giờ"
    else -> "cũ ${phut / (24 * 60)} ngày"
}

@Composable
private fun NoiDungKhayKet(vm: MoHinhManHinh) {
    val lop = vm.lopDangXem
    val tl = vm.tyLe(lop)
    Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
        Column(Modifier.weight(1f)) {
            Text(if (vm.tam == 0) "Kẹt xe quanh bạn"
                 else lop?.khungDich?.let { "Dự báo ${MoHinhManHinh.gio(it)}–${MoHinhManHinh.gioCong(it, 15.0)}" } ?: "Dự báo ${vm.tam} phút",
                style = Chu.tieuDe.copy(fontSize = 17.sp), color = Mau.muc)
            Text(when {
                vm.trangThai is TrangThai.DangNap -> "Đang tải tình hình kẹt xe…"
                // Bộ thu chụp 5 phút/lần, app tự hỏi lại 5 phút/lần. Lớp đang vẽ cũ quá 30 phút thì nói thẳng là dữ liệu cũ
                // (13/12: máy chủ dừng ở 09/12 mà khay vẫn ghi "5 phút/lần", người dùng tưởng đang cập nhật).
                vm.tam == 0 -> vm.lopBayGio?.let { l ->
                    vm.hoiLuc                                                          // đọc để chữ vẽ lại mỗi lần hỏi
                    val cu = vm.cuPhut()
                    if (cu != null && cu > MoHinhManHinh.CU_PHUT) "Dữ liệu cũ: TomTom lúc ${MoHinhManHinh.gioNgay(l.lanChup)} · ${chuCu(cu)}"
                    else "TomTom lúc ${MoHinhManHinh.gio(l.lanChup)} · tự cập nhật 5 phút/lần"
                } ?: ""
                else -> "Đang xem dự báo · ${vm.tam} phút nữa"
            }, style = Chu.chuThich, maxLines = 1,
                color = if (vm.tam == 0 && (vm.cuPhut() ?: 0) > MoHinhManHinh.CU_PHUT) Mau.chuKet else Chu.chuThich.color)
        }
        if (vm.tam != 0) TheNho("Dự báo", nen = Mau.nhanNhat, mauChu = Mau.nhanDam)
    }
    Spacer(Modifier.height(12.dp))
    PhanDoanThoiGian(vm.tam) { vm.chonTam(it) }
    Spacer(Modifier.height(14.dp))
    val bg = if (vm.tam != 0) vm.tyLe(vm.lopBayGio) else null
    when {
        vm.loiDuBao != null && vm.tam != 0 -> Text("Chưa có dự báo: ${vm.loiDuBao}", style = Chu.phu, color = Mau.chuKet)
        tl != null -> {
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                listOf(Triple(MucKet.KET, tl.ket, bg?.ket), Triple(MucKet.DONG, tl.dong, bg?.dong), Triple(MucKet.THONG, tl.thong, bg?.thong))
                    .forEach { (m, v, truoc) ->
                        Column(Modifier.weight(1f)) {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(6.dp)) {
                                Box(Modifier.size(8.dp).clip(CircleShape).background(m.mau))
                                Text(m.ten, style = Chu.phu.copy(fontSize = 12.sp, fontWeight = FontWeight.Medium))
                            }
                            Row(verticalAlignment = Alignment.Bottom) {
                                SoChay(v, Chu.soLon, Mau.muc)
                                Text("%", style = Chu.thanVua.copy(fontSize = 14.sp), color = Mau.mucPhu, modifier = Modifier.padding(start = 1.dp, bottom = 3.dp))
                            }
                            if (truoc != null) Text("bây giờ ${soVn(truoc)}%", style = Chu.chuThich, maxLines = 1)
                        }
                    }
            }
            Spacer(Modifier.height(12.dp))
            ThanhTyLe(tl)
            Spacer(Modifier.height(10.dp))
            Text("Trên ${soVn(tl.km)} km đường chính trong khung nhìn.", style = Chu.chuThich)
        }
        else -> Column(verticalArrangement = Arrangement.spacedBy(10.dp)) {
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) { repeat(3) { KhungXuong(Modifier.weight(1f).height(48.dp)) } }
            KhungXuong(Modifier.fillMaxWidth().height(10.dp), 5.dp)
        }
    }
    Spacer(Modifier.height(10.dp))
    Text(if (vm.tam == 0) "Mức = tốc độ lúc này so với lúc đường trống: kẹt dưới 40%, đông 40–75%, thông từ 75%."
         else "Kiểm với tốc độ thật tuần 14–20/12: dự báo lệch trung bình 4,7 điểm % ở 15 phút, 5,6 điểm % ở 60 phút.", style = Chu.chuThich)
    Spacer(Modifier.height(6.dp))
    Text("Bản đồ © OpenStreetMap, OpenFreeMap · Kẹt xe: TomTom" + if (vm.hienNgapMua || vm.hienNgapTrieu) " · Ngập: PC08" else "",
        style = Chu.chuThich.copy(fontSize = 10.sp))
}

/** Dải kẹt / đông / thông (khe 2 dp): độ dài từng khúc trôi mượt khi đổi Bây giờ ↔ dự báo. */
@Composable
private fun ThanhTyLe(t: TyLe) {
    val k by androidx.compose.animation.core.animateFloatAsState(t.ket.toFloat(), tween(1000, easing = EM), label = "k")
    val d by androidx.compose.animation.core.animateFloatAsState(t.dong.toFloat(), tween(1000, easing = EM), label = "d")
    val th by androidx.compose.animation.core.animateFloatAsState(t.thong.toFloat(), tween(1000, easing = EM), label = "t")
    val lon = remember { androidx.compose.animation.core.Animatable(0f) }
    LaunchedEffect(Unit) { lon.animateTo(1f, tween(1000, easing = EM)) }
    Row(Modifier.fillMaxWidth().height(10.dp).clip(RoundedCornerShape(6.dp)).background(Mau.nen)) {
        Row(Modifier.fillMaxWidth(lon.value.coerceAtLeast(0.001f)).height(10.dp), horizontalArrangement = Arrangement.spacedBy(2.dp)) {
            listOf(MucKet.KET to k, MucKet.DONG to d, MucKet.THONG to th).filter { it.second > 0.05f }.forEach { (m, v) ->
                Box(Modifier.weight(v).height(10.dp).background(m.mau))
            }
        }
    }
}

// ───────────────────────── Màn 02: chọn tuyến ─────────────────────────

@Composable
private fun ChonTuyen(vm: MoHinhManHinh) {
    val den = vm.diemDen ?: return
    Box(Modifier.fillMaxSize()) {
        TheTrang(Modifier.statusBarsPadding().padding(12.dp).fillMaxWidth()
            .onGloballyPositioned { vm.mepThe = it.positionInRoot().y.toInt() + it.size.height }) {
            Column(Modifier.padding(start = 12.dp, end = 12.dp, top = 12.dp, bottom = 12.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                    Box(Modifier.size(40.dp).nhanDuoc { vm.boChonTuyen() }.clip(RoundedCornerShape(13.dp)).background(Mau.nen),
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
                    val cu = lc?.takeIf { vm.gioDi == null }?.let { vm.cuPhut(it) }?.takeIf { it > MoHinhManHinh.CU_PHUT }
                    if (lc != null) Chip(MoHinhManHinh.gioNgay(lc) + when { cu != null -> " · ${chuCu(cu)}"; vm.gioDi == null -> " · mới nhất"; else -> "" },
                        R.drawable.ic_dong_ho, bat = true) { vm.doiGioDi() }
                    // Mưa: mặc định theo trời lúc đi (Open-Meteo); bấm để giả sử không mưa / mưa vừa / mưa to.
                    Chip(chuMua(vm), R.drawable.ic_mua, bat = vm.cheDoMua != CheDoMua.THEO_TROI || vm.muaTuyen >= 1) { vm.doiMua() }
                    Chip(if (vm.trieuCuong) "Triều cường" else "Triều tắt", R.drawable.ic_trieu, bat = vm.trieuCuong,
                        tieng = if (vm.trieuCuong) Tieng.TAT else Tieng.BAT) { vm.doiTrieu() }
                }
                ghiChuMua(vm)?.let { Spacer(Modifier.height(8.dp)); Text(it, style = Chu.chuThich) }
            }
        }
        val vTuyen = LocalView.current
        LaunchedEffect(vm.tuyen) { if (vm.tuyen != null) PhanHoi.phat(Tieng.XONG, vTuyen) }
        LaunchedEffect(vm.loiTuyen) { if (vm.loiTuyen != null) PhanHoi.phat(Tieng.LOI, vTuyen) }
        KhayDuoi(Modifier.align(Alignment.BottomCenter).onGloballyPositioned { vm.mepKhay = it.positionInRoot().y.toInt() }) {
            val t = vm.tuyen
            when {
                vm.dangTimTuyen -> {
                    Text("Đang tìm 3 cách đi…", style = Chu.tieuDe, color = Mau.muc)
                    Spacer(Modifier.height(6.dp))
                    Text("Tính theo kẹt xe mới nhất.", style = Chu.phu)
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
                        Text("Kẹt xe lúc ${MoHinhManHinh.gio(t.lanChup)}" + if (t.tinhDuBao) " + dự báo 1 giờ tới" else "", style = Chu.phu)
                    }
                    // Đi "bây giờ" mà lần chụp đã cũ (máy chủ ngừng cập nhật): số phút vẫn tính được nhưng phải nói là theo số liệu cũ.
                    val cu = vm.cuPhut(t.lanChup)
                    if (vm.gioDi == null && cu != null && cu > MoHinhManHinh.CU_PHUT) {
                        Spacer(Modifier.height(4.dp))
                        Text("Số liệu kẹt xe đã ${chuCu(cu)}, đường lúc này có thể khác.", style = Chu.phu, color = Mau.chuKet)
                    }
                    if (t.quaDuongDong) {                    // QĐ-076: hẻm bị bít, không còn lối nào khác
                        Spacer(Modifier.height(6.dp))
                        Text("Lối ra duy nhất đang báo đóng đường. Tuyến này đi qua đoạn đó, hãy xem biển báo tại chỗ.",
                            style = Chu.phu, color = Mau.chuKet)
                    }
                    Spacer(Modifier.height(10.dp))
                    Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                        t.phuongAn.values.forEach { pa -> ThePhuongAn(pa, pa.ma == vm.chon, vm.gioDenKhoang(t.lanChup, pa.phut), ghiChu(pa, t.phuongAn)) { vm.chon = pa.ma } }
                    }
                    Spacer(Modifier.height(10.dp))
                    vm.loiDanDuong?.let { Text(it, style = Chu.phu, color = Mau.chuKet); Spacer(Modifier.height(8.dp)) }
                    when {
                        vm.coTheDanGps -> {
                            Text("Đi lệch thì app tự tìm đường mới, có đường nhanh hơn thì hỏi bạn trước.", style = Chu.chuThich)
                            Spacer(Modifier.height(8.dp))
                        }
                        vm.gioDi == null -> {
                            Text("Điểm đi khác chỗ bạn đứng nên app chạy thử bằng xe ảo.", style = Chu.chuThich)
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
    if (pa.canh == nhanh.canh) return "Lúc này đường tối ưu trùng đường nhanh nhất."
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
private fun ThePhuongAn(pa: PhuongAn, chon: Boolean, gioDen: String, ghiChu: String?, onClick: () -> Unit) {
    val vien = if (chon) Mau.nhan else Mau.vien
    Column(
        Modifier.fillMaxWidth().nhanDuoc(onClick = onClick)
            .then(if (chon) Modifier.border(4.dp, Mau.nhan.copy(alpha = 0.13f), RoundedCornerShape(20.dp)).padding(3.dp) else Modifier.padding(3.dp))
            .clip(RoundedCornerShape(17.dp)).background(Mau.mat)
            .border(if (chon) 2.dp else 1.dp, vien, RoundedCornerShape(17.dp))
            .padding(horizontal = 14.dp, vertical = 10.dp),
    ) {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text(TEN_PA[pa.ma] ?: pa.ma, style = Chu.thanVua.copy(fontWeight = FontWeight.SemiBold, fontSize = 16.sp), color = Mau.muc)
                    if (pa.ma == "toi_uu") Text("ĐỀ XUẤT", style = Chu.nhan, color = Mau.trenNhan,
                        modifier = Modifier.clip(RoundedCornerShape(6.dp)).background(Mau.nhan).padding(horizontal = 8.dp, vertical = 3.dp))
                }
                Text("${soVn(pa.daiM / 1000)} km · đến khoảng $gioDen", style = Chu.phu)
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
                if (pa.kmKet >= 0.05) TheNho("${soVn(pa.kmKet)} km đang kẹt", nen = Mau.ketNhat, mauChu = Mau.chuKet, cham = Mau.ket)
                else TheNho("Không có đoạn kẹt", cham = Mau.thong)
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
    if (vm.cheDoMua == CheDoMua.THEO_TROI && tt != null && tt.muaMm.let { it == null || it >= 0.05 })     // không mưa: chip đã nói rồi
        cau += if (tt.muaMm == null) "Chưa có số mưa lúc ${MoHinhManHinh.gio(tt.gio)}, tạm tính không mưa."
        else "Mưa lúc ${MoHinhManHinh.gio(tt.gio)}: ${soVn(tt.muaMm)} mm/h, tính theo nơi mưa nhiều nhất (nguồn Open-Meteo)."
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
    // Người dùng chỉ thấy lời thường; chi tiết cho người chạy máy chủ ghi vào Logcat (QĐ-071).
    LaunchedEffect(loi) {
        android.util.Log.w("NeKet", "Lỗi API ${loi.loai} tại ${BuildConfig.API_GOC}: ${loi.message} " +
            "(máy chủ demo: python he_thong/api/may_chu.py --cong=8770; cần mật khẩu: he_thong/app/api.properties)")
    }
    val (tieu, noi) = when (loi.loai) {
        LoiApi.Loai.KHONG_KET_NOI -> "Chưa kết nối được máy chủ" to "Kiểm tra mạng của máy rồi bấm thử lại. Máy chủ Né Kẹt có thể đang tạm nghỉ."
        LoiApi.Loai.CAN_MAT_KHAU -> "Máy chủ từ chối kết nối" to "Bản app này chưa được cấp quyền dùng máy chủ. Hãy cập nhật app rồi thử lại."
        else -> "Máy chủ đang gặp lỗi" to "Bấm thử lại sau ít phút."
    }
    Column { TheThongBao(tieu, noi, chuNut = "Thử lại", onNut = thuLai) }
}

import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

// Địa chỉ API: mặc định là API chạy trên máy tính, nhìn từ máy ảo Android (10.0.2.2 = máy tính).
// Muốn đổi (điện thoại thật qua wifi, sau này VPS) thì tạo tệp api.properties (KHÔNG lên git):
//   api.goc=http://<địa chỉ>:8770
//   api.mat_khau=...            (chỉ khi API đặt API_MAT_KHAU, QĐ-036)
val apiProps = Properties().apply {
    val f = rootProject.file("api.properties")
    if (f.exists()) f.inputStream().use { load(it) }
}

android {
    namespace = "vn.neket.app"
    compileSdk = 35

    defaultConfig {
        applicationId = "vn.neket.app"
        minSdk = 26
        targetSdk = 35
        versionCode = 2
        versionName = "0.2"
        buildConfigField("String", "API_GOC", "\"${apiProps.getProperty("api.goc", "http://10.0.2.2:8770")}\"")
        buildConfigField("String", "API_MAT_KHAU", "\"${apiProps.getProperty("api.mat_khau", "")}\"")
    }

    buildTypes {
        release {
            isMinifyEnabled = false
        }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
}

dependencies {
    val composeBom = platform("androidx.compose:compose-bom:2024.12.01")
    implementation(composeBom)
    implementation("androidx.compose.ui:ui")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("androidx.lifecycle:lifecycle-viewmodel-compose:2.8.7")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.7")
    implementation("androidx.core:core-ktx:1.15.0")
    implementation("org.jetbrains.kotlinx:kotlinx-coroutines-android:1.9.0")
    implementation("com.squareup.okhttp3:okhttp:4.12.0")
    implementation("org.maplibre.gl:android-sdk:11.13.5")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20240303")   // org.json của Android chỉ là vỏ rỗng khi chạy unit test trên máy
}

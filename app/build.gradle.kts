import java.util.Properties

plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

val media3 = "1.11.1"

android {
    namespace = "app.lutapply"
    compileSdk = 36

    defaultConfig {
        applicationId = "co.wildpress.lutmaster"
        minSdk = 26
        targetSdk = 36
        versionCode = 52
        versionName = "0.33.0"
    }

    val projectKey = rootProject.file(".signing/debug.keystore")
    val uploadProps = rootProject.file(".signing/upload.properties")

    if (projectKey.exists()) {
        signingConfigs.getByName("debug") {
            storeFile = projectKey
            storePassword = "android"
            keyAlias = "androiddebugkey"
            keyPassword = "android"
        }
    }

    if (uploadProps.exists()) {
        val props = Properties()
        uploadProps.inputStream().use { stream -> props.load(stream) }
        signingConfigs.create("upload") {
            storeFile = rootProject.file(props["storeFile"] as String)
            storePassword = props["storePassword"] as String
            keyAlias = props["keyAlias"] as String
            keyPassword = props["keyPassword"] as String
        }
    }

    buildTypes {
        getByName("release") {
            isMinifyEnabled = false
            signingConfig = if (uploadProps.exists()) signingConfigs.getByName("upload")
                            else if (projectKey.exists()) signingConfigs.getByName("debug")
                            else null
        }
    }

    // -PpublicBuild=true leaves Samsung's Log LUT out of the APK. It's downloaded from Samsung behind a
    // sign-in for personal use, so it must never ship in a public release. Users load it themselves.
    if (providers.gradleProperty("publicBuild").orNull == "true") {
        androidResources {
            ignoreAssetsPattern = "!samsung-log-to-rec709.cube:!.svn:!.git:!.ds_store:!*.scc:.*:!CVS:!thumbs.db:!picasa.ini:!*~"
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }
}

dependencies {
    implementation("androidx.appcompat:appcompat:1.7.0")
    implementation("androidx.core:core-splashscreen:1.0.1")
    implementation("com.google.android.material:material:1.12.0")
    implementation("androidx.recyclerview:recyclerview:1.3.2")
    implementation("androidx.media3:media3-exoplayer:$media3")
    implementation("androidx.media3:media3-ui:$media3")
    implementation("androidx.media3:media3-transformer:$media3")
    implementation("androidx.media3:media3-effect:$media3")
    implementation("androidx.media3:media3-common:$media3")
    implementation("androidx.media3:media3-extractor:$media3")
    implementation("com.google.android.gms:play-services-ads:24.4.0")
    implementation("com.google.android.ump:user-messaging-platform:3.2.0")
    testImplementation("junit:junit:4.13.2")
}

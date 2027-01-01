# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![Lisensi](https://img.shields.io/badge/lisensi-Apache--2.0-blue.svg)](LICENSE)

Pembuat subtitle otomatis di Android. Pilih video, transkripsi ucapan di ponsel dalam 75 bahasa, edit teksnya, atur gayanya, lalu ekspor SRT, VTT, ASS, atau MP4 baru dengan subtitle tertanam. Tanpa akun, tanpa cloud, tanpa API key.

[English](README.md) | Bahasa Indonesia | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh-CN.md) | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

## Fitur

- **Transkripsi offline**: pengenalan suara berjalan sepenuhnya di perangkat memakai [TinyASR](https://github.com/dkaraush/tinyasr), kumpulan model int4 terkuantisasi (sekitar 30–38 MiB per model). Internet hanya dipakai untuk mengunduh model.
- **75 bahasa**: pilih bahasa ucapan dari katalog model. Bahasa yang memakai model sama berbagi satu unduhan.
- **Subtitle bisa diedit**: setiap baris dapat diubah sebelum ekspor, dan batas huruf per baris bisa diatur.
- **Kontrol gaya**: ukuran, posisi dari bawah, warna, font, tebal, garis tepi, latar kotak, dan kapital.
- **Pratinjau langsung**: pratinjau memakai kode gambar yang sama dengan render video, jadi tampilannya sama dengan hasilnya.
- **Ekspor**: SRT, VTT, ASS, dan MP4 dengan subtitle tertanam (H.264 lewat Android Media3 Transformer).
- **Tanpa pelacakan**: tidak ada analitik, tidak ada login, dan tidak ada koneksi jaringan selain unduhan model.

## Unduh

- **APK**: buka [Releases](https://github.com/lunarjjo/lunarvoice/releases) lalu unduh `Lunarvoice.apk` (atau artifact `Lunarvoice-apk` dari [Actions](https://github.com/lunarjjo/lunarvoice/actions) terbaru).
- **Syarat**: Android 8.0+ (API 26), perangkat arm64, ruang kosong sekitar 100 MiB ditambah model.

## Cara pakai

1. Pasang APK.
2. Ketuk **Pilih video** dan pilih video yang ada ucapannya.
3. Pilih **bahasa ucapan**. Saat pertama kali, model diunduh (sebaiknya lewat Wi-Fi).
4. Atur **Maksimal huruf per subtitle**, lalu ketuk **Buat subtitle**.
5. Edit baris bila perlu, atur gaya, lalu ekspor **SRT**, **VTT**, **ASS**, atau ketuk **Render video dengan subtitle** untuk mendapat MP4 dengan subtitle tertanam.

Tips: ketuk judul **Lunarvoice** 5 kali untuk melihat kredit.

## Cara kerja

```
video/audio  ──MediaCodec──▶  PCM float, mono, 16 kHz  ──JNI──▶  TinyASR  ──▶  kata (JSON)
                                                                               │
      SRT / VTT / ASS  ◀──  baris (kata digabung)  ◀──  pengelompokan menurut panjang, jeda, tanda baca
              │
              └──▶  Media3 Transformer + BitmapOverlay  ──▶  MP4 dengan subtitle tertanam
```

- `app/src/main/java/com/lunarjjo/lunarvoice/Core.kt`: dekode dan resample audio, katalog dan unduhan model, pengelompokan baris, penulis SRT/VTT/ASS, gambar subtitle, dan render video.
- `app/src/main/java/com/lunarjjo/lunarvoice/MainActivity.kt`: antarmuka Jetpack Compose.
- `app/src/main/cpp/jni.c`: jembatan JNI ke API C TinyASR.
- `build-native.sh`: mengkloning TinyASR, kompilasi silang untuk `arm64-v8a` dengan `cargo-ndk`, lalu menyalin `libtinyasr.a` untuk ditautkan CMake.

Daftar model ada di [`models.json`](https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models.json) di Hugging Face. Aplikasi menyimpan katalog dan model di penyimpanan privatnya.

## Build dari sumber

### GitHub Actions (cara mudah)

Push repositori (atau jalankan workflow secara manual). Workflow **APK** memasang JDK 17, Gradle 8.9, dan Android SDK, menjalankan `build-native.sh`, membangun `assembleDebug`, lalu mengunggah artifact `Lunarvoice-apk`.

### Lokal (Linux atau macOS)

Perlu Rust dengan `rustup`, Android NDK, JDK 17, Gradle 8.9, dan CMake 3.22+.

```bash
bash build-native.sh
gradle assembleDebug
# APK: app/build/outputs/apk/debug/app-debug.apk
```

Commit TinyASR dipatok di `build-native.sh` agar build selalu sama.

## Batasan

- APK memakai tanda tangan debug; Android bisa menampilkan peringatan saat memasang aplikasi dari sumber tidak dikenal.
- Hanya `arm64-v8a` yang dibangun.
- Video sangat panjang butuh waktu untuk transkripsi dan render. Jangan matikan layar saat render.
- Pemilihan bahasa manual: aplikasi tidak menebak bahasa. Pilih bahasa yang dipakai.
- Ucapan bertumpuk, musik kencang, dan audio bising menurunkan akurasi.

## Kredit dan lisensi

- Pengenalan suara: [TinyASR](https://github.com/dkaraush/tinyasr) oleh dkaraush, Apache-2.0. Model dipublikasikan di [TelegramMessenger/TinyASR](https://huggingface.co/TelegramMessenger/TinyASR).
- Media dan UI: AndroidX Media3 dan Jetpack Compose.
- Lunarvoice dirilis di bawah [Apache License 2.0](LICENSE).

<sub>Developed by LunarJJO</sub>

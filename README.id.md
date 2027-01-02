# Lunarvoice

<p align="center">
  <img src="assets/icon.png" width="112" alt="Ikon Lunarvoice: bulan sabit di atas tiga baris subtitle">
</p>

[![Build](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![Lisensi](https://img.shields.io/badge/lisensi-Apache--2.0-blue.svg)](LICENSE)
![Android 8+](https://img.shields.io/badge/Android-8%2B-brightgreen.svg)
![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)
[![Demo](https://img.shields.io/badge/demo-tonton%20video%2047%20detik-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)

Pembuat subtitle offline untuk **Android, Windows, macOS, dan Linux**. Pilih video, transkripsi ucapan di perangkatmu dalam 75 bahasa, edit teksnya, atur gayanya, lalu ekspor SRT, VTT, ASS, atau MP4 baru dengan subtitle tertanam. Tanpa akun, tanpa cloud, tanpa API key.

[English](README.md) | Bahasa Indonesia | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh-CN.md) | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

## Demo

<p align="center">
  <a href="https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4">
    <img src="assets/demo.gif" width="250" alt="Promo Lunarvoice: subtitle video apa pun, offline">
  </a>
</p>

Tonton **video promo 47 detik** (1080×1920, dengan musik): [`lunarvoice-demo.mp4`](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4).

## Fitur

- **Transkripsi offline**: pengenalan suara berjalan sepenuhnya di perangkat memakai [TinyASR](https://github.com/dkaraush/tinyasr), kumpulan model int4 terkuantisasi (sekitar 30–38 MiB per model). Internet hanya dipakai untuk mengunduh model.
- **75 bahasa**: pilih bahasa ucapan dari katalog model. Bahasa yang memakai model sama berbagi satu unduhan. Android (**Deteksi otomatis** di menu bahasa) dan CLI desktop (tanpa `--lang`) bisa mendeteksi bahasa ucapan otomatis dengan tinylid.
- **Dua platform dalam satu rilis**: aplikasi Android native (Kotlin + Jetpack Compose) dan aplikasi command-line desktop untuk Windows, macOS, dan Linux (jembatan Rust + skrip Python 3, butuh ffmpeg).
- **Subtitle bisa diedit**: setiap baris dapat diubah sebelum ekspor, dan batas huruf per baris bisa diatur.
- **Kontrol gaya**: ukuran, posisi dari bawah, warna, font, tebal, garis tepi, latar kotak, dan kapital. Opsi gaya yang sama berlaku di Android dan CLI desktop.
- **Pratinjau langsung** di Android: pratinjau memakai kode gambar yang sama dengan render video, jadi tampilannya sama dengan hasilnya.
- **Ekspor**: SRT, VTT, ASS, dan MP4 dengan subtitle tertanam (H.264). Android memakai Media3 Transformer; CLI desktop memakai ffmpeg.
- **Tanpa pelacakan**: tidak ada analitik, tidak ada login, dan tidak ada koneksi jaringan selain unduhan model.

## Unduh

Buka [Releases](https://github.com/lunarjjo/lunarvoice/releases) lalu pilih file untuk platformmu:

| Platform | File | Kebutuhan |
|---|---|---|
| Android 8.0+ (arm64) | `Lunarvoice.apk` | Ruang kosong sekitar 100 MiB ditambah model |
| Windows 10/11 x64 | `lunarvoice-desktop-windows-x64.zip` | Python 3.8+ dan ffmpeg di PATH |
| macOS (Apple Silicon) | `lunarvoice-desktop-macos-arm64.zip` | Python 3.8+ dan ffmpeg di PATH |
| macOS (Intel) | `lunarvoice-desktop-macos-x64.zip` | Python 3.8+ dan ffmpeg di PATH |
| Linux x64 | `lunarvoice-desktop-linux-x64.zip` | Python 3.8+ dan ffmpeg di PATH |
| Semua (tonton) | `lunarvoice-demo.mp4` | Pemutar video |

APK juga tersedia sebagai artifact `Lunarvoice-apk` dari [Actions](https://github.com/lunarjjo/lunarvoice/actions) terbaru.

## Android: cara pakai

1. Pasang APK. Launcher menampilkan ikon Lunarvoice: bulan sabit dan tiga baris subtitle.
2. Ketuk **Pilih video** dan pilih video yang ada ucapannya.
3. Pilih **bahasa ucapan**, atau pilih **Deteksi otomatis** agar aplikasi mendeteksinya dengan tinylid. Saat pertama kali, model diunduh (sebaiknya lewat Wi-Fi).
4. Atur **Maksimal huruf per subtitle**, lalu ketuk **Buat subtitle**.
5. Edit baris bila perlu, atur gaya, lalu ekspor **SRT**, **VTT**, **ASS**, atau ketuk **Render video dengan subtitle** untuk mendapat MP4 dengan subtitle tertanam.

Tips: ketuk judul **Lunarvoice** 5 kali untuk melihat kredit.

## Desktop: cara pakai

Pasang cepat di Linux x64 atau macOS (butuh `curl`, `unzip`, Python 3.8+, dan ffmpeg):

```bash
curl -fsSL https://raw.githubusercontent.com/lunarjjo/lunarvoice/main/desktop/install.sh | sh
lunarvoice transcribe video.mp4
```

Pemasang mengunduh ZIP rilis terbaru untuk platformmu dan menaruh peluncur `lunarvoice` di `~/.local/bin`. Kamu juga bisa mengekstrak ZIP sendiri. Isinya `lunarvoice.py`, binary jembatan `lunarvoice-asr`, peluncur singkat (`lunarvoice` atau `lunarvoice.cmd`), dan [README desktop](desktop/README.md).

```bash
# Lihat daftar kode bahasa ucapan
python3 lunarvoice.py languages

# Transkripsi menjadi SRT di samping file masukan (bahasa dideteksi otomatis)
python3 lunarvoice.py transcribe video.mp4

# Lewati deteksi dan pilih bahasa sendiri
python3 lunarvoice.py transcribe video.mp4 --lang id

# Format lain: srt, vtt, ass, txt, json
python3 lunarvoice.py transcribe video.mp4 --lang en --format vtt -o subs.vtt

# Render MP4 baru dengan subtitle tertanam dan gaya khusus
python3 lunarvoice.py transcribe video.mp4 --lang id --burn video-sub.mp4 \
  --size 6 --pos 10 --color "#FFE14D" --box --caps
```

Di Windows, jalankan `py -3 lunarvoice.py ...` atau `lunarvoice.cmd ...`. Tanpa `--lang`, CLI desktop mendeteksi bahasa ucapan dengan tinylid dari 30 detik pertama ucapan dan menampilkan tingkat keyakinannya; berikan `--lang` untuk melewati deteksi. Saat pertama kali, model ucapan, model VAD, dan (untuk deteksi otomatis) model pengenal bahasa diunduh dari Hugging Face ke folder cache pengguna (`~/.cache/lunarvoice` di Linux, `~/Library/Caches/lunarvoice` di macOS, `%LOCALAPPDATA%\lunarvoice` di Windows). Setelah itu, transkripsi berjalan offline.

Opsi gaya: `--max-chars`, `--size`, `--pos`, `--color`, `--font`, `--no-bold`, `--no-outline`, `--box`, `--caps`, `--threads`, `--beam`. Lihat [desktop/README.md](desktop/README.md) untuk daftar lengkap.

## Cara kerja

```text
Android:  video/audio ─MediaCodec─▶ PCM float, mono, 16 kHz ─JNI─▶ TinyASR ─▶ kata (JSON)
Desktop:  video/audio ─ffmpeg────▶ PCM float, mono, 16 kHz ─CLI─▶ TinyASR ─▶ kata (JSON)
                                                                                  │
      SRT / VTT / ASS  ◀──  baris (kata digabung)  ◀──  pengelompokan menurut panjang, jeda, tanda baca
              │
              ├─▶ Android: Media3 Transformer + BitmapOverlay ─▶ MP4 dengan subtitle tertanam
              └─▶ Desktop: ffmpeg + libass (subtitle ASS)    ─▶ MP4 dengan subtitle tertanam
```

Susunan repositori:

- `app/src/main/java/com/lunarjjo/lunarvoice/Core.kt`: dekode dan resample audio Android, katalog dan unduhan model, pengelompokan baris, penulis SRT/VTT/ASS, gambar subtitle, dan render video.
- `app/src/main/java/com/lunarjjo/lunarvoice/MainActivity.kt`: antarmuka Jetpack Compose.
- `app/src/main/cpp/jni.c`: jembatan JNI ke API C TinyASR.
- `app/src/main/res/`: ikon launcher (legacy, bulat, foreground adaptive) dan warna.
- `desktop/lunarvoice.py`: CLI desktop lintas platform (hanya pustaka standar Python 3).
- `desktop/src/main.rs`: jembatan Rust yang memanggil TinyASR dan mencetak kata dalam format JSON per baris.
- `desktop/fetch-tinyasr.sh`: mengambil sumber TinyASR yang dipatok untuk build desktop.
- `tools/make_icons.py`: menggambar semua ikon launcher dan `assets/icon.png`.
- `build-native.sh`: mengkloning TinyASR, kompilasi silang untuk `arm64-v8a` dengan `cargo-ndk`, lalu menyalin `libtinyasr.a` untuk ditautkan CMake.

Daftar model ada di [`models.json`](https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models.json) di Hugging Face. Android menyimpan katalog dan tiap model di penyimpanan privatnya; CLI desktop menyimpannya di folder cache pengguna. Keduanya memilih versi model tertinggi untuk tiap bahasa yang didukung pustaka TinyASR yang dibundel.

## Build dari sumber

### GitHub Actions (cara mudah)

Push repositori atau jalankan workflow **Build** secara manual. Workflow ini punya tiga bagian:

- **android**: memasang JDK 17, Gradle 8.9, dan Android SDK, menjalankan `build-native.sh`, membangun `assembleDebug`, lalu mengunggah artifact `Lunarvoice-apk`.
- **test**: menjalankan unit test CLI desktop dengan `python3 -m unittest`.
- **desktop**: membangun jembatan desktop untuk Linux x64, Windows x64, macOS arm64, dan macOS x64, lalu mengunggah satu artifact ZIP per platform.

Push tag yang diawali `v` (misalnya `v1.1.0`) membuat release GitHub berisi APK dan semua ZIP desktop.

### Android lokal (Linux atau macOS)

Perlu Rust dengan `rustup`, Android NDK, JDK 17, Gradle 8.9, dan CMake 3.22+.

```bash
bash build-native.sh
gradle assembleDebug
# APK: app/build/outputs/apk/debug/app-debug.apk
```

### Desktop lokal

Perlu Rust (stable) dan Python 3.8+.

```bash
bash desktop/fetch-tinyasr.sh
cd desktop
cargo build --release
python3 -m unittest discover -s . -p 'test_*.py'
```

Commit TinyASR dipatok di `build-native.sh` dan `desktop/fetch-tinyasr.sh` agar build selalu sama.

## Batasan

- Android: APK memakai tanda tangan debug; Android bisa menampilkan peringatan saat memasang aplikasi dari sumber tidak dikenal. Hanya `arm64-v8a` yang dibangun.
- Desktop: butuh Python 3.8+ dan ffmpeg; belum ada antarmuka grafis. Paket Windows/macOS/Linux hanya berupa command-line.
- Video sangat panjang butuh waktu untuk transkripsi dan render. Jangan matikan layar saat render di Android.
- Deteksi bahasa bersifat opsional: pilih **Deteksi otomatis** di Android atau kosongkan `--lang` di desktop agar tinylid mendeteksi bahasa dari 30 detik pertama ucapan (CLI desktop menampilkan tingkat keyakinannya). Kamu selalu bisa memilih bahasa sendiri.
- Ucapan bertumpuk, musik kencang, dan audio bising menurunkan akurasi.

## Kredit dan lisensi

- Pengenalan suara: [TinyASR](https://github.com/dkaraush/tinyasr) oleh dkaraush, Apache-2.0. Model dipublikasikan di [TelegramMessenger/TinyASR](https://huggingface.co/TelegramMessenger/TinyASR).
- Media dan UI Android: AndroidX Media3 dan Jetpack Compose.
- Desktop: Rust, pustaka standar Python, dan ffmpeg (libass).
- Lunarvoice dirilis di bawah [Apache License 2.0](LICENSE).

<sub>Developed by LunarJJO</sub>

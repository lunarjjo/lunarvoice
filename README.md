# Lunarvoice
Subtitle otomatis di Android dengan TinyASR dari Telegram. Transkripsi berjalan di perangkat; internet hanya untuk mengunduh model.

Fitur: pilih video, 75 bahasa, edit teks, ekspor SRT/VTT/ASS, render MP4 dengan ukuran, posisi, warna, font, tebal, garis tepi, latar, dan kapital.

## Membuat APK
- GitHub: unggah folder ini ke repo, buka tab Actions, lalu unduh artifact `Lunarvoice-apk`.
- Lokal (Linux/macOS; perlu Rust, Android NDK, JDK 17, Gradle 8.9): `bash build-native.sh && gradle assembleDebug`

Hanya untuk perangkat arm64, Android 8+.

Lisensi GPL-3.0-or-later, mengikuti TinyASR.

<sub>Developed by LunarJJO</sub>

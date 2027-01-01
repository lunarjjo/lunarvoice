# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
![Android 8+](https://img.shields.io/badge/Android-8%2B-brightgreen.svg)
![arm64](https://img.shields.io/badge/ABI-arm64--v8a-orange.svg)

On-device subtitle generator for Android. Pick a video, transcribe the speech on your phone in 75 languages, edit the lines, style them, and export SRT, VTT, ASS, or a new MP4 with burned-in subtitles. No account, no cloud, no API key.

English | [Bahasa Indonesia](README.id.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh-CN.md) | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

## Features

- **Offline transcription**: speech recognition runs fully on the device with [TinyASR](https://github.com/dkaraush/tinyasr), a set of quantized int4 models (about 30–38 MiB each). Internet is used only to download the model.
- **75 languages**: pick your spoken language from the model catalog. Languages that share a model share one download.
- **Editable subtitles**: every cue can be edited before export, and the maximum number of characters per cue is adjustable.
- **Style controls**: size, position from the bottom, color, font, bold, outline, background box, and uppercase.
- **Live preview**: the preview uses the same drawing code as the video renderer, so what you see is what you get.
- **Exports**: SRT, VTT, ASS, and a burned-in MP4 (H.264 via Android Media3 Transformer).
- **No tracking**: the app has no analytics, no login, and no network calls except the model download.

## Download

- **APK**: open [Releases](https://github.com/lunarjjo/lunarvoice/releases) and download `Lunarvoice.apk` (or the artifact `Lunarvoice-apk` from the latest [Actions](https://github.com/lunarjjo/lunarvoice/actions) run).
- **Requirements**: Android 8.0+ (API 26), arm64 device, about 100 MiB free space plus the model.

## How to use

1. Install the APK.
2. Tap **Pilih video** and choose a video with speech.
3. Pick the **spoken language**. The first run downloads the model (Wi-Fi is recommended).
4. Set **Maksimal huruf per subtitle** (maximum characters per cue) and tap **Buat subtitle**.
5. Edit any line if needed, adjust the style, and export **SRT**, **VTT**, **ASS**, or tap **Render video dengan subtitle** to get an MP4 with burned-in subtitles.

Tip: tap the **Lunarvoice** title 5 times to see the credit.

## How it works

```
video/audio  ──MediaCodec──▶  PCM float, mono, 16 kHz  ──JNI──▶  TinyASR  ──▶  words (JSON)
                                                                                  │
      SRT / VTT / ASS  ◀──  cues (merged words)  ◀──  grouping by length, pause, punctuation
              │
              └──▶  Media3 Transformer + BitmapOverlay  ──▶  MP4 with burned-in subtitles
```

- `app/src/main/java/com/lunarjjo/lunarvoice/Core.kt`: audio decoding and resampling, model catalog and download, cue grouping, SRT/VTT/ASS writers, subtitle drawing, and video rendering.
- `app/src/main/java/com/lunarjjo/lunarvoice/MainActivity.kt`: Jetpack Compose UI.
- `app/src/main/cpp/jni.c`: JNI bridge to the TinyASR C API.
- `build-native.sh`: clones TinyASR, cross-compiles it for `arm64-v8a` with `cargo-ndk`, and copies `libtinyasr.a` for CMake to link.

Models are listed in [`models.json`](https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models.json) on Hugging Face. The app caches the catalog and each model in its private storage.

## Build from source

### GitHub Actions (easy path)

Push the repository (or run the workflow manually). The **APK** workflow installs JDK 17, Gradle 8.9, and the Android SDK, runs `build-native.sh`, builds `assembleDebug`, and uploads the artifact `Lunarvoice-apk`.

### Local (Linux or macOS)

You need Rust with `rustup`, the Android NDK, JDK 17, Gradle 8.9, and CMake 3.22+.

```bash
bash build-native.sh
gradle assembleDebug
# APK: app/build/outputs/apk/debug/app-debug.apk
```

The TinyASR commit is pinned in `build-native.sh` so builds stay reproducible.

## Limitations

- Debug-signed APK; Android may warn about installing apps from unknown sources.
- Only `arm64-v8a` is built.
- Very long videos take time to transcribe and to render. Keep the screen on during render.
- Language detection is manual: the app never guesses the language. Pick the language you speak.
- Overlapping speech, heavy music, and very noisy audio reduce accuracy.

## Credits and license

- Speech recognition: [TinyASR](https://github.com/dkaraush/tinyasr) by dkaraush, Apache-2.0. Models are published at [TelegramMessenger/TinyASR](https://huggingface.co/TelegramMessenger/TinyASR).
- Media and UI: AndroidX Media3 and Jetpack Compose.
- Lunarvoice is released under the [Apache License 2.0](LICENSE).

<sub>Developed by LunarJJO</sub>

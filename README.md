# Lunarvoice

<p align="center">
  <img src="assets/icon.png" width="112" alt="Lunarvoice icon: a crescent moon above three subtitle bars">
</p>

[![Build](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
![Android 8+](https://img.shields.io/badge/Android-8%2B-brightgreen.svg)
![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)
[![Demo](https://img.shields.io/badge/demo-watch%20the%2047s%20video-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)

Offline subtitle generator for **Android, Windows, macOS and Linux**. Pick a video, transcribe the speech on your device in 75 languages, edit the lines, style them, and export SRT, VTT, ASS, or an MP4 with burned-in subtitles. No account, no cloud, no API key.

English | [Bahasa Indonesia](README.id.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh-CN.md) | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

## Demo

<p align="center">
  <a href="https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4">
    <img src="assets/demo.gif" width="250" alt="Lunarvoice promo: subtitle any video, offline">
  </a>
</p>

Watch the **47-second promo video** (1080×1920, with music): [`lunarvoice-demo.mp4`](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4).

## Features

- **Offline transcription**: speech recognition runs fully on the device with [TinyASR](https://github.com/dkaraush/tinyasr), a set of quantized int4 models (about 30–38 MiB each). Internet is used only to download the model.
- **75 languages**: pick your spoken language from the model catalog. Languages that share a model share one download. Both Android (**Deteksi otomatis** in the language menu) and the desktop CLI (omit `--lang`) can detect the spoken language automatically with tinylid.
- **Two platforms in one release**: a native Android app (Kotlin + Jetpack Compose) and a desktop command-line app for Windows, macOS and Linux (Rust bridge + Python 3 script, needs ffmpeg).
- **Editable subtitles**: every cue can be edited before export, and the maximum number of characters per cue is adjustable.
- **Style controls**: size, position from the bottom, color, font, bold, outline, background box, and uppercase. The same style options work on Android and in the desktop CLI.
- **Live preview** on Android: the preview uses the same drawing code as the video renderer, so what you see is what you get.
- **Exports**: SRT, VTT, ASS, and a burned-in MP4 (H.264). Android uses Media3 Transformer; the desktop CLI uses ffmpeg.
- **No tracking**: no analytics, no login, and no network calls except the model download.

## Download

Open [Releases](https://github.com/lunarjjo/lunarvoice/releases) and pick the file for your platform:

| Platform | File | Needs |
|---|---|---|
| Android 8.0+ (arm64) | `Lunarvoice.apk` | About 100 MiB free space plus the model |
| Windows 10/11 x64 | `lunarvoice-desktop-windows-x64.zip` | Python 3.8+ and ffmpeg in PATH |
| macOS (Apple Silicon) | `lunarvoice-desktop-macos-arm64.zip` | Python 3.8+ and ffmpeg in PATH |
| macOS (Intel) | `lunarvoice-desktop-macos-x64.zip` | Python 3.8+ and ffmpeg in PATH |
| Linux x64 | `lunarvoice-desktop-linux-x64.zip` | Python 3.8+ and ffmpeg in PATH |
| Any (watch) | `lunarvoice-demo.mp4` | A video player |

The APK is also available as the artifact `Lunarvoice-apk` from the latest [Actions](https://github.com/lunarjjo/lunarvoice/actions) run.

## Android: how to use

1. Install the APK. The launcher shows the Lunarvoice icon: a crescent moon and three subtitle bars.
2. Tap **Pilih video** and choose a video with speech.
3. Pick the **spoken language**, or choose **Deteksi otomatis** to let the app detect it with tinylid. The first run downloads the model (Wi-Fi is recommended).
4. Set **Maksimal huruf per subtitle** (maximum characters per cue) and tap **Buat subtitle**.
5. Edit any line if needed, adjust the style, and export **SRT**, **VTT**, **ASS**, or tap **Render video dengan subtitle** to get an MP4 with burned-in subtitles.

Tip: tap the **Lunarvoice** title 5 times to see the credit.

## Desktop: how to use

Quick install on Linux x64 or macOS (needs `curl`, `unzip`, Python 3.8+ and ffmpeg):

```bash
curl -fsSL https://raw.githubusercontent.com/lunarjjo/lunarvoice/main/desktop/install.sh | sh
lunarvoice transcribe video.mp4
```

The installer downloads the latest release ZIP for your platform and puts the `lunarvoice` launcher in `~/.local/bin`. You can also unpack the ZIP yourself. It contains `lunarvoice.py`, the `lunarvoice-asr` bridge binary, a short launcher (`lunarvoice` or `lunarvoice.cmd`), and the [desktop README](desktop/README.md).

```bash
# List the spoken language codes
python3 lunarvoice.py languages

# Transcribe to SRT next to the input file (language auto-detected)
python3 lunarvoice.py transcribe video.mp4

# Skip detection and choose the language yourself
python3 lunarvoice.py transcribe video.mp4 --lang id

# Other formats: srt, vtt, ass, txt, json
python3 lunarvoice.py transcribe video.mp4 --lang en --format vtt -o subs.vtt

# Render a new MP4 with burned-in subtitles and a custom style
python3 lunarvoice.py transcribe video.mp4 --lang id --burn video-sub.mp4 \
  --size 6 --pos 10 --color "#FFE14D" --box --caps
```

On Windows, run `py -3 lunarvoice.py ...` or `lunarvoice.cmd ...`. Without `--lang`, the desktop CLI detects the spoken language with tinylid from the first 30 seconds of speech and prints the confidence; pass `--lang` to skip detection. The first run downloads the speech model, the VAD model and (for auto-detect) the tiny language-ID model from Hugging Face into your user cache folder (`~/.cache/lunarvoice` on Linux, `~/Library/Caches/lunarvoice` on macOS, `%LOCALAPPDATA%\lunarvoice` on Windows). After that, transcription is offline.

Style options: `--max-chars`, `--size`, `--pos`, `--color`, `--font`, `--no-bold`, `--no-outline`, `--box`, `--caps`, `--threads`, `--beam`. See [desktop/README.md](desktop/README.md) for the full list.

## How it works

```text
Android:  video/audio ─MediaCodec─▶ PCM float, mono, 16 kHz ─JNI─▶ TinyASR ─▶ words (JSON)
Desktop:  video/audio ─ffmpeg────▶ PCM float, mono, 16 kHz ─CLI─▶ TinyASR ─▶ words (JSON)
                                                                                  │
      SRT / VTT / ASS  ◀──  cues (merged words)  ◀──  grouping by length, pause, punctuation
              │
              ├─▶ Android: Media3 Transformer + BitmapOverlay ─▶ MP4 with burned-in subtitles
              └─▶ Desktop: ffmpeg + libass (ASS subtitles)   ─▶ MP4 with burned-in subtitles
```

Repository layout:

- `app/src/main/java/com/lunarjjo/lunarvoice/Core.kt`: Android audio decoding and resampling, model catalog and download, cue grouping, SRT/VTT/ASS writers, subtitle drawing, and video rendering.
- `app/src/main/java/com/lunarjjo/lunarvoice/MainActivity.kt`: Jetpack Compose UI.
- `app/src/main/cpp/jni.c`: JNI bridge to the TinyASR C API.
- `app/src/main/res/`: launcher icons (legacy, round, adaptive foreground) and colors.
- `desktop/lunarvoice.py`: cross-platform desktop CLI (Python 3 standard library only).
- `desktop/src/main.rs`: Rust bridge that calls TinyASR and prints word JSON lines.
- `desktop/fetch-tinyasr.sh`: fetches the pinned TinyASR source for desktop builds.
- `tools/make_icons.py`: draws every launcher icon and `assets/icon.png`.
- `build-native.sh`: clones TinyASR, cross-compiles it for `arm64-v8a` with `cargo-ndk`, and copies `libtinyasr.a` for CMake to link.

Models are listed in [`models.json`](https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models.json) on Hugging Face. Android caches the catalog and each model in its private storage; the desktop CLI caches them in the user cache folder. Both resolve each language to the highest model version supported by the bundled TinyASR library.

## Build from source

### GitHub Actions (easy path)

Push the repository or run the **Build** workflow manually. It has three parts:

- **android**: installs JDK 17, Gradle 8.9 and the Android SDK, runs `build-native.sh`, builds `assembleDebug`, and uploads the artifact `Lunarvoice-apk`.
- **test**: runs the desktop CLI unit tests with `python3 -m unittest`.
- **desktop**: cross-builds the desktop bridge for Linux x64, Windows x64, macOS arm64 and macOS x64, then uploads one ZIP artifact per platform.

Pushing a tag that starts with `v` (for example `v1.1.0`) creates a GitHub release with the APK and every desktop ZIP attached.

### Android locally (Linux or macOS)

You need Rust with `rustup`, the Android NDK, JDK 17, Gradle 8.9, and CMake 3.22+.

```bash
bash build-native.sh
gradle assembleDebug
# APK: app/build/outputs/apk/debug/app-debug.apk
```

### Desktop locally

You need Rust (stable) and Python 3.8+.

```bash
bash desktop/fetch-tinyasr.sh
cd desktop
cargo build --release
python3 -m unittest discover -s . -p 'test_*.py'
```

The TinyASR commit is pinned in `build-native.sh` and `desktop/fetch-tinyasr.sh` so builds stay reproducible.

## Limitations

- Android: debug-signed APK; Android may warn about installing apps from unknown sources. Only `arm64-v8a` is built.
- Desktop: needs Python 3.8+ and ffmpeg; there is no graphical interface yet. Windows/macOS/Linux packages are command-line only.
- Very long videos take time to transcribe and to render. Keep the screen on during Android render.
- Language detection is optional: choose **Deteksi otomatis** on Android or omit `--lang` on desktop to let tinylid detect the language from the first 30 seconds of speech (the desktop CLI prints the confidence). You can always pick the language yourself.
- Overlapping speech, heavy music, and very noisy audio reduce accuracy.

## Credits and license

- Speech recognition: [TinyASR](https://github.com/dkaraush/tinyasr) by dkaraush, Apache-2.0. Models are published at [TelegramMessenger/TinyASR](https://huggingface.co/TelegramMessenger/TinyASR).
- Android media and UI: AndroidX Media3 and Jetpack Compose.
- Desktop: Rust, Python standard library, and ffmpeg (libass).
- Lunarvoice is released under the [Apache License 2.0](LICENSE).

<sub>Developed by LunarJJO</sub>

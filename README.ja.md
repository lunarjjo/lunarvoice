# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![ライセンス](https://img.shields.io/badge/%E3%83%A9%E3%82%A4%E3%82%BB%E3%83%B3%E3%82%B9-Apache--2.0-blue.svg)](LICENSE)
[![Demo](https://img.shields.io/badge/demo-47s%20video-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)
[![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)](https://github.com/lunarjjo/lunarvoice/releases)

Android 向けのオンデバイス字幕生成アプリ。動画を選び、75 言語の音声を端末上で文字起こしし、行を編集してスタイルを整え、SRT・VTT・ASS、または字幕を焼き込んだ MP4 に書き出します。アカウント不要、クラウド不要、API キー不要。

[English](README.md) | [Bahasa Indonesia](README.id.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | 日本語 | [中文](README.zh-CN.md) | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

**v1.1.0 の新着:** 新しいアイコンと **Lunarvoice Desktop**（Windows / macOS / Linux、Python 3 + ffmpeg の CLI）。[47 秒のデモ動画](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)、[Releases](https://github.com/lunarjjo/lunarvoice/releases) の ZIP、[デスクトップ README](desktop/README.md) もご覧ください。

## 機能

- **オフライン文字起こし**: 音声認識は [TinyASR](https://github.com/dkaraush/tinyasr) の int4 モデル（約 30〜38 MiB）で端末上で動きます。通信はモデルのダウンロードのみ。
- **75 言語**: カタログから話す言語を選びます。
- **字幕の編集**と 1 行あたりの文字数上限の調整。
- **スタイル**: サイズ、位置、色、フォント、太字、縁取り、背景ボックス、大文字。
- **プレビュー**は書き出し結果と同じ描画。
- **書き出し**: SRT、VTT、ASS、MP4（Media3 Transformer の H.264）。
- **追跡なし**: 解析、ログイン、モデル以外の通信はありません。

## ダウンロード

- **APK**: [Releases](https://github.com/lunarjjo/lunarvoice/releases) から `Lunarvoice.apk` を取得（または最新の [Actions](https://github.com/lunarjjo/lunarvoice/actions) の artifact `Lunarvoice-apk`）。
- **必要条件**: Android 8.0+（API 26）、arm64 端末、空き容量約 100 MiB とモデル。

## 使い方

1. APK をインストールします。
2. **Pilih video** を押して、音声のある動画を選びます。
3. 話す言語を選びます（初回はモデルをダウンロード）。
4. 字幕の最大文字数を調整し、**Buat subtitle** を押します。
5. 行を編集し、スタイルを整え、SRT・VTT・ASS か字幕焼き込み MP4 を書き出します。

## ビルド

- **GitHub Actions**: リポジトリを push するか **APK** ワークフローを実行。artifact `Lunarvoice-apk` が生成されます。
- **ローカル**（Linux/macOS）: `rustup` 付き Rust、Android NDK、JDK 17、Gradle 8.9、CMake 3.22+ が必要です。

```bash
bash build-native.sh
gradle assembleDebug
```

## 制限

`arm64-v8a` のみ、デバッグ署名、言語は手動選択、長い動画は時間がかかります。

## クレジットとライセンス

音声認識: [TinyASR](https://github.com/dkaraush/tinyasr)（Apache-2.0）。Lunarvoice は [Apache License 2.0](LICENSE) です。

<sub>Developed by LunarJJO</sub>

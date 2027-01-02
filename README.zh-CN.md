# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![许可证](https://img.shields.io/badge/%E8%AE%B8%E5%8F%AF%E8%AF%81-Apache--2.0-blue.svg)](LICENSE)
[![Demo](https://img.shields.io/badge/demo-47s%20video-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)
[![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)](https://github.com/lunarjjo/lunarvoice/releases)

Android 端本地字幕生成器。选择视频，在手机上用 75 种语言转录语音，编辑字幕行、设置样式，然后导出 SRT、VTT、ASS，或带硬字幕的新 MP4。无需账号、无需云端、无需 API 密钥。

[English](README.md) | [Bahasa Indonesia](README.id.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | 中文 | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

**v1.1.0 新内容：** 新图标与 **Lunarvoice Desktop**（Windows、macOS、Linux，Python 3 + ffmpeg 命令行）。观看 [47 秒演示视频](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)，从 [Releases](https://github.com/lunarjjo/lunarvoice/releases) 下载 ZIP，并阅读[桌面 README](desktop/README.md)。

## 功能

- **离线转录**：语音识别完全在设备上运行，使用 [TinyASR](https://github.com/dkaraush/tinyasr) 的 int4 模型（每个约 30–38 MiB）。联网只用于下载模型。
- **75 种语言**：从目录中选择口语语言。
- **可编辑字幕**，并可调整每行最大字符数。
- **样式**：大小、位置、颜色、字体、粗体、描边、背景框和大写。
- **实时预览**与最终渲染使用同一套绘制代码。
- **导出**：SRT、VTT、ASS 和 MP4（通过 Media3 Transformer 的 H.264）。
- **无追踪**：没有分析、登录，除模型下载外没有网络请求。

## 下载

- **APK**：打开 [Releases](https://github.com/lunarjjo/lunarvoice/releases) 下载 `Lunarvoice.apk`（或最新 [Actions](https://github.com/lunarjjo/lunarvoice/actions) 中的产物 `Lunarvoice-apk`）。
- **要求**：Android 8.0+（API 26）、arm64 设备、约 100 MiB 可用空间外加模型。

## 使用方法

1. 安装 APK。
2. 点按 **Pilih video** 并选择有语音的视频。
3. 选择口语语言（第一次会自动下载模型）。
4. 调整每行最大字符数，点按 **Buat subtitle**。
5. 编辑字幕行，设置样式，导出 SRT、VTT、ASS 或带硬字幕的 MP4。

## 构建

- **GitHub Actions**：推送仓库或手动运行 **APK** 工作流，产物为 `Lunarvoice-apk`。
- **本地**（Linux/macOS）：需要带 `rustup` 的 Rust、Android NDK、JDK 17、Gradle 8.9 和 CMake 3.22+。

```bash
bash build-native.sh
gradle assembleDebug
```

## 限制

仅支持 `arm64-v8a`，APK 使用调试签名，语言需手动选择，长视频耗时较长。

## 致谢与许可证

语音识别：[TinyASR](https://github.com/dkaraush/tinyasr)，Apache-2.0。Lunarvoice 使用 [Apache License 2.0](LICENSE)。

<sub>Developed by LunarJJO</sub>

# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![라이선스](https://img.shields.io/badge/%EB%9D%BC%EC%9D%B4%EC%84%A0%EC%8A%A4-Apache--2.0-blue.svg)](LICENSE)
[![Demo](https://img.shields.io/badge/demo-47s%20video-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.1.0/lunarvoice-demo.mp4)
[![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)](https://github.com/lunarjjo/lunarvoice/releases)

Android용 온디바이스 자막 생성기. 동영상을 고르고 75개 언어로 휴대폰에서 음성을 받아쓰고, 줄을 편집하고, 스타일을 정한 뒤 SRT, VTT, ASS 또는 자막이 입혀진 MP4로 내보냅니다. 계정, 클라우드, API 키가 필요 없습니다.

[English](README.md) | [Bahasa Indonesia](README.id.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh-CN.md) | 한국어 | [हिन्दी](README.hi.md)

**v1.1.0 새 소식:** 새 아이콘과 **Lunarvoice Desktop**(Windows, macOS, Linux, Python 3 + ffmpeg CLI)이 추가되었습니다. [47초 데모 영상](https://github.com/lunarjjo/lunarvoice/releases/download/v1.1.0/lunarvoice-demo.mp4), [Releases](https://github.com/lunarjjo/lunarvoice/releases)의 ZIP, [데스크톱 README](desktop/README.md)를 확인하세요.

## 기능

- **오프라인 받아쓰기**: 음성 인식은 [TinyASR](https://github.com/dkaraush/tinyasr)의 int4 모델(약 30–38 MiB)로 기기에서 실행됩니다. 인터넷은 모델 다운로드에만 씁니다.
- **75개 언어**: 목록에서 말하는 언어를 고릅니다.
- **자막 편집**과 줄당 최대 글자 수 조절.
- **스타일**: 크기, 위치, 색, 글꼴, 굵게, 외곽선, 배경 상자, 대문자.
- **미리보기**는 최종 렌더와 같은 그리기 코드를 씁니다.
- **내보내기**: SRT, VTT, ASS, MP4(Media3 Transformer의 H.264).
- **추적 없음**: 분석, 로그인, 모델 다운로드 외의 네트워크가 없습니다.

## 다운로드

- **APK**: [Releases](https://github.com/lunarjjo/lunarvoice/releases)에서 `Lunarvoice.apk`를 받으세요(또는 최신 [Actions](https://github.com/lunarjjo/lunarvoice/actions)의 산출물 `Lunarvoice-apk`).
- **요구 사항**: Android 8.0+(API 26), arm64 기기, 약 100 MiB 여유 공간과 모델.

## 사용법

1. APK를 설치합니다.
2. **Pilih video**를 눌러 음성이 있는 동영상을 고릅니다.
3. 말하는 언어를 고릅니다(처음에는 모델을 다운로드).
4. 자막당 최대 글자 수를 맞추고 **Buat subtitle**을 누릅니다.
5. 줄을 편집하고 스타일을 정한 뒤 SRT, VTT, ASS 또는 자막이 입혀진 MP4로 내보냅니다.

## 빌드

- **GitHub Actions**: 저장소를 푸시하거나 **APK** 워크플로를 실행하면 `Lunarvoice-apk` 산출물이 만들어집니다.
- **로컬**(Linux/macOS): `rustup`이 있는 Rust, Android NDK, JDK 17, Gradle 8.9, CMake 3.22+가 필요합니다.

```bash
bash build-native.sh
gradle assembleDebug
```

## 제한

`arm64-v8a`만 지원, 디버그 서명 APK, 언어는 직접 선택, 긴 동영상은 시간이 걸립니다.

## 크레딧 및 라이선스

음성 인식: [TinyASR](https://github.com/dkaraush/tinyasr), Apache-2.0. Lunarvoice는 [Apache License 2.0](LICENSE)입니다.

<sub>Developed by LunarJJO</sub>

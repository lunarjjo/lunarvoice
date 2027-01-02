# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![Лицензия](https://img.shields.io/badge/%D0%BB%D0%B8%D1%86%D0%B5%D0%BD%D0%B7%D0%B8%D1%8F-Apache--2.0-blue.svg)](LICENSE)
[![Demo](https://img.shields.io/badge/demo-47s%20video-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)
[![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)](https://github.com/lunarjjo/lunarvoice/releases)

Генератор субтитров на устройстве для Android. Выберите видео, распознайте речь на телефоне на одном из 75 языков, отредактируйте строки, задайте стиль и экспортируйте SRT, VTT, ASS или новое MP4 с вшитыми субтитрами. Без аккаунта, без облака, без API-ключа.

[English](README.md) | [Bahasa Indonesia](README.id.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | Русский | [日本語](README.ja.md) | [中文](README.zh-CN.md) | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

**Новое в v1.1.0:** новая иконка и **Lunarvoice Desktop** для Windows, macOS и Linux (CLI на Python 3 + ffmpeg). Смотрите [демо-видео на 47 секунд](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4), скачайте ZIP-файлы в [Releases](https://github.com/lunarjjo/lunarvoice/releases) и прочитайте [README для ПК](desktop/README.md).

## Возможности

- **Офлайн-распознавание**: речь обрабатывается на устройстве через [TinyASR](https://github.com/dkaraush/tinyasr), модели int4 размером около 30–38 МиБ. Интернет нужен только для загрузки модели.
- **75 языков**: выберите язык речи из каталога.
- **Редактирование субтитров** и настройка лимита символов в строке.
- **Стиль**: размер, положение, цвет, шрифт, жирный, обводка, фон и заглавные буквы.
- **Предпросмотр** совпадает с итоговым рендером.
- **Экспорт**: SRT, VTT, ASS и MP4 (H.264 через Media3 Transformer).
- **Без слежки**: нет аналитики, входа и сети, кроме загрузки модели.

## Скачать

- **APK**: откройте [Releases](https://github.com/lunarjjo/lunarvoice/releases) и скачайте `Lunarvoice.apk` (или артефакт `Lunarvoice-apk` из последнего запуска [Actions](https://github.com/lunarjjo/lunarvoice/actions)).
- **Требования**: Android 8.0+ (API 26), устройство arm64, около 100 МиБ свободно плюс модель.

## Использование

1. Установите APK.
2. Нажмите **Pilih video** и выберите видео с речью.
3. Выберите язык речи (модель скачается при первом запуске).
4. Задайте максимум символов на субтитр и нажмите **Buat subtitle**.
5. Отредактируйте строки, настройте стиль и экспортируйте SRT, VTT, ASS или MP4.

## Сборка

- **GitHub Actions**: отправьте репозиторий или запустите workflow **APK**. Артефакт: `Lunarvoice-apk`.
- **Локально** (Linux/macOS): Rust с `rustup`, Android NDK, JDK 17, Gradle 8.9 и CMake 3.22+.

```bash
bash build-native.sh
gradle assembleDebug
```

## Ограничения

Только `arm64-v8a`, отладочная подпись APK, язык выбирается вручную, длинные видео обрабатываются долго.

## Благодарности и лицензия

Распознавание речи: [TinyASR](https://github.com/dkaraush/tinyasr), Apache-2.0. Lunarvoice распространяется по [лицензии Apache 2.0](LICENSE).

<sub>Developed by LunarJJO</sub>

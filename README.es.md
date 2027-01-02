# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![Licencia](https://img.shields.io/badge/licencia-Apache--2.0-blue.svg)](LICENSE)
[![Demo](https://img.shields.io/badge/demo-47s%20video-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)
[![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)](https://github.com/lunarjjo/lunarvoice/releases)

Generador de subtítulos en el dispositivo para Android. Elige un video, transcribe el habla en tu teléfono en 75 idiomas, edita las líneas, aplica un estilo y exporta SRT, VTT, ASS o un MP4 nuevo con subtítulos incrustados. Sin cuenta, sin nube, sin clave de API.

[English](README.md) | [Bahasa Indonesia](README.id.md) | Español | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh-CN.md) | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

**Novedad v1.1.0:** icono nuevo y **Lunarvoice Desktop** para Windows, macOS y Linux (CLI en Python 3 + ffmpeg). Mira el [video demo de 47 s](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4), descarga los ZIP en [Releases](https://github.com/lunarjjo/lunarvoice/releases) y lee el [README de escritorio](desktop/README.md).

## Funciones

- **Transcripción sin conexión**: el reconocimiento corre en el teléfono con [TinyASR](https://github.com/dkaraush/tinyasr), modelos int4 de unos 30–38 MiB. Internet solo se usa para descargar el modelo.
- **75 idiomas**: elige el idioma hablado del catálogo.
- **Subtítulos editables** y límite de caracteres por línea ajustable.
- **Estilo**: tamaño, posición, color, fuente, negrita, contorno, caja de fondo y mayúsculas.
- **Vista previa** igual al render final.
- **Exportación**: SRT, VTT, ASS y MP4 (H.264 vía Media3 Transformer).
- **Sin rastreo**: sin análisis, sin acceso, sin red salvo la descarga del modelo.

## Descargar

- **APK**: abre [Releases](https://github.com/lunarjjo/lunarvoice/releases) y descarga `Lunarvoice.apk` (o el artefacto `Lunarvoice-apk` de la última ejecución de [Actions](https://github.com/lunarjjo/lunarvoice/actions)).
- **Requisitos**: Android 8.0+ (API 26), dispositivo arm64, unos 100 MiB libres más el modelo.

## Uso

1. Instala el APK.
2. Toca **Pilih video** y elige un video con voz.
3. Elige el idioma hablado (la primera vez descarga el modelo).
4. Ajusta el máximo de caracteres por subtítulo y toca **Buat subtitle**.
5. Edita las líneas, ajusta el estilo y exporta SRT, VTT, ASS o un MP4 con subtítulos incrustados.

## Compilar

- **GitHub Actions**: sube el repositorio o ejecuta el flujo **APK**. Sube el artefacto `Lunarvoice-apk`.
- **Local** (Linux/macOS): necesita Rust con `rustup`, Android NDK, JDK 17, Gradle 8.9 y CMake 3.22+.

```bash
bash build-native.sh
gradle assembleDebug
```

## Limitaciones

Solo `arm64-v8a`, APK firmado en modo debug, idioma elegido a mano, videos largos tardan en transcribir y renderizar.

## Créditos y licencia

Reconocimiento de voz: [TinyASR](https://github.com/dkaraush/tinyasr), Apache-2.0. Lunarvoice usa [Apache License 2.0](LICENSE).

<sub>Developed by LunarJJO</sub>

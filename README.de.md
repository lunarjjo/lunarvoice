# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![Lizenz](https://img.shields.io/badge/lizenz-Apache--2.0-blue.svg)](LICENSE)
[![Demo](https://img.shields.io/badge/demo-47s%20video-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.1.0/lunarvoice-demo.mp4)
[![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)](https://github.com/lunarjjo/lunarvoice/releases)

Untertitel-Generator auf dem Gerät für Android. Video wählen, Sprache auf dem Telefon in 75 Sprachen transkribieren, Zeilen bearbeiten, Stil setzen und als SRT, VTT, ASS oder als neues MP4 mit eingebrannten Untertiteln exportieren. Kein Konto, keine Cloud, kein API-Schlüssel.

[English](README.md) | [Bahasa Indonesia](README.id.md) | [Español](README.es.md) | [Français](README.fr.md) | Deutsch | [Português](README.pt.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh-CN.md) | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

**Neu in v1.1.0:** neues Icon und **Lunarvoice Desktop** für Windows, macOS und Linux (Python-3-CLI + ffmpeg). Sieh dir das [47-Sekunden-Demo-Video](https://github.com/lunarjjo/lunarvoice/releases/download/v1.1.0/lunarvoice-demo.mp4) an, lade die ZIP-Dateien unter [Releases](https://github.com/lunarjjo/lunarvoice/releases) herunter und lies die [Desktop-README](desktop/README.md).

## Funktionen

- **Offline-Transkription**: die Spracherkennung läuft auf dem Gerät mit [TinyASR](https://github.com/dkaraush/tinyasr), int4-Modelle mit etwa 30–38 MiB. Das Internet wird nur für den Modell-Download genutzt.
- **75 Sprachen**: die gesprochene Sprache aus dem Katalog wählen.
- **Bearbeitbare Untertitel** und einstellbares Zeichenlimit pro Zeile.
- **Stil**: Größe, Position, Farbe, Schrift, Fett, Kontur, Hintergrundbox und Großbuchstaben.
- **Vorschau** gleich dem Render-Ergebnis.
- **Export**: SRT, VTT, ASS und MP4 (H.264 über Media3 Transformer).
- **Kein Tracking**: keine Analyse, kein Login, kein Netzwerk außer dem Modell.

## Download

- **APK**: [Releases](https://github.com/lunarjjo/lunarvoice/releases) öffnen und `Lunarvoice.apk` laden (oder das Artefakt `Lunarvoice-apk` aus dem letzten [Actions](https://github.com/lunarjjo/lunarvoice/actions)-Lauf).
- **Voraussetzungen**: Android 8.0+ (API 26), arm64-Gerät, etwa 100 MiB frei plus Modell.

## Verwendung

1. APK installieren.
2. **Pilih video** antippen und ein Video mit Sprache wählen.
3. Gesprochene Sprache wählen (das Modell wird beim ersten Mal geladen).
4. Maximalzeichen pro Untertitel einstellen und **Buat subtitle** antippen.
5. Zeilen bearbeiten, Stil setzen, als SRT, VTT, ASS oder MP4 exportieren.

## Bauen

- **GitHub Actions**: Repository pushen oder den Workflow **APK** starten. Artefakt `Lunarvoice-apk`.
- **Lokal** (Linux/macOS): Rust mit `rustup`, Android NDK, JDK 17, Gradle 8.9 und CMake 3.22+.

```bash
bash build-native.sh
gradle assembleDebug
```

## Grenzen

Nur `arm64-v8a`, Debug-Signatur, Sprache wird manuell gewählt, lange Videos brauchen Zeit.

## Danksagung und Lizenz

Spracherkennung: [TinyASR](https://github.com/dkaraush/tinyasr), Apache-2.0. Lunarvoice steht unter der [Apache-Lizenz 2.0](LICENSE).

<sub>Developed by LunarJJO</sub>

# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![Licence](https://img.shields.io/badge/licence-Apache--2.0-blue.svg)](LICENSE)
[![Demo](https://img.shields.io/badge/demo-47s%20video-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)
[![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)](https://github.com/lunarjjo/lunarvoice/releases)

Générateur de sous-titres sur l'appareil pour Android. Choisissez une vidéo, transcrivez la parole sur votre téléphone en 75 langues, modifiez les lignes, appliquez un style, puis exportez en SRT, VTT, ASS ou un nouveau MP4 avec sous-titres incrustés. Sans compte, sans cloud, sans clé d'API.

[English](README.md) | [Bahasa Indonesia](README.id.md) | [Español](README.es.md) | Français | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh-CN.md) | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

**Nouveau v1.1.0 :** nouvelle icône et **Lunarvoice Desktop** pour Windows, macOS et Linux (CLI Python 3 + ffmpeg). Regardez la [vidéo de démo de 47 s](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4), téléchargez les ZIP dans [Releases](https://github.com/lunarjjo/lunarvoice/releases) et lisez le [README bureau](desktop/README.md).

## Fonctions

- **Transcription hors ligne** : la reconnaissance tourne sur le téléphone avec [TinyASR](https://github.com/dkaraush/tinyasr), modèles int4 de 30 à 38 Mio. Internet sert seulement à télécharger le modèle.
- **75 langues** : choisissez la langue parlée dans le catalogue.
- **Sous-titres modifiables** et limite de caractères par ligne réglable.
- **Style** : taille, position, couleur, police, gras, contour, boîte de fond et majuscules.
- **Aperçu** identique au rendu final.
- **Export** : SRT, VTT, ASS et MP4 (H.264 via Media3 Transformer).
- **Sans suivi** : pas d'analyse, pas de connexion, pas de réseau sauf le modèle.

## Télécharger

- **APK** : ouvrez [Releases](https://github.com/lunarjjo/lunarvoice/releases) et téléchargez `Lunarvoice.apk` (ou l'artefact `Lunarvoice-apk` de la dernière exécution [Actions](https://github.com/lunarjjo/lunarvoice/actions)).
- **Configuration** : Android 8.0+ (API 26), appareil arm64, environ 100 Mio libres plus le modèle.

## Utilisation

1. Installez l'APK.
2. Touchez **Pilih video** et choisissez une vidéo avec de la parole.
3. Choisissez la langue parlée (le modèle se télécharge au premier usage).
4. Réglez le maximum de caractères par sous-titre et touchez **Buat subtitle**.
5. Modifiez les lignes, réglez le style, exportez en SRT, VTT, ASS ou un MP4 avec sous-titres incrustés.

## Compiler

- **GitHub Actions** : poussez le dépôt ou lancez le workflow **APK**. L'artefact `Lunarvoice-apk` est fourni.
- **Local** (Linux/macOS) : Rust avec `rustup`, Android NDK, JDK 17, Gradle 8.9 et CMake 3.22+.

```bash
bash build-native.sh
gradle assembleDebug
```

## Limites

`arm64-v8a` uniquement, APK signé en debug, langue choisie à la main, les vidéos longues prennent du temps.

## Crédits et licence

Reconnaissance vocale : [TinyASR](https://github.com/dkaraush/tinyasr), Apache-2.0. Lunarvoice utilise la [licence Apache 2.0](LICENSE).

<sub>Developed by LunarJJO</sub>

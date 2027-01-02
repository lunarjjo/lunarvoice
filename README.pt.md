# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![Licença](https://img.shields.io/badge/licen%C3%A7a-Apache--2.0-blue.svg)](LICENSE)
[![Demo](https://img.shields.io/badge/demo-47s%20video-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)
[![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)](https://github.com/lunarjjo/lunarvoice/releases)

Gerador de legendas no dispositivo para Android. Escolha um vídeo, transcreva a fala no celular em 75 idiomas, edite as linhas, aplique um estilo e exporte SRT, VTT, ASS ou um novo MP4 com legendas gravadas. Sem conta, sem nuvem, sem chave de API.

[English](README.md) | [Bahasa Indonesia](README.id.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | Português | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh-CN.md) | [한국어](README.ko.md) | [हिन्दी](README.hi.md)

**Novo na v1.1.0:** ícone novo e **Lunarvoice Desktop** para Windows, macOS e Linux (CLI em Python 3 + ffmpeg). Assista ao [vídeo demo de 47 s](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4), baixe os ZIPs em [Releases](https://github.com/lunarjjo/lunarvoice/releases) e veja o [README desktop](desktop/README.md).

## Recursos

- **Transcrição offline**: o reconhecimento roda no aparelho com [TinyASR](https://github.com/dkaraush/tinyasr), modelos int4 de cerca de 30–38 MiB. A internet serve só para baixar o modelo.
- **75 idiomas**: escolha o idioma falado no catálogo.
- **Legendas editáveis** e limite de caracteres por linha ajustável.
- **Estilo**: tamanho, posição, cor, fonte, negrito, contorno, caixa de fundo e maiúsculas.
- **Prévia** igual ao render final.
- **Exportação**: SRT, VTT, ASS e MP4 (H.264 via Media3 Transformer).
- **Sem rastreio**: sem análise, sem login, sem rede além do modelo.

## Baixar

- **APK**: abra [Releases](https://github.com/lunarjjo/lunarvoice/releases) e baixe `Lunarvoice.apk` (ou o artefato `Lunarvoice-apk` da última execução de [Actions](https://github.com/lunarjjo/lunarvoice/actions)).
- **Requisitos**: Android 8.0+ (API 26), aparelho arm64, cerca de 100 MiB livres mais o modelo.

## Como usar

1. Instale o APK.
2. Toque em **Pilih video** e escolha um vídeo com fala.
3. Escolha o idioma falado (na primeira vez o modelo é baixado).
4. Ajuste o máximo de caracteres por legenda e toque em **Buat subtitle**.
5. Edite as linhas, ajuste o estilo e exporte SRT, VTT, ASS ou um MP4 com legendas gravadas.

## Compilar

- **GitHub Actions**: envie o repositório ou rode o fluxo **APK**. O artefato `Lunarvoice-apk` é gerado.
- **Local** (Linux/macOS): Rust com `rustup`, Android NDK, JDK 17, Gradle 8.9 e CMake 3.22+.

```bash
bash build-native.sh
gradle assembleDebug
```

## Limitações

Somente `arm64-v8a`, APK assinado em debug, idioma escolhido à mão, vídeos longos demoram.

## Créditos e licença

Reconhecimento de fala: [TinyASR](https://github.com/dkaraush/tinyasr), Apache-2.0. Lunarvoice usa a [Licença Apache 2.0](LICENSE).

<sub>Developed by LunarJJO</sub>

# Lunarvoice

[![APK](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml/badge.svg)](https://github.com/lunarjjo/lunarvoice/actions/workflows/apk.yml)
[![लाइसेंस](https://img.shields.io/badge/%E0%A4%B2%E0%A4%BE%E0%A4%87%E0%A4%B8%E0%A5%87%E0%A4%82%E0%A4%B8-Apache--2.0-blue.svg)](LICENSE)
[![Demo](https://img.shields.io/badge/demo-47s%20video-FF1F3D.svg)](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4)
[![Desktop](https://img.shields.io/badge/desktop-Windows%20%7C%20macOS%20%7C%20Linux-0B0B12.svg)](https://github.com/lunarjjo/lunarvoice/releases)

Android के लिए डिवाइस पर चलने वाला सबटाइटल जनरेटर। वीडियो चुनें, फ़ोन पर 75 भाषाओं में बोली का ट्रांसक्रिप्शन करें, पंक्तियाँ बदलें, स्टाइल चुनें और SRT, VTT, ASS या सबटाइटल वाला नया MP4 एक्सपोर्ट करें। खाता नहीं, क्लाउड नहीं, API कुंजी नहीं।

[English](README.md) | [Bahasa Indonesia](README.id.md) | [Español](README.es.md) | [Français](README.fr.md) | [Deutsch](README.de.md) | [Português](README.pt.md) | [Русский](README.ru.md) | [日本語](README.ja.md) | [中文](README.zh-CN.md) | [한국어](README.ko.md) | हिन्दी

**v1.1.0 में नया:** नया आइकन और **Lunarvoice Desktop** (Windows, macOS, Linux, Python 3 + ffmpeg CLI)। [47 सेकंड का डेमो वीडियो](https://github.com/lunarjjo/lunarvoice/releases/download/v1.2.0/lunarvoice-demo.mp4), [Releases](https://github.com/lunarjjo/lunarvoice/releases) की ZIP फ़ाइलें और [डेस्कटॉप README](desktop/README.md) देखें।

## विशेषताएँ

- **ऑफ़लाइन ट्रांसक्रिप्शन**: वाक् पहचान डिवाइस पर [TinyASR](https://github.com/dkaraush/tinyasr) के int4 मॉडल (लगभग 30–38 MiB) से चलती है। इंटरनेट केवल मॉडल डाउनलोड के लिए है।
- **75 भाषाएँ**: सूची से बोली जाने वाली भाषा चुनें।
- **संपादन योग्य सबटाइटल** और प्रति पंक्ति अक्षर सीमा।
- **स्टाइल**: आकार, स्थान, रंग, फ़ॉन्ट, बोल्ड, आउटलाइन, पृष्ठभूमि बॉक्स और बड़े अक्षर।
- **पूर्वावलोकन** अंतिम रेंडर जैसा ही दिखता है।
- **एक्सपोर्ट**: SRT, VTT, ASS और MP4 (Media3 Transformer से H.264)।
- **कोई ट्रैकिंग नहीं**: विश्लेषण नहीं, लॉगिन नहीं, मॉडल के अलावा कोई नेटवर्क नहीं।

## डाउनलोड

- **APK**: [Releases](https://github.com/lunarjjo/lunarvoice/releases) खोलें और `Lunarvoice.apk` डाउनलोड करें (या नवीनतम [Actions](https://github.com/lunarjjo/lunarvoice/actions) रन से आर्टिफ़ैक्ट `Lunarvoice-apk`)।
- **आवश्यकता**: Android 8.0+ (API 26), arm64 डिवाइस, लगभग 100 MiB खाली जगह और मॉडल।

## उपयोग

1. APK इंस्टॉल करें।
2. **Pilih video** दबाएँ और बोली वाला वीडियो चुनें।
3. बोली जाने वाली भाषा चुनें (पहली बार मॉडल डाउनलोड होता है)।
4. प्रति सबटाइटल अधिकतम अक्षर तय करें और **Buat subtitle** दबाएँ।
5. पंक्तियाँ बदलें, स्टाइल चुनें और SRT, VTT, ASS या MP4 एक्सपोर्ट करें।

## बिल्ड

- **GitHub Actions**: रिपॉज़िटरी पुश करें या **APK** वर्कफ़्लो चलाएँ। आर्टिफ़ैक्ट `Lunarvoice-apk` मिलेगा।
- **लोकल** (Linux/macOS): `rustup` वाला Rust, Android NDK, JDK 17, Gradle 8.9 और CMake 3.22+ चाहिए।

```bash
bash build-native.sh
gradle assembleDebug
```

## सीमाएँ

केवल `arm64-v8a`, डिबग हस्ताक्षर वाला APK, भाषा हाथ से चुननी होती है, लंबे वीडियो में समय लगता है।

## श्रेय और लाइसेंस

वाक् पहचान: [TinyASR](https://github.com/dkaraush/tinyasr), Apache-2.0। Lunarvoice [Apache License 2.0](LICENSE) के अंतर्गत है।

<sub>Developed by LunarJJO</sub>

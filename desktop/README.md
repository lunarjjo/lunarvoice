# Lunarvoice Desktop

Offline subtitle generator for **Windows, macOS and Linux**. Pick a video,
transcribe the speech with TinyASR on your computer, style the subtitles, and
export SRT, VTT, ASS, or an MP4 with burned-in subtitles. No account, no cloud,
no API key.

## What is in the package

| File | Purpose |
|---|---|
| `lunarvoice.py` | The command-line app (Python 3.8+, standard library only) |
| `lunarvoice-asr` / `lunarvoice-asr.exe` | TinyASR bridge, built for this platform |
| `lunarvoice` / `lunarvoice.cmd` | Short launcher |

You also need **ffmpeg** in your PATH (used to read audio and to burn subtitles).

## Quick install (Linux and macOS)

```bash
curl -fsSL https://raw.githubusercontent.com/lunarjjo/lunarvoice/main/desktop/install.sh | sh
lunarvoice transcribe video.mp4
```

The script downloads the latest release ZIP, installs it to
`~/.local/share/lunarvoice` and creates the `lunarvoice` launcher in
`~/.local/bin`. Set `LUNARVOICE_PREFIX` or `LUNARVOICE_BIN` to change those
folders. On Windows, unpack the ZIP and run `lunarvoice.cmd`.

## Quick start

```bash
# 1. List spoken language codes
python3 lunarvoice.py languages

# 2. Transcribe a video to SRT next to the file (language auto-detected)
python3 lunarvoice.py transcribe video.mp4

# 3. Choose the language yourself to skip detection
python3 lunarvoice.py transcribe video.mp4 --lang id

# 4. Export another format
python3 lunarvoice.py transcribe video.mp4 --lang en --format vtt -o subs.vtt

# 5. Render a new MP4 with burned-in subtitles
python3 lunarvoice.py transcribe video.mp4 --lang id --burn video-sub.mp4
```

On Windows, use `py -3 lunarvoice.py ...` or run `lunarvoice.cmd ...`.

Without `--lang`, Lunarvoice detects the spoken language with tinylid (about
4 MiB, downloaded once) from the first 30 seconds of speech and prints the
confidence. Pass `--lang CODE` to skip detection.

The first run downloads the speech model (about 30–38 MiB), the VAD model
(about 2 MiB) and the language-ID model from Hugging Face. They are cached in
your user cache folder (`~/.cache/lunarvoice` on Linux,
`~/Library/Caches/lunarvoice` on macOS, `%LOCALAPPDATA%\lunarvoice` on Windows).
After that, transcription is offline.

## Style options

```text
--max-chars 42      maximum characters per subtitle cue
--size 5            text size in percent of the video width
--pos 8             distance from the bottom in percent
--color #FFFFFF     text color (#RRGGBB)
--font Arial        font family name
--no-bold           normal font weight
--no-outline        no text outline
--box               background box behind the text
--caps              UPPERCASE subtitles
--threads 0         CPU threads (0 = automatic)
--beam 0            beam search width (0 = model default)
```

## Files and environment variables

| Variable | Effect |
|---|---|
| `LUNARVOICE_HOME` | Cache folder for models and the catalog |
| `LUNARVOICE_ASR` | Full path to `lunarvoice-asr` if it is not next to the script |

## Build from source

You need Rust (stable) and Python 3.8+.

```bash
# From the repository root
bash desktop/fetch-tinyasr.sh
cd desktop
cargo build --release
python3 -m unittest discover -s . -p 'test_*.py'
```

To cross-build, add the Rust target (`rustup target add <target>`) and run
`cargo build --release --target <target>`.

## License

Apache-2.0. Speech recognition by [TinyASR](https://github.com/dkaraush/tinyasr).

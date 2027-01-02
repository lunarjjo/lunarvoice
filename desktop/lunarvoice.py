#!/usr/bin/env python3
"""Lunarvoice Desktop - offline subtitle generator for Windows, macOS and Linux.

Transcribe a video or audio file with TinyASR on your computer, then export SRT,
VTT, ASS, or an MP4 with burned-in subtitles. No account, no cloud, no API key.

Requirements: Python 3.8+, ffmpeg in PATH, and the lunarvoice-asr binary that
ships next to this script (or is found in PATH / LUNARVOICE_ASR).
"""

import argparse
import gzip
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

CATALOG_URL = "https://huggingface.co/TelegramMessenger/TinyASR/resolve/main/models.json"
HELPERS = ("silero-vad", "tinylid", "tinypar")
CATALOG_MAX_AGE = 24 * 3600


class LunarError(Exception):
    pass


def log(msg):
    print(msg, file=sys.stderr, flush=True)


def cache_dir():
    env = os.environ.get("LUNARVOICE_HOME")
    if env:
        root = Path(env)
    elif sys.platform == "win32":
        root = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData" / "Local") / "lunarvoice"
    elif sys.platform == "darwin":
        root = Path.home() / "Library" / "Caches" / "lunarvoice"
    else:
        root = Path(os.environ.get("XDG_CACHE_HOME") or Path.home() / ".cache") / "lunarvoice"
    root.mkdir(parents=True, exist_ok=True)
    return root


def find_asr():
    exe = "lunarvoice-asr.exe" if sys.platform == "win32" else "lunarvoice-asr"
    candidates = []
    env = os.environ.get("LUNARVOICE_ASR")
    if env:
        candidates.append(Path(env))
    here = Path(__file__).resolve().parent
    candidates.append(here / exe)
    candidates.append(here / "bin" / exe)
    found = shutil.which("lunarvoice-asr") or shutil.which(exe)
    if found:
        candidates.append(Path(found))
    for c in candidates:
        if c.is_file():
            return str(c)
    raise LunarError(
        "lunarvoice-asr was not found. Keep it next to lunarvoice.py, put it in PATH, "
        "or set LUNARVOICE_ASR to its full path."
    )


def find_ffmpeg():
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        raise LunarError("ffmpeg was not found in PATH. Install ffmpeg and try again.")
    return ffmpeg


def run(cmd, **kw):
    proc = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **kw)
    if proc.returncode != 0:
        err = proc.stderr.decode("utf-8", "replace").strip() if isinstance(proc.stderr, bytes) else proc.stderr
        raise LunarError(f"command failed ({proc.returncode}): {' '.join(str(c) for c in cmd[:3])}...\n{err}")
    return proc


def asr_version(asr):
    out = run([asr, "version"]).stdout
    try:
        return int(out.decode("utf-8", "replace").strip())
    except ValueError:
        raise LunarError("lunarvoice-asr returned an unexpected version.")


def fetch_catalog(force=False):
    cache = cache_dir() / "models.json"
    fresh = cache.exists() and (time.time() - cache.stat().st_mtime) < CATALOG_MAX_AGE
    if not fresh or force:
        tmp = cache.with_suffix(".json.part")
        try:
            req = urllib.request.Request(CATALOG_URL, headers={"User-Agent": "lunarvoice-desktop/1.1"})
            with urllib.request.urlopen(req, timeout=30) as resp, open(tmp, "wb") as out:
                shutil.copyfileobj(resp, out)
            tmp.replace(cache)
        except Exception as exc:
            if tmp.exists():
                tmp.unlink()
            if not cache.exists():
                raise LunarError(f"cannot download the model catalog: {exc}")
            log(f"warning: catalog refresh failed ({exc}); using the cached copy")
    try:
        entries = json.loads(cache.read_text(encoding="utf-8"))
    except Exception as exc:
        raise LunarError(f"the cached catalog is corrupt ({exc}); delete {cache} and retry.")
    if not isinstance(entries, list):
        raise LunarError("the model catalog has an unexpected format.")
    return entries


def resolve(entries, lib_version):
    """Per language code, pick the highest version <= the library version."""
    best = {}
    for e in entries:
        try:
            version = int(e.get("version", 0))
        except (TypeError, ValueError):
            continue
        if version > lib_version:
            continue
        for code in e.get("languages", []):
            key = str(code).lower().replace("_", "-")
            if key not in best or version > best[key][0]:
                best[key] = (version, e)
    return {k: v[1] for k, v in best.items()}


def key(code):
    return code.lower().replace("_", "-")


def download(url, directory):
    name = url.rsplit("/", 1)[-1]
    if name.endswith(".gz"):
        name = name[:-3]
    out = directory / name
    if out.is_file() and out.stat().st_size > 0:
        return out
    tmp = directory / (name + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "lunarvoice-desktop/1.1"})
    with urllib.request.urlopen(req, timeout=120) as resp:
        total = int(resp.headers.get("Content-Length") or 0)
        read = 0
        last = -1
        with gzip.GzipFile(fileobj=resp) as gz, open(tmp, "wb") as fh:
            while True:
                chunk = gz.read(1 << 20)
                if not chunk:
                    break
                fh.write(chunk)
                read += len(chunk)
                if total:
                    pct = int(read * 100 / total)
                    if pct >= last + 10:
                        last = pct
                        log(f"  {name}: {min(pct, 100)}%")
    tmp.replace(out)
    return out


def extract_audio(input_file, pcm_path):
    ffmpeg = find_ffmpeg()
    cmd = [ffmpeg, "-nostdin", "-v", "error", "-y", "-i", str(input_file),
           "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", str(pcm_path)]
    try:
        run(cmd)
    except LunarError as exc:
        raise LunarError(
            f"ffmpeg could not read audio from {input_file}. Check that the file has an audio track.\n{exc}"
        )
    if not pcm_path.exists() or pcm_path.stat().st_size < 4:
        raise LunarError(f"no audio was found in {input_file}.")


def parse_words(raw):
    words = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or not line.startswith("["):
            continue
        try:
            items = json.loads(line)
        except json.JSONDecodeError:
            continue
        for it in items:
            try:
                text = str(it.get("text", "")).strip()
                if text:
                    words.append((float(it["start"]), float(it["end"]), text))
            except (KeyError, TypeError, ValueError):
                continue
    return words


def group_cues(raw, lang, max_chars):
    words = parse_words(raw)
    sep = "" if lang[:2].lower() in ("zh", "ja", "th") else " "
    cues = []
    for start, end, text in words:
        if not cues:
            cues.append([start, end, text])
            continue
        last = cues[-1]
        if (len(last[2]) + len(text) >= max_chars
                or start - last[1] > 0.8
                or last[2][-1] in ".?!。？！"):
            cues.append([start, end, text])
        else:
            last[1] = end
            last[2] = last[2] + sep + text
    return cues


def ts(seconds, sep):
    ms = int(seconds * 1000)
    if ms < 0:
        ms = 0
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d}{sep}{ms % 1000:03d}"


def to_srt(cues):
    blocks = []
    for i, (start, end, text) in enumerate(cues, 1):
        blocks.append(f"{i}\n{ts(start, ',')} --> {ts(end, ',')}\n{text}\n")
    return "\n".join(blocks)


def to_vtt(cues):
    lines = ["WEBVTT", ""]
    for start, end, text in cues:
        lines.append(f"{ts(start, '.')} --> {ts(end, '.')}")
        lines.append(text)
        lines.append("")
    return "\n".join(lines)


def to_txt(cues):
    return "\n".join(text for _, _, text in cues) + "\n"


def hex_color(value):
    v = value.strip().lstrip("#")
    if len(v) == 3:
        v = "".join(ch * 2 for ch in v)
    if len(v) != 6:
        raise LunarError(f"invalid color: {value} (use #RRGGBB)")
    try:
        r, g, b = int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16)
    except ValueError:
        raise LunarError(f"invalid color: {value} (use #RRGGBB)")
    return r, g, b


def to_ass(cues, style):
    r, g, b = hex_color(style["color"])
    primary = f"&H00{b:02X}{g:02X}{r:02X}"
    outline_colour = "&H60000000" if style["box"] else "&H00000000"
    bold = -1 if style["bold"] else 0
    border_style = 3 if style["box"] else 1
    outline = 3 if (style["outline"] or style["box"]) else 0
    font_size = int(style["size"] * 12.8)
    margin_v = int(style["pos"] * 7.2)
    font = style["font"].replace(",", " ")
    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        "PlayResX: 1280",
        "PlayResY: 720",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, Bold, BorderStyle, Outline, Alignment, MarginV",
        f"Style: D,{font},{font_size},{primary},{outline_colour},{bold},{border_style},{outline},2,{margin_v}",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Text",
    ]
    for start, end, text in cues:
        t0 = ts(start, ".")[1:-1]
        t1 = ts(end, ".")[1:-1]
        body = text.upper() if style["caps"] else text
        body = body.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")
        lines.append(f"Dialogue: 0,{t0},{t1},D,{body}")
    return "\n".join(lines) + "\n"


def burn_video(input_file, output_file, ass_text):
    ffmpeg = find_ffmpeg()
    work = Path(tempfile.mkdtemp(prefix="lunarvoice-"))
    try:
        (work / "subs.ass").write_text(ass_text, encoding="utf-8")
        out = Path(output_file).resolve()
        out.parent.mkdir(parents=True, exist_ok=True)
        cmd = [ffmpeg, "-nostdin", "-v", "error", "-y", "-i", str(Path(input_file).resolve()),
               "-vf", "ass=subs.ass", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
               "-pix_fmt", "yuv420p", "-c:a", "copy", str(out)]
        if not out.suffix:
            raise LunarError("the --burn output path needs a file extension, for example out.mp4.")
        run(cmd, cwd=str(work))
        if not out.exists() or out.stat().st_size == 0:
            raise LunarError("ffmpeg did not write the output video.")
        return out
    finally:
        shutil.rmtree(work, ignore_errors=True)


def default_sidecar(input_file, fmt):
    p = Path(input_file)
    return p.with_name(p.stem + "." + fmt)


def cmd_languages(args):
    lib_version = asr_version(find_asr())
    entries = fetch_catalog()
    best = resolve(entries, lib_version)
    rows = []
    for code in sorted(best):
        if code in HELPERS:
            continue
        model = best[code].get("model", "").rsplit("/", 1)[-1].replace(".gz", "")
        rows.append((code, model))
    print(f"Library version: {lib_version}")
    print(f"{'code':<12} model")
    for code, model in rows:
        print(f"{code:<12} {model}")
    return 0


def detection_candidates(best):
    """One candidate per base language, in catalog order (default variant first)."""
    seen = set()
    out = []
    for code in best:
        if code in HELPERS:
            continue
        base = code.split("-")[0]
        if base in seen:
            continue
        seen.add(base)
        out.append(code)
    return out


def detect_language(asr, best, vad_path, pcm, models):
    entry = best.get("tinylid")
    if not entry:
        raise LunarError("the catalog has no tinylid model for language detection.")
    log("Detecting language...")
    lid_path = download(entry["model"], models)
    probe = pcm.with_name("detect.pcm")
    with open(pcm, "rb") as src, open(probe, "wb") as dst:
        dst.write(src.read(90 * 16000 * 4))
    cmd = [asr, "detect", "--model", str(lid_path), "--vad", str(vad_path),
           "--pcm", str(probe), "--candidates", ",".join(detection_candidates(best))]
    proc = run(cmd)
    probe.unlink(missing_ok=True)
    text = proc.stdout.decode("utf-8", "replace").strip().splitlines()
    if not text:
        raise LunarError("language detection returned no answer.")
    try:
        result = json.loads(text[-1])
        lang = str(result["lang"])
        prob = float(result.get("p", 0.0))
    except (ValueError, KeyError, TypeError):
        raise LunarError("language detection returned an unexpected answer.")
    log(f"Detected language: {lang} (confidence {prob:.0%})")
    if prob < 0.4:
        log("warning: low confidence; pass --lang to choose the language yourself")
    selected = key(lang)
    if selected not in best:
        base = selected.split("-")[0]
        variants = [c for c in best if c not in HELPERS and c.split("-")[0] == base]
        if not variants:
            raise LunarError(f"detected language '{lang}' has no model in the catalog; pass --lang.")
        selected = variants[0]
    return selected


def cmd_transcribe(args):
    if not Path(args.input).is_file():
        raise LunarError(f"input file not found: {args.input}")
    asr = find_asr()
    lib_version = asr_version(asr)
    entries = fetch_catalog()
    best = resolve(entries, lib_version)
    if "silero-vad" not in best:
        raise LunarError("the catalog has no silero-vad entry.")
    if args.lang and args.lang.lower() != "auto":
        lang = args.lang
        lang_key = key(lang)
        if lang_key not in best:
            known = ", ".join(sorted(c for c in best if c not in HELPERS)[:20])
            raise LunarError(f"language '{lang}' is not in the catalog. Examples: {known} ...")
    else:
        lang = None

    models = cache_dir() / "models"
    models.mkdir(parents=True, exist_ok=True)
    log("Model: downloading or checking cache...")
    vad_path = download(best["silero-vad"]["model"], models)

    work = Path(tempfile.mkdtemp(prefix="lunarvoice-"))
    try:
        pcm = work / "audio.pcm"
        log("Reading audio...")
        extract_audio(args.input, pcm)
        if lang is None:
            lang_key = detect_language(asr, best, vad_path, pcm, models)
            lang = lang_key
        else:
            lang_key = key(lang)
        log(f"Language: {lang}")
        model_path = download(best[lang_key]["model"], models)
        log(f"Model ready: {model_path.name}")
        log("Transcribing...")
        cmd = [asr, "transcribe", "--model", str(model_path), "--vad", str(vad_path),
               "--lang", lang, "--pcm", str(pcm), "--beam", str(args.beam),
               "--threads", str(args.threads)]
        proc = run(cmd)
        raw = proc.stdout.decode("utf-8", "replace")
        cues = group_cues(raw, lang, args.max_chars)
        if not cues:
            raise LunarError("no speech was recognized. Check the language and that the audio has speech.")

        style = {
            "size": args.size, "pos": args.pos, "color": args.color, "font": args.font,
            "bold": not args.no_bold, "outline": not args.no_outline, "box": args.box, "caps": args.caps,
        }
        fmt = args.format or ("srt" if (args.output or not args.burn) else None)
        written = []
        if fmt:
            if fmt == "srt":
                text = to_srt(cues)
            elif fmt == "vtt":
                text = to_vtt(cues)
            elif fmt == "ass":
                text = to_ass(cues, style)
            elif fmt == "txt":
                text = to_txt(cues)
            elif fmt == "json":
                text = json.dumps(
                    [{"start": round(s, 3), "end": round(e, 3), "text": t} for s, e, t in cues],
                    ensure_ascii=False, indent=2,
                ) + "\n"
            else:
                raise LunarError(f"unknown format: {fmt}")
            dest = Path(args.output) if args.output else default_sidecar(args.input, fmt)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text, encoding="utf-8")
            written.append(str(dest))
            log(f"Wrote {dest} ({len(cues)} cues)")

        if args.burn:
            log("Rendering video with burned-in subtitles...")
            out = burn_video(args.input, args.burn, to_ass(cues, style))
            written.append(str(out))
            log(f"Wrote {out}")

        print(f"{len(cues)} cues")
        for path in written:
            print(path)
        return 0
    finally:
        if not args.keep_temp:
            shutil.rmtree(work, ignore_errors=True)


def build_parser():
    p = argparse.ArgumentParser(
        prog="lunarvoice.py",
        description="Lunarvoice Desktop - offline subtitles on Windows, macOS and Linux.",
    )
    sub = p.add_subparsers(dest="command", required=True)

    sub.add_parser("languages", help="list the spoken language codes you can transcribe")

    t = sub.add_parser("transcribe", help="transcribe a video or audio file and export subtitles")
    t.add_argument("input", help="input video or audio file")
    t.add_argument("--lang", help="spoken language code, for example id or en (default: auto-detect)")
    t.add_argument("-o", "--output", help="subtitle output path (default: next to the input file)")
    t.add_argument("--format", choices=["srt", "vtt", "ass", "txt", "json"], help="subtitle format")
    t.add_argument("--burn", metavar="OUT.mp4", help="render a new video with burned-in subtitles")
    t.add_argument("--max-chars", type=int, default=42, help="maximum characters per subtitle (default: 42)")
    t.add_argument("--size", type=float, default=5.0, help="subtitle size in percent of the video width (default: 5)")
    t.add_argument("--pos", type=float, default=8.0, help="distance from the bottom in percent (default: 8)")
    t.add_argument("--color", default="#FFFFFF", help="text color, #RRGGBB (default: #FFFFFF)")
    t.add_argument("--font", default="Arial", help="font family name (default: Arial)")
    t.add_argument("--no-bold", action="store_true", help="use a normal font weight")
    t.add_argument("--no-outline", action="store_true", help="disable the text outline")
    t.add_argument("--box", action="store_true", help="draw a background box behind the text")
    t.add_argument("--caps", action="store_true", help="write subtitles in UPPERCASE")
    t.add_argument("--threads", type=int, default=0, help="CPU threads (default: automatic)")
    t.add_argument("--beam", type=int, default=0, help="beam search width (default: model default)")
    t.add_argument("--keep-temp", action="store_true", help="keep temporary audio and subtitle files")
    return p


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    args = build_parser().parse_args(argv)
    try:
        if args.command == "languages":
            return cmd_languages(args)
        if args.command == "transcribe":
            if args.max_chars < 8:
                raise LunarError("--max-chars must be at least 8.")
            return cmd_transcribe(args)
        return 2
    except LunarError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("cancelled", file=sys.stderr)
        return 130


if __name__ == "__main__":
    sys.exit(main())

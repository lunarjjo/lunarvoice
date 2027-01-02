#!/usr/bin/env python3
"""Package a built desktop bridge into a release ZIP.

Usage: python3 desktop/package.py <rust-target> [out-dir]

Output: <out-dir>/<artifact>.zip containing
  <artifact>/lunarvoice-asr[.exe]
  <artifact>/lunarvoice.py
  <artifact>/README.md
  <artifact>/LICENSE
  <artifact>/lunarvoice (or lunarvoice.cmd on Windows)
"""

import sys
import zipfile
from pathlib import Path

NAMES = {
    "x86_64-unknown-linux-gnu": "lunarvoice-desktop-linux-x64",
    "x86_64-pc-windows-msvc": "lunarvoice-desktop-windows-x64",
    "aarch64-apple-darwin": "lunarvoice-desktop-macos-arm64",
    "x86_64-apple-darwin": "lunarvoice-desktop-macos-x64",
}

LAUNCHER_SH = b'#!/bin/sh\nexec python3 "$(dirname "$0")/lunarvoice.py" "$@"\n'
LAUNCHER_CMD = b'@echo off\r\npy -3 "%~dp0lunarvoice.py" %*\r\n'


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: package.py <rust-target> [out-dir]")
    target = sys.argv[1]
    out_dir = Path(sys.argv[2] if len(sys.argv) > 2 else "dist")
    root = Path(__file__).resolve().parent.parent
    name = NAMES.get(target, "lunarvoice-desktop-" + target)
    windows = "windows" in target
    exe = "lunarvoice-asr.exe" if windows else "lunarvoice-asr"
    binary = root / "desktop" / "target" / target / "release" / exe
    if not binary.is_file():
        raise SystemExit(f"missing binary: {binary}")

    files = [
        (exe, binary.read_bytes(), 0o644 if windows else 0o755),
        ("lunarvoice.py", (root / "desktop" / "lunarvoice.py").read_bytes(), 0o644),
        ("README.md", (root / "desktop" / "README.md").read_bytes(), 0o644),
        ("LICENSE", (root / "LICENSE").read_bytes(), 0o644),
    ]
    if windows:
        files.append(("lunarvoice.cmd", LAUNCHER_CMD, 0o644))
    else:
        files.append(("lunarvoice", LAUNCHER_SH, 0o755))

    out_dir.mkdir(parents=True, exist_ok=True)
    archive = out_dir / (name + ".zip")
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as z:
        for fname, data, mode in files:
            zi = zipfile.ZipInfo(f"{name}/{fname}", date_time=(2027, 1, 2, 0, 0, 0))
            zi.external_attr = (0o100000 | mode) << 16
            zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, data)
    print(f"wrote {archive} ({archive.stat().st_size} bytes)")


if __name__ == "__main__":
    main()

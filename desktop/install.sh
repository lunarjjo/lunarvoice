#!/usr/bin/env sh
# Install Lunarvoice Desktop from the latest GitHub release (Linux and macOS).
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/lunarjjo/lunarvoice/main/desktop/install.sh | sh
#   sh desktop/install.sh
#
# Environment:
#   LUNARVOICE_PREFIX  install folder   (default: ~/.local/share/lunarvoice)
#   LUNARVOICE_BIN     launcher folder  (default: ~/.local/bin)
set -eu

REPO="lunarjjo/lunarvoice"
PREFIX="${LUNARVOICE_PREFIX:-$HOME/.local/share/lunarvoice}"
BIN_DIR="${LUNARVOICE_BIN:-$HOME/.local/bin}"

os="$(uname -s)"
arch="$(uname -m)"

case "$os" in
    Linux)
        if [ "$arch" != "x86_64" ] && [ "$arch" != "amd64" ]; then
            echo "error: no Linux build for $arch yet (only x86_64 is published)." >&2
            echo "You can still run the source version: python3 lunarvoice.py --help" >&2
            exit 1
        fi
        asset="lunarvoice-desktop-linux-x64.zip"
        dir="lunarvoice-desktop-linux-x64"
        ;;
    Darwin)
        case "$arch" in
            arm64|aarch64)
                asset="lunarvoice-desktop-macos-arm64.zip"
                dir="lunarvoice-desktop-macos-arm64"
                ;;
            x86_64|amd64)
                asset="lunarvoice-desktop-macos-x64.zip"
                dir="lunarvoice-desktop-macos-x64"
                ;;
            *)
                echo "error: no macOS build for $arch." >&2
                exit 1
                ;;
        esac
        ;;
    *)
        echo "error: this installer supports Linux and macOS. On Windows, download the ZIP from" >&2
        echo "https://github.com/$REPO/releases/latest and run lunarvoice.cmd." >&2
        exit 1
        ;;
esac

for tool in curl unzip; do
    if ! command -v "$tool" >/dev/null 2>&1; then
        echo "error: $tool is required. Install it and run this script again." >&2
        exit 1
    fi
done
if ! command -v python3 >/dev/null 2>&1; then
    echo "warning: python3 was not found in PATH; Lunarvoice needs Python 3.8+ to run." >&2
fi

tmp="$(mktemp -d 2>/dev/null || mktemp -d -t lunarvoice)"
trap 'rm -rf "$tmp"' EXIT HUP INT TERM

url="https://github.com/$REPO/releases/latest/download/$asset"
echo "Downloading $asset ..."
curl -fsSL "$url" -o "$tmp/pkg.zip"
unzip -q "$tmp/pkg.zip" -d "$tmp/unpacked"
src="$tmp/unpacked/$dir"
if [ ! -f "$src/lunarvoice-asr" ] || [ ! -f "$src/lunarvoice.py" ]; then
    echo "error: the downloaded package is incomplete." >&2
    exit 1
fi

mkdir -p "$(dirname "$PREFIX")" "$BIN_DIR"
backup="$PREFIX.old.$$"
if [ -e "$PREFIX" ]; then
    mv "$PREFIX" "$backup"
fi
if ! cp -R "$src" "$PREFIX"; then
    if [ -e "$backup" ]; then
        mv "$backup" "$PREFIX"
    fi
    echo "error: could not copy files to $PREFIX" >&2
    exit 1
fi
rm -rf "$backup"

cat > "$BIN_DIR/lunarvoice" <<EOF
#!/bin/sh
exec python3 "$PREFIX/lunarvoice.py" "\$@"
EOF
chmod +x "$BIN_DIR/lunarvoice" "$PREFIX/lunarvoice-asr"

echo "Installed Lunarvoice Desktop to $PREFIX"
echo "Launcher: $BIN_DIR/lunarvoice"
case ":$PATH:" in
    *":$BIN_DIR:"*) ;;
    *) echo "Add this folder to your PATH: export PATH=\"$BIN_DIR:\$PATH\"" ;;
esac
if command -v ffmpeg >/dev/null 2>&1; then
    echo "ffmpeg found. Try: lunarvoice transcribe video.mp4"
else
    echo "ffmpeg is required for audio and burned-in video. Install ffmpeg, then try: lunarvoice transcribe video.mp4"
fi

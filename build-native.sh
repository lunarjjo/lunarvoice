#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
TINYASR_COMMIT=82df8aaa266baacd80f54f80459028dd24e55b31
if [ ! -d tinyasr ]; then
    GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/dkaraush/tinyasr
fi
git -C tinyasr fetch --depth 1 origin "$TINYASR_COMMIT" 2>/dev/null || true
git -C tinyasr checkout -q "$TINYASR_COMMIT" 2>/dev/null || echo "warning: pinned TinyASR commit not found, using current checkout"
rustup target add aarch64-linux-android
command -v cargo-ndk >/dev/null || cargo install cargo-ndk --locked
(cd tinyasr && cargo ndk -t arm64-v8a --platform 26 build --release --features c-api)
mkdir -p app/src/main/cpp/lib
cp tinyasr/target/aarch64-linux-android/release/libtinyasr.a app/src/main/cpp/lib/

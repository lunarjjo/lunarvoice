#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
[ -d tinyasr ] || GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 https://github.com/dkaraush/tinyasr
rustup target add aarch64-linux-android
command -v cargo-ndk >/dev/null || cargo install cargo-ndk --locked
(cd tinyasr && cargo ndk -t arm64-v8a --platform 26 build --release --features c-api)
mkdir -p app/src/main/cpp/lib
cp tinyasr/target/aarch64-linux-android/release/libtinyasr.a app/src/main/cpp/lib/

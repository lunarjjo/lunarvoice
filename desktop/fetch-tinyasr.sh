#!/usr/bin/env bash
# Fetch TinyASR at the pinned commit. Only Cargo.toml, src/ and include/ are
# checked out, so no model blobs are downloaded. The desktop crate depends on
# it as a path dependency with the c-api feature.
#
# Usage: bash desktop/fetch-tinyasr.sh
set -euo pipefail
cd "$(dirname "$0")/.."
TINYASR_COMMIT=82df8aaa266baacd80f54f80459028dd24e55b31
SRC=tinyasr

if [ -f "$SRC/Cargo.toml" ] && [ -d "$SRC/src" ] && [ -f "$SRC/include/tinyasr.h" ] \
    && ! git -C "$SRC" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    # A source tree exported without .git (for example from the Android build).
    echo "TinyASR sources already present in $SRC"
    exit 0
fi

if [ -d "$SRC/.git" ] && git -C "$SRC" rev-parse -q --verify HEAD >/dev/null 2>&1; then
    if git -C "$SRC" cat-file -e "${TINYASR_COMMIT}^{commit}" 2>/dev/null; then
        echo "TinyASR sources already present in $SRC"
        exit 0
    fi
fi

rm -rf "$SRC"
mkdir -p "$SRC"
(
    cd "$SRC"
    git init -q
    git remote add origin https://github.com/dkaraush/tinyasr.git
    git fetch -q --depth 1 --filter=blob:none origin "$TINYASR_COMMIT" || {
        git fetch -q --depth 1 origin "$TINYASR_COMMIT"
    }
    git sparse-checkout init --cone
    git sparse-checkout set src include
    git checkout -q FETCH_HEAD
)
echo "TinyASR sources ready in $SRC"

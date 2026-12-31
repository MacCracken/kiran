#!/usr/bin/env bash
# Fetches `wasmtime`, the program that runs the modules of scripts, into build/tools/: the version that kiran is tried with.
#
#     scripts/get_wasmtime.sh            wasmtime, for x86_64 Linux
#     scripts/get_wasmtime.sh windows    wasmtime.exe, for the suites on Windows (gates.sh finds it there)
set -eo pipefail
cd "$(dirname "$0")/.."
VERSION=52.0.1
FROM="https://github.com/bytecodealliance/wasmtime/releases/download/v$VERSION"
if [ "$1" = windows ]; then
    FILE="wasmtime-v$VERSION-x86_64-windows.zip" SUM=7dd398f6c5347d5f0b421fb13c3805ee0e1c08198d2fc499cdcedb539bb986c6 NAME=wasmtime.exe
else
    FILE="wasmtime-v$VERSION-x86_64-linux.tar.xz" SUM=d9ba28a44c5eef07c6ca9290264433087895a601aef48ba7ea37d92922fdca9b NAME=wasmtime
fi
mkdir -p build/tools
DIR=$(mktemp -d build/tools/new.XXXXXX)
trap 'rm -rf "$DIR"' EXIT
curl -sSfL --retry 5 --retry-all-errors -o "$DIR/$FILE" "$FROM/$FILE"
echo "$SUM  $DIR/$FILE" | sha256sum -c - > /dev/null
# Only the program itself is taken out, whatever else is in there.
python3 -I - "$DIR/$FILE" "${FILE%.zip}" "$NAME" "$DIR/$NAME" <<'PY'
import shutil, sys, tarfile, zipfile
archive, folder, name, to = sys.argv[1:]
folder = folder.removesuffix(".tar.xz")
if archive.endswith(".zip"):
    source = zipfile.ZipFile(archive).open(f"{folder}/{name}")
else:
    source = tarfile.open(archive).extractfile(f"{folder}/{name}")
with source, open(to, "wb") as f:
    shutil.copyfileobj(source, f)
PY
chmod 755 "$DIR/$NAME"
mv "$DIR/$NAME" "build/tools/$NAME"
echo "build/tools/$NAME: $VERSION"

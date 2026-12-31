#!/usr/bin/env bash
# Builds an example as a game of its own would be, in build/examples/<name>, and runs it there.
#
#     scripts/example.sh <name> [--aarch64 | --win]      such as scene_loader; a list without a name
#
# A project like this has a cyrius.cyml with the stdlib that it needs, and in its lib/ the bundles that it includes: kiran's from
# dist/ and the others from lib/. A game lists them in its [deps] instead, and `cyrius deps` fetches them.
set -euo pipefail
cd "$(dirname "$0")/.."
name=${1:-}
[ -n "$name" ] && [ -f "docs/examples/$name.cyr" ] || { sed -n '2,8s/^# \{0,1\}//p' "$0"; grep -l '^fn main' docs/examples/*.cyr | sed 's|.*/\(.*\)\.cyr|  \1|'; exit 2; }
flag=${2:-}
how=
case $flag in --aarch64) how=qemu-aarch64 ;; --win) how=wine ;; esac
d="build/examples/$name$flag"
mkdir -p "$d/lib" "$d/build"
bundles=$(sed -n 's|^include "lib/\(.*\)\.cyr"$|\1|p' "docs/examples/$name.cyr")
files= leaves=
for b in $bundles; do if [ -f "dist/$b.cyr" ]; then files="$files dist/$b.cyr"; else files="$files lib/$b.cyr"; fi; done
# What these need of the stdlib, by what they include and by the lists beside kiran's bundles. hisab is in the core's.
# shellcheck disable=SC2086 # files and words without spaces
for leaf in syscalls args $(sed -n 's|^include "lib/\(.*\)\.cyr"$|\1|p' $files) $(cat dist/*.deps | grep -v '^#'); do
    case " $leaves " in *" \"$leaf\", "*) ;; *) leaves="$leaves\"$leaf\", " ;; esac
done
printf '[package]\nname = "%s"\nversion = "0.0.0"\ncyrius = "%s"\n[build]\nentry = "main.cyr"\noutput = "build/game"\n[deps]\nstdlib = [%s]\n' \
    "$name" "$(sed -n 's/^cyrius = "\(.*\)"/\1/p' cyrius.cyml)" "${leaves%, }" > "$d/cyrius.cyml"
cp "docs/examples/$name.cyr" "$d/main.cyr"
cp docs/examples/say.cyr "$d/say.cyr"
(cd "$d" && cyrius deps) > "$d/build.log" 2>&1 || { tail -3 "$d/build.log" >&2; exit 1; }
# shellcheck disable=SC2086 # as above
cp $files "$d/lib/"
# shellcheck disable=SC2086 # nothing, or a flag
(cd "$d" && CYRIUS_DCE=0 cyrius build $flag main.cyr build/game.exe) >> "$d/build.log" 2>&1 || { tail -5 "$d/build.log" >&2; exit 1; }
exe="${WASMTIME_EXE:-build/tools/wasmtime.exe}"
# What runs scripts on Windows, beside the game, where kiran looks for it.
[ "$flag" != --win ] || [ ! -f "$exe" ] || ln -f "$exe" "$d/build/wasmtime.exe" 2> /dev/null || cp "$exe" "$d/build/wasmtime.exe"
export WINEDEBUG="${WINEDEBUG:--all}"
cd "$d"
exec $how build/game.exe

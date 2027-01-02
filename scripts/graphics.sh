#!/usr/bin/env bash
# Puts together a program that draws on a graphics card.
#
#     scripts/graphics.sh [--own | --play] <program.cyr> <where it goes>
#
# Such a program has a function `mabda_main(table, card)` in the place of `main`, and is an object that is linked with mabda's C
# starter and its graphics library, wgpu-native, as mabda's docs/stdlib-integration.md says; `cyrius build` alone can't do that. It
# includes what it needs itself, but for the stdlib, which comes from [deps] in cyrius.cyml. With --own it gets hisab and kiran's
# own sources in front as well: the core, the bundles `models`, `images` and `rendering`, and what they stand on. With --play it
# gets all that a game in a window has: physics in three dimensions, sound and rooms besides, and the window.
#
# Needed are gcc, objcopy, git and python3, and mabda beside this folder, or where $MABDA says, with its library: mabda's
# deps/fetch-wgpu.sh gets it. The starter is that of the version that cyrius.cyml names.
set -euo pipefail
cd "$(dirname "$0")/.."
own=0
[ "${1:-}" != "--own" ] || { own=1; shift; }
[ "${1:-}" != "--play" ] || { own=2; shift; }
[ $# -eq 2 ] || { sed -n '2,18s/^# \{0,1\}//p' "$0"; exit 2; }
program=$1 out=$2
mabda=${MABDA:-../mabda}
library="$mabda/deps/wgpu-native"
[ -f "$library/lib/libwgpu_native.a" ] || { echo "graphics.sh: no $library/lib/libwgpu_native.a: run mabda's deps/fetch-wgpu.sh" >&2; exit 2; }
tag=$(sed -n '/^\[deps.mabda\]/,/^$/s/^tag = "\(.*\)"/\1/p' cyrius.cyml)
mkdir -p "$(dirname "$out")" build/graphics
starter="build/graphics/starter-$tag"
if [ ! -f "$starter.o" ]; then
    # With names of its own, as somebody else may be at the same.
    git -C "$mabda" show "$tag:deps/wgpu_main.c" > "$starter.$$.c"
    gcc -c "$starter.$$.c" -I"$mabda/deps" -I"$library/include" -O2 -o "$starter.$$.o"
    mv "$starter.$$.o" "$starter.o"
    rm "$starter.$$.c"
fi
python3 - "$program" "$own" > "$out.unit.cyr" <<'PY'
import re, sys
text = open("cyrius.cyml", encoding="utf-8").read()
def names(section, key):
    part = re.search(rf"^\[{re.escape(section)}\]\n((?:(?!\[).*\n?)*)", text, re.M).group(1)
    return re.findall(r'"([^"]+)"', re.search(rf"^{key} = \[(.*?)\]", part, re.S | re.M).group(1))
print("object;")
play = sys.argv[2] == "2"
for leaf in dict.fromkeys(names("deps", "stdlib") + ["mmap", "dynlib", "sakshi", "tagged", "chrono", "thread_local", "assert"] + ["yukti", "vani"] * play):
    print(f'include "lib/{leaf}.cyr"')
# A library, or a bundle of kiran's by its name. soorat's brings zlib, which shravan needs as well.
SHOWN = ["lib/ranga.cyr", "models", "images", "rendering"]
ALL = ["lib/impetus-3d.cyr", "physics-3d", "lib/abaco.cyr", "lib/dhvani-core.cyr", "audio", "loudspeaker", "lib/soorat-gpu-gltf.cyr", "lib/shravan.cyr", "audio-files",
       "lib/goonj.cyr", "lib/naad.cyr", "lib/garjan.cyr", "lib/ghurni.cyr", "audio-made", "acoustics", "audio-bodies"] + SHOWN + [
       "lib/takhti.cyr", "lib/setu.cyr", "lib/cylander.cyr", "lib/cylander-gpu.cyr", "window",
       "lib/sadish.cyr", "lib/rupa.cyr", "lib/rekha.cyr", "lib/rekha_face_data.cyr", "lib/kashi_font_data.cyr", "lib/dhancha.cyr", "menus"]
if sys.argv[2] != "0":
    print('include "lib/hisab.cyr"')
    for f in names("lib", "modules"):
        print(f'include "{f}"')
    for part in ALL if play else ["lib/soorat-gpu-gltf.cyr"] + SHOWN + ["lib/mabda-wlclient.cyr"]:
        for f in [part] if part.startswith("lib/") else names("lib." + part, "modules"):
            print(f'include "{f}"')
print(f'include "{sys.argv[1]}"')
PY
# Without the comments, which are four tenths of it: the compiler has no room for them beside a whole game.
rm -rf "$out.lean"
python3 scripts/lean.py "$out.unit.cyr" "$out.lean" > "$out.lean.cyr"
# shellcheck disable=SC2086 # more flags, if any
cycc ${GRAPHICS_FLAGS:-} < "$out.lean.cyr" > "$out.o" 2> "$out.log" || { grep -v '^note' "$out.log" | head -30 >&2; exit 1; }
# These have the names of functions in C's library, which the graphics library calls.
objcopy -L memcpy -L memset -L memchr -L strlen -L strchr -L strstr -L memeq -L atoi -L print_num -L println "$out.o"
gcc "$starter.o" "$out.o" "$library/lib/libwgpu_native.a" -lpthread -ldl -lm -o "$out"

#!/usr/bin/env bash
# gates.sh — every check that there is. CI runs this script, a job for each group of parts.
#
#   bash scripts/gates.sh                    # everything; logs in build/gates/
#   bash scripts/gates.sh hygiene elf        # some parts
#   JOBS=8 bash scripts/gates.sh             # as many steps at a time; 4 otherwise
#
# The parts:
#   hygiene   format, line length, comments, the program builds without a warning and runs, links between documents
#   ledger    scripts/ledger.py: nothing of 1.1.0 is missing that is due
#   oracle    exact arithmetic, the references by two methods, faults planted in them, and the judge that `truth` uses
#   dist      dist/ is current, and a program in a project of its own can use it, on every target, with logging and without
#   examples  the programs in docs/examples/ print what tests/examples.txt says, on every target
#   program   the program `kiran` does what tests/program.txt says, on every target
#   coverage  the suites enter at least 80 % of the public functions
#   bench     every tests/*.bcyr runs. How fast is for whoever reads it, on a quiet machine
#   truth     the port's own answers (tests/answers*.cyr) against the oracle, and the same ones on every target
#   graphics  what is drawn on a graphics card: tests/graphics/ and the viewer, and a picture against the oracle's. It needs a card,
#             gcc, and mabda beside this folder or where $MABDA says, and is in no job of CI
#   elf, bounds, aarch64, pe    every suite on x86_64, with checked bounds, on aarch64 (qemu) and on Windows (wine)
#   fuzz      every tests/**/*.fcyr, twice, with memory poisoned in two ways: a write past a block is seen, and a read as well
# After them, `same` compares what the suites printed on each target with x86_64: every line has to be equal.
#
# - lib/ is held to cyrius.lock before anything else. A build fills it again, and would repair what this has to find.
# - The gate says what is wrong and changes nothing. All it writes is under build/.
# - What cannot be looked at is SKIPPED by name, never passed in silence. In CI a missing tool is a failure.
# - wine can lose output and still exit 0, so a suite counts only with its summary, and with x86_64's lines.
# scripts/gates_faults.py plants a fault for each check, and this script has to object to every one.
set -u
cd "$(dirname "$0")/.." || exit 2
OUT=build/gates
mkdir -p "$OUT"
export WINEDEBUG=-all
JOBS=${JOBS:-4}

have() { command -v "$1" > /dev/null; }
bad() { echo "FAILED: $*"; exit 1; }
lacks() { [ -z "${CI:-}" ] || bad "$1, and CI has to have it"; echo "SKIPPED: $1"; } # something is missing here
# The warnings in a log. UPSTREAM(L44): that all libraries together have more than 128 KB of tables is none; it is gone once dead code is taken out.
# Nor is it one that mabda asks a graphics card by calls that Windows hasn't: what draws is for Linux, and its suites need no card.
warned() { grep 'warning:' "$1" | grep -v 'warning: large static data\|lib/mabda.cyr:.* is not routed on CYRIUS_TARGET_WIN'; }
room() { while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done; } # until one more may start

part_hygiene() {
    local f twice
    for f in $(find src programs tests docs/examples scripts/probes -name '*.*cyr' 2> /dev/null | sort); do
        cyrius fmt --check "$f" > /dev/null 2>&1 || bad "format of $f"
        ! lints "$f" | grep . || bad "lint of $f"
        ! cyrius doc --check "$f" 2>&1 | grep 'undocumented:' || bad "a function without a comment in $f"
    done
    cyrius build src/main.cyr "$OUT/kiran" > "$OUT/build.log" 2>&1 || { tail -5 "$OUT/build.log"; bad "the program does not build"; }
    ! warned "$OUT/build.log" || bad "warnings in the program"
    [ "$("$OUT/kiran" --version)" = "kiran $(cat VERSION)" ] || bad "the program does not run, or has another version than VERSION"
    cyrius vet src/main.cyr > "$OUT/vet.log" 2>&1 || { tail -5 "$OUT/vet.log"; bad "cyrius vet"; }
    # What is compiled here gets the library's modules by [build], and the bundle by [lib].
    diff <(listed lib) <(listed build) || bad "[lib] and [build] of cyrius.cyml name other modules"
    diff <({ listed lib; for f in $(sed -n 's/^\[\(lib\..*\)\]$/\1/p' cyrius.cyml); do listed "$f"; done | sort -u; } | sort) <(ls src/*.cyr | grep -v '^src/main.cyr$' | sort) || bad "a module of src/ is in no bundle, or in the core and another one"
    # Those of the other bundles are named by the suites and the answers themselves.
    named "lib.physics" tests/physics tests/physics_logging
    named "lib.physics lib.fluids lib.navigation lib.audio lib.net" tests/answers.cyr
    named "lib.net" tests/net tests/net_logging
    named "lib.script" tests/scripts tests/scripts_logging
    named "lib.audio lib.voice lib.script lib.script-audio lib.script-voice" tests/scripts_voice
    named "lib.ai" tests/ai tests/ai_logging
    named "lib.audio lib.voice lib.ai lib.ai-voice" tests/ai_voice
    named "lib.physics-3d" tests/physics_3d
    named "lib.physics-3d lib.audio lib.acoustics" tests/answers_3d.cyr
    named "lib.physics-3d lib.dynamics lib.heat lib.wear lib.wings lib.astronomy lib.weather lib.weather-bodies" tests/answers_dynamics.cyr
    named "lib.dynamics" tests/dynamics tests/dynamics_logging
    named "lib.dynamics lib.heat" tests/heat
    named "lib.physics lib.dynamics lib.heat lib.heat-bodies" tests/heat_bodies
    named "lib.physics lib.dynamics lib.wear" tests/wear
    named "lib.physics-3d lib.dynamics lib.wear" tests/wear_3d
    named "lib.physics-3d lib.dynamics lib.wings" tests/wings
    named "lib.behavior lib.creatures" tests/answers_behavior.cyr
    named "lib.behavior" tests/behavior
    named "lib.creatures" tests/creatures
    named "lib.brain" tests/brain
    named "lib.ai lib.behavior lib.ai-behavior" tests/ai_moods
    named "lib.biology lib.plants lib.chemistry lib.decays" tests/answers_biology.cyr
    named "lib.biology" tests/biology
    named "lib.biology lib.plants" tests/plants
    named "lib.chemistry" tests/chemistry
    named "lib.chemistry lib.decays" tests/decays
    named "lib.astronomy lib.orbits lib.weather lib.biology lib.weather-plants" tests/answers_astronomy.cyr
    named "lib.astronomy" tests/astronomy
    named "lib.astronomy lib.orbits" tests/orbits
    named "lib.astronomy lib.weather" tests/weather
    named "lib.astronomy lib.weather lib.dynamics lib.heat lib.weather-heat" tests/weather_heat
    named "lib.astronomy lib.weather lib.biology lib.plants lib.weather-plants" tests/weather_plants
    named "lib.physics lib.astronomy lib.weather lib.weather-bodies" tests/weather_bodies
    named "lib.physics-3d lib.dynamics lib.wings lib.astronomy lib.weather lib.weather-wings lib.weather-bodies" tests/weather_wings
    named "lib.audio lib.audio-made lib.acoustics lib.astronomy lib.weather lib.weather-audio" tests/weather_sound
    named "lib.lore" tests/lore
    named "lib.lore lib.chance" tests/chance
    named "lib.fluids" tests/fluids
    named "lib.physics lib.fluids lib.fluid-bodies" tests/fluid_bodies
    named "lib.physics-3d lib.fluids lib.fluid-bodies" tests/fluid_bodies_3d
    named "lib.navigation" tests/nav tests/nav_logging
    named "lib.physics lib.navigation lib.navigation-bodies" tests/nav_bodies
    named "lib.physics-3d lib.navigation lib.navigation-bodies" tests/nav_bodies_3d
    named "lib.audio" tests/audio_logging
    named "lib.audio lib.audio-files" tests/audio
    named "lib.audio lib.audio-made" tests/audio_made
    named "lib.audio lib.audio-made lib.acoustics" tests/acoustics
    named "lib.audio lib.voice" tests/voice tests/voice_logging
    named "lib.audio lib.audio-files lib.media" tests/media tests/media_logging
    named "lib.physics lib.audio lib.audio-bodies" tests/audio_bodies
    named "lib.models" tests/models
    named "lib.models lib.images" tests/images tests/answers_models.cyr
    named "lib.models lib.rendering" tests/rendering tests/rendering_logging
    named "lib.window" tests/window
    named "lib.models lib.menus" tests/menus
    # A game can have any bundles together, but for the two kinds of physics: so no two modules have the same name in them.
    twice=$(for f in $(ls src/*.cyr | grep -v '_3d\.cyr$'); do sed -nE 's/^(fn|struct|enum|trait|const|var) (\w+).*/\2/p; s/^ +(_?KIRAN_\w+)(\(\w+\))? = .*/\1/p' "$f" | sort -u; done | sort | uniq -d)
    [ -z "$twice" ] || bad "more than one module has: $(echo $twice)"
    python3 scripts/check_docs.py "$OUT/kiran" || bad "the documents"
    python3 scripts/reference.py --check || bad "the reference"
    # A copy with a fault in it has no place for that any more.
    [ -n "${PLANTED:-}" ] || python3 scripts/gates_faults.py --check || bad "a planted fault has no place"
}
named() { # named <sections> <files, or folders of suites>...: whether each of them names the modules of these sections
    local s=$1 f one
    shift
    for f in "$@"; do
        [ ! -d "$f" ] || f="$f/test.cyml"
        # shellcheck disable=SC2086 # sections have no spaces
        diff <(for one in $s; do listed "$one"; done) <(sed -n 's/^include "\(src\/.*\)"$/\1/p; s/^ *"..\/..\/\(src\/.*\)",$/\1/p' "$f") || bad "$f and [$s] name other modules"
    done
}
# What cyrius lint objects to, but for a #derive that is too long: there is no way to break one (L26 of the plan).
lints() { # by cyrlint itself: `cyrius lint` compiles a file first, and looks at none that needs others in front of it
    cyrlint "$1" 2>&1 | sed -n 's/^ *warn line \([0-9]*\): \(.*\)$/\1 \2/p' | while read -r n what; do
        [ "$what" = "line exceeds 120 characters" ] && sed -n "${n}p" "$1" | grep -q '^#derive(' || echo "line $n: $what"
    done
}
listed() { sed -n "/^\[$1\]/,/^\]/s/^    \"\(.*\)\",\$/\1/p" cyrius.cyml; } # the modules of a section of cyrius.cyml
part_ledger() { python3 scripts/ledger.py --check || bad "the ledger"; }
part_oracle() {
    if ! have g++ || ! echo '#include <mpfr.h>' | g++ -E -x c++ - > /dev/null 2>&1; then lacks "no g++ with MPFR"; return; fi
    python3 scripts/oracle/exact_check.py || bad "exact arithmetic"
    python3 scripts/oracle/cross.py || bad "the two methods differ"
    python3 scripts/oracle/faults.py > "$OUT/oracle-faults.log" 2>&1 || { grep -v '^caught' "$OUT/oracle-faults.log"; bad "a fault in the oracle gets past it"; }
    tail -1 "$OUT/oracle-faults.log"
    python3 scripts/oracle/sweep.py --self-test || bad "the judge"
}
# What runs scripts on Windows.
WASMTIME_EXE=${WASMTIME_EXE:-build/tools/wasmtime.exe}
# What the bundles in dist/ stand on.
BUNDLES="lib/hisab.cyr lib/impetus.cyr lib/impetus-3d.cyr lib/pravash.cyr lib/raasta.cyr lib/abaco.cyr lib/dhvani-core.cyr lib/goonj.cyr lib/naad.cyr lib/garjan.cyr lib/ghurni.cyr lib/sankoch-zlib.cyr lib/shravan.cyr lib/svara.cyr lib/varna.cyr lib/shabdakosh.cyr lib/shabda.cyr lib/prani.cyr lib/soorat-gltf.cyr lib/chitra.cyr lib/ranga.cyr lib/takhti.cyr lib/setu.cyr lib/cylander.cyr lib/sadish.cyr lib/rupa.cyr lib/rekha.cyr lib/rekha_face_data.cyr lib/kashi_font_data.cyr lib/dhancha.cyr lib/majra-relay.cyr lib/kavach-wasm.cyr lib/hoosh-client.cyr lib/dravya.cyr lib/ushma.cyr lib/pavan.cyr lib/bhava-f64.cyr lib/jantu.cyr lib/mastishk.cyr lib/vanaspati.cyr lib/tanmatra.cyr lib/falak.cyr lib/badal.cyr lib/pramana.cyr"
consumer() { # consumer <program> <what it says> <how to run> <more stdlib modules> [flags...]: in a project of its own
    local program=$1 says=$2 how=$3 leaf leaves
    local d="$OUT/$program" log="$OUT/$program.log"
    # hisab comes with kiran, and brings what it needs itself: dist/kiran.deps lists only what is needed besides.
    leaves="\"syscalls\"$4"
    # shellcheck disable=SC2013,SC2086 # files and words without spaces
    for leaf in $(sed -n 's|^include "lib/\(.*\)\.cyr"$|\1|p' $BUNDLES) $(cat dist/*.deps | grep -v '^#'); do leaves="$leaves, \"$leaf\""; done
    rm -rf "$d"
    mkdir -p "$d/build"
    printf '[package]\nname = "consumer"\nversion = "0.0.0"\ncyrius = "%s"\n[build]\nentry = "main.cyr"\noutput = "build/consumer"\n[deps]\nstdlib = [%s]\n' \
        "$(sed -n 's/^cyrius = "\(.*\)"/\1/p' cyrius.cyml)" "$leaves" > "$d/cyrius.cyml"
    cp "tests/$program.cyr" "$d/main.cyr"
    (cd "$d" && cyrius deps) > "$log" 2>&1 || { tail -3 "$log"; bad "the consumer's dependencies"; }
    # shellcheck disable=SC2086 # files without spaces
    cp $BUNDLES dist/*.cyr "$d/lib/"
    shift 4
    (cd "$d" && cyrius build "$@" main.cyr build/consumer.exe) >> "$log" 2>&1 || { tail -5 "$log"; bad "$program.cyr does not build with dist/ $*"; }
    ! warned "$log" || bad "warnings in $program.cyr with dist/ $*"
    # Beside a game for Windows, where kiran looks for it.
    [ "$program $how" != "consumer_script wine" ] || [ ! -f "$WASMTIME_EXE" ] || ln -f "$WASMTIME_EXE" "$d/build/wasmtime.exe" 2> /dev/null || cp "$WASMTIME_EXE" "$d/build/wasmtime.exe"
    # shellcheck disable=SC2086 # nothing, or a command
    [ "$($how "$d/build/consumer.exe" | tr -d '\r')" = "$says" ] || bad "$program.cyr goes wrong with dist/ $*"
}
consumers() { # consumers <how to run> <more stdlib modules> [flags...]: one with the core alone, and with each bundle
    rm -f "$OUT/consumer.failed"
    beside consumer "there is no such entity: 3v1" "$@"
    beside consumer_physics "a ball rests on a floor" "$@"
    beside consumer_physics_3d "a ball rests on a floor" "$@"
    beside consumer_fluids "a ball floats" "$@"
    beside consumer_navigation "two guards have changed places" "$@"
    beside consumer_audio "somebody hums in the rain" "$@"
    beside consumer_acoustics "a door is opened" "$@"
    beside consumer_voice "a guard speaks, and a wolf answers" "$@"
    beside consumer_media "a film has begun again" "$@"
    beside consumer_models "a ball is seen by day" "$@"
    beside consumer_images "red is shown as cyan" "$@"
    [ "$1" = wine ] || beside consumer_window "W is pressed, and let go in another window" "$@"        # see not_here
    [ "$1" = wine ] || beside consumer_menus "a menu opens, and its button closes it" "$@"
    beside consumer_script "$([ "$1" = wine ] && [ ! -f "$WASMTIME_EXE" ] && echo "a door stays shut" || echo "a door opens")" "$@"
    beside consumer_ai "a guard shrugs" "$@"
    beside consumer_dynamics "a glass breaks, ice melts and a kite climbs" "$@"
    beside consumer_behavior "a deer runs, and a guard is snappy" "$@"
    beside consumer_biology "a tree blooms, and somebody is out of breath" "$@"
    beside consumer_astronomy "a moon has gone round, and a leaf is blown away" "$@"
    beside consumer_net "two programs agree" "pair $1" "$2, \"args\"" "${@:3}"
    wait
    [ ! -e "$OUT/consumer.failed" ] || exit 1
}
pair() { # pair [how to run] <program>: starts it as a server and as a player, over a real socket, and compares what they say
    local home how="$*"
    home=$(mktemp "$OUT/home.XXXXXX")
    # shellcheck disable=SC2086 # a command and a file without spaces
    $how home > "$home" &
    for _ in $(seq 200); do [ -s "$home" ] && break; sleep 0.1; done
    # shellcheck disable=SC2086 # as above
    said=$($how anna "$(head -n 1 "$home" | tr -d '\r')" | tr -d '\r')
    wait $!
    if [ -n "$said" ] && [ "$said" = "$(sed 1d "$home" | tr -d '\r')" ]; then echo "two programs agree"; else echo "$said, and $(sed 1d "$home")"; fi
}
beside() { # the same as consumer, while others are built; CONSUMER has one of them alone, for a planted fault that no other one can see
    [ -z "${CONSUMER:-}" ] || [ "$1" = "$CONSUMER" ] || return 0
    room
    { (consumer "$@") || touch "$OUT/consumer.failed"; } &
}
part_dist() {
    ! grep -q '_kiran_program' dist/kiran.cyr || bad "the program is in the bundle"
    # `cyrius distlib --all` writes those behind the core and then says that they do not compile: it tries them without
    # the core and what they stand on. Whether they do with them is what the programs here find out.
    [ -n "${CONSUMER:-}" ] || cyrius distlib --all --check > "$OUT/dist.log" 2>&1 || { tail -5 "$OUT/dist.log"; bad "dist/ is not current: run cyrius distlib --all"; }
    consumers "" ""
    consumers "" ', "sakshi"' -D KIRAN_LOGGING
    local on="x86_64"
    if have qemu-aarch64; then consumers qemu-aarch64 "" --aarch64; on="$on, aarch64"; fi
    if have wine; then wine_ready; consumers wine "" --win; on="$on, Windows"; fi
    echo "dist/ is current, and a program can use it on $on"
}
part_examples() {
    local on="x86_64"
    examples ""
    if have qemu-aarch64; then examples --aarch64; on="$on, aarch64"; fi
    if have wine; then wine_ready; examples --win; on="$on, Windows"; fi
    echo "$(grep -c '^\$ ' tests/examples.txt) examples, the same on $on"
}
examples() { # examples <flag of a target>: each as a project of its own, all of them against tests/examples.txt
    local n d="$OUT/examples$1"
    rm -rf "$d"
    mkdir -p "$d"
    for n in $(sed -n 's/^\$ //p' tests/examples.txt); do
        room
        { bash scripts/example.sh "$n" "$1" > "$d/$n.told" 2>&1 || echo "[it goes wrong]" >> "$d/$n.told"; } &
    done
    wait
    [ "$(grep -l '^fn main' docs/examples/*.cyr docs/examples/*/replay.cyr | wc -l)" = "$(grep -c '^\$ ' tests/examples.txt)" ] || bad "an example that tests/examples.txt doesn't have"
    for n in $(sed -n 's/^\$ //p' tests/examples.txt); do
        ! warned "build/examples/$n$1/build.log" || bad "warnings in the example $n $1"
        if [ "$1 $n" = "--win scripting_demo" ] && [ ! -f "$WASMTIME_EXE" ]; then
            echo "no script ran on Windows, as there is no $WASMTIME_EXE: scripts/get_wasmtime.sh windows"
            continue
        fi
        # How long a frame takes is another number each time.
        diff <(sed -n "/^\$ $n\$/,/^\$ /{/^\$ /!p}" tests/examples.txt) <(tr -d '\r' < "$d/$n.told" | sed 's/avg .*slow$/avg ...ms, ... slow/') | head -8 | grep . && bad "the example $n says something else $1"
    done
    return 0
}
part_program() {
    session x86_64 ""
    local on="x86_64"
    if have qemu-aarch64; then session aarch64 qemu-aarch64 --aarch64; on="$on, aarch64"; fi
    if have wine; then wine_ready; session Windows wine --win; on="$on, Windows"; fi
    # AGNOS has no place here where it could run, so for that it is only compiled.
    cyrius build --agnos src/main.cyr "$OUT/kiran.agnos" > "$OUT/agnos.log" 2>&1 || { grep -a 'error' "$OUT/agnos.log" | head -3; bad "it doesn't compile for AGNOS"; }
    ! warned "$OUT/agnos.log" || bad "warnings for AGNOS"
    echo "$(grep -c '^\$ kiran' tests/program.txt) command lines, the same on $on"
}
session() { # session <target> <how to run> [flag of the target]: calls what tests/program.txt calls, and compares
    local line code
    # shellcheck disable=SC2086 # nothing, or a flag; nothing, or a command; and the words of a line
    cyrius build ${3:-} src/main.cyr "$OUT/kiran.exe" > "$OUT/program.log" 2>&1 || { tail -5 "$OUT/program.log"; bad "the program does not build on $1"; }
    ! warned "$OUT/program.log" || bad "warnings in the program on $1"
    grep '^\$ kiran' tests/program.txt | while IFS= read -r line; do
        printf '\n%s\n' "$line"
        # shellcheck disable=SC2086
        $2 "$OUT/kiran.exe" ${line#??kiran} < /dev/null 2>&1
        code=$?
        echo "[$code]"
    done > "$OUT/program.said"                       # no pipe: wine leaves servers behind that would hold it open
    tr -d '\r' < "$OUT/program.said" > "$OUT/program.told"
    diff <(tail -n +3 tests/program.txt) "$OUT/program.told" | head -8 | grep . && bad "the program says something else on $1"
    return 0
}
part_coverage() {
    cyrius coverage --exec --min 80 > "$OUT/coverage.log" 2>&1 || { tail -5 "$OUT/coverage.log"; bad "less than 80 % of the functions are entered"; }
    grep 'Functions executed' "$OUT/coverage.log" | sed 's/^ *Functions executed: *//; s/  \[.*/ of the public functions/'
}
part_bench() {
    local f log
    for f in $(find tests -name '*.bcyr' | sort); do
        log="$OUT/bench-$(suite "$f").log"
        cyrius bench "$f" > "$log" 2>&1 || { tail -5 "$log"; bad "benchmark $f"; }
        ! warned "$log" || bad "warnings in $f"
        grep ' avg (' "$log" | sed 's/^ */    /; s/ (min.*//'
    done
}
part_truth() {
    local p on="x86_64" all
    # TRUTH has one of them alone, for a planted fault that no other one can see.
    read -ra all <<< "${TRUTH:-answers answers_3d answers_dynamics answers_behavior answers_biology answers_astronomy answers_models}"
    for p in "${all[@]}"; do truth "$p"; done
    # The same calls on the other targets: every character of the answers is the same.
    if have qemu-aarch64; then for p in "${all[@]}"; do answers "$p" --aarch64; alike "$p" aarch64 qemu-aarch64; done; on="$on, aarch64"; fi
    if have wine; then wine_ready; for p in "${all[@]}"; do answers "$p" --win; alike "$p" Windows wine; done; on="$on, Windows"; fi
    echo "the same answers on $on"
}
truth() { # truth <program>: what tests/<program>.cyr answers, against the oracle
    local p=$1 name
    answers "$p" ""
    mkdir -p "$OUT/truth-$p"
    python3 scripts/oracle/sweep.py --keep "$OUT/truth-$p" "$OUT/$p.exe" > "$OUT/truth-$p.log" 2>&1 || { grep -A2 -E '[1-9][0-9]* wrong  |^exact\.Undecided|^[A-Za-z]*Error' "$OUT/truth-$p.log" | head -12; bad "an answer past its limit, or another decision"; }
    # Only what is answered gets asked, so that a function which has stopped answering would go unseen.
    for name in $(grep -o 'asked("[^"]*' "tests/$p.cyr" | cut -d'"' -f2 | sort -u); do
        grep -q "^$name " "$OUT/truth-$p/calls" || bad "$name is in tests/$p.cyr and is not answered"
    done
    echo "$p: $(tail -1 "$OUT/truth-$p.log")"
}
answers() { # answers <program> <flag of a target>: builds tests/<program>.cyr for it
    # UPSTREAM(L34): with dead code taken out, as cyrius.cyml has it, a program with dhvani is refused on x86_64 though nothing is wrong.
    # shellcheck disable=SC2086 # nothing, or a flag
    CYRIUS_DCE=0 cyrius build $2 "tests/$1.cyr" "$OUT/$1.exe" > "$OUT/$1.log" 2>&1 || { tail -5 "$OUT/$1.log"; bad "the answers do not build $2"; }
    ! warned "$OUT/$1.log" || bad "warnings in the answers $2"
}
alike() { # alike <program> <target> <how to run>
    "$3" "$OUT/$1.exe" < "$OUT/truth-$1/calls" 2> /dev/null | tr -d '\r' | cmp - "$OUT/truth-$1/answers" || bad "other answers on $2"
}
part_graphics() {
    local p f code sum library="${MABDA:-../mabda}/deps/wgpu-native/lib/libwgpu_native.a"
    if ! have gcc || ! have objcopy || [ ! -f "$library" ]; then lacks "no gcc, or no $library"; return; fi
    rm -f "$OUT"/draw-*
    for p in frames picture speed consumer; do graphic "tests/graphics/$p.cyr" "$p" & done
    graphic programs/show.cyr show &
    graphic programs/kiran_play.cyr play &
    graphic docs/examples/ebbpost/play.cyr ebbpost &
    wait
    for p in frames picture speed consumer show play ebbpost; do [ -x "$OUT/draw-$p" ] || { head -5 "$OUT/draw-$p.told"; bad "$p does not build for a graphics card"; }; done
    for p in frames picture speed consumer show play ebbpost; do ! warned "$OUT/draw-$p.log" || bad "warnings in $p"; done
    # One that is ended by Cyrius leaves threads of the graphics driver behind, and would never be over.
    timeout -k 3 100 "$OUT/draw-consumer" > "$OUT/draw-consumer.told" 2>&1
    code=$?
    [ $code -ne 77 ] || { lacks "no graphics card"; return; }
    [ $code -eq 0 ] && grep -q '^a red box is drawn$' "$OUT/draw-consumer.told" || { tail -3 "$OUT/draw-consumer.told"; bad "a program that draws goes wrong with dist/"; }
    timeout -k 3 100 "$OUT/draw-frames" > "$OUT/draw-frames.told" 2>&1 || { grep FAIL "$OUT/draw-frames.told" | head -8; bad "what is drawn is wrong"; }
    grep ' passed, 0 failed (' "$OUT/draw-frames.told" || bad "the frames didn't get to their end"
    timeout -k 3 100 "$OUT/draw-picture" "$OUT/picture.raw" > "$OUT/draw-picture.told" 2>&1 || { tail -3 "$OUT/draw-picture.told"; bad "the picture can't be drawn"; }
    python3 scripts/oracle/picture.py "$OUT/picture.raw" || bad "the picture is another one than the oracle's"
    timeout -k 3 100 "$OUT/draw-show" docs/examples/evening.cyml --picture "$OUT/evening.png" --size 320x180 > "$OUT/draw-show.told" 2>&1 || { tail -3 "$OUT/draw-show.told"; bad "the viewer can't show docs/examples/evening.cyml"; }
    [ "$(od -An -tx1 -j16 -N8 "$OUT/evening.png" | tr -d ' ')" = 00000140000000b4 ] || bad "the viewer's picture has another size"
    timeout -k 3 100 "$OUT/draw-show" docs/examples/none.cyml --picture "$OUT/none.png" > /dev/null 2>&1
    [ $? -eq 1 ] || bad "the viewer shows a level that there isn't"
    # A level that is played. Without a desktop there is no window, and it has to say so.
    timeout -k 3 100 "$OUT/draw-play" docs/examples/yard.toml --steps 90 --picture "$OUT/yard.png" --size 320x180 > "$OUT/draw-play.told" 2>&1 || { tail -3 "$OUT/draw-play.told"; bad "kiran-play can't play docs/examples/yard.toml"; }
    ! grep '^kiran-play: ' "$OUT/draw-play.told" || bad "kiran-play passes something over in docs/examples/yard.toml"
    python3 scripts/oracle/played.py "$OUT/yard.png" || bad "what is played looks wrong"
    sed 's/open = true/open = false/' tests/scenes/menu.toml > "$OUT/no-menu.toml"
    for p in menu no-menu; do
        f=tests/scenes/$p.toml
        [ -f "$f" ] || f="$OUT/$p.toml"
        timeout -k 3 100 "$OUT/draw-play" "$f" --steps 3 --picture "$OUT/$p.png" > "$OUT/draw-play.told" 2>&1 || { tail -3 "$OUT/draw-play.told"; bad "kiran-play can't show a menu"; }
    done
    python3 scripts/oracle/menu.py "$OUT/menu.png" "$OUT/no-menu.png" || bad "a menu looks wrong"
    env -u WAYLAND_DISPLAY -u SETU_SOCKET timeout -k 3 100 "$OUT/draw-play" docs/examples/yard.toml > "$OUT/draw-play.told" 2>&1
    [ $? -eq 1 ] && grep -q '^kiran-play: there is no window to be had: ' "$OUT/draw-play.told" || bad "kiran-play doesn't say that there is no desktop"
    # A game goes the same way with pictures and without: by the same keys, to the same number as in tests/examples.txt.
    for p in 1 2 3; do
        timeout -k 3 100 "$OUT/draw-ebbpost" $p --replay "$OUT/ebbpost-$p.png" > "$OUT/draw-ebbpost.told" 2>&1 || { tail -3 "$OUT/draw-ebbpost.told"; bad "Ebbpost can't be played"; }
        sum=$(sed -n "s/^level $p, step [0-9]*, sum //p" "$OUT/draw-ebbpost.told")
        [ -n "$sum" ] && grep -q "^level $p: .*, sum $sum\$" tests/examples.txt || bad "Ebbpost goes another way with pictures"
    done
    echo "3 rounds of Ebbpost, the same with pictures and without"
}
graphic() { # graphic <program> <name>: builds one that draws
    local own=--own
    [ "$2" != consumer ] || own=                      # it takes the bundles
    [ "$2" != play ] && [ "$2" != ebbpost ] || own=--play
    # shellcheck disable=SC2086 # nothing, or a flag
    bash scripts/graphics.sh $own "$1" "$OUT/draw-$2" > "$OUT/draw-$2.told" 2>&1
}

suite() { local s=${1#tests/}; s=${s%.*cyr}; echo "${s//\//-}"; } # tests/logging/events.tcyr is logging-events
# Whether a suite is for none of Windows, as what it stands on isn't: setu and cylander know Linux alone. Its test.cyml says so.
not_here() { [ "$1" = pe ] && grep -qs '^# Not for Windows' "$(dirname "$2")/test.cyml"; } # not_here <target> <suite's file>
asked_suites() { # every suite, or those that SUITES names, for a planted fault that no other one can see
    local f
    for f in $(find tests -name '*.tcyr' | sort); do
        [ -n "${SUITES:-}" ] && [[ " $SUITES " != *" $(suite "$f") "* ]] || echo "$f"
    done
}
# Whether a suite has failed since wasmtime.exe has crashed beside it. Wine 11.23 lets that happen on a busy machine: 4 times
# in 856 runs without kiran, always at the same place in it, and never in 1460 on Windows (2026-12-31). So it has to be a suite
# that runs modules, wine has to say that a program has crashed, and the summary that this wasn't the suite itself.
crashed_beside() { # crashed_beside <suite's file> <its log, without .log>
    [ -e "$2.failed" ] && grep -q 'scripts/modules\.cyr' "$1" && grep -qa '^wine: Unhandled ' "$2.log" &&
        grep -qaE '^[0-9]+ passed, [0-9]+ failed \(' <(tr -d '\r' < "$2.log")
}
suites() { # suites <name> [flags...]: each suite, with a log of its own
    local name=$1 dir="$OUT/$1" f s right=1
    shift
    mkdir -p "$dir"
    rm -f "$dir"/*.log "$dir"/*.failed               # a suite that is gone must not be counted
    for f in $(asked_suites); do
        s=$(suite "$f")
        ! not_here "$name" "$f" || { echo "    not for Windows: $s"; continue; }
        room
        { cyrius test "$@" "$f" > "$dir/$s.log" 2>&1 || touch "$dir/$s.failed"; } &
    done
    wait
    for f in $(asked_suites); do
        s=$(suite "$f")
        ! not_here "$name" "$f" || continue
        for _ in 1 2 3 4; do
            crashed_beside "$f" "$dir/$s" || break
            echo "    again, as wasmtime.exe has crashed in wine: $s"
            rm -f "$dir/$s.failed"
            cyrius test "$@" "$f" > "$dir/$s.log" 2>&1 || touch "$dir/$s.failed"
        done
        # Each one that fails is named, and not only the first.
        [ ! -e "$dir/$s.failed" ] || { grep -E 'FAIL|error' "$dir/$s.log" | head -10; echo "FAILED: $s on $name"; right=0; continue; }
        grep -qE '^[1-9][0-9]* passed, 0 failed \(' <(tr -d '\r' < "$dir/$s.log") || bad "$s didn't run on $name"
        ! warned "$dir/$s.log" || bad "warnings in $s on $name"
    done
    [ $right -eq 1 ] || exit 1
    # What the suites say themselves begins with the first group's name; before it stands what cyrius says.
    told "$name" > "$OUT/$name.told"
    awk '/^[0-9]+ passed, [0-9]+ failed \(/ { s += $1; n++ } END { print n " suites, " s " checks" }' "$OUT/$name.told"
}
told() { # told <target> [<another>]: what its suites said, of those that the other one has as well
    local f
    for f in "$OUT/$1"/*.log; do
        [ -z "${2:-}" ] || [ -e "$OUT/$2/$(basename "$f")" ] || ! grep -qs '^# Not for Windows' "tests/$(basename "$f" .log | sed 's/-.*//')/test.cyml" || continue
        basename "$f" .log
        tr -d '\r' < "$f" | sed -n '/^=== /,$p'
    done
}
part_elf() { suites elf; }
part_bounds() { suites bounds --bounds; }
part_aarch64() { if have qemu-aarch64; then suites aarch64 --aarch64; else lacks "no qemu-aarch64"; fi; }
# A Wine of its own, so that nobody's settings count, with a server that stays until the part ends: one that leaves between
# two programs can meet the next on its way out, which then says nothing at all. Or the Wine that WINEPREFIX names, which is
# left alone. Distributions keep the server outside of the PATH (Ubuntu 24.04: /usr/lib/wine/wineserver64).
wine_ready() {
    [ -z "${WINEPREFIX:-}" ] || return 0
    export WINEPREFIX="$PWD/$OUT/wine"
    [ -f "$WINEPREFIX/system.reg" ] || { mkdir -p "$WINEPREFIX" && wine wineboot -i > /dev/null 2>&1; }
    WINESERVER=$(command -v wineserver || find /usr/lib /usr/lib64 /usr/libexec /opt -name 'wineserver*' -type f -perm -u+x 2> /dev/null | sort | head -1)
    [ -n "$WINESERVER" ] || bad "no wineserver"
    export WINESERVER
    # Somebody may have left one here that never goes by itself, and then this would wait as long.
    timeout 60 "$WINESERVER" -w || bad "a server is still there from another run: WINEPREFIX=$WINEPREFIX wineserver -k ends it"
    "$WINESERVER" -p
    trap '"$WINESERVER" -k' EXIT
}
part_pe() {
    if ! have wine; then lacks "no wine"; return; fi
    wine_ready
    if [ -f "$WASMTIME_EXE" ]; then
        WASMTIME="Z:$(realpath "$WASMTIME_EXE" | tr / '\\')" suites pe --win
    else
        suites pe --win
        echo "no script ran on Windows, as there is no $WASMTIME_EXE: scripts/get_wasmtime.sh windows"
    fi
}
asked_fuzzers() { # every fuzzer, or the one that FUZZER names, for a planted fault that no other one can see
    find tests -name "${FUZZER:-*}.fcyr" | sort
}
part_fuzz() {
    local f log
    # Without one of the two nobody looks at the last block, and a write past its end gets through.
    for f in $(asked_fuzzers); do
        grep -qE '^[^#]*(assert_summary|poison_sweep)\(\)' "$f" || bad "$f ends without assert_summary() or poison_sweep()"
    done
    for f in $(asked_fuzzers); do
        room
        log="$OUT/fuzz-$(suite "$f").log"
        rm -f "$log.failed"
        { cyrius fuzz --poison=ab "$f" > "$log" 2>&1 || touch "$log.failed"; } &
    done
    wait
    for f in $(asked_fuzzers); do
        log="$OUT/fuzz-$(suite "$f").log"
        [ ! -e "$log.failed" ] || { grep -v '^note' "$log" | tail -5; bad "fuzzing, $f"; }
        ! warned "$log" || bad "warnings in $f"
    done
    echo "$(asked_fuzzers | wc -l) fuzzers"
}

PARTS=("$@")
[ $# -gt 0 ] || PARTS=(hygiene ledger dist examples program truth elf bounds aarch64 pe coverage bench fuzz graphics oracle)
for p in "${PARTS[@]}"; do
    declare -F "part_$p" > /dev/null || { echo "gates.sh: there is no part '$p'" >&2; exit 2; }
done
FAILED=0
SKIPPED=()
if ! cyrius deps --verify > "$OUT/lock.log" 2>&1; then
    grep -iE 'mismatch|error|missing|differ' "$OUT/lock.log" | head -5
    echo "=== lock: FAILED"
    echo "    lib/ is not what cyrius.lock says. \`cyrius deps --locked\` fills it again."
    exit 1
fi
echo "=== lock: ok"
# One after the other: a part shares its room among its own steps, and they share lib/ and build/. Only the oracle, which
# needs neither, begins at once and runs beside them.
ORACLE=
[[ " ${PARTS[*]} " != *" oracle "* ]] || { (part_oracle) > "$OUT/oracle.out" 2>&1 & ORACLE=$!; }
begin() { if [ "$1" = oracle ]; then wait "$ORACLE"; else ("part_$1") > "$OUT/$1.out" 2>&1; fi; }
for p in "${PARTS[@]}"; do
    SECONDS=0
    if ! begin "$p"; then echo "=== $p: FAILED (${SECONDS} s)"; FAILED=1
    elif grep -q '^SKIPPED' "$OUT/$p.out"; then echo "=== $p: skipped"; SKIPPED+=("$p")
    else echo "=== $p: ok (${SECONDS} s)"; fi
    sed 's/^/    /' "$OUT/$p.out"
done
RAN=" ${PARTS[*]} "
for t in bounds aarch64 pe; do
    [[ $RAN == *" elf "* && $RAN == *" $t "* ]] || continue
    ! grep -q 'SKIPPED\|FAILED' "$OUT/$t.out" "$OUT/elf.out" || continue
    if diff <(told elf "$t") "$OUT/$t.told" > "$OUT/$t.diff"; then
        echo "=== same on $t: ok, $(wc -l < "$OUT/$t.told") lines"
    else
        echo "=== same on $t: FAILED"
        sed 's/^/    /' "$OUT/$t.diff" | head -6
        FAILED=1
    fi
done
[ $FAILED -eq 0 ] || exit 1
[ $# -gt 0 ] || PARTS=("every gate")
echo "passed: ${PARTS[*]}$([ ${#SKIPPED[@]} -eq 0 ] || echo ", without what was skipped: ${SKIPPED[*]}")"

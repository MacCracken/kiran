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
#   truth     the port's own answers against the oracle, once tests/answers.cyr is there (phase 1.2)
#   elf, bounds, aarch64, pe    every suite on x86_64, with checked bounds, on aarch64 (qemu) and on Windows (wine)
#   fuzz      every tests/*.fcyr, twice, with memory poisoned in two ways: a write past a block is seen, and a read as well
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
room() { while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done; } # until one more may start

part_hygiene() {
    local f
    for f in $(find src programs tests docs/examples scripts/probes -name '*.*cyr' 2> /dev/null | sort); do
        cyrius fmt --check "$f" > /dev/null 2>&1 || bad "format of $f"
        ! cyrius lint "$f" 2>&1 | grep 'warn line' || bad "lint of $f"
        ! cyrius doc --check "$f" 2>&1 | grep 'undocumented:' || bad "a function without a comment in $f"
    done
    cyrius build src/main.cyr "$OUT/kiran" > "$OUT/build.log" 2>&1 || { tail -5 "$OUT/build.log"; bad "the program does not build"; }
    ! grep 'warning:' "$OUT/build.log" || bad "warnings in the program"
    "$OUT/kiran" > "$OUT/kiran.log" 2>&1 || bad "the program does not run"
    cyrius vet src/main.cyr > "$OUT/vet.log" 2>&1 || { tail -5 "$OUT/vet.log"; bad "cyrius vet"; }
    python3 scripts/doc_links.py || bad "links"
}
part_ledger() { python3 scripts/ledger.py --check || bad "the ledger"; }
part_oracle() {
    if ! have g++ || ! echo '#include <mpfr.h>' | g++ -E -x c++ - > /dev/null 2>&1; then lacks "no g++ with MPFR"; return; fi
    python3 scripts/oracle/exact_check.py || bad "exact arithmetic"
    python3 scripts/oracle/cross.py || bad "the two methods differ"
    python3 scripts/oracle/faults.py > "$OUT/oracle-faults.log" 2>&1 || { grep -v '^caught' "$OUT/oracle-faults.log"; bad "a fault in the oracle gets past it"; }
    tail -1 "$OUT/oracle-faults.log"
    python3 scripts/oracle/sweep.py --self-test || bad "the judge"
}
part_truth() {
    if [ ! -f tests/answers.cyr ]; then echo "SKIPPED: no tests/answers.cyr yet (phase 1.2)"; return; fi
    cyrius build tests/answers.cyr "$OUT/answers" > "$OUT/answers.log" 2>&1 || { tail -5 "$OUT/answers.log"; bad "the answers do not build"; }
    ! grep 'warning:' "$OUT/answers.log" || bad "warnings in the answers"
    python3 scripts/oracle/sweep.py "$OUT/answers" > "$OUT/truth.log" 2>&1 || { grep -A2 -E '[1-9][0-9]* wrong  ' "$OUT/truth.log" | head -12; bad "an answer past 1 ulp, or another decision"; }
    tail -1 "$OUT/truth.log"
}

suites() { # suites <name> [flags...]: every suite, each with a log of its own
    local name=$1 dir="$OUT/$1" f s
    shift
    mkdir -p "$dir"
    rm -f "$dir"/*.log "$dir"/*.failed               # a suite that is gone must not be counted
    for f in tests/*.tcyr; do
        s=$(basename "$f" .tcyr)
        room
        { cyrius test "$@" "$f" > "$dir/$s.log" 2>&1 || touch "$dir/$s.failed"; } &
    done
    wait
    for f in tests/*.tcyr; do
        s=$(basename "$f" .tcyr)
        [ ! -e "$dir/$s.failed" ] || { grep -E 'FAIL|error' "$dir/$s.log" | head -10; bad "$s on $name"; }
        grep -qE '^[1-9][0-9]* passed, 0 failed \(' <(tr -d '\r' < "$dir/$s.log") || bad "$s didn't run on $name"
        ! grep 'warning:' "$dir/$s.log" || bad "warnings in $s on $name"
    done
    # What the suites say themselves begins with the first group's name; before it stands what cyrius says.
    for f in "$dir"/*.log; do echo "$(basename "$f" .log)"; tr -d '\r' < "$f" | sed -n '/^=== /,$p'; done > "$OUT/$name.told"
    awk '/^[0-9]+ passed, [0-9]+ failed \(/ { s += $1; n++ } END { print n " suites, " s " checks" }' "$OUT/$name.told"
}
part_elf() { suites elf; }
part_bounds() { suites bounds --bounds; }
part_aarch64() { if have qemu-aarch64; then suites aarch64 --aarch64; else lacks "no qemu-aarch64"; fi; }
part_pe() {
    if ! have wine; then lacks "no wine"; return; fi
    # A Wine of its own, so that nobody's settings count, with a server that stays until the part ends. Or the one that
    # WINEPREFIX names, which is then left alone.
    if [ -z "${WINEPREFIX:-}" ]; then
        export WINEPREFIX="$PWD/$OUT/wine"
        [ -f "$WINEPREFIX/system.reg" ] || { mkdir -p "$WINEPREFIX" && wineboot -i > /dev/null 2>&1; }
        wineserver -w
        wineserver -p
        trap 'wineserver -k' EXIT
    fi
    suites pe --win
}
part_fuzz() {
    local f log
    ls tests/*.fcyr > /dev/null 2>&1 || { echo "SKIPPED: no fuzzers yet (phase 2.3)"; return; }
    for f in tests/*.fcyr; do
        log="$OUT/fuzz-$(basename "$f" .fcyr).log"
        # Without one of the two nobody looks at the last block, and a write past its end gets through.
        grep -qE '^[^#]*(assert_summary|poison_sweep)\(\)' "$f" || bad "$f ends without assert_summary() or poison_sweep()"
        cyrius fuzz --poison=ab "$f" > "$log" 2>&1 || { tail -5 "$log"; bad "fuzzing, $f"; }
        ! grep 'warning:' "$log" || bad "warnings in $f"
    done
    echo "$(ls tests/*.fcyr | wc -l) fuzzers"
}

PARTS=("$@")
[ $# -gt 0 ] || PARTS=(hygiene ledger oracle truth elf bounds aarch64 pe fuzz)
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
# One after the other: a part shares its room among its own steps, and they share lib/ and build/.
for p in "${PARTS[@]}"; do
    SECONDS=0
    if ! ("part_$p") > "$OUT/$p.out" 2>&1; then echo "=== $p: FAILED (${SECONDS} s)"; FAILED=1
    elif grep -q '^SKIPPED' "$OUT/$p.out"; then echo "=== $p: skipped"; SKIPPED+=("$p")
    else echo "=== $p: ok (${SECONDS} s)"; fi
    sed 's/^/    /' "$OUT/$p.out"
done
RAN=" ${PARTS[*]} "
for t in bounds aarch64 pe; do
    [[ $RAN == *" elf "* && $RAN == *" $t "* ]] || continue
    ! grep -q 'SKIPPED\|FAILED' "$OUT/$t.out" "$OUT/elf.out" || continue
    if diff "$OUT/elf.told" "$OUT/$t.told" > "$OUT/$t.diff"; then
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

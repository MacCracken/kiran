#!/usr/bin/env python3
"""Plants one fault at a time in a copy of the project, and sees whether scripts/gates.sh objects, by the part that is there for it.

    scripts/gates_faults.py              every fault
    scripts/gates_faults.py ledger elf    those that need these parts and no others

The project itself is only read. The copies are in build/gate-faults, which this deletes. Each part first has to pass with nothing
planted: one that always fails would refuse every fault. In the copies the oracle works through fewer cases, and wine keeps the
folder that gates.sh made for it. JOBS copies at a time, 4 otherwise."""
import concurrent.futures, os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COPIES = os.path.join(ROOT, "build", "gate-faults")
NOTHING = "nothing"
MAIN = "    test_ganita();\n"
CHECK = '    assert_eq(bits(root), 0x3FF6A09E667F3BCD, "and so is the square root of 2");\n'
ONE = "# One.\n#must_use\nfn one(): i64 { return 1; }\n\n"          # whoever calls it without using it gets a warning
PLAN = "docs/development/kiran-port-plan.md"

# A program that reads the calls of sweep.py and answers one of them, wrongly, or none.
ANSWERS = '''# answers.cyr — answers `aabb.center` with %s, and nothing else.

# Reads the calls and prints an answer for each line.
fn main(): i64 {
    alloc_init();
    var text = alloc(8000000);
    var n = 0;
    while (1) {
        var r = sys_read(0, text + n, 65536);
        if (r <= 0) { break; }
        n = n + r;
    }
    var start = 1;
    for (var i = 0; i < n; i = i + 1) {
        if (start == 1) {
            if (%s && load8(text + i) == 97 && load8(text + i + 5) == 99) { println("f:0 f:0 f:0"); } else { println("-"); }
        }
        start = 0;
        if (load8(text + i) == 10) { start = 1; }
    }
    return 0;
}

var r = main();
sys_exit_group(r);
'''
FUZZER = '''# reach.fcyr — goes to a block's end, or past it.

# The harness.
fn main(): i64 {
    alloc_init();
    var p = alloc(16);
    %s
    return %s;
}

var r = main();
sys_exit_group(r);
'''
SILENT = '''# silent.tcyr — a suite that ends before it says how it went.

# The harness.
fn main(): i64 {
    alloc_init();
    if (load8("a") == 97) { return 0; }
    return assert_summary();
}

var r = main();
sys_exit_group(r);
'''
MARKED = '''# marked.tcyr — ports a test in a function that nothing calls.

# rust src/world.rs: clock_tick
fn test_clock() {
    assert_eq(1, 1, "one is one");
    return 0;
}

# The harness.
fn main(): i64 {
    alloc_init();
    assert_eq(1, 1, "one is one");
    return assert_summary();
}

var r = main();
sys_exit_group(r);
'''


def on(macro, code):
    """The code in the scaffold's suite, for one target only."""
    return ("tests/scaffold.tcyr", CHECK, CHECK + f"#ifdef {macro}\n{code}#endif\n")


# (part, what is planted, [(file, old text or None for a new file, new text)], what the gate has to say)
FAULTS = [
    *((p, NOTHING, [], None) for p in ("hygiene", "ledger", "dist", "oracle", "elf", "bounds", "aarch64", "pe", "coverage", "bench", "fuzz")),
    ("hygiene", "an edited file in lib/", [("lib/hisab.cyr", "\n", "\n# edited\n")], "=== lock: FAILED"),
    ("hygiene", "a badly formatted line", [("src/main.cyr", "    alloc_init();", "      alloc_init();")], "format of src/main.cyr"),
    ("hygiene", "a line that is too long", [("src/main.cyr", "# Prints that line;", "#" + " long" * 25 + "\n# Prints that line;")], "lint of src/main.cyr"),
    ("hygiene", "a function without a comment", [("src/main.cyr", "var r = main();", "fn idle() { return 0; }\n\nvar r = main();")], "without a comment"),
    ("hygiene", "a warning in the program", [("src/main.cyr", "# Prints that line;", ONE + "# Prints that line;"), ("src/main.cyr", "    return 0;", "    one();\n    return 0;")], "warnings in the program"),
    ("hygiene", "a program that ends with an error", [("src/main.cyr", "    return 0;", "    return 3;")], "does not run"),
    ("hygiene", "a link to a file that is not there", [("CONTRIBUTING.md", "## Setup", "[here](docs/nowhere.md)\n\n## Setup")], "there is no docs/nowhere.md"),
    ("hygiene", "a link to a heading that is not there", [("CONTRIBUTING.md", "## Setup", "[here](README.md#nowhere)\n\n## Setup")], "has no heading #nowhere"),
    ("hygiene", "a module that tests do not get", [("cyrius.cyml", '[test]\nmodules = [\n    "src/text.cyr",\n', "[test]\nmodules = [\n")], "name other modules"),
    ("hygiene", "a module that is in no bundle", [("src/lost.cyr", None, "# lost.cyr — nothing yet.\n")], "is not in [lib]"),
    ("dist", "a bundle that is not current", [("src/error.cyr", "# What stands in front", "# That which stands in front")], "dist/ is not current"),
    ("dist", "a bundle that says something else", [(f, '" does not exist"', '" is not there"') for f in ("src/error.cyr", "dist/kiran.cyr")], "goes wrong"),
    ("dist", "a mistake that only logging compiles", [(f, "return sakshi_debug(t.at, t.len);", "return sakshi_debag(t.at, t.len);") for f in ("src/log.cyr", "dist/kiran.cyr")], "-D KIRAN_LOGGING"),
    ("ledger", "a comment that names no function", [("src/error.cyr", "KiranError, Result", "KiranError, Results")], "has no such item"),
    ("ledger", "a comment that names no test", [("tests/scaffold.tcyr", "# The harness.", "# rust src/world.rs: clock_tock\n# The harness.")], "has no such test"),
    ("ledger", "a test that never runs", [("tests/marked.tcyr", None, MARKED)], "never runs"),
    ("ledger", "a phase that is ticked and not ported", [(PLAN, "- [ ] **2.4 ", "- [x] **2.4 ")], "2.4 is done, and test src/world.rs: clock_tick is not ported"),
    ("ledger", "a ledger that is not current", [("docs/development/ledger.md", "| 2.4 |", "| 2.5 |")], "is not current"),
    ("ledger", "a test that is no longer asked for", [("scripts/ledger.py", '"smooth_reexport")', '"smooth_export")')], "1.1.0 has nothing like it"),
    ("oracle", "a wrong digit of pi", [("scripts/oracle/exact.py", "_atan_inverse(239, p + 8)", "_atan_inverse(238, p + 8)")], "exact arithmetic"),
    ("oracle", "a mistake in a reference", [("scripts/oracle/refs.py", "r = far / (near - far)", "r = near / (near - far)")], "the two methods differ"),
    ("oracle", "a comparison that sees nothing", [("scripts/oracle/cross.py", "    sys.exit(wrong > 0)", "    sys.exit(0)")], "a fault in the oracle gets past it"),
    ("oracle", "a judge that lets all pass", [("scripts/oracle/sweep.py", "if form.within(got, x):", "if True:")], "the judge"),
    ("truth", "an answer that is wrong", [("tests/answers.cyr", None, ANSWERS % ("zeros", "1 == 1"))], "past 1 ulp"),
    ("truth", "a program that answers nothing", [("tests/answers.cyr", None, ANSWERS % ("nothing", "1 == 0"))], "past 1 ulp"),
    ("elf", "a check that fails", [("tests/scaffold.tcyr", "0x3F7B993FE00D5376, \"e^", "0x3F7B993FE00D5377, \"e^")], "scaffold on elf"),
    ("elf", "a check that fails in a folder below", [("tests/logging/events.tcyr", "using 0 dt=NaN", "using 0 dt=nan")], "logging-events on elf"),
    ("elf", "a suite that ends early", [("tests/silent.tcyr", None, SILENT)], "silent"),
    ("elf", "a warning in a suite", [("tests/scaffold.tcyr", "# The harness.", ONE + "# The harness."), ("tests/scaffold.tcyr", MAIN, MAIN + "    one();\n")], "warnings in scaffold on elf"),
    ("bounds", "a subscript past the end", [("tests/scaffold.tcyr", CHECK, CHECK + "    var few: i64[2];\n    var k = 2 + load8(\"\");\n    few[k] = 0;\n")], "scaffold on bounds"),
    ("aarch64", "a check that fails on aarch64 alone", [on("CYRIUS_ARCH_AARCH64", '    assert_eq(1, 2, "only here");\n')], "scaffold on aarch64"),
    ("pe", "a check that fails on Windows alone", [on("CYRIUS_TARGET_WIN", '    assert_eq(1, 2, "only here");\n')], "scaffold on pe"),
    ("elf aarch64", "another line on aarch64, without a failure", [on("CYRIUS_ARCH_AARCH64", '    println("=== other ===");\n')], "=== same on aarch64: FAILED"),
    ("elf pe", "another line on Windows, without a failure", [on("CYRIUS_TARGET_WIN", '    println("=== other ===");\n')], "=== same on pe: FAILED"),
    ("coverage", "functions that no suite enters", [("src/error.cyr", "# What stands in front", "".join(f"# Idle.\n#must_use\nfn kiran_idle_{k}(): i64 {{ return {k}; }}\n\n" for k in range(3)) + "# What stands in front")], "less than 80 %"),
    ("bench", "a benchmark that ends with an error", [("tests/foundation.bcyr", "    return 0;\n}\n\nvar exit_code", "    return 3;\n}\n\nvar exit_code")], "benchmark tests/foundation.bcyr"),
    ("fuzz", "nothing, in a harness that stays inside", [("tests/reach.fcyr", None, FUZZER % ("store64(p + 8, 1);\n    assert_eq(load64(p + 8), 1, \"inside\");", "assert_summary()"))], None),
    ("fuzz", "a write past the end", [("tests/reach.fcyr", None, FUZZER % ("store64(p + 16, 1);\n    assert_eq(1, 1, \"one\");", "assert_summary()"))], "fuzzing"),
    ("fuzz", "a read past the end", [("tests/reach.fcyr", None, FUZZER % ("fmt_int(load64(p + 16));\n    println(\"\");\n    assert_eq(1, 1, \"one\");", "assert_summary()"))], "fuzzing"),
    ("fuzz", "a harness that does not look at its last block", [("tests/reach.fcyr", None, FUZZER % ("store64(p + 16, 1);", "0"))], "ends without assert_summary()"),
]
# In a copy: fewer cases, and the oracle's second program as it is built.
QUICK = [("tests/text.fcyr", "ROUNDS = 20000", "ROUNDS = 200"), ("tests/memory.fcyr", "ROUNDS = 3000", "ROUNDS = 30"),
         ("scripts/gates.sh", "python3 scripts/oracle/cross.py ||", "python3 scripts/oracle/cross.py 3 ||"),
         ("scripts/gates.sh", "sweep.py \"$OUT/answers\" >", "sweep.py \"$OUT/answers\" 5 >")]


def edit(where, file, old, new):
    path = os.path.join(where, file)
    if old is None:
        with open(path, "w") as f:
            f.write(new)
        return
    with open(path) as f:
        text = f.read()
    if old not in text:
        raise SystemExit(f"gates_faults.py: {file} has no {old[:60]!r}")
    with open(path, "w") as f:
        f.write(text.replace(old, new, 1))


def plant(job):
    k, (parts, what, edits, says) = job
    where = os.path.join(COPIES, str(k))
    shutil.copytree(ROOT, where, ignore=lambda d, names: [n for n in names if n in (".git", "build", "__pycache__") or os.path.join(d, n) == os.path.join(ROOT, "rust-old")])
    os.symlink(os.path.join(ROOT, "rust-old"), os.path.join(where, "rust-old"))
    os.makedirs(os.path.join(where, "build"))
    second = os.path.join(ROOT, "build", "second")
    if os.path.exists(second):
        shutil.copy2(second, os.path.join(where, "build", "second"))
    for e in edits + QUICK:
        edit(where, *e)
    env = dict(os.environ, JOBS="2")
    if os.path.isfile(os.path.join(ROOT, "build", "gates", "wine", "system.reg")):
        env["WINEPREFIX"] = os.path.join(ROOT, "build", "gates", "wine")
    r = subprocess.run(["bash", "scripts/gates.sh", *parts.split()], cwd=where, env=env, capture_output=True, text=True)
    out = r.stdout + r.stderr
    shutil.rmtree(where)
    if "SKIPPED" in out:
        return parts, what, True, "not looked at: " + next(x for x in out.splitlines() if "SKIPPED" in x).strip()
    if says is None:
        return parts, what, r.returncode == 0, "passes" if r.returncode == 0 else "REFUSED, though nothing is wrong:\n" + out[-900:]
    good = r.returncode != 0 and says in out
    return parts, what, good, "refused" if good else ("GOT PAST THE GATE" if r.returncode == 0 else f"refused, but not by {says!r}:\n{out[-900:]}")


def main():
    asked = sys.argv[1:]
    jobs = [(k, f) for k, f in enumerate(FAULTS) if not asked or set(f[0].split()) <= set(asked)]
    if not jobs:
        sys.exit(__doc__)
    shutil.rmtree(COPIES, ignore_errors=True)
    missed = 0
    with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("JOBS", 4))) as pool:
        for parts, what, good, how in pool.map(plant, jobs):
            missed += not good
            print(f"{parts:12}{what}: {how}", flush=True)
    shutil.rmtree(COPIES, ignore_errors=True)
    planted = sum(f[3] is not None for _, f in jobs)
    print(f"{planted} faults planted, {missed} wrong")
    sys.exit(missed > 0)


if __name__ == "__main__":
    main()

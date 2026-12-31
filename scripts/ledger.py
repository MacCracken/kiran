#!/usr/bin/env python3
"""The ledger of the port: every test, public item, bench, example and fuzz target of kiran 1.1.0, with the phase that ports it and
where that was done.

    scripts/ledger.py                 writes docs/development/ledger.md
    scripts/ledger.py --check         the gate: the ledger is current, and nothing is missing that is due
    scripts/ledger.py --open 2.1      what a phase still has to port

It reads rust-old/ as text. A comment in the Cyrius source says what a function ports, by the names that --open prints:

    # rust src/world.rs: allocator_double_despawn, world_is_alive      in tests/*.tcyr, for tests and `doc <line>`
    # rust src/world.rs: World::spawn, World::despawn                  in src/*.cyr, for public items
    # rust benches/engine.rs: world/spawn_entity                       in tests/*.bcyr
    # rust fuzz/fuzz_targets/fuzz_input.rs: fuzz_input                 in tests/*.fcyr

An example's counterpart is docs/examples/<its name>.cyr. A phase is due once the plan ticks it. Errors are: something due that is not
ported and not in DROPPED, a comment that names nothing of 1.1.0, one over a test that never runs, an entry of DROPPED or a rule of
PHASES that matches nothing, and a ledger that is not current. A type stands for its fields or variants, `T::json` for reading and
writing it as JSON, and `T::display` for its text. The re-exports of other crates are not carried (the plan, D7).
"""
import collections, glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LEDGER, PLAN = "docs/development/ledger.md", "docs/development/kiran-port-plan.md"
D7 = "It tests a re-export of another library (D7). That library's own suite has it"
DROPPED = {("src/nav.rs", n): D7 for n in ("nav_grid_reexport", "nav_mesh_reexport", "steer_reexport", "smooth_reexport")} | {
    ("src/ai.rs", "inference_request_reexport"): D7, ("src/fluids.rs", "fluid_material_presets"): D7,
    ("tests/integration.rs", "soorat_re_exports_complete"): D7, ("tests/integration.rs", "draw_params_re_exported"): D7} | {
    ("src/acoustics.rs", n): D7 for n in ("coupled_rooms_decay", "ir_generation_basic", "bformat_encoding", "speed_of_sound_standard",
                                          "sabine_rt60_positive", "diffraction_loss_negative", "material_presets")} | {
    ("src/script.rs", "exec_works_on_a_runtime_thread"): "It guards against tokio's refusal to start a runtime inside another. Cyrius has none",
} | {
    ("src/pool.rs", n): "The stdlib's arena does this, and games call it (the maintainer, 2026-12-29); `tests/frame_memory.tcyr` holds it to 1.1.0's tests"
    for n in ("FrameArena", "FrameArena::new", "FrameArena::alloc_slice", "FrameArena::reset", "FrameArena::used", "FrameArena::capacity",
              "FrameArena::remaining")} | {
    ("src/pool.rs", "arena_aligns_addresses"): "It asks for addresses that 64 divides. The stdlib's arena gives multiples of 8, which is enough for whatever kiran keeps in it",
    ("src/scene.rs", "Position"): "A `KiranTransform` says where an entity is, seen from the one that it hangs on; there is no second kind (the maintainer, 2026-12-29)",
} | {
    ("src/scene.rs", n + "::json"): "Nothing in 1.1.0 makes JSON of it: these derives serve TOML, which `kiran_scene_load` and `kiran_scene_write` read and write, as they do CYML (ADR 010, ADR 011)"
    for n in ("SceneDefinition", "EntityDef", "PhysicsDef", "ColliderDef", "SoundDef", "PrefabDef")
}

# (file, what the name begins with or matches, phase): the first rule that fits. What needs an optional feature goes to that
# feature's phase whatever the file.
FEATURES = {"physics-3d": "6.2", "physics": "6.1", "audio": "7.1", "rendering": "8.1", "scripting": "9.2"}
PHASES = [
    ("src/world.rs", r"KiranError|Result", "1.1"),
    ("src/world.rs", r"clock_|GameClock", "2.4"),
    ("src/world.rs", r"scheduler_|system_|fn_system|ordering_|System|Scheduler|FnSystem", "2.3"),
    ("src/world.rs", r"commands_|bundle_|event_bus_|resource|world_resources|world_missing_resource|Command|insert_bundle|Bundle|EventBus|World::\w*resource", "2.2"),
    ("src/world.rs", r"", "2.1"),
    ("src/archetype.rs", r"", "2.3"), ("src/state.rs", r"", "2.3"),
    ("src/pool.rs", r"", "3.1"), ("src/job.rs", r"", "3.2"),
    ("src/scene.rs", r"set_parent|remove_parent|multiple_children|transform|global_transform|propagate_|despawn_recursive|Transform|GlobalTransform|Parent|Children", "4.1"),
    ("src/scene.rs", r"save_|scene_roundtrip|serialization_", "4.3"),
    ("src/scene.rs", r"", "4.2"),
    ("src/reload.rs", r"", "4.3"),
    ("src/asset.rs", r"validate_asset_path|paths_outside|links_out|read_limit", "4.2"),
    ("src/input.rs", r"", "5.1"), ("src/render.rs", r"", "5.2"), ("src/animation.rs", r"", "5.3"), ("src/gizmos.rs", r"", "5.3"),
    ("src/profiler.rs", r"", "5.4"), ("src/asset.rs", r"", "5.4"),
    ("tests/cli.rs", r"", "5.5"), ("tests/integration.rs", r"", "5.5"),
    ("src/physics.rs", r"", "6.1"), ("src/fluids.rs", r"", "6.3"), ("src/nav.rs", r"", "6.4"),
    ("src/audio.rs", r"", "7.1"), ("src/acoustics.rs", r"", "7.2"), ("src/voice.rs", r"", "7.3"), ("src/media.rs", r"", "7.4"),
    ("src/gpu.rs", r"exposure|Texture|ColorGrading|FrameHistogram", "8.2"), ("src/gpu.rs", r"", "8.1"),
    ("src/net.rs", r"", "9.1"), ("src/script.rs", r"", "9.2"), ("src/ai.rs", r"", "9.3"),
    ("src/dynamics.rs", r"", "10.1"), ("src/personality.rs", r"", "10.2"), ("src/biology.rs", r"", "10.3"), ("src/chemistry.rs", r"", "10.3"),
    ("src/astronomy.rs", r"", "10.4"), ("src/lore.rs", r"", "10.4"),
    ("fuzz/fuzz_targets/fuzz_world.rs", r"", "2.3"), ("fuzz/fuzz_targets/fuzz_asset_path.rs", r"", "4.2"),
    ("fuzz/fuzz_targets/fuzz_scene_load.rs", r"", "4.3"), ("fuzz/fuzz_targets/fuzz_input.rs", r"", "5.1"),
    ("benches/", r"", "11.1"), ("examples/", r"", "11.1"),
]
KINDS = {"test": ".tcyr", "item": ".cyr", "bench": ".bcyr", "fuzz": ".fcyr", "example": "example"}
TITLES = {"test": "Tests", "item": "Public items", "bench": "Benches", "example": "Examples", "fuzz": "Fuzz targets"}
MARK = re.compile(r"^\s*# rust (\S+): (.+)$")
Item = collections.namedtuple("Item", "kind file name phase")


# ── what 1.1.0 has ───────────────────────────────────────────────────────────────────────────────────────────────────

def features(above):
    """The optional features that attributes ask for."""
    return [f for c in re.findall(r"cfg\((.*)\)\]", above) if not c.startswith("not") for f in re.findall(r'feature = "([^"]+)"', c)]


def phase(file, name, above, used):
    asked = features(above)
    for f, p in FEATURES.items():
        if f in asked:
            return p
    for i, (where, what, p) in enumerate(PHASES):
        if (file.startswith(where) if where.endswith("/") else file == where) and re.match(what, name):
            used.add(i)
            return p
    raise SystemExit(f"ledger.py: no rule of PHASES fits {file}: {name}")


def rust(file):
    with open(os.path.join(ROOT, "rust-old", file)) as f:
        return f.read()


def split(text):
    """The library part of a file, and its tests."""
    m = re.search(r"(?m)^#\[cfg\(test\)\]", text)
    return (text[:m.start()], text[m.start():]) if m else (text, "")


def public(library):
    """(name, the attributes above it) of every public item, in order. A method is Type::method."""
    out, inside, trait, above = [], None, None, ""
    for line in library.splitlines():
        code = line.strip()
        if code.startswith("#["):
            above += code + "\n"
            continue
        if code.startswith("//") or not code:
            continue
        if re.match(r"^\s+", line) is None and (m := re.match(r"(?:unsafe )?impl(?:<.*?>)?\s+(?:(.+?) for )?(\w+)", code)):
            of = (m[1] or "").split("::")[-1]
            inside = None if m[1] else m[2]
            if of in ("Default", "Display"):
                out.append((f"{m[2]}::{of.lower()}", above))
        elif m := re.match(r"pub (?:const |async |unsafe )*fn (\w+)", code):
            out.append((f"{inside}::{m[1]}" if inside and line[0] == " " else m[1], above))
        elif m := re.match(r"pub (struct|enum|trait|type|const) (\w+)", code):
            out.append((f"{inside}::{m[2]}" if inside and line[0] == " " else m[2], above))
            trait = m[2] if m[1] == "trait" else trait
            derived = " ".join(re.findall(r"derive\((.*)\)", above))
            out += [(f"{m[2]}::default", above)] * ("Default" in derived) + [(f"{m[2]}::json", above)] * ("Serialize" in derived)
        elif trait and line[0] == " " and (m := re.match(r"fn (\w+)", code)):
            out.append((f"{trait}::{m[1]}", above))
        if line.startswith("}"):
            inside = trait = None
        above = ""
    return list(dict.fromkeys(out))


def documented(text):
    """(line, the name of what comes after it) of every example in the documentation that runs."""
    lines, out, open_ = text.splitlines(), [], False
    for n, line in enumerate(lines, 1):
        if not (m := re.match(r"\s*//[/!] ?```(\S*)", line)):
            continue
        if not open_ and not re.search(r"ignore|text|sh|toml", m[1]):
            name = "" if "//!" in line else next((x[1] for l in lines[n:] if (x := re.match(r"\s*(?:pub )?(?:struct|enum|trait|fn|impl(?:<.*?>)?(?: Default for)?) (\w+)", l))), "")
            out.append((n, name))
        open_ = not open_
    return out


def everything():
    """All items of 1.1.0, and the rules that were used."""
    out, used = [], set()
    files = lambda pattern: sorted(os.path.relpath(p, os.path.join(ROOT, "rust-old")) for p in glob.glob(os.path.join(ROOT, "rust-old", pattern)))
    for file in files("src/*.rs") + files("tests/*.rs"):
        text = rust(file)
        library, tests = split(text)
        if file.startswith("tests/"):
            library, tests = "", text
        out += [Item("item", file, n, phase(file, n, a, used)) for n, a in public(library)]
        for above, name in re.findall(r"((?:^[ \t]*#\[[^\n]*\]\n)*)^[ \t]*(?:pub )?(?:async )?fn (\w+)", tests, re.M):
            if re.search(r"#\[(?:tokio::)?test", above):
                out.append(Item("test", file, name, phase(file, name, above, used)))
        out += [Item("test", file, f"doc {n}", phase(file, name, "", used)) for n, name in documented(library)]
    for file in files("benches/*.rs"):
        group = ""
        for m in re.finditer(r'benchmark_group\(\s*"([^"]+)"|bench_function\(\s*(?:BenchmarkId::new\(\s*)?"([^"]+)"', rust(file)):
            group = m[1] or group
            if m[2]:
                out.append(Item("bench", file, f"{group}/{m[2]}", phase(file, m[2], "", used)))
    for kind, pattern in (("fuzz", "fuzz/fuzz_targets/*.rs"), ("example", "examples/*.rs")):
        out += [Item(kind, f, os.path.basename(f)[:-3], phase(f, "", "", used)) for f in files(pattern)]
    unused = [PHASES[i] for i in range(len(PHASES)) if i not in used]
    twice = [k for k, n in collections.Counter((i.kind, i.file, i.name) for i in out).items() if n > 1]
    if unused or twice:
        raise SystemExit(f"ledger.py: rules that fit nothing: {unused}; names that are there twice: {twice}")
    return out


# ── what the port has ────────────────────────────────────────────────────────────────────────────────────────────────

def never_run(text):
    """The lines of a program that stand over, or in, a function that it never reaches."""
    owner, calls, fn, waiting = [""], collections.defaultdict(set), "", 0
    for line in text.split("\n"):
        starts = re.match(r"fn (\w+)\(", line)
        if starts:
            fn = starts[1]
            owner[len(owner) - waiting:] = [fn] * waiting
        owner.append(fn)
        code = re.sub(r'"(?:[^"\\]|\\.)*"', "", line[starts.end():] if starts else line).split("#")[0]
        calls[fn] |= {a or b for a, b in re.findall(r"\b(\w+)\s*\(|&(\w+)", code)}
        waiting = waiting + 1 if not fn and line.startswith("#") else 0
        if fn and (line == "}" or starts and line.endswith("}")):
            fn = ""
    reached, todo = {""}, list(calls[""])
    while todo:
        name = todo.pop()
        if name in calls and name not in reached:
            reached.add(name)
            todo += calls[name]
    return {n for n, o in enumerate(owner) if o not in reached}


def lines_of(path):
    """[(where, line)] of a file, with those of the files from tests/ that a suite includes in their place."""
    out, where = [], os.path.relpath(path, ROOT)
    with open(path) as f:
        for n, line in enumerate(f.read().split("\n"), 1):
            if where.endswith("tcyr") and (m := re.match(r'include "(tests/\S+)"', line)):
                out += lines_of(os.path.join(ROOT, m[1]))
            else:
                out.append((f"{where}:{n}", line))
    return out


def ported():
    """{(kind, file, name): where}, and what is wrong with the comments that say so."""
    out, wrong = {}, []
    for path in sorted(p for d in ("src", "tests", "programs") for p in glob.glob(os.path.join(ROOT, d, "**", "*.*cyr"), recursive=True)):
        where = os.path.relpath(path, ROOT)
        kind = next(k for k, end in KINDS.items() if where.endswith(end))
        if kind == "item" and where.startswith("tests"):
            continue                                 # counts where it is included
        lines = lines_of(path)
        idle = never_run("\n".join(line for _, line in lines)) if kind != "item" else ()
        for n, (at, line) in enumerate(lines, 1):
            if m := MARK.match(line):
                for name in m[2].split(", "):
                    key = (kind, m[1], name.strip())
                    # Of several places the first counts, but for one that a game sees.
                    if key not in out or kind == "item" and not called(out[key]).lower().startswith("kiran") and called(at).lower().startswith("kiran"):
                        out[key] = at
                if n in idle:
                    wrong.append(f"{at} stands over a function that never runs")
    for path in glob.glob(os.path.join(ROOT, "docs", "examples", "*.cyr")):
        name = os.path.basename(path)[:-4]
        if os.path.exists(os.path.join(ROOT, "rust-old", "examples", name + ".rs")):
            out["example", f"examples/{name}.rs", name] = os.path.relpath(path, ROOT)
    return out, wrong


def called(where):
    """What stands under a comment of the port: the name of a function, a type or a constant."""
    path, n = where.rsplit(":", 1)
    with open(os.path.join(ROOT, path)) as f:
        for line in f.read().split("\n")[int(n):]:
            if m := re.match(r"\s*(?:enum|struct|trait|const|fn) (\w+)|\s*impl (\w+) for (\w+)", line):
                return m[1] or f"{m[2]} for {m[3]}"
    return ""


def plan():
    """{phase: whether it is done}, in the plan's order."""
    with open(os.path.join(ROOT, PLAN)) as f:
        return {p: x == "x" for x, p in re.findall(r"(?m)^- \[( |x)\] \*\*(\d+\.\d+) ", f.read())}


def main():
    args = sys.argv[1:]
    items, (done, wrong), phases = everything(), ported(), plan()
    known = {(i.kind, i.file, i.name) for i in items}
    wrong += [f"{where} names {f}: {n}, and 1.1.0 has no such {kind}" for (kind, f, n), where in done.items() if (kind, f, n) not in known]
    wrong += [f"DROPPED has {f}: {n}, and 1.1.0 has nothing like it" for f, n in DROPPED if not any((k, f, n) in known for k in KINDS)]
    wrong += [f"{i.file}: {i.name} is ported and in DROPPED" for i in items if (i.file, i.name) in DROPPED and (i.kind, i.file, i.name) in done]
    wrong += [f"PHASES names {p}, which is no phase of the plan" for p in {i.phase for i in items} - set(phases)]
    missing = [i for i in items if (i.kind, i.file, i.name) not in done and (i.file, i.name) not in DROPPED]
    if args[:1] == ["--open"]:
        for i in missing:
            if i.phase == args[1]:
                print(f"{i.kind:8}{i.file}: {i.name}")
        return
    wrong += [f"{i.phase} is done, and {i.kind} {i.file}: {i.name} is not ported" for i in missing if phases.get(i.phase)]

    out = ["# The ledger of the port", "",
           "> Written by `scripts/ledger.py`, which says how it works. The gate checks it with `--check`. Every test, public item, bench, example and fuzz target of 1.1.0",
           "> gets a counterpart, or a reason why not. Each is due when the plan ticks its phase.", ""]
    kinds = list(TITLES)
    count = lambda some: f"{sum((i.kind, i.file, i.name) in done for i in some)} of {len(some)}" if some else ""
    kept = [i for i in items if (i.file, i.name) not in DROPPED]
    out += ["| Phase | " + " | ".join(TITLES[k] for k in kinds) + " |", "|---|" + "---:|" * len(kinds)]
    for p in phases:
        row = [[i for i in kept if i.phase == p and i.kind == k] for k in kinds]
        if any(row):
            out.append(f"| {p}{', done' if phases[p] else ''} | " + " | ".join(map(count, row)) + " |")
    out += ["| **All** | " + " | ".join(count([i for i in kept if i.kind == k]) for k in kinds) + " |", "", "## Not carried", ""]
    reasons = collections.OrderedDict()
    for key, why in DROPPED.items():
        reasons.setdefault(why, []).append(key)
    for why, keys in reasons.items():
        out.append(f"- {why}: " + ", ".join(f"`{f}`: `{n}`" for f, n in keys))
    for k in kinds:
        out += ["", f"## {TITLES[k]}", ""]
        if k == "item":
            out += ["What each is called now, for whoever comes from 1.1.0 ([guide](../guides/from-1.1.0.md)). One without a new name is part of another call.", ""]
        out += ["| File | Name | Now | Phase | Ported by |", "|---|---|---|---|---|"] if k == "item" else ["| File | Name | Phase | Ported by |", "|---|---|---|---|"]
        for i in items:
            if i.kind == k:
                by = "not carried" if (i.file, i.name) in DROPPED else f"`{done[i.kind, i.file, i.name]}`" if (i.kind, i.file, i.name) in done else ""
                name = called(done[i.kind, i.file, i.name]) if k == "item" and by.startswith("`") else ""
                now = "" if k != "item" else f" `{name}` |" if name.lower().startswith("kiran") or name.startswith("renderer_") else " |"
                out.append(f"| `{i.file}` | `{i.name}` |{now} {i.phase} | {by} |")
    text = "\n".join(out) + "\n"
    path = os.path.join(ROOT, LEDGER)
    if args == ["--check"]:
        if not os.path.exists(path) or open(path).read() != text:
            wrong.append(f"{LEDGER} is not current: run scripts/ledger.py")
    elif args:
        sys.exit(__doc__)
    else:
        with open(path, "w") as f:
            f.write(text)
    for w in wrong[:40]:
        print(w)
    print(", ".join(f"{count([i for i in kept if i.kind == k])} {TITLES[k].lower()}" for k in kinds) + f"; {len(DROPPED)} not carried; {len(wrong)} wrong")
    sys.exit(bool(wrong))


if __name__ == "__main__":
    main()

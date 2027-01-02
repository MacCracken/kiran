#!/usr/bin/env python3
"""Which features fit in one Cyrius program: builds an empty program around the bundles of each combination.

    scripts/port-fit.py                       each feature alone, on x86_64
    scripts/port-fit.py --targets             each feature alone, on aarch64 and Windows
    scripts/port-fit.py --sizes               the same on all three, without what the program never calls
    scripts/port-fit.py --pairs               every two features together
    scripts/port-fit.py --names               names that two libraries define
    scripts/port-fit.py --missing             what a feature's bundles call and none of them defines
    scripts/port-fit.py physics,audio ...     combinations

For the port (docs/development/kiran-port-plan.md, section 2.2, probe P1). It reads the bundles from the tags in the
repositories beside this one, changes none of them, and works in a temporary folder.
"""
import concurrent.futures, itertools, os, re, subprocess, sys, tempfile

REPOS = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CYRIUS = "6.7.24"
# The versions of the plan, section 1.3. abaco and sankoch are for audio (dhvani and shravan call them), avatara for world
# (sankhya calls it), and vani comes with the stdlib.
TAGS = dict(x.split() for x in """hisab 3.7.2;soorat 2.6.0;prakash 2.16.0;ranga 2.5.3;dhvani 2.12.11;naad 2.3.9;shravan 2.12.11;goonj 2.4.1
garjan 2.9.3;ghurni 2.8.2;svara 3.15.2;varna 2.7.0;shabdakosh 3.5.0;shabda 3.6.1;prani 2.4.2;impetus 2.1.1;pravash 2.2.0
bijli 2.1.0;dravya 2.2.1;ushma 2.1.1;pavan 2.1.1;hoosh 3.0.7;bhava 3.2.3;bodh 2.1.1;mastishk 2.1.0;jantu 2.2.0
kavach 3.14.11;majra 2.13.5;raasta 2.1.1;sharira 2.2.0;jivanu 2.1.0;rasayan 2.1.0;vanaspati 2.2.1;kimiya 2.1.0
khanij 2.1.0;tanmatra 2.2.0;kana 2.1.1;falak 2.1.1;jyotish 2.1.0;tara 2.2.0;brahmanda 2.1.0;badal 2.3.0
itihas 2.7.2;sankhya 3.5.1;pramana 2.0.3;abaco 2.11.0;sankoch 2.10.2;avatara 2.17.1""".replace("\n", ";").split(";"))
FEATURES = {k: v.split() for k, v in {
    "rendering": "prakash ranga soorat", "audio": "abaco sankoch/sankoch-zlib goonj naad shravan ghurni garjan dhvani/dhvani-core",
    "voice": "goonj naad svara varna shabdakosh shabda prani", "physics": "impetus", "physics-3d": "impetus/impetus-3d",
    "fluids": "pravash", "dynamics": "bijli ushma dravya pavan", "ai": "hoosh/hoosh-client",
    "behavior": "jantu bodh mastishk bhava", "scripting": "kavach/kavach-wasm", "multiplayer": "majra/majra-relay", "navigation": "raasta",
    "biology": "rasayan sharira jivanu vanaspati", "chemistry": "kimiya khanij tanmatra kana",
    "astronomy": "tara falak jyotish brahmanda badal", "world": "itihas varna avatara/avatara-json sankhya pramana"}.items()}
STDLIB = """string fmt alloc io vec str syscalls math ganita freelist result tagged mmap sakshi chrono hashmap thread_local
fnptr bayan args float_text process random heap fs sort sys sync vani""".split()


def show(library, path):
    r = subprocess.run(["git", "-C", f"{REPOS}/{library}", "show", f"{TAGS[library]}:{path}"], capture_output=True)
    return r.stdout.decode() if r.returncode == 0 else None


def bundles(features):
    """(library, bundle) of the features, hisab first, each once."""
    out = [("hisab", "hisab")]
    for f in features:
        for b in FEATURES[f]:
            library, _, bundle = b.partition("/")
            if (library, bundle or library) not in out:
                out.append((library, bundle or library))
    return out


def fit(job, missing=False, lean=False):
    features, flag = job
    with tempfile.TemporaryDirectory(prefix="port-fit-") as d:
        texts, leaves = [], list(STDLIB)
        for library, bundle in bundles(features):
            text = show(library, f"dist/{bundle}.cyr")
            if text is None:
                return f"{'+'.join(features)}: no dist/{bundle}.cyr in {library} {TAGS[library]}"
            texts.append((bundle, text))
            for leaf in (show(library, f"dist/{bundle}.deps") or "").splitlines():
                if leaf and not leaf.startswith("#") and leaf.strip() not in leaves:
                    leaves.append(leaf.strip())
        os.makedirs(f"{d}/build")
        with open(f"{d}/cyrius.cyml", "w") as f:
            f.write(f'[package]\nname = "fit"\nversion = "0.0.0"\ncyrius = "{CYRIUS}"\n[build]\nentry = "main.cyr"\n'
                    f'output = "build/fit"\n{"dce = true" if lean else ""}\n[deps]\nstdlib = [{", ".join(chr(34) + x + chr(34) for x in leaves)}]\n')
        with open(f"{d}/main.cyr", "w") as f:
            f.write("".join(f'include "lib/{b}.cyr"\n' for b, _ in texts))
            f.write("fn main(): i64 { return 0; }\nvar r = main();\nsys_exit_group(r);\n")
        subprocess.run(["cyrius", "deps"], cwd=d, capture_output=True)
        for b, text in texts:
            with open(f"{d}/lib/{b}.cyr", "w") as f:
                f.write(text)
        source = sum(os.path.getsize(f"{d}/lib/{x}") for x in os.listdir(f"{d}/lib")) / 1e6
        r = subprocess.run(["cyrius", "build", *([flag] if flag else [])], cwd=d, capture_output=True, text=True)
        made = [f"{d}/build/{x}" for x in os.listdir(f"{d}/build")]
        name = f"{'+'.join(features) or 'the core'}{' ' + flag if flag else ''}: "
        if missing:
            lost = sorted(set(re.findall(r"undefined function '(\w+)'", r.stdout + r.stderr)))
            return name + (f"{len(lost)} missing: {' '.join(lost)}" if lost else "complete")
        if r.returncode == 0 and made:
            return name + f"fits, program {os.path.getsize(made[0]) / 1e6:.2f} MB, source {source:.1f} MB"
        why = [x for x in (r.stdout + r.stderr).splitlines() if "error" in x]
        return name + f"REFUSED, source {source:.1f} MB: {why[0][:200] if why else 'no message'}"


def names():
    seen = {}
    for library, bundle in bundles([f for f in FEATURES if f != "physics"]):
        text = re.sub(r"#[^\n]*", " ", show(library, f"dist/{bundle}.cyr"))
        found = set(re.findall(r"^(?:public |private )?(?:fn|struct|enum|const|var|union)\s+([A-Za-z_]\w*)", text, re.M))
        for body in re.findall(r"^(?:public )?enum\s+\w*\s*\{([^}]*)\}", text, re.M):
            found |= set(re.findall(r"\b([A-Z][A-Z0-9_]+)\b", body))
        for n in found:
            seen.setdefault(n, []).append(bundle)
    return [f"{n}: {', '.join(v)}" for n, v in sorted(seen.items()) if len(v) > 1]


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--names"]:
        print("\n".join(names()))
        sys.exit()
    if args == ["--missing"]:
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            for line in pool.map(lambda f: fit(([f], ""), missing=True), FEATURES):
                print(line, flush=True)
        sys.exit()
    if args == ["--sizes"]:
        jobs = [(f, x) for f in [[]] + [[f] for f in FEATURES] for x in ("", "--aarch64", "--win")]
        with concurrent.futures.ThreadPoolExecutor(4) as pool:
            for line in pool.map(lambda j: fit(j, lean=True), jobs):
                print(line, flush=True)
        sys.exit()
    if args == ["--pairs"]:
        jobs = [(list(p), "") for p in itertools.combinations([f for f in FEATURES if f != "physics"], 2)]
    elif args == ["--targets"]:
        jobs = [([f], x) for f in FEATURES for x in ("--aarch64", "--win")]
    else:
        jobs = [(a.split(","), "") for a in args] or [([f], "") for f in FEATURES]
    unknown = [f for fs, _ in jobs for f in fs if f not in FEATURES]
    if unknown:
        sys.exit(f"no such feature: {', '.join(unknown)}")
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for line in pool.map(fit, jobs):
            print(line, flush=True)

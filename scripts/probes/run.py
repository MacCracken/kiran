#!/usr/bin/env python3
"""Runs a probe of the port plan's M0 on several targets, and says whether they print the same.

    scripts/probes/run.py p7_goonj hisab goonj            the probe, and the bundles in front of it, on all three targets
    scripts/probes/run.py --only x86_64 p4_sums           on one target
    scripts/probes/run.py --show p5_turn hisab impetus/impetus-3d

It takes the bundles from the tags in the repositories beside this one (scripts/port-fit.py has the versions), changes none
of them, and works in a temporary folder. qemu runs the aarch64 programs and wine the Windows ones.
"""
import concurrent.futures, importlib.util, os, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("fit", os.path.join(HERE, "..", "port-fit.py"))
fit = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fit)
TARGETS = {"x86_64": ("", []), "aarch64": ("--aarch64", ["qemu-aarch64"]), "windows": ("--win", ["wine"])}


def run(probe, bundles, target):
    flag, runner = TARGETS[target]
    with tempfile.TemporaryDirectory(prefix="probe-") as d:
        texts, leaves = [], list(fit.STDLIB) + ["bench"]
        for b in bundles:
            library, _, name = b.partition("/")
            name = name or library
            texts.append((name, fit.show(library, f"dist/{name}.cyr")))
            for leaf in (fit.show(library, f"dist/{name}.deps") or "").splitlines():
                if leaf.strip() and not leaf.startswith("#") and leaf.strip() not in leaves:
                    leaves.append(leaf.strip())
        os.makedirs(f"{d}/build")
        with open(f"{d}/cyrius.cyml", "w") as f:
            f.write(f'[package]\nname = "probe"\nversion = "0.0.0"\ncyrius = "{fit.CYRIUS}"\n[build]\nentry = "main.cyr"\n'
                    f'output = "build/probe"\ndce = true\n[deps]\nstdlib = [{", ".join(chr(34) + x + chr(34) for x in leaves)}]\n')
        with open(f"{d}/main.cyr", "w") as f:
            text = open(f"{HERE}/{probe}.cyr").read()
            if "common.cyr" in text.split("\n")[0]:
                text = open(f"{HERE}/common.cyr").read() + text
            f.write("".join(f'include "lib/{n}.cyr"\n' for n, _ in texts) + text)
        subprocess.run(["cyrius", "deps"], cwd=d, capture_output=True)
        for n, text in texts:
            with open(f"{d}/lib/{n}.cyr", "w") as f:
                f.write(text)
        r = subprocess.run(["cyrius", "build", *([flag] if flag else [])], cwd=d, capture_output=True, text=True)
        said = [x for x in (r.stdout + r.stderr).splitlines() if ("error" in x or "warning" in x) and "large static data" not in x]
        made = [x for x in os.listdir(f"{d}/build") if x.startswith("probe")]
        if r.returncode or not made:
            return "", said[:8]
        env = dict(os.environ, WINEDEBUG="-all", WINEPREFIX=os.path.join(HERE, "..", "..", "build", "wine"))
        r = subprocess.run([*runner, f"{d}/build/{made[0]}"], capture_output=True, text=True, env=env, cwd=d)
        said += [f"exit {r.returncode}"] if r.returncode else []
        return r.stdout.replace("\r", ""), said[:8]


if __name__ == "__main__":
    args, only, show = sys.argv[1:], list(TARGETS), False
    while args and args[0].startswith("--"):
        if args[0] == "--only":
            only = args[1].split(",")
            args = args[2:]
        elif args[0] == "--show":
            show, args = True, args[1:]
        else:
            sys.exit(__doc__)
    if not args:
        sys.exit(__doc__)
    os.makedirs(os.path.join(HERE, "..", "..", "build"), exist_ok=True)
    with concurrent.futures.ThreadPoolExecutor(3) as pool:
        out = list(pool.map(lambda t: run(args[0], args[1:], t), only))
    for t, (text, said) in zip(only, out):
        for x in said:
            print(f"[{t}] {x}")
    if show or len(only) == 1:
        print(out[0][0], end="")
    if len(only) > 1:
        first = out[0][0].splitlines()
        for t, (text, _) in zip(only[1:], out[1:]):
            lines = text.splitlines()
            other = [(a, b) for a, b in zip(first, lines) if a != b]
            same = first and lines == first
            print(f"{args[0]}: {t} {'prints the same' if same else 'DIFFERS'}, {len(first)} lines" + ("" if same else f", {len(other)} other, {len(lines)} there"))
            for a, b in other[:12]:
                print(f"    {only[0]}: {a}\n    {t}: {b}")
    sys.exit(0 if all(o and not s for o, s in out) else 1)

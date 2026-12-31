#!/usr/bin/env python3
"""Runs the fuzzers with other beginnings than their own, in copies of the repository.

    scripts/fuzz_more.py 5                        five beginnings that nobody has chosen, for all fuzzers
    scripts/fuzz_more.py 5 strangers models       only for those whose path has one of these words
    scripts/fuzz_more.py --from 1234 1 strangers  one beginning again: the number that a failure is told with

A fuzzer begins with one number, so that the gate plays the same games each time and what fails there fails again. This is for the
others: before a release, and after a change to what takes something from outside. JOBS says how many run at a time, 8 if nothing is said.
A check that counts how often something came up can fail for another beginning although nothing is wrong: look at what it says.
"""
import concurrent.futures, glob, os, re, secrets, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COPIES = os.path.join(ROOT, "build", "seeds")
OWN = "88172645463325252"


def copy(seed):
    """A copy whose fuzzers begin with this number."""
    where = os.path.join(COPIES, str(seed))
    os.makedirs(os.path.join(where, "build"))
    for name in ("src", "tests", "lib", "dist"):
        shutil.copytree(os.path.join(ROOT, name), os.path.join(where, name))
    for name in ("cyrius.cyml", "cyrius.lock", "VERSION"):
        shutil.copy2(os.path.join(ROOT, name), where)
    for path in glob.glob(os.path.join(where, "tests", "**", "*.*cyr"), recursive=True):
        text = open(path).read()
        if OWN in text:
            with open(path, "w") as f:
                f.write(text.replace(OWN, str(seed)))
    return where


def play(job):
    seed, where, fuzzer = job
    r = subprocess.run(["cyrius", "fuzz", "--poison=ab", fuzzer], cwd=where, capture_output=True, text=True, errors="replace")
    out = r.stdout + r.stderr
    told = [l for l in out.splitlines() if re.search(r"FAIL|expected|canary|poison|corrupt|signal|Segm|error:", l) and "lib/" not in l]
    return seed, fuzzer, r.returncode, told or out.splitlines()[-6:]


def main():
    args, first = sys.argv[1:], None
    if args[:1] == ["--from"]:
        first, args = int(args[1]), args[2:]
    if not args or not args[0].isdigit():
        sys.exit(__doc__)
    words = args[1:]
    fuzzers = [f for f in sorted(os.path.relpath(p, ROOT) for p in glob.glob(os.path.join(ROOT, "tests", "**", "*.fcyr"), recursive=True))
               if not words or any(w in f for w in words)]
    bad = 0
    for k in range(int(args[0])):
        seed = first if first is not None and k == 0 else secrets.randbits(62) | 1
        where = copy(seed)
        with concurrent.futures.ThreadPoolExecutor(int(os.environ.get("JOBS", "8"))) as pool:
            for s, fuzzer, code, told in pool.map(play, [(seed, where, f) for f in fuzzers]):
                if code:
                    bad += 1
                    print(f"{fuzzer} from {s}: code {code}\n    " + "\n    ".join(told[:8]), flush=True)
        shutil.rmtree(where)
        print(f"{len(fuzzers)} fuzzers from {seed}", flush=True)
    sys.exit(bad > 0)


if __name__ == "__main__":
    main()

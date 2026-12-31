#!/usr/bin/env python3
"""Plants small mistakes, one at a time, and runs the tests that are there for them until one objects. What nobody notices is
printed, for whoever wrote the tests to look at: either it changes nothing, or a test is missing.

    scripts/mutants.py [--part 0/5] [--workers 8] FILE=JUDGE[,JUDGE...] ...

    scripts/mutants.py --part 0/5 src/creatures.cyr=creatures/creatures,answers_behavior:drive. src/world_time.cyr=world_time

A JUDGE is a suite, tests/<name>.tcyr; `fuzz:<name>`, a fuzzer; `card`, tests/graphics/frames.cyr, on a graphics card; or
`answers_x:<beginning of names>`, the oracle on what tests/answers_x.cyr answers. They are asked in this order. Of a file that git
knows only the lines that have changed since the last commit get mistakes, and of a new one all.

--part 0/5 takes the first of five shares of a fixed random order, so that a run stays short. It works on copies in build/mutants,
one for each worker, and removes them. It is no gate: how many go unnoticed isn't a measure of anything."""
import concurrent.futures, os, queue, random, re, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
COPIES = os.path.join(ROOT, "build", "mutants")
SWAPS = [(r" < ", " <= "), (r" <= ", " < "), (r" > ", " >= "), (r" >= ", " > "), (r" == ", " != "), (r" != ", " == "), (r" \+ ", " - "), (r" - ", " + "),
         (r" \* ", " / "), (r" / ", " * "), (r" && ", " || "), (r" \|\| ", " && "), (r"\btrue\b", "false"), (r"\bfalse\b", "true"),
         (r"(?<![\w.])1\.0\b", "2.0"), (r"(?<![\w.])0\.0\b", "1.0"), (r"(?<![\w.])1(?![\w.])", "2"), (r"(?<![\w.])0(?![\w.])", "1"), (r"(?<![\w.])2(?![\w.])", "3")]


def changed(name):
    """The lines of a file that the last commit doesn't have, from 0 on, or None for all."""
    if subprocess.run(["git", "cat-file", "-e", "HEAD:" + name], cwd=ROOT, capture_output=True).returncode:
        return None
    lines, n = set(), 0
    for line in subprocess.run(["git", "diff", "-U0", "HEAD", "--", name], cwd=ROOT, capture_output=True, text=True).stdout.split("\n")[4:]:
        head = re.match(r"@@ -\S+ \+(\d+)", line)
        if head:
            n = int(head[1])
        elif line.startswith("+"):
            lines.add(n - 1)
            n += 1
    return lines


def mistakes(name, text):
    """All that can be planted in a file: the number of a line, and what it becomes."""
    only = changed(name)
    for n, line in enumerate(text.split("\n")):
        code = "" if line.lstrip().startswith("#") else line.split("#")[0]
        if not code.strip() or (only is not None and n not in only):
            continue
        if code.startswith(("struct", "enum", "impl", "const", "var ")) or (code.startswith("fn ") and "{ return" not in code):
            continue
        begin = code.index("{") if code.startswith("fn ") else 0
        for old, new in SWAPS:
            for m in re.finditer(old, code):
                if m.start() >= begin and code[:m.start()].count('"') % 2 == 0 and not re.match(r" *return (Ok\()?[01]\)?;", code):
                    yield n, line[:m.start()] + new + line[m.end():]
        said = code.strip()
        if said.endswith(";") and "{" not in said and not said.startswith(("var ", "return", "const", "fl_free")):
            yield n, re.match(r" *", line).group() + "0;"


def run(command, where, **more):
    try:
        return subprocess.run(command, cwd=where, capture_output=True, text=True, errors="replace", timeout=90, **more)
    except subprocess.TimeoutExpired:
        return None


def judged(judge, where):
    """What one of them says: "" when it finds nothing."""
    plain = dict(os.environ, CYRIUS_DCE="0", MABDA=os.environ.get("MABDA", os.path.join(os.path.dirname(ROOT), "mabda")))
    if judge == "card":
        r = run(["bash", "scripts/graphics.sh", "--own", "tests/graphics/frames.cyr", "build/frames"], where, env=plain)
        if r and r.returncode:
            return "refused"
        r = run(["timeout", "-k", "2", "60", "build/frames"], where)
    elif ":" in judge and not judge.startswith("fuzz:"):
        program, names = judge.split(":")
        r = run(["cyrius", "build", f"tests/{program}.cyr", "build/answers"], where, env=plain)
        if r and r.returncode:
            return "refused"
        r = run([sys.executable, "scripts/oracle/sweep.py", "build/answers", "60", names], where)
        return "" if r and r.returncode == 0 else "caught"
    elif judge.startswith("fuzz:"):
        r = run(["cyrius", "fuzz", f"tests/{judge[5:]}.fcyr"], where)
    else:
        r = run(["cyrius", "test", f"tests/{judge}.tcyr"], where)
    if r is None:
        return "too slow"
    said = r.stdout + r.stderr
    if "compile error" in said:
        return "refused"
    return "caught" if r.returncode or " 0 failed" not in said else ""


def main():
    words, part, of, workers = sys.argv[1:], 0, 1, 8
    while words and words[0].startswith("--"):
        if words[0] == "--part" and len(words) > 1:
            part, of = map(int, words[1].split("/"))
        elif words[0] == "--workers" and len(words) > 1:
            workers = int(words[1])
        else:
            sys.exit(__doc__)
        words = words[2:]
    if not words or any("=" not in w for w in words):
        sys.exit(__doc__)
    judges = {w.split("=")[0]: w.split("=")[1].split(",") for w in words}
    texts = {name: open(os.path.join(ROOT, name), encoding="utf-8").read() for name in judges}
    jobs = [(name, n, new) for name in judges for n, new in mistakes(name, texts[name])]
    total = len(jobs)
    random.Random(7).shuffle(jobs)
    shutil.rmtree(COPIES, ignore_errors=True)
    free = queue.Queue()
    for k in range(workers):
        copy = os.path.join(COPIES, str(k))
        for folder in ("src", "tests", "lib", "scripts"):
            shutil.copytree(os.path.join(ROOT, folder), os.path.join(copy, folder))
        for file in ("cyrius.cyml", "cyrius.lock", "VERSION"):
            shutil.copy(os.path.join(ROOT, file), copy)
        os.makedirs(os.path.join(copy, "build"))
        free.put(copy)

    def one(job):
        name, n, new = job
        copy = free.get()
        try:
            lines = texts[name].split("\n")
            lines[n] = new
            with open(os.path.join(copy, name), "w", encoding="utf-8") as out:
                out.write("\n".join(lines))
            return job, next(filter(None, (judged(j, copy) for j in judges[name])), "unnoticed")
        finally:
            with open(os.path.join(copy, name), "w", encoding="utf-8") as out:
                out.write(texts[name])
            free.put(copy)
    count = {}
    try:
        for name in judges:                               # without a mistake nobody may object
            if any(judged(j, os.path.join(COPIES, "0")) for j in judges[name]):
                sys.exit(f"{name}: its judges object as it is")
        with concurrent.futures.ThreadPoolExecutor(workers) as pool:
            for done in concurrent.futures.as_completed([pool.submit(one, job) for job in jobs[part::of]]):
                (name, n, new), how = done.result()
                count[how] = count.get(how, 0) + 1
                if how == "unnoticed":
                    print(f"{name}:{n + 1}\n    {texts[name].split(chr(10))[n].strip()}\n    {new.strip()}", flush=True)
    finally:
        shutil.rmtree(COPIES, ignore_errors=True)
    print(f"{total} possible, of which {count}")


if __name__ == "__main__":
    main()

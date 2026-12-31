#!/usr/bin/env python3
"""The reference: every public function, record, enum, trait and constant, a page for each bundle, from the comments in the code.

    scripts/reference.py             writes docs/reference/
    scripts/reference.py --check     the gate: the pages are current

Public is what begins with kiran_, Kiran or KIRAN_. A page has the modules of a bundle in their order, and of each the comment at its
top. What a bundle stands on is said by the comment over its section in cyrius.cyml.
"""
import glob, os, re, sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = "docs/reference"
ATTRIBUTE = re.compile(r"#(must_use|pure|inline|derive|ifdef|ifndef|endif|else|skip)\b")
PUBLIC = re.compile(r"(?:fn (kiran_\w+)|(?:struct|enum|trait) (Kiran\w+)|const (KIRAN_\w+))")


def bundles():
    """[(name of the bundle, what the manifest says of it, its modules)], in the manifest's order."""
    out, said = [], []
    text = open("cyrius.cyml").read()
    for part in re.finditer(r"(?m)((?:^#.*\n)*)^\[lib(?:\.([\w-]+))?\]\nmodules = \[([^\]]*)^\]", text):
        above = " ".join(l.lstrip("# ") for l in part[1].splitlines())
        said = above or said                               # two sections can share one comment
        out.append(("kiran" + (f"-{part[2]}" if part[2] else ""), said, re.findall(r'"src/([^"]+)"', part[3])))
    return out


def module(path):
    """The comment at the top of a module, and its public parts as they stand in the code, without what is in functions."""
    lines, top, parts, seen = open(path).read().split("\n"), [], [], set()
    n = 0
    while n < len(lines) and lines[n].startswith("#") and not ATTRIBUTE.match(lines[n]):
        top.append(lines[n][2:])
        n += 1
    top[0] = re.sub(r"^\S+\.cyr — ", "", top[0])
    above = []
    while n < len(lines):
        line = lines[n]
        if line.startswith("#"):
            if not ATTRIBUTE.match(line) and not line.startswith(("# rust ", "# ──", "# UPSTREAM")):
                above.append(line)
        elif m := PUBLIC.match(line):
            end = n
            while not line.startswith("const") and lines[end] != "}" and not (lines[end].endswith("}") and end == n):
                end += 1
            if line.startswith("fn"):
                head = n
                while "{" not in re.sub(r'"[^"]*"', "", lines[head]):
                    head += 1
                body = lines[n:head] + [lines[head].split(" {")[0]]
            elif line.startswith("trait"):
                body = [l for l in lines[n:end + 1] if not l.strip().startswith("# rust ")]
            else:
                body = lines[n:end + 1] if not line.startswith("const") else [line]
            name = m[1] or m[2] or m[3]
            if name not in seen:                           # a function can be there once for each system
                seen.add(name)
                parts.append("\n".join(above + body))
            above, n = [], end
        else:
            above = []
        n += 1
    return top, parts


def prose(top):
    """The comment of a module as Markdown: its paragraphs, and what is set in as code."""
    out, code = [], []
    for line in top + [""]:
        if line.startswith("    "):
            code.append(line[4:])
            continue
        if code and not line.strip():
            out += ["```cyrius", *code, "```", ""]
            code = []
        elif not code:
            out.append(line)
    text = "\n".join(out).strip()
    return text[:1].upper() + text[1:]


def pages():
    """{path: text}."""
    out, rows, functions = {}, [], set()
    for name, said, modules in bundles():
        text, own, has = [], set(), []
        for m in modules:
            top, parts = module("src/" + m)
            if not parts:
                continue                                   # nothing in it is for a game
            has.append(m[:-4])
            own |= {f for p in parts for f in re.findall(r"(?m)^fn (\w+)", p)}
            text.append(f"## {m[:-4]}\n\n{prose(top)}\n\n```cyrius\n" + "\n\n".join(parts) + "\n```\n")
        said = re.sub(r"\((?:§|the plan)[^)]*\)", "", said)
        out[f"{OUT}/{name}.md"] = (f"# {name}.cyr\n\n{said}\n\nWritten from the comments in the code by `scripts/reference.py`. "
                                   f"[All bundles](README.md)\n\n" + "\n".join(text))
        rows.append(f"| [`{name}.cyr`]({name}.md) | {', '.join(f'[{m}]({name}.md#{m})' for m in has)} | {len(own)} |")
        functions |= own
    out[f"{OUT}/README.md"] = f"""# All calls

Every public function, record, enum, trait and constant of kiran, by the bundle that has it: {len(functions):,} functions. These pages are written from the comments in the code by `scripts/reference.py`. For a beginning see [making a game](../guides/making-a-game.md).

- **`Result`** is `Ok` or `Err` with a value. The words of an `Err` are in the `KiranError` that the caller has given, see `kiran_error_text`. With 0 in its place nothing is told but the code.
- **A function that says of itself "Returns 1, or 0 …"** has failed with 0, and has changed nothing then.
- **An address that is returned can be 0**, for nothing, where its comment says so.
- **`…_init` and `…_drop`** go together: what owns memory is given back by its `_drop`, unless a world has it by then.

| Bundle | Modules | Functions |
|---|---|---:|
""" + "\n".join(rows) + "\n"
    return out


def main():
    new = pages()
    if sys.argv[1:] == ["--check"]:
        old = {p: open(p).read() for p in glob.glob(f"{OUT}/*.md")}
        wrong = sorted(p for p in new.keys() | old.keys() if new.get(p) != old.get(p))
        for p in wrong[:10]:
            print(f"{p} is not current: run scripts/reference.py")
        sys.exit(bool(wrong))
    if sys.argv[1:]:
        sys.exit(__doc__)
    os.makedirs(OUT, exist_ok=True)
    for p in glob.glob(f"{OUT}/*.md"):
        if p not in new:
            os.remove(p)
    for p, text in new.items():
        with open(p, "w") as f:
            f.write(text)
    print(f"{len(new)} pages, {sum(map(len, new.values())):,} characters")


if __name__ == "__main__":
    main()

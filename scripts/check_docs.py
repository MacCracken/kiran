#!/usr/bin/env python3
"""Holds the documents against what there is. rust-old/ and lib/ are left out.

    scripts/check_docs.py [the program kiran]

- Links: the file is there, and the heading, if one is named.
- Names: every kiran_..., Kiran... and KIRAN_... that a document names is in the code. The plan, the state and the list of repairs tell of
  what was or could be, and are left out.
- Levels: with the program, `kiran check` finds nothing in any level that stands in a document.
- Words: docs/guides/levels.md has every word of a level with all its keys.
"""
import glob, os, re, subprocess, sys

os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def anchors(path):
    """The names that GitHub gives the headings of a document."""
    out = set()
    with open(path) as f:
        text = re.sub(r"(?ms)^```.*?^```", "", f.read())
    for h in re.findall(r"(?m)^#+ (.+)$", text):
        h = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", h).replace("`", "").replace("*", "").strip().lower()
        name = "".join(c for c in h if c.isalnum() or c in " -_").replace(" ", "-")
        n = 0
        while (name + f"-{n}" if n else name) in out:
            n += 1
        out.add(name + f"-{n}" if n else name)
    return out


bad, links, files = [], 0, glob.glob("*.md") + glob.glob("docs/**/*.md", recursive=True)
for file in files:
    with open(file) as f:
        text = re.sub(r"(?ms)^```.*?^```", "", f.read())
    for target in re.findall(r"\]\(([^)\s]+)\)", text):
        if re.match(r"[a-z]+:", target):
            continue
        links += 1
        path, _, heading = target.partition("#")
        path = os.path.normpath(os.path.join(os.path.dirname(file), path)) if path else file
        if not os.path.exists(path):
            bad.append(f"{file}: there is no {target}")
        elif heading and path.endswith(".md") and heading not in anchors(path):
            bad.append(f"{file}: {path} has no heading #{heading}")

code = "\n".join(open(p).read() for p in glob.glob("src/*.cyr") + glob.glob("programs/*.cyr") + glob.glob("docs/examples/*.cyr") + glob.glob("docs/examples/*/*.cyr"))
there, names = set(re.findall(r"\b[kK]iran_?\w+|\bKIRAN_\w+", code)), 0
for file in files:
    if os.path.basename(file) in ("kiran-port-plan.md", "state.md", "repairs.md"):
        continue
    for name, more in re.findall(r"\b(kiran_[a-z0-9_]+|Kiran[A-Z]\w+|KIRAN_[A-Z0-9_]+)([*…]?)", open(file).read()):
        names += 1
        if not more and not name.endswith("_") and name not in there:
            bad.append(f"{file}: there is no {name} in the code")

levels = 0
for file in files if len(sys.argv) > 1 else []:
    for level in re.findall(r"(?ms)^```toml\n(.*?)^```", open(file).read()):
        kind = "toml" if "[[entities]]" in level else "cyml" if "[[entries]]" in level else ""
        if not kind:
            continue
        levels += 1
        path = f"build/level.{kind}"
        with open(path, "w") as f:
            f.write(level if level.startswith("name = ") else 'name = "A level"\n' + level)
        r = subprocess.run([sys.argv[1], "check", path], capture_output=True, text=True)
        os.remove(path)
        # The files that a sample names are nowhere, and nobody minds.
        said = [x for x in (r.stdout + r.stderr).strip().splitlines() if not re.search(r": there is no such (model|picture|sound|film|script): ", x)]
        if r.returncode and (len(said) != 1 or " problem" not in said[0]):
            bad.append(f"{file}: a level is wrong: {said[0]}")

words = open("src/words.cyr").read()
said = words[words.index("fn _kiran_word_name("):words.index("fn _kiran_word_keys(")]
keys = words[words.index("fn _kiran_word_keys("):words.index("struct KiranWordKey ")]
guide = open("docs/guides/levels.md").read().splitlines()
for part, word in re.findall(r'(KIRAN_SCENE_\w+) => \{ return "(\w+)"', said) + [("", re.search(r'\}\n    return "(\w+)"', said)[1])]:
    block = re.search(part + r' => \{\s*return ([^;]*);', keys)[1] if part else keys[keys.rindex("return"):]
    row = next((line for line in guide if line.startswith(f"| `{word}` |")), "")
    for key in re.findall(r"([a-z_]+)\S*", " ".join(re.findall(r'"([^"]*)"', block))):
        if f"`{key}`" not in row:
            bad.append(f"docs/guides/levels.md: {word} can say {key} as well")
    if not row:
        bad.append(f"docs/guides/levels.md: there is a word {word}")

print("\n".join(bad + [f"{len(files)} documents, {links} links, {names} names, {levels} levels, {len(bad)} bad"]))
sys.exit(bool(bad))

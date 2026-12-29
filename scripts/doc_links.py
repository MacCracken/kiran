#!/usr/bin/env python3
"""Checks the links between the documents: that the file is there, and the heading, if one is named. rust-old/ and lib/ are left out."""
import glob, os, re, sys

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
print("\n".join(bad + [f"{len(files)} documents, {links} links, {len(bad)} bad"]))
sys.exit(bool(bad))

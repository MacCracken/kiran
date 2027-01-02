#!/usr/bin/env python3
"""Blanks what is only a comment in a program and in all that it includes, as the compiler takes 24 MiB with the comments.

    scripts/lean.py <unit.cyr> <folder>        prints the unit that includes the copies in <folder>

Each line keeps its number, so what the compiler says is still right, and the program is the same to the byte. Folders keep their
names, as the compiler allows some names in lib/fnptr.cyr alone. What begins with `#` and a letter, such as `#ifdef`, stays.
"""
import os, re, sys

INCLUDE = re.compile(r'^include "([^"]+)"', re.M)
COMMENT = re.compile(r"[ \t]*#(?![a-z@!])")


def lean(path, folder, done):
    """Writes the copy of a file and of all that it includes. Returns where it is."""
    if path in done:
        return done[path]
    done[path] = to = os.path.join(folder, path)
    os.makedirs(os.path.dirname(to), exist_ok=True)
    with open(path, encoding="utf-8") as file:
        text = blank(file.read(), folder, done)
    with open(to, "w", encoding="utf-8") as file:
        file.write(text)
    return to


def blank(text, folder, done):
    """The text without its comments, including the copies."""
    text = INCLUDE.sub(lambda m: f'include "{lean(m[1], folder, done)}"' if os.path.isfile(m[1]) else m[0], text)
    return "\n".join("" if COMMENT.match(line) else line for line in text.split("\n"))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as unit:
        sys.stdout.write(blank(unit.read(), sys.argv[2], {}))

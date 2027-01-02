#!/usr/bin/env python3
"""Looks whether a menu and a text are where a level says them, on a picture from a graphics card.

    scripts/oracle/menu.py build/gates/menu.png build/gates/no-menu.png

Both are tests/scenes/menu.toml at 1280 by 720, with its menu open and with it closed. What differs is the menu, and nothing else: its
rectangle is worked out here from the sizes that the guide gives. It shares nothing with the port but the reader of PNG files."""
import sys

from played import pixels

# The menu is 420 wide, in the middle. From above: 26 free, the title 44, a button 46, a slider with its text 20 and 24, a tick 28, and
# a button 46, with 12 between any two of these, and 26 free.
ROWS = [44, 46, 20, 24, 28, 46]
HIGH = 2 * 26 + sum(ROWS) + 12 * (len(ROWS) - 1)
LEFT, TOP = (1280 - 420) // 2, (720 - HIGH) // 2


def main():
    wide, high, menu = pixels(sys.argv[1])
    plain = pixels(sys.argv[2])[2]
    assert (wide, high) == (1280, 720)
    other = [(x, y) for y in range(high) for x in range(wide) if menu[y][x] != plain[y][x]]
    box = min(x for x, _ in other), min(y for _, y in other), max(x for x, _ in other), max(y for _, y in other)
    want = LEFT, TOP, LEFT + 419, TOP + HIGH - 1
    bad = box != want
    if bad:
        print(f"the menu is at {box}, and has to be at {want}")
    # Dark at its edge, a title in gold, and white letters on its first button, which is lighter than the ground.
    ground, title = menu[TOP + 8][LEFT + 8], range(TOP + 26, TOP + 70)
    gold = sum(r > 200 and 120 < g < r and b < 140 for y in title for r, g, b in menu[y][LEFT + 26:LEFT + 394])
    button = menu[TOP + 26 + 44 + 12 + 6][LEFT + 60]
    # Each row is where the ones above it leave it: the last one is a button again, from its first line to its last, and there is
    # ground above it and below it.
    last = TOP + 26 + sum(ROWS[:-1]) + 12 * (len(ROWS) - 1)
    lines = [y for y in range(last - 11, TOP + HIGH) if sum(menu[y][LEFT + 60]) > sum(menu[y][LEFT + 8]) + 20]
    for right, what in ((max(ground) < 90, f"its ground is {ground}"), (gold > 150, f"{gold} pixels of its title are gold"),
                        (sum(button) > sum(ground) + 20, f"its button is {button} on {ground}"),
                        (lines == list(range(last, last + ROWS[-1])), f"its last button is at {lines[:1]} to {lines[-1:]}, and not at {last}")):
        if not right:
            print(what)
            bad = True
    # The text over the picture is there in both, at the top left, in white.
    white = [(x, y) for y in range(80) for x in range(400) if min(plain[y][x]) > 245]
    if len(white) < 300 or min(x for x, _ in white) not in range(16, 30) or min(y for _, y in white) not in range(16, 34):
        print(f"{len(white)} white pixels at the top left")
        bad = True
    print(f"a menu of 420 by {HIGH} is at {box[:2]}, and nothing else is another one")
    return bad


if __name__ == "__main__":
    sys.exit(main())

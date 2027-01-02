#!/usr/bin/env python3
"""Looks whether the picture of a level that was played shows everybody where they have to be by then.

    scripts/oracle/played.py build/gates/yard.png

That is docs/examples/yard.toml after one and a half seconds: the crate has fallen on the ground, and the camera that kiran-play gives
to a level without one is six metres behind the figure and two and a half above it. Where a place is on the picture is worked out
here, by the camera's own axes, and there has to be the colour of whoever is there. It shares nothing with the port."""
import math, struct, sys, zlib


def pixels(path):
    """A PNG file with 8 bits for each of three or four channels: how wide, how high, and its rows."""
    data, at, packed = open(path, "rb").read(), 8, b""
    while at < len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        if kind == b"IHDR":
            wide, high, depth, how = struct.unpack(">IIBB", data[at + 8:at + 18])
        if kind == b"IDAT":
            packed += data[at + 8:at + 8 + size]
        at += size + 12
    assert depth == 8 and how in (2, 6), (depth, how)
    each = 3 if how == 2 else 4
    raw, rows, above = zlib.decompress(packed), [], bytes(wide * each)
    for y in range(high):
        line = bytearray(raw[y * (wide * each + 1) + 1:(y + 1) * (wide * each + 1)])
        what = raw[y * (wide * each + 1)]
        for i in range(len(line)):
            left, corner = (line[i - each], above[i - each]) if i >= each else (0, 0)
            p = left + above[i] - corner
            near = min((abs(p - left), 0, left), (abs(p - above[i]), 1, above[i]), (abs(p - corner), 2, corner))[2]
            line[i] = (line[i] + (0, left, above[i], (left + above[i]) // 2, near)[what]) & 255
        rows.append([tuple(line[i:i + 3]) for i in range(0, len(line), each)])
        above = line
    return wide, high, rows


HERO = (0.0, 0.9, 4.0)
EYE = (HERO[0], HERO[1] + 2.5, HERO[2] + 6.0)
# Who is where, and what colour that is.
THERE = [("the figure", HERO, lambda r, g, b: r > g > b and r - b > 60),
         ("its head", (0.0, 1.7, 4.0), lambda r, g, b: r > g > b and r - b > 60),
         ("the crate", (1.6, 0.5, 0.0), lambda r, g, b: r > g > b and 40 < r - b and r - g < 60),
         ("the wall", (-3.0, 2.0, -6.0), lambda r, g, b: min(r, g, b) > 120 and r - b < 40),
         ("the ground", (-4.0, 0.0, 3.0), lambda r, g, b: g > r > b),
         ("the ground where the crate isn't", (-1.6, 0.0, 0.0), lambda r, g, b: g > r > b),
         ("the sky", (0.0, 5.5, -20.0), lambda r, g, b: b > g > r)]


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    wide, high, rows = pixels(sys.argv[1])
    ahead = [h - e for h, e in zip(HERO, EYE)]
    size = math.hypot(*ahead)
    ahead = [x / size for x in ahead]
    side = [1.0, 0.0, 0.0]
    up = [side[1] * ahead[2] - side[2] * ahead[1], side[2] * ahead[0] - side[0] * ahead[2], side[0] * ahead[1] - side[1] * ahead[0]]
    bad = 0
    for who, place, like in THERE:
        q = [p - e for p, e in zip(place, EYE)]
        deep, right, above = [sum(a * b for a, b in zip(q, d)) for d in (ahead, side, up)]
        half = deep * math.tan(math.radians(30))
        x, y = int((1 + right / (half * wide / high)) * wide / 2), int((1 - above / half) * high / 2)
        if not (0 <= x < wide and 0 <= y < high) or not like(*rows[y][x]):
            bad += 1
            print(f"{who} should be at {x}, {y}" + (f", and there is {rows[y][x]}" if 0 <= x < wide and 0 <= y < high else ", which is beside the picture"))
    print(f"{len(THERE) - bad} of {len(THERE)} are where they have to be")
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())

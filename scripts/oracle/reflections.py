#!/usr/bin/env python3
"""Works out the table in src/reflections.cyr: how much of the light around a surface it throws back.

    scripts/oracle/reflections.py            says whether the table is this one
    scripts/oracle/reflections.py --write    writes it

For each of 32 angles and 32 roughnesses it is a pair of integrals over all directions (Karis, "Real Shading in Unreal Engine 4",
2013, the environment BRDF): with a = roughness², the directions h of tiny mirrors after GGX, D(h) (n·h), and Smith's shadowing
with k = a / 2,

    A = E[ (1 − (1 − v·h)^5) G (v·h) / ((n·h) (n·v)) ],    B = E[ (1 − v·h)^5 G (v·h) / ((n·h) (n·v)) ]

where only directions count that throw light upward. Each is taken at the middle of its place in the table, by Gauss's rule in
pieces, twice as many until two results agree to a fifty-thousandth of a step of the table, and then rounded to a byte."""
import os, sys
import numpy as np

SIZE = 32
PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "src", "reflections.cyr")


NODES, WEIGHTS = np.polynomial.legendre.leggauss(24)


def edge_at(cos_v, a, psi):
    """The cosine of how far around n light goes upward: below -1 it does all around, and above 1 nowhere."""
    cos_h = 1 / np.sqrt(1 + (a * np.tan(psi)) ** 2)
    sin_h = np.sqrt(np.maximum(1 - cos_h**2, 0))
    return (cos_v / (2 * cos_h) - cos_v * cos_h) / np.maximum(np.sqrt(1 - cos_v * cos_v) * sin_h, 1e-300)


def pair(cos_v, rough, panels):
    """A and B: over how far h is turned from n, in pieces that end where the edge comes to -1 or 1, and around n as far as light
    goes upward."""
    a = rough * rough
    cuts = [0.0]
    grid = np.linspace(1e-9, np.pi / 2 - 1e-9, 4001)
    for level in (-1.0, 1.0):
        f = edge_at(cos_v, a, grid) - level
        for m in np.nonzero(f[:-1] * f[1:] < 0)[0]:
            low, high = grid[m], grid[m + 1]
            for _ in range(60):
                mid = (low + high) / 2
                if (edge_at(cos_v, a, mid) - level) * f[m] > 0:
                    low = mid
                else:
                    high = mid
            cuts.append(low)
    cuts = sorted(cuts) + [np.pi / 2]
    # Within a piece, x = (1 - cos(pi s)) / 2 takes away the root that the edge has at its ends.
    edges = np.linspace(0, 1, panels + 1)
    half = (edges[1] - edges[0]) / 2
    s = (edges[:-1, None] + half + half * NODES[None, :]).ravel()
    ds = np.tile(WEIGHTS * half, panels)
    psi = np.concatenate([p + (q - p) * (1 - np.cos(np.pi * s)) / 2 for p, q in zip(cuts, cuts[1:])])
    w = np.concatenate([(q - p) * np.pi / 2 * np.sin(np.pi * s) * ds for p, q in zip(cuts, cuts[1:])])
    w = w * 2 * np.sin(psi) * np.cos(psi)              # tan(h) = a tan(psi), which turns D into dsin²(psi)
    cos_h = 1 / np.sqrt(1 + (a * np.tan(psi)) ** 2)
    sin_h = np.sqrt(1 - cos_h**2)
    sin_v = np.sqrt(1 - cos_v * cos_v)
    # Light goes upward where v·h > (n·v) / (2 n·h), and there v·h is above 0 as well.
    end = np.arccos(np.clip(edge_at(cos_v, a, psi), -1, 1))[:, None]
    phi = end / 2 * (1 + NODES[None, :])
    v_h = sin_v * sin_h[:, None] * np.cos(phi) + (cos_v * cos_h)[:, None]
    n_l = np.maximum(2 * v_h * cos_h[:, None] - cos_v, 0)
    k = a / 2
    shadow = cos_v / (cos_v * (1 - k) + k) * n_l / (n_l * (1 - k) + k)
    part = shadow * v_h / (cos_h[:, None] * cos_v)
    fresnel = (1 - np.clip(v_h, 0, 1)) ** 5
    around = WEIGHTS[None, :] * end / 2 / np.pi
    return float((w * ((1 - fresnel) * part * around).sum(1)).sum()), float((w * (fresnel * part * around).sum(1)).sum())


def table():
    out, tight = [], 1.0
    for y in range(SIZE):
        for x in range(SIZE):
            n, last = 4, None
            while True:
                now = pair((x + 0.5) / SIZE, (y + 0.5) / SIZE, n)
                if last and max(abs(p - q) for p, q in zip(now, last)) * 255 < 0.00002:
                    break
                last, n = now, 2 * n
                if n > 4096:
                    raise SystemExit(f"no end at {x} {y}")
            for value in now:
                tight = min(tight, abs(value * 255 % 1 - 0.5))
                out.append(min(255, max(0, int(value * 255 + 0.5))))
    return bytes(out), tight


def main():
    data, tight = table()
    print(f"{len(data)} bytes; the nearest to the middle between two is {tight:.4f} away")
    lines, row = [], ""
    for b in data:
        row += f"\\x{b:02x}"
        if len(row) == 88:
            lines.append(row)
            row = ""
    if row:
        lines.append(row)
    text = "const _KIRAN_REFLECTIONS = \"" + lines[0] + "\"\n" + "\n".join(f'    + "{l}"' for l in lines[1:]) + ";\n"
    source = open(PATH, encoding="utf-8").read()
    at = source.index("const _KIRAN_REFLECTIONS")
    if "--write" in sys.argv:
        open(PATH, "w", encoding="utf-8").write(source[:at] + text)
    elif source[at:] != text:
        print("src/reflections.cyr has another table")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

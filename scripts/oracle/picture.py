#!/usr/bin/env python3
"""Works out the picture that tests/graphics/picture.cyr draws, and compares the two.

    scripts/oracle/picture.py build/graphics/picture.raw [mine.ppm]

It shares nothing with the port or with soorat but the description of the level. For each point it follows a ray from the camera to
the floor, a plane, and the ball, by their equations, and works out the light there: Cook and Torrance's formula with GGX (Walter and
others, 2007), Smith's shadowing after Schlick with k = (roughness + 1)² / 8 (Karis, 2013), Schlick's Fresnel term, lamps that get weaker
with 1 / (d² + 1) and with a window to their reach, a cone that is soft in its last fifth, and Karis's two sums for light from all
sides, each of its own integration (reflections.py). Four rays go through each pixel, as the card draws twice as many points each way,
and what comes of them goes through Narkowicz's curve and that of sRGB.

Not compared are pixels where a triangle isn't the ball or the plane that it stands for, or where the card's sampling is its own
affair: at the edge of the ball, at the edge of its shadow, and where the floor ends. The sky and the floor may be 2 of 255 off,
and the ball 3, as it is made of flat triangles."""
import math, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
WIDE, HIGH = 320, 180
FLOOR = dict(color=np.array([0.6, 0.5, 0.4]), rough=0.8, metal=0.0)
BALL = dict(color=np.array([0.2, 0.4, 0.7]), rough=0.4, metal=0.25)
MIDDLE, RADIUS = np.array([0.5, 1.0, -1.0]), 1.0
EYE, FOV, TILT = np.array([0.0, 2.5, 6.0]), math.radians(50), math.radians(-15)
AMBIENT = 0.25
SKY = np.array([0.125, 0.25, 0.5])
BRIGHT = 0.6                                        # how much of the light the curve gets


def turned_x(v, a):
    return np.array([v[0], v[1] * math.cos(a) - v[2] * math.sin(a), v[1] * math.sin(a) + v[2] * math.cos(a)])


SUN = turned_x(np.array([0, 0, -1.0]), math.radians(-60))
DOWN = turned_x(np.array([0, 0, -1.0]), math.radians(-90))
LAMPS = [dict(at=np.array([-2.5, 1.5, 0.5]), much=1.2, color=np.array([1, 0.5, 0.2]), reach=0, cone=None),
         dict(at=np.array([3.0, 4.0, 1.0]), much=6.0, color=np.array([0.3, 0.6, 1]), reach=9, cone=(math.radians(20) * 0.8, math.radians(20)))]


def unit(v):
    return v / np.linalg.norm(v, axis=-1, keepdims=True)


def dot(a, b):
    return (a * b).sum(-1)


def rays():
    """The directions of the four rays through each pixel: (HIGH, WIDE, 4, 3)."""
    y, x = np.mgrid[0:2 * HIGH, 0:2 * WIDE]
    half = math.tan(FOV / 2)
    a = ((x + 0.5) / WIDE - 1) * half * WIDE / HIGH
    b = (1 - (y + 0.5) / HIGH) * half
    right, up, way = np.array([1.0, 0, 0]), turned_x(np.array([0, 1.0, 0]), TILT), turned_x(np.array([0, 0, -1.0]), TILT)
    d = unit(a[..., None] * right + b[..., None] * up + way)
    return d.reshape(HIGH, 2, WIDE, 2, 3).transpose(0, 2, 1, 3, 4).reshape(HIGH, WIDE, 4, 3)


def ball(o, d):
    """How far along a ray the ball is, or infinity; and how near the ray comes to its middle."""
    m = MIDDLE - o
    along = dot(m, d)
    near2 = dot(m, m) - along**2
    root = np.sqrt(np.maximum(RADIUS**2 - near2, 0))
    t = along - root
    return np.where((near2 < RADIUS**2) & (t > 1e-6), t, np.inf), np.where(along > 0, np.sqrt(np.maximum(near2, 0)), np.inf)


def light(s, n, v, l, radiance):
    """What comes to the eye along v from a light along l."""
    h = unit(v + l)
    nl, nh, hv, nv = dot(n, l), np.maximum(dot(n, h), 0), np.maximum(dot(h, v), 0), np.maximum(dot(n, v), 0.001)
    a2 = s["rough"]**4
    d = a2 / (np.pi * (nh**2 * (a2 - 1) + 1) ** 2)
    k = (s["rough"] + 1) ** 2 / 8
    g = nv / (nv * (1 - k) + k) * nl / (nl * (1 - k) + k)
    f0 = 0.04 * (1 - s["metal"]) + s["color"] * s["metal"]
    f = f0 + (1 - f0) * (1 - hv[..., None]) ** 5
    shine = (d * g / np.maximum(4 * nv * nl, 0.001))[..., None] * f
    matt = (1 - f) * (1 - s["metal"]) * s["color"] / np.pi
    return np.where((nl > 0)[..., None], (matt + shine) * radiance * np.maximum(nl, 0)[..., None], 0)


FACES = (0.7, 0.7, 1.0, 0.4, 0.7, 0.7)             # +x, -x, +y, -y, +z, -z


def byte(x):
    """A number as a byte by the curve of sRGB, and back."""
    y = np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - 0.055)
    return np.floor(np.clip(y, 0, 1) * 255 + 0.5)


def back(b):
    y = b / 255
    return np.where(y <= 0.04045, y / 12.92, ((y + 0.055) / 1.055) ** 2.4)


def around(d):
    """The light from a direction: a cube with one point on each side, between whose middles it goes over evenly."""
    side = back(byte(np.array(FACES)))
    size = np.abs(d)
    major = size.argmax(-1)
    top = np.take_along_axis(d, major[..., None], -1)[..., 0]
    out = np.zeros(d.shape[:-1])
    for m in range(3):
        a, b = [k for k in range(3) if k != m]
        x, y = d[..., a] / np.abs(top), d[..., b] / np.abs(top)
        here = np.where(top > 0, side[2 * m], side[2 * m + 1])
        by_a = np.where(x > 0, side[2 * a], side[2 * a + 1])
        by_b = np.where(y > 0, side[2 * b], side[2 * b + 1])
        p, q = np.abs(x) / 2, np.abs(y) / 2
        corner = (here + by_a + by_b) / 3
        value = here * (1 - p) * (1 - q) + by_a * p * (1 - q) + by_b * (1 - p) * q + corner * p * q
        out = np.where(major == m, value, out)
    return out


def sums(nv, rough):
    """Karis's two sums, from the table's own integration, between its places as a card reads it."""
    from reflections import SIZE, pair
    if rough not in sums.kept:
        rows = {}
        y = min(max(rough * SIZE - 0.5, 0), SIZE - 1)
        for row in {int(y), min(int(y) + 1, SIZE - 1)}:
            rows[row] = np.array([pair((x + 0.5) / SIZE, (row + 0.5) / SIZE, 32) for x in range(SIZE)])
        f = y - int(y)
        sums.kept[rough] = rows[int(y)] * (1 - f) + rows[min(int(y) + 1, SIZE - 1)] * f
    line = np.floor(sums.kept[rough] * 255 + 0.5) / 255
    at = (np.arange(SIZE) + 0.5) / SIZE
    return np.interp(nv, at, line[:, 0]), np.interp(nv, at, line[:, 1])


sums.kept = {}


def everywhere(s, n, v):
    nv = np.maximum(dot(n, v), 0.001)
    f0 = 0.04 * (1 - s["metal"]) + s["color"] * s["metal"]
    f = f0 + (np.maximum(1 - s["rough"], f0) - f0) * (1 - np.clip(nv, 0, 1)[..., None]) ** 5
    a, b = sums(nv, s["rough"])
    mirror = 2 * dot(n, v)[..., None] * n - v
    matt = (1 - f) * (1 - s["metal"]) * s["color"] * around(n)[..., None]
    return (matt + around(mirror)[..., None] * (f * a[..., None] + b[..., None])) * AMBIENT


def shade(s, p, n, v):
    """The light from a point, and whether it is near the edge of a shadow."""
    toward = np.broadcast_to(-SUN, p.shape)
    hit, near = ball(p + n * 1e-6, toward)
    lit = np.isinf(hit) | (s is BALL)
    out = everywhere(s, n, v)
    sun = light(s, n, v, toward, np.pi * 0.8 * np.array([1, 0.95, 0.9]))
    out = out + np.where(lit[..., None], sun, 0)
    for l in LAMPS:
        w = l["at"] - p
        far = np.linalg.norm(w, axis=-1)
        w = w / far[..., None]
        much = 1 / (far**2 + 1)
        if l["reach"]:
            much = much * np.clip(1 - (far / l["reach"]) ** 4, 0, 1) ** 2
        if l["cone"]:
            inner, outer = math.cos(l["cone"][0]), math.cos(l["cone"][1])
            much = much * np.clip((dot(-w, DOWN) - outer) / (inner - outer), 0, 1) ** 2
        out = out + light(s, n, v, w, 2 * np.pi * l["much"] * l["color"] * much[..., None])
    edge = np.abs(near - RADIUS) < 0.08 if s is FLOOR else np.abs(dot(n, toward)) < 0.12
    return out, edge


def picture():
    d = rays()
    o = np.broadcast_to(EYE, d.shape)
    t, near = ball(o, d)
    down = np.where(d[..., 1] < 0, -EYE[1] / np.minimum(d[..., 1], -1e-12), np.inf)
    p = o + d * np.where(np.isinf(down), 1, down)[..., None]
    down = np.where((np.abs(p[..., 0]) < 20) & (np.abs(p[..., 2]) < 20), down, np.inf)
    light_of = np.zeros(d.shape)
    unsure = np.abs(near - RADIUS) < 0.03
    for s, far, other in ((FLOOR, down, t), (BALL, t, down)):
        is_it = np.isfinite(far) & (far < other)
        at = o + d * np.where(is_it, far, 1)[..., None]
        n = np.broadcast_to(np.array([0, 1.0, 0]), d.shape) if s is FLOOR else (at - MIDDLE) / RADIUS
        got, edge = shade(s, at, n, -d)
        light_of = np.where(is_it[..., None], got, light_of)
        unsure = unsure | (is_it & edge)
    sky = np.isinf(down) & np.isinf(t)
    # Where the floor ends.
    unsure = unsure | (sky.any(-1) & ~sky.all(-1))[..., None]
    x = light_of.mean(2) * BRIGHT
    y = np.clip(x * (2.51 * x + 0.03) / (x * (2.43 * x + 0.59) + 0.14), 0, 1)
    y = np.where(sky.all(-1)[..., None], SKY, y)
    return byte(y), unsure.any(-1), sky.all(-1), np.isfinite(t).all(-1)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    theirs = np.frombuffer(open(sys.argv[1], "rb").read(), np.uint8).reshape(HIGH, WIDE, 4)[..., :3].astype(float)
    mine, unsure, sky, on_ball = picture()
    if len(sys.argv) > 2:
        with open(sys.argv[2], "wb") as f:
            f.write(b"P6 %d %d 255\n" % (WIDE, HIGH) + mine.astype(np.uint8).tobytes())
    off = np.abs(theirs - mine).max(-1)
    off[unsure] = 0
    bad = unsure.mean() > 0.05
    for name, part, most in (("sky", sky & ~unsure, 2), ("ball", on_ball & ~unsure, 3), ("floor", ~sky & ~on_ball & ~unsure, 2)):
        here = np.where(part, off, 0)
        print(f"{name:6}{part.sum():6} pixels, at most {here.max():.0f} of 255 off, {off[part].mean():.2f} on average")
        if here.max() > most:
            bad = True
            y, x = np.unravel_index(here.argmax(), here.shape)
            print(f"      at {x}, {y}: {theirs[y, x].astype(int)} is drawn, and {mine[y, x].astype(int)} is right")
    print(f"{unsure.sum()} pixels at edges aren't compared")
    return int(bool(bad))


if __name__ == "__main__":
    sys.exit(main())
